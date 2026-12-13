"""D647 real owner-local HTTP + disposable durable PAPER journal visual QA.

The server is the actual reviewed handler, not a browser route mock. All data
are synthetic fixtures; no venue request, operational state, remote access or
SSH authentication is exercised. Requires a non-root POSIX test owner.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import replace
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from http.server import HTTPServer
import json
import os
from pathlib import Path
import shutil
import subprocess
from threading import Thread
from unittest.mock import patch

from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderEvent, PaperOrderEventKind
from crypto_intelligence_agent.synthetic_partial_exits import ExitBasis, SyntheticExitTranche
from scripts import serve_paper_profile_lab_d487 as server
from test_j4_automatic_entry_materializer_d448 import D448PaperLifecycleTests, POLICY
from test_j2_observed_paper_entry_d447 import inputs

ROOT = Path(__file__).resolve().parents[1]
WIDTHS = ((320,720),(360,800),(390,844),(768,1024),(1024,900),(1280,900),(1440,900),(1920,1080))
ROUTES = {
    "posicoes":"Operação PAPER", "historico":"Histórico PAPER",
    "financeiro":"Financeiro", "diagnostico":"Decisões",
    "avaliacao-historica":"Avaliação histórica", "entrada":"Indicadores",
    "saidas":"Saídas e alavancagem", "carteira":"Risco de carteira",
    "laboratorio":"Combinações", "comparacao":"Comparar estratégias",
    "annual-title":"Resultados anuais",
}


@contextmanager
def seeded_journal():
    if os.name != "posix" or os.getuid() != os.geteuid() or os.geteuid() == 0:
        raise RuntimeError("QA requires ordinary POSIX owner")
    fixture = D448PaperLifecycleTests()
    try:
        fixture.setUp()
        home = fixture.home.resolve()
        policy = replace(POLICY, tranches=(
            SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("30")),
            SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("70")),
        ), runner_floor_percent=Decimal(0))
        old, args = fixture.pending()
        fixture.arm(old, policy)
        q = fixture.fill_quote(args)
        fixture.complete(old, q, q.received_at_ms)
        router = load_private_paper_routes(home)
        pid = router.monitored_position_ids[0]
        hit = replace(q, exchange_at_ms=q.exchange_at_ms+800,
                      received_at_ms=q.received_at_ms+800, cross_sequence=q.cross_sequence+1,
                      mark_price=Decimal("99.3"), last_price=Decimal("99.3"),
                      bid_price=Decimal("99.2"), ask_price=Decimal("99.4"))
        router.process(hit)
        b = fixture.positions.load(pid)
        stop = b.exit_orders[0]
        at = hit.received_at_ms+500
        fixture.positions.append_exit_events(pid, stop.intent.intent_id,
            (PaperOrderEvent("fixture_d647_stop_fill", PaperOrderEventKind.FILL,
                            at, b.initial_confirmed_units,
                            hypothetical_reference_price_quote=Decimal("99.2")),), as_of_ms=at)
        assert fixture.positions.load(pid).confirmed_remaining_units == 0
        # New actual D447 intent one hour later, same symbol, different
        # opened_at_ms. Reuse D613 archive route recovery.
        a = inputs()
        delta = 3_600_000
        a["series"] = replace(a["series"], candles=tuple(replace(c,
            open_time_ms=c.open_time_ms+delta, close_time_ms=c.close_time_ms+delta)
            for c in a["series"].candles))
        a["quote"] = replace(a["quote"], exchange_at_ms=a["quote"].exchange_at_ms+delta,
                             received_at_ms=a["quote"].received_at_ms+delta)
        a["now_ms"] += delta
        a["observation"] = replace(a["observation"], observed_at_ms=a["now_ms"])
        a["margin"] = replace(a["margin"], contract=replace(a["margin"].contract,
            observed_at_ms=a["margin"].contract.observed_at_ms+delta))
        reserved = reserve_observed_paper_entry(**a, journal=fixture.orders,
                                               position_journal_path=fixture.position_path)
        assert reserved.status == "paper_open_intent_reserved_only"
        fixture.arm(reserved.intent_id, policy)
        later = fixture.fill_quote(a)
        with patch("crypto_intelligence_agent.j4_automatic_entry_materializer_d448._MAX_POSITIONS",1):
            fixture.complete(reserved.intent_id, later, later.received_at_ms)
        router = load_private_paper_routes(home)
        active = router.monitored_position_ids[0]
        hit = replace(later, exchange_at_ms=later.exchange_at_ms+800,
                      received_at_ms=later.received_at_ms+800, cross_sequence=later.cross_sequence+1,
                      mark_price=Decimal("102.2"), last_price=Decimal("102.2"),
                      bid_price=Decimal("102.1"), ask_price=Decimal("102.3"))
        router.process(hit)
        target = fixture.positions.load(active).exit_orders[0]
        assert target.tranche_step == 1
        at = hit.received_at_ms+500
        fixture.positions.append_exit_events(active, target.intent.intent_id,
            (PaperOrderEvent("fixture_d647_partial_fill", PaperOrderEventKind.FILL,
                            at, target.intent.requested_units,
                            hypothetical_reference_price_quote=Decimal("102.1")),), as_of_ms=at)
        assert 0 < fixture.positions.load(active).confirmed_remaining_units < Decimal("2.50")
        profile = home/"strategy.json"
        shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json", profile)
        profile.chmod(0o600)
        # No activation, funding provider or research directory.
        history = home/"history"
        history.mkdir(mode=0o700)
        result = server._paper_session_read(directory=home, recent_limit=10)
        assert result["position_count"] == 2 and result["open_position_count"] == 1
        assert {p["status"] for p in result["positions"]} == {"PARTIAL","CLOSED"}
        finance = server._paper_finance_read(directory=home, bankroll=Decimal(200))
        assert finance["positions"] == 2 and finance["orders_sent"] is False
        assert finance["funding_settlement_verified"] is False
        yield home, profile, history, result, finance
    finally:
        fixture.doCleanups()


@contextmanager
def owner_server(home, profile, history):
    handler = type("IsolatedOwnerHandler",(server.OwnerPaperProfileHandler,),{
        "paper_session_directory":home, "paper_file":profile,
        "history_directory":history, "paper_entry_control_enabled":True,
        "cross_benchmark_queue":server.CrossBenchmarkQueue(profile),
    })
    with HTTPServer(("127.0.0.1",0),handler) as http:
        port = http.server_address[1]
        with patch.object(server,"PORT",port):
            thread = Thread(target=http.serve_forever, kwargs={"poll_interval":.01},daemon=True)
            thread.start()
            try:
                yield "http://127.0.0.1:"+str(port)
            finally:
                http.shutdown()
                thread.join(timeout=5)


# Actual rendered foreground/background pairs for shared text and controls.
# This is a targeted contrast/geometry check, not a claim of full WCAG audit.
CONTRAST = """() => {
 const style=getComputedStyle(document.documentElement);
 const rgb=v=>{v=v.trim();if(!/^#[0-9a-fA-F]{6}$/.test(v))throw Error(v);
   return [1,3,5].map(i=>parseInt(v.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4)};
 const lum=v=>rgb(style.getPropertyValue(v)).reduce((a,x,i)=>a+x*[.2126,.7152,.0722][i],0);
 const pairs=[["--text","--bg",4.5],["--text","--card",4.5],["--muted","--card",4.5],
 ["--muted","--bg",4.5],["--muted","--surface",4.5],["--accent-strong","--card",4.5],
 ["--on-accent","--accent",4.5],["--success-text","--success-bg",4.5],
 ["--warn-text","--warn-bg",4.5],["--danger-text","--danger-bg",4.5],
 ["--control","--input",3],["--control","--card",3],["--focus","--card",3]];
 return pairs.map(([a,b,min])=>{const x=lum(a),y=lum(b);
   return {a,b,min,ratio:(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};});
}"""


def workspace(page, route, title, width):
    from playwright.sync_api import expect
    expect(page.locator("h1")).to_have_text(title)
    expect(page.locator("[data-workspace-panel]:visible")).to_have_count(1)
    expect(page.locator('[data-workspace-panel="'+route+'"]')).to_be_visible()
    expect(page.locator("[data-primary-route][aria-current]")).to_have_count(1)
    overflow = page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")
    assert overflow <= 1, (route,width,overflow)
    # Test actual accessible hit targets in every active navigation area.
    assert page.locator(".rail-link:visible").count() == 5
    for link in page.locator(".rail-link:visible").all():
        box=link.bounding_box()
        assert box and box["width"]>=44 and box["height"]>=44,(route,width,box)
    for link in page.locator(".context-nav:visible a").all():
        box=link.bounding_box()
        assert box and box["height"]>=44,(route,width,box)
    # An active route must never place keyboard focus in a hidden workspace.
    assert page.evaluate("!document.activeElement.closest('[hidden]')")
    return overflow


def run(out_dir):
    from playwright.sync_api import sync_playwright, expect
    out_dir.mkdir(parents=True,exist_ok=True)
    records=[]
    with seeded_journal() as (home, profile, history, session, finance):
        with owner_server(home,profile,history) as origin, sync_playwright() as p:
            exe=next((x for n in ("chromium","chromium-browser","google-chrome")
                      if (x:=shutil.which(n))),None)
            launch={"executable_path":exe} if exe else {"channel":"chrome"}
            browser=p.chromium.launch(headless=True,args=[
                "--disable-background-networking","--disable-sync","--no-first-run"],**launch)
            try:
                for width,height in WIDTHS:
                    initial_profile=sha256(profile.read_bytes()).hexdigest()
                    initial_control=read_entry_control(home)
                    initial_session=server._paper_session_read(directory=home,recent_limit=10)
                    ctx=browser.new_context(viewport={"width":width,"height":height},reduced_motion="reduce")
                    page=ctx.new_page();errors=[];external=[];posts=[];trade_reads=[];fail_trade=[False]
                    page.on("pageerror",lambda e:errors.append(str(e)))
                    def guard(route):
                        req=route.request
                        if not req.url.startswith(origin+"/"):
                            external.append(req.url);route.abort();return
                        if req.method=="POST":posts.append(req.url[len(origin):])
                        if req.url==origin+"/api/paper-trades":
                            trade_reads.append(req.method)
                            if fail_trade[0]:
                                route.abort();return
                        route.continue_()
                    # All owner-local requests go to the real HTTP server.
                    # Never fulfill a response from this guard.
                    page.route("**/*",guard)
                    response=page.goto(origin+"/",wait_until="load")
                    assert response.status==200 and response.headers["x-frame-options"]=="DENY"
                    expect(page.locator("#trade-kpis .decision-metric")).to_have_count(4)
                    expect(page.locator("#trade-recent .trade-row")).to_have_count(2)
                    expect(page.locator("#trade-dashboard-status")).to_contain_text("1 encerradas")
                    expect(page.locator("#trade-include-costs")).not_to_be_checked()
                    expect(page.locator("#trade-dashboard-status")).to_contain_text("Modo bruto")
                    expect(page.locator("#trade-recent")).to_contain_text("Resultado bruto" if width>850 else "Bruto realizado")
                    gross_text=page.locator("#trade-kpis").inner_text()
                    requests_before=len(trade_reads)
                    page.locator("#trade-include-costs").check()
                    expect(page.locator("#trade-dashboard-status")).to_contain_text("Funding:")
                    assert page.locator("#trade-kpis").inner_text()!=gross_text
                    assert len(trade_reads)==requests_before
                    page.locator("#trade-include-costs").uncheck()
                    expect(page.locator("#trade-dashboard-status")).to_contain_text("Modo bruto")
                    assert page.locator("#trade-kpis").inner_text()==gross_text
                    expect(page.locator("#trade-dashboard-status")).not_to_contain_text("diário mudou")
                    if width>=1280:
                        assert page.locator("#trade-recent .trade-row summary").first.evaluate("e=>e.getBoundingClientRect().top<innerHeight"), "operations must appear in the initial desktop viewport"
                    expect(page.locator("#trade-recent .trade-row").first).to_contain_text("Parcial")
                    page.locator("#trade-recent .trade-row").first.locator("summary").click()
                    expect(page.locator("#trade-recent .trade-row").first).to_contain_text("Saídas registradas (1)")
                    page.locator("#trade-recent .trade-row").first.locator("summary").click()
                    expect(page.locator("#session-open")).to_have_text("1")
                    expect(page.locator("#session-closed")).to_have_text("1")
                    expect(page.locator("#session-intents")).to_have_text("2")
                    expect(page.locator("#entry-control-status")).to_contain_text("Pausa de novas entradas inativa")
                    expect(page.locator("#paper-position-rows .position-record")).to_have_count(1)
                    expect(page.locator("#paper-position-rows .record-status")).to_have_text("Saída parcial")
                    expect(page.locator("#paper-position-rows")).to_contain_text("BTCUSDT")
                    expect(page.locator("#paper-position-rows")).to_contain_text("Quantidade encerrada: 30%")
                    expect(page.locator("#paper-recent-closed-rows .record-status")).to_have_text("Encerrada")
                    # Direct mobile access never writes or changes the entry switch.
                    jump=page.locator("#jump-entry-control")
                    if width<=1023:
                        expect(jump).to_be_visible()
                        jump.click()
                        expect(page.locator("#entry-control-title")).to_be_focused()
                        assert page.locator("#entry-control-title").evaluate(
                            "e=>{const r=e.getBoundingClientRect(), nav=document.querySelector('.workspace-rail').getBoundingClientRect();return r.top>=0 && r.bottom<=(innerWidth<=700?nav.top:innerHeight)}")
                        page.evaluate("window.scrollTo(0,0)")
                    else:
                        expect(jump).to_be_hidden()
                    # No write caused by opening a route, navigating or theme.
                    page.locator(".skip-link").focus();page.keyboard.press("Enter")
                    expect(page.locator("#workspace-heading")).to_be_focused()
                    for theme in ("light","dark"):
                        if page.locator("html").get_attribute("data-theme")!=theme:
                            page.locator("#theme-toggle").click()
                        expect(page.locator("html")).to_have_attribute("data-theme",theme)
                        pairs=page.evaluate(CONTRAST)
                        for pair in pairs:
                            assert pair["ratio"]>=pair["min"],(theme,pair)
                        for route,title in ROUTES.items():
                            # Real native deep link, not test-only DOM manipulation.
                            page.evaluate("route=>location.hash=route",route)
                            overflow=workspace(page,route,title,width)
                            if route=="financeiro":
                                expect(page.locator("#finance-accounting")).to_be_hidden()
                                # New D663 GET is exercised against the real owner-local
                                # handler and journal, never against a provider.
                                with page.expect_response(lambda r:r.url==origin+"/api/paper-cross-reference") as wallet:
                                    page.locator("#cross-wallet-refresh").click()
                                assert wallet.value.status==200
                                expect(page.locator("#cross-wallet-status")).to_contain_text("Banca não configurada")
                                expect(page.locator("#cross-wallet-metrics .decision-metric")).to_have_count(0)
                                assert wallet.value.json()["orders_sent"] is False
                                assert wallet.value.json()["profile_modified"] is False
                                page.locator('section[aria-labelledby="cross-wallet-title"]').screenshot(path=str(out_dir/f"cross-wallet-unconfigured-{theme}-{width}.png"))
                                assert page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")<=1
                                page.locator("#trade-include-costs").check()
                                page.locator("#finance-bankroll").fill("200")
                                page.locator("#finance-refresh").click()
                                expect(page.locator("#finance-metrics .metric-group")).to_have_count(3)
                                expect(page.locator("#finance-metrics")).to_contain_text("Incompleto")
                                expect(page.locator("#finance-status")).to_contain_text("2 posições")
                                # Every visible finance row fills its band: no gray dummy cells.
                                gaps=page.locator("#finance-metrics .metric-band").evaluate_all("""bands=>bands.map(b=>{
                                  const right=b.getBoundingClientRect().right;
                                  const rows=new Map();
                                  for(const c of b.children){
                                    const r=c.getBoundingClientRect(),y=Math.round(r.top);
                                    rows.set(y,Math.max(rows.get(y)||0,r.right));
                                  }
                                  return Math.max(...Array.from(rows.values(),x=>right-x));
                                })""")
                                assert all(g<=2 for g in gaps),(width,theme,gaps)
                                page.locator("#trade-include-costs").uncheck()
                                expect(page.locator("#finance-accounting")).to_be_hidden()
                            if route=="entrada":
                                expect(page.locator("#save")).to_be_enabled()
                            if route=="historico":
                                expect(page.locator("#paper-recent-closed-rows")).to_contain_text("Stop PAPER")
                                expect(page.locator("#trade-history .trade-row")).to_have_count(2)
                                page.locator("#trade-outcome").select_option("loser")
                                expect(page.locator("#trade-history .trade-row")).to_have_count(1)
                                page.locator("#trade-symbol").fill("ZZZ")
                                expect(page.locator("#trade-history")).to_contain_text("Nenhuma operação")
                                page.locator("#trade-symbol").fill("BTC")
                                expect(page.locator("#trade-history .trade-row")).to_have_count(1)
                                page.locator("#trade-outcome").select_option("all")
                                page.locator("#trade-symbol").fill("")
                                expect(page.locator("#trade-history .trade-row")).to_have_count(2)
                                page.locator("#trade-outcome").select_option("winner")
                                expect(page.locator("#trade-history")).to_contain_text("Nenhuma operação")
                                page.locator("#trade-outcome").select_option("all")
                                page.locator("#trade-side").select_option("SHORT")
                                expect(page.locator("#trade-history")).to_contain_text("Nenhuma operação")
                                page.locator("#trade-side").select_option("all")
                                expect(page.locator("#trade-history .trade-row")).to_have_count(2)
                            if route=="posicoes":
                                expect(page.locator("#paper-position-rows")).to_contain_text("50x")
                            if route=="laboratorio":
                                expect(page.locator("#cross-title")).to_be_visible()
                                expect(page.locator("#cross-costs")).not_to_be_checked()
                                expect(page.locator("#cross-capital-mode")).to_have_value("nonbinding")
                                expect(page.locator("#cross-bankroll")).to_be_hidden()
                                expect(page.locator("#cross-bankroll")).to_be_disabled()
                                expect(page.locator("#cross-capital-preview")).to_contain_text("sem limite de banca")
                                expect(page.locator("#cross-status")).to_contain_text("Nenhum benchmark iniciado")
                                assert page.locator("#cross-stops").input_value()=="sem"
                                page.locator("#cross-mode").select_option("recovery_partials")
                                expect(page.locator("#cross-recovery-multiplier")).to_be_visible()
                                expect(page.locator("#cross-recovery-stop")).to_be_hidden()
                                expect(page.locator("#cross-recovery-stop")).to_be_disabled()
                                expect(page.locator("#cross-normal-stops")).to_be_hidden()
                                expect(page.locator("#cross-recovery-help")).to_contain_text("Sem stop e sem zeragem")
                                assert page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")<=1
                                page.locator('section[aria-labelledby="cross-title"]').screenshot(path=str(out_dir/f"cross-d666-form-{theme}-{width}.png"))
                                page.locator("#cross-mode").select_option("normal")
                            # Capture viewport with navigation and current route.
                            page.evaluate("window.scrollTo(0,0)")
                            page.screenshot(path=str(out_dir/f"{route}-{theme}-{width}.png"))
                            records.append({"route":route,"theme":theme,"width":width,"overflow":overflow,
                                            "minimum_token_contrast":round(min(x["ratio"] for x in pairs if x["min"]==4.5),3)})
                    # D655: actual HTTP reads, controlled client time only.
                    # Exercise the refresh trigger without waiting a minute or
                    # altering the durable fixture. One explicitly injected
                    # transport failure must retain the previous valid report.
                    if width in (390,1440):
                        page.evaluate("location.hash='historico'")
                        expect(page.locator("h1")).to_have_text("Histórico PAPER")
                        page.locator("#trade-symbol").fill("BTC")
                        first=page.locator("#trade-history .trade-row").first
                        first.locator("summary").click()
                        expect(first).to_have_attribute("open","")
                        base_time=datetime.now(timezone.utc)
                        page.clock.set_fixed_time(base_time+timedelta(seconds=120))
                        n=len(trade_reads)
                        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
                        assert len(trade_reads)==n, "focused trade reader must not trigger refresh"
                        expect(first.locator("summary")).to_be_focused()
                        page.locator("#workspace-heading").focus()
                        with page.expect_response(lambda response: response.url==origin+"/api/paper-trades") as refreshed:
                            page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
                        assert refreshed.value.status==200
                        expect(page.locator("#trade-history-refresh")).to_be_enabled()
                        assert len(trade_reads)==n+1
                        expect(page.locator("#trade-symbol")).to_have_value("BTC")
                        expect(first).to_have_attribute("open","")
                        page.locator("#workspace-heading").focus()
                        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
                        assert len(trade_reads)==n+1
                        page.evaluate("location.hash='entrada'")
                        expect(page.locator("h1")).to_have_text("Indicadores")
                        page.clock.set_fixed_time(base_time+timedelta(seconds=240))
                        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
                        assert len(trade_reads)==n+1
                        fail_trade[0]=True
                        page.evaluate("location.hash='historico'")
                        expect(page.locator("#trade-history-status")).to_contain_text("Atualização indisponível")
                        expect(page.locator("#trade-history .trade-row")).to_have_count(2)
                        assert len(trade_reads)==n+2
                        fail_trade[0]=False
                        page.locator("#trade-history-refresh").click()
                        expect(page.locator("#trade-history-refresh")).to_be_enabled()
                        expect(page.locator("#trade-history-status")).not_to_contain_text("Atualização indisponível")
                        assert all(method=="GET" for method in trade_reads)
                    assert not posts,posts
                    page.evaluate("location.hash='laboratorio'")
                    expect(page.locator("#cross-title")).to_be_visible()
                    page.locator("#cross-capital-mode").select_option("finite")
                    page.locator("#cross-bankroll").fill("200")
                    page.locator("#cross-stops").fill("4 5 6 sem")
                    page.locator("#cross-breakout").check()
                    with page.expect_response(lambda response: response.url==origin+"/api/cross-benchmarks" and response.request.method=="POST") as saved:
                        page.locator("#cross-save").click()
                    assert saved.value.status==201
                    expect(page.locator("#cross-status")).to_contain_text("Configuração salva")
                    expect(page.locator("#cross-results")).to_contain_text("Banca 200,00 USDT")
                    expect(page.locator("#cross-results")).to_contain_text("custos desativados")
                    assert posts==["/api/cross-benchmarks"]
                    expect(page.locator("#cross-run")).to_be_disabled()
                    page.locator("#cross-mode").select_option("recovery")
                    expect(page.locator("#cross-recovery-stop")).to_be_visible()
                    expect(page.locator("#cross-normal-stops")).to_be_hidden()
                    page.locator("#cross-recovery-stop").fill("5")
                    with page.expect_response(lambda response: response.url==origin+"/api/cross-benchmarks" and response.request.method=="POST") as saved_3x:
                        page.locator("#cross-save").click()
                    assert saved_3x.value.status==201
                    expect(page.locator("#cross-results")).to_contain_text("3X")
                    expect(page.locator("#cross-results")).to_contain_text("stop após reforço 5%")
                    expect(page.locator("#cross-run")).to_be_disabled()
                    assert posts==["/api/cross-benchmarks"]*2
                    # D666: real HTTP save with null bankroll and no hidden stop.
                    page.locator("#cross-capital-mode").select_option("nonbinding")
                    page.locator("#cross-mode").select_option("recovery_partials")
                    expect(page.locator("#cross-bankroll")).to_be_disabled()
                    expect(page.locator("#cross-recovery-stop")).to_be_disabled()
                    with page.expect_response(lambda response: response.url==origin+"/api/cross-benchmarks" and response.request.method=="POST") as saved_return:
                        page.locator("#cross-save").click()
                    assert saved_return.value.status==201
                    result=saved_return.value.json()
                    assert result["config"]["bankroll_quote"] is None
                    assert result["config"]["capital_mode"]=="nonbinding_research"
                    assert result["config"]["stops_price_pct"]==[None]
                    assert result["config"]["recovery"]=={"multiplier":"3","post_stop_price_pct":None,"exit_mode":"normal_partials"}
                    expect(page.locator("#cross-save")).to_be_enabled()
                    expect(page.locator("#cross-results")).to_contain_text("Pesquisa sem banca fixa")
                    expect(page.locator("#cross-results")).to_contain_text("parciais normais após o reforço")
                    expect(page.locator("#cross-run")).to_be_disabled()
                    expect(page.locator("#cross-saved option:checked")).to_contain_text("Sem banca fixa")
                    # Presentation-only fixture: the actual D666 ledger
                    # supplies one explicitly synthetic GET response. The
                    # draft was saved through real HTTP above and stays idle.
                    # Exercise the public refresh path, not private JS scope.
                    from test_j3_recovery_return_d666 import account
                    from test_j3_cross_recovery_d661 import tick
                    a=account()
                    tick(a,side="LONG")
                    tick(a,"80",side="LONG")
                    tick(a,"80",hi="94")
                    row=a.report()
                    row.pop("records")
                    row.update(label="Fixture D666 (dados sintéticos)",strategy="breakout",order="adverse_first",
                               full_entry_window_processed=False)
                    sample={**result,"rows":[row],"completed":1,
                            "status":"scenario_work_incomplete"}
                    sample=json.loads(json.dumps(sample,default=str))
                    report_url=origin+"/api/cross-benchmarks/"+result["id"]
                    def synthetic_report(route):
                        assert route.request.method=="GET" and route.request.url==report_url
                        route.fulfill(status=200,json=sample)
                    page.route(report_url,synthetic_report,times=1)
                    with page.expect_response(lambda response: response.url==report_url) as sample_read:
                        page.locator("#cross-refresh").click()
                    assert sample_read.value.status==200
                    expect(page.locator("#cross-results")).to_contain_text("P&L líquido realizado")
                    expect(page.locator("#cross-results")).to_contain_text("9,75")
                    expect(page.locator("#cross-results")).to_contain_text("alvos após reforço: 1 / 1 / 1 / 1")
                    expect(page.locator("#cross-results")).not_to_contain_text("Saldo Sem dados")
                    expect(page.locator("#cross-results")).not_to_contain_text("recuperações 0")
                    expect(page.locator("#cross-results")).to_contain_text("Não é rentabilidade de conta")
                    assert page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")<=1
                    page.locator("#cross-results").screenshot(path=str(out_dir/f"cross-d666-report-{width}.png"))
                    # Reload the actual read-only draft, not the synthetic view.
                    with page.expect_response(lambda response: response.url==report_url) as real_read:
                        page.locator("#cross-refresh").click()
                    assert real_read.value.status==200
                    assert real_read.value.json()["rows"]==[]
                    expect(page.locator("#cross-results")).not_to_contain_text("Fixture D666")
                    assert posts==["/api/cross-benchmarks"]*3
                    assert sha256(profile.read_bytes()).hexdigest()==initial_profile
                    assert read_entry_control(home)==initial_control
                    # Real HTTP CAS: mutate the disposable switch only, then
                    # confirm journaled state survives navigation and reload.
                    page.locator('a[data-primary-route="posicoes"]').click()
                    page.locator("#entry-control-confirm").check()
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("pausadas")
                    assert read_entry_control(home)["paused"] is True
                    page.reload(wait_until="load")
                    expect(page.locator("#entry-control-status")).to_contain_text("pausadas")
                    expect(page.locator("#entry-control-change")).to_be_disabled()
                    page.locator("#entry-control-confirm").check()
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("Pausa de novas entradas inativa")
                    assert read_entry_control(home)["sequence"]==initial_control["sequence"]+2
                    assert posts==["/api/cross-benchmarks"]*3+["/api/paper-entry-control"]*2
                    assert server._paper_session_read(directory=home,recent_limit=10)==initial_session
                    assert sha256(profile.read_bytes()).hexdigest()==initial_profile
                    assert not errors,errors
                    assert not external,external
                    ctx.close()
            finally:
                browser.close()
    result={"status":"PASS","head":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            "tree":subprocess.check_output(["git","rev-parse","HEAD^{tree}"],cwd=ROOT,text=True).strip(),
            "records":records,"real_owner_local_http":True,"real_synthetic_journal":True,
            "remote_ssh_device_authenticated":False,"public_network_requests":0,"orders_sent":False,
            "positions_seeded":session["position_count"],"finance_positions":finance["positions"]}
    (out_dir/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir",type=Path,required=True)
    print(json.dumps(run(parser.parse_args().out_dir),sort_keys=True))
