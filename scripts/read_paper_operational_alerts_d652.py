"""D652: read-only operational alerts from the existing D649/D509 projections.

No exchange requests, delivery credentials, order actions, new journal or
financial model. An explicit half-open time window makes the same report
replayable; absence of events never certifies continuous observation.
"""
from __future__ import annotations

import argparse
from collections import Counter
from decimal import Decimal, localcontext
import json
import re
import time
from urllib.error import URLError
from urllib.request import (
    HTTPRedirectHandler, ProxyHandler, Request, build_opener,
)

from crypto_intelligence_agent.j2_j4_paper_failure_d579 import CATEGORIES, STAGES

BASE = "http://127.0.0.1:8766/api/"
MAX_BYTES = 32 * 1024 * 1024
DAY = 86_400_000
HEX64 = re.compile(r"[a-f0-9]{64}\Z")
SYMBOL = re.compile(r"[A-Z0-9]{1,30}USDT\Z")
NUMBER = re.compile(r"-?[0-9]+(?:\.[0-9]+)?\Z")
LEASE_STATES = frozenset((
    "last_lease_stale", "last_lease_abstained",
    "last_lease_stopped_for_operator", "confirmed_n50_cohort_not_proven",
    "confirmed_cohort_not_yet_researched", "no_eligible_hypothesis_after_btc_filters",
    "paper_position_recorded_in_lease", "paper_open_pending_in_lease",
    "candidates_without_paper_fill",
))
OPERATOR_STATES = frozenset((
    "starting", "observing_public_lease", "held_only_fallback",
    "between_leases", "stopped", "bounded_run_completed",
    "degraded", "status_stale", "unavailable",
))


class Unavailable(ValueError):
    """Fail closed; CLI does not reveal untrusted source strings."""


def require(value):
    if not value:
        raise Unavailable("unverified_paper_alert_source")


def clock(value):
    require(type(value) is int and 1_600_000_000_000 <= value <= 4_102_444_800_000)
    return value


def amount(value, *, positive=False):
    require(type(value) is str and len(value) <= 100 and NUMBER.fullmatch(value))
    n = Decimal(value)
    require(n.is_finite() and (n > 0 if positive else True))
    return n


def fmt(value):
    return format(value, "f")


def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out)
        out[k] = v
    return out


def invalid_constant(_):
    raise Unavailable("nonfinite_json")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise Unavailable("redirect_denied")


def read_json(path):
    """Fixed loopback GETs only; no proxy, redirects, POST or external URL."""
    require(path in ("paper-trades", "paper-session?limit=10",
                     "paper-decision-funnel", "paper-operator"))
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(Request(BASE+path, headers={"Accept":"application/json"}), timeout=20) as r:
        require(r.status == 200 and r.headers.get_content_type() == "application/json")
        raw = r.read(MAX_BYTES+1)
    require(0 < len(raw) <= MAX_BYTES)
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                       parse_constant=invalid_constant)
    require(type(value) is dict)
    return value


def bounded_count(value, cap=4096):
    require(type(value) is int and 0 <= value <= cap)
    return value


def lease_summary(value, since, until):
    if value is None:
        return {"status":"unavailable","new_terminal_in_window":None}
    require(type(value) is dict
            and value.get("schema_version") == "d509-paper-decision-funnel-v1"
            and value.get("orders_sent") is False
            and value.get("source") == "previous_completed_public_lease_only"
            and value.get("status") in LEASE_STATES)
    at = clock(value["last_lease_at_ms"])
    require(at <= clock(value["sampled_at_ms"])+5000)
    stage, reason = value["primary_failure_stage"], value["primary_failure_category"]
    require(stage in STAGES and reason in CATEGORIES
            and (value["research_cohort_complete"] is None
                 or type(value["research_cohort_complete"]) is bool))
    new = since < at <= until
    return {"status":value["status"],"last_terminal_at_ms":at,
            "new_terminal_in_window":new,"failure_stage":stage,"failure_category":reason,
            "cohort_complete":value["research_cohort_complete"],
            # Only latest terminal receipt is retained by D509.
            "all_intermediate_failures_available":False}


