"""D452: real local AUTO2/AUTO4 PAPER risk state, no invented account balance.

RO snapshots replay ALL order/position journals via canonical validators,
verify opening identity/receipt and derive pending count and gross exposure
from fresh PUBLIC mark observations. A prior hypothetical fill without priced immutable evidence is NOT proof of
zero realized loss. D568 explicitly permits a conditional pre-funding daily
budget in the public PAPER-only path; all unpriced or inconsistent data block.
Held exits remain independently serviced by the D449/D391 quote router.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, localcontext
import os
import stat
from pathlib import Path
import threading

from .bybit_public_ticker_state_d385 import BybitTickerQuote, BybitPublicTickerBook, causal_mark_clock
from .j4_private_paper_ws_operator_d425 import (
    _JOURNAL, _private_directory, _owner_file,
)
from .market_data import DataGapError, DataValidationError
from .j4_paper_conditional_pnl_d454 import _conditional_daily_cashflow_from_checked_record
from .paper_causal_fill_d394 import _checked_market
from .paper_open_health import _checked_order_entries, _checked_single_pending_open
from .paper_operator_kill_switch import _read_locked
from .paper_order_store import (
    _TABLES as _ORDER_TABLES, _VERSION as _ORDER_VERSION,
)
from .paper_position_inspection import _crosscheck_opening_from_snapshot, _read_database
from .paper_position_reservations import (
    SQLitePaperPositionJournal, _TABLES as _POSITION_TABLES,
    _VERSION as _POSITION_VERSION, _balance,
)
from .paper_risk_gate import PaperRiskObservation
from .j4_portfolio_budget_d629 import PortfolioBudgetPolicy, ReferencePortfolioState, build_reference_state
from .synthetic_manual_exit_replay import _EXACT_CONTEXT
from .synthetic_order_lifecycle import (
    PaperOrderEffect, PaperOrderIntent, PaperOrderStatus, PaperVenue,
)

_ORDER_FILE = "paper-orders.sqlite"
_MAX_ROWS = 4096

PAPER_RISK_UNAVAILABLE_REASONS = frozenset((
    "paper_risk_mark_coverage_missing",
    "paper_risk_legacy_loss_guard",
    "paper_risk_conditional_loss_unavailable",
))


# New diagnostic keys live outside D509's frozen legacy event whitelist.
# They count attempts, not unique symbols, orders, or trading opportunities.
_MARK_DETAILS = ("candidate_mark_missing", "held_mark_missing",
                 "portfolio_reference_unavailable", "mark_reason_unspecified")
D639_RISK_COUNTERS = frozenset(
    f"{stage}_{detail}" for stage in ("admission","fill")
    for detail in _MARK_DETAILS+("full_replay_avoided",)
)


def bounded_risk_diagnostics(value):
    """Only fixed aggregate integer counters can reach the private receipt."""
    if (type(value) is not dict or set(value)!=D639_RISK_COUNTERS
            or any(type(n) is not int or not 0<=n<=5_000_000 for n in value.values())):
        return None
    for stage in ("admission","fill"):
        if value[stage+"_full_replay_avoided"]>value[stage+"_candidate_mark_missing"]:
            return None
    return dict(sorted(value.items()))


class PaperRiskUnavailable(DataGapError):
    """Bounded, non-sensitive reason for a local PAPER risk abstention."""

    def __init__(self, reason: str, *, mark_detail=None, replay_skipped=False):
        if (reason not in PAPER_RISK_UNAVAILABLE_REASONS
                or type(replay_skipped) is not bool
                or (mark_detail is not None and
                    (reason!="paper_risk_mark_coverage_missing" or mark_detail not in _MARK_DETAILS))
                or (replay_skipped and mark_detail!="candidate_mark_missing")):
            raise DataValidationError("D639 invalid risk reason or diagnostic")
        self.reason = reason
        self.mark_detail = mark_detail
        self.replay_skipped = replay_skipped
        super().__init__(reason)

    def diagnostic_counters(self,stage):
        if stage not in ("admission","fill"):
            raise DataValidationError("D639 invalid admission stage")
        if self.reason!="paper_risk_mark_coverage_missing":
            return ()
        keys=(stage+"_"+(self.mark_detail or "mark_reason_unspecified"),)
        return keys+(stage+"_full_replay_avoided",) if self.replay_skipped else keys


@dataclass(frozen=True)
class DurablePaperRiskSnapshot:
    """Gross exposure is local PAPER only, NEVER exchange account exposure."""

    symbol_exposure_quote: Decimal
    portfolio_exposure_quote: Decimal
    pending_open_orders: int
    unreconciled_open_exists: bool
    kill_switch_active: bool
    filled_open_count: int
    filled_exit_count: int
    mark_coverage_complete: bool
    realized_loss_known_zero: bool
    conditional_daily_loss_enabled: bool = False
    conditional_daily_loss_quote: Decimal | None = None
    portfolio_reference: ReferencePortfolioState | None = None
    mark_coverage_detail: str | None = None

    def sanitized_report(self) -> dict[str, object]:
        return {
            "schema_version": "d452-local-paper-risk-snapshot-v1",
            "status": "local_paper_journals_replayed_unverified",
            "symbol_exposure_quote": format(self.symbol_exposure_quote, "f"),
            "portfolio_exposure_quote": format(self.portfolio_exposure_quote, "f"),
            "pending_open_orders": self.pending_open_orders,
            "unreconciled_open_exists": self.unreconciled_open_exists,
            "kill_switch_active": self.kill_switch_active,
            "filled_open_count": self.filled_open_count,
            "filled_exit_count": self.filled_exit_count,
            "market_mark_coverage_complete": self.mark_coverage_complete,
            "realized_loss_known_zero": self.realized_loss_known_zero,
            "conditional_daily_loss_enabled": self.conditional_daily_loss_enabled,
            "conditional_daily_loss_before_funding_quote": (
                None if self.conditional_daily_loss_quote is None
                else format(self.conditional_daily_loss_quote, "f")),
            "funding_settlement_verified": False,
            "venue_account_authenticated": False,
            "financial_pnl_verified": False,
            "orders_sent": False,
            "approved_for_live_use": False,
        }


class DurablePaperRiskSource:
    """Callable risk provider for D449, fed by actual D386 post-ACK quotes."""

    def __init__(self, *, private_paper_directory: Path,
                 max_quote_age_ms: int = 3000,
                 allow_conditional_daily_loss: bool = False,
                 portfolio_budget: PortfolioBudgetPolicy | None = None):
        if portfolio_budget is not None and (type(portfolio_budget) is not PortfolioBudgetPolicy
                or not allow_conditional_daily_loss):
            raise DataValidationError("D629 priced PAPER source required for optional budget")
        self._portfolio_budget=portfolio_budget
        if type(allow_conditional_daily_loss) is not bool:
            raise DataValidationError("D568 explicit boolean PAPER budget policy required")
        self._conditional_daily_loss = allow_conditional_daily_loss
        if type(max_quote_age_ms) is not int or not 100 <= max_quote_age_ms <= 3000:
            raise DataValidationError("D452 market risk source freshness invalid")
        self._home = _private_directory(private_paper_directory)
        self._order_path = self._home / _ORDER_FILE
        self._position_path = self._home / _JOURNAL
        for name in (_ORDER_FILE, _JOURNAL):
            fd = _owner_file(self._home, name)
            os.close(fd)
        self._limit = max_quote_age_ms
        self._quotes: dict[str, BybitTickerQuote] = {}
        self._lock = threading.RLock()
        self._ticker_book: BybitPublicTickerBook | None = None
        self._held_hint_symbols: frozenset[str] = frozenset()
        self._held_hint_signature = None
        self._held_hint_at_ms = None

    def _position_source_signature(self):
        """Cheap change detector only; never evidence for an affirmative risk decision."""
        try:
            result = []
            for path in (self._position_path, Path(str(self._position_path) + '-wal')):
                try:
                    item = path.lstat()
                except FileNotFoundError:
                    if path == self._position_path:
                        return None
                    result.append(None)
                    continue
                if (not stat.S_ISREG(item.st_mode) or item.st_uid != os.geteuid()
                        or item.st_nlink != 1 or stat.S_IMODE(item.st_mode) & 0o077):
                    return None
                result.append((item.st_dev, item.st_ino, item.st_size,
                               item.st_mtime_ns, item.st_ctime_ns))
            return tuple(result)
        except (OSError, ValueError):
            return None

    def _reject_known_missing_held_mark(self, quote):
        """Skip replay only for a known negative; fresh marks still replay fully."""
        now = quote.received_at_ms
        if (self._held_hint_at_ms is None or not self._held_hint_symbols
                or not 0 <= now-self._held_hint_at_ms <= self._limit
                or self._held_hint_signature is None
                or self._position_source_signature() != self._held_hint_signature):
            return
        for symbol in self._held_hint_symbols:
            current = self._quotes.get(symbol)
            if (current is None or current.received_at_ms > now
                    or now-current.exchange_at_ms > self._limit
                    or now-current.received_at_ms > self._limit
                    or self._admission_mark_clock(current, as_of_ms=now) is None):
                raise PaperRiskUnavailable('paper_risk_mark_coverage_missing',
                                           mark_detail='held_mark_missing')

    def bind_ticker_book(self, book: BybitPublicTickerBook) -> None:
        """Bind the exact acknowledged lease book; no persisted or external state."""
        if type(book) is not BybitPublicTickerBook:
            raise DataValidationError("D452 exact public ticker book required")
        with self._lock:
            if self._ticker_book is not None and self._ticker_book is not book:
                if self._ticker_book.session_connected:
                    raise DataValidationError("D452 ticker book already bound")
                # Discard quotes from the completed lease before rebinding.
                self._quotes.clear()
            self._ticker_book = book

    def usable_public_quote_clock(self, quote: BybitTickerQuote) -> bool:
        """A D385 transport-accepted quote may not be usable for PAPER.

        Reject bounded server-future or delayed events as financial inputs,
        without killing the public feed or manufacturing a fresh mark.
        """
        # D385 can legitimately deliver a type-checked server-future
        # envelope within transport skew. D394's _checked_market rejects
        # future clocks, so check the timing BEFORE invoking that stricter
        # financial validator. No skipped quote reaches PAPER actions.
        if type(quote) is not BybitTickerQuote:
            raise DataValidationError("D452 requires typed public ticker")
        age = quote.received_at_ms - quote.exchange_at_ms
        if age < 0 or age > self._limit:
            return False
        _checked_market(quote)
        return True

    def observe_public_quote(self, quote: BybitTickerQuote) -> None:
        """Only D386 post-ACK callback should call this; no provider auth claim."""
        _checked_market(quote)
        if (quote.received_at_ms < quote.exchange_at_ms
                or quote.received_at_ms - quote.exchange_at_ms > self._limit):
            raise DataValidationError("D452 invalid public quote transport clocks")
        with self._lock:
            old = self._quotes.get(quote.symbol)
            if old is not None and (
                quote.received_at_ms < old.received_at_ms
                or quote.exchange_at_ms < old.exchange_at_ms
                or quote.cross_sequence < old.cross_sequence
            ):
                raise DataValidationError("D452 out-of-order public quote")
            self._quotes[quote.symbol] = quote
            # No stale quote from an old session is ever used to admit an OPEN.
            if len(self._quotes) > 100:
                raise DataValidationError("D452 public mark coverage over budget")

    def reset_market_session(self) -> None:
        """Reconnect invalidates all previously accepted public marks."""
        with self._lock:
            self._quotes.clear()

    def _read_local(self, quote: BybitTickerQuote, *,
                    fill_intent: PaperOrderIntent | None = None) -> DurablePaperRiskSnapshot:
        now = quote.received_at_ms
        held_hint_signature = self._position_source_signature()
        cashflow = Decimal(0) if self._conditional_daily_loss else None
        traces=[] if self._portfolio_budget is not None else None
        trace_available=True
        with _read_database(
            self._order_path, _ORDER_TABLES, "paper_order_meta", _ORDER_VERSION,
        ) as order_conn:
            orders = _checked_order_entries(order_conn)
            by_open={e.intent.intent_id:e for e in orders}
            if len(by_open)!=len(orders):
                raise DataValidationError("D630 duplicate checked order identity")
            switch = _read_locked(order_conn)
            with _read_database(
                self._position_path, _POSITION_TABLES,
                "paper_position_meta", _POSITION_VERSION,
            ) as pos_conn:
                ids = pos_conn.execute(
                    "SELECT position_id FROM paper_positions ORDER BY position_id LIMIT ?",
                    (_MAX_ROWS + 1,),
                ).fetchall()
                if len(ids) > _MAX_ROWS:
                    raise DataValidationError("D452 position journal exceeds bounded read")
                positions = []
                for item in ids:
                    record = SQLitePaperPositionJournal._read(
                        pos_conn, item["position_id"],
                    )
                    opening,receipt=_crosscheck_opening_from_snapshot(
                        order_conn,record,by_open.get(record.opening_intent.intent_id))
                    balance = _balance(record)
                    positions.append(balance)
                    if traces is not None:
                        if trace_available:
                            from .j4_paper_portfolio_finance_d619 import _trace_from_verified_record
                            try:
                                t,_,flows=_trace_from_verified_record(
                                    self._home,record,balance,opening,receipt,
                                    admission_at_ms=now)
                                traces.append(t)
                                day_start=now//86_400_000*86_400_000
                                with localcontext(_EXACT_CONTEXT):
                                    cashflow+=sum((g-f-s for at,_,g,f,s in flows
                                                  if at>=day_start),Decimal(0))
                            except (DataGapError,DataValidationError,OSError,ValueError,
                                    ArithmeticError,TypeError,KeyError):
                                # No partial financial sum can authorize an OPEN.
                                trace_available=False
                                cashflow=None
                    elif cashflow is not None:
                        try:
                            with localcontext(_EXACT_CONTEXT):
                                cashflow += _conditional_daily_cashflow_from_checked_record(
                                    home=self._home, record=record, view=balance, now_ms=now,
                                )
                        except (DataGapError, DataValidationError, OSError, ValueError,
                                ArithmeticError, TypeError, KeyError):
                            # No fallback to a fabricated zero. Keep inventory and
                            # held-exit monitoring independent of admission.
                            cashflow = None
                orphan = pos_conn.execute(
                    "SELECT 1 FROM paper_position_order_ids i "
                    "LEFT JOIN paper_positions p ON i.position_id=p.position_id "
                    "WHERE p.position_id IS NULL LIMIT 1"
                ).fetchone()
                if orphan is not None:
                    raise DataValidationError("D452 orphan PAPER position index")

            if (any(e.snapshot.as_of_ms > now for e in orders)
                    or any(p.as_of_ms > now for p in positions)):
                raise DataGapError("D452 future PAPER state cannot authorize current risk")
            tracked = {p.opening_intent_id for p in positions}
            filled_opens = [
                e for e in orders if e.intent.effect is PaperOrderEffect.OPEN
                and e.snapshot.filled_total_units > 0
            ]
            if any(e.intent.intent_id not in tracked for e in filled_opens):
                raise DataGapError("D452 opening fill not yet materialized in AUTO4")
            # Normal admission keeps ALL unresolved orders blocking. Only
            # the prospective fill of the exact already reserved pristine
            # OPEN may exclude that one checked entry, not another intent.
            excluded = None
            if fill_intent is not None:
                if (not self._conditional_daily_loss or fill_intent.symbol != quote.symbol
                        or fill_intent.venue is not PaperVenue.BYBIT_V5):
                    raise DataValidationError("D570 fill risk must match local PAPER quote")
                excluded = _checked_single_pending_open(orders, fill_intent)
            pending = sum(
                1 for e in orders
                if e is not excluded and e.intent.effect is PaperOrderEffect.OPEN
                and e.snapshot.status in (
                    PaperOrderStatus.PENDING, PaperOrderStatus.ACKNOWLEDGED,
                    PaperOrderStatus.PARTIALLY_FILLED,
                )
            )
            unresolved = any(
                e is not excluded and e.intent.effect is PaperOrderEffect.OPEN
                and (e.snapshot.requires_reconciliation
                     or e.snapshot.status is PaperOrderStatus.UNKNOWN)
                for e in orders
            )
            if pending > 100_000:
                raise DataValidationError("D452 PAPER pending count exceeds bounds")
            symbol_total = Decimal(0)
            portfolio = Decimal(0)
            marks_good = self._candidate_mark_ok(quote)
            mark_detail = None if marks_good else "candidate_mark_missing"
            filled_exit_count = 0
            with localcontext(_EXACT_CONTEXT):
                for p in positions:
                    filled_exit_count += sum(
                        1 for x in p.exit_orders if x.snapshot.filled_total_units > 0
                    )
                    if p.confirmed_remaining_units <= 0:
                        continue
                    current = self._quotes.get(p.symbol)
                    if (current is None or current.received_at_ms > now
                            or now - current.exchange_at_ms > self._limit
                            or now - current.received_at_ms > self._limit
                            or self._admission_mark_clock(current,as_of_ms=now) is None):
                        marks_good = False
                        if mark_detail is None:
                            mark_detail = "held_mark_missing"
                        continue
                    notional = p.confirmed_remaining_units * current.mark_price
                    portfolio += notional
                    if p.symbol == quote.symbol:
                        symbol_total += notional
            # The legacy flag still means a virgin ledger only. D568's
            # separate daily PAPER budget requires complete priced evidence.
            known_zero = not filled_opens and not filled_exit_count
            loss = None
            if cashflow is not None:
                with localcontext(_EXACT_CONTEXT):
                    loss = max(Decimal(0), -cashflow)
                    # Risk observations permit at most 18 fractional places.
                    # Round loss upward, never understate a positive debit.
                    if loss.as_tuple().exponent < -18:
                        loss = loss.quantize(Decimal("0.000000000000000001"),
                                             rounding=ROUND_CEILING)
                    loss = loss.normalize()
            reference=None
            if traces is not None and not trace_available:
                marks_good=False
                if mark_detail is None:
                    mark_detail="portfolio_reference_unavailable"
            if traces is not None and trace_available:
                from .j4_paper_protection_finance_d622 import MarkWitness
                witness=tuple(MarkWitness(q.symbol,q.mark_price,mark_at,q.received_at_ms)
                    for q in self._quotes.values()
                    if (mark_at := self._admission_mark_clock(q,as_of_ms=now)) is not None)
                if not self._candidate_mark_ok(quote):
                    marks_good=False
                    mark_detail="candidate_mark_missing"
                else:
                    try:
                        reference=build_reference_state(tuple(traces),witnesses=witness,
                            as_of_ms=now,max_age_ms=self._limit,policy=self._portfolio_budget)
                    except (DataGapError,DataValidationError,ArithmeticError,ValueError,TypeError,KeyError):
                        reference=None
                    if reference is None:
                        marks_good=False
                        if mark_detail is None:
                            mark_detail="portfolio_reference_unavailable"
            if (held_hint_signature is not None and
                    held_hint_signature == self._position_source_signature()):
                self._held_hint_symbols = frozenset(
                    p.symbol for p in positions if p.confirmed_remaining_units > 0)
                self._held_hint_signature = held_hint_signature
                self._held_hint_at_ms = now
            else:
                self._held_hint_symbols = frozenset()
                self._held_hint_signature = None
                self._held_hint_at_ms = None
            return DurablePaperRiskSnapshot(
                symbol_exposure_quote=symbol_total,
                portfolio_exposure_quote=portfolio,
                pending_open_orders=pending,
                unreconciled_open_exists=unresolved,
                kill_switch_active=switch.active,
                filled_open_count=len(filled_opens),
                filled_exit_count=filled_exit_count,
                mark_coverage_complete=marks_good,
                realized_loss_known_zero=known_zero,
                conditional_daily_loss_enabled=self._conditional_daily_loss,
                conditional_daily_loss_quote=loss,
                portfolio_reference=reference,
                mark_coverage_detail=mark_detail,
            )

    def _candidate_mark_ok(self,quote):
        # Preserve the legacy offline-fixture fallback only without a budget.
        return self._admission_mark_clock(quote,as_of_ms=quote.received_at_ms) is not None

    def _admission_mark_clock(self, quote, *, as_of_ms):
        """Fresh explicit mark or current unchanged mark in the bound live book.

        This is solely for PAPER admission/fill risk. Exit and stop logic keep
        their original explicit mark clock and the same three-second limit.
        """
        explicit=causal_mark_clock(quote,as_of_ms=as_of_ms,max_age_ms=self._limit,
                    allow_legacy_fixture=self._portfolio_budget is None)
        if explicit is not None:
            return explicit
        if self._ticker_book is None:
            return None
        return self._ticker_book.confirmed_unchanged_mark_clock(
            quote,at_ms=as_of_ms,max_age_ms=self._limit)

    def _require_candidate_mark_for_admission(self,quote):
        """D639 negative-only fast path under the same post-ACK book lock.

        A stale candidate alone proves that this attempt cannot be admitted.
        Do NOT consult, cache or infer balances here. A valid candidate still
        needs the complete checked AUTO2/AUTO4 replay, held marks and limits.
        For pending fills, stale-mark denial may precede journal identity
        errors; no reservation can be excluded or consumed on this path.
        """
        if not self._candidate_mark_ok(quote):
            raise PaperRiskUnavailable("paper_risk_mark_coverage_missing",
                    mark_detail="candidate_mark_missing",replay_skipped=True)

    def inspect(self, quote: BybitTickerQuote) -> DurablePaperRiskSnapshot:
        _checked_market(quote)
        with self._lock:
            # Ensure the quote was actually accepted through the observed
            # ticker callback; typed arbitrary values are NOT provenance.
            saved = self._quotes.get(quote.symbol)
            if saved is None or saved != quote:
                raise DataGapError("D452 no current post-ACK public ticker for risk")
            return self._read_local(quote)

    def inspect_public_tier_reference(self, evidence_directory: Path) -> dict:
        """Lease-end conditional risk using only accepted same-session marks.

        Called outside ticker callbacks, no new GETs or admission policy.
        Cutoff is the last accepted quote, NOT a claim of a live socket.
        """
        from .j4_paper_portfolio_finance_d619 import read_traces, _inventory, _inventory_digest
        from .j4_paper_protection_finance_d622 import MarkWitness
        from .j4_public_risk_tiers_d625 import read_latest_snapshots,reference_public_tier_risk
        with self._lock:
            if not self._quotes:
                raise DataGapError("D625 no accepted mark book")
            now=max(q.received_at_ms for q in self._quotes.values())
            traces,digest=read_traces(self._home)
            symbols=frozenset(t.symbol for t in traces if t.remaining)
            snapshots=read_latest_snapshots(evidence_directory,symbols=symbols,as_of_ms=now)
            witnesses=tuple(MarkWitness(q.symbol,q.mark_price,q.mark_observed_at_ms,q.received_at_ms)
                           for q in self._quotes.values() if q.symbol in symbols
                           and type(q.mark_observed_at_ms) is int
                           and 0<q.mark_observed_at_ms<=q.exchange_at_ms<=q.received_at_ms<=now)
            report=reference_public_tier_risk(traces,witnesses=witnesses,snapshots=snapshots,
                        as_of_ms=now,max_mark_age_ms=min(self._limit,3000))
            with _read_database(self._position_path,_POSITION_TABLES,"paper_position_meta",
                                _POSITION_VERSION) as conn:
                if _inventory_digest(_inventory(conn))!=digest:
                    raise DataGapError("D625 changed inventory")
            if self._portfolio_budget is not None:
                state=build_reference_state(traces,witnesses=witnesses,as_of_ms=now,
                    max_age_ms=self._limit,policy=self._portfolio_budget)
                report["portfolio_budget_reference"]=(state.report(self._portfolio_budget)
                    if state is not None else {"status":"mark_coverage_incomplete","orders_sent":False})
            return {**report,"as_of_ms":now,"position_inventory_sha256":digest,
                    "accepted_post_ack_quote_book":True,"session_continues_after_return":False}

    def inspect_financial_reference(self, quote: BybitTickerQuote, *, bankroll: Decimal,
                                    isolated_scenario_bps=None) -> dict:
        """Explicit auxiliary read, never called by normal admission/ticks."""
        from .j4_paper_portfolio_finance_d619 import read_traces, _inventory, _inventory_digest
        from .j4_paper_protection_finance_d622 import MarkWitness, reference_mark_risk
        _checked_market(quote)
        with self._lock:
            if self._quotes.get(quote.symbol)!=quote:
                raise DataGapError("D622 no accepted post-ACK quote for financial reference")
            now=quote.received_at_ms
            traces,digest=read_traces(self._home)
            witnesses=tuple(MarkWitness(q.symbol,q.mark_price,q.mark_observed_at_ms,q.received_at_ms)
                            for q in self._quotes.values()
                            if q.received_at_ms<=now and q.exchange_at_ms<=now
                            and type(q.mark_observed_at_ms) is int
                            and 0<q.mark_observed_at_ms<=q.exchange_at_ms)
            report=reference_mark_risk(traces,witnesses=witnesses,as_of_ms=now,
                        max_age_ms=self._limit,bankroll=bankroll,
                        isolated_scenario_bps=isolated_scenario_bps)
            with _read_database(self._position_path,_POSITION_TABLES,"paper_position_meta",
                                _POSITION_VERSION) as conn:
                if _inventory_digest(_inventory(conn))!=digest:
                    raise DataGapError("D622 journal changed during reference read")
            return {**report,"position_inventory_sha256":digest,
                    "accepted_post_ack_quote_book":True,
                    "cross_database_atomic_snapshot_claimed":False}

    def __call__(self, quote: BybitTickerQuote) -> PaperRiskObservation:
        _checked_market(quote)
        with self._lock:
            if self._quotes.get(quote.symbol)!=quote:
                raise DataGapError("D452 no current post-ACK public ticker for risk")
            self._require_candidate_mark_for_admission(quote)
            self._reject_known_missing_held_mark(quote)
            return self._observation(quote,self._read_local(quote))

    def for_pending_fill(self, quote: BybitTickerQuote,
                         intent: PaperOrderIntent) -> PaperRiskObservation:
        """Fill-time risk excluding only the exact verified pending reservation."""
        _checked_market(quote)
        if type(intent) is not PaperOrderIntent:
            raise DataValidationError("D570 typed pending intent required")
        with self._lock:
            if self._quotes.get(quote.symbol) != quote:
                raise DataGapError("D570 no current post-ACK quote for pending fill")
            if (not self._conditional_daily_loss or intent.symbol!=quote.symbol
                    or intent.venue is not PaperVenue.BYBIT_V5):
                raise DataValidationError("D570 fill risk must match local PAPER quote")
            self._require_candidate_mark_for_admission(quote)
            self._reject_known_missing_held_mark(quote)
            state = self._read_local(quote, fill_intent=intent)
            return self._observation(quote, state)

    def _observation(self, quote: BybitTickerQuote,
                     state: DurablePaperRiskSnapshot) -> PaperRiskObservation:
        if not state.mark_coverage_complete:
            raise PaperRiskUnavailable("paper_risk_mark_coverage_missing",
                    mark_detail=state.mark_coverage_detail)
        if state.realized_loss_known_zero:
            loss = Decimal(0)
        elif not self._conditional_daily_loss:
            raise PaperRiskUnavailable("paper_risk_legacy_loss_guard")
        elif state.conditional_daily_loss_quote is None:
            raise PaperRiskUnavailable("paper_risk_conditional_loss_unavailable")
        else:
            loss = state.conditional_daily_loss_quote
        return PaperRiskObservation(
            venue=PaperVenue.BYBIT_V5, symbol=quote.symbol,
            quote_currency="USDT", observed_at_ms=quote.received_at_ms,
            mark_price_quote=quote.mark_price,
            symbol_exposure_quote=state.symbol_exposure_quote,
            portfolio_exposure_quote=state.portfolio_exposure_quote,
            realized_loss_today_quote=loss,
            pending_open_orders=state.pending_open_orders,
            unresolved_open_exists=state.unreconciled_open_exists,
            kill_switch_active=state.kill_switch_active,
            portfolio_reference=state.portfolio_reference,
        )


def build_dynamic_public_paper_cycle(
    *, snapshot, closed_journal_path: Path,
    private_paper_directory: Path, config,
    historical_rest_warmup=None,
    public_contract_source=None,
):
    """Wire D451 public metadata and D452 REAL local risk into D449.

    Returns (cycle, risk_source) for the existing finite D450 dual-WS runner.
    No fake always-zero accounts, no independent PAPER balance ledger.
    """
    from .j2_dynamic_public_n50_d451 import DynamicPublicN50
    from .j2_j4_public_paper_cycle_d449 import PaperPublicCycleConfig, PublicPaperCycle
    if (type(snapshot) is not DynamicPublicN50
            or type(config) is not PaperPublicCycleConfig
            or not isinstance(closed_journal_path, Path)
            or not isinstance(private_paper_directory, Path)):
        raise DataValidationError("D452 requires complete typed N50 and policy")
    # D449 sets up empty secured journals. The risk reader only OPENS them RO.
    cycle = PublicPaperCycle(
        scope=snapshot.scope, closed_journal_path=closed_journal_path,
        private_paper_directory=private_paper_directory,
        config=config,
        contract_for_quote=(
            public_contract_source if public_contract_source is not None
            else snapshot.contract_for_quote
        ),
        risk_for_quote=lambda _: (_ for _ in ()).throw(
            DataGapError("D452 risk source not initialized")
        ),
        historical_rest_warmup=historical_rest_warmup,
    )
    risk = DurablePaperRiskSource(
        private_paper_directory=private_paper_directory,
        max_quote_age_ms=min(3000, max(100, config.limits.max_market_age_ms)),
        # This builder is exclusively the explicitly enabled public PAPER
        # pipeline. No real-account, testnet or live risk authority.
        allow_conditional_daily_loss=True,
        portfolio_budget=config.limits.portfolio_budget,
    )
    cycle._risk = risk  # Bind only after owner safety checks; no new authority.
    cycle._local_paper_positions = True  # D570, strictly this durable PAPER builder.
    return cycle, risk
