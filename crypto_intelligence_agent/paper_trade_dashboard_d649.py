"""D649 owner-only presentation of the checked D619 fill inventory.

No new execution, fee, funding or strategy model. Full opening costs are
included once, even for positions still open. Per-position funding bounds are
collected from the existing authorized D621/D635 calculation, never inferred
from an aggregate or a missing event. No raw journal IDs are exposed.
"""
from collections import Counter, defaultdict
from decimal import Decimal, localcontext
from hashlib import sha256

from .j4_paper_portfolio_finance_d619 import _flows, _v, _display, ZERO
from .synthetic_manual_exit_replay import _EXACT_CONTEXT
from .market_data import DataValidationError


def build_trade_dashboard(traces, report, position_funding, funding):
    with localcontext(_EXACT_CONTEXT):
        rows=[]
        counts=Counter()
        assets=defaultdict(lambda: [0, ZERO])
        close_groups=defaultdict(lambda: ZERO)
        gross_counts=Counter()
        gross_assets=defaultdict(lambda: [0,ZERO])
        gross_groups=defaultdict(lambda: ZERO)
        gross_closed=gross_profit=gross_loss=gross_active=ZERO
        gross=fees=slip=closed_net=profit=loss=active_net=ZERO
        covered_low=covered_high=covered_net=ZERO
        ids=set()
        for t in traces:
            if t.position_id in ids:
                raise DataValidationError("D649 duplicate position identity")
            ids.add(t.position_id)
            flows=_flows(t)
            g=sum((g for _,_,g,_,_ in flows),ZERO)
            f=sum((f for _,_,_,f,_ in flows),ZERO)
            s=sum((s for _,_,_,_,s in flows),ZERO)
            n=g-f-s
            gross+=g;fees+=f;slip+=s
            closed=not t.remaining
            status="CLOSED" if closed else "PARTIAL" if t.exits else "OPEN"
            outcome=("winner" if n>0 else "loser" if n<0 else "flat") if closed else "active"
            counts[outcome]+=1
            gross_outcome=("winner" if g>0 else "loser" if g<0 else "flat") if closed else "active"
            gross_counts[gross_outcome]+=1
            if closed:
                gross_closed+=g
                gross_profit+=max(g,ZERO)
                gross_loss+=min(g,ZERO)
                gross_assets[t.symbol][0]+=1
                gross_assets[t.symbol][1]+=g
                gross_groups[t.exits[-1].at_ms]+=g
                closed_net+=n
                profit+=max(n,ZERO)
                loss+=min(n,ZERO)
                assets[t.symbol][0]+=1
                assets[t.symbol][1]+=n
                close_groups[t.exits[-1].at_ms]+=n
            else:
                active_net+=n
                gross_active+=g
            bounds=position_funding.get(t.position_id)
            if bounds is not None:
                lo,hi=bounds
                if not closed or not lo.is_finite() or not hi.is_finite() or lo>hi:
                    raise DataValidationError("D649 invalid position funding bounds")
                covered_low+=lo;covered_high+=hi;covered_net+=n
                counts["funding_resolved"]+=1
                netlo=n-hi;nethi=n-lo
                funding_status="conditional"
            else:
                lo=hi=netlo=nethi=None
                funding_status="pending" if closed else "open_not_finalized"
            filled=t.units-t.remaining
            exit_avg=_display(sum((x.units*x.price for x in t.exits),ZERO)/filled) if filled else None
            rows.append({
                "key":sha256(("d649:"+t.position_id).encode()).hexdigest(),
                "symbol":t.symbol,"side":t.side,"status":status,"outcome_before_funding":outcome,
                "opened_at_ms":t.opened_at_ms,"closed_at_ms":t.exits[-1].at_ms if closed else None,
                "checkpoint_ms":t.checkpoint_ms,"entry_price":_v(t.entry_price),
                "average_exit_price":exit_avg,"initial_units":_v(t.units),"remaining_units":_v(t.remaining),
                "margin_quote":_v(t.margin),"leverage":t.leverage,"stop_price":_v(t.stop),
                "gross_quote":_v(g),"gross_outcome":gross_outcome,
                "gross_roi_initial_invested_pct":_display(g/t.margin*100),
                "fees_quote":_v(f),"slippage_quote":_v(s),
                "net_before_funding_quote":_v(n),"roi_initial_margin_before_funding_pct":_display(n/t.margin*100),
                "funding_status":funding_status,"funding_cost_low_quote":_v(lo),"funding_cost_high_quote":_v(hi),
                "net_after_funding_low_quote":_v(netlo),"net_after_funding_high_quote":_v(nethi),
                "roi_after_funding_low_pct":None if netlo is None else _display(netlo/t.margin*100),
                "roi_after_funding_high_pct":None if nethi is None else _display(nethi/t.margin*100),
                "stop_filled_units":_v(t.stop_filled),"runner_filled_units":_v(t.runner_filled),
                "exit_fills":[{"at_ms":x.at_ms,"units":_v(x.units),"price":_v(x.price)} for x in t.exits],
            })
        result=report["position_results"]
        expected={k:result.get(k,0) for k in ("winner","loser","flat")}
        if (len(rows)!=report["positions"] or set(position_funding)-ids or
                counts["active"]!=result.get("open",0) or
                any(counts[k]!=v for k,v in expected.items()) or
                gross!=Decimal(report["gross_realized_quote"]) or
                fees!=Decimal(report["modeled_fees_quote"]) or
                slip!=Decimal(report["modeled_slippage_quote"]) or
                closed_net+active_net!=Decimal(report["cashflow_before_funding_quote"])):
            raise DataValidationError("D649 portfolio reconciliation mismatch")
        closed_count=sum(expected.values())
        if counts["funding_resolved"]:
            if (counts["funding_resolved"]!=funding.get("resolved_closed_positions") or
                    covered_low!=Decimal(funding["covered_subset_cost_low_quote"]) or
                    covered_high!=Decimal(funding["covered_subset_cost_high_quote"]) or
                    covered_net!=Decimal(funding["covered_subset_cashflow_before_funding_quote"])):
                raise DataValidationError("D649 funding reconciliation mismatch")
        elif position_funding or funding.get("resolved_closed_positions",0):
            # Only the explicitly collected authorized per-position bounds
            # can be shown; never distribute an unrelated aggregate.
            raise DataValidationError("D649 missing authorized position funding")
        all_closed=closed_count>0 and counts["funding_resolved"]==closed_count
        cumulative=ZERO;curve=[]
        for at,value in sorted(close_groups.items()):
            cumulative+=value
            curve.append({"closed_at_ms":at,"closed_net_before_funding_quote":_v(cumulative)})
        if cumulative!=closed_net or profit+loss!=closed_net:
            raise DataValidationError("D649 closed trade reconciliation mismatch")
        gross_cumulative=ZERO;gross_curve=[]
        for at,value in sorted(gross_groups.items()):
            gross_cumulative+=value
            gross_curve.append({"closed_at_ms":at,"closed_gross_quote":_v(gross_cumulative)})
        if (gross_cumulative!=gross_closed or gross_profit+gross_loss!=gross_closed
                or gross_closed+gross_active!=gross
                or sum(gross_counts[k] for k in ("winner","loser","flat"))!=closed_count
                or gross_counts["active"]!=counts["active"]):
            raise DataValidationError("D658 gross projection reconciliation mismatch")
        gross_view={"winner":gross_counts["winner"],"loser":gross_counts["loser"],"flat":gross_counts["flat"],
            "closed_result_quote":_v(gross_closed),"closed_profit_quote":_v(gross_profit),
            "closed_loss_quote":_v(gross_loss),"active_realized_quote":_v(gross_active),
            "assets":[{"symbol":symbol,"closed":n,"gross_quote":_v(value)}
                      for symbol,(n,value) in sorted(gross_assets.items(),key=lambda item:(-item[1][1],item[0]))],
            "curve":gross_curve}
        rows.sort(key=lambda x:(x["status"]=="CLOSED",-(x["closed_at_ms"] or x["opened_at_ms"]),x["key"]))
        return {"schema_version":"d649-owner-paper-trade-dashboard-v1",
            "rows":rows,"gross_view":gross_view,"positions":len(rows),"closed":closed_count,"open":counts["active"],
            "winner":counts["winner"],"loser":counts["loser"],"flat":counts["flat"],
            "closed_profit_before_funding_quote":_v(profit),
            "closed_loss_before_funding_quote":_v(loss),
            "closed_net_before_funding_quote":_v(closed_net),
            "active_cashflow_before_funding_quote":_v(active_net),
            "gross_realized_quote":_v(gross),"modeled_fees_quote":_v(fees),"modeled_slippage_quote":_v(slip),
            "cashflow_before_funding_quote":_v(closed_net+active_net),
            "funding_resolved_closed":counts["funding_resolved"],
            "closed_net_after_funding_low_quote":_v(closed_net-covered_high) if all_closed else None,
            "closed_net_after_funding_high_quote":_v(closed_net-covered_low) if all_closed else None,
            "assets":[{"symbol":symbol,"closed":n,"net_before_funding_quote":_v(value)}
                      for symbol,(n,value) in sorted(assets.items(),key=lambda item:(-item[1][1],item[0]))],
            "curve":curve,"account_balance_verified":False,"funding_settlement_verified":False,
            "mark_to_market_available":False,"orders_sent":False,"public_gets":0,"profile_modified":False}