def operator_summary(value):
    if value is None:
        return {"status":"unavailable","heartbeat_at_ms":None}
    require(type(value) is dict
            and value.get("schema_version") == "j5-resident-paper-readonly-d456-v1"
            and value.get("real_orders_sent") is False)
    status = value.get("status")
    require(type(status) is str and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", status))
    heartbeat=value.get("last_reported_at_ms")
    if heartbeat is not None:
        require(clock(heartbeat) <= clock(value["sampled_at_ms"])+5000)
    return {"status":status if status in OPERATOR_STATES else "other_observed_status",
            "heartbeat_at_ms":heartbeat,"uninterrupted_market_coverage_verified":False}


def build_report(trades, session, decision, operator, *, since_ms, until_ms):
    since, until = clock(since_ms), clock(until_ms)
    require(0 < until-since <= DAY)
    require(type(trades) is dict and type(session) is dict
            and trades.get("schema_version") == "d649-owner-paper-trade-dashboard-v1"
            and trades.get("orders_sent") is False and session.get("orders_sent") is False
            and trades.get("public_gets") == 0
            and trades.get("profile_modified") is False
            and trades.get("account_balance_verified") is False
            and trades.get("funding_settlement_verified") is False
            and trades.get("position_inventory_stable_on_readback") is True
            and type(trades.get("history_revision")) is str
            and HEX64.fullmatch(trades["history_revision"])
            and trades["history_revision"] == session.get("history_revision"))
    observed = clock(trades["observed_at_ms"])
    require(until <= observed)
    total=bounded_count(trades["positions"]);closed=bounded_count(trades["closed"])
    active=bounded_count(trades["open"]);resolved=bounded_count(trades["funding_resolved_closed"])
    rows=trades["rows"]
    require(type(rows) is list and len(rows)==total==closed+active
            and resolved<=closed and total==session["position_count"]
            and closed==session["closed_position_count"] and active==session["open_position_count"])
    ids=set();counts=Counter();events=[];n_fills=0
    with localcontext() as ctx:
        ctx.prec=220
        for row in rows:
            require(type(row) is dict and type(row["key"]) is str
                    and HEX64.fullmatch(row["key"]) and row["key"] not in ids
                    and type(row["symbol"]) is str and SYMBOL.fullmatch(row["symbol"])
                    and row["side"] in ("LONG","SHORT")
                    and row["status"] in ("OPEN","PARTIAL","CLOSED"))
            ids.add(row["key"]);counts[row["status"]]+=1
            op=clock(row["opened_at_ms"]);cp=clock(row["checkpoint_ms"])
            require(op<=cp<=observed+5000)
            units=amount(row["initial_units"],positive=True)
            remaining=amount(row["remaining_units"])
            require(0<=remaining<=units and type(row["leverage"]) is int and 1<=row["leverage"]<=200)
            price=amount(row["entry_price"],positive=True)
            margin=amount(row["margin_quote"],positive=True)
            fills=row["exit_fills"]
            require(type(fills) is list)
            n_fills+=len(fills);require(n_fills<=100_000)
            before=within=filled=Decimal(0);last=op;latest=None;in_window=0
            for fill in fills:
                require(type(fill) is dict and set(fill)=={"at_ms","units","price"})
                at=clock(fill["at_ms"]);qty=amount(fill["units"],positive=True)
                p=amount(fill["price"],positive=True)
                require(last<=at<=cp)
                last=at;filled+=qty;require(filled<=units)
                if at<=until:before+=qty
                if since<at<=until:
                    within+=qty;latest=(at,p);in_window+=1
            require(filled+remaining==units)
            is_closed=remaining==0
            require(row["status"]==("CLOSED" if is_closed else "PARTIAL" if fills else "OPEN")
                    and row["closed_at_ms"]==(last if is_closed else None))
            funding=row["funding_status"]
            require(funding in ("conditional","pending","open_not_finalized")
                    and (funding in ("conditional","pending") if is_closed else funding=="open_not_finalized"))
            counts["resolved"]+=int(funding=="conditional")
            # Current closed P&L is the authoritative D649 value. Do not
            # use it for a partial exit in an earlier report window.
            net=amount(row["net_before_funding_quote"])
            low=row["net_after_funding_low_quote"];high=row["net_after_funding_high_quote"]
            if funding=="conditional":
                require(amount(low)<=amount(high))
            else:
                require(low is None and high is None)
            common={"symbol":row["symbol"],"side":row["side"],"leverage":row["leverage"],
                    "entry_price":fmt(price),"margin_quote":fmt(margin),"opened_at_ms":op}
            if since<op<=until:
                events.append({"kind":"ENTRY","at_ms":op,**common,"initial_units":fmt(units)})
            if latest:
                at,p=latest
                ended=is_closed and last<=until
                item={"kind":"CLOSED" if ended else "PARTIAL_EXIT","at_ms":at,**common,
                      "exit_fills_in_window":in_window,"exit_units_in_window":fmt(within),
                      "last_exit_price":fmt(p),"remaining_units_at_cutoff":fmt(units-before)}
                if ended:
                    item.update(net_before_funding_quote=fmt(net),funding_status=funding,
                        net_after_funding_low_quote=low,net_after_funding_high_quote=high)
                events.append(item)
    require(counts["CLOSED"]==closed and counts["OPEN"]+counts["PARTIAL"]==active
            and counts["resolved"]==resolved)
    events.sort(key=lambda x:(x["at_ms"],x["kind"]!="ENTRY",x["symbol"],x["side"],x["opened_at_ms"]))
    return {"schema_version":"d652-paper-operational-alerts-v1","since_exclusive_ms":since,
            "until_inclusive_ms":until,"sampled_at_ms":observed,"events":events,
            "entries":sum(e["kind"]=="ENTRY" for e in events),
            "partial_exits":sum(e["kind"]=="PARTIAL_EXIT" for e in events),
            "closures":sum(e["kind"]=="CLOSED" for e in events),
            "inventory_at_read":{"positions":total,"closed":closed,"open":active,
                                  "funding_resolved_closed":resolved},
            "lease":lease_summary(decision,since,until),"operator":operator_summary(operator),
            "source":"checked_existing_paper_trade_dashboard","read_only":True,
            "external_delivery_verified":False,"orders_sent":False,"market_gets":0,
            "uninterrupted_market_coverage_verified":False}


def optional_read(path):
    try:
        return read_json(path)
    except (URLError,OSError,ValueError,UnicodeError):
        return None


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--since-ms",required=True,type=int)
    p.add_argument("--until-ms",type=int,
                   help="Inclusive UTC cutoff; defaults to local clock immediately before read")
    args=p.parse_args(argv)
    until=args.until_ms if args.until_ms is not None else time.time_ns()//1_000_000
    try:
        trades=read_json("paper-trades")
        session=read_json("paper-session?limit=10")
        report=build_report(trades,session,optional_read("paper-decision-funnel"),
                           optional_read("paper-operator"),since_ms=args.since_ms,until_ms=until)
        print(json.dumps(report,ensure_ascii=True,separators=(",",":")))
        return 0
    except (Unavailable,URLError,OSError,ValueError,KeyError,TypeError,ArithmeticError,
            UnicodeError,RecursionError):
        print(json.dumps({"status":"paper_alert_source_unavailable",
                          "read_only":True,"orders_sent":False,"market_gets":0}))
        return 65


if __name__=="__main__":
    raise SystemExit(main())
