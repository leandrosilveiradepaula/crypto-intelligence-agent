"""D449: closed-kline and post-ACK ticker callbacks -> existing PAPER lifecycle.

This is a SINGLE owner-only event coordinator for an independently admitted,
mutable 1..50-contract Bybit research scope. It does not rank/verify the
marketwide N50, create sockets, send orders or accept private credentials.
J2 journal and AUTO2/AUTO4 remain the ONLY source of research/financial state.
The caller must connect D449 to the existing validated D386/WS supervisors.
"""
from __future__ import annotations

from collections import deque
from contextlib import ExitStack
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN, localcontext
from hashlib import sha256
import os
from pathlib import Path
import threading
import time
from typing import Callable

from .bybit_closed_stream_cache import HOUR_MS, OfflineReviewedStreamScope
from .bybit_public_ticker_state_d385 import BybitTickerQuote
from .j2_bybit_closed_research_bridge import (
    BybitClosedResearchSeries, read_bybit_closed_research_series,
)
from .j2_observed_bybit_research import evaluate_observed_bybit_research
from .j2_observed_paper_entry_d447 import (
    ObservedPaperEntryPolicy, reserve_observed_paper_entry,
)
from .j4_automatic_entry_materializer_d448 import (
    PaperEntryExitPolicy, arm_observed_paper_entry,
    materialize_observed_paper_entry, inspect_observed_open_recovery,
    validate_entry_runner, validate_entry_exit_lots,
)
from .paper_runner_trailing import PaperRunnerTrailPolicy
from .j4_private_paper_ws_operator_d425 import (
    _MANIFEST, _JOURNAL, _private_directory, _owner_file,
    exclusive_paper_operator_lock, load_private_paper_routes,
)
from .market_data import DataGapError, DataValidationError
from .j2_rest_n50_history_d461 import RestN50History
from .j2_local_warmup_d644 import LocalN50History
from .j2_rest_ws_causal_warmup_d462 import (
    CAUSAL_REJECTION_REASONS, CausalWarmupRejected,
    read_causal_rest_warmup_ws_cohort,
)
from .paper_causal_fill_d394 import _checked_market
from .paper_intrahour_quote_router_d391 import PaperIntrahourQuoteRouter, MAX_EVENTS, MAX_LEASE_EVENTS
from .paper_margin_preflight import (
    PaperLinearContractFixture, PaperMarginPreflightRequest,
)
from .paper_order_store import SQLitePaperOrderJournal, _TABLES as _ORDER_TABLES, _VERSION as _ORDER_VERSION
from .paper_position_inspection import _read_database
from .paper_position_reservations import SQLitePaperPositionJournal
from .paper_risk_gate import PaperRiskLimits, PaperRiskObservation
from .synthetic_entry_hypotheses import CompressionBreakoutConfig
from .synthetic_manual_exit_replay import _EXACT_CONTEXT, _utc_ms
from .synthetic_order_lifecycle import PaperOrderStatus, PaperVenue
from .synthetic_position_state import SyntheticLeverageSettings, SyntheticSide

_ORDER_FILE = "paper-orders.sqlite"
_MAX_OPEN = 4096
_MAX_COHORT = 50
_MARK_RETRY_MS = 1_000
_PENDING_MARK_RETRY_MS = 250
_MARK_RESNAPSHOT_FAILURES = 3


@dataclass(frozen=True)
class PaperPublicCycleConfig:
    """Current strategy/finance configuration, never inferred from a venue."""

    research: CompressionBreakoutConfig
    entry: ObservedPaperEntryPolicy
    exits: PaperEntryExitPolicy
    limits: PaperRiskLimits
    leverage: SyntheticLeverageSettings
    margin_quote: Decimal
    max_contract_age_ms: int = 30_000
    paper_demo_ignore_book_depth: bool = False
    runner_trailing: PaperRunnerTrailPolicy | None = None

    def __post_init__(self) -> None:
        if (type(self.research) is not CompressionBreakoutConfig
                or type(self.entry) is not ObservedPaperEntryPolicy
                or type(self.exits) is not PaperEntryExitPolicy
                or type(self.limits) is not PaperRiskLimits
                or type(self.leverage) is not SyntheticLeverageSettings
                or type(self.margin_quote) is not Decimal
                or not self.margin_quote.is_finite()
                or not Decimal("0.01") <= self.margin_quote <= Decimal("10000")
                or type(self.max_contract_age_ms) is not int
                or not 1 <= self.max_contract_age_ms <= 60_000
                or type(self.paper_demo_ignore_book_depth) is not bool):
            raise DataValidationError("D449 complete bounded PAPER policy required")
        validate_entry_runner(self.exits, self.runner_trailing)
        first = self.exits.tranches[0]
        if (self.entry.target_distance_bps != self.exits.target_distances_bps[0]
                or self.entry.stop_distance_bps != self.exits.stop_distance_bps
                or self.entry.first_tranche_fraction * Decimal(100) != first.percent
                or self.entry.entry_fee_bps != self.exits.entry_fee_bps
                or self.entry.exit_fee_bps != self.exits.exit_fee_bps
                or self.entry.entry_adverse_slippage_bps != self.exits.entry_adverse_slippage_bps
                or self.entry.exit_adverse_slippage_bps != self.exits.exit_adverse_slippage_bps):
            raise DataValidationError("D449 J2/J3/PAPER exit economic assumptions disagree")


