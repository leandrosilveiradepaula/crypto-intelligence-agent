"""D653: retrospective, opt-in economic-quality veto on existing signals.

All features use only hourly bars closed at the decision. Prior favorable
excursion is a descriptive range proxy, not forecast or executable profit.
No changes to the trigger, cooldown, position management or live policy.
"""
from dataclasses import dataclass
from decimal import Decimal, localcontext, Context
import json
import re
from statistics import median

from .j3_combination_research_d520 import _decimal, _unique
from .market_data import DataValidationError

SCHEMA = "d653-entry-quality-v1"
MAX_BYTES = 8192
HOUR_MS = 3600000
CTX = Context(prec=128)


@dataclass(frozen=True)
class QualityGate:
    name: str
    min_room_cost_multiple: Decimal
    min_directional_close_location: Decimal


@dataclass(frozen=True)
class QualityMatrix:
    lookback_hours: int
    gates: tuple[QualityGate, ...]


def parse_quality(raw):
    if type(raw) is not bytes or not 2 <= len(raw) <= MAX_BYTES:
        raise DataValidationError("D653 bounded explicit quality matrix")
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    except (ValueError, TypeError, UnicodeError) as exc:
        raise DataValidationError("D653 malformed quality matrix") from exc
    if (type(doc) is not dict or set(doc) != {"schema", "lookback_hours", "gates"}
            or doc["schema"] != SCHEMA
            or type(doc["lookback_hours"]) is not int
            or not 2 <= doc["lookback_hours"] <= 120
            or type(doc["gates"]) is not list or not 1 <= len(doc["gates"]) <= 6):
        raise DataValidationError("D653 invalid quality matrix")
    seen, fingerprints, gates = set(), set(), []
    for row in doc["gates"]:
        if (type(row) is not dict or set(row) != {"name", "min_room_cost_multiple",
                "min_directional_close_location"}
                or type(row["name"]) is not str
                or re.fullmatch(r"q_[a-z0-9_]{1,16}", row["name"]) is None
                or row["name"] in seen):
            raise DataValidationError("D653 invalid quality gate")
        room = _decimal(row["min_room_cost_multiple"])
        location = _decimal(row["min_directional_close_location"])
        if not (0 < room <= 100 and 0 <= location <= 1) or (room, location) in fingerprints:
            raise DataValidationError("D653 invalid or duplicate thresholds")
        fingerprints.add((room, location))
        seen.add(row["name"])
        gates.append(QualityGate(row["name"], room, location))
    return QualityMatrix(doc["lookback_hours"], tuple(gates))


def quality_features(bars, *, decision_at_ms, side, lookback_hours, roundtrip_cost_bps):
    """The input is exactly prior L bars plus the current CLOSED signal bar.

    Room: median of per-bar favorable open-to-extreme bps in the PRIOR L
    bars, long high/open or short open/low difference normalized by open.
    This is not a forecast. Location: directional close location in the
    signal bar; flat bars have no location. Future bars are never read.
    """
    if (type(lookback_hours) is not int or not 2 <= lookback_hours <= 120
            or type(decision_at_ms) is not int or decision_at_ms % HOUR_MS
            or side not in ("LONG", "SHORT")
            or type(roundtrip_cost_bps) is not Decimal
            or not roundtrip_cost_bps.is_finite() or roundtrip_cost_bps <= 0
            or len(bars) != lookback_hours + 1):
        raise DataValidationError("D653 exact closed prefix and positive cost required")
    first = decision_at_ms - len(bars) * HOUR_MS
    identity = (bars[0].exchange, bars[0].market, bars[0].symbol)
    for i, bar in enumerate(bars):
        if (bar.interval != "1h" or (bar.exchange, bar.market, bar.symbol) != identity
                or bar.open_time_ms != first + i * HOUR_MS
                or bar.close_time_ms != first + (i + 1) * HOUR_MS - 1
                or any(type(x) is not Decimal or not x.is_finite() or x <= 0
                       for x in (bar.open, bar.high, bar.low, bar.close))
                or not bar.low <= min(bar.open, bar.close) <= max(bar.open, bar.close) <= bar.high):
            raise DataValidationError("D653 invalid or noncausal quality prefix")
    with localcontext(CTX):
        favorable = [
            ((b.high - b.open) if side == "LONG" else (b.open - b.low)) / b.open * 10000
            for b in bars[:-1]
        ]
        room_bps = median(favorable)
        c = bars[-1]
        location = None if c.high == c.low else (
            (c.close - c.low if side == "LONG" else c.high - c.close) / (c.high - c.low))
        return room_bps / roundtrip_cost_bps, location


def passes_quality(gate, features):
    room, location = features
    return room >= gate.min_room_cost_multiple and (
        gate.min_directional_close_location == 0 or
        (location is not None and location >= gate.min_directional_close_location))
