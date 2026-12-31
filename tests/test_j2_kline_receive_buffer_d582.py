"""D582 exercises the actual ordered supervisor and SQLite close journal."""
from collections import deque
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.bybit_closed_stream_cache import SQLiteOfflineClosedStreamJournal
from crypto_intelligence_agent.bybit_ws_supervisor import supervise_ws_research, WSRunBudget
from crypto_intelligence_agent.j2_kline_receive_buffer_d582 import (
    BufferedKlineSession, KlineFrameAllowance, CAPACITY, MAX_QUEUE_AGE_MS,
    discard_valid_open_only,
)
from crypto_intelligence_agent.market_data import DataValidationError
from test_j2_j4_public_paper_cycle_d449 import scope_and_symbols, frame, RECEIPT
from test_j2_j4_dual_public_supervisor_d450 import ack


class Burst:
    def __init__(self, frames):
        self.frames = deque(frames)
        self.drained = threading.Event()
        self.closed = threading.Event()
        self.sent = []

    def send(self, payload):
        self.sent.append(json.loads(payload)["op"])

    def recv(self, timeout):
        if self.frames:
            raw = self.frames.popleft()
            if not self.frames:
                self.drained.set()
            return raw
        if self.closed.wait(timeout):
            raise OSError("closed fixture")
        raise TimeoutError()

    def close(self):
        self.closed.set()


