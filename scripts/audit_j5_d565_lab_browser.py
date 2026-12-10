"""D565 browser checks on the actual private lab, with local synthetic fixtures."""
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from crypto_intelligence_agent.j3_combination_research_d520 import parse_matrix

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://127.0.0.1:8766"


def run(out_dir):
    from playwright.sync_api import sync_playwright, expect
    out_dir.mkdir(parents=True, exist_ok=True)
    policy = json.loads((ROOT/"docs/examples/d453_public_paper_policy.example.json").read_text())
    profile = {"revision":"a"*64,"schema_version":"cia-owner-paper-strategy-profile-v1",
               "research":policy["research"],"paper":policy["paper"],"orders_sent":False}
    assets = {"/":("profile-lab.html","text/html; charset=utf-8"),
              "/profile-lab.js":("profile-lab.js","text/javascript; charset=utf-8"),
              "/annual-results.js":("annual-results.js","text/javascript; charset=utf-8")}
    receipt = {"schema_version":"d509-paper-decision-funnel-v1",
               "status":"confirmed_cohort_not_yet_researched","orders_sent":False,
               "exchange_orders_verified":False,"source":"previous_completed_public_lease_only",
               "last_lease_at_ms":1796130000000,
               "counters":{"accepted_confirmed_close_callbacks":50,
                           "paper_cohort_researched_count":None,
                           "paper_relative_btc_hypotheses":0},
               "paper_event_counts":{"cohort_researched":0,
                                     "cohort_rest_ws_join_rejected_seen":1}}
    # Synthetic values; not a copy of any owner position or live quote.
    cost = {"schema_version":"d584-frozen-paper-cost-breakdown-v1",
            "as_of_ms":1796130000000,"quote_currency":"USDT",
            "source":"immutable_paper_plan_and_reference_fills",
            "requested_margin_quote":"1","allocated_margin_quote":"0.5",
            "sizing_notional_quote":"50","entry_reference_price_quote":"100",
            "initial_entry_notional_quote":"50","closed_entry_notional_quote":"25",
            "exit_reference_notional_quote":"24.75","remaining_entry_notional_quote":"25",
            "entry_fee_bps":"6","exit_fee_bps":"6","entry_slippage_bps":"3","exit_slippage_bps":"3",
            "gross_realized_quote":"0.25","entry_fee_allocated_quote":"0.015","exit_fee_quote":"0.01485",
            "entry_slippage_allocated_quote":"0.0075","exit_slippage_quote":"0.007425",
            "total_fee_quote":"0.02985","total_slippage_quote":"0.014925","total_cost_quote":"0.044775",
            "net_before_funding_quote":"0.205225","remaining_entry_cost_quote":"0.0225",
            "accumulated_before_funding_quote":"0.182725","roi_accumulated_margin_pct":"18.272500",
            "roi_initial_margin_pct":"20.522500","roi_closed_margin_pct":"41.045000",
            "closed_quantity_pct":"50","leverage_at_intent":50,
            "venue_fee_schedule_verified":False,"funding_settlement_verified":False,
            "unrealized_mark_pnl_available":False,"orders_sent":False}
    position = {"symbol":"FIXTUREUSDT","side":"SHORT","status":"PARTIAL","closure_reason":"NONE",
                "opened_at_ms":1796129990000,"as_of_ms":cost["as_of_ms"],
                "initial_units":"0.5","remaining_units":"0.25","filled_exit_units":"0.25",
                "requested_margin_quote":"1","leverage_at_intent":50,
                "stop_mark_price":"100.5","target_prices":["99","98"],
                "conditional_result_before_funding_quote":cost["net_before_funding_quote"],
                "exit_orders":[{"kind":"TARGET","status":"FILLED","filled_units":"0.25"}],
                "cost_breakdown":cost}
    records = []
    with sync_playwright() as p:
        executable = next((x for n in ("chromium","chromium-browser","google-chrome")
                           if (x:=shutil.which(n))),None)
        opts = {"executable_path":executable} if executable else {"channel":"chrome"}
        browser = p.chromium.launch(headless=True,
            args=["--disable-background-networking","--disable-sync","--no-first-run"],**opts)
        try:
            for width,height in ((320,720),(390,844),(1280,900)):
                ctx = browser.new_context(viewport={"width":width,"height":height},
                    color_scheme="dark",reduced_motion="reduce")
                page = ctx.new_page()
                requests,forbidden,errors = [],[],[]
                page.on("pageerror",lambda e:errors.append(str(e)))

                def job():
                    value = {"schema_version":"d522-owner-local-research-job-v1",
                             "status":"idle","orders_sent":False,"profile_modified":False}
                    if requests:
                        value.update(status="running",job_id="fixture",
                                     strategy_count=len(requests[-1]["matrix"]["profiles"])+2,
                                     requested_resolution=requests[-1]["resolution"])
                    return value

                archived_id="a"*32
                archived_matrix={"schema":"d520-indicator-research-matrix-v1",
                    "ema_reference_periods":[10,30,60],"profiles":[{"name":"fixture_sma","label":"SMA 20/50",
                    "ema":[],"sma":[20,50],"pivot":None,"relative_strength_bps":"0"}]}
                archived_row={"name":"fixture_sma","label":"SMA 20/50","candidates":2,"complete":2,
                    "long":2,"short":0,"coverage_pct":"100","positive":1,"negative":1,
                    "net_adverse":"0.1","net_favorable":"0.2","mean_adverse_bps":"1","cost_adverse":"0.1",
                    "with_targets":1,"stop_count":1,"stop_before_tp1":1,"stop_before_tp1_first_hour":0,
                    "stop_before_tp1_then_later_tp1":0,"positive_with_stop":0,"mean_full_path_mae_bps":"5",
                    "mean_full_path_mfe_bps":"15","descriptive_sample_screen_met":False,
                    "ambiguous_count":0,"loss_at_least_margin":0}
                archived_result={"schema_version":"d572-lab-result-v1","status":"available",
                    "orders_sent":False,"profile_modified":False,"archive_origin":"legacy_d569",
                    "matrix_sha256":"b"*64,"matrix":archived_matrix,
                    "job":{"schema_version":"d522-owner-local-research-job-v1","status":"completed",
                           "orders_sent":False,"profile_modified":False,"job_id":archived_id,
                           "profile_revision":"c"*64,"matrix_sha256":"b"*64,"strategy_count":1,
                           "requested_resolution":"1h","report":{
                               "schema_version":"d520-exploratory-combination-research-v1",
                               "status":"exploratory_matrix_completed","orders_sent":False,
                               "profile_modified":False,"winner_selected":False,"out_of_sample_results_validated":False,
                               "financial_backtest_approved":False,"funding_settlement_verified":False,
                               "liquidation_verified":False,"resolution":"1h","rows":[archived_row],
                               "horizon_hours":6,"scenario_count":1,"as_of_ms":1796130000000,
                               "common_covered_symbol_hours":2,"common_exit_policy":{"stop_distance_bps":"75"},
                               "stop_gross_loss_margin_pct":"37.5"}}}
                def route(r):
                    req = r.request
                    if not req.url.startswith(ORIGIN+"/"):
                        forbidden.append(req.url)
                        r.abort()
                        return
                    path = req.url[len(ORIGIN):]
                    if req.method == "GET":
                        if path in assets:
                            name,ctype = assets[path]
                            r.fulfill(status=200,content_type=ctype,
                                      body=(ROOT/"web/app"/name).read_bytes())
                        elif path == "/api/profile":
                            r.fulfill(status=200,json=profile)
                        elif path == "/api/paper-session?limit=10":
                            r.fulfill(status=200,json={"orders_sent":False,"open_position_count":1,
                                "closed_position_count":0,"position_count":1,"intent_count":0,
                                "positions":[position],"intents":[]})
                        elif path == "/api/paper-decision-funnel":
                            r.fulfill(status=200,json=receipt)
                        elif path == "/api/combination-research":
                            r.fulfill(status=200,json=job())
                        elif path == "/api/combination-research/history?offset=0":
                            r.fulfill(status=200,json={"schema_version":"d572-lab-history-v1","status":"available",
                                "orders_sent":False,"profile_modified":False,"offset":0,"next_offset":None,
                                "stored_count":1,"capacity":128,"unavailable_on_page":0,
                                "jobs":[{"job_id":archived_id,"archive_origin":"legacy_d569",
                                         "as_of_ms":1796130000000,"resolution":"1h","horizon_hours":6,
                                         "scenario_count":1,"matrix_sha256":"b"*64}]})
                        elif path == "/api/combination-research/history/"+archived_id:
                            r.fulfill(status=200,json=archived_result)
                        else:
                            r.fulfill(status=503,json={"status":"fixture_not_available"})
                    elif req.method == "POST" and path == "/api/combination-research":
                        requests.append(json.loads(req.post_data))
                        r.fulfill(status=202,json=job())
                    else:
                        forbidden.append((req.method,path))
                        r.abort()

                page.route("**/*",route)
                page.goto(ORIGIN+"/",wait_until="load")
                expect(page.locator("#save")).to_be_enabled()
                page.locator("#trade-include-costs").check()
                paper = page.locator("#paper-position-rows .cost-details")
                expect(paper).to_have_count(1)
                paper.locator("summary").click()
                expect(paper).to_contain_text("41,05%")
                expect(paper).to_contain_text("0,205225 USDT")
                expect(paper).to_contain_text("0,182725 USDT")
                paper.locator(".cost-compare").click()
                scenario = page.locator("#cost-scenario")
                expect(scenario).to_be_visible()
                expect(page.locator("#cost-scenario-result")).to_contain_text("0,20771")
                expect(page.locator("#cost-risk-result")).to_contain_text("1,05555 USDT")
                expect(page.locator("#cost-risk-result")).to_contain_text("Stop antes da liquidação")
                page.locator("#cost-maintenance").fill("150")
                expect(page.locator("#cost-risk-result")).to_contain_text("pode anteceder ou coincidir")
                page.locator("#cost-maintenance").fill("50")
                page.locator("#cost-entry-kind").select_option("maker")
                page.locator("#cost-exit-kind").select_option("maker")
                expect(page.locator("#cost-scenario-result")).to_contain_text("0,225125")
                page.locator("#cost-maker").fill("-1")
                expect(page.locator("#cost-scenario-result")).to_contain_text("Cenário inválido")
                page.locator("#cost-maker").fill("2")
                assert scenario.evaluate("el=>el.scrollWidth-el.clientWidth")<=1
                scenario.screenshot(path=str(out_dir/f"cost-scenario-{width}.png"))
                page.locator("#cost-scenario-close").click()
                expect(scenario).to_be_hidden()
                assert not requests
                page.locator('a[data-primary-route="diagnostico"]').click()
                expect(page.locator("#decision-reasons")).to_contain_text(
                    "Junção causal REST + WS rejeitada")
                expect(page.locator("#decision-steps")).to_contain_text("Não avaliado")
                page.locator('a[data-primary-route="entrada"]').click()
                page.locator('a[data-context-route="saidas"]').click()
                page.locator("#p-partial1").fill("60")
                page.locator("#p-partial2").fill("50")
                page.locator("#p-basis2").select_option("REMAINING_BALANCE")
                page.locator("#p-runner_floor_percent").fill("20")
                expect(page.locator("#exit-allocation-preview")).to_contain_text("residual 20%")
                page.locator("#p-runner_floor_percent").fill("21")
                expect(page.locator("#exit-allocation-preview")).to_contain_text("Plano inválido")
                page.locator("#p-runner_floor_percent").fill("20")
                expect(page.locator("#p-trail-distance")).to_be_disabled()
                page.locator("#p-trailing-enabled").check()
                expect(page.locator("#p-trail-distance")).to_be_enabled()
                page.locator("#p-trail-activation").fill("0")
                page.locator("#p-trail-distance").fill("75")
                page.locator("#p-runner_floor_percent").fill("19")
                expect(page.locator("#exit-allocation-preview")).to_contain_text("Plano inválido")
                page.locator("#p-runner_floor_percent").fill("20")
                expect(page.locator("#exit-allocation-preview")).to_contain_text("residual 20%")
                page.locator('a[data-context-route="entrada"]').click()
                page.locator("#r-entry_mode").select_option("indicator_combo")
                for i in range(3):
                    page.locator(f"#ci-ema-{i}-enabled").uncheck()
                for i,n in enumerate((20,50)):
                    page.locator(f"#ci-sma-{i}-enabled").check()
                    page.locator(f"#ci-sma-{i}-period").fill(str(n))
                page.locator("#ci-sma-2-enabled").uncheck()
                page.locator("#ci-bb-enabled").check()
                page.locator("#ci-rsi-enabled").check()
                page.locator("#lab-rsi-veto").check()
                page.locator("#lab-add").click()
                expect(page.locator("#lab-profiles article")).to_have_count(1)
                page.locator("#lab-add").click()
                expect(page.locator("#lab-add-status")).to_contain_text("já está")
                page.locator("#lab-relative").fill("50")
                page.locator("#lab-add").click()
                expect(page.locator("#lab-profiles article")).to_have_count(2)
                page.locator('a[data-primary-route="laboratorio"]').click()
                expect(page.locator("#matrix-preset")).to_have_value("custom")
                page.locator("#matrix-resolution").select_option("1h")
                page.locator("#matrix-grid-enabled").check()
                page.locator("#matrix-grid").fill("50 100")
                page.locator("#matrix-start").click()
                expect(page.locator("#matrix-start")).to_be_disabled()
                assert len(requests) == 1,requests
                page.locator("#lab-history-list button").click()
                expect(page.locator("#lab-archive-status")).to_contain_text("Arquivado; nenhuma nova execução")
                expect(page.locator("#lab-archive-results article")).to_contain_text("SMA 20/50")
                page.locator("#lab-archive summary").click()
                expect(page.locator("#lab-archive-matrix")).to_contain_text("fixture_sma")
                expect(page.locator("#matrix-start")).to_be_disabled()
                assert len(requests)==1,requests
                payload = requests[0]
                assert payload["resolution"] == "1h" and payload["stop_grid_bps"] == [50,100]
                assert "preset" not in payload and "runner_trailing" not in payload
                _,rows,_ = parse_matrix(json.dumps(payload["matrix"]).encode("ascii"))
                assert len(rows) == 2 and rows[0][3].enabled
                assert rows[0][2] == 0 and rows[1][2] == 50
                assert [s.period for s in rows[0][1].sma if s.enabled] == [20,50]
                assert rows[0][1].bollinger.enabled
                section = page.locator("#laboratorio")
                overflow = section.evaluate("el=>el.scrollWidth-el.clientWidth")
                assert overflow <= 1,(width,overflow)
                section.screenshot(path=str(out_dir/f"lab-{width}.png"))
                page.locator('a[data-primary-route="entrada"]').click()
                page.locator('a[data-context-route="saidas"]').click()
                page.locator("#saidas").screenshot(path=str(out_dir/f"exits-{width}.png"))
                assert not forbidden,forbidden
                assert not errors,errors
                records.append({"width":width,"overflow":overflow,"custom_profiles":2,
                                "resolution":"1h","profile_posts":0,"fixture_only":True})
                ctx.close()
        finally:
            browser.close()
    result = {"status":"PASS","records":records,"public_network_requests":0,"orders_sent":False}
    (out_dir/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir",type=Path,required=True)
    print(json.dumps(run(parser.parse_args().out_dir),sort_keys=True))
