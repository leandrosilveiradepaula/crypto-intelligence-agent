"""D529: continuous causal research on D528 retrospective REST history.

Never fabricate contemporary D461 memberships. Missing bars reset indicators.
Research only; trades are independent conditional paths, not a portfolio.
"""
from __future__ import annotations

from dataclasses import asdict, replace
from datetime import datetime, timezone
from decimal import Decimal, Context, localcontext
from hashlib import sha256

from .j2_bybit_closed_research_bridge import BybitClosedResearchSeries
from .j2_observed_bybit_research import evaluate_observed_bybit_research, _RETROSPECTIVE_STATUS
from .j2_configurable_indicators_d513 import rsi_directions
from .j3_archived_strategy_comparison_d512 import _warmup
from .j3_combination_research_d520 import parse_matrix, parse_stop_grid
from .j3_intrahour_replay_d518 import refine_hourly_path, FIVE_MS
from .j3_long_history_d528 import DAY, HOUR_MS, MAX_DAYS, read_window, decode_plan, canonical
from .j3_observed_exit_scenarios_d517 import (
    empty_replay_totals, accumulate_replay, summarize_replay, MAX_RESEARCH_HOLD_HOURS,
)
from .market_data import DataValidationError
from .j3_funding_replay_d537 import ObservedFundingHistory
from .j3_exposure_diagnostics_d540 import ExposureDiagnostics, MAX_SCENARIOS, MAX_TRACED_PATHS
from .j3_maintenance_stress_d538 import parse_maintenance_grid
from .j3_frozen_validation_d549 import bind_replay
from .j3_entry_research_d530 import EntryExperiment, parse_experiments, entry_events
from .j3_exit_research_d531 import parse_exit_experiments, describe_exit_experiments
from .j3_entry_quality_d653 import parse_quality, quality_features, passes_quality
from .synthetic_intrabar_barriers import ResearchDirection
from .synthetic_margin_envelope import SyntheticMarginBasis

SCHEMA = "d529-retrospective-cohort-replay-v1"
DEFAULT_STOPS = (50,75,100,125,150,200,250)
DEFAULT_HORIZONS = (24,48,72)
_CTX = Context(prec=128)
_PARTS = ("development","validation","holdout")


