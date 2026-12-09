"""D635: disjoint immutable funding cohorts, exact conditional aggregate.

Evidence pages remain content addressed by D621 request identity; no reset,
new ledger, network, or inference of venue settlement. The caller chooses
explicit plan hashes, and every frozen trace must match the checked diary.
"""
from collections import Counter
from decimal import Decimal, localcontext
import re

from .j4_paper_recent_funding_d621 import (
    MAX_POSITIONS, read_frozen_plan, assess_recent_funding, _closed,
)
from .j4_paper_portfolio_finance_d619 import _EXACT_CONTEXT
from .market_data import DataValidationError

LEGACY_MAX_COHORTS=32
# Every cohort is nonempty and disjoint; the inventory is already bounded.
MAX_COHORTS=MAX_POSITIONS
_SHA=re.compile(r"[a-f0-9]{64}\Z")


def validate_plan_chain(plans):
    if (type(plans) is not tuple or not 1<=len(plans)<=MAX_COHORTS
            or any(type(p) is not str or not _SHA.fullmatch(p) for p in plans)
            or len(set(plans))!=len(plans)):
        raise DataValidationError("D635 unique bounded funding cohort pins required")
    return plans


def read_cohorts(traces, *, evidence_directory, plan_sha256s):
    plans=validate_plan_chain(plan_sha256s)
    existing={t.position_id:t for t in _closed(traces)}
    seen=set()
    cohorts=[]
    for plan in plans:
        fixed,cutoff,digest,original=read_frozen_plan(evidence_directory,plan)
        if digest!=plan:
            raise DataValidationError("D635 plan identity differs")
        if any(existing.get(t.position_id)!=t for t in fixed):
            raise DataValidationError("D621 frozen closed fill changed or disappeared")
        ids={t.position_id for t in fixed}
        if not ids or seen.intersection(ids):
            raise DataValidationError("D635 overlapping or empty frozen funding cohorts")
        seen.update(ids)
        cohorts.append((fixed,cutoff,digest,original))
    return tuple(cohorts)


def assess_frozen_cohorts(traces, *, evidence_directory, plan_sha256s, position_funding=None):
    cohorts=read_cohorts(traces,evidence_directory=evidence_directory,
                         plan_sha256s=plan_sha256s)
    status=Counter()
    pending=set()
    details=[]
    resolved=events=covered_positions=0
    lower=upper=cashflow=Decimal(0)
    with localcontext(_EXACT_CONTEXT):
        for fixed,cutoff,digest,_ in cohorts:
            r,requests=assess_recent_funding(fixed,evidence_directory=evidence_directory,
                                             closed_before_ms=cutoff,
                                             **({"position_funding":position_funding} if position_funding is not None else {}))
            covered_positions+=len(fixed)
            resolved+=r["resolved_closed_positions"]
            events+=r["observed_exposed_events"]
            status.update(r["status_counts"])
            pending.update(requests)
            if r["resolved_closed_positions"]:
                lower+=Decimal(r["covered_subset_cost_low_quote"])
                upper+=Decimal(r["covered_subset_cost_high_quote"])
                cashflow+=Decimal(r["covered_subset_cashflow_before_funding_quote"])
            details.append({"plan_sha256":digest,"frozen_positions":len(fixed),
                "resolved_closed_positions":r["resolved_closed_positions"],
                "pending_requests":r["pending_requests"],
                "conditionally_covered":r["all_filled_positions_conditionally_covered"]})
        closed=sum(not t.remaining for t in traces)
        active=len(traces)-closed
        outside_closed=closed-covered_positions
        status["outside_frozen_cohort_closed"]=outside_closed
        status["active_position_not_finalized"]=active
        full=bool(traces) and resolved==len(traces)
        def v(n):return format(n,"f")
        return {"schema_version":"d635-disjoint-funding-cohorts-v1",
                "source_mode":"public_rest_observed_unverified",
                "cohorts":details,"frozen_positions":covered_positions,
                "current_positions":len(traces),"current_closed_positions":closed,
                "current_active_positions":active,"closed_positions":closed,
                "active_positions":active,"outside_frozen_cohort":len(traces)-covered_positions,
                "outside_frozen_cohort_closed":outside_closed,
                "resolved_closed_positions":resolved,"observed_exposed_events":events,
                "status_counts":dict(status),"pending_requests":len(pending),
                "all_filled_positions_conditionally_covered":full,
                "covered_subset_cost_low_quote":v(lower) if resolved else None,
                "covered_subset_cost_high_quote":v(upper) if resolved else None,
                "covered_subset_cashflow_before_funding_quote":v(cashflow) if resolved else None,
                "covered_subset_conditional_net_after_funding_low_quote":v(cashflow-upper) if resolved else None,
                "covered_subset_conditional_net_after_funding_high_quote":v(cashflow-lower) if resolved else None,
                "conditional_funding_cost_low_quote":v(lower) if full else None,
                "conditional_funding_cost_high_quote":v(upper) if full else None,
                "conditional_net_after_funding_low_quote":v(cashflow-upper) if full else None,
                "conditional_net_after_funding_high_quote":v(cashflow-lower) if full else None,
                "current_inventory_matches_frozen_closed_traces":True,
                "funding_calendar_verified":False,"funding_settlement_verified":False,
                "mark_coverage_is_boundary_only":True,"orders_sent":False,"public_gets":0}
