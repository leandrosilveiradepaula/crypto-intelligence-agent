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
                        elif path == "/api/paper-decision-funnel":
                            r.fulfill(status=200,json=receipt)
                        elif path == "/api/combination-research":
                            r.fulfill(status=200,json=job())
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
                expect(page.locator("#decision-reasons")).to_contain_text(
                    "Junção causal REST + WS rejeitada")
                expect(page.locator("#decision-steps")).to_contain_text("Não avaliado")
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
                expect(page.locator("#matrix-preset")).to_have_value("custom")
                page.locator("#matrix-resolution").select_option("1h")
                page.locator("#matrix-grid-enabled").check()
                page.locator("#matrix-grid").fill("50 100")
                page.locator("#matrix-start").click()
                expect(page.locator("#matrix-start")).to_be_disabled()
                assert len(requests) == 1,requests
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
