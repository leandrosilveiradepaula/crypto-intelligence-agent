"""D582: bounded FIFO transport read-ahead for the PAPER kline socket only.

Timestamp at application recv return, NOT server send time or NIC arrival.
One reader, one existing validator/journal consumer, no financial callbacks
in the reader. No pre-ACK promotion, replay, timestamp rewriting or network
request. The queue is ephemeral; overflow/expiry is an explicit failure.
"""
from collections import deque
import math
import threading
import time

from .bybit_public_ws_once import MAX_FRAME_BYTES, _bounded_json
from .bybit_closed_stream_cache import MAX_WS_LAG_MS
from .market_data import DataValidationError

# Preserve the deployed panel's bounded-summary contract. The validated
# open-only filter prevents open bursts from consuming this FIFO capacity.
CAPACITY = 256
# Keep the original receipt time and allow the existing closed-candle
# evidence window to absorb a burst; entry and mark freshness remain separate.
MAX_QUEUE_AGE_MS = MAX_WS_LAG_MS
POLL_SECONDS = 0.25


def discard_valid_open_only(raw, received_ms, *, scope, journal):
    """Validate an open-only update fully before omitting it from the FIFO.

    ACKs, heartbeats, mixed frames, and confirmed candles stay in the FIFO.
    A malformed open update raises rather than silently hiding bad data.
    """
    payload = _bounded_json(raw)
    rows = payload.get('data')
    if not (type(rows) is list and rows and
            all(type(row) is dict and row.get('confirm') is False for row in rows)):
        return False
    from .bybit_ws_offline_pipeline import ingest_offline_ws_batch
    try:
        result = ingest_offline_ws_batch(frames=((raw, received_ms),), scope=scope,
                                         journal=journal, require_ack=False)
    except DataValidationError as error:
        if str(error) != "offline WS batch server clock invalid":
            raise
        from .j1_n50_ws_temporal_quarantine import classify_non_evidence_server_clock_frame
        # An open-only frame with bounded provider clock skew is not evidence.
        # Discard it only after the existing strict structural/member checks.
        if classify_non_evidence_server_clock_frame(
                payload, scope=scope, received_at_ms=received_ms) is not None:
            return True
        raise
    if result.appended or result.identical_replays:
        raise DataValidationError('D582 open-only filter unexpectedly wrote a candle')
    return True


class KlineFrameAllowance:
    """Shared receive budget across reconnects of a single finite lease."""
    def __init__(self, limit):
        if type(limit) is not int or not 1 <= limit <= 200_000:
            raise DataValidationError("D582 invalid receive allowance")
        self._remaining = limit
        self._lock = threading.Lock()

    def available(self):
        with self._lock:
            return self._remaining > 0

    def consume(self):
        with self._lock:
            if not self._remaining:
                raise DataValidationError("D582 receive budget exhausted")
            self._remaining -= 1