def partitions(plan, days, *, preserve_recent_90d=False):
    if type(days) is not int or not 30 <= days <= MAX_DAYS:
        raise DataValidationError("D529 use 30..730 historical days")
    if type(preserve_recent_90d) is not bool or (preserve_recent_90d and days<90):
        raise DataValidationError("D534 preserve original 90d reservation only for >=90 days")
    start = plan.cutoff_ms-days*DAY
    a = plan.cutoff_ms-36*DAY if preserve_recent_90d else start+(days*60//100)*DAY
    b = plan.cutoff_ms-18*DAY if preserve_recent_90d else start+(days*80//100)*DAY
    return dict(zip(_PARTS,((start,a),(a,b),(b,plan.cutoff_ms))))


def contiguous_runs(bars):
    start = 0
    for i in range(1,len(bars)):
        if bars[i].open_time_ms != bars[i-1].open_time_ms+HOUR_MS:
            yield bars[start:i]
            start = i
    if bars:
        yield bars[start:]


def bars_digest(bars):
    h=sha256()
    for b in bars:
        h.update(canonical([b.exchange,b.market,b.symbol,b.interval,b.open_time_ms,
            b.close_time_ms,str(b.open),str(b.high),str(b.low),str(b.close),
            str(b.base_volume),str(b.quote_volume),b.quality])+b"\n")
    return h.hexdigest()


def btc_returns(bars):
    out={}
    with localcontext(_CTX):
        for run in contiguous_runs(bars):
            for i in range(23,len(run)):
                out[run[i].close_time_ms+1]=run[i].close/run[i-23].open-1
    return out


def make_policies(owner,matrix_raw,entry_experiments_raw=None):
    periods,profiles,labels=parse_matrix(matrix_raw)
    base=replace(owner.research,entry_mode="breakout",indicators=None)
    cross=replace(base,entry_mode="ema_cross",ema_cross_periods=periods)
    settings={"breakout":(base,Decimal(0),None),"ema_cross":(cross,Decimal(0),None)}
    warmup=_warmup(base,periods)
    for item in profiles:
        name,selection,threshold=item[:3]
        veto=item[3] if len(item)==4 else None
        if selection is not None and selection.rsi is not None and selection.rsi.enabled:
            raise DataValidationError("D529 RSI is confirmation only, not a trigger")
        cfg=base if selection is None else replace(base,entry_mode="indicator_combo",indicators=selection)
        settings[name]=(cfg,threshold,veto)
        if selection is not None:
            warmup=max(warmup,selection.minimum_closed_bars(cfg.features.quote_volume_period))
        if veto is not None:
            warmup=max(warmup,veto.period+2)
    if entry_experiments_raw is not None:
        for name,label,cfg,threshold,veto in parse_experiments(entry_experiments_raw):
            if name in settings:
                raise DataValidationError("D530 experiment name collides with base matrix")
            settings[name]=(cfg,threshold,veto)
            labels[name]=label
            warmup=max(warmup,cfg.warmup,veto.period+2 if veto is not None else 0)
    return settings,labels,warmup


def _add(dst,src):
    with localcontext(_CTX):
        for k,v in src.items():
            if isinstance(v,dict):
                for n,value in v.items():
                    dst[k][n]+=value
            else:
                dst[k]+=v


def _regime(ret):
    return "BTC_up" if ret>Decimal(".01") else "BTC_down" if ret<Decimal("-.01") else "BTC_sideways"


def run_long_replay(*,home,plan,owner_policy,matrix_raw,days=90,
                    partition="development",horizons=DEFAULT_HORIZONS,
                    stops=DEFAULT_STOPS,resolution="1h",
                    confirm_frozen_hypotheses=False,progress=None,
                    entry_experiments_raw=None,exit_experiments_raw=None,
                    strategy_names=None,research_max_horizon_hours=72,
                    target_diagnostics=False,separate_open_mark=False,
                    preserve_recent_90d=False,observed_funding=False,maintenance_stress_bps=(),
                    exposure_diagnostics=False,frozen_financial_validation=None,
                    expected_frozen_sha256=None,review_preperiod_mark=False,
                    entry_quality_raw=None,entry_quality_symbols=None):
    quality = None
    if entry_quality_raw is not None:
        if (partition != "development" or frozen_financial_validation is not None
                or expected_frozen_sha256 is not None or review_preperiod_mark
                or strategy_names is None):
            raise DataValidationError("D653 explicit focused development only; no frozen waiver")
        quality = parse_quality(entry_quality_raw)
    if entry_quality_symbols is not None and quality is None:
        raise DataValidationError("D653 symbol pilot requires explicit quality matrix")
    maintenance_grid=parse_maintenance_grid(maintenance_stress_bps)
    if maintenance_grid and not observed_funding:
        raise DataValidationError("D538 maintenance stress requires observed funding")
    plan=decode_plan(plan.encode())
    members=plan.members
    if entry_quality_symbols is not None:
        allowed={symbol for symbol,_ in members if symbol!="BTCUSDT"}
        if (type(entry_quality_symbols) not in (tuple,list) or not entry_quality_symbols
                or any(type(s) is not str or s not in allowed for s in entry_quality_symbols)
                or len(set(entry_quality_symbols))!=len(entry_quality_symbols)):
            raise DataValidationError("D653 pilot requires unique existing non-BTC members")
        # Original frozen plan is retained for every read and digest. A pilot
        # is explicitly a subset of the cohort, never a replacement plan.
        members=tuple((symbol,launch) for symbol,launch in members
                      if symbol=="BTCUSDT" or symbol in entry_quality_symbols)
    if (partition not in _PARTS or type(confirm_frozen_hypotheses) is not bool
            or (partition=="holdout" and not confirm_frozen_hypotheses)
            or resolution not in ("1h","5m") or type(horizons) not in (tuple,list)
            or not 1<=len(horizons)<=6
            or type(research_max_horizon_hours) is not int
            or not 72<=research_max_horizon_hours<=MAX_RESEARCH_HOLD_HOURS
            or type(target_diagnostics) is not bool
            or type(separate_open_mark) is not bool
            or type(preserve_recent_90d) is not bool
            or type(observed_funding) is not bool
            or type(review_preperiod_mark) is not bool
            or (review_preperiod_mark and (not observed_funding or days!=365
                or resolution!="5m" or not preserve_recent_90d))
            or type(exposure_diagnostics) is not bool
            or (exposure_diagnostics and partition!="development")
            or (observed_funding and partition!="development"
                and frozen_financial_validation is None)
            or any(type(x) is not int or not 1<=x<=research_max_horizon_hours for x in horizons)
            or tuple(sorted(set(horizons)))!=tuple(horizons)
            or owner_policy.leverage.for_new_positions!=50):
        raise DataValidationError("D529 explicit partition, resolution, ordered horizons and 50x required")
    grid=parse_stop_grid(stops,allow_single=True)
    if not grid:
        raise DataValidationError("D529 explicit stop grid required")
    horizons=tuple(horizons)
    frozen=None
    if frozen_financial_validation is not None or expected_frozen_sha256 is not None:
        frozen=bind_replay(frozen_financial_validation,expected_frozen_sha256,
            plan=plan,owner_policy=owner_policy,matrix_raw=matrix_raw,
            entry_raw=entry_experiments_raw,exit_raw=exit_experiments_raw,
            partition=partition,days=days,resolution=resolution,horizons=horizons,
            stops=grid,strategies=strategy_names,
            research_max_horizon_hours=research_max_horizon_hours,
            confirm_frozen_hypotheses=confirm_frozen_hypotheses,
            preserve_recent_90d=preserve_recent_90d,separate_open_mark=separate_open_mark,
            target_diagnostics=target_diagnostics,observed_funding=observed_funding,
            maintenance_grid=maintenance_grid,exposure_diagnostics=exposure_diagnostics)
    splits=partitions(plan,days,preserve_recent_90d=preserve_recent_90d)
    base_start=splits["development"][0]
    start,end=splits[partition]
    last_decision=end-max(horizons)*HOUR_MS
    if research_max_horizon_hours>168:
        if days<365 or not separate_open_mark or not preserve_recent_90d:
            raise DataValidationError("D534 multiweek research requires annual base, open accounting and reserved recent tail")
        if last_decision<=start:
            raise DataValidationError("D534 horizon leaves no decisions in selected partition")
    settings,labels,warmup=make_policies(owner_policy,matrix_raw,entry_experiments_raw)
    # Compute shared warmup from the entire matrix, even when replaying a subset.
    if strategy_names is not None:
        if (type(strategy_names) not in (tuple,list) or not strategy_names
                or any(type(name) is not str or name not in settings for name in strategy_names)
                or len(set(strategy_names))!=len(strategy_names)):
            raise DataValidationError("D532 unique known strategy names required")
        settings={name:settings[name] for name in strategy_names}
        labels={name:labels[name] for name in strategy_names}
    quality_variants={}
    quality_parents={}
    roundtrip_cost_bps=None
    if quality is not None:
        warmup=max(warmup,quality.lookback_hours+1)
        p=owner_policy.exits
        with localcontext(_CTX):
            roundtrip_cost_bps=(p.entry_fee_bps+p.exit_fee_bps+
                p.entry_adverse_slippage_bps+p.exit_adverse_slippage_bps)
        if roundtrip_cost_bps<=0:
            raise DataValidationError("D653 positive reference roundtrip cost required")
        for name in settings:
            quality_variants[name]=[]
            for gate in quality.gates:
                child=name+"__"+gate.name
                if child in labels:
                    raise DataValidationError("D653 gate identity collision")
                labels[child]=labels[name]+" / "+gate.name
                quality_variants[name].append((child,gate))
                quality_parents[child]=(name,gate)
    notional=owner_policy.margin_quote*Decimal(50)
    margin=SyntheticMarginBasis(owner_policy.margin_quote,50,notional,"SYNTHETIC_USDT")
    use_exit_experiments=exit_experiments_raw is not None
    variants=(parse_exit_experiments(exit_experiments_raw,owner_policy.exits)
              if use_exit_experiments else {"owner_baseline":(owner_policy.exits,None,"Perfil de referência")})
    exits={(name,stop):(replace(p,stop_distance_bps=Decimal(stop)),m)
           for name,(p,m,_) in variants.items() for stop in grid}
    scenario_count=len(labels)*len(horizons)*len(exits)
    if frozen is not None and (scenario_count!=96 or sorted(variants)!=frozen["exit_variants"]):
        raise DataValidationError("D549 frozen grid mismatch")
    if scenario_count>3000:
        raise DataValidationError("D531 research grid exceeds 3000 scenarios")
    if exposure_diagnostics and scenario_count>MAX_SCENARIOS:
        raise DataValidationError("D540 use focused grids for exposure diagnostics")
    diagnostics={}
    traced_paths=0
    duration=HOUR_MS if resolution=="1h" else FIVE_MS
    def fresh():
        return empty_replay_totals(include_payoff=use_exit_experiments,
                                   include_target_diagnostics=target_diagnostics,
                                   include_open_mark=separate_open_mark,
                                   include_observed_funding=observed_funding,
                                   maintenance_grid=maintenance_grid)
    btc=read_window(home,plan,"BTCUSDT","1h",base_start,end,allow_gaps=True)
    manifest={"BTCUSDT":{"1h":{"count":len(btc),"sha256":bars_digest(btc)}}}
    market=btc_returns(btc)
    totals={}
    veto_counts={}
    directions={}
    expected=eligible=0
    covered={h:0 for h in horizons}
    monthly_coverage={}
    def record(key,one):
        if key not in totals:
            totals[key]=fresh()
        _add(totals[key],one)
    for symbol,launch in members:
        if symbol=="BTCUSDT":
            continue
        launch_open=((launch+HOUR_MS-1)//HOUR_MS)*HOUR_MS
        first_decision=max(start,max(base_start,launch_open)+warmup*HOUR_MS)
        expected+=max(0,(last_decision-first_decision)//HOUR_MS+1)
        hourly=read_window(home,plan,symbol,"1h",base_start,end,allow_gaps=True)
        manifest[symbol]={"1h":{"count":len(hourly),"sha256":bars_digest(hourly)}}
        if any(b.open_time_ms<launch_open for b in hourly):
            raise DataValidationError("D529 prelaunch candle")
        funding_history=None
        if observed_funding and max(start,launch_open)<end:
            funding_history=ObservedFundingHistory.load(home,plan,symbol,max(start,launch_open),end,resolution,
                **({"review_preperiod_mark":True} if review_preperiod_mark else {}))
            manifest[symbol]["observed_funding"]=funding_history.manifest
        fine_index={}
        good_hours=set()
        if resolution=="5m":
            finer=read_window(home,plan,symbol,"5m",start,end,allow_gaps=True)
            manifest[symbol]["5m"]={"count":len(finer),"sha256":bars_digest(finer)}
            fine_index={b.open_time_ms:b for b in finer}
            wrapped={symbol:fine_index}
            good_hours={b.open_time_ms for b in hourly if b.open_time_ms>=start
                        and refine_hourly_path((b,),wrapped) is not None}
        for run in contiguous_runs(hourly):
            if len(run)<warmup:
                continue
            # Prefix count of uncorroborated hours avoids scanning months of
            # candles for each hourly decision and each requested horizon.
            missing_prefix=[0]
            if resolution=="5m":
                for b in run:
                    missing_prefix.append(missing_prefix[-1]+int(b.open_time_ms not in good_hours))
            series=BybitClosedResearchSeries(run,bars_digest(run),plan.digest,_RETROSPECTIVE_STATUS)
            by_config={}
            gates={}
            closes=tuple(b.close for b in run)
            for cfg,threshold,veto in settings.values():
                if cfg not in by_config:
                    if type(cfg) is EntryExperiment:
                        by_config[cfg]=entry_events(run,cfg)
                    else:
                        found=evaluate_observed_bybit_research(series,config=cfg,
                            decision_at_ms=run[-1].close_time_ms+1,close_safety_ms=1,
                            allow_rest_historical_research=True,all_retrospective_hypotheses=True)
                        by_config[cfg]={h.earliest_research_at_ms:h.side.value for h in found.hypotheses}
                if veto is not None and veto not in gates:
                    gates[veto]=rsi_directions(closes,veto)
            for i in range(warmup-1,len(run)):
                at=run[i].close_time_ms+1
                if not first_decision<=at<=last_decision or at not in market:
                    continue
                eligible+=1
                month=datetime.fromtimestamp(at//1000,timezone.utc).strftime("%Y-%m")
                groups=("all","month:"+month,"regime:"+_regime(market[at]))
                bucket=monthly_coverage.setdefault(month,{"eligible":0,"covered":{h:0 for h in horizons}})
                bucket["eligible"]+=1
                availability={}
                for h in horizons:
                    j=i+1+h
                    ok=j<=len(run) and (resolution=="1h" or
                        missing_prefix[j]==missing_prefix[i+1])
                    availability[h]=ok
                # D533 extended comparison uses exactly the same complete paths
                # across horizons: an incomplete longest path excludes all shorter ones.
                if research_max_horizon_hours>=168:
                    availability={h:availability[max(horizons)] for h in horizons}
                for h,ok in availability.items():
                    covered[h]+=int(ok)
                    bucket["covered"][h]+=int(ok)
                with localcontext(_CTX):
                    relative=run[i].close/run[i-23].open-1-market[at]
                accepted={}
                quality_cache={}
                for name,(cfg,threshold,veto) in settings.items():
                    side=by_config[cfg].get(at)
                    t=threshold/Decimal(10000)
                    if not (side=="LONG" and relative>t or side=="SHORT" and relative<-t):
                        continue
                    if veto is not None:
                        ok=gates[veto][i]==(1 if side=="LONG" else -1)
                        for h in horizons:
                            v=veto_counts.setdefault((h,name),{"checked":0,"rejected":0,
                                "covered_checked":0,"covered_rejected":0})
                            v["checked"]+=1
                            v["rejected"]+=int(not ok)
                            v["covered_checked"]+=int(availability[h])
                            v["covered_rejected"]+=int(availability[h] and not ok)
                        if not ok:
                            continue
                    names=[name]
                    if quality is not None:
                        if side not in quality_cache:
                            quality_cache[side]=quality_features(
                                run[i-quality.lookback_hours:i+1],decision_at_ms=at,
                                side=side,lookback_hours=quality.lookback_hours,
                                roundtrip_cost_bps=roundtrip_cost_bps)
                        names.extend(child for child,gate in quality_variants[name]
                                     if passes_quality(gate,quality_cache[side]))
                    accepted.setdefault(side,[]).extend(names)
                    for accepted_name in names:
                        for h in horizons:
                            counts=directions.setdefault((h,accepted_name),{"LONG":0,"SHORT":0,
                                "covered_LONG":0,"covered_SHORT":0})
                            counts[side]+=1
                            counts["covered_"+side]+=int(availability[h])
                for h in horizons if accepted else ():
                    path=None
                    if availability[h]:
                        path=(run[i+1:i+1+h] if resolution=="1h" else
                              tuple(fine_index[t] for t in range(at,at+h*HOUR_MS,FIVE_MS)))
                    for side,names in accepted.items():
                        for (variant,stop),(policy,management) in exits.items():
                            one=fresh()
                            outcomes=accumulate_replay(one,path,direction=ResearchDirection(side),
                                decision_end_ms=at,now_ms=plan.observed_at_ms,margin=margin,
                                policy=policy,research_max_horizon_hours=research_max_horizon_hours,
                                management=management,observed_funding=funding_history,
                                maintenance_grid=maintenance_grid,return_exposure=exposure_diagnostics)
                            for name in names:
                                if outcomes is not None:
                                    traced_paths+=1
                                    if traced_paths>MAX_TRACED_PATHS:
                                        raise DataValidationError("D540 exposure diagnostic path budget exceeded")
                                    for order,outcome in outcomes.items():
                                        diag_key=(h,variant,stop,name,order)
                                        if diag_key not in diagnostics:
                                            diagnostics[diag_key]=ExposureDiagnostics(duration)
                                        diagnostics[diag_key].record(symbol=symbol,
                                            direction=ResearchDirection(side),start=at,
                                            end=path[-1].close_time_ms+1,
                                            changes=outcome.exposure_changes,
                                            residual=outcome.horizon_residual_fraction,
                                            net=outcome.conditional_before_funding_quote)
                                for group in groups+(("side:"+side,) if quality is not None else ()):
                                    record((h,variant,stop,name,group),one)
        if progress is not None:
            progress(len(manifest),len(members))
    def summary(key,group):
        return summarize_replay(totals.get((*key,group),fresh()),margin=margin)
    result=[]
    for h in horizons:
        for variant,stop in exits:
            rows=[]
            for name,label in labels.items():
                key=(h,variant,stop,name)
                row=summary(key,"all")
                counts=directions.get((h,name),{"LONG":0,"SHORT":0,"covered_LONG":0,"covered_SHORT":0})
                if (counts["LONG"]+counts["SHORT"]!=row["candidate_count"]
                        or counts["covered_LONG"]+counts["covered_SHORT"]!=row["complete_path_count"]):
                    raise DataValidationError("D529 inconsistent signal/path counts")
                v=veto_counts.get((h,name))
                if v is not None and (v["checked"]-v["rejected"]!=row["candidate_count"]
                    or v["covered_checked"]-v["covered_rejected"]!=row["complete_path_count"]):
                    raise DataValidationError("D529 RSI veto count mismatch")
                if exposure_diagnostics:
                    row["exposure_diagnostics"]={}
                    for order in ("adverse_first","favorable_first"):
                        diag=diagnostics.pop((*key,order),None)
                        if diag is None:
                            diag=ExposureDiagnostics(duration)
                        row["exposure_diagnostics"][order]=diag.summary(
                            expected_count=row["complete_path_count"],
                            expected_net=row[order]["conditional_before_funding_quote"])
                quality_info={}
                if quality is not None:
                    quality_info["by_side"]={s:summary(key,"side:"+s) for s in ("LONG","SHORT")}
                    if name in quality_parents:
                        parent,gate=quality_parents[name]
                        parent_counts=directions.get((h,parent),{"LONG":0,"SHORT":0,
                            "covered_LONG":0,"covered_SHORT":0})
                        if any(counts[k]>parent_counts[k] for k in counts):
                            raise DataValidationError("D653 filtered set exceeds parent")
                        checked=parent_counts["LONG"]+parent_counts["SHORT"]
                        covered_checked=parent_counts["covered_LONG"]+parent_counts["covered_SHORT"]
                        quality_info["entry_quality"]={"parent":parent,"gate":asdict(gate),
                            "checked":checked,"rejected":checked-row["candidate_count"],
                            "covered_checked":covered_checked,
                            "covered_rejected":covered_checked-row["complete_path_count"]}
                rows.append({"name":name,"label":label,**row,"directions":counts,"rsi_veto":v,**quality_info,
                    "by_month":{m:summary(key,"month:"+m) for m in sorted(monthly_coverage)},
                    "by_btc_regime":{g:summary(key,"regime:"+g)
                                     for g in ("BTC_up","BTC_down","BTC_sideways")}})
            result.append({"horizon_hours":h,"stop_bps":stop,"rows":rows,
                           "common_covered_symbol_hours":covered[h],
                           **({"exit_variant":variant} if use_exit_experiments else {})})
    return {"schema_version":SCHEMA,
            "status":"exploratory_replay_completed" if any(covered.values()) else "no_complete_common_paths",
            "requested_days":days,"partition":partition,"partition_ranges_ms":splits,
            "decision_range_ms":[start,last_decision],"horizons_hours":list(horizons),
            "stop_grid_bps":list(grid),"scenario_count":len(labels)*len(horizons)*len(exits),
            "resolution":resolution,"leverage_at_intent":50,"warmup_hours":warmup,
            "expected_symbol_hours_after_launch":expected,"eligible_symbol_hours":eligible,
            "excluded_missing_warmup_or_btc":expected-eligible,
            "covered_symbol_hours_by_horizon":covered,"monthly_coverage":monthly_coverage,
            "manifest":{"plan_sha256":plan.digest,"matrix_sha256":sha256(matrix_raw).hexdigest(),
                        "data":manifest,
                        **({"selected_strategy_names":list(settings)} if strategy_names is not None else {}),
                        **({"entry_quality_sha256":sha256(entry_quality_raw).hexdigest()}
                           if quality is not None else {}),
                        **({"entry_quality_pilot_symbols":[s for s,_ in members if s!="BTCUSDT"]}
                           if entry_quality_symbols is not None else {}),
                        **({"entry_experiments_sha256":sha256(entry_experiments_raw).hexdigest()}
                           if entry_experiments_raw is not None else {}),
                        **({"exit_experiments_sha256":sha256(exit_experiments_raw).hexdigest()}
                           if use_exit_experiments else {})},
            **({"entry_quality":{"matrix":asdict(quality),"roundtrip_reference_cost_bps":roundtrip_cost_bps,
                "method":"prior_directional_open_to_extreme_median_divided_by_reference_cost",
                "signal_bar_excluded_from_room":True,"veto_after_original_trigger_and_cooldown":True,
                "forecast_verified":False,"development_only":True,
                "cohort_pilot_only":entry_quality_symbols is not None,
                "original_plan_member_count":len(plan.members),
                "evaluated_non_btc_member_count":sum(s!="BTCUSDT" for s,_ in members)}} if quality is not None else {}),
            "common_research_filters":asdict(owner_policy.research),
            "common_exit_policy":asdict(owner_policy.exits),
            **({"exit_variants":describe_exit_experiments(variants),
                "protect_and_trail_activation":"next_bar_only_entry_price_not_net_breakeven"}
               if use_exit_experiments else {}),
            "indicator_state":"continuous_causal_per_contiguous_run_not_D526_rolling_reseed",
            "cohort_origin":"current_D451_provisional_survivors",
            "historical_marketwide_top50_verified":False,
            "regime_definition":"descriptive BTC trailing 24h return above/below +/-1 percent",
            "entry_reference":"next_trade_bar_open_ex_post",
            "all_horizons_share_same_decision_grid":True,"partition_crossing_paths_excluded":True,
            **({"research_max_horizon_hours":research_max_horizon_hours,
                "horizons_require_longest_complete_path":True}
               if research_max_horizon_hours>=168 else {}),
            **({"separate_open_mark":True,"residual_is_open_at_observation_end":True,
                "positive_count_includes_open_marks":True} if separate_open_mark else {}),
            **({"preserve_recent_90d":True,"previously_explored_90d_development_ms":
                [plan.cutoff_ms-90*DAY,plan.cutoff_ms-36*DAY]}
               if preserve_recent_90d else {}),
            **({"target_diagnostics":True} if target_diagnostics else {}),
            **({"observed_funding":True,"funding_calendar_verified":False,
                "funding_method":"observed_events_only_matched_subset_quantity_and_mark_bounds",
                "funding_missing_queries_not_zero":True} if observed_funding else {}),
            **({"maintenance_stress_bps":list(maintenance_grid),
                "maintenance_stress_method":"isolated_proportional_initial_collateral_release_debits_retained_no_profit_or_credit",
                "maintenance_stress_is_not_venue_liquidation":True,
                "maintenance_stress_rewrites_pnl":False,
                "stress_attribution_method":"d545_fixed_exposure_mark_only_and_conditional_funding_matched_pnl",
                "stress_attribution_rewrites_pnl":False,
                "historical_risk_tiers_verified":False} if maintenance_grid else {}),
            **({"exposure_diagnostics":True,"exposure_diagnostic_method":
                "independent_complete_paths_bar_start_reference_not_portfolio",
                "exposure_diagnostic_traced_paths":traced_paths,
                "exposure_diagnostic_excludes_missing_paths":True,
                "exposure_diagnostic_uses_pre_funding_pnl":True} if exposure_diagnostics else {}),
            **({"financial_validation_contract":frozen,
                "financial_validation_contract_sha256":expected_frozen_sha256,
                "validation_scope":"reserved_short_horizon_conditional_research",
                "independent_data_access_attested":False} if frozen is not None else {}),
            "winner_selected":False,"out_of_sample_results_validated":False,
            "portfolio_simulated":False,"funding_settlement_verified":False,
            "liquidation_verified":False,"intrabar_path_verified":False,
            "stops_200_250_bps_counterfactual_at_50x":True,
            "public_gets":0,"profile_modified":False,"orders_sent":False,"scenarios":result}
