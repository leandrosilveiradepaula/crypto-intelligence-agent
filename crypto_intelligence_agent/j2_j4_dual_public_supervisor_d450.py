"""D450: two existing Bybit public WS supervisors -> D449 PAPER callbacks.

Parallel, bounded kline.60 and tickers.* sessions are necessary: waiting
sequentially for an hour of candles would leave held stops unsupervised.
The existing J2 and D385 journals, ACK/clock/sequence validators are reused;
NO private channel, authenticated market data, live broker sender, cron,
daemon, release, or new financial ledger is introduced.
"""
from __future__ import annotations

from .j2_j4_paper_shutdown_d575 import check_paper_stop, paper_stop_requested
from .j2_j4_paper_failure_d579 import PaperPrimaryProgress
from .j2_kline_receive_buffer_d582 import (
    BufferedKlineSession, KlineFrameAllowance, discard_valid_open_only,
)

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import os
from pathlib import Path
from threading import Event
from typing import Callable

from .bybit_closed_stream_cache import (
    OfflineReviewedStreamScope, SQLiteOfflineClosedStreamJournal,
)
from .bybit_public_ticker_state_d385 import BybitPublicTickerBook
from .j4_public_funding_capture_d586 import FundingObservationCapture
from .bybit_public_ticker_supervisor_d386 import (
    TickerLeaseBudget, supervise_public_tickers,
)
from .bybit_public_ws_once import _bounded_json
from .bybit_ws_supervisor import WSRunBudget, supervise_ws_research
from .j2_j4_public_paper_cycle_d449 import PublicPaperCycle
from .j4_durable_paper_risk_d452 import DurablePaperRiskSource
from .j4_public_paper_contract_refresh_d463 import AsyncPublicPaperContractTerms
from .market_data import DataGapError, DataValidationError


@dataclass(frozen=True)
class DualPaperLeaseBudget:
    """Single bounded observation window, not a 24x7 protection service."""

    kline: WSRunBudget
    ticker: TickerLeaseBudget

    def __post_init__(self) -> None:
        if (type(self.kline) is not WSRunBudget
                or type(self.ticker) is not TickerLeaseBudget
                or self.kline.max_seconds != self.ticker.max_seconds
                # D471: bounded retries for transport failure are already
                # implemented in D386 and J2; never retry malformed data.
                or not 1 <= self.kline.max_sessions <= 3
                or self.ticker.max_sessions != self.kline.max_sessions
                or self.kline.max_seconds > 3600):
            raise DataValidationError("D450 matched bounded public leases required")


def _denied(status: str) -> dict:
    return {
        "schema_version": "j2-j4-two-public-streams-paper-d450-v1",
        "status": status,
        "network_attempted": False,
        "journal_mutation_attempted": False,
        "orders_sent": False,
        "approved_for_live_use": False,
    }


