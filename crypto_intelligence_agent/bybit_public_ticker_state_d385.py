"""D385: Bybit V5 public linear ticker snapshot/delta state, offline-only.

A caller must supply independently admitted symbols and an ACKed public WS
session. This component never creates a socket, accesses a broker account,
queries REST, writes J1 journals, submits orders, or proves Top50 eligibility.

Bybit ticker schema: https://bybit-exchange.github.io/docs/v5/websocket/public/ticker
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
import re
from typing import Iterable

from .bybit_linear_candle_research import _strict_decimal, _SYMBOL
from .decimal_json import decode_public_market_json_exact
from .market_data import DataGapError, DataValidationError

MAX_FRAME_BYTES = 16_384
MAX_RANKED = 50
MAX_MONITORED = 100
MAX_EVENT_LAG_MS = 30_000
MAX_CLOCK_SKEW_MS = 5_000
MAX_QUOTE_AGE_MS = 3_000
# A fresh ordered delta on the same ACKed socket confirms unchanged fields
# for the duration of one bounded public lease. Silence alone never does.
MAX_MARK_SILENCE_MS = 3_600_000
MAX_UTC_MS = 4_102_444_800_000
SOURCE = "bybit_v5_public_linear_ticker_unverified"
_REQUIRED = (
    "lastPrice", "markPrice", "indexPrice",
    "bid1Price", "ask1Price", "bid1Size", "ask1Size",
)
_PRICES = frozenset((
    "lastPrice", "markPrice", "indexPrice", "bid1Price", "ask1Price",
))
_AMOUNTS = frozenset(("bid1Size", "ask1Size", "turnover24h", "volume24h"))
_ALLOWED_VALUES = _PRICES | _AMOUNTS | {"fundingRate"}
_SIGNED_DECIMAL = re.compile(r"-?(?:0|[1-9][0-9]{0,29})(?:\.[0-9]{1,24})?\Z")


def _ms(value: object, label: str) -> int:
    if type(value) is not int or not 0 < value < MAX_UTC_MS:
        raise DataValidationError(label + "_utc_ms_invalid")
    return value


def _symbols(values: Iterable[str], *, maximum: int) -> tuple[str, ...]:
    if type(values) not in (tuple, list) or not 0 < len(values) <= maximum:
        raise DataValidationError("ticker_membership_count_invalid")
    if (any(type(x) is not str or not x.endswith("USDT")
            or _SYMBOL.fullmatch(x) is None for x in values)
            or len(set(values)) != len(values)):
        raise DataValidationError("ticker_membership_identity_invalid")
    return tuple(sorted(values))


def _funding(value: object) -> Decimal:
    if (type(value) is not str or len(value) > 80
            or _SIGNED_DECIMAL.fullmatch(value) is None):
        raise DataValidationError("ticker_funding_rate_invalid")
    result = Decimal(value)
    if not result.is_finite() or abs(result) > 1:
        raise DataValidationError("ticker_funding_rate_invalid")
    return result


@dataclass(frozen=True)
class BybitTickerQuote:
    symbol: str
    exchange_at_ms: int
    received_at_ms: int
    cross_sequence: int
    last_price: Decimal
    mark_price: Decimal
    index_price: Decimal
    bid_price: Decimal
    ask_price: Decimal
    bid_size: Decimal
    ask_size: Decimal
    turnover_24h: Decimal | None
    volume_24h: Decimal | None
    funding_rate: Decimal | None
    source: str = SOURCE
    # D586: optional public funding schedule and explicit field clocks.
    # Never use an indicative funding rate as a settled account fee.
    next_funding_at_ms: int | None = None
    funding_rate_observed_at_ms: int | None = None
    next_funding_observed_at_ms: int | None = None
    mark_observed_at_ms: int | None = None

    @property
    def has_positive_book_depth(self) -> bool:
        return self.bid_size > 0 and self.ask_size > 0


class BybitPublicTickerBook:
    """Stateful, count-bounded *read-only* decoder for one ACKed WS session.

    Snapshot fields are required to establish an initial quote. Delta fields
    absent from a frame are unchanged, NOT zero. A reconnect invalidates ALL
    quotes until fresh snapshots arrive. No method returns trade intents.
    """

    def __init__(self, *, ranked_symbols: tuple[str, ...],
                 position_symbols: tuple[str, ...] = (),
                 universe_at_ms: int, max_quote_age_ms: int = MAX_QUOTE_AGE_MS):
        ranked = _symbols(ranked_symbols, maximum=MAX_RANKED)
        positions = (_symbols(position_symbols, maximum=MAX_MONITORED)
                     if position_symbols else ())
        monitored = frozenset(ranked) | frozenset(positions)
        if len(monitored) > MAX_MONITORED:
            raise DataValidationError("ticker_total_membership_budget_exceeded")
        self._ranked = ranked
        self._positions = positions
        self._monitored = monitored
        self._universe_at_ms = _ms(universe_at_ms, "ticker_universe")
        if (type(max_quote_age_ms) is not int
                or not 100 <= max_quote_age_ms <= MAX_EVENT_LAG_MS):
            raise DataValidationError("ticker_quote_age_budget_invalid")
        self._max_quote_age_ms = max_quote_age_ms
        self._connected = False
        self._acked_symbols: set[str] = set()
        self._quotes: dict[str, BybitTickerQuote] = {}
        self._last_data: dict[str, tuple] = {}
        # A mark can be confirmed unchanged by an accepted Bybit delta on the
        # same ACKed connection, including after bounded same-symbol silence.
        # This ephemeral chain is never a replacement for an explicit clock
        # in held-position exit management.
        self._mark_continuity: dict[str, int] = {}
        self._snapshots = 0
        self._deltas = 0
        self._duplicates = 0
        self._invalidations = 0

    @property
    def topics(self) -> tuple[str, ...]:
        return tuple("tickers." + s for s in sorted(self._monitored))

    @property
    def session_connected(self) -> bool:
        """Whether this book currently belongs to an acknowledged session."""
        return self._connected

    def topic_batches(self, *, batch_size: int = 50) -> tuple[tuple[str, ...], ...]:
        if type(batch_size) is not int or not 1 <= batch_size <= 50:
            raise DataValidationError("ticker_subscribe_batch_budget_invalid")
        topics = self.topics
        return tuple(tuple(topics[i:i + batch_size])
                     for i in range(0, len(topics), batch_size))

    def begin_acknowledged_session(self) -> None:
        """The caller must first verify subscribe ACKs for this session."""
        self._quotes.clear()
        self._last_data.clear()
        self._mark_continuity.clear()
        self._acked_symbols = set(self._monitored)
        self._connected = True

    def mark_disconnected(self) -> None:
        self._connected = False
        self._acked_symbols.clear()
        self._quotes.clear()
        self._last_data.clear()
        self._mark_continuity.clear()
        self._invalidations += 1

    def rotate_membership(self, *, ranked_symbols: tuple[str, ...],
                          position_symbols: tuple[str, ...],
                          universe_at_ms: int) -> tuple[tuple[str, ...], tuple[str, ...]]:
        new_ranked = _symbols(ranked_symbols, maximum=MAX_RANKED)
        new_positions = (_symbols(position_symbols, maximum=MAX_MONITORED)
                         if position_symbols else ())
        new_monitored = frozenset(new_ranked) | frozenset(new_positions)
        observed = _ms(universe_at_ms, "ticker_universe")
        if observed <= self._universe_at_ms or len(new_monitored) > MAX_MONITORED:
            raise DataGapError("ticker_universe_rotation_invalid")
        added = tuple("tickers." + s for s in sorted(new_monitored - self._monitored))
        removed = tuple("tickers." + s for s in sorted(self._monitored - new_monitored))
        self._quotes = {s: q for s, q in self._quotes.items() if s in new_monitored}
        self._last_data = {s: d for s, d in self._last_data.items() if s in new_monitored}
        self._mark_continuity = {s: gap for s, gap in self._mark_continuity.items()
                                 if s in new_monitored}
        self._acked_symbols.intersection_update(new_monitored)
        self._ranked, self._positions = new_ranked, new_positions
        self._monitored = new_monitored
        self._universe_at_ms = observed
        # New topics must obtain an upstream subscription ACK and fresh snapshot.
        return added, removed

    def acknowledge_added_topics(self, topics: tuple[str, ...]) -> None:
        """Only call after validating the real subscribe ACK for these topics."""
        if not self._connected or type(topics) is not tuple or not topics:
            raise DataValidationError("ticker_added_topic_ack_invalid")
        if len(set(topics)) != len(topics) or any(
            t not in self.topics or t[8:] in self._acked_symbols for t in topics
        ):
            raise DataValidationError("ticker_added_topic_ack_invalid")
        self._acked_symbols.update(t[8:] for t in topics)

    def ingest(self, raw: str | bytes, *, received_at_ms: int) -> BybitTickerQuote:
        if not self._connected:
            raise DataGapError("ticker_subscription_not_acknowledged")
        try:
            return self._ingest_validated(raw, received_at_ms=received_at_ms)
        except (DataGapError, DataValidationError, ValueError, TypeError):
            self.mark_disconnected()
            raise

    def _ingest_validated(self, raw: str | bytes, *, received_at_ms: int) -> BybitTickerQuote:
        at = _ms(received_at_ms, "ticker_received")
        if at < self._universe_at_ms:
            raise DataGapError("ticker_future_universe_at_receive")
        payload = decode_public_market_json_exact(raw, max_bytes=MAX_FRAME_BYTES)
        if set(payload) != {"topic", "type", "ts", "cs", "data"}:
            raise DataValidationError("ticker_envelope_fields_invalid")
        topic, kind = payload["topic"], payload["type"]
        if type(topic) is not str or not topic.startswith("tickers."):
            raise DataValidationError("ticker_topic_invalid")
        symbol = topic[8:]
        if symbol not in self._monitored:
            raise DataGapError("ticker_outside_reviewed_membership")
        if symbol not in self._acked_symbols:
            raise DataGapError("ticker_subscription_not_acknowledged")
        if kind not in ("snapshot", "delta"):
            raise DataValidationError("ticker_event_type_invalid")
        exchange_at = _ms(payload["ts"], "ticker_exchange")
        seq = payload["cs"]
        if type(seq) is not int or seq <= 0:
            raise DataValidationError("ticker_cross_sequence_invalid")
        if exchange_at > at + MAX_CLOCK_SKEW_MS or at - exchange_at > MAX_EVENT_LAG_MS:
            raise DataGapError("ticker_transport_clock_stale_or_future")
        data = payload["data"]
        if type(data) is not dict or data.get("symbol") != symbol:
            raise DataValidationError("ticker_payload_symbol_invalid")
        if (len(data) > 64
                or any(type(k) is not str or not 1 <= len(k) <= 48
                       or not k.isascii() for k in data)
                or any(type(v) not in (str, int, bool)
                       or type(v) is str and len(v) > 128 for v in data.values())):
            raise DataValidationError("ticker_payload_value_shape_invalid")

        old = self._quotes.get(symbol)
        fingerprint = (kind, exchange_at, seq, tuple(sorted(data.items())))
        if old is not None:
            if seq < old.cross_sequence or exchange_at < old.exchange_at_ms or at < old.received_at_ms:
                raise DataGapError("ticker_retrograde_sequence_or_time")
            if seq == old.cross_sequence:
                if fingerprint == self._last_data[symbol]:
                    # Exact redelivery must not renew the quote's timestamp.
                    self._duplicates += 1
                    return old
                if exchange_at == old.exchange_at_ms:
                    # CS is a *cross sequence*, not a unique message ID.
                    # Two different payloads at the exact same exchange
                    # instant cannot be causally ordered by our contract:
                    # refuse them rather than invent a market update.
                    raise DataGapError("ticker_same_sequence_conflicting_payload")
                # A later exchange timestamp is a distinct causal ticker
                # update even if no new trade advanced the cross sequence.
                # Validate every field and book invariant below before
                # committing it. The earlier monotonicity checks already
                # ruled out older timestamps, sequence and receipt times.
        elif kind != "snapshot":
            raise DataGapError("ticker_delta_without_snapshot")

        if kind == "snapshot" and any(k not in data for k in _REQUIRED):
            raise DataValidationError("ticker_snapshot_price_fields_missing")
        fields = {}
        for key in _REQUIRED:
            if key in data:
                fields[key] = _strict_decimal(data[key], label=key,
                                              may_be_zero=key in _AMOUNTS)
        if kind == "delta":
            assert old is not None
            for k, previous in (
                ("lastPrice", old.last_price), ("markPrice", old.mark_price),
                ("indexPrice", old.index_price), ("bid1Price", old.bid_price),
                ("ask1Price", old.ask_price), ("bid1Size", old.bid_size),
                ("ask1Size", old.ask_size),
            ):
                fields.setdefault(k, previous)
        if fields["bid1Price"] > fields["ask1Price"]:
            raise DataGapError("ticker_crossed_best_bid_ask")

        def opt_amount(k: str, previous: Decimal | None) -> Decimal | None:
            if k in data:
                return _strict_decimal(data[k], label=k, may_be_zero=True)
            return previous if kind == "delta" and old is not None else None

        funding = (_funding(data["fundingRate"]) if "fundingRate" in data else
                   old.funding_rate if kind == "delta" and old is not None else None)
        # This is auxiliary research metadata. Missing or malformed optional
        # schedule information must not invalidate otherwise valid exit quotes.
        # A new snapshot does not inherit a prior session's optional values.
        previous = old if kind == "delta" else None
        if "nextFundingTime" in data:
            raw_next = data["nextFundingTime"]
            next_funding = (
                int(raw_next) if type(raw_next) is str and 1 <= len(raw_next) <= 13
                and raw_next.isascii() and raw_next.isdecimal()
                and 0 < int(raw_next) < MAX_UTC_MS else None
            )
            next_clock = exchange_at if next_funding is not None else None
        else:
            next_funding = previous.next_funding_at_ms if previous is not None else None
            next_clock = previous.next_funding_observed_at_ms if previous is not None else None
        rate_clock = (
            exchange_at if "fundingRate" in data else
            previous.funding_rate_observed_at_ms if previous is not None else None
        )
        mark_clock = (
            exchange_at if "markPrice" in data else
            previous.mark_observed_at_ms if previous is not None else None
        )
        quote = BybitTickerQuote(
            symbol=symbol, exchange_at_ms=exchange_at, received_at_ms=at,
            cross_sequence=seq,
            last_price=fields["lastPrice"], mark_price=fields["markPrice"],
            index_price=fields["indexPrice"], bid_price=fields["bid1Price"],
            ask_price=fields["ask1Price"], bid_size=fields["bid1Size"],
            ask_size=fields["ask1Size"],
            turnover_24h=opt_amount("turnover24h", old.turnover_24h if old else None),
            volume_24h=opt_amount("volume24h", old.volume_24h if old else None),
            funding_rate=funding, next_funding_at_ms=next_funding,
            next_funding_observed_at_ms=next_clock,
            funding_rate_observed_at_ms=rate_clock, mark_observed_at_ms=mark_clock,
        )
        # Bybit documents omitted delta fields as unchanged. An accepted fresh
        # ordered delta after bounded silence confirms that session's state;
        # silence alone, delayed frames, duplicates and reconnects never do.
        # https://bybit-exchange.github.io/docs/v5/websocket/public/ticker
        if "markPrice" in data:
            self._mark_continuity[symbol] = 0
        elif kind == "delta" and old is not None and symbol in self._mark_continuity:
            gap = max(exchange_at-old.exchange_at_ms, at-old.received_at_ms)
            if gap <= self._max_quote_age_ms:
                self._mark_continuity[symbol] = max(self._mark_continuity[symbol], gap)
            elif (gap <= MAX_MARK_SILENCE_MS
                  and 0 <= at-exchange_at <= self._max_quote_age_ms):
                self._mark_continuity[symbol] = 0
            else:
                self._mark_continuity.pop(symbol, None)
        else:
            self._mark_continuity.pop(symbol, None)
        self._quotes[symbol] = quote
        self._last_data[symbol] = fingerprint
        if kind == "snapshot":
            self._snapshots += 1
        else:
            self._deltas += 1
        return quote

    def current(self, symbol: str, *, at_ms: int) -> BybitTickerQuote | None:
        """Return None on stale/missing/nonexecutable quotes, never fake a fill."""
        now = _ms(at_ms, "ticker_query")
        quote = self._quotes.get(symbol) if self._connected else None
        if (quote is None or now < self._universe_at_ms
                or now < quote.received_at_ms
                or now < quote.exchange_at_ms
                or now - quote.received_at_ms > self._max_quote_age_ms
                or now - quote.exchange_at_ms > self._max_quote_age_ms
                or not quote.has_positive_book_depth):
            return None
        return quote

    def confirmed_unchanged_mark_clock(self, quote: BybitTickerQuote, *,
                                       at_ms: int, max_age_ms: int) -> int | None:
        """Same-book, same-session state confirmation for PAPER admission only.

        This clock means the exchange's accepted ticker state still contained
        the mark; it does not claim that the mark field itself was re-sent.
        Silence alone never renews the value; a fresh ordered same-session
        delta may confirm it after bounded silence. Disconnect, changed quote
        or ACK loss invalidate it; the caller's freshness budget still applies.
        """
        if (type(quote) is not BybitTickerQuote or type(at_ms) is not int
                or type(max_age_ms) is not int or not 100 <= max_age_ms <= 3000):
            raise DataValidationError("ticker_mark_confirmation_invalid")
        if (quote.symbol not in self._mark_continuity
                or self._mark_continuity[quote.symbol] > max_age_ms
                or not self._connected
                or quote.symbol not in self._acked_symbols
                or self._quotes.get(quote.symbol) is not quote
                or at_ms < self._universe_at_ms
                or type(quote.mark_observed_at_ms) is not int
                or not 0 < quote.mark_observed_at_ms <= quote.exchange_at_ms
                or not quote.exchange_at_ms <= quote.received_at_ms <= at_ms
                or at_ms - quote.exchange_at_ms > max_age_ms
                or at_ms - quote.received_at_ms > max_age_ms):
            return None
        return quote.exchange_at_ms

    def sanitized_report(self, *, at_ms: int) -> dict:
        now = _ms(at_ms, "ticker_report")
        fresh = sum(1 for s in self._monitored if self.current(s, at_ms=now) is not None)
        return {
            "schema_version": "bybit-public-ticker-state-d385-v1",
            "status": "public_ticker_state_offline_only",
            "connected": self._connected,
            "monitored_contracts": len(self._monitored),
            "ranked_contracts": len(self._ranked),
            "position_contracts": len(self._positions),
            "pending_subscription_acks": len(self._monitored - self._acked_symbols),
            "fresh_quotes": fresh,
            "unavailable_quotes": len(self._monitored) - fresh,
            "snapshots": self._snapshots,
            "deltas": self._deltas,
            "duplicates": self._duplicates,
            "invalidations": self._invalidations,
            "marketwide_top50_verified": False,
            "order_submission_enabled": False,
            "orders_sent": False,
            "live_trading_authorized": False,
        }


def causal_mark_clock(quote: BybitTickerQuote,*,as_of_ms:int,max_age_ms:int,
                      earliest_ms:int=0,allow_legacy_fixture=True):
    """Use the mark field clock, not a BBO-only delta's exchange timestamp.

    D385 snapshots always carry a mark witness. Old directly constructed
    offline quote fixtures can lack it; retain that fixture contract only
    when explicitly permitted. Do not authenticate a venue or infer a mark.
    """
    if (type(quote) is not BybitTickerQuote or type(as_of_ms) is not int
            or type(max_age_ms) is not int or max_age_ms<=0
            or type(earliest_ms) is not int or earliest_ms<0
            or type(allow_legacy_fixture) is not bool):
        raise DataValidationError("D629 invalid mark clock contract")
    at=quote.mark_observed_at_ms
    if at is None and allow_legacy_fixture:
        at=quote.exchange_at_ms
    if (type(at) is not int or not 0<at<=quote.exchange_at_ms<=quote.received_at_ms<=as_of_ms
            or at<earliest_ms or as_of_ms-at>max_age_ms
            or as_of_ms-quote.received_at_ms>max_age_ms):
        return None
    return at