@dataclass(frozen=True)
class _Candidate:
    symbol: str
    series: BybitClosedResearchSeries
    side: SyntheticSide
    relative_return_pct: Decimal
    quote_turnover: Decimal
    volume_intensity: Decimal


def _stable_intent(symbol: str, close_ms: int) -> str:
    value = "d447-observed-compression-bybit-v1|" + symbol + "|" + str(close_ms)
    return "fixture_observed_open_" + sha256(value.encode("ascii")).hexdigest()[:24]


def _effective_size(
    mark: Decimal, contract: PaperLinearContractFixture,
    config: PaperPublicCycleConfig,
) -> tuple[Decimal, Decimal] | None:
    """Never silently raise margin to satisfy lot step or market minimum."""
    if type(contract) is not PaperLinearContractFixture:
        raise DataValidationError("D449 public contract assumptions must be typed")
    with localcontext(_EXACT_CONTEXT):
        leverage = Decimal(config.leverage.for_new_positions)
        notional = config.margin_quote * leverage
        # Floor to the actual declared step (not just its decimal exponent).
        units = (notional / mark // contract.quantity_step_base) * contract.quantity_step_base
        if units <= 0:
            return None
        margin = units * mark / leverage
        # The configured margin is a CAP, not a minimum use threshold.
        # A coarse lot step may leave an honest, unused remainder. PRE11
        # independently enforces min size/notional and available leverage.
        if margin <= 0 or margin > config.margin_quote:
            return None
        return units, margin


def _read_observed_opens(path: Path):
    """Bounded, verified AUTO2 readback, NOT a second opening ledger."""
    from .paper_order_store import SQLitePaperOrderJournal
    with _read_database(path, _ORDER_TABLES, "paper_order_meta", _ORDER_VERSION) as conn:
        names = conn.execute(
            "SELECT intent_id FROM paper_order_intents WHERE effect='OPEN' "
            "AND intent_id LIKE 'fixture_observed_open_%' "
            "ORDER BY intent_id LIMIT ?", (_MAX_OPEN + 1,),
        ).fetchall()
        if len(names) > _MAX_OPEN:
            raise DataValidationError("D449 open intent inventory over bounded limit")
        items = []
        for row in names:
            entry = SQLitePaperOrderJournal._checked_entry(conn, row["intent_id"])
            if not entry.intent.intent_id.startswith("fixture_observed_open_"):
                raise DataValidationError("D449 wrong observed PAPER intent")
            items.append(entry)
        return tuple(items)


class _FairCycleLock:
    """FIFO admission to the existing reentrant, single-writer cycle lock.

    A hot ticker must not repeatedly overtake an already waiting durable
    close. No event, risk check, journal write or callback is moved outside
    the serialized region. Reentrant calls by the current owner remain safe.
    """
    def __init__(self):
        self._condition = threading.Condition(threading.Lock())
        self._owner = None
        self._depth = 0
        self._waiters = deque()

    def __enter__(self):
        ident = threading.get_ident()
        with self._condition:
            if self._owner == ident:
                self._depth += 1
                return self
            ticket = object()
            self._waiters.append(ticket)
            try:
                self._condition.wait_for(
                    lambda: self._owner is None and self._waiters[0] is ticket)
            except BaseException:
                self._waiters.remove(ticket)
                self._condition.notify_all()
                raise
            self._waiters.popleft()
            self._owner = ident
            self._depth = 1
        return self

    def __exit__(self, exc_type, exc, tb):
        with self._condition:
            if self._owner != threading.get_ident() or self._depth <= 0:
                raise RuntimeError("D632 unowned PAPER cycle lock")
            self._depth -= 1
            if self._depth == 0:
                self._owner = None
                self._condition.notify_all()


class PublicPaperCycle:
    """Route all held exits first; only then admit NEW PAPER entries.

    Supply risk observations from an EXPLICIT independent PAPER risk source:
    an omitted/stale or fabricated account snapshot must not default to zero.
    All methods are synchronous and lock-protected for dual public feeds.
    """

    def __init__(
        self, *, scope: OfflineReviewedStreamScope,
        closed_journal_path: Path, private_paper_directory: Path,
        config: PaperPublicCycleConfig,
        contract_for_quote: Callable[[BybitTickerQuote], PaperLinearContractFixture],
        risk_for_quote: Callable[[BybitTickerQuote], PaperRiskObservation],
        historical_rest_warmup: RestN50History | LocalN50History | None = None,
    ):
        if (type(scope) is not OfflineReviewedStreamScope
                or not 1 <= len(scope.contracts) <= _MAX_COHORT
                or "BTCUSDT" not in {m.symbol for m in scope.contracts}
                or len({m.symbol for m in scope.contracts}) != len(scope.contracts)
                or type(config) is not PaperPublicCycleConfig
                or not isinstance(closed_journal_path, Path)
                or not isinstance(private_paper_directory, Path)
                or not callable(contract_for_quote) or not callable(risk_for_quote)
                or (historical_rest_warmup is not None
                    and (type(historical_rest_warmup) not in (RestN50History,LocalN50History)
                         or historical_rest_warmup.scope_sha256 != scope.registry_sha256
                         or historical_rest_warmup.snapshot_file is None))):
            raise DataValidationError("D449 typed independent public cohort and PAPER inputs required")
        self._home = _private_directory(private_paper_directory)
        if (closed_journal_path.resolve(strict=True) == (self._home / _ORDER_FILE).resolve(strict=False)
                or closed_journal_path.resolve(strict=True) == (self._home / _JOURNAL).resolve(strict=False)
                or any(p.startswith("j1-") for p in self._home.parts)):
            raise DataValidationError("D449 J2 and PAPER must be isolated from J1")
        self._closed = closed_journal_path
        self._scope = scope
        self._rest_warmup = historical_rest_warmup
        self._symbols = frozenset(m.symbol for m in scope.contracts)
        self._config = config
        self._contract = contract_for_quote
        self._risk = risk_for_quote
        self._lock = _FairCycleLock()
        self._closes: dict[str, tuple[int, int]] = {}
        self._close_repair_requested = False
        self._ranked: tuple[_Candidate, ...] = ()
        self._prepared_close_ms: int | None = None
        self._rest_join_retry_at_ms = 0
        self._attempted: set[str] = set()
        self._mark_retry_at_ms: dict[str, int] = {}
        self._pending: dict[str, str] = {}
        self._router: PaperIntrahourQuoteRouter | None = None
        self._router_event_budget = MAX_EVENTS
        self._local_paper_positions = False  # only the durable dynamic builder opts in
        self._counts: dict[str, int] = {}
        self._risk_diagnostics: dict[str,int] = {}
        self._mark_missing_streak = 0
        self._pending_mark_retry_at_ms: dict[str, int] = {}
        self._held_mark_snapshot_requested = False
        # Reuse existing durable order/position files. A bare coordinator
        # never initializes an account, credentials, or N50 ranking service.
        for filename in (_ORDER_FILE, _JOURNAL):
            target = self._home / filename
            if not target.exists() and not target.is_symlink():
                directory_fd = os.open(
                    self._home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                )
                try:
                    fd = os.open(
                        filename, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                        0o600, dir_fd=directory_fd,
                    )
                    os.close(fd)
                finally:
                    os.close(directory_fd)
            # Reject unsafe existing files: no relaxing chmod on someone
            # else's journal and no symlink or surprise hard link.
            fd = _owner_file(self._home, filename)
            os.close(fd)
        self._orders = SQLitePaperOrderJournal(self._home / _ORDER_FILE)
        self._positions = SQLitePaperPositionJournal(self._home / _JOURNAL)
        self._reload_held()
        self.recover_observed_openings()

    @property
    def held_symbols(self) -> frozenset[str]:
        """Only remaining routed PAPER positions, not the research universe."""
        with self._lock:
            return self._router.monitored_symbols if self._router else frozenset()

    @property
    def monitored_symbols(self) -> frozenset[str]:
        """Ticker subscriptions: the current scope PLUS held/pending assets."""
        with self._lock:
            held = self._router.monitored_symbols if self._router else frozenset()
            return self._symbols | held | frozenset(self._pending)

    def _count(self, name: str) -> None:
        self._counts[name] = self._counts.get(name, 0) + 1

    def configure_held_lease_budget(self, max_events: int) -> None:
        """D450 sets the actual bounded ticker frame budget before callbacks."""
        if type(max_events) is not int or not 1 <= max_events <= MAX_LEASE_EVENTS:
            raise DataValidationError("D570 invalid held lease budget")
        with self._lock:
            if self._router is not None:
                self._router.configure_lease_budget(max_events)
            self._router_event_budget = max_events

    def _reload_held(self) -> None:
        manifest = self._home / _MANIFEST
        previous = self._router
        router = (
            load_private_paper_routes(
                self._home, enable_hypothetical_exit_fills=True,
                max_events=self._router_event_budget,
            ) if manifest.exists() or manifest.is_symlink() else None
        )
        if previous is not None and router is not None:
            router.inherit_market_session(previous)
        self._router = router

    def recover_observed_openings(self) -> None:
        """After restart, continue ONLY previously armed PAPER strategies.

        A crash between AUTO2 reservation and strategy arming leaves an
        unarmed PENDING entry: fail closed; never invent a new stop or
        sidecar with possibly changed user settings.
        """
        with self._lock:
            for entry, verified in inspect_observed_open_recovery(self._home):
                if verified == "paper_closed_position_already_archived":
                    self._count("recovered_archived_position")
                    continue
                if verified == "paper_position_routed_for_continuous_held_monitor":
                    # The manifest was already loaded and all immutable
                    # registration facts rechecked in the bounded RO pass.
                    self._count("recovered_position")
                    continue
                if verified is not None:
                    raise DataValidationError("D634 unknown verified recovery state")
                try:
                    # D448 verifies strategy, exact receipt and existing AUTO2.
                    result = materialize_observed_paper_entry(
                        private_paper_directory=self._home,
                        intent_id=entry.intent.intent_id,
                        quote=None, as_of_ms=max(
                            entry.intent.created_at_ms, entry.snapshot.as_of_ms,
                            time.time_ns() // 1_000_000,
                        ), enable_hypothetical_open_fill=True,
                        allow_expired_unarmed_recovery=True,
                    )
                except DataValidationError:
                    # Missing/corrupt strategy is a BLOCKER, not a reason to
                    # send anything, bypass health or guess protections.
                    raise
                if result["status"] == "await_post_latency_bbo":
                    self._pending[entry.intent.symbol] = entry.intent.intent_id
                elif result["status"] == "paper_position_routed_for_continuous_held_monitor":
                    self._reload_held()
                    self._count("recovered_position")
                elif result["status"] == "paper_closed_position_already_archived":
                    # Immutable history is not a held position. In particular
                    # do not reload/re-add an old symbol during recovery.
                    self._count("recovered_archived_position")
                elif result["status"] == "paper_open_expired_cancelled":
                    self._count("recovered_expired_paper_open")
                    if result.get("plan_absent") is True:
                        self._count("paper_expired_unarmed_open_cancelled")
                else:
                    raise DataValidationError("D449 unknown recovered OPEN state")

    def on_confirmed_close(self, *, symbol: str, open_ms: int, received_ms: int) -> str:
        """Call ONLY after D386/J2's proven post-ACK journal append callback."""
        with self._lock:
            if (symbol not in self._symbols or type(open_ms) is not int
                    or open_ms % HOUR_MS or type(received_ms) is not int
                    or received_ms < open_ms + HOUR_MS
                    or received_ms > open_ms + HOUR_MS + 120_000):
                raise DataValidationError("D449 untrusted confirmed close callback")
            before = self._closes.get(symbol)
            if before is not None and open_ms < before[0]:
                raise DataGapError("D449 old close cannot regress cohort")
            if before is not None and open_ms == before[0]:
                return "duplicate_closed_hour_no_effect"
            self._closes[symbol] = (open_ms, received_ms)
            self._ranked = ()
            self._prepared_close_ms = None
            self._rest_join_retry_at_ms = 0
            self._attempted.clear()
            self._mark_retry_at_ms.clear()
            self._count("confirmed_close_observed")
            return "confirmed_close_buffered"

    def claim_missing_close_repair(self, now_ms: int) -> bool:
        """One bounded transport retry, not a replacement candle or signal.

        Only the already pinned, full N50 warmup's next hour is eligible.
        Existing post-ACK close receipts stay intact across the reconnect.
        No retries for mixed hours, zero receipts, a complete cohort, or
        expired entry age. D450 owns socket/session/frame/time limits.
        """
        history = self._rest_warmup
        if history is None or len(self._symbols) != 50 or type(now_ms) is not int:
            return False
        end = history.window_end_ms + HOUR_MS
        # Allow the provider's close burst and validation queue to settle.
        # Keep enough original signal age for the existing reconnect delay.
        age = now_ms - end
        if not 8_000 <= age <= min(112_000, self._config.entry.max_signal_age_ms-8_000):
            return False
        with self._lock:
            if (self._close_repair_requested or self._prepared_close_ms is not None
                    or not 0 < len(self._closes) < len(self._symbols)
                    or any(op != history.window_end_ms or receipt > now_ms
                           for op,receipt in self._closes.values())
                    or now_ms-max(receipt for _,receipt in self._closes.values()) < 2_000):
                return False
            self._close_repair_requested = True
            return True

    def _preparation_abstention(self, status: str, reason: str) -> str:
        # Presence flags, not a counter per ticker. A busy market must not
        # inflate the number of failed cohorts or persist provider error text.
        self._counts.setdefault(reason, 1)
        return status

    def _prepare(self, *, now_ms: int) -> str:
        if self._prepared_close_ms is not None:
            return "same_cohort"
        # All 1..50 *independently admitted* members must be from ONE close
        # epoch; no partial scope may bootstrap a fresh entry.
        if set(self._closes) != self._symbols:
            return self._preparation_abstention("closed_cohort_incomplete",
                "cohort_waiting_for_closes_seen")
        opens = {event[0] for event in self._closes.values()}
        if len(opens) != 1:
            return self._preparation_abstention("closed_cohort_mixed_hours",
                "cohort_mixed_hours_seen")
        close = next(iter(opens)) + HOUR_MS - 1
        if not 0 < now_ms - close <= self._config.entry.max_signal_age_ms:
            return self._preparation_abstention("closed_cohort_stale",
                "cohort_stale_seen")
        self._counts.setdefault("cohort_preparation_attempted", 1)
        joined_cohort = None
        if self._rest_warmup is not None:
            # Failed immutable joins must not re-decode 50 histories on every
            # ticker. Retry only after 1s, with the same existing age gate.
            # Pending fills and held exits are handled BEFORE this method.
            if now_ms < self._rest_join_retry_at_ms:
                return "closed_history_incomplete"
            try:
                joined_cohort = read_causal_rest_warmup_ws_cohort(
                    history=self._rest_warmup, scope=self._scope,
                    journal_path=self._closed, open_ms=close+1-HOUR_MS,
                    receipts={s: event[1] for s, event in self._closes.items()},
                )
            except (DataGapError, DataValidationError) as exc:
                self._rest_join_retry_at_ms = now_ms + 1000
                if isinstance(exc, CausalWarmupRejected) and exc.reason in CAUSAL_REJECTION_REASONS:
                    self._counts.setdefault("cohort_join_" + exc.reason + "_seen", 1)
                return self._preparation_abstention(
                    "closed_history_incomplete", "cohort_rest_ws_join_rejected_seen")
        studies = {}
        for symbol in sorted(self._symbols):
            try:
                if joined_cohort is not None:
                    series = joined_cohort[symbol].series
                else:
                    series = read_bybit_closed_research_series(
                        self._closed, scope=self._scope, symbol=symbol,
                        decision_at_ms=close + 1, as_of_ms=now_ms,
                    )
            except (DataGapError, DataValidationError):
                return self._preparation_abstention("closed_history_incomplete",
                    "cohort_rest_ws_join_rejected_seen" if self._rest_warmup is not None
                    else "cohort_ws_history_rejected_seen")
            try:
                observed = evaluate_observed_bybit_research(
                    series, config=self._config.research, decision_at_ms=close + 1,
                    close_safety_ms=1,
                    allow_causal_rest_ws_warmup=self._rest_warmup is not None,
                )
            except (DataGapError, DataValidationError):
                return self._preparation_abstention("closed_history_incomplete",
                    "cohort_indicator_evaluation_rejected_seen")
            if series.candles[-1].close_time_ms != close:
                return self._preparation_abstention("last_closed_bar_mismatch",
                    "cohort_last_bar_mismatch_seen")
            studies[symbol] = (series, observed)
        btc = studies["BTCUSDT"][0].candles
        with localcontext(_EXACT_CONTEXT):
            btc_return = (btc[-1].close / btc[-24].open - 1) * 100
            candidates: list[_Candidate] = []
            technical = rejected_relative = 0
            for symbol, (series, study) in studies.items():
                if symbol == "BTCUSDT" or not study.hypotheses:
                    continue
                technical += 1
                h = study.hypotheses[0]
                bars = series.candles
                relative = (bars[-1].close / bars[-24].open - 1) * 100 - btc_return
                if ((h.side is SyntheticSide.LONG and relative <= 0)
                        or (h.side is SyntheticSide.SHORT and relative >= 0)):
                    rejected_relative += 1
                    continue
                candidates.append(_Candidate(
                    symbol, series, h.side, relative,
                    sum((x.quote_volume for x in bars[-24:]), Decimal(0)),
                    h.quote_volume_to_prior_mean,
                ))
            candidates.sort(key=lambda c: (
                -abs(c.relative_return_pct), -c.volume_intensity,
                -c.quote_turnover, c.symbol,
            ))
        self._ranked = tuple(candidates)
        self._prepared_close_ms = close
        self._count("cohort_researched")
        # Only completed, fully validated cohorts contribute these counts.
        for name, count in (("cohort_technical_hypotheses", technical),
                            ("cohort_btc_relative_rejections", rejected_relative)):
            self._counts[name] = self._counts.get(name, 0) + count
        return "cohort_ready"

    def on_public_quote(self, quote: BybitTickerQuote) -> str:
        """D385 post-ACK ticker. EXIT reservations precede all new openings."""
        with self._lock:
            _checked_market(quote)
            if quote.symbol not in self.monitored_symbols:
                return "noncohort_quote_ignored"
            # This path is called only from validated D385 post-ACK callbacks.
            # Exchange-clock freshness is not replaced by receipt freshness.
            if quote.received_at_ms - quote.exchange_at_ms > 3_000:
                return "stale_exchange_quote_abstain"
            if self._router is not None and quote.symbol in self._router.monitored_symbols:
                lock = exclusive_paper_operator_lock(self._home)
                try:
                    try:
                        self._router.process(quote)
                    except DataGapError:
                        # A reconnect may replay an older exchange timestamp
                        # after the new WS ACK. This quote is noncausal and
                        # must NOT reserve an exit, but it must not tear down
                        # all 50 public subscriptions either. Financial
                        # validation/other unexpected errors still fail closed.
                        self._count("held_quote_noncausal_abstained")
                        return "held_quote_noncausal_abstained"
                finally:
                    os.close(lock)
                self._count("held_exit_quote_processed")
            # A pending opening was already screened at a PREVIOUS quote.
            # It may fill only after the explicit D448 latency and rechecks.
            pending_id = self._pending.get(quote.symbol)
            if pending_id is not None:
                if quote.received_at_ms < self._pending_mark_retry_at_ms.get(quote.symbol, 0):
                    return "paper_pending_mark_retry_deferred"
                outcome = materialize_observed_paper_entry(
                    private_paper_directory=self._home,
                    intent_id=pending_id, quote=quote,
                    as_of_ms=quote.received_at_ms,
                    enable_hypothetical_open_fill=True,
                    paper_demo_ignore_book_depth=self._config.paper_demo_ignore_book_depth,
                    concurrent_risk_source=self._risk if self._local_paper_positions else None,
                    concurrent_risk_limits=self._config.limits if self._local_paper_positions else None,
                )
                if outcome["status"] == "paper_position_routed_for_continuous_held_monitor":
                    del self._pending[quote.symbol]
                    self._pending_mark_retry_at_ms.pop(quote.symbol, None)
                    self._clear_mark_snapshot_request()
                    self._reload_held()
                    self._count("paper_position_created")
                elif outcome["status"] == "paper_open_expired_cancelled":
                    del self._pending[quote.symbol]
                    self._pending_mark_retry_at_ms.pop(quote.symbol, None)
                    self._count("paper_open_expired_cancelled")
                else:
                    self._count(outcome["status"])
                    details = outcome.get("d639_risk_diagnostics",())
                    self._count_risk_diagnostics(details)
                    if any(k in details for k in ("fill_held_mark_missing", "fill_candidate_mark_missing")):
                        self._pending_mark_retry_at_ms[quote.symbol] = quote.received_at_ms + _PENDING_MARK_RETRY_MS
                return outcome["status"]
            if quote.symbol not in self._symbols:
                return "held_only_quote_processed"
            state = self._prepare(now_ms=quote.received_at_ms)
            if state not in ("same_cohort", "cohort_ready"):
                return state
            candidates = [c for c in self._ranked if c.symbol == quote.symbol]
            if not candidates or quote.symbol in self._attempted:
                return "no_new_paper_candidate"
            candidate = candidates[0]
            # Do not request contract refresh or read the position ledger for
            # an expired signal. D447 remains the authoritative final check.
            # Held exits and existing pending fills above are independent of
            # this new-entry window.
            decision = candidate.series.candles[-1].close_time_ms + 1
            if quote.received_at_ms - decision > self._config.entry.max_signal_age_ms:
                self._attempted.add(quote.symbol)
                self._mark_retry_at_ms.pop(quote.symbol, None)
                self._count("paper_candidate_window_expired")
                return "observed_ticker_or_signal_stale"
            if (quote.exchange_at_ms < decision
                    or quote.received_at_ms < quote.exchange_at_ms
                    or quote.received_at_ms - quote.exchange_at_ms > self._config.entry.max_quote_age_ms):
                # A delayed/pre-close observation is not a final rejection
                # of the signal; only a subsequent causal BBO may proceed.
                self._counts.setdefault("paper_candidate_quote_clock_wait_seen", 1)
                return "paper_candidate_quote_clock_wait"
            if quote.received_at_ms < self._mark_retry_at_ms.get(quote.symbol, 0):
                return "paper_candidate_mark_retry_deferred"
            self._mark_retry_at_ms.pop(quote.symbol, None)
            if self._local_paper_positions and self._pending:
                # One in-flight entry, not one held position. Defer without
                # consuming the other candidate's attempt for this cohort.
                self._counts.setdefault("paper_other_open_pending_seen", 1)
                return "paper_other_open_pending"
            self._attempted.add(quote.symbol)
            try:
                contract = self._contract(quote)
            except DataGapError:
                # D463: an asynchronous PUBLIC contract refresh was queued.
                # No intent/sidecar has been written, so a later, newer BBO
                # can retry only after the unchanged 0600 contract is fresh.
                self._attempted.discard(quote.symbol)
                self._count("public_contract_refresh_pending")
                return "public_contract_refresh_pending"
            except DataValidationError:
                self._count("paper_contract_unavailable")
                return "public_contract_or_paper_risk_unavailable"
            self._count("paper_contract_ready")
            # Serialize risk readback + reservation with other owner PAPER actions.
            # AUTO2 still checks its own lock; no cross-file atomicity claim.
            with ExitStack() as owner_guard:
                if self._local_paper_positions:
                    owner_guard.callback(os.close, exclusive_paper_operator_lock(self._home))
                try:
                    risk = self._risk(quote)
                except (DataGapError, DataValidationError) as exc:
                    from .j4_durable_paper_risk_d452 import PaperRiskUnavailable
                    self._count("paper_risk_unavailable")
                    if isinstance(exc, PaperRiskUnavailable):
                        self._count(exc.reason)
                        self._count_risk_diagnostics(exc.diagnostic_counters("admission"))
                        if (self._local_paper_positions
                                and exc.reason == "paper_risk_mark_coverage_missing"):
                            # The durable ledger has not been modified. A
                            # temporarily absent/stale held mark is not a
                            # permanent economic veto. Re-read the WHOLE
                            # risk snapshot on a later causal quote, at most
                            # once per second and within the original age.
                            self._attempted.discard(quote.symbol)
                            self._mark_retry_at_ms[quote.symbol] = quote.received_at_ms + _MARK_RETRY_MS
                            self._count("paper_candidate_mark_retry_scheduled")
                    return "public_contract_or_paper_risk_unavailable"
                if (type(contract) is not PaperLinearContractFixture
                        or type(risk) is not PaperRiskObservation
                        or contract.symbol != quote.symbol
                        or risk.symbol != quote.symbol
                        or contract.venue is not PaperVenue.BYBIT_V5):
                    raise DataValidationError("D449 forged public contract or PAPER risk")
                self._count("paper_risk_observation_ready")
                self._clear_mark_snapshot_request()
                if risk.realized_loss_today_quote >= self._config.limits.max_realized_loss_today_quote:
                    self._count("paper_risk_daily_loss_limit_seen")
                size = _effective_size(quote.mark_price, contract, self._config)
                if size is None:
                    self._count("configured_margin_does_not_fit_contract_lot")
                    return "configured_margin_does_not_fit_contract_lot"
                qty, effective_margin = size
                try:
                    validate_entry_exit_lots(self._config.exits, qty)
                except (DataValidationError, ArithmeticError):
                    # Never reserve an OPEN whose exact configured partials
                    # cannot be represented. No rounding, margin increase or
                    # policy change; other symbols remain eligible.
                    self._count("paper_exit_lot_incompatible")
                    return "paper_exit_lot_incompatible"
                receipt = PaperMarginPreflightRequest(
                    self._config.leverage, effective_margin, contract,
                    self._config.max_contract_age_ms,
                )
                expected_intent = _stable_intent(
                    quote.symbol, candidate.series.candles[-1].close_time_ms,
                )
                self._count("paper_entry_screen_attempted")
                try:
                    result = reserve_observed_paper_entry(
                        candidate.series, config=self._config.research,
                        quote=quote, observation=risk, limits=self._config.limits,
                        margin=receipt, policy=self._config.entry,
                        requested_units=qty, journal=self._orders,
                        position_journal_path=self._home / _JOURNAL,
                        now_ms=quote.received_at_ms,
                        allow_hypothetical_paper_open=True,
                        allow_causal_rest_ws_warmup=self._rest_warmup is not None,
                        allow_routed_paper_positions=self._local_paper_positions,
                    )
                except DataValidationError:
                    # A crash between AUTO2 and sidecar might leave a PENDING.
                    # Never re-arm an unknown policy; report as unresolved.
                    self._count("paper_entry_replay_or_validation_blocked")
                    return "paper_entry_replay_or_validation_blocked"
            if result.status != "paper_open_intent_reserved_only":
                self._count(result.status)
                for prefix, category in (
                    ("paper_margin_denied_", "paper_entry_margin_denied"),
                    ("paper_health_denied_", "paper_entry_health_denied"),
                    ("paper_risk_denied_", "paper_entry_risk_denied"),
                ):
                    if result.status.startswith(prefix):
                        self._count(category)
                        break
                return result.status
            if result.intent_id != expected_intent:
                raise DataValidationError("D449 noncanonical observed entry identity")
            armed = arm_observed_paper_entry(
                private_paper_directory=self._home,
                intent_id=result.intent_id, policy=self._config.exits,
                allow_paper_entry_strategy=True,
                **({"runner_trailing": self._config.runner_trailing}
                   if self._config.runner_trailing is not None else {}),
            )
            if armed["status"] != "paper_entry_plan_armed":
                raise DataValidationError("D449 strategy not durable after OPEN")
            self._pending[quote.symbol] = result.intent_id
            self._count("paper_open_pending_armed")
            return "paper_open_pending_armed"

    def on_ticker_session_reset(self) -> None:
        """D386 reconnect: invalidate ephemeral venue sequence context."""
        with self._lock:
            if self._router is not None:
                self._router.begin_new_market_session()

    def _count_risk_diagnostics(self,keys):
        from .j4_durable_paper_risk_d452 import D639_RISK_COUNTERS
        if (type(keys) is not tuple or len(keys)!=len(set(keys))
                or any(k not in D639_RISK_COUNTERS for k in keys)):
            raise DataValidationError("D639 unexpected risk diagnostic")
        missing = False
        for key in keys:
            self._risk_diagnostics[key]=self._risk_diagnostics.get(key,0)+1
            if key in ("admission_held_mark_missing", "fill_held_mark_missing",
                       "admission_candidate_mark_missing", "fill_candidate_mark_missing"):
                missing = True
        if missing:
            self._mark_missing_streak += 1
            if self._mark_missing_streak >= _MARK_RESNAPSHOT_FAILURES:
                self._held_mark_snapshot_requested = True

    def _clear_mark_snapshot_request(self):
        self._mark_missing_streak = 0
        self._held_mark_snapshot_requested = False

    def consume_held_mark_snapshot_request(self):
        """Request a fresh public snapshot for missing marks, without altering positions."""
        with self._lock:
            # Do not discard all healthy quotes while an OPEN is awaiting its
            # fill. Keep the request and let the existing ticker session recover.
            if self._pending:
                return False
            requested = self._held_mark_snapshot_requested
            self._held_mark_snapshot_requested = False
            if requested:
                self._mark_missing_streak = 0
            return requested

    def sanitized_report(self) -> dict:
        from .j4_durable_paper_risk_d452 import D639_RISK_COUNTERS
        with self._lock:
            return {
                "schema_version": "j2-j4-provisional-n50-paper-cycle-d449-v1",
                "mode": "public_data_unverified_paper_only",
                "research_cohort_contracts": len(self._symbols),
                "research_cohort_complete":
                    set(self._closes) == self._symbols
                    and len({x[0] for x in self._closes.values()}) == 1,
                "last_researched_closed_ms": self._prepared_close_ms,
                "eligible_relative_btc_hypotheses": len(self._ranked),
                "research_profile": (
                    self._config.research.entry_mode
                    if self._config.research.entry_mode != "breakout"
                    else "experimental_paper_relaxed_breakout"
                    if self._config.research.experimental_paper_relaxation
                    else "strict_compression_breakout"
                ),
                "pending_paper_open_count": len(self._pending),
                "held_paper_contract_count":
                    len(self._router.monitored_symbols) if self._router else 0,
                "event_counts": dict(sorted(self._counts.items())),
                "risk_diagnostics_d639":{k:self._risk_diagnostics.get(k,0)
                                         for k in sorted(D639_RISK_COUNTERS)},
                "historical_rest_warmup_enabled": (self._rest_warmup is not None and
                    (type(self._rest_warmup) is not LocalN50History or self._rest_warmup.historical_ws_count<50*self._rest_warmup.history_hours)),
                **({"historical_local_warmup_enabled":True} if type(self._rest_warmup) is LocalN50History else {}),
                "paper_demo_depth_assumption_enabled": self._config.paper_demo_ignore_book_depth,
                "marketwide_n50_independently_verified": False,
                "financial_backtest_approved": False,
                "real_fills_verified": False,
                "exchange_stops_installed": False,
                "source_authenticated": False,
                "no_automatic_live_trading": True,
                "orders_sent": False, "approved_for_live_use": False,
            }