def run_finite_n50_paper_streams(
    *, cycle: PublicPaperCycle,
    scope: OfflineReviewedStreamScope,
    journal_path: Path,
    budget: DualPaperLeaseBudget,
    allow_public_network: bool = False,
    allow_public_websocket: bool = False,
    confirm_personal_readonly_research: bool = False,
    confirm_region_eligible: bool = False,
    confirm_public_data_rights: bool = False,
    enable_hypothetical_paper_cycle: bool = False,
    kline_session_factory: Callable | None = None,
    ticker_session_factory: Callable | None = None,
    kline_clock_args: dict | None = None,
    ticker_clock_args: dict | None = None,
    risk_source: DurablePaperRiskSource | None = None,
    public_contract_source: AsyncPublicPaperContractTerms | None = None,
    stop_requested: Callable[[], bool] | None = None,
    handoff_evidence=None,
) -> dict:
    """Finite public-data + PAPER event loop, with testable socket injection.

    D386 and D385 deliver only post-ACK ticker callbacks; WS-WORK1 delivers
    only confirmed, appended, post-ACK kline frames. The D449 lock serializes
    their callbacks and D425 flock guards existing local PAPER exits.
    Requires explicit operator consent for ALL paths and can never send a
    real order. Injected factories always label the result OFFLINE regardless
    of their payload shape; real factories are lazily resolved only after
    all gates, only for the fixed Bybit V5 linear public WS endpoint.
    """
    flags = (
        allow_public_network, allow_public_websocket,
        confirm_personal_readonly_research, confirm_region_eligible,
        confirm_public_data_rights, enable_hypothetical_paper_cycle,
    )
    if any(type(f) is not bool for f in flags):
        raise DataValidationError("D450 explicit operator flags must be booleans")
    if not all(flags):
        return _denied("six_explicit_paper_public_data_optins_required")
    if (type(cycle) is not PublicPaperCycle
            or type(scope) is not OfflineReviewedStreamScope
            or not isinstance(journal_path, Path)
            or type(budget) is not DualPaperLeaseBudget
            or (kline_session_factory is None) != (ticker_session_factory is None)):
        raise DataValidationError("D450 typed two-stream PAPER inputs required")
    expected = frozenset(m.symbol for m in scope.contracts)
    if (expected != cycle._symbols
            or journal_path.resolve(strict=True) != cycle._closed.resolve(strict=True)):
        raise DataValidationError("D450 streams and PAPER cycle scope disagree")
    if (risk_source is not None
            and (type(risk_source) is not DurablePaperRiskSource
                 or cycle._risk is not risk_source)):
        raise DataValidationError("D452 ticker risk source not bound to exact PAPER cycle")
    if (public_contract_source is not None
            and (type(public_contract_source) is not AsyncPublicPaperContractTerms
                 or cycle._contract is not public_contract_source)):
        raise DataValidationError("D463 recent contract source not bound to exact PAPER cycle")
    receive_buffers = []
    injections = kline_session_factory is not None
    if handoff_evidence is not None:
        from .j4_held_warmup_handoff_d626 import HeldWarmupHandoff, persist_handoff
        if (injections or type(handoff_evidence) is not HeldWarmupHandoff
                or handoff_evidence.main_expected is None or handoff_evidence.joined_ms is None
                or (handoff_evidence.worker is not None and handoff_evidence.worker.is_alive())):
            raise DataValidationError("D626 joined real held handoff required")
    if injections:
        if (not callable(kline_session_factory)
                or not callable(ticker_session_factory)
                or type(kline_clock_args) is not dict
                or type(ticker_clock_args) is not dict
                or any(not callable(v) for v in list(kline_clock_args.values()) + list(ticker_clock_args.values()))
                or set(kline_clock_args) != {"clock", "wall_ms", "sleeper"}
                or set(ticker_clock_args) != {"clock", "wall_ms", "sleeper"}):
            raise DataValidationError("D450 exact injected protocol test seams required")
    else:
        if (kline_clock_args is not None or ticker_clock_args is not None
                or os.name != "posix" or not hasattr(os, "geteuid")
                or os.geteuid() == 0):
            return _denied("owner_nonroot_public_session_required")
        # The sole supported real socket is the approved, public Bybit WSS.
        from .bybit_public_ws_once import ENDPOINT, _real_session_factory
        if ENDPOINT != "wss://stream.bybit.com/v5/public/linear":
            raise DataValidationError("D450 Bybit endpoint contract changed")
        allowance = KlineFrameAllowance(budget.kline.max_frames)

        def kline_session_factory():
            session = BufferedKlineSession(
                _real_session_factory(), allowance,
                discard_open=lambda raw, at: discard_valid_open_only(
                    raw, at, scope=scope, journal=journal),
            )
            receive_buffers.append(session)
            return session

        ticker_session_factory = _real_session_factory
        kline_clock_args = {}
        ticker_clock_args = {}

    if not 1 <= len(expected) <= 50:
        raise DataValidationError("D450 expected 1..50 Bybit linear research contracts")
    if paper_stop_requested(stop_requested):
        return {**_denied("finite_public_paper_research_stopped"),
                "session_continues_after_return": False}
    cycle.configure_held_lease_budget(budget.ticker.max_frames)
    held_extra = tuple(sorted(cycle.monitored_symbols - expected))
    if len(held_extra) > 50:
        raise DataValidationError("D450 bounded outside-cohort held PAPER contracts")
    journal = SQLiteOfflineClosedStreamJournal(journal_path)
    book = BybitPublicTickerBook(
        ranked_symbols=tuple(sorted(expected)), position_symbols=held_extra,
        universe_at_ms=scope.observed_at_ms,
    )
    if risk_source is not None:
        risk_source.bind_ticker_book(book)
    funding_capture = FundingObservationCapture(
        symbols=expected | frozenset(held_extra), scope_sha256=scope.registry_sha256,
        data_mode=("injected_offline_protocol_replay" if injections
                   else "public_ws_observed_unverified"),
    )
    accepted = [0]
    paper_clock_abstentions = [0]
    stop_refresh = Event()
    stop_paired_stream = Event()
    operator_stop = Event()

    def operator_stopping() -> bool:
        if operator_stop.is_set() or paper_stop_requested(stop_requested):
            operator_stop.set()
            stop_refresh.set()
            return True
        return False

    def stop_stream() -> bool:
        return operator_stopping() or stop_paired_stream.is_set()

    def handle_quote(quote) -> None:
        # A frame can arrive just after the stop poll. Do not begin another
        # financial callback; a callback already in progress finishes normally.
        if operator_stopping():
            return
        if risk_source is not None:
            # D479: D385 admits bounded transport skew and lag; D452 may
            # admit ONLY a fresh non-future mark into PAPER risk. Abstain
            # on this quote, not on the healthy public socket. No order,
            # synthetic fill, or held exit can use the rejected quote.
            if not risk_source.usable_public_quote_clock(quote):
                paper_clock_abstentions[0] += 1
                return
            try:
                risk_source.observe_public_quote(quote)
            except Exception as exc:
                raise DataValidationError(
                    "D450 PAPER risk callback failed"
                ) from exc
        if operator_stopping():
            return
        funding_capture.observe(quote)
        try:
            outcome = cycle.on_public_quote(quote)
            if (handoff_evidence is not None
                    and outcome not in ("held_quote_noncausal_abstained",
                                        "noncohort_quote_ignored",
                                        "stale_exchange_quote_abstain")
                    and handoff_evidence.witness_primary(quote)):
                # At most first + complete scope writes, not one fsync per tick.
                persist_handoff(cycle._home,handoff_evidence)
        except Exception as exc:
            # Propagate rather than retry/ignore an unknown financial error.
            # Only fixed stage labels reach status/Console, never error text.
            raise DataValidationError(
                "D450 PAPER cycle callback failed"
            ) from exc

    def reset_session() -> None:
        funding_capture.reset_session()
        if risk_source is not None:
            risk_source.reset_market_session()
        cycle.on_ticker_session_reset()

    def confirmed(raw: str | bytes, received_ms: int) -> None:
        parsed = _bounded_json(raw)
        # D466: the authoritative D1 ingester has already validated ALL
        # rows and atomically appended the single confirmed candle. Bybit
        # may pair that confirmed prior hour with the new hour's in-progress
        # row in one snapshot. Requiring len(data)==1 here previously
        # killed the WHOLE 50-topic lease after the first durable append.
        # Never turn the co-present open row into a confirmed callback.
        rows = parsed.get("data") if type(parsed) is dict else None
        if (type(parsed) is not dict or type(parsed.get("topic")) is not str
                or not parsed["topic"].startswith("kline.60.")
                or type(rows) is not list or not 1 <= len(rows) <= 8
                or any(type(row) is not dict
                       or type(row.get("confirm")) is not bool
                       for row in rows)):
            raise DataValidationError("D450 only committed closed kline callback allowed")
        confirmed_rows = [row for row in rows if row["confirm"] is True]
        if (len(confirmed_rows) != 1
                or type(confirmed_rows[0].get("start")) is not int):
            raise DataValidationError("D450 only one persisted WS close may notify PAPER")
        symbol = parsed["topic"][len("kline.60."):]
        cycle.on_confirmed_close(
            symbol=symbol, open_ms=confirmed_rows[0]["start"],
            received_ms=received_ms,
        )
        accepted[0] += 1

    # Dual supervisors each own a separate socket. D449 callback lock and
    # AUTO2/AUTO4 transactions serialize their financial work; never create
    # a signal from the kline callback itself.
    def stop_peer_on_failure(future, successful_state: str) -> None:
        # An early failure must not strand the other feed for an entire lease.
        try:
            if future.result().status != successful_state:
                stop_paired_stream.set()
        except BaseException:
            stop_paired_stream.set()

    # D663 auxiliary owner-only mark projection, not a financial callback.
    project_marks=(not injections and risk_source is not None
                   and risk_source._portfolio_budget is not None)
    projection_stop=Event()
    with ThreadPoolExecutor(
        max_workers=(3 if public_contract_source is not None else 2)+int(project_marks),
        thread_name_prefix="cia-paper-dual",
    ) as pool:
        projection_future=None
        refresh_future = (
            pool.submit(public_contract_source.run, stop_refresh)
            if public_contract_source is not None else None
        )
        kline_future = pool.submit(
            supervise_ws_research,
            session_factory=kline_session_factory,
            scope=scope, journal=journal, budget=budget.kline,
            on_confirmed_frame=confirmed,
            stop_requested=stop_stream,
            # Bounded gap marker in the existing SQLite journal, not a
            # synthetic candle; J2 still requires causal complete history.
            allow_declared_gaps=True,
            # D460: a real Bybit confirmed kline can legally carry its
            # latest-trade clock a few hundred milliseconds AFTER the
            # closed-hour end. The existing D1/J1 validator only permits
            # this when server time corroborates the trade clock and the
            # receipt is <=120s after close. Temporal discards remain
            # explicit abstentions, never synthetic candles.
            allow_temporal_discard=True,
            allow_server_bounded_trade_clock=True,
            **({"request_close_repair":cycle.claim_missing_close_repair}
               if not injections and cycle._rest_warmup is not None else {}),
            **kline_clock_args,
        )
        ticker_future = pool.submit(
            supervise_public_tickers,
            session_factory=ticker_session_factory,
            book=book, budget=budget.ticker,
            on_quote=handle_quote,
            on_session_reset=reset_session,
            stop_requested=stop_stream,
            **({"request_paper_mark_snapshot":cycle.consume_held_mark_snapshot_request}
               if risk_source is not None else {}),
            **ticker_clock_args,
        )
        kline_future.add_done_callback(
            lambda future: stop_peer_on_failure(future, "ws_budget_ended_research_only")
        )
        ticker_future.add_done_callback(
            lambda future: stop_peer_on_failure(future, "lease_completed")
        )
        # Always await BOTH. Neither lease can be claimed to continue once
        # this method returns; a crash cannot leave an "active" status behind.
        try:
            if project_marks:
                from .j4_cross_paper_reference_d663 import project_until_stopped
                projection_future=pool.submit(project_until_stopped,risk_source,projection_stop)
            kline_result = kline_future.result()
            ticker_result = ticker_future.result()
        finally:
            stop_refresh.set()
            projection_stop.set()
            if projection_future is not None:
                # Projection failures cannot change financial decisions.
                try:projection_future.result()
                except Exception:pass
            if refresh_future is not None:
                refresh_future.result()
    complete = (
        kline_result.status == "ws_budget_ended_research_only"
        and ticker_result.status == "lease_completed"
    )
    # Do not label a simultaneous transport/data error as a successful
    # shutdown; both sides must have completed or acknowledged the stop.
    stopped = operator_stop.is_set() and (
        kline_result.status == "ws_budget_ended_research_only"
        or kline_result.failure_category == "paired_public_stream_stopped"
    ) and (
        ticker_result.status == "lease_completed"
        or ticker_result.failure_category == "paired_public_stream_stopped"
    )
    funding_summary = funding_capture.archive(cycle._home, lease_status=ticker_result.status)
    return {
        "schema_version": "j2-j4-two-public-streams-paper-d450-v1",
        "status": (
            "finite_public_paper_research_stopped" if stopped else
            "finite_public_paper_research_closed" if complete else
            "finite_public_paper_research_degraded"
        ),
        "data_mode": (
            "injected_offline_protocol_replay"
            if injections else "public_ws_observed_unverified"
        ),
        "network_attempted": not injections,
        "kline_acks": kline_result.subscriptions_acknowledged,
        "ticker_acks": ticker_result.subscriptions_acknowledged,
        "accepted_closed_callbacks": accepted[0],
        "accepted_public_ticker_callbacks": ticker_result.ticker_frames_accepted,
        "paper_quote_clock_abstentions": paper_clock_abstentions[0],
        "kline_lease_status": kline_result.status,
        "ticker_lease_status": ticker_result.status,
        "kline_failure_category": kline_result.failure_category,
        "kline_receive_buffer": [session.sanitized_report() for session in receive_buffers],
        "funding_observation_summary": funding_summary,
        "ticker_failure_category": ticker_result.failure_category,
        # D469: expose count-only transport context to the owner diagnostic.
        # A failed ticker after 50 confirmed kline closes must never be
        # flattened into a successful, healthy two-stream lease.
        "ticker_frames_seen": ticker_result.frames_seen,
        "ticker_sessions_attempted": ticker_result.sessions_attempted,
        "ticker_reconnects": ticker_result.reconnects,
        "kline_confirmed_events_appended": kline_result.closed_events_appended,
        "kline_close_repair_attempts": kline_result.close_repair_attempts,
        "kline_postclose_trade_clock_accepted": (
            kline_result.accepted_postclose_trade_clock
        ),
        "kline_temporal_discard_count": sum(
            kline_result.discarded_closed_temporal
        ),
        "session_continues_after_return": False,
        "native_stop_installed": False,
        "financial_backtest_approved": False,
        "marketwide_n50_verified": False,
        "paper_cycle": cycle.sanitized_report(),
        "public_contract_refresh": (
            public_contract_source.sanitized_report()
            if public_contract_source is not None else None
        ),
        "orders_sent": False,
        "approved_for_live_use": False,
    }



