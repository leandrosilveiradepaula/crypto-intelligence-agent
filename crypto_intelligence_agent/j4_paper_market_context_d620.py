"""D620: retrospective funding schedule evidence and causal correlation.

Uses only existing owner-private D586 observations and D461 closed-candle
archives. No GET, no settlement assumption, no admission or trading change.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path
import re

from .j3_archived_strategy_comparison_d512 import read_comparison_archives
from .j4_public_funding_capture_d586 import read_observation_archive, MAX_ARCHIVES
from .j4_private_paper_ws_operator_d425 import _private_directory
from .j4_paper_funding_reconciliation_d586 import GUARD_MS
from .market_data import DataValidationError
from .synthetic_portfolio_replay import _corr
from .synthetic_manual_exit_replay import _EXACT_CONTEXT

HOUR = 3_600_000
MAX_PAIRS = 100_000
MAX_OBSERVATIONS = 200_000
MAX_TIME = 253_402_300_799_999
_PREFIX = "d586-funding-lease-"
_NAME = re.compile(r"d586-funding-lease-([a-f0-9]{64})[.]json\Z")
_SYMBOL = re.compile(r"[A-Z0-9]{1,28}USDT\Z")


def _time(value):
    if type(value) is not int or not 0 < value <= MAX_TIME:
        raise DataValidationError("D620 invalid timestamp")
    return value


def _q(value):
    return format(value.quantize(Decimal("0.000001")), "f")


def _schedule_rows(archives, *, cutoff_ms):
    """Deduplicate symbol/advertised epoch, not observations across sessions."""
    result = {}
    count = 0
    for archive in archives:
        if archive["source_mode"] != "public_ws_observed_unverified":
            continue
        for row in archive["records"]:
            count += 1
            if count > MAX_OBSERVATIONS:
                raise DataValidationError("D620 observation budget exceeded")
            symbol = row["symbol"]
            if type(symbol) is not str or not _SYMBOL.fullmatch(symbol):
                raise DataValidationError("D620 invalid schedule symbol")
            epoch = _time(row["advertised_funding_at_ms"])
            first = row["first"]
            if (_time(first["exchange_at_ms"]) > _time(first["received_at_ms"])
                    or first["next_funding_at_ms"] != epoch):
                raise DataValidationError("D620 first schedule identity mismatch")
            if first["received_at_ms"] > cutoff_ms:
                continue
            key = (symbol,epoch)
            coverage = result.setdefault(key, [False, False])
            for index, name in enumerate(("before","after")):
                sample = row[name]
                if sample is None:
                    continue
                at = _time(sample["exchange_at_ms"])
                received = _time(sample["received_at_ms"])
                if received < at:
                    raise DataValidationError("D620 schedule sample clock invalid")
                if name == "before":
                    valid = 0 < epoch-at <= 10_000 and sample["next_funding_at_ms"] == epoch
                else:
                    valid = 0 <= at-epoch <= 10_000
                if not valid:
                    raise DataValidationError("D620 invalid boundary observation")
                if received <= cutoff_ms:
                    coverage[index] = True
    return result


def schedule_exposure(traces, archives, *, cutoff_ms):
    """Observed possible exposure to advertised events; not a funding amount.

    An active position has evidence only up to its journal checkpoint.
    Missing or unobserved schedules do not prove absence of a funding charge.
    """
    _time(cutoff_ms)
    schedules = _schedule_rows(archives, cutoff_ms=cutoff_ms)
    by_symbol = defaultdict(list)
    for (symbol,epoch), near in sorted(schedules.items()):
        if epoch+GUARD_MS <= cutoff_ms:
            by_symbol[symbol].append((epoch,near))
    stats=Counter()
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            if t.checkpoint_ms > cutoff_ms:
                raise DataValidationError("D620 future journal checkpoint")
            final=t.checkpoint_ms if t.remaining else t.exits[-1].at_ms
            found=False
            for epoch,near in by_symbol[t.symbol]:
                early,late=epoch-GUARD_MS,epoch+GUARD_MS
                if late<t.opened_at_ms or early>final:
                    continue
                if t.remaining and late>t.checkpoint_ms:
                    stats["active_boundary_incomplete"]+=1
                    continue
                qmax=t.units-sum((f.units for f in t.exits if f.at_ms<early),Decimal(0))
                qmin=(t.units-sum((f.units for f in t.exits if f.at_ms<=late),Decimal(0))
                      if t.opened_at_ms<early else Decimal(0))
                if qmax<=0:
                    continue
                found=True
                stats["possible_position_events"]+=1
                stats["positive_minimum_quantity"]+=qmin>0
                stats["quantity_boundary_uncertain"]+=qmin!=qmax
                stats["both_near_samples"]+=all(near)
            stats["positions_with_observed_possible_event"]+=found
            stats["positions_without_observed_possible_event"]+=not found
    return {"status":"advertised_schedule_exposure_only",
            "distinct_advertised_symbol_events":len(schedules),
            "mature_advertised_symbol_events":sum(len(v) for v in by_symbol.values()),
            **dict(stats),"funding_calendar_verified":False,
            "funding_settlement_verified":False,"funding_cost_quote":None,
            "missing_schedule_implies_zero":False,"orders_sent":False}


def read_schedule_exposure(traces, *, paper_directory: Path, cutoff_ms: int):
    home=_private_directory(paper_directory)
    names=[]
    for p in home.iterdir():
        m=_NAME.fullmatch(p.name)
        if m:
            names.append(m[1])
            if len(names)>MAX_ARCHIVES:
                raise DataValidationError("D620 archive cap exceeded")
    archives=[]
    records=0
    for digest in sorted(names):
        archive=read_observation_archive(home,digest)
        records+=len(archive["records"])
        if records>MAX_OBSERVATIONS:
            raise DataValidationError("D620 archive observation cap exceeded")
        archives.append(archive)
    return {**schedule_exposure(traces,archives,cutoff_ms=cutoff_ms),
            "archives_checked":len(names),
            "archive_names_sha256":sha256("\n".join(sorted(names)).encode("ascii")).hexdigest(),
            "public_archives":sum(a["source_mode"]=="public_ws_observed_unverified" for a in archives),
            "public_gets":0}


def _pair_returns(archive, left, right, *, returns):
    series=dict(archive.series)
    if left.symbol not in series or right.symbol not in series:
        return None
    vectors=[]
    grid=None
    for t in (left,right):
        bars=series[t.symbol][-returns-1:]
        if len(bars)!=returns+1:
            return None
        times=tuple(b.open_time_ms for b in bars)
        if (times[-1]+HOUR!=archive.window_end_ms
                or any(b.symbol!=t.symbol or b.interval!="1h"
                       or b.close<=0 or not b.close.is_finite() for b in bars)
                or any(b-a!=HOUR for a,b in zip(times,times[1:]))):
            return None
        if grid is not None and times!=grid:
            return None
        grid=times
        sign=Decimal(1 if t.side=="LONG" else -1)
        vectors.append(tuple(sign*(b.close/a.close-1) for a,b in zip(bars,bars[1:])))
    return _corr(*vectors)


def causal_entry_correlation(traces, archives, *, returns=23,
                             maximum_archive_age_ms=2*HOUR):
    """Measure pair correlation before the later opening of actual PAPER legs.

    D461 price-return correlation, not marks, equity, covariance or a limit
    applied by the engine. No future archive, gaps, interpolation or zero
    correlation substituted. Exact same-ms close/open pairs are ambiguous
    and excluded from definite overlap.
    """
    if (type(returns) is not int or not 3<=returns<=121
            or type(maximum_archive_age_ms) is not int
            or not HOUR<=maximum_archive_age_ms<=24*HOUR):
        raise DataValidationError("D620 invalid correlation window")
    ordered=sorted(traces,key=lambda t:(t.opened_at_ms,t.position_id))
    archived=sorted((a for a in archives if a.source_mode=="public_rest_observed_unverified"),
                    key=lambda a:(a.captured_at_ms,a.window_end_ms),reverse=True)
    active=[]
    inventory_cutoff=max((t.checkpoint_ms for t in ordered),default=0)
    counts=Counter()
    vals=[]
    digests=set()
    with localcontext(_EXACT_CONTEXT):
        for t in ordered:
            at=t.opened_at_ms
            retained=[]
            for other in active:
                end=inventory_cutoff if other.remaining else other.exits[-1].at_ms
                if end==at and not other.remaining:
                    counts["same_ms_close_open_ambiguous"]+=1
                if end>at or (other.remaining and end==at):
                    retained.append(other)
            active=retained
            for other in active:
                counts["overlap_pairs"]+=1
                if counts["overlap_pairs"]>MAX_PAIRS:
                    raise DataValidationError("D620 correlation pair budget exceeded")
                available=[a for a in archived if a.captured_at_ms<=at
                           and 0<=at-a.window_end_ms<=maximum_archive_age_ms
                           and t.symbol in a.symbols and other.symbol in a.symbols]
                if not available:
                    counts["missing_causal_archive"]+=1
                    continue
                # Most recently captured compatible archive only, not one
                # selected retrospectively for a favorable coefficient.
                a=available[0]
                rho=_pair_returns(a,t,other,returns=returns)
                if rho is None:
                    counts["insufficient_or_constant_returns"]+=1
                    continue
                counts["evaluated_pairs"]+=1
                counts["positive_pairs"]+=rho>0
                counts["negative_pairs"]+=rho<0
                vals.append(rho)
                digests.add(a.digest_sha256)
            active.append(t)
        return {"status":"causal_trade_close_correlation_diagnostic",
                "lookback_returns":returns,"maximum_archive_age_ms":maximum_archive_age_ms,
                **dict(counts),"mean_direction_adjusted_correlation":_q(sum(vals,Decimal(0))/len(vals)) if vals else None,
                "max_direction_adjusted_correlation":_q(max(vals)) if vals else None,
                "min_direction_adjusted_correlation":_q(min(vals)) if vals else None,
                "source_archives_used":len(digests),
                "source_archive_set_sha256":sha256("\n".join(sorted(digests)).encode("ascii")).hexdigest(),
                "complete_pair_coverage":bool(counts["overlap_pairs"]) and counts["overlap_pairs"]==len(vals),
                "open_legs_carried_to_inventory_cutoff":True,
                "mark_correlation_verified":False,"risk_gate_applied":False,
                "orders_sent":False,"public_gets":0}


def read_causal_entry_correlation(traces, *, history_directory: Path,
                                  cutoff_ms: int, returns=23):
    archives=read_comparison_archives(history_directory,now_ms=_time(cutoff_ms))
    return {**causal_entry_correlation(traces,archives,returns=returns),
            "bounded_recent_archive_count":len(archives)}