class BufferedKlineSession:
    """The only consumer of the wrapped socket's recv method.

    No injected clocks are used by the real D450 factory. The optional clock
    is a test seam and never changes transport timestamps to match a candle.
    """
    def __init__(self, source, allowance, *, wall_ms=None, discard_open=None):
        if type(allowance) is not KlineFrameAllowance:
            raise DataValidationError("D582 typed allowance required")
        if discard_open is not None and not callable(discard_open):
            raise DataValidationError("D582 invalid open-only filter")
        self._source = source
        self._allowance = allowance
        self._wall = wall_ms if wall_ms is not None else lambda: time.time_ns() // 1_000_000
        self._discard_open = discard_open
        self._condition = threading.Condition()
        self._queue = deque()
        self._thread = None
        self._closed = False
        self._failure = None
        self._exhausted = False
        self._received = self._peak = self._wait_max = 0

    def send(self, payload):
        # Same caller/connection and subscribe/heartbeat protocol as before.
        self._source.send(payload)

    def _fail_locked(self, kind):
        self._failure = kind
        self._queue.clear()
        self._condition.notify_all()

    def _reader(self):
        try:
            while True:
                with self._condition:
                    if self._closed or self._failure is not None:
                        return
                    if not self._allowance.available():
                        self._exhausted = True
                        self._condition.notify_all()
                        return
                try:
                    raw = self._source.recv(POLL_SECONDS)
                except TimeoutError:
                    continue
                # Capture immediately, before validation, locks and SQLite.
                mono = time.monotonic_ns()
                at = self._wall()
                self._allowance.consume()
                if (type(raw) not in (str, bytes) or not 1 <= len(raw) <= MAX_FRAME_BYTES
                        or type(at) is not int or at <= 0):
                    with self._condition:
                        self._fail_locked("D582 invalid buffered frame")
                    return
                try:
                    discard = self._discard_open is not None and self._discard_open(raw, at)
                except DataValidationError:
                    # The optimization runs before the consumer knows whether
                    # subscribe was acknowledged. Preserve ordering and let
                    # the authoritative supervisor quarantine pre-ACK data
                    # or reject malformed post-ACK frames with its own reason.
                    discard = False
                if type(discard) is not bool:
                    raise DataValidationError("D582 invalid open-only filter result")
                with self._condition:
                    self._received += 1
                    if self._closed:
                        return
                    if discard:
                        continue
                    if len(self._queue) >= CAPACITY:
                        self._fail_locked("D582 receive buffer overflow")
                        return
                    self._queue.append((raw, at, mono))
                    self._peak = max(self._peak, len(self._queue))
                    self._condition.notify()
        except Exception as error:
            # Fixed internal categories only. Never expose provider payload.
            with self._condition:
                if not self._closed:
                    self._fail_locked("transport" if isinstance(error, (OSError, RuntimeError))
                                      else "D582 receive reader failed")

    def recv_timed(self, timeout):
        if (type(timeout) not in (int, float) or not math.isfinite(timeout) or timeout <= 0):
            raise DataValidationError("D582 invalid receive timeout")
        until = time.monotonic() + timeout
        with self._condition:
            if self._closed:
                raise OSError("D582 closed")
            if self._thread is None:
                self._thread = threading.Thread(target=self._reader, name="cia-kline-recv",
                                                daemon=True)
                self._thread.start()
            while True:
                if self._failure == "transport":
                    raise OSError("D582 transport closed")
                if self._failure is not None:
                    raise DataValidationError(self._failure)
                if self._closed:
                    raise OSError("D582 closed")
                if self._queue:
                    raw, at, mono = self._queue.popleft()
                    age = (time.monotonic_ns() - mono) // 1_000_000
                    self._wait_max = max(self._wait_max, age)
                    if age > MAX_QUEUE_AGE_MS:
                        self._fail_locked("D582 receive buffer expired")
                        raise DataValidationError(self._failure)
                    return raw, at
                if self._exhausted:
                    raise DataValidationError("D582 receive budget exhausted")
                left = until - time.monotonic()
                if left <= 0:
                    raise TimeoutError("D582 receive timeout")
                self._condition.wait(left)

    def recv(self, timeout):
        # Protocol compatibility; the supervisor MUST use recv_timed instead.
        return self.recv_timed(timeout)[0]

    def close(self):
        with self._condition:
            if self._closed:
                return
            self._closed = True
            self._queue.clear()
            thread = self._thread
            self._condition.notify_all()
        try:
            self._source.close()
        finally:
            if thread is not None:
                thread.join(3)
                if thread.is_alive():
                    raise DataValidationError("D582 receive reader did not stop")

    def unconsumed_or_failed(self):
        with self._condition:
            return bool(self._queue) or self._failure is not None

    def sanitized_report(self):
        with self._condition:
            return {"received_frames": self._received, "peak_queued_frames": self._peak,
                    "max_queue_wait_ms": self._wait_max,
                    "reader_stopped": self._thread is None or not self._thread.is_alive()}


def summarize_receive_buffers(value):
    """Finite, count-only evidence. Empty/legacy/invalid means unavailable."""
    if type(value) is not list or not 1 <= len(value) <= 4:
        return None
    keys = {"received_frames", "peak_queued_frames", "max_queue_wait_ms", "reader_stopped"}
    for item in value:
        if (type(item) is not dict or set(item) != keys
                or type(item["received_frames"]) is not int
                or not 0 <= item["received_frames"] <= 200_000
                or type(item["peak_queued_frames"]) is not int
                or not 0 <= item["peak_queued_frames"] <= min(CAPACITY, item["received_frames"])
                or type(item["max_queue_wait_ms"]) is not int
                or not 0 <= item["max_queue_wait_ms"] <= 5_000_000
                or type(item["reader_stopped"]) is not bool):
            return None
    total = sum(x["received_frames"] for x in value)
    if total > 200_000:
        return None
    return {
        "sessions": len(value),
        "received_frames": total,
        "peak_queued_frames": max(x["peak_queued_frames"] for x in value),
        "max_queue_wait_ms": max(x["max_queue_wait_ms"] for x in value),
        "all_readers_stopped": all(x["reader_stopped"] for x in value),
    }


def valid_receive_summary(value):
    if type(value) is not dict or set(value) != {
        "sessions", "received_frames", "peak_queued_frames",
        "max_queue_wait_ms", "all_readers_stopped",
    }:
        return False
    return (
        type(value["sessions"]) is int and 1 <= value["sessions"] <= 4
        and type(value["received_frames"]) is int and 0 <= value["received_frames"] <= 200_000
        and type(value["peak_queued_frames"]) is int
        and 0 <= value["peak_queued_frames"] <= min(CAPACITY, value["received_frames"])
        and type(value["max_queue_wait_ms"]) is int
        and 0 <= value["max_queue_wait_ms"] <= 5_000_000
        and type(value["all_readers_stopped"]) is bool
    )