def run_dynamic_public_paper_lease_once(
    *, private_j2_directory: Path, private_paper_directory: Path,
    config, budget: DualPaperLeaseBudget,
    allow_public_network: bool = False,
    allow_public_websocket: bool = False,
    confirm_personal_readonly_research: bool = False,
    confirm_region_eligible: bool = False,
    confirm_public_data_rights: bool = False,
    enable_hypothetical_paper_cycle: bool = False,
    public_rest_client=None, public_rest_clock=None,
    kline_session_factory=None, ticker_session_factory=None,
    kline_clock_args: dict | None = None,
    ticker_clock_args: dict | None = None,
    rest_warmup_filename: str | None = None,
    auto_capture_rest_warmup: bool = False,
    stop_requested: Callable[[], bool] | None = None,
    primary_progress: PaperPrimaryProgress | None = None,
    serialize_rest_with_history: bool=False,
    observe_public_risk_tiers: bool=False,
    observe_held_during_warmup: bool=False,
    reuse_local_history: bool=False,
) -> dict:
    """Complete D451 -> pinned J2 epoch -> D452 -> D449/D450 finite lease.

    A fresh, provisional N50 is selected before every lease. A matching
    membership preserves the previous J2 candle journal; a changed membership
    rotates cleanly and must warm up before new PAPER signals. Held PAPER
    positions are always loaded from the SAME AUTO4 journal independent of
    N50 membership. Never turns a test socket into a public-source claim.
    """
    from .j2_dynamic_public_n50_d451 import (
        capture_dynamic_public_n50, pin_dynamic_public_n50_epoch,
    )
    from .j2_j4_public_paper_cycle_d449 import PaperPublicCycleConfig
    from .j4_durable_paper_risk_d452 import build_dynamic_public_paper_cycle
    from .j2_local_warmup_d644 import LocalN50History,capture_local_n50
    if primary_progress is not None and type(primary_progress) is not PaperPrimaryProgress:
        raise DataValidationError("D579 typed progress required")
    def stage(name):
        if primary_progress is not None:
            primary_progress.enter(name)
    stage("admission")
    if type(observe_held_during_warmup) is not bool or (observe_held_during_warmup and
            (public_rest_client is not None or kline_session_factory is not None or ticker_session_factory is not None)):
        raise DataValidationError("D626 real-only held warmup observer")
    if type(serialize_rest_with_history) is not bool or (serialize_rest_with_history and public_rest_client is not None):
        raise DataValidationError("D624 real-only shared REST flag")
    if type(observe_public_risk_tiers) is not bool or (observe_public_risk_tiers and not serialize_rest_with_history):
        raise DataValidationError("D625 coordinated risk observation required")
    if type(reuse_local_history) is not bool or (reuse_local_history and (
            not auto_capture_rest_warmup or not serialize_rest_with_history
            or public_rest_client is not None or public_rest_clock is not None
            or kline_session_factory is not None or ticker_session_factory is not None)):
        raise DataValidationError("D644 real-only coordinated local history opt-in required")
    shared_rest={"serialize_rest_with_history":True} if serialize_rest_with_history else {}
    flags = (allow_public_network, allow_public_websocket,
             confirm_personal_readonly_research, confirm_region_eligible,
             confirm_public_data_rights, enable_hypothetical_paper_cycle)
    if any(type(v) is not bool for v in flags):
        raise DataValidationError("D450 explicit dynamic cycle switches invalid")
    if not all(flags):
        return _denied("six_explicit_paper_public_data_optins_required")
    if (type(config) is not PaperPublicCycleConfig
            or type(budget) is not DualPaperLeaseBudget
            or not isinstance(private_j2_directory, Path)
            or not isinstance(private_paper_directory, Path)
            or type(auto_capture_rest_warmup) is not bool
            or (auto_capture_rest_warmup and rest_warmup_filename is not None)):
        raise DataValidationError("D450 typed durable N50 PAPER run inputs required")
    check_paper_stop(stop_requested)
    handoff=None
    if observe_held_during_warmup:
        from .j4_held_warmup_handoff_d626 import start_held_warmup,persist_handoff
        handoff=start_held_warmup(paper_directory=private_paper_directory,
                                  ticker_budget=budget.ticker,parent_stop=stop_requested)
    try:
        stage("n50_capture")
        snapshot = capture_dynamic_public_n50(
            allow_public_network=True,
            confirm_personal_readonly_research=True,
            confirm_region_eligible=True,
            confirm_public_data_rights=True,
            client=public_rest_client, wall_ms=public_rest_clock,
            **shared_rest,
            **({"stop_requested": stop_requested} if stop_requested is not None else {}),
        )
        check_paper_stop(stop_requested)
        stage("epoch_pin")
        pinned = pin_dynamic_public_n50_epoch(
            snapshot=snapshot, private_j2_directory=private_j2_directory,
        )
        # The historical source must be independently captured and frozen
        # BEFORE the latest WebSocket-confirmed candle, not fetched on demand
        # during a time-critical PAPER decision.
        stage("rest_warmup")
        rest_history = None
        if auto_capture_rest_warmup:
            from .j2_rest_n50_history_d461 import capture_rest_n50_24h
            if (snapshot.ticker_received_ms % 3_600_000
                    > 3_600_000 - 180_000):
                raise DataGapError("D462 too late to prepare safe REST warmup before WS close")
            if config.research.entry_mode == "indicator_combo":
                history_hours = config.research.indicators.minimum_closed_bars(
                    config.research.features.quote_volume_period)
            else:
                history_hours = (
                    max(24, config.research.ema_cross_periods[-1] + 2,
                        config.research.features.quote_volume_period + 1)
                    if config.research.entry_mode == "ema_cross" else 24
                )
            capture=capture_local_n50 if reuse_local_history else capture_rest_n50_24h
            rest_history = capture(
                snapshot=snapshot, private_j2_directory=private_j2_directory,
                history_hours=history_hours,
                allow_public_network=True,
                confirm_personal_readonly_research=True,
                confirm_region_eligible=True,
                confirm_public_data_rights=True,
                **({"rolling_history":True} if reuse_local_history else {"client":public_rest_client,"wall_ms":public_rest_clock,
                    "resume_rate_limited_warmup":True}),
                **shared_rest,
                **({"stop_requested": stop_requested} if stop_requested is not None else {}),
            )
            if type(rest_history) is LocalN50History:
                import json
                print(json.dumps({"status":"d644_local_warmup_complete",
                    "historical_ws_symbols":len(rest_history.ws_symbols),
                    "historical_rest_symbols":50-len(rest_history.ws_symbols)-len(rest_history.rolled_symbols),
                    "historical_rolled_symbols":len(rest_history.rolled_symbols),
                    "history_hours":rest_history.history_hours,
                    "snapshot_rest_gets":rest_history.rest_gets,"rest_resumed":rest_history.rest_resumed,
                    "rejected_epochs":rest_history.rejected_epochs,"orders_sent":False},sort_keys=True),flush=True)
        elif rest_warmup_filename is not None:
            from .j2_rest_n50_history_d461 import (
                reopen_frozen_rest_n50_for_research,
            )
            rest_history = reopen_frozen_rest_n50_for_research(
                private_j2_directory=private_j2_directory,
                filename=rest_warmup_filename,
            )
            if (rest_history.scope_sha256 != pinned.selected.fingerprint_sha256
                    or rest_history.source_mode != pinned.selected.source_mode
                    or rest_history.window_end_ms !=
                       pinned.selected.ticker_received_ms // 3_600_000 * 3_600_000):
                raise DataValidationError("D462 frozen REST cohort does not match current WS research epoch")
        # The N50 REST snapshot may be 100s old after historical warmup.
        # Its contract fixture cannot be relabelled as recent. D463 refreshes
        # contract terms in a separate bounded GET worker only when candidate
        # PAPER symbols emerge, and requires a NEW quote after that GET.
        check_paper_stop(stop_requested)
        stage("contract_source")
        risk_home=None
        if observe_public_risk_tiers and rest_history is not None:
            from .j4_private_paper_ws_operator_d425 import _private_directory
            try:
                risk_home=_private_directory(private_paper_directory)/"d625-risk-evidence"
                risk_home.mkdir(mode=0o700,exist_ok=True)
                _private_directory(risk_home)
            except (DataValidationError,OSError):
                # Auxiliary risk evidence must not block the original stop path.
                risk_home=None
        contract_source = (
            AsyncPublicPaperContractTerms(
                snapshot=pinned.selected,
                max_age_ms=config.max_contract_age_ms,
                enable_public_contract_refresh=True,
                client=public_rest_client, wall_ms=public_rest_clock,
                **shared_rest,
                **({"risk_evidence_directory":risk_home} if risk_home is not None else {}),
            ) if rest_history is not None else None
        )
    finally:
        if handoff is not None:
            handoff.stop_and_join()
            persist_handoff(private_paper_directory,handoff)
    check_paper_stop(stop_requested)
    stage("paper_state_load")
    cycle, risk = build_dynamic_public_paper_cycle(
        snapshot=pinned.selected,
        closed_journal_path=pinned.closed_journal_path,
        private_paper_directory=private_paper_directory,
        config=config, historical_rest_warmup=rest_history,
        public_contract_source=contract_source,
    )
    if risk_home is not None and contract_source is not None:
        contract_source.queue_risk_symbols(cycle.monitored_symbols)
    if handoff is not None:
        handoff.begin_main(cycle.held_symbols)
        persist_handoff(private_paper_directory,handoff)
    stage("dual_streams")
    lease = run_finite_n50_paper_streams(
        cycle=cycle, scope=pinned.selected.scope,
        journal_path=pinned.closed_journal_path,
        budget=budget,
        allow_public_network=True, allow_public_websocket=True,
        confirm_personal_readonly_research=True,
        confirm_region_eligible=True, confirm_public_data_rights=True,
        enable_hypothetical_paper_cycle=True,
        kline_session_factory=kline_session_factory,
        ticker_session_factory=ticker_session_factory,
        kline_clock_args=kline_clock_args,
        ticker_clock_args=ticker_clock_args,
        risk_source=risk,
        public_contract_source=contract_source,
        **({"handoff_evidence":handoff} if handoff is not None else {}),
        **({"stop_requested": stop_requested} if stop_requested is not None else {}),
    )
    if handoff is not None:
        persist_handoff(private_paper_directory,handoff)
    tier_report={"status":"public_tier_reference_unavailable","orders_sent":False}
    if risk_home is not None:
        try:
            tier_report=risk.inspect_public_tier_reference(risk_home)
        except (DataGapError,DataValidationError,OSError,ValueError,TypeError,ArithmeticError,KeyError):
            tier_report={"status":"public_tier_reference_unavailable","orders_sent":False}
    return {
        **({"d625_tier_reference_at_lease_end":tier_report} if observe_public_risk_tiers else {}),
        **({"d626_held_warmup_handoff":handoff.report()} if handoff is not None else {}),
        "schema_version": "d450-dynamic-public-n50-paper-lease-v1",
        "status": lease["status"],
        "rolling_volume_selection": pinned.sanitized_report(),
        "dual_public_streams": lease,
        "marketwide_crypto_identity_verified": False,
        "public_feed_confirmed_24h_continuous": False,
        "preclosed_rest_history_warmup_enabled": (rest_history is not None and
            (type(rest_history) is not LocalN50History or rest_history.historical_ws_count<50*rest_history.history_hours)),
        "historical_rest_validated_closed_candles": (
            rest_history.history_hours * len(rest_history.series) -
            (rest_history.historical_ws_count if type(rest_history) is LocalN50History else 0)
            if rest_history else 0
        ),
        "historical_rest_digest_sha256": (
            rest_history.digest_sha256 if rest_history and type(rest_history) is not LocalN50History else None
        ),
        "historical_rest_window_end_ms": (
            rest_history.window_end_ms if rest_history and
            (type(rest_history) is not LocalN50History or rest_history.historical_ws_count<50*rest_history.history_hours) else None
        ),
        **({"historical_local_snapshot_sha256":rest_history.digest_sha256,
            "historical_local_ws_validated_closed_candles":rest_history.historical_ws_count,
            "historical_local_snapshot_rest_gets":rest_history.rest_gets}
           if type(rest_history) is LocalN50History else {}),
        "live_venue_liquidation_and_funding_verified": False,
        "orders_sent": False,
        "approved_for_live_use": False,
        "session_continues_after_return": False,
    }
