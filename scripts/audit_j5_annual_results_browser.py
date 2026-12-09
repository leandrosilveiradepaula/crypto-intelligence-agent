"""D552 browser QA: actual lab HTML/JS, synthetic reports, all network intercepted."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil

from crypto_intelligence_agent.j5_annual_research_d552 import (
    project_annual_report, project_annual_comparison,
)

ROOT=Path(__file__).resolve().parents[1]/"web/app"
ORIGIN="http://127.0.0.1:8766"
WIDTHS=((320,720),(390,844),(768,1024),(1280,900))


def run(out_dir):
    from playwright.sync_api import sync_playwright, expect
    # CI explicitly adds tests/ to PYTHONPATH. Only synthetic fixtures here.
    from test_j3_resolution_comparison_d550 import report, raw
    hourly=raw(report("1h"))
    d=project_annual_report(hourly,"1h")
    comparison=project_annual_comparison(hourly,raw(report("5m",3,"-3")))
    out_dir.mkdir(parents=True,exist_ok=True)
    assets={"/":("profile-lab.html","text/html; charset=utf-8"),
            "/profile-lab.js":("profile-lab.js","text/javascript; charset=utf-8"),
            "/annual-results.js":("annual-results.js","text/javascript; charset=utf-8")}
    records=[]
    with sync_playwright() as p:
        executable=next((x for n in ("chromium","chromium-browser","google-chrome")
                         if (x:=shutil.which(n))),None)
        args=["--disable-background-networking","--disable-sync","--no-first-run"]
        browser=p.chromium.launch(executable_path=executable,headless=True,args=args) if executable else p.chromium.launch(channel="chrome",headless=True,args=args)
        try:
            for width,height in WIDTHS:
                ctx=browser.new_context(viewport={"width":width,"height":height},
                                         color_scheme="dark",reduced_motion="reduce")
                page=ctx.new_page()
                errors=[]
                calls=[]
                forbidden=[]
                comparison_available=True
                paper_available=True
                paper_session={"orders_sent":False,"position_count":1,"open_position_count":1,
                    "closed_position_count":0,"intent_count":1,
                    "intents":[{"symbol":"TESTUSDT","side":"LONG","status":"FILLED",
                                "filled_units":"10","requested_units":"10"}],
                    "positions":[{"symbol":"TESTUSDT","side":"LONG","status":"PARTIAL",
                                  "remaining_units":"4","initial_units":"10","filled_exit_units":"6",
                                  "stop_mark_price":"90","target_prices":["110"],
                                  "requested_margin_quote":"1","leverage_at_intent":50,
                                  "opened_at_ms":1796068700000,"as_of_ms":1796068800000,"exit_orders":[{"kind":"TARGET",
                                  "status":"FILLED","filled_units":"6"}]}]}
                page.on("pageerror",lambda e:errors.append(str(e)))
                def route(r):
                    url=r.request.url
                    if not url.startswith(ORIGIN+"/") or r.request.method!="GET":
                        forbidden.append((r.request.method,url))
                        r.abort()
                        return
                    path=url[len(ORIGIN):]
                    if path in assets:
                        name,ctype=assets[path]
                        r.fulfill(status=200,content_type=ctype,body=(ROOT/name).read_bytes())
                    elif path=="/api/paper-session?limit=10":
                        if paper_available:
                            r.fulfill(status=200,json=paper_session)
                        else:
                            r.fulfill(status=503,json={"status":"unavailable"})
                    elif path=="/api/annual-research/1h":
                        calls.append("1h")
                        r.fulfill(status=200,json=d)
                    elif path=="/api/annual-research/comparison":
                        calls.append("comparison")
                        if comparison_available:
                            r.fulfill(status=200,json=comparison)
                        else:
                            r.fulfill(status=503,json={"status":"annual_report_unavailable","orders_sent":False})
                    else:
                        if path=="/api/annual-research/5m":
                            calls.append("5m")
                        r.fulfill(status=503,json={"status":"annual_report_unavailable","orders_sent":False})
                page.route("**/*",route)
                page.goto(ORIGIN+"/",wait_until="load")
                expect(page.locator("#annual-metrics")).to_be_hidden()
                expect(page.locator("#paper-position-rows")).to_contain_text("Quantidade encerrada: 60%")
                expect(page.locator("#paper-position-rows")).to_contain_text("Último checkpoint do diário")
                page.locator("#paper-position-rows summary").click()
                expect(page.locator("#paper-position-rows")).to_contain_text("Alvo · FILLED · quantidade preenchida: 6")
                # Refresh must preserve the expanded record and keyboard focus.
                page.locator("#paper-position-rows summary").focus()
                page.evaluate("document.querySelector('#paper-session-refresh').click()")
                expect(page.locator("#paper-session-refresh")).to_be_enabled()
                expect(page.locator("#paper-position-rows details")).to_have_attribute("open","")
                expect(page.locator("#paper-position-rows summary")).to_be_focused()
                paper_available=False
                page.locator("#paper-session-refresh").click()
                expect(page.locator("#paper-position-rows")).to_contain_text("Estado não disponível")
                expect(page.locator("#session-open")).to_have_text("—")
                expect(page.locator("#paper-session-rows > div")).to_have_count(0)
                assert not calls
                page.locator('a[data-primary-route="laboratorio"]').click()
                page.locator('a[data-context-route="annual-title"]').click()
                expect(page.locator("h1")).to_have_text("Resultados anuais")
                page.locator("#annual-refresh").click()
                expect(page.locator("#annual-rows article")).to_have_count(6)
                expect(page.locator("#annual-metrics")).to_be_visible()
                expect(page.locator("#annual-status")).to_contain_text("6 cenários exibidos de 240")
                page.locator("#annual-entry-overview summary").click()
                expect(page.locator("#annual-entry-summary > div")).to_have_count(8)
                expect(page.locator("#annual-entry-summary")).to_contain_text("Positivos: 6")
                page.locator("#annual-entry-overview summary").click()
                page.locator("#annual-pairs summary").click()
                expect(page.locator("#annual-pair-result")).to_contain_text("Diferença líquida condicional A − B")
                expect(page.locator("#annual-pair-result")).to_contain_text("Trajetórias completas: 4")
                a,b = d["exit_variants"][0]["id"], d["exit_variants"][1]["id"]
                page.locator("#annual-pair-a").select_option(b)
                expect(page.locator("#annual-pair-result")).to_contain_text("Escolha duas saídas diferentes")
                page.locator("#annual-pair-b").select_option(a)
                expect(page.locator("#annual-pair-result")).to_contain_text("Diferença líquida condicional A − B")
                page.locator("#annual-pairs summary").click()
                page.locator("#annual-overview summary").click()
                expect(page.locator("#annual-horizon-summary > div")).to_have_count(5)
                expect(page.locator("#annual-horizon-summary")).to_contain_text("Positivo: 48")
                page.locator("#annual-horizon").select_option("*")
                expect(page.locator("#annual-rows article")).to_have_count(30)
                page.locator("#annual-horizon").select_option("2160")
                page.locator("#annual-strategy").select_option("*")
                expect(page.locator("#annual-rows article")).to_have_count(48)
                expect(page.locator("#annual-rows")).to_contain_text("Média condicional por trajetória completa")
                page.locator("#annual-exit").select_option(d["exit_variants"][0]["id"])
                expect(page.locator("#annual-rows article")).to_have_count(8)
                page.locator("#annual-strategy").select_option(d["strategies"][-1]["id"])
                page.locator("#annual-exit").select_option(d["exit_variants"][-1]["id"])
                expect(page.locator("#annual-rows article")).to_have_count(1)
                page.locator("#annual-rows summary").focus()
                page.keyboard.press("Enter")
                expect(page.locator("#annual-rows details")).to_have_attribute("open","")
                expect(page.locator("#annual-rows")).to_contain_text("Realizado antes do funding")
                section=page.locator("section[aria-labelledby=annual-title]")
                overflow=section.evaluate("""el=>Math.max(el.scrollWidth-el.clientWidth,
                    ...Array.from(el.querySelectorAll('select,button,article')).map(
                      n=>n.getBoundingClientRect().right-el.getBoundingClientRect().right))""")
                assert overflow<=1, f"annual section overflow {width}: {overflow}"
                section.screenshot(path=str(out_dir/f"annual-{width}.png"))
                page.locator("#annual-resolution").select_option("5m")
                expect(page.locator("#annual-rows article")).to_have_count(0)
                page.locator("#annual-refresh").click()
                expect(page.locator("#annual-status")).to_contain_text("Relatório indisponível")
                expect(page.locator("#annual-metrics")).to_be_hidden()
                expect(page.locator("#annual-pairs")).to_be_hidden()
                expect(page.locator("#annual-entry-overview")).to_be_hidden()
                expect(page.locator("#annual-rows article")).to_have_count(0)
                page.locator("#annual-resolution").select_option("comparison")
                page.locator("#annual-refresh").click()
                expect(page.locator("#annual-rows article")).to_have_count(6)
                expect(page.locator("#annual-status")).to_contain_text("sem efeito pareado")
                expect(page.locator("#annual-rows")).to_contain_text("5 minutos")
                expect(page.locator("#annual-rows")).to_contain_text("Trajetórias completas: 3")
                page.locator("#annual-overview summary").click()
                expect(page.locator("#annual-horizon-summary")).to_contain_text("Positivo → Negativo: 48")
                page.locator("#annual-horizon").select_option("*")
                page.locator("#annual-exit").select_option(d["exit_variants"][0]["id"])
                expect(page.locator("#annual-rows article")).to_have_count(5)
                page.locator("#annual-horizon").select_option("2160")
                expect(page.locator("#annual-rows article")).to_have_count(1)
                page.locator("#annual-rows summary").first.focus()
                page.keyboard.press("Enter")
                expect(page.locator("#annual-rows details").first).to_have_attribute("open","")
                overflow_compare=section.evaluate("""el=>Math.max(el.scrollWidth-el.clientWidth,
                    ...Array.from(el.querySelectorAll('select,button,article')).map(
                      n=>n.getBoundingClientRect().right-el.getBoundingClientRect().right))""")
                assert overflow_compare<=1, f"comparison section overflow {width}: {overflow_compare}"
                section.screenshot(path=str(out_dir/f"annual-comparison-{width}.png"))
                comparison_available=False
                page.locator("#annual-refresh").click()
                expect(page.locator("#annual-status")).to_contain_text("Comparação indisponível")
                expect(page.locator("#annual-overview")).to_be_hidden()
                expect(page.locator("#annual-rows article")).to_have_count(0)
                assert calls==["1h","5m","comparison","comparison"], calls
                assert not forbidden, forbidden
                assert not errors, errors
                records.append({"width":width,"overflow":overflow,"fixture_only":True,
                                "no_profile_post":True,"missing_report_cleared":True,
                                "comparison_overflow":overflow_compare,
                                "missing_comparison_cleared":True})
                ctx.close()
        finally:
            browser.close()
    result={"status":"PASS","records":records,"public_network_requests":0,
            "real_report_read":False,"orders_sent":False}
    (out_dir/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-dir",type=Path,required=True)
    print(json.dumps(run(p.parse_args().out_dir),sort_keys=True))