class BufferTests(unittest.TestCase):
    def test_filter_validates_open_and_preserves_confirmed_and_control_frames(self):
        scope, _ = scope_and_symbols()
        raw, at = frame('ETHUSDT', 24)
        payload = json.loads(raw)
        journal = SQLiteOfflineClosedStreamJournal('/nonexistent/no-write.sqlite')
        payload['data'][0]['confirm'] = False
        opened = json.dumps(payload)
        self.assertTrue(discard_valid_open_only(opened, at, scope=scope, journal=journal))
        self.assertFalse(discard_valid_open_only(raw, at, scope=scope, journal=journal))
        self.assertFalse(discard_valid_open_only(ack(), at, scope=scope, journal=journal))
        payload['ts'] = at + 500
        self.assertTrue(discard_valid_open_only(json.dumps(payload), at, scope=scope, journal=journal))
        payload['ts'] = at + 1001
        with self.assertRaises(DataValidationError):
            discard_valid_open_only(json.dumps(payload), at, scope=scope, journal=journal)
        payload['ts'] = at - 1000
        payload['data'][0]['interval'] = '5'
        with self.assertRaises(DataValidationError):
            discard_valid_open_only(json.dumps(payload), at, scope=scope, journal=journal)
        self.assertFalse(Path('/nonexistent/no-write.sqlite').exists())

    def test_open_burst_does_not_obscure_confirmed_close(self):
        scope, _ = scope_and_symbols()
        raw, at = frame('ETHUSDT', 24)
        payload = json.loads(raw)
        payload['data'][0]['confirm'] = False
        opened = json.dumps(payload)
        journal = SQLiteOfflineClosedStreamJournal('/nonexistent/no-write.sqlite')
        src = Burst([ack()] + [opened] * 300 + [raw])
        s = BufferedKlineSession(
            src, KlineFrameAllowance(302), wall_ms=lambda: at,
            discard_open=lambda data, received: discard_valid_open_only(
                data, received, scope=scope, journal=journal))
        self.addCleanup(s.close)
        self.assertEqual(s.recv_timed(2), (ack(), at))
        self.assertEqual(s.recv_timed(5), (raw, at))
        self.assertEqual(s.sanitized_report()['received_frames'], 302)

    def test_count_only_buffer_summary(self):
        from crypto_intelligence_agent.j2_kline_receive_buffer_d582 import summarize_receive_buffers, valid_receive_summary
        one={"received_frames":51,"peak_queued_frames":50,"max_queue_wait_ms":4100,"reader_stopped":True}
        two={"received_frames":20,"peak_queued_frames":3,"max_queue_wait_ms":40,"reader_stopped":False}
        out=summarize_receive_buffers([one,two])
        self.assertEqual(out,{"sessions":2,"received_frames":71,"peak_queued_frames":50,
                              "max_queue_wait_ms":4100,"all_readers_stopped":False})
        self.assertTrue(valid_receive_summary(out))
        self.assertIsNone(summarize_receive_buffers([]))
        self.assertIsNone(summarize_receive_buffers([dict(one,secret="not exported")]))
        self.assertIsNone(summarize_receive_buffers([dict(one,received_frames=True)]))
        self.assertIsNone(summarize_receive_buffers([dict(one,received_frames=200000),two]))

    def test_fifo_original_receipts_and_clean_stop(self):
        src = Burst(["one", "two", "three"])
        stamps = iter((101, 102, 103))
        s = BufferedKlineSession(src, KlineFrameAllowance(3), wall_ms=lambda: next(stamps))
        self.addCleanup(s.close)
        self.assertEqual(s.recv_timed(1), ("one", 101))
        self.assertEqual(s.recv_timed(1), ("two", 102))
        self.assertEqual(s.recv_timed(1), ("three", 103))
        with self.assertRaisesRegex(DataValidationError, "budget exhausted"):
            s.recv_timed(1)
        s.close()
        self.assertTrue(s.sanitized_report()["reader_stopped"])
        self.assertEqual(s.sanitized_report()["received_frames"], 3)

    def test_overflow_is_explicit_not_silent_drop(self):
        release = threading.Event()
        class GatedBurst(Burst):
            def recv(self, timeout):
                if len(self.frames) != CAPACITY + 3 and not release.wait(timeout):
                    raise TimeoutError()
                return super().recv(timeout)
        src = GatedBurst(["x"] * (CAPACITY + 3))
        s = BufferedKlineSession(src, KlineFrameAllowance(CAPACITY + 3))
        self.addCleanup(s.close)
        s.recv_timed(1)
        release.set()
        until = time.monotonic() + 2
        while s.sanitized_report()["received_frames"] < CAPACITY+2 and time.monotonic() < until:
            time.sleep(0.005)
        with self.assertRaisesRegex(DataValidationError, "buffer overflow"):
            s.recv_timed(1)
        self.assertLessEqual(s.sanitized_report()["peak_queued_frames"], CAPACITY)

    def test_expiry_uses_monotonic_not_forged_wall_clock(self):
        src = Burst(["one","two"])
        s = BufferedKlineSession(src, KlineFrameAllowance(2))
        self.addCleanup(s.close)
        s.recv_timed(1)
        self.assertTrue(src.drained.wait(1))
        until = time.monotonic()+1
        while s.sanitized_report()["received_frames"] < 2 and time.monotonic() < until:
            time.sleep(0.001)
        with patch("crypto_intelligence_agent.j2_kline_receive_buffer_d582.time.monotonic_ns",
                   return_value=time.monotonic_ns()+(MAX_QUEUE_AGE_MS+1000)*1_000_000):
            with self.assertRaisesRegex(DataValidationError, "buffer expired"):
                s.recv_timed(1)

    def test_closed_frame_survives_processing_backlog_without_changing_receipt(self):
        src = Burst(["one", "two"])
        s = BufferedKlineSession(src, KlineFrameAllowance(2), wall_ms=lambda: 123456)
        self.addCleanup(s.close)
        self.assertEqual(s.recv_timed(1), ("one", 123456))
        self.assertTrue(src.drained.wait(1))
        until = time.monotonic()+1
        while s.sanitized_report()["received_frames"] < 2 and time.monotonic() < until:
            time.sleep(0.001)
        with patch("crypto_intelligence_agent.j2_kline_receive_buffer_d582.time.monotonic_ns",
                   return_value=time.monotonic_ns()+30_000_000_000):
            self.assertEqual(s.recv_timed(1), ("two", 123456))

    def test_transport_failure_is_explicit_and_reader_stops(self):
        trigger = threading.Event()
        class Broken(Burst):
            def recv(self, timeout):
                if self.frames:
                    return super().recv(timeout)
                if trigger.wait(timeout):
                    raise OSError("PRIVATE_TRANSPORT_TEXT")
                raise TimeoutError()
        src = Broken(["x"])
        s = BufferedKlineSession(src, KlineFrameAllowance(3))
        self.addCleanup(s.close)
        self.assertEqual(s.recv_timed(1)[0],"x")
        trigger.set()
        with self.assertRaisesRegex(OSError, "^D582 transport closed$"):
            s.recv_timed(1)
        self.assertTrue(s.unconsumed_or_failed())
        s.close()
        self.assertTrue(s.sanitized_report()["reader_stopped"])

    def test_shared_limit_across_sockets(self):
        a = KlineFrameAllowance(3)
        first = BufferedKlineSession(Burst(["x","y"]),a)
        self.addCleanup(first.close)
        first.recv_timed(1)
        first.recv_timed(1)
        first.close()
        second = BufferedKlineSession(Burst(["z","would exceed"]),a)
        self.addCleanup(second.close)
        self.assertEqual(second.recv_timed(1)[0],"z")
        with self.assertRaisesRegex(DataValidationError,"budget exhausted"):
            second.recv_timed(1)

    def test_no_preack_promotion_and_no_fabricated_ack(self):
        scope,symbols=scope_and_symbols()
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/"closed.sqlite"
            store=SQLiteOfflineClosedStreamJournal.create(path)
            first=frame(symbols[0],24)[0]
            second=frame(symbols[1],24)[0]
            src=Burst([first,ack(),second])
            s=BufferedKlineSession(src,KlineFrameAllowance(3),wall_ms=lambda:RECEIPT)
            self.addCleanup(s.close)
            callbacks=[]
            out=supervise_ws_research(session_factory=lambda:s,scope=scope,journal=store,
                budget=WSRunBudget(max_sessions=1,max_frames=3,max_seconds=5),
                on_confirmed_frame=lambda raw,at:callbacks.append((raw,at)))
            self.assertEqual(out.preack_frames_discarded,1)
            self.assertEqual(out.closed_events_appended,1)
            self.assertEqual(callbacks,[(second,RECEIPT)])
            self.assertTrue(s.sanitized_report()["reader_stopped"])

    def test_fast_filter_defers_invalid_open_frame_to_ack_aware_consumer(self):
        scope, symbols = scope_and_symbols()
        closed, at = frame(symbols[0], 24)
        row = json.loads(closed)
        row["data"][0]["confirm"] = False
        row["data"][0]["interval"] = "5"
        invalid_open = json.dumps(row)
        for pre_ack in (True, False):
            with self.subTest(pre_ack=pre_ack), tempfile.TemporaryDirectory() as root:
                journal = SQLiteOfflineClosedStreamJournal.create(Path(root)/"closed.sqlite")
                frames = ([invalid_open, ack(), closed] if pre_ack
                          else [ack(), invalid_open, closed])
                s = BufferedKlineSession(Burst(frames), KlineFrameAllowance(3),
                    wall_ms=lambda: at, discard_open=lambda raw, received:
                        discard_valid_open_only(raw, received, scope=scope, journal=journal))
                out = supervise_ws_research(session_factory=lambda: s, scope=scope, journal=journal,
                    budget=WSRunBudget(max_sessions=1, max_frames=3, max_seconds=5))
                if pre_ack:
                    self.assertEqual(out.preack_frames_discarded, 1)
                    self.assertEqual(out.closed_events_appended, 1)
                else:
                    self.assertEqual(out.closed_events_appended, 0)
                    self.assertEqual(out.failure_category, "ws_open_candle_clock_invalid")

    def test_50_closes_survive_slow_serial_processing_with_exact_receipts(self):
        """Deterministic lag reproduction: +100ms after each durable callback."""
        scope,symbols=scope_and_symbols()
        stats=[]
        for buffered in (False,True):
            with tempfile.TemporaryDirectory() as root:
                path=Path(root)/"closed.sqlite"
                store=SQLiteOfflineClosedStreamJournal.create(path)
                raw=[ack()]+[frame(s,24)[0] for s in symbols]
                src=Burst(raw)
                tick=[RECEIPT]
                wrapper=BufferedKlineSession(src,KlineFrameAllowance(51),
                    wall_ms=lambda:tick[0]) if buffered else src
                self.addCleanup(wrapper.close)
                callbacks=[]
                def on_close(data,at):
                    if buffered and not callbacks:
                        # Wait until the final message has actually been stamped,
                        # not merely popped from the underlying fake socket.
                        deadline=time.monotonic()+2
                        while wrapper.sanitized_report()["received_frames"]<51:
                            if time.monotonic()>=deadline: raise AssertionError("reader stalled")
                            time.sleep(0.001)
                    callbacks.append((json.loads(data)["topic"],at))
                    tick[0]+=100
                out=supervise_ws_research(session_factory=lambda:wrapper,scope=scope,journal=store,
                    budget=WSRunBudget(max_sessions=1,max_frames=51,max_seconds=20),
                    wall_ms=lambda:tick[0],on_confirmed_frame=on_close)
                self.assertEqual(out.closed_events_appended,50)
                self.assertEqual(out.subscriptions_acknowledged,1)
                self.assertEqual(len(callbacks),50)
                self.assertEqual([x[0] for x in callbacks],["kline.60."+s for s in symbols])
                with closing(sqlite3.connect(path)) as con:
                    rows=con.execute("SELECT received_ms,payload FROM confirmed").fetchall()
                self.assertEqual(len(rows),50)
                lags=[at-json.loads(payload)["server_ms"] for at,payload in rows]
                stats.append((max(lags),sum(x>3000 for x in lags)))
                if buffered:self.assertTrue(wrapper.sanitized_report()["reader_stopped"])
        self.assertEqual(stats,[(5900,29),(1000,0)])


if __name__ == "__main__":
    unittest.main()
