"""D637 offline browser + real profile parser/save against a temporary fixture."""
from __future__ import annotations
import argparse
import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal
from crypto_intelligence_agent.paper_profile_d487 import snapshot,save
from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control,change_entry_control,JOURNAL
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
import time
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy

ROOT=Path(__file__).resolve().parents[1]
ORIGIN="http://127.0.0.1:8766"
WIDTHS=(320,360,390,768,1024,1280,1440,1920)
BUDGET={"reference_bankroll_quote":"200","max_committed_margin_quote":"20",
        "max_reference_drawdown_quote":"30","max_abs_directional_exposure_quote":"500",
        "funding_reserve_quote":"1","cross_maintenance_bps":"50"}
FINANCE={"schema_version":"d637-owner-paper-finance-v1","orders_sent":False,
         "funding_settlement_verified":False,"account_balance_verified":False,
         "position_inventory_stable_on_readback":True,"positions":244,"fill_events":828,
         "position_results":{"closed":244,"winner":75,"loser":169},
         "reference_bankroll_quote":"200","gross_realized_quote":"-0.4",
         "modeled_fees_quote":"14.4","modeled_slippage_quote":"7.2",
         "cashflow_before_funding_quote":"-22","reference_balance_before_funding_quote":"178",
         "realized_cashflow_drawdown_quote":"23","funding_evidence_configured":True,
         "funding_resolved_closed_positions":219,"funding_pending_requests":17,
         "funding_rolling_enabled":True,"funding_outside_frozen_cohort_closed":4,
         "funding_capacity":{"status":"available","batch_mode":"complete","cohorts_used":8,
            "cohorts_limit":128,"positions_used":13,"positions_limit":128,
            "public_gets_used":13,"public_gets_limit":500},
         "closed_conditional_net_after_funding_low_quote":None,
         "closed_conditional_net_after_funding_high_quote":None,
         "conditional_cashflow_after_funding_low_quote":None,
         "conditional_cashflow_after_funding_high_quote":None}
# Deliberately incomplete mark coverage, never a real account balance.
CROSS_REFERENCE={"schema_version":"d663-cross-paper-reference-v1",
    "status":"mark_coverage_incomplete","margin_mode":"cross","orders_sent":False,
    "profile_modified":False,"account_equity_verified":False,"reference_only":True,
    "runtime_policy_confirmed":False,"mark_coverage_complete":False,
    "reference_bankroll_quote":"200","cashflow_balance_quote":"178",
    "active_positions":2,"reference_equity_quote":None,"unrealized_mark_pnl_quote":None,
    "cross_current_initial_margin_quote":None,"cross_reserved_margin_quote":None,
    "cross_maintenance_margin_quote":None,"free_reference_capital_quote":None,
    "gross_mark_exposure_quote":None,"net_directional_mark_exposure_quote":None,
    "cross_reference_admission_stress":None}
ASSETS={"/":("profile-lab.html","text/html; charset=utf-8"),
        "/profile-lab.js":("profile-lab.js","text/javascript; charset=utf-8"),
        "/annual-results.js":("annual-results.js","text/javascript; charset=utf-8")}


def run(out_dir):
    from playwright.sync_api import sync_playwright,expect
    out_dir.mkdir(parents=True,exist_ok=True)
    records=[]
    with sync_playwright() as p:
        exe=next((x for n in ("chromium","chromium-browser","google-chrome")
                  if (x:=shutil.which(n))),None)
        opts={"headless":True,"args":["--disable-background-networking","--disable-sync","--no-first-run"]}
        browser=p.chromium.launch(executable_path=exe,**opts) if exe else p.chromium.launch(channel="chrome",**opts)
        try:
            for width in WIDTHS:
                with TemporaryDirectory(prefix="cia-d637-fixture-") as d:
                    home=Path(d);home.chmod(0o700)
                    policy=home/"strategy.json"
                    shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json",policy)
                    policy.chmod(0o600)
                    # A deliberately high-precision existing bps, not a recommendation.
                    raw=json.loads(policy.read_text())
                    raw["paper"]["target_distances_bps"][0]="100.123456"
                    policy.write_text(json.dumps(raw),encoding="ascii")
                    initial=snapshot(policy)
                    home=home.resolve()
                    SQLitePaperOrderJournal(home/JOURNAL)
                    (home/JOURNAL).chmod(0o600)
                    calls=[];posts=[];forbidden=[];errors=[];control_posts=[]
                    control_available=True;control_writable=True;lose_control_reply=False
                    ctx=browser.new_context(viewport={"width":width,"height":900},reduced_motion="reduce",color_scheme="dark")
                    page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)))
                    def route(r):
                        req=r.request
                        if not req.url.startswith(ORIGIN+"/"):
                            forbidden.append(req.url);r.abort();return
                        path=req.url[len(ORIGIN):];calls.append((req.method,path))
                        if req.method=="GET" and path in ASSETS:
                            name,ctype=ASSETS[path]
                            r.fulfill(status=200,content_type=ctype,body=(ROOT/"web/app"/name).read_bytes())
                        elif req.method=="GET" and path=="/api/paper-entry-control":
                            if control_available:
                                r.fulfill(status=200,json=read_entry_control(home,enabled=control_writable))
                            else:
                                r.fulfill(status=503,json={"status":"entry_control_unavailable","orders_sent":False})
                        elif req.method=="POST" and path=="/api/paper-entry-control":
                            payload=json.loads(req.post_data)
                            control_posts.append(payload)
                            assert req.headers.get("x-cia-paper-entry-control")=="1"
                            try:
                                result=change_entry_control(home,request=payload,enabled=control_writable,
                                    now_ms=time.time_ns()//1_000_000)
                                if lose_control_reply:
                                    r.abort()
                                else:
                                    r.fulfill(status=200,json=result)
                            except Exception:
                                r.fulfill(status=409,json={"status":"entry_control_refused_reload","orders_sent":False})
                        elif req.method=="GET" and path=="/api/profile":
                            r.fulfill(status=200,json=snapshot(policy))
                        elif req.method=="GET" and path=="/api/paper-session?limit=10":
                            r.fulfill(status=200,json={"position_count":244,"open_position_count":0,
                                "closed_position_count":244,"intent_count":249,"positions":[],"intents":[],
                                "history_start_offset":10,"history_revision":"a"*64,"orders_sent":False})
                        elif req.method=="GET" and path=="/api/paper-finance?bankroll=200":
                            r.fulfill(status=200,json=FINANCE)
                        elif req.method=="GET" and path=="/api/paper-cross-reference":
                            r.fulfill(status=200,json=CROSS_REFERENCE)
                        elif req.method=="POST" and path=="/api/profile":
                            payload=json.loads(req.post_data)
                            posts.append(payload)
                            assert req.headers.get("x-cia-paper-profile")=="1"
                            r.fulfill(status=200,json=save(policy,revision=payload["revision"],edits=payload["edits"]))
                        elif req.method=="GET" and path.startswith("/api/"):
                            r.fulfill(status=503,json={"status":"fixture_not_available"})
                        else:
                            forbidden.append((req.method,path));r.abort()
                    page.route("**/*",route)
                    page.goto(ORIGIN+"/",wait_until="load")
                    expect(page.locator("#save")).to_be_enabled()
                    expect(page.locator("h1")).to_have_text("Operação PAPER")
                    expect(page.locator("#session-open")).to_have_text("0")
                    expect(page.locator("#session-closed")).to_have_text("244")
                    expect(page.locator("#status")).to_be_hidden()
                    expect(page.locator("#paper-position-rows")).to_contain_text("Nenhuma posição PAPER em aberto")
                    expect(page.locator("[data-workspace-panel]:visible")).to_have_count(1)
                    expect(page.locator('a[data-primary-route="posicoes"]')).to_have_attribute("aria-current","location")
                    page.screenshot(path=str(out_dir/f"workspace-operation-light-{width}.png"))
                    page.locator("#theme-toggle").click()
                    expect(page.locator("html")).to_have_attribute("data-theme","dark")
                    page.screenshot(path=str(out_dir/f"workspace-operation-dark-{width}.png"))
                    page.locator('a[data-context-route="historico"]').click()
                    expect(page.locator("h1")).to_have_text("Histórico PAPER")
                    expect(page.locator("#paper-recent-closed-rows")).to_be_visible()
                    expect(page.locator("#paper-position-rows")).to_be_hidden()
                    page.locator('a[data-context-route="posicoes"]').click()
                    page.locator('a[data-primary-route="entrada"]').click()
                    expect(page.locator("h1")).to_have_text("Indicadores")
                    expect(page.locator("#workspace-heading")).to_be_focused()
                    expect(page.locator("[data-workspace-panel]:visible")).to_have_count(1)
                    previous_stop=page.locator("#p-stop_roi").input_value()
                    page.locator('a[data-context-route="saidas"]').click()
                    page.locator("#p-stop_roi").fill("124")
                    page.locator('a[data-context-route="carteira"]').click()
                    page.locator('a[data-context-route="saidas"]').click()
                    expect(page.locator("#p-stop_roi")).to_have_value("124")
                    page.locator("#p-stop_roi").fill(previous_stop)
                    # Native back/forward and hash preserve workspace state.
                    page.go_back(wait_until="commit")
                    expect(page.locator("h1")).to_have_text("Risco de carteira")
                    page.go_forward(wait_until="commit")
                    expect(page.locator("h1")).to_have_text("Saídas e alavancagem")
                    page.screenshot(path=str(out_dir/f"workspace-exits-dark-{width}.png"))
                    page.locator("#theme-toggle").click()
                    expect(page.locator("html")).to_have_attribute("data-theme","light")
                    page.screenshot(path=str(out_dir/f"workspace-exits-light-{width}.png"))
                    assert not posts and not control_posts
                    page.locator('a[data-primary-route="posicoes"]').click()
                    expect(page.locator("#entry-control-status")).to_contain_text("Pausa de novas entradas inativa")
                    expect(page.locator("#entry-control-change")).to_be_disabled()
                    page.locator("#entry-control-confirm").check()
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("pausadas")
                    assert read_entry_control(home)["paused"] is True
                    assert len(control_posts)==1 and not posts
                    page.reload(wait_until="load")
                    expect(page.locator("#entry-control-status")).to_contain_text("pausadas")
                    expect(page.locator("#entry-control-change")).to_be_disabled()
                    page.locator("#entry-control-confirm").check()
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("Pausa de novas entradas inativa")
                    assert read_entry_control(home)["sequence"]==2
                    assert len(control_posts)==2 and not posts
                    # Lost reply after commit must not cause an automatic retry.
                    lose_control_reply=True
                    page.locator("#entry-control-confirm").check()
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("indisponível")
                    expect(page.locator("#entry-control-feedback")).to_contain_text("não confirmada")
                    expect(page.locator("#entry-control-change")).to_be_hidden()
                    assert read_entry_control(home)["sequence"]==3
                    assert len(control_posts)==3
                    lose_control_reply=False
                    page.locator("#entry-control-refresh").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("pausadas")
                    expect(page.locator("#entry-control-change")).to_be_disabled()
                    page.locator("#entry-control-confirm").check()
                    # An independently committed resume makes the displayed
                    # sequence stale; the browser must not overwrite it.
                    change_entry_control(home,request={"action":"resume","expected_sequence":3,"confirm":True},
                                         enabled=True,now_ms=time.time_ns()//1_000_000)
                    page.locator("#entry-control-change").click()
                    expect(page.locator("#entry-control-feedback")).to_contain_text("não confirmada")
                    assert read_entry_control(home)["sequence"]==4
                    assert len(control_posts)==4 and not posts
                    control_writable=False
                    page.locator("#entry-control-refresh").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("Somente leitura")
                    expect(page.locator("#entry-control-change")).to_be_hidden()
                    control_available=False
                    page.locator("#entry-control-refresh").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("indisponível")
                    expect(page.locator("#entry-control-change")).to_be_hidden()
                    control_available=True
                    control_writable=True
                    page.locator("#entry-control-refresh").click()
                    expect(page.locator("#entry-control-status")).to_contain_text("Pausa de novas entradas inativa")
                    expect(page.locator("#entry-control-change")).to_be_disabled()
                    assert len(control_posts)==4 and not posts
                    page.locator("#entry-control-status").screenshot(path=str(out_dir/f"entry-control-{width}.png"))
                    expect(page.locator("#p-target-count")).to_have_value("2")
                    expect(page.locator("#p-budget-enabled")).not_to_be_checked()
                    expect(page.locator("#p-protect-partial-profit")).not_to_be_checked()
                    expect(page.locator("#budget-fields")).to_be_hidden()
                    assert not any("paper-finance?" in path or path=="/api/research-preview" for _,path in calls)
                    # No unrelated save may change exact existing bps.
                    page.locator('a[data-primary-route="entrada"]').click()
                    page.locator("#save").click()
                    expect(page.locator("#status")).to_contain_text("Perfil salvo")
                    assert snapshot(policy)["paper"]["target_distances_bps"]==initial["paper"]["target_distances_bps"]
                    assert "risk" not in posts[-1]["edits"]
                    assert "protect_partial_profit" not in posts[-1]["edits"]["paper"]
                    page.locator('a[data-context-route="saidas"]').click()
                    page.locator("#p-stop_roi").fill("125")
                    expect(page.locator("#p-stop-risk-note")).to_contain_text("2,5% do preço")
                    expect(page.locator("#p-stop-risk-note")).to_contain_text("perda bruta pode superar o investimento inicial")
                    expect(page.locator("#p-stop-risk-note")).to_contain_text("risco depende da conta inteira")
                    page.locator("#p-target-count").select_option("8")
                    for i in range(1,9):
                        page.locator(f"#p-target{i}_roi").fill(str(i*50))
                        page.locator(f"#p-partial{i}").fill("30" if i==1 else "50" if i==2 else "5")
                        page.locator(f"#p-basis{i}").select_option("REMAINING_BALANCE" if i==2 else "INITIAL_POSITION")
                    page.locator("#p-runner_floor_percent").fill("5")
                    page.locator("#p-trailing-enabled").check()
                    page.locator("#p-trail-distance").fill("75")
                    page.locator("#p-protect-partial-profit").check()
                    page.locator('a[data-context-route="carteira"]').click()
                    page.locator("#p-budget-enabled").check()
                    expect(page.locator("#budget-preview")).to_contain_text("Orçamento inválido")
                    page.locator("#save").click()
                    expect(page.locator("#status")).to_contain_text("Não foi possível salvar")
                    assert len(posts)==1
                    for k,v in BUDGET.items():page.locator("#p-budget-"+k).fill(v)
                    expect(page.locator("#exit-allocation-preview")).to_contain_text("residual 5%")
                    page.locator("#p-budget-max_committed_margin_quote").fill("201")
                    page.locator("#save").click()
                    expect(page.locator("#budget-preview")).to_contain_text("Orçamento inválido")
                    assert len(posts)==1
                    page.locator("#p-budget-max_committed_margin_quote").fill("20")
                    page.locator("#save").click()
                    expect(page.locator("#status")).to_contain_text("Perfil salvo")
                    assert len(posts)==2
                    actual=snapshot(policy);cfg=read_owner_paper_policy(policy)
                    assert len(actual["paper"]["tranches"])==8 and cfg.exits.runner_floor_percent==Decimal(5)
                    assert cfg.exits.protect_partial_profit is True
                    assert cfg.exits.stop_distance_bps==Decimal(250)
                    assert actual["risk"]["portfolio_budget"]==BUDGET
                    assert cfg.limits.portfolio_budget.cross_maintenance_bps==Decimal(50)
                    page.locator('a[data-context-route="saidas"]').click()
                    expect(page.locator("#p-exit-step8")).to_be_visible()
                    page.locator("#saidas").screenshot(path=str(out_dir/f"eight-exits-{width}.png"))
                    page.locator('a[data-context-route="carteira"]').click()
                    page.locator("#carteira").screenshot(path=str(out_dir/f"portfolio-budget-{width}.png"))
                    page.reload(wait_until="load")
                    expect(page.locator("#p-target-count")).to_have_value("8")
                    expect(page.locator("#p-budget-enabled")).to_be_checked()
                    expect(page.locator("#p-budget-cross_maintenance_bps")).to_have_value("50")
                    expect(page.locator("#p-protect-partial-profit")).to_be_checked()
                    expect(page.locator("#p-target8_roi")).to_have_value("400")
                    page.locator('a[data-primary-route="financeiro"]').click()
                    before_cross=snapshot(policy)["revision"]
                    page.locator("#cross-wallet-refresh").click()
                    expect(page.locator("#cross-wallet-metrics .decision-metric")).to_have_count(12)
                    expect(page.locator("#cross-wallet-metrics")).to_contain_text("Sem dados")
                    expect(page.locator("#cross-wallet-status")).to_contain_text("Marcas ausentes ou vencidas")
                    expect(page.locator("#cross-wallet-status")).to_contain_text("Não representam saldo da corretora")
                    assert snapshot(policy)["revision"]==before_cross and len(posts)==2
                    assert page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")<=1
                    page.locator('section[aria-labelledby="cross-wallet-title"]').screenshot(path=str(out_dir/f"cross-wallet-incomplete-{width}.png"))
                    page.locator("#trade-include-costs").check()
                    page.locator("#finance-bankroll").fill("200")
                    page.locator("#finance-refresh").click()
                    expect(page.locator("#finance-metrics")).to_contain_text("219 / 244")
                    expect(page.locator("#finance-metrics .metric-group")).to_have_count(3)
                    expect(page.locator("#finance-metrics [data-tone=negative]")).to_have_count(2)
                    expect(page.locator("#finance-metrics")).to_contain_text("Incompleto")
                    expect(page.locator("#finance-status")).to_contain_text("17 consultas pendentes")
                    expect(page.locator("#finance-status")).to_contain_text("Funding incremental autorizado")
                    expect(page.locator("#finance-status")).to_contain_text("4 posições encerradas ainda fora dos lotes")
                    expect(page.locator("#finance-metrics")).to_contain_text("Líquido condicional das encerradas")
                    expect(page.locator("#finance-metrics")).to_contain_text("8 / 128")
                    expect(page.locator("#finance-metrics")).to_contain_text("13 / 500")
                    page.locator("#financeiro").screenshot(path=str(out_dir/f"finance-{width}.png"))
                    page.screenshot(path=str(out_dir/f"workspace-finance-light-{width}.png"))
                    page.locator("#theme-toggle").click()
                    page.screenshot(path=str(out_dir/f"workspace-finance-dark-{width}.png"))
                    page.locator("#theme-toggle").click()
                    page.locator('a[data-primary-route="entrada"]').click()
                    page.locator('a[data-context-route="saidas"]').click()
                    page.locator("#p-stop_roi").fill("25.12345678")
                    page.locator("#p-target-count").select_option("1")
                    page.locator("#p-partial1").fill("100")
                    page.locator("#p-trailing-enabled").uncheck()
                    page.locator("#p-runner_floor_percent").fill("0")
                    page.locator("#p-protect-partial-profit").uncheck()
                    page.locator('a[data-context-route="carteira"]').click()
                    page.locator("#p-budget-enabled").uncheck()
                    page.locator("#save").click()
                    expect(page.locator("#status")).to_contain_text("Perfil salvo")
                    actual=snapshot(policy)
                    assert len(posts)==3 and len(actual["paper"]["tranches"])==1
                    assert actual["paper"]["stop_distance_bps"]=="50.246914"
                    assert "risk" not in actual and "runner_trailing" not in actual["paper"]
                    assert "protect_partial_profit" not in actual["paper"]
                    page.locator('a[data-context-route="saidas"]').click()
                    expect(page.locator("#p-exit-step2")).to_be_hidden()
                    overflow=page.evaluate("Math.max(document.documentElement.scrollWidth,document.body.scrollWidth)-innerWidth")
                    assert overflow<=1,(width,overflow)
                    assert not forbidden,forbidden
                    assert not errors,errors
                    records.append({"width":width,"overflow":overflow,"fixture_profile_posts":3,
                                    "settings_roundtrip":True,"finance_partial_explicit":True,"entry_control_roundtrip":True,"entry_control_posts":len(control_posts)})
                    ctx.close()
        finally:browser.close()
    result={"status":"PASS","records":records,"public_network_requests":0,"orders_sent":False}
    (out_dir/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out-dir",required=True,type=Path)
    print(json.dumps(run(p.parse_args().out_dir),sort_keys=True))
