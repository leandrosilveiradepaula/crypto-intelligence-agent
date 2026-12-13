/* D487: user-controlled PAPER parameters, with owner-only localhost saving.
   No direct venue access, websocket, orders or browser-side trading engine. */
(function () {
"use strict";
const $ = id => document.getElementById(id);

/* D647: workspace presentation only, never a trading or profile action. */
const WORKSPACES=Object.freeze({
 posicoes:["posicoes","operations","Operação PAPER","Resultados, operações recentes e posições em acompanhamento."],
 historico:["posicoes","operations","Histórico PAPER","Operações encerradas, intenções e demonstrações separadas."],
 financeiro:["financeiro","finance","Financeiro","Resultados condicionais, custos e funding do diário PAPER."],
 diagnostico:["diagnostico","decisions","Decisões","Entenda os sinais e filtros do último ciclo concluído."],
 "avaliacao-historica":["diagnostico","decisions","Avaliação histórica","Pesquisa retrospectiva dos 50 ativos, sem entradas ou ordens."],
 entrada:["entrada","strategy","Indicadores","Configure a regra e os indicadores das próximas sessões."],
 saidas:["entrada","strategy","Saídas e alavancagem","Defina margem, stop, alvos, saídas parciais e residual."],
 carteira:["entrada","strategy","Risco de carteira","Limites opcionais para futuras posições PAPER."],
 laboratorio:["laboratorio","research","Combinações","Compare indicadores usando dados já armazenados."],
 comparacao:["laboratorio","research","Comparar estratégias","Examine resultados retrospectivos sem ativar uma estratégia."],
 "annual-title":["laboratorio","research","Resultados anuais","Consulte relatórios existentes, sem iniciar novas simulações."]
});
let activeWorkspace=null;
function syncWorkspace(moveFocus=false){
 const hash=location.hash.slice(1);
 const route=Object.prototype.hasOwnProperty.call(WORKSPACES,hash)?hash:"posicoes";
 const [primary,group,title,desc]=WORKSPACES[route],changed=route!==activeWorkspace;
 activeWorkspace=route;
 for(const node of document.querySelectorAll("[data-workspace-panel]"))node.hidden=node.dataset.workspacePanel!==route;
 for(const node of document.querySelectorAll("[data-context]"))node.hidden=node.dataset.context!==group;
 for(const node of document.querySelectorAll("[data-primary-route],[data-context-route]")){
  const current=node.dataset.primaryRoute===primary||node.dataset.contextRoute===route;
  if(current)node.setAttribute("aria-current",node.dataset.contextRoute?"page":"location");
  else node.removeAttribute("aria-current");
 }
 $("trade-include-costs-label").hidden=!["posicoes","historico","financeiro"].includes(route);
 $("profile-actions").hidden=group!=="strategy";
 $("operation-inspector").hidden=group!=="operations";
 syncProfileStatus();
 $("workspace-heading").textContent=title;$("workspace-description").textContent=desc;
 document.title=title+" · Crypto Intelligence";
 if(["posicoes","historico","financeiro"].includes(route))maybeLoadTradeDashboard();
 if(changed&&moveFocus){$("workspace-heading").focus({preventScroll:true});window.scrollTo({top:0,behavior:"instant"});}
}
function setWorkspaceTheme(theme){
 const dark=theme==="dark";
 document.documentElement.dataset.theme=dark?"dark":"light";
 $("theme-toggle").textContent=dark?"Tema claro":"Tema escuro";
 $("theme-toggle").setAttribute("aria-pressed",String(dark));
}
function initWorkspace(){
 let theme="light";try{if(localStorage.getItem("cia-panel-theme")==="dark")theme="dark";}catch(_){}
 setWorkspaceTheme(theme);
 try{includeTradeCosts=localStorage.getItem("cia-include-trade-costs")==="yes";}catch(_){}
 $("trade-include-costs").checked=includeTradeCosts;
 applyTradeCostMode(false);
 $("trade-include-costs").addEventListener("change",()=>{
   includeTradeCosts=$("trade-include-costs").checked;
   try{localStorage.setItem("cia-include-trade-costs",includeTradeCosts?"yes":"no");}catch(_){}
   applyTradeCostMode(true);
 });
 $("theme-toggle").addEventListener("click",()=>{
  const next=document.documentElement.dataset.theme==="dark"?"light":"dark";
  setWorkspaceTheme(next);try{localStorage.setItem("cia-panel-theme",next);}catch(_){}
 });
 window.addEventListener("hashchange",()=>syncWorkspace(true));
 document.querySelector(".skip-link").addEventListener("click",event=>{
  event.preventDefault();$("workspace-heading").focus({preventScroll:true});
  $("workspace-heading").scrollIntoView({block:"start"});
 });
 syncWorkspace(false);
}
const RESEARCH_INT = ["ema_period","atr_period","extrema_period",
  "quote_volume_period","compression_bars","baseline_bars","cooldown_bars"];
const RESEARCH_DEC = ["max_atr_ratio","min_quote_volume_ratio"];
let snapshot = null, edited = false;
const RECENT_LIMIT=10;
let historyCount = null, historyOffset = RECENT_LIMIT, historyRevision = null, loadedHistory = [];
let paperRefreshInFlight = false, historyGeneration = 0;
let tradeDashboard=null,tradeAttempted=false,tradeLoading=false,tradePage=0;
let tradeReadRevision=null, tradeSnapshotStale=false, tradeRefreshFailed=false;
let lastTradeAttempt=0;
let includeTradeCosts=false, cachedSessionPositions=null, cachedDemoPositions=null, cachedScorecard=null;
const TRADE_REFRESH_MS=60000;
let previewFunnel = null, previewFilter = "historical_candidate";
function syncProfileStatus(){
  const node=$("status");
  node.hidden=WORKSPACES[activeWorkspace]?.[1]!=="strategy" && node.dataset.error!=="true";
}
const status = (msg, error=false) => {
  $("status").textContent = msg;
  $("status").dataset.error = error ? "true" : "false";
  syncProfileStatus();
};
const trim = value => String(value).trim().replace(",", ".");
function numeric(id, maximum=100000) {
  const v = trim($(id).value);
  if (!/^(?:0|[1-9]\d*)(?:\.\d{1,8})?$/.test(v) ||
      !Number.isFinite(Number(v)) || Number(v) > maximum) {
    throw new Error("Informe um número válido em " + id);
  }
  return v;
}
function integer(id, maximum, min=0) {
  const v = numeric(id, maximum);
  if (!/^\d+$/.test(v) || Number(v)<min) {
    throw new Error("Período inválido em " + id);
  }
  return Number(v);
}
function formatted(v) {
  const x = Number(v);
  if (!Number.isFinite(x)) throw new Error("Número inválido");
  return x.toFixed(8).replace(/0+$/,"").replace(/\.$/,"");
}
function priceBpsFromMarginRoi(roi, leverage) {
  // ROI has up to 8 fractional places. Multiplication by 100 and
  // conversion to 6 fractional bps cancels exactly: scaled ROI / leverage.
  // Round only the new rate, half-even at the engine's six-place boundary.
  const text=String(roi);
  if(!/^(?:0|[1-9]\d*)(?:\.\d{1,8})?$/.test(text)||
     !Number.isInteger(leverage)||leverage<1) throw new Error("ROI ou alavancagem inválidos.");
  const [whole,frac=""]=text.split(".");
  const numerator=BigInt(whole)*100000000n+BigInt(frac.padEnd(8,"0"));
  const div=BigInt(leverage), rem=numerator%div;
  let units=numerator/div;
  if(rem*2n>div || (rem*2n===div && units%2n===1n)) units++;
  const decimals=String(units%1000000n).padStart(6,"0").replace(/0+$/,"");
  return String(units/1000000n)+(decimals?"."+decimals:"");
}
function marginRoiFromPriceBps(bps, leverage) {
  return formatted(Number(bps) * leverage / 100);
}
function customDefaults(cross) {
  return {ema:cross.map(period=>({enabled:true,period})),
    sma:cross.map(period=>({enabled:false,period})),
    pivot_supertrend:{enabled:false,pivot_period:2,atr_period:10,atr_factor:"3"},
    bollinger:{enabled:false,period:20,deviations:"2",mode:"breakout"},
    rsi:{enabled:false,period:14,long_min:50,long_max:70}};
}
function refreshCustom() {
  $("custom-indicators").hidden = $("r-entry_mode").value!=="indicator_combo";
  const active = [];
  for (const family of ["ema","sma"]) {
    for (let i=0;i<3;i++) {
      const on=$("ci-"+family+"-"+i+"-enabled").checked;
      const field=$("ci-"+family+"-"+i+"-period");
      field.disabled=!on;
      if (on) active.push(family.toUpperCase()+" "+field.value);
    }
  }
  const p=$("ci-pivot-enabled").checked;
  for (const id of ["ci-pivot-period","ci-pivot-atr","ci-pivot-factor"]) $(id).disabled=!p;
  if (p) active.push("Pivot SuperTrend");
  const bb=$("ci-bb-enabled").checked;
  for (const id of ["ci-bb-period","ci-bb-deviations","ci-bb-mode"]) $(id).disabled=!bb;
  if (bb) active.push("Bollinger "+$("ci-bb-period").value+"/"+$("ci-bb-deviations").value);
  const rsi=$("ci-rsi-enabled").checked;
  for (const id of ["ci-rsi-period","ci-rsi-min","ci-rsi-max"]) $(id).disabled=!rsi;
  if (rsi) active.push("RSI "+$("ci-rsi-period").value);
  $("custom-summary").textContent=active.length ?
    "Ativos: "+active.join(" + ")+". Mudanças valem após salvar e iniciar nova sessão PAPER." :
    "Todos desligados: não haverá novas entradas por este modo. Posições existentes continuam acompanhadas.";
}
function fillCustom(profile) {
  for (const family of ["ema","sma"]) {
    profile[family].forEach((row,i)=>{
      $("ci-"+family+"-"+i+"-enabled").checked=row.enabled===true;
      $("ci-"+family+"-"+i+"-period").value=row.period;
    });
  }
  const p=profile.pivot_supertrend;
  $("ci-pivot-enabled").checked=p.enabled===true;
  $("ci-pivot-period").value=p.pivot_period;
  $("ci-pivot-atr").value=p.atr_period;
  $("ci-pivot-factor").value=p.atr_factor;
  const bb=profile.bollinger || {enabled:false,period:20,deviations:"2",mode:"breakout"};
  $("ci-bb-enabled").checked=bb.enabled===true;
  $("ci-bb-period").value=bb.period;
  $("ci-bb-deviations").value=bb.deviations;
  $("ci-bb-mode").value=bb.mode;
  const rsi=profile.rsi || {enabled:false,period:14,long_min:50,long_max:70};
  $("ci-rsi-enabled").checked=rsi.enabled===true;
  $("ci-rsi-period").value=rsi.period;
  $("ci-rsi-min").value=rsi.long_min;
  $("ci-rsi-max").value=rsi.long_max;
  refreshCustom();
}
function collectCustom() {
  const result={};
  for (const family of ["ema","sma"]) {
    const rows=[0,1,2].map(i=>({
      enabled:$("ci-"+family+"-"+i+"-enabled").checked,
      period:integer("ci-"+family+"-"+i+"-period",120,2),
    }));
    const active=rows.filter(r=>r.enabled).map(r=>r.period);
    if (active.some((v,i)=>i>0 && active[i-1]>=v)) {
      throw new Error("Os períodos "+family.toUpperCase()+" ativos devem ser crescentes.");
    }
    result[family]=rows;
  }
  const factor=numeric("ci-pivot-factor",100);
  if (Number(factor)<0.1 || (factor.split(".")[1]||"").length>6) {
    throw new Error("Fator ATR deve estar entre 0,1 e 100, com até 6 casas decimais.");
  }
  result.pivot_supertrend={
    enabled:$("ci-pivot-enabled").checked,
    pivot_period:integer("ci-pivot-period",50,1),
    atr_period:integer("ci-pivot-atr",120,1),
    atr_factor:factor,
  };
  const dev=numeric("ci-bb-deviations",10);
  const mode=$("ci-bb-mode").value;
  if (Number(dev)<0.1 || (dev.split(".")[1]||"").length>6 || !["breakout","reentry"].includes(mode)) {
    throw new Error("Bollinger: multiplicador entre 0,1 e 10, até 6 casas decimais, e regra válida.");
  }
  result.bollinger={enabled:$("ci-bb-enabled").checked,period:integer("ci-bb-period",120,2),deviations:dev,mode};
  const lower=integer("ci-rsi-min",99,50), upper=integer("ci-rsi-max",100,51);
  if (lower>=upper) throw new Error("RSI: limite inferior deve ser menor que o superior.");
  result.rsi={enabled:$("ci-rsi-enabled").checked,period:integer("ci-rsi-period",120,2),long_min:lower,long_max:upper};
  return result;
}
// Exact percentage arithmetic for two tranches (six decimal places).
// Only the display converts to Number; the server repeats PRE1 Decimal checks.
const BUDGET_FIELDS=["reference_bankroll_quote","max_committed_margin_quote",
  "max_reference_drawdown_quote","max_abs_directional_exposure_quote","funding_reserve_quote"];
function exitCount() {
  return integer("p-target-count",8,1);
}
function readTranches() {
  return Array.from({length:exitCount()},(_,i)=>({basis:$("p-basis"+(i+1)).value,
      percent:numeric("p-partial"+(i+1),100)}));
}
function exitAllocation(tranches,runner,requireRunner=false) {
  const scale=100000000n, initial=scale**8n;
  const units=v=>{
    if (!/^(?:0|[1-9]\d*)(?:\.\d{1,6})?$/.test(v)) throw new Error("Percentuais: até 6 casas decimais.");
    const [whole,frac=""]=v.split(".");
    const n=BigInt(whole)*1000000n+BigInt(frac.padEnd(6,"0"));
    if(n>scale) throw new Error("Percentuais devem estar entre 0 e 100.");
    return n;
  };
  if(tranches.length<1||tranches.length>8) throw new Error("Defina de 1 a 8 saídas.");
  const floor=initial*units(runner)/scale;
  let rest=initial;
  const amounts=[];
  for(const t of tranches){
    if(!["INITIAL_POSITION","REMAINING_BALANCE"].includes(t.basis)) throw new Error("Base de saída inválida.");
    const base=t.basis==="INITIAL_POSITION"?initial:rest;
    const amount=base*units(t.percent)/scale;
    if(amount<=0n||amount>rest-floor) throw new Error("As saídas ultrapassam o saldo ou o mínimo residual.");
    rest-=amount; amounts.push(amount);
  }
  if(requireRunner && (floor<=0n || rest!==floor)) throw new Error("Para trailing, o residual deve ser positivo e exatamente igual ao piso.");
  return [...amounts,rest].map(n=>Number(n)*100/Number(initial));
}
function readExitAllocation() {
  return exitAllocation(readTranches(),numeric("p-runner_floor_percent",100),$("p-trailing-enabled").checked);
}
function refreshExitAllocation() {
  const root=$("exit-allocation-preview");
  try {
    const values=readExitAllocation();
    const remaining=values.pop(), fmt=v=>v.toLocaleString("pt-BR",{maximumFractionDigits:6})+"%";
    root.textContent="Sobre a posição inicial: "+values.map((v,i)=>"saída "+(i+1)+" "+fmt(v)).join(" · ")+" · residual "+fmt(remaining)+". Antes de custos e lote (visualização arredondada).";
  } catch(e) {root.textContent="Plano inválido: "+e.message;}
}
function refreshStopNote(){
  const root=$("p-stop-risk-note");
  try{
    const leverage=integer("p-leverage",100,1);
    const bps=Number(originalOrConvertedRoi("p-stop_roi",snapshot?.paper?.stop_distance_bps,leverage));
    if(!(bps>0)) throw new Error("Informe um stop positivo.");
    const roi=bps*leverage/100;
    const move=(bps/100).toLocaleString("pt-BR",{maximumFractionDigits:8});
    root.textContent="Distância bruta do stop: "+move+"% do preço. "+
      (roi>=100?"A perda bruta pode superar o investimento inicial e consumir a banca compartilhada. Em Cross, o risco depende da conta inteira, não de uma barreira isolada. ":"Custos e risco da conta não estão incluídos nessa distância. ")+
      "Simulação PAPER; não garante execução nem proteção.";
  }catch(e){root.textContent="Stop inválido: "+e.message;}
}
function refreshExitCount() {
  const count=exitCount();
  for(let i=1;i<=8;i++){
    $("p-exit-step"+i).hidden=i>count;
    for(const id of ["p-target"+i+"_roi","p-partial"+i,"p-basis"+i]) $(id).disabled=i>count;
  }
  refreshExitAllocation();
}
function refreshTrailingFields() {
  const on=$("p-trailing-enabled").checked;
  $("p-trail-activation").disabled=!on;
  $("p-trail-distance").disabled=!on;
  refreshExitAllocation();
}
function exactAmount(id,zero=false){
  const v=trim($(id).value);
  if(!/^(?:0|[1-9]\d{0,24})(?:\.\d{1,18})?$/.test(v)) throw new Error("Preencha todos os valores do orçamento (até 18 casas decimais).");
  const [whole,frac=""]=v.split(".");
  const n=BigInt(whole)*10n**18n+BigInt(frac.padEnd(18,"0"));
  if((!zero&&n===0n)||n>10n**42n) throw new Error("Valor de orçamento fora dos limites.");
  return {text:v,units:n};
}
function readBudget(){
  if(!$("p-budget-enabled").checked) return null;
  const data=Object.fromEntries(BUDGET_FIELDS.map(k=>[k,exactAmount("p-budget-"+k,k==="funding_reserve_quote")]));
  const bank=data.reference_bankroll_quote.units;
  if(data.max_committed_margin_quote.units>bank||data.max_reference_drawdown_quote.units>bank||data.funding_reserve_quote.units>=bank) throw new Error("Margem e drawdown máximos não podem superar a banca; a reserva deve ser menor.");
  const result=Object.fromEntries(BUDGET_FIELDS.map(k=>[k,data[k].text]));
  const raw=$("p-budget-cross_maintenance_bps").value.trim();
  if(raw){
    const mm=exactAmount("p-budget-cross_maintenance_bps");
    if(mm.units>=10000n*10n**18n)throw new Error("Manutenção hipotética deve ser menor que 10.000 bps.");
    result.cross_maintenance_bps=mm.text;
  }
  return result;
}
function refreshBudget(){
  const on=$("p-budget-enabled").checked;
  $("budget-fields").hidden=!on;
  for(const k of [...BUDGET_FIELDS,"cross_maintenance_bps"]) $("p-budget-"+k).disabled=!on;
  try {
    const v=readBudget();
    $("budget-preview").textContent=v?"Banca compartilhada proposta: "+v.reference_bankroll_quote+" USDT. "+(v.cross_maintenance_bps?"Manutenção Cross hipotética: "+v.cross_maintenance_bps+" bps do nominal marcado. ":"Sem hipótese numérica de manutenção. ")+"Só será aplicado se você salvar.":"Orçamento adicional desativado; os limites existentes continuam valendo.";
  }catch(e){$("budget-preview").textContent="Orçamento inválido: "+e.message;}
}
function originalOrConvertedRoi(id,original,leverage){
  // D448 bounds a stop/target to 1000 bps of underlying movement.
  // ROI is only a presentation unit; it must not impose another cap.
  const v=numeric(id,leverage*10);
  if(original!==undefined && snapshot?.paper?.leverage===leverage &&
      v===marginRoiFromPriceBps(original,leverage)) return String(original);
  const bps=priceBpsFromMarginRoi(v,leverage);
  if(!(Number(bps)>0&&Number(bps)<=1000)) throw new Error("Distância de stop/alvo deve ser positiva e de até 10% do preço.");
  return bps;
}
function fill(model) {
  RESEARCH_INT.forEach(k => $("r-"+k).value = model.research[k]);
  RESEARCH_DEC.forEach(k => $("r-"+k).value = model.research[k]);
  $("r-entry_mode").value = model.research.entry_mode || "breakout";
  const cross = model.research.ema_cross_periods || [10,30,60];
  ["fast","mid","trend"].forEach((k,i) => $("r-ma_"+k).value = cross[i]);
  fillCustom(model.research.indicators || customDefaults(cross));
  $("r-experimental_paper_relaxation").checked =
    model.research.experimental_paper_relaxation === true;
  $("p-margin_quote").value = model.paper.margin_quote;
  $("p-leverage").value = model.paper.leverage;
  $("p-stop_roi").value = marginRoiFromPriceBps(
    model.paper.stop_distance_bps, model.paper.leverage);
  if(!Array.isArray(model.paper.target_distances_bps)||!Array.isArray(model.paper.tranches)||
     model.paper.target_distances_bps.length!==model.paper.tranches.length||
     model.paper.tranches.length<1||model.paper.tranches.length>8) throw new Error("Plano de saídas incompatível.");
  $("p-target-count").value=String(model.paper.tranches.length);
  for(let i=1;i<=8;i++){
    const step=model.paper.tranches[i-1];
    $("p-target"+i+"_roi").value=step?marginRoiFromPriceBps(model.paper.target_distances_bps[i-1],model.paper.leverage):"";
    $("p-partial"+i).value=step?step.percent:"";
    $("p-basis"+i).value=step?step.basis:"INITIAL_POSITION";
  }
  $("p-runner_floor_percent").value = model.paper.runner_floor_percent;
  $("p-protect-partial-profit").checked=model.paper.protect_partial_profit===true;
  const budget=model.risk?.portfolio_budget;
  $("p-budget-enabled").checked=Boolean(budget);
  for(const k of [...BUDGET_FIELDS,"cross_maintenance_bps"]) $("p-budget-"+k).value=budget?.[k]??"";
  if(budget&&!$("finance-bankroll").value) $("finance-bankroll").value=budget.reference_bankroll_quote;
  refreshBudget();
  refreshExitCount();refreshStopNote();
  const trail=model.paper.runner_trailing;
  $("p-trailing-enabled").checked=Boolean(trail);
  $("p-trail-activation").value=trail?.activation_bps??"0";
  $("p-trail-distance").value=trail?.trail_distance_bps??"";
  refreshTrailingFields();
  edited = false;
}
function collect() {
  const research = {};
  RESEARCH_INT.forEach(k => {
    research[k] = integer("r-"+k,500, k==="cooldown_bars" ? 0 : 2);
  });
  RESEARCH_DEC.forEach(k => research[k] = numeric("r-"+k,100));
  research.experimental_paper_relaxation =
    $("r-experimental_paper_relaxation").checked;
  research.entry_mode = $("r-entry_mode").value;
  if (!["breakout","ema_cross","indicator_combo"].includes(research.entry_mode)) {
    throw new Error("Selecione uma regra de entrada válida.");
  }
  research.ema_cross_periods = ["fast","mid","trend"].map(
    k => integer("r-ma_"+k,120,2));
  const [fast,mid,trend] = research.ema_cross_periods;
  if (!(fast < mid && mid < trend)) {
    throw new Error("As EMAs devem ter períodos crescentes.");
  }
  if (research.entry_mode==="indicator_combo") {
    research.indicators=collectCustom();
  }
  const leverage=integer("p-leverage",100,1);
  const tranches=readTranches(), runner=numeric("p-runner_floor_percent",100);
  const targets=tranches.map((_,i)=>originalOrConvertedRoi("p-target"+(i+1)+"_roi",snapshot?.paper?.target_distances_bps[i],leverage));
  const stop=originalOrConvertedRoi("p-stop_roi",snapshot?.paper?.stop_distance_bps,leverage);
  if (!(Number(stop)>0) || targets.some((v,i)=>!(Number(v)>0)||(i>0&&Number(v)<=Number(targets[i-1])))) {
    throw new Error("Os alvos devem ser positivos e crescentes.");
  }
  exitAllocation(tranches,runner,$("p-trailing-enabled").checked);
  if (!research.experimental_paper_relaxation &&
      (Number(research.max_atr_ratio)>1 ||
       Number(research.min_quote_volume_ratio)<1)) {
    throw new Error("Ative o perfil experimental para usar ATR >1 ou volume <1.");
  }
  if (research.experimental_paper_relaxation &&
      (Number(research.max_atr_ratio)>2 ||
       Number(research.min_quote_volume_ratio)<.5)) {
    throw new Error("Perfil experimental admite ATR até 2 e volume desde 0,5.");
  }
  const paper = {
    leverage, margin_quote:numeric("p-margin_quote",10000),
    stop_distance_bps:stop,
    target_distances_bps:targets,
    tranches,
    runner_floor_percent:runner,
  };
  if ($("p-trailing-enabled").checked) {
    const activation=decimal6(numeric("p-trail-activation",9999.999999));
    const distance=decimal6(numeric("p-trail-distance",9999.999999));
    if (!(Number(distance)>0)) throw new Error("Informe distância positiva do trailing.");
    const previous=snapshot?.paper?.runner_trailing;
    paper.runner_trailing={activation_bps:activation,trail_distance_bps:distance,
      max_tick_gap_ms:previous?.max_tick_gap_ms??30000,
      max_last_tick_age_ms:previous?.max_last_tick_age_ms??3000,
      journal_mode:"continuous_checkpoint_v2"};
  } else if (snapshot?.paper?.runner_trailing) paper.runner_trailing=null;
  if($("p-protect-partial-profit").checked||snapshot?.paper?.protect_partial_profit!==undefined)
    paper.protect_partial_profit=$("p-protect-partial-profit").checked;
  const budget=readBudget();
  return {...(budget||snapshot?.risk?.portfolio_budget?{risk:{portfolio_budget:budget}}:{}),research,paper};
}
async function getJson(url, options) {
  const response = await fetch(url, {
    credentials:"same-origin", cache:"no-store", ...options,
  });
  const value = await response.json();
  if (!response.ok) {
    throw new Error(value.status || "O servidor local recusou a solicitação.");
  }
  return value;
}
let entryControl=null, entryControlBusy=false;
function validateEntryControl(d){
  if(!d || d.schema_version!=="d645-paper-entry-control-v1" ||
     d.paper_only!==true || d.orders_sent!==false || d.live_trading_authorized!==false ||
     typeof d.paused!=="boolean" || typeof d.mutation_enabled!=="boolean" ||
     !Number.isSafeInteger(d.sequence) || d.sequence<0 || d.sequence>1000000000 ||
     !Number.isSafeInteger(d.changed_at_ms) || d.changed_at_ms<0 ||
     d.changed_at_ms>253402300799999 ||
     d.paused!==(d.sequence%2===1) ||
     (d.sequence===0 ? d.last_action!=="unset" || d.changed_at_ms!==0 :
       d.last_action!==(d.paused?"pause":"resume") || d.changed_at_ms===0))
    throw new Error("Estado do controle inválido.");
  return d;
}
function renderEntryControl(d){
  const prev=entryControl;
  entryControl=d;
  const allowed=!!d && d.mutation_enabled && d.sequence<1000000000;
  const check=$("entry-control-confirm"), button=$("entry-control-change");
  if(!d || !prev || prev.sequence!==d.sequence || prev.mutation_enabled!==d.mutation_enabled)
    check.checked=false;
  $("entry-control-confirm-label").hidden=!allowed;
  check.disabled=!allowed || entryControlBusy;
  button.hidden=!allowed;
  button.disabled=!allowed || entryControlBusy || !check.checked;
  $("entry-control-refresh").disabled=entryControlBusy;
  button.textContent=d?.paused?"Retomar novas entradas":"Pausar novas entradas";
  $("entry-control-status").dataset.tone=!d?"warning":d.paused?"warning":"neutral";
  $("entry-control-status").textContent=d?
    (d.paused?"Novas entradas PAPER pausadas.":"Pausa de novas entradas inativa; demais gates continuam.")+
      " Revisão "+d.sequence+". "+
      (allowed?"Controle disponível.":"Somente leitura; alteração não habilitada.")+
      (d.changed_at_ms?" Última alteração: "+new Date(d.changed_at_ms).toLocaleString("pt-BR")+".":""):
    "Estado da pausa indisponível. Não presumir que o motor aceita novas entradas.";
}
async function loadEntryControl(){
  if(entryControlBusy)return;
  entryControlBusy=true;renderEntryControl(entryControl);
  try{renderEntryControl(validateEntryControl(await getJson("/api/paper-entry-control")));}
  catch(e){renderEntryControl(null);}
  finally{entryControlBusy=false;renderEntryControl(entryControl);}
}
async function changeEntryControl(){
  if(entryControlBusy || !entryControl || !entryControl.mutation_enabled ||
      !$("entry-control-confirm").checked || entryControl.sequence>=1000000000)return;
  const previous=entryControl;
  entryControlBusy=true;renderEntryControl(previous);
  $("entry-control-confirm").checked=false;
  $("entry-control-feedback").textContent="Solicitação local em andamento…";
  try{
    const result=validateEntryControl(await getJson("/api/paper-entry-control",{
      method:"POST",headers:{"Content-Type":"application/json","X-CIA-Paper-Entry-Control":"1"},
      body:JSON.stringify({action:previous.paused?"resume":"pause",expected_sequence:previous.sequence,confirm:true})
    }));
    if(result.sequence!==previous.sequence+1 || result.paused===previous.paused)
      throw new Error("Resposta não confirma a alteração.");
    renderEntryControl(result);
    $("entry-control-feedback").textContent=result.paused?
      "Pausa confirmada pelo diário PAPER.":"Retomada confirmada pelo diário PAPER.";
  }catch(e){
    // A lost response may follow a committed mutation. Never assume success
    // or retry automatically; fetch the persisted state before another action.
    renderEntryControl(null);
    $("entry-control-feedback").textContent="Alteração não confirmada. Atualize o controle antes de tentar novamente.";
  }finally{entryControlBusy=false;renderEntryControl(entryControl);}
}
async function load() {
  try {
    snapshot = await getJson("/api/profile");
    fill(snapshot);
    $("save").disabled = false;
    $("preview").disabled = false;
    $("compare-history").disabled = false;
    status("Perfil PAPER carregado. Você pode alterar os valores e salvar. Nenhuma posição será modificada.");
    $("preview-details").textContent="Histórico: consulte quando desejar.";
  } catch (error) {
    status("Perfil indisponível. Abra pelo servidor privado da VPS e verifique as permissões: "+error.message,true);
  }
}
async function save() {
  if (!snapshot) return;
  $("save").disabled = true;
  try {
    const edits = collect();
    const result = await getJson("/api/profile",{
      method:"POST",
      headers:{"Content-Type":"application/json","X-CIA-Paper-Profile":"1"},
      body: JSON.stringify({revision:snapshot.revision,edits}),
    });
    snapshot = result;
    fill(snapshot);
    edited = false;
    status("Perfil salvo na VPS. Será lido pelo motor na PRÓXIMA sessão PAPER; as posições atuais permanecem iguais.");
    $("preview-details").textContent="Perfil atualizado; consulte o histórico quando desejar.";
  } catch(error) {
    status("Não foi possível salvar: "+error.message+
      ". Confirme os parâmetros ou recarregue o perfil.",true);
  } finally {
    $("save").disabled = false;
  }
}
async function loadPaperSession() {
  if (paperRefreshInFlight) return;
  paperRefreshInFlight = true;
  $("paper-session-refresh").disabled = true;
  try {
    const d=await getJson("/api/paper-session?limit="+RECENT_LIMIT);
    if(d.status==="paper_session_not_started")throw new Error("session_not_started");
    if(d.orders_sent!==false||!Array.isArray(d.intents)||!Array.isArray(d.positions)||
       ![d.position_count,d.open_position_count,d.closed_position_count,d.intent_count??d.intents.length].every(v=>Number.isSafeInteger(v)&&v>=0)||
       d.open_position_count+d.closed_position_count!==d.position_count||
       d.positions.some(p=>!["OPEN","PARTIAL","CLOSED"].includes(p.status))||
       d.positions.filter(p=>p.status!=="CLOSED").length!==d.open_position_count)
      throw new Error("session_not_validated");
    $("session-open").textContent=d.open_position_count;
    $("session-closed").textContent=d.closed_position_count;
    $("session-intents").textContent=d.intent_count??d.intents.length;
    $("paper-session-details").textContent =
      d.open_position_count+" em aberto · "+d.closed_position_count+
      " encerrada(s) · "+(d.intent_count ?? d.intents.length)+
      " intenção(ões) PAPER (mais recentes: "+d.intents.length+
      "). Ordens reais: NÃO.";
    cachedSessionPositions=d.positions;cachedScorecard=d.paper_scorecard;
    showPaperScorecard(d.paper_scorecard);
    const container=$("paper-session-rows");
    container.replaceChildren();
    for (const intent of d.intents) {
      const row=document.createElement("div");
      row.className="row";
      const a=document.createElement("strong");
      a.textContent=intent.symbol+" · "+intent.side;
      const b=document.createElement("span");
      b.className="muted";
      b.textContent=intent.status+" · preenchido "+intent.filled_units+
        " / "+intent.requested_units+" (PAPER)";
      row.append(a,b);
      container.append(row);
    }
    showPositions("paper-position-rows",d.positions.filter(p=>p.status!=="CLOSED"),"Nenhuma posição PAPER em aberto.");
    showPositions("paper-recent-closed-rows",d.positions.filter(p=>p.status==="CLOSED"),"Nenhuma operação encerrada na janela recente.");
    if (historyCount !== d.position_count || historyRevision !== (d.history_revision??null)) {
      historyGeneration++;
      historyCount = d.position_count;
      historyRevision = d.history_revision??null;
      historyOffset = d.history_start_offset??Math.min(RECENT_LIMIT,d.position_count);
      loadedHistory = [];
      $("history-rows").replaceChildren();
    }
    $("history-next").disabled = !(d.position_count > historyOffset);
    if(tradeDashboard && tradeReadRevision!==historyRevision)markTradeSnapshotChanged();
  } catch(e) {
    for(const id of ["session-open","session-closed","session-intents"])$(id).textContent="—";
    $("paper-session-details").textContent=e.message==="session_not_started"?"Diário PAPER ainda não iniciado.":"Diário da sessão ainda indisponível. Não presumir posições ou fills.";
    cachedSessionPositions=null;cachedScorecard=null;
    showPositions("paper-position-rows",[],"Estado não disponível.");
    showPositions("paper-recent-closed-rows",[],"Estado não disponível.");
    $("paper-session-rows").replaceChildren();
    historyGeneration++;
    historyCount = null;
    historyOffset = RECENT_LIMIT;
    historyRevision = null;
    loadedHistory = [];
    $("history-rows").replaceChildren();
    $("history-next").disabled = true;
    $("paper-scorecard-metrics").replaceChildren();
    $("paper-scorecard-note").textContent="Desempenho indisponível: diário PAPER não confirmado.";
  }
  try {
    const op=await getJson("/api/paper-operator");
    $("paper-operator-status").dataset.tone="neutral";
    $("paper-operator-status").textContent =
      "Operador local: "+op.status+" · sessões: "+op.cycle_attempts+
      ". Status recente, mas cobertura de stop e execução na corretora NÃO são garantidas.";
  } catch(e) {
    $("paper-operator-status").dataset.tone="warning";
    $("paper-operator-status").textContent =
      "Operador sem confirmação recente. Não presumir stops ativos.";
  }
  try {
    const d=await getJson("/api/paper-demo");
    cachedDemoPositions=d.positions;
    showPositions("paper-demo-rows",d.positions,
      "Nenhuma posição demonstrativa registrada.");
  } catch(e) {
    cachedDemoPositions=null;
    $("paper-demo-rows").textContent="Diário demonstrativo indisponível.";
  } finally {
    paperRefreshInFlight = false;
    $("paper-session-refresh").disabled = false;
  }
}


/* D649: the server supplies a single checked inventory and all economics.
   Formatting and filters are presentation only. No bankroll is required. */
const TRADE_PAGE=25;
const tradeNum=x=>typeof x==="string"&&/^-?\d+(?:\.\d+)?$/.test(x)&&Number.isFinite(Number(x))?Number(x):null;
const tradeFormat=(x,digits=4,sign=false)=>{
  const n=tradeNum(x);return n===null?"Sem dados":new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:digits,signDisplay:sign?"exceptZero":"auto"}).format(n);
};
const tradeMoney=x=>tradeFormat(x,4,true)+" USDT";
const tradePrice=x=>typeof x==="string"?x.replace(/(\.\d*?[1-9])0+$/,"$1").replace(/\.0+$/,""):"—";
const tradeTone=x=>tradeNum(x)>0?"positive":tradeNum(x)<0?"negative":"neutral";
const tradeRange=(a,b,unit=" USDT")=>{
  if(tradeNum(a)===null||tradeNum(b)===null)return "Pendente";
  const x=tradeFormat(a,4,true),y=tradeFormat(b,4,true);
  return (x===y?x:x+" a "+y)+unit;
};
const tradeDate=x=>Number.isSafeInteger(x)&&x>0?new Date(x).toLocaleString("pt-BR",{dateStyle:"short",timeStyle:"short"}):"—";
const tradeEl=(tag,cls,value)=>{
  const x=document.createElement(tag);if(cls)x.className=cls;if(value!==undefined)x.textContent=value;return x;
};
function applyTradeCostMode(repaint){
  $("trade-cost-mode-description").textContent=includeTradeCosts?
    "Inclui taxas, slippage e funding condicional quando disponível.": 
    "Modo bruto: não desconta taxas, slippage ou funding; os custos registrados são preservados.";
  $("trade-asset-mode").textContent=includeTradeCosts?
    "Posições encerradas · após taxas e slippage, antes do funding.":"Posições encerradas · resultado bruto, sem custos.";
  $("trade-curve-mode").textContent="Por data de fechamento, "+(includeTradeCosts?"antes do funding.":"no modo bruto.")+" Não é saldo de conta nem curva de equity intrabar.";
  $("finance-accounting").hidden=!includeTradeCosts;
  $("finance-gross-accounting-note").hidden=includeTradeCosts;
  const filter=$("trade-outcome"),pending=filter.querySelector('option[value="pending"]');
  pending.disabled=!includeTradeCosts;pending.hidden=!includeTradeCosts;
  if(!includeTradeCosts&&filter.value==="pending")filter.value="all";
  if(!includeTradeCosts){costScenario=null;$("cost-scenario").hidden=true;}
  if(!repaint)return;
  if(tradeDashboard){
    renderTradeDashboard();
    if(tradeRefreshFailed){
      const message="Atualização indisponível. Última leitura validada: "+tradeDate(tradeDashboard.observed_at_ms)+". Dados podem estar desatualizados.";
      $("trade-dashboard-status").textContent=message;$("trade-finance-status").textContent=message;
    }else if(tradeSnapshotStale){
      tradeSnapshotStale=false;markTradeSnapshotChanged();
    }
  }
  if(cachedSessionPositions){
    showPositions("paper-position-rows",cachedSessionPositions.filter(p=>p.status!=="CLOSED"),"Nenhuma posição PAPER em aberto.");
    showPositions("paper-recent-closed-rows",cachedSessionPositions.filter(p=>p.status==="CLOSED"),"Nenhuma operação encerrada na janela recente.");
  }
  if(cachedDemoPositions)showPositions("paper-demo-rows",cachedDemoPositions,"Nenhuma posição demonstrativa registrada.");
  if(loadedHistory.length)showPositions("history-rows",loadedHistory,"Sem operações encerradas mais antigas.");
  if(cachedScorecard)showPaperScorecard(cachedScorecard);
}
function validateTradeDashboard(d){
  if(!d||d.schema_version!=="d649-owner-paper-trade-dashboard-v1"||d.orders_sent!==false||
    d.account_balance_verified!==false||d.funding_settlement_verified!==false||d.mark_to_market_available!==false||
    d.profile_modified!==false||d.public_gets!==0||d.position_inventory_stable_on_readback!==true||
    !Array.isArray(d.rows)||d.rows.length>4096||!Array.isArray(d.assets)||!Array.isArray(d.curve)||
    ![d.positions,d.closed,d.open,d.winner,d.loser,d.flat,d.funding_resolved_closed].every(x=>Number.isSafeInteger(x)&&x>=0)||
    d.positions!==d.rows.length||d.closed+d.open!==d.positions||d.winner+d.loser+d.flat!==d.closed||
    d.funding_resolved_closed>d.closed||!Number.isSafeInteger(d.observed_at_ms)||typeof d.history_revision!=="string"||! /^[a-f0-9]{64}$/.test(d.history_revision))throw Error("Relatório de operações não validado.");
  const gross=d.gross_view;
  if(!gross||![gross.winner,gross.loser,gross.flat].every(x=>Number.isSafeInteger(x)&&x>=0)||
     gross.winner+gross.loser+gross.flat!==d.closed||!Array.isArray(gross.assets)||!Array.isArray(gross.curve)||
     ["closed_result_quote","closed_profit_quote","closed_loss_quote","active_realized_quote"].some(k=>tradeNum(gross[k])===null)||
     gross.assets.some(a=>tradeNum(a.gross_quote)===null)||gross.curve.some(p=>tradeNum(p.closed_gross_quote)===null))
    throw Error("Resultado bruto não validado.");
  const keys=new Set();
  for(const t of d.rows){
    if(!t||typeof t.key!=="string"||keys.has(t.key)||typeof t.symbol!=="string"||!["LONG","SHORT"].includes(t.side)||
      !["OPEN","PARTIAL","CLOSED"].includes(t.status)||!["winner","loser","flat","active"].includes(t.outcome_before_funding)||
      !Array.isArray(t.exit_fills)||tradeNum(t.net_before_funding_quote)===null||
      !["winner","loser","flat","active"].includes(t.gross_outcome)||tradeNum(t.gross_quote)===null||tradeNum(t.gross_roi_initial_invested_pct)===null||
      tradeNum(t.margin_quote)===null||tradeNum(t.margin_quote)<=0||
      !Number.isSafeInteger(t.opened_at_ms)||!Number.isSafeInteger(t.leverage))throw Error("Registro de posição inválido.");
    keys.add(t.key);
  }
  return d;
}
function markTradeSnapshotChanged(){
  if(tradeSnapshotStale)return;
  tradeSnapshotStale=true;
  const text="O diário mudou desde a leitura. Aguardando atualização dos resultados. Fotografia de "+tradeDate(tradeDashboard.observed_at_ms)+".";
  $("trade-dashboard-status").textContent=text;
  $("trade-finance-status").textContent=text;
  $("trade-history-status").textContent+=" Diário atualizado; aguardando nova leitura.";
}
function tradeWorkspaceVisible(){
  return ["posicoes","historico","financeiro"].includes(activeWorkspace)&&!document.hidden;
}
function tradeInteractionActive(){
  const node=document.activeElement;
  return !!node&&(node.id.startsWith("trade-")||
    !!node.closest("#trade-recent,#trade-history,#trade-asset-results,#trade-curve"));
}
function maybeLoadTradeDashboard(){
  if(!tradeWorkspaceVisible()||tradeLoading)return;
  if(!tradeAttempted){void loadTradeDashboard();return;}
  if(Date.now()-lastTradeAttempt>=TRADE_REFRESH_MS&&!tradeInteractionActive()){
    void loadTradeDashboard({automatic:true});
  }
}
async function loadTradeDashboard({automatic=false}={}){
  if(tradeLoading)return;
  tradeLoading=true;tradeAttempted=true;lastTradeAttempt=Date.now();
  for(const id of ["trade-refresh","trade-history-refresh","trade-finance-refresh"])$(id).disabled=true;
  if(!automatic||!tradeDashboard){
    $("trade-dashboard-status").textContent="Lendo operações e custos do diário completo…";
    $("trade-history-status").textContent="Carregando operações do diário completo…";
    $("trade-finance-status").textContent="Lendo operações e custos do diário completo…";
  }
  try{
    const d=validateTradeDashboard(await getJson("/api/paper-trades"));
    // An in-flight refresh must not move a reader's focus or repaint a
    // hidden workspace. A later bounded tick can retry.
    if(automatic&&(!tradeWorkspaceVisible()||tradeInteractionActive()))return;
    tradeDashboard=d;tradeReadRevision=d.history_revision;tradeSnapshotStale=false;tradeRefreshFailed=false;
    if(!automatic)tradePage=0;
    renderTradeDashboard();
    if(historyRevision!==null&&historyRevision!==tradeReadRevision)markTradeSnapshotChanged();
  }catch(e){
    if(automatic&&tradeDashboard){
      tradeRefreshFailed=true;tradeSnapshotStale=true;
      const message="Atualização indisponível. Última leitura validada: "+tradeDate(tradeDashboard.observed_at_ms)+". Dados podem estar desatualizados.";
      $("trade-dashboard-status").textContent=message;
      $("trade-finance-status").textContent=message;
      renderTradeHistoryStatusOnly();
      return;
    }
    tradeDashboard=null;
    for(const id of ["trade-kpis","trade-cost-summary","trade-recent","trade-history","trade-asset-results","trade-curve"])$(id).replaceChildren();
    const message="Resultados indisponíveis nesta leitura. Atualize para tentar novamente; nenhum resultado foi presumido.";
    $("trade-dashboard-status").textContent=message;$("trade-history-status").textContent=message;$("trade-finance-status").textContent=message;
    $("trade-recent").append(tradeEl("p","trade-empty","Histórico indisponível."));
    $("trade-history").append(tradeEl("p","trade-empty","Histórico indisponível."));
    $("trade-asset-results").append(tradeEl("p","trade-empty","Resultados por ativo indisponíveis."));
    $("trade-curve").append(tradeEl("p","trade-empty","Evolução indisponível."));
    $("trade-prev").disabled=true;$("trade-next").disabled=true;
  }finally{
    tradeLoading=false;
    for(const id of ["trade-refresh","trade-history-refresh","trade-finance-refresh"])$(id).disabled=false;
  }
}
function tradeRecord(t){
  const row=tradeEl("details","trade-row");row.dataset.tradeKey=t.key;
  const summary=tradeEl("summary");
  const cell=(label,value,note,tone)=>{
    const c=tradeEl("div","trade-cell");c.append(tradeEl("span","trade-label",label));
    const v=tradeEl("strong",tone?"trade-value":"",value);if(tone)v.dataset.tone=tone;
    c.append(v);if(note)c.append(tradeEl("small",null,note));summary.append(c);
  };
  const status=t.status==="CLOSED"?"Encerrada":t.status==="PARTIAL"?"Parcial":"Aberta";
  cell("Ativo",t.symbol,t.side+" · "+t.leverage+"x · "+status);
  cell("Entrada",tradeDate(t.opened_at_ms),"Saída: "+tradeDate(t.closed_at_ms));
  cell("Preços de referência",tradePrice(t.entry_price)+" → "+tradePrice(t.average_exit_price),"Investido: "+tradeFormat(t.margin_quote)+" USDT");
  const amount=includeTradeCosts?t.net_before_funding_quote:t.gross_quote;
  const roi=includeTradeCosts?t.roi_initial_margin_before_funding_pct:t.gross_roi_initial_invested_pct;
  cell(includeTradeCosts?"Pré-funding":"Bruto realizado",tradeMoney(amount),tradeFormat(roi,2,true)+"% do investido",tradeTone(amount));
  const resolved=t.funding_status==="conditional";
  const rangeTone=resolved?(tradeNum(t.net_after_funding_low_quote)>0?"positive":tradeNum(t.net_after_funding_high_quote)<0?"negative":"neutral"):"neutral";
  if(includeTradeCosts)cell("Após funding",resolved?tradeRange(t.net_after_funding_low_quote,t.net_after_funding_high_quote):t.status==="CLOSED"?"Pendente":"Em aberto",resolved?"Condicional":"Sem liquidação verificada",rangeTone);
  else cell("Saídas registradas",String(t.exit_fills.length),t.status==="CLOSED"?"Posição encerrada":"Saldo remanescente: "+t.remaining_units);
  const detail=tradeEl("div","trade-details");
  const facts=tradeEl("dl","record-data");
  for(const [label,value] of [
    ["Preço de entrada",t.entry_price],["Preço médio das saídas",t.average_exit_price??"Sem saída"],
    ["Quantidade inicial",t.initial_units],["Quantidade restante",t.remaining_units],
    ["Bruto realizado",tradeMoney(t.gross_quote)],
    ...(includeTradeCosts?[["Taxas modeladas",tradeFormat(t.fees_quote)+" USDT"],
    ["Slippage modelado",tradeFormat(t.slippage_quote)+" USDT"],
    ["Funding condicional",resolved?tradeRange(t.funding_cost_low_quote,t.funding_cost_high_quote):"Não reconciliado"],
    ["Retorno após funding / valor investido",resolved?tradeRange(t.roi_after_funding_low_pct,t.roi_after_funding_high_pct,"%"):"Não disponível"]]:[]),
    ["Stop (mark)",t.stop_price],["Quantidade executada no stop",t.stop_filled_units],["Quantidade executada no residual",t.runner_filled_units]
  ]){
    const x=tradeEl("div");x.append(tradeEl("dt",null,label),tradeEl("dd",null,String(value)));facts.append(x);
  }
  detail.append(facts,tradeEl("h3",null,"Saídas registradas ("+t.exit_fills.length+")"));
  for(const [i,f] of t.exit_fills.entries()){
    const x=tradeEl("div","trade-exit");
    x.append(tradeEl("strong",null,(i+1)+". "+tradeDate(f.at_ms)),tradeEl("span",null,f.units+" un. × "+f.price+" USDT"));
    detail.append(x);
  }
  if(!t.exit_fills.length)detail.append(tradeEl("p","muted","Nenhuma saída preenchida."));
  detail.append(tradeEl("p","muted","Preços de referência PAPER, não fills de corretora. "+(includeTradeCosts?"Resultado com custos registrados.":"Resultado bruto das saídas, sem taxas, slippage ou funding.")+" Posições abertas: não inclui PnL não realizado."));
  row.append(summary,detail);return row;
}
function renderTradeRows(root,rows,empty){
  const expanded=new Set(Array.from(root.querySelectorAll(".trade-row[open]"),x=>x.dataset.tradeKey));
  root.replaceChildren();
  if(!rows.length){root.append(tradeEl("p","trade-empty",empty));return;}
  const header=tradeEl("div","trade-table-head");
  for(const title of ["Ativo / direção","Data entrada / saída","Preço entrada / saída média",includeTradeCosts?"Resultado pré-funding":"Resultado bruto",includeTradeCosts?"Líquido após funding":"Saídas registradas"])header.append(tradeEl("span",null,title));
  root.append(header);
  for(const t of rows){const row=tradeRecord(t);row.open=expanded.has(t.key);root.append(row);}
}
function renderTradeHistoryStatusOnly(){
  const node=$("trade-history-status");
  node.textContent=node.textContent.replace(/ (?:Diário atualizado; aguardando nova leitura\.|Atualização indisponível; dados podem estar desatualizados\.)$/,"")+
    " Atualização indisponível; dados podem estar desatualizados.";
}
function renderTradeHistory(){
  if(!tradeDashboard)return;
  const query=$("trade-symbol").value.trim().toUpperCase(),outcome=$("trade-outcome").value,side=$("trade-side").value;
  const days=Number($("trade-period").value),cutoff=Number.isFinite(days)?tradeDashboard.observed_at_ms-days*86400000:0;
  const rows=tradeDashboard.rows.filter(t=>(!query||t.symbol.includes(query))&&
    (outcome==="all"||outcome==="pending"&&t.status==="CLOSED"&&t.funding_status!=="conditional"||(includeTradeCosts?t.outcome_before_funding:t.gross_outcome)===outcome)&&
    (side==="all"||t.side===side)&&(t.closed_at_ms||t.opened_at_ms)>=cutoff);
  tradePage=Math.max(0,Math.min(tradePage,Math.ceil(rows.length/TRADE_PAGE)-1));
  const first=tradePage*TRADE_PAGE,last=Math.min(first+TRADE_PAGE,rows.length);
  renderTradeRows($("trade-history"),rows.slice(first,last),"Nenhuma operação corresponde aos filtros.");
  const stale=tradeSnapshotStale||(historyRevision!==null&&tradeReadRevision!==historyRevision);
  $("trade-history-status").textContent=(rows.length? (first+1)+"–"+last+" de "+rows.length+" operações filtradas · "+tradeDashboard.positions+" no diário · período pela data de saída (abertas: entrada).":"0 operações nos filtros · "+tradeDashboard.positions+" no diário.")+" Leitura "+tradeDate(tradeDashboard.observed_at_ms)+(tradeRefreshFailed?". Atualização indisponível; dados podem estar desatualizados.":stale?". Diário atualizado; aguardando nova leitura.":".");
  $("trade-prev").disabled=tradePage===0;$("trade-next").disabled=last>=rows.length;
}
function renderTradeCurve(d){
  const root=$("trade-curve");root.replaceChildren();
  const curve=includeTradeCosts?d.curve:d.gross_view.curve;
  const point=p=>includeTradeCosts?p.closed_net_before_funding_quote:p.closed_gross_quote;
  const total=includeTradeCosts?d.closed_net_before_funding_quote:d.gross_view.closed_result_quote;
  const mode=includeTradeCosts?"pré-funding":"bruto";
  if(!curve.length){root.append(tradeEl("p","trade-empty","Nenhuma operação encerrada."));return;}
  const values=[0,...curve.map(p=>tradeNum(point(p)))];
  if(values.some(v=>v===null)){root.append(tradeEl("p","trade-empty","Curva indisponível."));return;}
  let low=Math.min(...values),high=Math.max(...values);if(low===high){low-=1;high+=1;}
  const ns="http://www.w3.org/2000/svg",svg=document.createElementNS(ns,"svg");
  svg.setAttribute("viewBox","0 0 640 180");svg.setAttribute("role","img");
  svg.setAttribute("aria-label","Resultado acumulado "+mode+" das operações encerradas: "+tradeMoney(total));
  const start=curve[0].closed_at_ms,end=curve[curve.length-1].closed_at_ms,span=Math.max(1,end-start);
  const x=at=>45+575*(at-start)/span,y=v=>12+142*(high-v)/(high-low);
  const axis=document.createElementNS(ns,"line");for(const [k,v] of Object.entries({x1:45,x2:620,y1:y(0),y2:y(0),class:"axis"}))axis.setAttribute(k,v);svg.append(axis);
  const path=document.createElementNS(ns,"path");
  let points="M 45 "+y(0);
  for(const p of curve)points+=" L "+x(p.closed_at_ms)+" "+y(Number(point(p)));
  path.setAttribute("d",points);path.setAttribute("class","trend");svg.append(path);
  const axisFmt=n=>new Intl.NumberFormat("pt-BR",{maximumFractionDigits:4}).format(n);
  for(const [label,at,yy] of [[axisFmt(high),4,18],[axisFmt(low),4,154],[new Date(start).toLocaleDateString("pt-BR"),45,174],[new Date(end).toLocaleDateString("pt-BR"),620,174]]){
    const t=document.createElementNS(ns,"text");t.setAttribute("x",at);t.setAttribute("y",yy);if(at===620)t.setAttribute("text-anchor","end");t.textContent=label;svg.append(t);
  }
  root.append(svg,tradeEl("p","muted","Total "+mode+" das encerradas: "+tradeMoney(total)+" · "+d.closed+" operações."));
}
function renderTradeDashboard(){
  const d=tradeDashboard,root=$("trade-kpis");root.replaceChildren();
  const gross=d.gross_view,costs=includeTradeCosts,counts=costs?d:gross;
  const complete=costs&&d.closed>0&&d.funding_resolved_closed===d.closed&&tradeNum(d.closed_net_after_funding_low_quote)!==null;
  const total=costs?d.closed_net_before_funding_quote:gross.closed_result_quote;
  const result=complete?tradeRange(d.closed_net_after_funding_low_quote,d.closed_net_after_funding_high_quote):tradeMoney(total);
  const tone=complete?(tradeNum(d.closed_net_after_funding_low_quote)>0?"positive":tradeNum(d.closed_net_after_funding_high_quote)<0?"negative":"neutral"):tradeTone(total);
  const mode=costs?"pré-funding":"bruto";
  decisionMetric(root,complete?"Encerradas · após funding condicional":"Encerradas · "+mode,result,tone);
  decisionMetric(root,"Lucros · "+mode,tradeMoney(costs?d.closed_profit_before_funding_quote:gross.closed_profit_quote),"positive");
  decisionMetric(root,"Perdas · "+mode,tradeMoney(costs?d.closed_loss_before_funding_quote:gross.closed_loss_quote),"negative");
  decisionMetric(root,"Acerto · "+mode,d.closed?new Intl.NumberFormat("pt-BR",{maximumFractionDigits:2}).format(100*counts.winner/d.closed)+"% · "+counts.winner+"/"+d.closed:"Sem encerradas");
  $("trade-dashboard-status").textContent=d.closed+" encerradas · "+counts.winner+" positivas · "+counts.loser+" negativas · "+counts.flat+" neutras · "+d.open+" abertas. "+(costs?"Funding: "+d.funding_resolved_closed+"/"+d.closed+" encerradas reconciliadas condicionalmente. ":"Modo bruto: taxas, slippage e funding não descontados. ")+"Leitura "+tradeDate(d.observed_at_ms)+". Não é saldo de corretora.";
  $("trade-finance-status").textContent=$("trade-dashboard-status").textContent;
  const cost=$("trade-cost-summary");cost.replaceChildren();
  const entries=costs?[["Bruto realizado",tradeMoney(d.gross_realized_quote)],["Taxas",tradeFormat(d.modeled_fees_quote)+" USDT"],["Slippage",tradeFormat(d.modeled_slippage_quote)+" USDT"],["Fluxo de abertas pré-funding",tradeMoney(d.active_cashflow_before_funding_quote)]]:
    [["Bruto realizado",tradeMoney(d.gross_realized_quote)],["Parciais realizadas de abertas",tradeMoney(gross.active_realized_quote)],["Custos","Não descontados"]];
  for(const [name,value] of entries){
    const item=tradeEl("span");item.append(document.createTextNode(name+": "),tradeEl("strong",null,value));cost.append(item);
  }
  renderTradeRows($("trade-recent"),d.rows.slice(0,8),"Nenhuma operação registrada.");
  renderTradeHistory();
  const a=$("trade-asset-results");a.replaceChildren();
  const assets=costs?d.assets:gross.assets;
  for(const asset of assets){
    const amount=costs?asset.net_before_funding_quote:asset.gross_quote;
    const row=tradeEl("div","row"),value=tradeEl("strong","trade-value",tradeMoney(amount));
    value.dataset.tone=tradeTone(amount);
    row.append(tradeEl("span",null,asset.symbol+" · "+asset.closed+" encerradas"),value);a.append(row);
  }
  if(!assets.length)a.append(tradeEl("p","trade-empty","Nenhuma operação encerrada."));
  renderTradeCurve(d);
}

async function loadCrossWallet(){
  const button=$("cross-wallet-refresh"),root=$("cross-wallet-metrics"),note=$("cross-wallet-status");
  button.disabled=true;root.replaceChildren();note.textContent="Consultando carteira PAPER…";
  try{
    const d=await getJson("/api/paper-cross-reference");
    if(d.schema_version!=="d663-cross-paper-reference-v1"||d.orders_sent!==false||
       d.profile_modified!==false||d.account_equity_verified!==false||d.reference_only!==true)
      throw new Error("Referência Cross não validada.");
    if(d.status==="budget_not_configured"){
      note.textContent="Banca não configurada no perfil salvo. Defina os parâmetros em Estratégia › Carteira. Não foi presumido saldo nem alterada a estratégia.";
      return;
    }
    const fmt=v=>v==null?"Sem dados":costFmt(costNumber(v));
    const fields=[
      ["Banca de referência (USDT)",d.reference_bankroll_quote],
      ["Saldo por fluxo registrado, pré-funding (USDT)",d.cashflow_balance_quote],
      ["Patrimônio marcado, pré-funding (USDT)",d.reference_equity_quote],
      ["PnL não realizado (USDT)",d.unrealized_mark_pnl_quote],
      ["Margem inicial marcada (USDT)",d.cross_current_initial_margin_quote],
      ["Reserva conservadora (USDT)",d.cross_reserved_margin_quote],
      ["Manutenção hipotética (USDT)",d.cross_maintenance_margin_quote],
      ["Capital disponível de referência (USDT)",d.free_reference_capital_quote],
      ["Exposição bruta marcada (USDT)",d.gross_mark_exposure_quote],
      ["Exposição líquida direcional (USDT)",d.net_directional_mark_exposure_quote]
    ];
    const band=document.createElement("div");band.className="metric-band";band.dataset.count=String(fields.length+2);
    for(const [title,value] of fields)decisionMetric(band,title,fmt(value));
    decisionMetric(band,"Posições abertas",String(d.active_positions));
    decisionMetric(band,"Stress para admissão",d.cross_reference_admission_stress==null?"Sem dados":d.cross_reference_admission_stress?"Sim":"Não");
    root.append(band);
    note.textContent=(d.runtime_policy_confirmed?"Política do motor observada. ":"Política salva, ainda não confirmada no motor; referência condicional. ")+
      (d.mark_coverage_complete?"Cobertura marcada completa na leitura. ":"Marcas ausentes ou vencidas: patrimônio e risco marcado indisponíveis. ")+
      "Valores PAPER pré-funding, com custos registrados independentemente do seletor bruto. Não representam saldo da corretora, liquidação real ou garantia de conexão.";
  }catch(e){root.replaceChildren();note.textContent="Carteira Cross indisponível: "+e.message+". Nenhum saldo presumido.";}
  finally{button.disabled=false;}
}

async function loadFinance(){
  const button=$("finance-refresh"), root=$("finance-metrics"), note=$("finance-status");
  button.disabled=true;root.replaceChildren();note.textContent="Lendo todo o diário PAPER…";
  try{
    const bank=exactAmount("finance-bankroll").text;
    const d=await getJson("/api/paper-finance?bankroll="+encodeURIComponent(bank));
    if(d.schema_version!=="d637-owner-paper-finance-v1"||d.orders_sent!==false||
       d.funding_settlement_verified!==false||d.account_balance_verified!==false||
       d.position_inventory_stable_on_readback!==true) throw new Error("Relatório financeiro não validado.");
    const fmt=v=>v===null||v===undefined?"Sem dados":costFmt(costNumber(v));
    const results=d.position_results;
    const range=(low,high)=>low==null||high==null?"Incompleto":fmt(low)+" a "+fmt(high);
    const cap=d.funding_capacity;
    const capStatus={available:"Disponível",processing:"Lote em processamento",
      capacity_exhausted:"Limite de autorização atingido",blocked:"Bloqueado; revisão necessária"};
    const tone=v=>{
      if(typeof v!=="string"||! /^-?\d+(?:\.\d+)?$/.test(v))return "neutral";
      const n=Number(v);return n>0?"positive":n<0?"negative":"neutral";
    };
    const grouped=[
      ["Resultado e risco",[
        ["Líquido condicional das encerradas (USDT)",range(d.closed_conditional_net_after_funding_low_quote,d.closed_conditional_net_after_funding_high_quote)],
        ["Fluxo pré-funding (USDT)",fmt(d.cashflow_before_funding_quote),tone(d.cashflow_before_funding_quote)],
        ["Saldo de referência pré-funding (USDT)",fmt(d.reference_balance_before_funding_quote)],
        ["Drawdown do fluxo realizado (USDT)",fmt(d.realized_cashflow_drawdown_quote)]
      ]],
      ["Operações e custos",[
        ["Posições encerradas",String(results.closed??0)],
        ["Positivas / negativas",(results.winner??0)+" / "+(results.loser??0)],
        ["Resultado bruto (USDT)",fmt(d.gross_realized_quote),tone(d.gross_realized_quote)],
        ["Taxas modeladas (USDT)",fmt(d.modeled_fees_quote)],
        ["Slippage modelado (USDT)",fmt(d.modeled_slippage_quote)]
      ]],
      ["Funding e cobertura",[
        ["Funding reconciliado (encerradas)",d.funding_resolved_closed_positions==null?"Sem dados":d.funding_resolved_closed_positions+" / "+d.position_results.closed],
        ["Fluxo total após funding condicional (USDT)",range(d.conditional_cashflow_after_funding_low_quote,d.conditional_cashflow_after_funding_high_quote)],
        ...(cap?[
          ["Capacidade do funding",capStatus[cap.status]??"Sem dados"],
          ["Lotes autorizados",cap.cohorts_used+" / "+cap.cohorts_limit],
          ["Posições adicionais autorizadas",cap.positions_used+" / "+cap.positions_limit],
          ["Consultas adicionais autorizadas",cap.public_gets_used+" / "+cap.public_gets_limit]
        ]:[])
      ]]
    ];
    for(const [label,items] of grouped){
      const section=document.createElement("section");section.className="metric-group";
      const heading=document.createElement("h3");heading.textContent=label;
      const band=document.createElement("div");band.className="metric-band";band.dataset.count=String(items.length);
      for(const [title,value,style] of items)decisionMetric(band,title,value,style);
      section.append(heading,band);root.append(section);
    }
    note.textContent="Leitura sob demanda de "+d.positions+" posições e "+d.fill_events+" fills, banca de referência "+fmt(d.reference_bankroll_quote)+" USDT. "+
      (d.funding_evidence_configured?(d.funding_rolling_enabled?"Funding incremental autorizado; ":"Funding por coortes autorizadas; ")+(d.funding_pending_requests??"sem número de")+" consultas pendentes nos lotes. "+
         (Number.isSafeInteger(d.funding_outside_frozen_cohort_closed)?d.funding_outside_frozen_cohort_closed+" posições encerradas ainda fora dos lotes. ":""):"Funding não configurado neste painel. ")+
      "O líquido das encerradas só é exibido com todas as encerradas reconciliadas; o fluxo total pode permanecer incompleto quando houver posição aberta. "+
      "Valores hipotéticos; saldo real, liquidação e settlement não verificados. Atualize para uma nova leitura.";
  }catch(e){root.replaceChildren();note.textContent="Financeiro indisponível: "+e.message+". Nenhum valor presumido.";}
  finally{button.disabled=false;}
}

async function loadMoreHistory() {
  const button = $("history-next");
  const generation = historyGeneration;
  button.disabled = true;
  try {
    const page = await getJson("/api/paper-history?offset="+historyOffset+"&limit=25"+(historyRevision?"&revision="+historyRevision:""));
    if (generation !== historyGeneration) return;
    if (page.schema_version !== "d502-owner-paper-history-page-v1" ||
        page.orders_sent !== false || !Array.isArray(page.positions) ||
        (historyRevision && page.history_revision!==historyRevision)) {
      throw new Error("Página de histórico não validada.");
    }
    historyOffset += page.positions.length;
    // Open/partial positions are already pinned at the top of the live
    // list, including positions older than the latest 50. Historical
    // pagination displays CLOSED operations only, without duplicating them.
    loadedHistory = loadedHistory.concat(
      page.positions.filter(p => p.status === "CLOSED")
    );
    showPositions("history-rows",loadedHistory,"Sem operações encerradas mais antigas.");
    button.disabled = !page.more_available;
  } catch(error) {
    if (generation !== historyGeneration) return;
    $("history-rows").textContent="Histórico indisponível: "+error.message;
    if(error.message==="paper_history_changed"){
      historyCount=null;historyRevision=null;loadedHistory=[];
      await loadPaperSession();
    }else button.disabled = false;
  }
}

function showPaperScorecard(d) {
  const root=$("paper-scorecard-metrics");
  const note=$("paper-scorecard-note");
  root.replaceChildren();
  if(!includeTradeCosts){note.textContent="Modo bruto ativo. Consulte o resultado completo e os acertos brutos no painel acima; o resumo contábil da janela recente usa custos registrados.";return;}
  if (!d || d.schema_version!=="d511-observed-paper-closed-scorecard-v1" ||
      d.orders_sent!==false || d.real_account_pnl_available!==false ||
      d.exchange_execution_verified!==false || d.funding_settlement_verified!==false) {
    note.textContent="Resumo de desempenho indisponível ou não validado.";
    return;
  }
  const value=v=>v===null || v===undefined ? "Sem dados" : String(v);
  decisionMetric(root,"Encerradas precificadas",d.sample_closed_priced+
    " / "+d.total_closed_positions_in_journal);
  decisionMetric(root,"Vitórias / derrotas",d.sample_winning_closed+
    " / "+d.sample_losing_closed);
  decisionMetric(root,"Resultado condicional (USDT)",value(
    d.conditional_closed_net_before_funding_quote));
  decisionMetric(root,"Recuo entre fechamentos (USDT)",value(
    d.max_drawdown_closed_trade_sequence_quote));
  const incomplete = !d.window_covers_every_closed_position ||
    !d.priced_covers_every_closed_position;
  note.textContent="Amostra: "+d.sample_closed_positions+
    " encerradas visíveis; "+d.sample_closed_unpriced+
    " sem preço verificável. Taxa de acerto da amostra: "+
    value(d.priced_closed_win_rate_percent)+"%. "+
    (incomplete?"Histórico incompleto ou sem preços; métricas PARCIAIS. ":"")+
    "Valores hipotéticos antes de funding; sem execução na corretora, "+
    "sem drawdown intrabar e sem validação fora da amostra.";
}

// D584: recorded economics and independent, browser-only sensitivity.
// No writes, fee discovery, change of execution type or recalculation of fills.
let costScenario = null;
const costNumber = (v) => {
  if (typeof v !== "string" || !/^-?\d+(?:\.\d+)?$/.test(v) ||
      !Number.isFinite(Number(v))) throw new Error("Valor financeiro indisponível.");
  return Number(v);
};
const costFmt=(v,digits=6)=>new Intl.NumberFormat("pt-BR",{
  minimumFractionDigits:2,maximumFractionDigits:digits}).format(v);
function checkedCostBreakdown(p) {
  const c=p.cost_breakdown;
  if (!c || c.schema_version!=="d584-frozen-paper-cost-breakdown-v1" ||
      c.source!=="immutable_paper_plan_and_reference_fills" || c.quote_currency!=="USDT" ||
      c.orders_sent!==false || c.venue_fee_schedule_verified!==false ||
      c.funding_settlement_verified!==false || c.unrealized_mark_pnl_available!==false ||
      c.as_of_ms!==p.as_of_ms || c.leverage_at_intent!==p.leverage_at_intent ||
      c.net_before_funding_quote!==p.conditional_result_before_funding_quote) return null;
  try {
    for (const k of ["requested_margin_quote","allocated_margin_quote","sizing_notional_quote",
      "entry_reference_price_quote","initial_entry_notional_quote","closed_entry_notional_quote",
      "exit_reference_notional_quote","remaining_entry_notional_quote","entry_fee_bps","exit_fee_bps",
      "entry_slippage_bps","exit_slippage_bps","total_fee_quote","total_slippage_quote",
      "total_cost_quote","remaining_entry_cost_quote","closed_quantity_pct"]) {
      if(costNumber(c[k])<0) return null;
    }
    if(costNumber(c.requested_margin_quote)<=0 || costNumber(c.entry_reference_price_quote)<=0 ||
       costNumber(c.closed_quantity_pct)>100 || costNumber(c.allocated_margin_quote)>costNumber(c.requested_margin_quote)) return null;
    for (const k of ["gross_realized_quote","net_before_funding_quote","roi_initial_margin_pct","accumulated_before_funding_quote","roi_accumulated_margin_pct"]) costNumber(c[k]);
    if(c.roi_closed_margin_pct!==null)costNumber(c.roi_closed_margin_pct);
    return c;
  }catch(_){return null;}
}
function costBreakdownCard(p){
  const c=checkedCostBreakdown(p);
  if(!c)return null;
  const root=document.createElement("details");
  root.className="cost-details";
  const title=document.createElement("summary");
  title.textContent="Margem, lucro e custos da posição";
  const metrics=document.createElement("div");
  metrics.className="decision-steps";
  const money=(name,key)=>decisionMetric(metrics,name,costFmt(costNumber(c[key]))+" USDT");
  money("Margem inicial solicitada","requested_margin_quote");
  money("Nominal inicial ao preço de entrada","initial_entry_notional_quote");
  money("Margem proporcional encerrada","allocated_margin_quote");
  money("Lucro / prejuízo bruto realizado","gross_realized_quote");
  money("Taxas atribuídas às saídas","total_fee_quote");
  money("Slippage adicional atribuído","total_slippage_quote");
  money("Parcela encerrada após custos, pré-funding","net_before_funding_quote");
  money("Acumulado da posição, pré-funding","accumulated_before_funding_quote");
  decisionMetric(metrics,"Retorno das saídas / margem inicial",costFmt(costNumber(c.roi_initial_margin_pct),2)+"%");
  decisionMetric(metrics,"Acumulado / margem inicial",costFmt(costNumber(c.roi_accumulated_margin_pct),2)+"%");
  decisionMetric(metrics,"Retorno / margem da parcela encerrada",c.roi_closed_margin_pct===null?"Nenhuma saída preenchida":costFmt(costNumber(c.roi_closed_margin_pct),2)+"%");
  money("Nominal restante ao preço de entrada","remaining_entry_notional_quote");
  money("Custo de entrada ainda não alocado","remaining_entry_cost_quote");
  const note=document.createElement("p");
  note.className="muted";
  note.textContent="Referência de entrada: "+c.entry_reference_price_quote+" USDT. Taxas simuladas congeladas: entrada "+c.entry_fee_bps+" bps / saída "+c.exit_fee_bps+
    " bps; slippage adicional: entrada "+c.entry_slippage_bps+" bps / saída "+c.exit_slippage_bps+
    " bps. 1 bp = 0,01%. Preços de referência do livro, não fills da Bybit. Funding e tarifa efetiva da conta não verificados. O nominal restante não é cotação atual; PnL da parte aberta indisponível.";
  root.append(title,metrics,note);
  {
    const btn=document.createElement("button");
    btn.type="button";btn.className="secondary cost-compare";
    btn.textContent="Comparar custos e risco isolado";
    btn.addEventListener("click",()=>openCostScenario(p,c));
    root.append(btn);
  }
  return root;
}
function openCostScenario(p,c){
  // Snapshot intentionally survives polling; timestamp visible, never called live.
  costScenario={symbol:p.symbol,side:p.side,asOf:p.as_of_ms,stop:p.stop_mark_price,c:{...c}};
  $("cost-entry-slip").value=c.entry_slippage_bps;
  $("cost-exit-slip").value=c.exit_slippage_bps;
  $("cost-entry-kind").value="taker";$("cost-exit-kind").value="taker";
  $("cost-scenario").hidden=false;
  $("cost-scenario-label").textContent=p.symbol+" · "+p.side+" · fotografia do diário em "+
    new Date(p.as_of_ms).toLocaleString("pt-BR")+". Quantidade e preços fixos.";
  refreshCostScenario();
  $("cost-scenario").scrollIntoView({block:"start"});
  $("cost-maker").focus({preventScroll:true});
}
function refreshCostScenario(){
  const output=$("cost-scenario-result"),risk=$("cost-risk-result");
  risk.textContent="";
  if(!costScenario){output.textContent="Selecione uma posição precificada.";return;}
  try{
    const c=costScenario.c;
    const maker=Number(numeric("cost-maker",1000)),taker=Number(numeric("cost-taker",1000));
    const feeFor=(id)=>{const kind=$(id).value;if(kind==="maker")return maker;if(kind==="taker")return taker;throw new Error("Tipo de taxa inválido.");};
    const entrySlip=Number(numeric("cost-entry-slip",1000)),exitSlip=Number(numeric("cost-exit-slip",1000));
    const a=costNumber(c.closed_entry_notional_quote),b=costNumber(c.exit_reference_notional_quote);
    const initial=costNumber(c.initial_entry_notional_quote),price=costNumber(c.entry_reference_price_quote);
    const lev=c.leverage_at_intent,sign=costScenario.side==="LONG"?1:costScenario.side==="SHORT"?-1:0;
    if(initial<=0||a<0||b<0||a>initial||!sign||!Number.isInteger(lev)||lev<1||lev>200)
      throw new Error("Base da posição inválida.");
    const reserveRate=Number(numeric("cost-reserve-taker",1000))/10000;
    const mm=Number(numeric("cost-maintenance",1000))/10000;
    const feeRate=taker/10000;
    const margin=initial/lev;
    // Order reservation uses taker estimates, not the selected hypothetical fill kind.
    const openReserve=initial*feeRate,closeReserve=initial*(1-sign/lev)*reserveRate;
    const budget=costNumber(c.requested_margin_quote);
    const maxNominal=budget/(1/lev+feeRate+(1-sign/lev)*reserveRate);
    const threshold=price*(1-sign/lev)/(1-sign*mm);
    const stop=costNumber(costScenario.stop);
    const distance=sign*(price-threshold)/price*100;
    const relation=distance<=0?"Sem folga adversa nesse cenário":sign*(price-stop)<=0?
      "Stop não adverso em relação à entrada":sign*(stop-threshold)<=0?
      "Liquidação hipotética pode anteceder ou coincidir com o stop":
      "Stop antes da liquidação hipotética; preenchimento não garantido";
    risk.textContent="Custo total de ordem de referência: "+costFmt(margin+openReserve+closeReserve)+
      " USDT (margem "+costFmt(margin)+" + taxa abertura "+costFmt(openReserve)+
      " + reserva fechamento "+costFmt(closeReserve)+"). Se a margem solicitada fosse o teto TOTAL, nominal teórico "+
      costFmt(maxNominal)+" USDT antes de lotes e limites. Liquidação isolada de referência: "+
      costFmt(threshold,8)+" USDT · distância adversa "+costFmt(distance,4)+"% · "+relation+
      ". Hipóteses: tier fixo, sem margem extra, dedução ou funding; não é preço de liquidação da conta. Reserva não é taxa já paga.";
    const fees=(a*feeFor("cost-entry-kind")+b*feeFor("cost-exit-kind"))/10000;
    const slip=(a*entrySlip+b*exitSlip)/10000;
    const net=costNumber(c.gross_realized_quote)-fees-slip;
    const delta=net-costNumber(c.net_before_funding_quote);
    const accum=net-(initial-a)*(feeFor("cost-entry-kind")+entrySlip)/10000;
    output.textContent="Cenário aproximado: taxas da parcela "+costFmt(fees)+" USDT · slippage "+costFmt(slip)+
      " USDT · parcela encerrada pré-funding "+costFmt(net)+" USDT · acumulado da posição pré-funding "+
      costFmt(accum)+" USDT · diferença da parcela vs diário "+costFmt(delta)+" USDT.";
  }catch(e){output.textContent="Cenário inválido: "+e.message;risk.textContent="";}
}
function positionDisplayKey(p){
  if(typeof p.symbol!=="string"||!["LONG","SHORT"].includes(p.side)||
     !Number.isSafeInteger(p.opened_at_ms)||p.opened_at_ms<=0)return null;
  return JSON.stringify([p.symbol,p.side,p.opened_at_ms]);
}
function showPositions(id,positions,emptyText) {
  const root=$(id),previousFocus=document.activeElement;
  const focusInside=root.contains(previousFocus);
  const prior=new Map(),oldDuplicates=new Set();
  for(const card of root.querySelectorAll("[data-record-key]")){
    const key=card.dataset.recordKey;
    if(prior.has(key)){oldDuplicates.add(key);continue;}
    prior.set(key,{cost:card.querySelector(".cost-details")?.open===true,
      exits:card.querySelector(".record-exits")?.open===true,
      focus:card.contains(previousFocus)?previousFocus.dataset.recordAction:null});
  }
  for(const key of oldDuplicates)prior.delete(key);
  root.replaceChildren();
  root.dataset.empty=String(!positions||!positions.length);
  if (!positions || !positions.length) {
    root.textContent=emptyText;
    if(focusInside&&root.tabIndex===-1&&!root.closest("[hidden]"))root.focus({preventScroll:true});
    return;
  }
  const counts=new Map();let focusTarget=null;
  for(const p of positions){const key=positionDisplayKey(p);if(key!==null)counts.set(key,(counts.get(key)||0)+1);}

  const statusLabel={OPEN:"Aberta",PARTIAL:"Saída parcial",CLOSED:"Encerrada"};
  const closureLabel={STOP:"Stop PAPER",TARGETS:"Alvos PAPER",RUNNER:"Trailing residual PAPER",OTHER:"Outras saídas PAPER"};
  for (const p of positions) {
    const card=document.createElement("article");
    card.className="position-record";
    const key=positionDisplayKey(p),stable=key!==null&&counts.get(key)===1;
    if(stable)card.dataset.recordKey=key;
    const before=stable?prior.get(key):null;
    const header=document.createElement("div");header.className="position-record-header";
    const symbol=document.createElement("strong");symbol.textContent=p.symbol+" · "+p.side;
    const tag=document.createElement("span");tag.className="record-status";
    tag.textContent=statusLabel[p.status]||"PAPER";
    tag.dataset.tone=p.status==="OPEN"?"active":p.status==="PARTIAL"?"partial":"neutral";
    header.append(symbol,tag);

    const facts=document.createElement("dl");facts.className="record-data";facts.style.margin="0";
    const fact=(label,value)=>{
      const row=document.createElement("div"),dt=document.createElement("dt"),dd=document.createElement("dd");
      dt.textContent=label;dd.textContent=value;row.append(dt,dd);facts.append(row);
    };
    fact("Quantidade restante",String(p.remaining_units)+" / "+String(p.initial_units));
    fact("Valor investido / alavancagem",p.requested_margin_quote==null||p.leverage_at_intent==null?"Não informadas":p.requested_margin_quote+" USDT · "+p.leverage_at_intent+"x");
    const levels=document.createElement("div");
    levels.className="muted";
    levels.textContent="Stop (mark): "+p.stop_mark_price+" · Alvos: "+(p.target_prices||[]).join(" / ")+" · Quantidade encerrada: "+p.filled_exit_units;
    const summary=document.createElement("div");
    summary.className="muted";
    if (p.closure_reason && p.closure_reason!=="NONE") {
      summary.textContent="Motivo do fechamento: "+
        (closureLabel[p.closure_reason] || "saída PAPER");
    }
    const pnl=document.createElement("div");
    pnl.className="muted record-pnl";
    const checked=checkedCostBreakdown(p);
    const amount=includeTradeCosts?p.conditional_result_before_funding_quote:checked?.gross_realized_quote;
    if (tradeNum(amount)!==null) {
      pnl.textContent=(includeTradeCosts?"Resultado PAPER estimado antes de funding: ":"Resultado bruto realizado (sem custos): ")+
        amount+" USDT (somente saídas registradas; não é saldo nem PnL na corretora)";
      pnl.dataset.tone=tradeTone(amount);
    } else {
      pnl.textContent="Resultado "+(includeTradeCosts?"financeiro":"bruto")+" indisponível para esta posição.";
    }
    const progress=document.createElement("div");
    progress.className="muted";
    const initial=Number(p.initial_units), filled=Number(p.filled_exit_units);
    if (p.initial_units!==null && p.initial_units!=="" &&
        p.filled_exit_units!==null && p.filled_exit_units!=="" &&
        Number.isFinite(initial) && initial>0 && Number.isFinite(filled) &&
        filled>=0 && filled<=initial) {
      progress.textContent="Quantidade encerrada: "+new Intl.NumberFormat("pt-BR",
        {maximumFractionDigits:2}).format(100*filled/initial)+"% da quantidade inicial (PAPER)";
    } else {
      progress.textContent="Percentual de saída indisponível.";
    }
    const checkpoint=document.createElement("div");
    checkpoint.className="muted";
    checkpoint.textContent=Number.isSafeInteger(p.as_of_ms) && p.as_of_ms>0 ?
      "Último checkpoint do diário: "+new Date(p.as_of_ms).toLocaleString("pt-BR") :
      "Último checkpoint não informado.";
    const exits=document.createElement("details");exits.className="record-exits";
    const exitTitle=document.createElement("summary");exitTitle.dataset.recordAction="exits";
    exitTitle.textContent="Ordens de saída simuladas (não são ordens na corretora)";
    exits.append(exitTitle);
    for (const order of (Array.isArray(p.exit_orders)?p.exit_orders:[])) {
      const line=document.createElement("div");
      line.className="muted";
      line.textContent=(order.kind==="STOP"?"Stop":order.kind==="TARGET"?"Alvo":order.kind==="RUNNER"?"Trailing residual":"Saída")+
        " · "+String(order.status)+" · quantidade preenchida: "+String(order.filled_units);
      exits.append(line);
    }
    if (exits.childElementCount===1) {
      const line=document.createElement("div");
      line.textContent="Nenhum registro de saída disponível.";
      exits.append(line);
    }
    card.append(header,facts,pnl,progress,levels);
    if(summary.textContent)card.append(summary);
    card.append(checkpoint);
    const costs=includeTradeCosts?costBreakdownCard(p):null;
    if(costs){
      costs.querySelector("summary").dataset.recordAction="cost";
      costs.querySelector(".cost-compare").dataset.recordAction="compare";
      costs.open=before?.cost===true;card.append(costs);
    }
    const runner=p.runner_trailing;
    if(runner && runner.native_stop_verified===false){
      const line=document.createElement("div");
      line.className="muted";
      const labels={awaiting_confirmed_partials:"Aguardando parciais confirmadas",awaiting_first_quote:"Aguardando primeira cotação",checkpoint_unavailable_or_stale:"Checkpoint indisponível ou desatualizado",not_activated:"Ainda não ativado",tracking:"Acompanhando",exit_pending:"Saída simulada pendente",exit_review:"Saída exige revisão",closed:"Encerrado",triggered:"Gatilho registrado"};
      line.textContent="Trailing PAPER: "+(labels[runner.status]||runner.status)+
        " · ativação "+runner.activation_bps+" bps · distância "+runner.trail_distance_bps+" bps"+
        (runner.last_observed_stop_mark_quote!=null?" · último stop observado "+runner.last_observed_stop_mark_quote:"")+
        (runner.observation_gap_count!=null?" · lacunas "+runner.observation_gap_count:"")+
        " · sem proteção nativa na corretora.";
      card.append(line);
    }
    exits.open=before?.exits===true;
    card.append(exits);
    root.append(card);
    if(before?.focus){
      for(const node of card.querySelectorAll("[data-record-action]"))
        if(node.dataset.recordAction===before.focus)focusTarget=node;
    }
  }
  if(focusInside&&!root.closest("[hidden]")){
    if(focusTarget)focusTarget.focus({preventScroll:true});
    else if(root.tabIndex===-1)root.focus({preventScroll:true});
  }
}

function decisionMetric(root, title, value, tone="neutral") {
  const box = document.createElement("div");
  box.className = "decision-metric";
  box.dataset.tone=tone;
  const strong = document.createElement("strong");
  strong.textContent = String(value);
  const caption = document.createElement("span");
  caption.textContent = title;
  box.append(strong, caption);
  root.append(box);
}

async function loadDecisionFunnel() {
  const details = $("decision-current");
  const steps = $("decision-steps");
  const reasons = $("decision-reasons");
  try {
    const d = await getJson("/api/paper-decision-funnel");
    if (d.schema_version !== "d509-paper-decision-funnel-v1" ||
        d.orders_sent !== false || d.exchange_orders_verified !== false ||
        d.source !== "previous_completed_public_lease_only") {
      throw new Error("Diagnóstico PAPER não validado.");
    }
    const messages = {
      last_lease_stale:"Último ciclo antigo; não representa o estado atual da conexão.",
      last_lease_abstained:"Ciclo anterior não completou a observação pública.",
      last_lease_stopped_for_operator:"Ciclo interrompido a pedido do operador. Não comprova cobertura contínua.",
      confirmed_n50_cohort_not_proven:"Não foi comprovada a coorte completa de velas WS.",
      confirmed_cohort_not_yet_researched:"Velas observadas, mas pesquisa causal ainda não concluída.",
      no_eligible_hypothesis_after_btc_filters:"Nenhuma hipótese elegível depois da estratégia e BTC.",
      paper_position_recorded_in_lease:"O último ciclo registrou uma posição PAPER.",
      paper_open_pending_in_lease:"O último ciclo registrou uma intenção de abertura PAPER.",
      candidates_without_paper_fill:"Houve candidatos, mas não há preenchimento PAPER comprovado neste resumo."
    };
    details.textContent = (messages[d.status] || "Resumo da última sessão PAPER.")+
      " Último ciclo: "+new Date(d.last_lease_at_ms).toLocaleString("pt-BR")+
      ". Fonte: diário de pesquisa WS público; sem proteção nativa nem ordem real.";
    steps.replaceChildren();
    const c = d.counters || {}, e = d.paper_event_counts || {};
    const number = v => Number.isInteger(v) && v >= 0 ? v : "—";
    decisionMetric(steps, "Velas fechadas por WS", number(c.accepted_confirmed_close_callbacks));
    const evaluated=Number.isInteger(c.paper_cohort_researched_count)?c.paper_cohort_researched_count:e.cohort_researched;
    decisionMetric(steps, "Pesquisas de coorte", number(evaluated));
    decisionMetric(steps, "Hipóteses técnicas (coortes pesquisadas)", evaluated>0?number(e.cohort_technical_hypotheses):"Não avaliado");
    decisionMetric(steps, "Rejeições por força relativa BTC", evaluated>0?number(e.cohort_btc_relative_rejections):"Não avaliado");
    decisionMetric(steps, "Candidatos relativos ao BTC", evaluated>0?number(c.paper_relative_btc_hypotheses):"Não avaliado");
    decisionMetric(steps, "Cotações recusadas pelo relógio PAPER", number(c.paper_quote_clock_abstentions));
    decisionMetric(steps, "Verificações de contrato concluídas", number(e.paper_contract_ready));
    decisionMetric(steps, "Risco PAPER calculado", number(e.paper_risk_observation_ready));
    decisionMetric(steps, "Entradas submetidas à avaliação", number(e.paper_entry_screen_attempted));
    decisionMetric(steps, "Posições PAPER criadas", number(e.paper_position_created));
    const names = {
      cohort_rest_ws_join_rejected_seen:"Junção causal REST + WS rejeitada (ocorreu no ciclo)",
      cohort_join_input_seen:"Escopo, hora ou callback incompatível",
      cohort_join_archive_seen:"Arquivo REST não passou na integridade/continuidade",
      cohort_join_journal_seen:"Diário WS indisponível ou inválido",
      cohort_join_missing_receipt_seen:"Faltou comprovante WS para a hora exata",
      cohort_join_receipt_identity_seen:"Identidade do comprovante WS divergiu",
      cohort_join_server_lag_seen:"Fechamento WS recebido com atraso superior a 3s",
      cohort_join_clock_seen:"Cronologia do servidor ou do último negócio incompatível",
      cohort_ws_history_rejected_seen:"Histórico WS rejeitado (ocorreu no ciclo)",
      cohort_indicator_evaluation_rejected_seen:"Dados rejeitados na avaliação dos indicadores (ocorreu no ciclo)",
      cohort_last_bar_mismatch_seen:"Última vela não corresponde ao fechamento (ocorreu no ciclo)",
      cohort_mixed_hours_seen:"Coorte de horas diferentes (ocorreu no ciclo)",
      cohort_stale_seen:"Janela de decisão expirada (ocorreu no ciclo)",
      configured_margin_does_not_fit_contract_lot:"Margem insuficiente para lote",
      public_contract_refresh_pending:"Aguardando contrato público atualizado",
      paper_contract_unavailable:"Contrato público inválido ou indisponível",
      paper_risk_unavailable:"Controle de risco PAPER indisponível",
      paper_risk_mark_coverage_missing:"Faltam preços recentes das posições abertas",
      paper_candidate_mark_retry_scheduled:"Nova avaliação agendada ao faltar preço recente de posição aberta",
      paper_candidate_window_expired:"Candidato expirou; nenhuma nova consulta de contrato",
      paper_candidate_quote_clock_wait_seen:"Cotação anterior ao fechamento ou vencida (aguardou cotação causal)",
      paper_risk_legacy_loss_guard:"Versão anterior exige diário sem preenchimentos",
      paper_risk_conditional_loss_unavailable:"Custos ou preços de preenchimentos PAPER não reconciliados",
      paper_risk_daily_loss_limit_seen:"Limite diário de perdas PAPER atingido (antes de funding)",
      paper_entry_margin_denied:"Entrada vetada pelo limite de margem/contrato",
      paper_entry_health_denied:"Entrada vetada pela saúde das posições",
      paper_entry_risk_denied:"Entrada vetada pelo controle de risco",
      paper_other_open_pending_seen:"Outra entrada PAPER aguardando preenchimento (ocorreu no ciclo)",
      paper_health_denied_paper_local_open_pending_conflict:"Outra intenção PAPER ainda não reconciliada",
      paper_health_denied_paper_local_route_capacity:"Capacidade técnica de rotas locais atingida",
      paper_health_denied_paper_local_route_unavailable:"Rota local de proteção ausente ou divergente",
      paper_health_denied_paper_local_symbol_already_held:"Já existe posição PAPER ativa nesse ativo",
      paper_entry_fill_pending_conflict:"Preenchimento bloqueado por intenção concorrente",
      paper_entry_fill_risk_denied:"Limite de risco atingido no preço de preenchimento",
      paper_entry_fill_route_capacity:"Rota de saída não cabe no registro local",
      paper_entry_fill_risk_unavailable:"Risco ou preços recentes indisponíveis no preenchimento",
      paper_entry_fill_health_denied:"Proteção local não reconciliada no preenchimento",
      hypothetical_target_cost_veto:"Primeiro alvo não cobre custos assumidos",
      hypothetical_stop_margin_veto:"Stop incompatível com margem simulada",
      observed_ticker_or_signal_stale:"Sinal ou cotação vencidos",
      paper_entry_spread_veto:"Spread acima do limite",
      paper_entry_top_book_liquidity_veto:"Liquidez do topo do livro insuficiente",
      paper_entry_target_after_costs_veto:"Alvo vetado no preenchimento simulado",
      paper_entry_stop_margin_veto:"Stop vetado no preenchimento simulado",
      paper_entry_replay_or_validation_blocked:"Entrada bloqueada pela validação",
      paper_open_expired_cancelled:"Intenção PAPER expirada",
      paper_open_pending_armed:"Intenções PAPER armadas",
      kline_confirmed_events_appended:"Velas WS persistidas"
    };
    const obstacles = Object.entries(names).map(([key,label]) => {
      const count = key in e ? e[key] : c[key];
      return Number.isInteger(count) && count > 0 ? (key.endsWith("_seen")?label:label+": "+count) : null;
    }).filter(Boolean);
    reasons.textContent = obstacles.length ? obstacles.join(" · ") :
      "Nenhuma causa individual de bloqueio registrada neste resumo. Nem todo candidato histórico gera uma entrada.";
  } catch (error) {
    details.textContent = "Ainda não há diagnóstico válido de um ciclo WS concluído. O operador pode estar executando a primeira sessão; não presumir falha nem entrada.";
    steps.replaceChildren();
    reasons.textContent = "";
  }
}

function showHistoricalDecisions() {
  const root = $("preview-rows");
  root.replaceChildren();
  document.querySelectorAll("[data-decision-filter]").forEach(node => {
    node.setAttribute("aria-pressed",
      node.dataset.decisionFilter === previewFilter ? "true" : "false");
  });
  if (!previewFunnel) return;
  const labels = {
    historical_candidate:"Candidato histórico · alinhado ao BTC",
    btc_relative_not_aligned:"Hipótese técnica · não alinhada ao BTC",
    no_technical_hypothesis:"Sem hipótese técnica nesta vela",
    btc_reference:"BTC · referência para comparação"
  };
  const selected = previewFunnel.decisions.filter(x =>
    previewFilter === "all" || x.decision === previewFilter);
  if (!selected.length) {
    root.textContent = "Nenhum ativo nesta categoria.";
    return;
  }
  for (const item of selected) {
    const card = document.createElement("div");
    card.className = "row";
    const name = document.createElement("strong");
    name.textContent = item.symbol+
      (item.historical_side ? " · "+item.historical_side : "");
    const detail = document.createElement("span");
    detail.className = "muted";
    detail.textContent = (labels[item.decision] || "Sem classificação")+
      " · BTC relativo: "+item.btc_relative_percent+" p.p.";
    card.append(name,detail);
    root.append(card);
  }
}

async function preview() {
  if (!snapshot) return;
  if (edited) {
    status("Salve as alterações antes de pesquisar com o novo perfil.",true);
    return;
  }
  $("preview").disabled = true;
  location.hash="avaliacao-historica";
  $("preview-details").textContent = "Lendo o histórico REAL já armazenado na VPS…";
  $("preview-rows").replaceChildren();
  $("preview-funnel").replaceChildren();
  previewFunnel = null;
  try {
    const result = await getJson("/api/research-preview");
    if (result.status==="more_closed_candles_required") {
      $("preview-details").textContent =
        "A configuração exige pelo menos "+result.needed_candles+
        " candles completos. Este histórico tem "+result.available_candles+
        ". Nenhum sinal foi fabricado.";
    } else if (result.status==="historical_data_not_available") {
      $("preview-details").textContent =
        "Ainda não há histórico armazenado para esta pesquisa.";
    } else {
      $("preview-details").textContent =
        "Histórico público Bybit: "+result.symbols+" ativos × "+
        result.closed_bars_per_symbol+" velas de 1 hora. "+
        result.raw_hypotheses+" hipóteses técnicas, "+
        result.candidate_count+" também alinhadas ao BTC. "+
        "Pesquisa histórica; NÃO são entradas PAPER nem sinais WS.";
      const funnel = result.decision_funnel;
      if (funnel && funnel.schema_version === "d509-rest-research-funnel-v1" &&
          funnel.member_count === result.symbols &&
          Array.isArray(funnel.decisions) &&
          funnel.decisions.length === result.symbols) {
        previewFunnel = funnel;
        const counts = funnel.reason_counts;
        const root = $("preview-funnel");
        decisionMetric(root, "Sem hipótese técnica", counts.no_technical_hypothesis);
        decisionMetric(root, "Excluídos pelo BTC", counts.btc_relative_not_aligned);
        decisionMetric(root, "Candidatos históricos", counts.historical_candidate);
        decisionMetric(root, "Ativos analisados", funnel.member_count);
        showHistoricalDecisions();
      } else {
        $("preview-rows").textContent =
          "Sem detalhamento individual para este arquivo histórico.";
      }
    }
  } catch(error) {
    $("preview-details").textContent="Pesquisa indisponível: "+error.message;
  } finally {
    $("preview").disabled = false;
  }
}
async function compareHistoricalStrategies() {
  const button=$("compare-history"), summary=$("compare-status"), root=$("compare-results");
  if (!snapshot) return;
  root.replaceChildren();
  button.disabled=true;
  try {
    const periods=["fast","mid","trend"].map(k=>integer("r-ma_"+k,120,2));
    if (!(periods[0]<periods[1] && periods[1]<periods[2])) {
      throw new Error("Os períodos das EMAs devem ser crescentes.");
    }
    summary.textContent="Lendo os arquivos locais e comparando as mesmas decisões horárias…";
    const retro=$("compare-retro").checked;
    const horizon=integer("compare-horizon",12,1);
    const resolution=$("compare-resolution").value;
    if (!["1h","5m"].includes(resolution)) throw new Error("Resolução inválida.");
    const d=await getJson("/api/strategy-comparison?fast="+periods[0]+
      "&mid="+periods[1]+"&trend="+periods[2]+(retro?"&retro=1":"")+"&horizon="+horizon+"&resolution="+resolution);
    if (d.status==="retrospective_warmup_not_available") {
      summary.textContent="Histórico complementar ainda não disponível. Use o histórico original ou solicite a coleta complementar.";
      return;
    }
    if (d.status==="intrahour_supplement_not_available") {
      summary.textContent="Histórico de 5 minutos ainda não coletado. Escolha 1 hora ou solicite a coleta complementar.";
      return;
    }
    if (retro!==d.retrospective_warmup_requested) {
      throw new Error("A origem do histórico não corresponde à seleção.");
    }
    if (d.schema_version!=="d512-archived-rest-strategy-comparison-v1" ||
        d.orders_sent!==false || d.financial_backtest_approved!==false ||
        d.out_of_sample_results_validated!==false || d.exchange_fills_verified!==false ||
        d.intrabar_path_verified!==false || d.funding_settlement_verified!==false) {
      throw new Error("Resposta histórica não validada.");
    }
    const replay=d.exit_replay;
    if (!replay || replay.schema_version!=="d517-observed-ohlc-exit-scenarios-v1" ||
        replay.horizon_hours!==horizon || replay.interval!==resolution || replay.orders_sent!==false ||
        replay.financial_backtest_approved!==false || replay.intrabar_path_verified!==false ||
        replay.funding_settlement_verified!==false || replay.liquidation_verified!==false) {
      throw new Error("Cenários de saídas indisponíveis ou inválidos.");
    }
    summary.textContent=d.archive_count+" arquivos horários · "+d.paired_decision_hours+
      " decisões com observação da hora seguinte · "+d.common_eligible_symbol_hours+
      " ativos-hora elegíveis em todas as estratégias comparadas. Aquecimento: "+
      d.maximum_contiguous_hours_observed+" / "+d.required_warmup_hours+
      " velas; "+d.excluded_warmup_or_conflict_symbol_hours+" ativos-hora excluídos por dados insuficientes ou conflitantes. "+
      "Notional de referência: "+d.reference_notional_quote+" USDT; custo assumido por ciclo: "+
      d.assumed_roundtrip_cost_quote+" USDT. Sem funding confirmado."+
      (retro?" Aquecimento RETROSPECTIVO (recuperado depois): "+
        d.retrospective_warmup_symbol_hours+" ativos-hora usaram velas extras; "+
        d.retrospective_warmup_rejected_series+" séries rejeitadas. Não é prova prospectiva.":"");
    if (!d.common_eligible_symbol_hours) {
      root.textContent="Ainda não existem dados compatíveis suficientes para uma comparação. Nenhum resultado foi inventado.";
      return;
    }
    const labels={breakout:"Rompimento com filtros",ema_cross:"Cruzamento EMA "+d.ema_periods.join("/"),
      indicator_combo:"Combinação de indicadores salva",reference_long:"Referência LONG dos ativos elegíveis"};
    const modes=["breakout","ema_cross",...(d.results.indicator_combo?["indicator_combo"]:[]),"reference_long"];
    for (const k of modes) {
      const r=d.results[k], card=document.createElement("article");
      card.className="position-card";
      const title=document.createElement("strong");
      title.textContent=labels[k];
      const metrics=document.createElement("div");
      metrics.className="decision-steps";
      const show=v=>v===null?"Sem dados":Number(v).toLocaleString("pt-BR",{maximumFractionDigits:6});
      decisionMetric(metrics,"Hipóteses",r.candidates);
      decisionMetric(metrics,"Observações futuras disponíveis",r.scored_marks);
      decisionMetric(metrics,"Positivas / negativas após custos",r.positive_marks+" / "+r.negative_marks);
      decisionMetric(metrics,"Marca média antes de funding (bps)",show(r.average_mark_before_funding_bps));
      const note=document.createElement("p");
      note.className="muted";
      note.textContent="Soma condicional de marcas: "+show(r.conditional_mark_before_funding_quote)+
        " USDT (não é carteira). Sem observação futura: "+r.missing_future_marks+
        ". Toques stop: "+r.stop_range_touches+"; alvos: "+r.target_range_touches.join(" / ")+
        "; stop e alvo na mesma vela: "+r.stop_and_target_same_bar+
        ". Não inferir execução nem sequência das parciais.";
      card.append(title,metrics,note);
      const exits=replay.results[k];
      const exitTitle=document.createElement("strong");
      exitTitle.textContent="Cenários de stop e parciais · "+horizon+"h · "+resolution;
      const coverage=document.createElement("p");
      coverage.className="muted";
      coverage.textContent=exits.complete_path_count+" trajetórias completas / "+
        exits.candidate_count+" hipóteses; "+exits.missing_path_count+" sem cobertura completa. "+
        exits.ordering_sensitive_count+" resultados dependem da ordem dos extremos.";
      const cards=document.createElement("div");
      cards.className="decision-steps";
      for(const [key,label] of [["adverse_first","Extremo adverso primeiro"],["favorable_first","Extremo favorável primeiro"]]){
        const e=exits[key], section=document.createElement("div");
        section.className="position-card";
        const h=document.createElement("strong");
        h.textContent=label;
        const metrics=document.createElement("div");
        metrics.className="decision-steps";
        decisionMetric(metrics,"Soma condicional pré-funding (USDT)",show(e.conditional_before_funding_quote));
        decisionMetric(metrics,"Média por hipótese completa (bps)",show(e.average_before_funding_bps));
        decisionMetric(metrics,"Positivas / negativas",e.positive_count+" / "+e.negative_count);
        decisionMetric(metrics,"Com parcial / com stop",e.with_targets_count+" / "+e.stop_count);
        decisionMetric(metrics,"Com residual no fim",e.residual_at_horizon_count);
        decisionMetric(metrics,"Perda ≥ margem solicitada",e.loss_at_least_margin_count);
        section.append(h,metrics);
        cards.append(section);
      }
      const caution=document.createElement("p");
      caution.className="muted";
      caution.textContent="Margem de referência "+replay.requested_margin_quote+" USDT · "+
        replay.leverage_at_intent+"x. Resultados de hipóteses independentes; não são saldo, "+
        "limites garantidos de resultado, trajetória intrabar observada ou liquidação.";
      card.append(exitTitle,coverage,cards,caution);
      if (resolution==="5m") {
        const matched=replay.matched_hourly_reference?.[k];
        if (!matched || matched.complete_path_count!==exits.complete_path_count) {
          throw new Error("Comparação horária sem amostra equivalente.");
        }
        const reference=document.createElement("p");
        reference.className="muted";
        reference.textContent="Mesma amostra em 1h: "+matched.ordering_sensitive_count+
          " hipóteses sensíveis à ordem dos extremos, contra "+exits.ordering_sensitive_count+
          " em 5m. Soma pré-funding (adverso / favorável): "+
          show(matched.adverse_first.conditional_before_funding_quote)+" / "+
          show(matched.favorable_first.conditional_before_funding_quote)+" USDT.";
        card.append(reference);
      }
      root.append(card);
    }
  } catch(e) {
    summary.textContent="Comparação indisponível: "+e.message;
  } finally {
    button.disabled=false;
  }
}
let customProfiles=[], customSerial=0;
function matrixReferencePeriods(){
  const periods=["fast","mid","trend"].map(k=>integer("r-ma_"+k,120,2));
  if (!(periods[0]<periods[1]&&periods[1]<periods[2])) throw new Error("EMAs de referência devem ser crescentes.");
  return periods;
}
function decimal6(value) {
  if(!/^\d+(?:\.\d{1,6})?$/.test(value)) throw new Error("Use até seis casas decimais na combinação.");
  return value.includes(".")?value.replace(/0+$/,"").replace(/\.$/,""):value;
}
function describeLabRow(row) {
  const parts=[];
  for (const name of ["ema","sma"]) if(row[name].length) parts.push(name.toUpperCase()+" "+row[name].join("/"));
  if(row.pivot) parts.push("Pivot "+row.pivot.pivot_period+"/"+row.pivot.atr_period+"/"+row.pivot.atr_factor);
  if(row.bollinger) parts.push("BB "+row.bollinger.period+"/"+row.bollinger.deviations+" "+row.bollinger.mode);
  if(row.rsi||row.rsi_filter){
    const v=row.rsi||row.rsi_filter;
    parts.push("RSI "+v.period+" "+v.long_min+"-"+v.long_max+(row.rsi_filter?" veto":" gatilho"));
  }
  parts.push("FR "+row.relative_strength_bps+" bps");
  return parts.join(" + ");
}

let crossSelected=new Set(),crossBusy=false,crossCurrent=null;
function describeCrossRow(row){
  const a=[];
  if(row.ema.length)a.push("Médias móveis exponenciais "+row.ema.join("/"));
  if(row.sma.length)a.push("Médias móveis simples "+row.sma.join("/"));
  if(row.pivot)a.push("Pivot SuperTrend: pivô "+row.pivot.pivot_period+", ATR "+row.pivot.atr_period+", fator "+row.pivot.atr_factor);
  if(row.bollinger)a.push("Bandas de Bollinger: "+row.bollinger.period+" períodos, "+row.bollinger.deviations+" desvios, "+(row.bollinger.mode==="reentry"?"retorno à banda":"rompimento"));
  if(row.rsi_filter)a.push("RSI "+row.rsi_filter.period+", LONG "+row.rsi_filter.long_min+"–"+row.rsi_filter.long_max+" (confirmação)");
  if(row.rsi)a.push("RSI como gatilho (não aceito no benchmark anual)");
  a.push("Força relativa ao BTC "+(Number(row.relative_strength_bps)/100)+" ponto(s) percentual(is)");
  return a.join(" · ");
}
function renderCrossProfiles(){
  const root=$("cross-custom-profiles");root.replaceChildren();
  if(!customProfiles.length){root.append(tradeEl("p","muted","Nenhuma combinação personalizada adicionada."));return;}
  crossSelected=new Set([...crossSelected].filter(n=>customProfiles.some(p=>p.row.name===n)));
  for(const {row} of customProfiles){
    const label=tradeEl("label","check"),input=document.createElement("input");
    input.type="checkbox";input.checked=crossSelected.has(row.name);input.disabled=Boolean(row.rsi);
    input.addEventListener("change",()=>input.checked?crossSelected.add(row.name):crossSelected.delete(row.name));
    label.append(input,document.createTextNode(describeCrossRow(row)));root.append(label);
  }
}
function crossDecimal(id,max,min=0){
  const s=$(id).value.trim().replace(",",".");
  if(!/^\d{1,12}(?:\.\d{1,12})?$/.test(s)||!Number.isFinite(Number(s))||Number(s)<min||Number(s)>max)
    throw Error("Confira o campo "+$(id).closest("label").textContent.trim()+".");
  return s;
}
function crossFmt(value,sign=false){
  const n=Number(value);
  if(value===null||value===""||!Number.isFinite(n))return "Sem dados";
  return new Intl.NumberFormat("pt-BR",{minimumFractionDigits:2,maximumFractionDigits:4,signDisplay:sign?"exceptZero":"auto"}).format(n);
}
function crossMoney(value){const formatted=crossFmt(value,true);return formatted==="Sem dados"?formatted:formatted+" USDT";}
function crossPercentBps(value){
  const [whole,frac=""]=value.split(".");
  const tail=frac.slice(2).replace(/0+$/,"");
  return String(Number(whole)*100+Number(frac.padEnd(2,"0").slice(0,2)))+(tail?"."+tail:"");
}
function crossPreview(){
  const i=Number($("cross-invested").value.replace(",",".")),l=Number($("cross-leverage").value),b=Number($("cross-bankroll").value.replace(",","."));
  const finite=$("cross-capital-mode").value==="finite";
  $("cross-bankroll-field").hidden=!finite;
  $("cross-bankroll").disabled=!finite;
  const valid=i>0&&l>0&&(!finite||b>=i);
  $("cross-capital-preview").textContent=valid?
    "Valor nominal por entrada: "+crossFmt(i*l)+" USDT. "+(finite?
      "O cenário utiliza a banca definida para a conta Cross.":
      "Pesquisa de retorno sem limite de banca; não representa saldo de conta nem modela liquidação da carteira."):
    finite?"Informe a banca e os parâmetros da entrada.":"Informe o investimento por operação e a alavancagem.";
  $("cross-cost-fields").hidden=!$("cross-costs").checked;
  const mode=$("cross-mode").value,recovery=mode!=="normal",legacy=mode==="recovery";
  $("cross-normal-stops").hidden=recovery;
  $("cross-stop-help").hidden=recovery;
  $("cross-stops").disabled=recovery;
  $("cross-recovery-fields").hidden=!recovery;
  $("cross-recovery-multiplier").disabled=!recovery;
  $("cross-recovery-stop-field").hidden=!legacy;
  $("cross-recovery-stop").disabled=!legacy;
  $("cross-recovery-help").hidden=!recovery;
  $("cross-recovery-help").textContent=legacy?
    "Modo legado para reproduzir estudos anteriores: reforço único por novo sinal, saída no equilíbrio e stop posterior.":
    "Novo 3X: reforço único por novo sinal na mesma direção durante operação negativa. Recalcula o preço médio e as quatro parciais sobre a quantidade pós-reforço, preservando as saídas anteriores. Sem stop e sem zeragem no equilíbrio."+
    (finite?" O reforço depende da margem disponível da conta simulada.":"");
}
function crossRequest(){
  if(!snapshot?.revision)throw Error("Carregue o perfil antes de salvar a configuração independente.");
  const selected=customProfiles.filter(x=>crossSelected.has(x.row.name)).map(x=>x.row);
  if(selected.some(row=>row.rsi))throw Error("No benchmark anual, use RSI somente como confirmação.");
  const names=[...($("cross-breakout").checked?["breakout"]:[]),...($("cross-ema").checked?["ema_cross"]:[]),...selected.map(x=>x.name)];
  if(!names.length||names.length>12)throw Error("Selecione de uma a doze estratégias.");
  const targets=[1,2,3,4].map(i=>crossDecimal("cross-target-"+i,99.99,.0001));
  const portions=[1,2,3,4].map(i=>crossDecimal("cross-partial-"+i,100,.0001));
  if(targets.some((v,i)=>i>0&&Number(v)<=Number(targets[i-1]))||Math.abs(portions.reduce((s,v)=>s+Number(v),0)-100)>1e-8)
    throw Error("Os quatro alvos devem ser crescentes e as parcelas somar 100%.");
  const mode=$("cross-mode").value;
  const recovery=mode==="recovery_partials"?
    {multiplier:crossDecimal("cross-recovery-multiplier",10,1),post_stop_price_pct:null,exit_mode:"normal_partials"}:
    mode==="recovery"?{multiplier:crossDecimal("cross-recovery-multiplier",10,1),post_stop_price_pct:crossDecimal("cross-recovery-stop",99.99,.01)}:null;
  const stops=recovery?[null]:$("cross-stops").value.trim().toLowerCase().split(/\s+/).map(v=>v==="sem"?null:v.replace(",","."));
  if(!stops.length||stops.length>8||stops.some(v=>v!==null&&(!/^\d{1,2}(?:\.\d{1,2})?$/.test(v)||Number(v)<=0||Number(v)>=100))||
      new Set(stops.map(v=>v===null?null:Number(v))).size!==stops.length)throw Error("Informe de um a oito stops distintos, em porcentagem do preço, ou sem.");
  const bankroll=$("cross-capital-mode").value==="finite"?crossDecimal("cross-bankroll",1e12,.0001):null;
  const invested=crossDecimal("cross-invested",1e6,.0001);
  if(bankroll!==null&&Number(bankroll)<Number(invested))throw Error("A banca deve cobrir pelo menos uma entrada.");
  const costs=$("cross-costs").checked;
  const research={};RESEARCH_INT.forEach(k=>research[k]=integer("r-"+k,500,k==="cooldown_bars"?0:2));
  RESEARCH_DEC.forEach(k=>research[k]=numeric("r-"+k,100));
  research.experimental_paper_relaxation=$("r-experimental_paper_relaxation").checked;
  return {profile_revision:snapshot.revision,research,config:{schema:"d660-cross-benchmark-config-v1",margin_mode:"cross",days:365,
    bankroll_quote:bankroll,position:{invested_quote:invested,leverage:integer("cross-leverage",100,1),
      maintenance_bps:crossPercentBps(crossDecimal("cross-maintenance",99,.0001)),
      targets_price_pct:targets,portions_initial_pct:portions},stops_price_pct:stops,
    costs:{enabled:costs,entry_fee_bps:costs?crossDecimal("cross-entry-fee",1000):"0",exit_fee_bps:costs?crossDecimal("cross-exit-fee",1000):"0",
      entry_slippage_bps:costs?crossDecimal("cross-entry-slip",1000):"0",exit_slippage_bps:costs?crossDecimal("cross-exit-slip",1000):"0",
      funding_mode:costs?"observed_open_mark":"zero_assumption"},
    strategies:names,indicator_matrix:{schema:"d520-indicator-research-matrix-v1",ema_reference_periods:matrixReferencePeriods(),profiles:selected.map(row=>({...row,label:describeCrossRow(row).slice(0,100)}))},entry_experiments:null,...(recovery?{recovery}:{})}};
}
function renderCrossReport(d){
  if(d.schema!=="d660-benchmark-request-v1"||d.orders_sent!==false||d.profile_modified!==false||d.config.margin_mode!=="cross")
    throw Error("Resposta do benchmark inválida.");
  const status=$("cross-status"),root=$("cross-results");root.replaceChildren();
  crossCurrent=d;
  const dispatch=d.dispatch?.state;
  const dispatchMessage=({failed:"Executor interrompido por erro. Requer inspeção.",no_progress:"Executor sem avanço confirmado. Requer inspeção.",unconfirmed:"Última etapa em execução ou interrompida sem confirmação.",progress:"Processamento parcial salvo; próxima etapa automática na janela disponível.",finished:"Processamento confirmado."})[dispatch];
  $("cross-run").disabled=!d.execution_enabled||Boolean(d.run_request_sha256)||d.status!=="saved_not_executed";
  const labels={"saved_not_executed":"Configuração salva. Nenhuma simulação iniciada.",
      "execution_requested":"Execução solicitada. Aguardando a primeira janela do executor.",
      "preparation_incomplete":"Preparação dos dados ainda incompleta.","prepared":"Dados preparados. Aguardando execução.",
      "scenario_work_incomplete":"Resultados parciais: há cenários pendentes.","finished_scenarios":"Cenários processados; confira a cobertura de cada um."};
  status.textContent=(labels[d.status]||"Estado indisponível.")+" "+d.prepared+"/"+d.source_symbols+" ativos preparados; "+d.completed+"/"+d.expected+" cenários com resultado."+(dispatchMessage?" "+dispatchMessage:"");
  const cfg=d.config,summary=tradeEl("article","position-card");
  const nonbinding=cfg.capital_mode==="nonbinding_research";
  if(nonbinding!==(cfg.bankroll_quote===null))throw Error("Modelo de capital incompatível.");
  summary.append(tradeEl("strong",null,"Parâmetros congelados"),
    tradeEl("p",null,(nonbinding?"Pesquisa sem banca fixa":"Banca "+crossFmt(cfg.bankroll_quote)+" USDT")+" · investido "+crossFmt(cfg.invested_quote)+" USDT · "+cfg.leverage+"x · custos "+(cfg.costs.enabled?"incluídos":"desativados")),
    tradeEl("p",null,"Alvos sobre o preço: "+cfg.targets_price_pct.join(" / ")+"% · parcelas: "+cfg.portions_initial_pct.join(" / ")+"% da quantidade da fase."),
    tradeEl("p",null,"Stops sobre o preço: "+cfg.stops_price_pct.map(v=>v===null?"sem stop":v+"%").join(" · ")));
  if(nonbinding)summary.append(tradeEl("p","muted","Pesquisa contrafactual de P&L: sem saldo de conta e sem encerramento por banca hipotética."));
  if(cfg.recovery)summary.append(tradeEl("p",null,"3X · reforço "+cfg.recovery.multiplier+"x · "+(cfg.recovery.exit_mode==="normal_partials"?
    "parciais normais após o reforço, sem stop e sem zeragem no equilíbrio.":
    "stop após reforço "+cfg.recovery.post_stop_price_pct+"% sobre o preço do reforço · saída no zero do ciclo.")));
  summary.append(tradeEl("p","muted",d.run_request_sha256?"Solicitação de execução registrada.":d.execution_enabled?"Execução disponível após confirmação.":"Execução bloqueada até aceite funcional."));
  for(const label of Object.values(d.labels))summary.append(tradeEl("p","muted",label));
  const details=document.createElement("details");details.append(tradeEl("summary",null,"Parâmetros exatos dos indicadores e filtros"));
  const pre=tradeEl("pre",null,JSON.stringify({indicadores:d.indicator_matrix,experimentos:d.entry_experiments,filtros:d.research_profile},null,2));
  pre.style.whiteSpace="pre-wrap";pre.style.overflowWrap="anywhere";details.append(pre);summary.append(details);root.append(summary);
  for(const v of d.rows){
    const row=tradeEl("article","position-card");
    const outcome={data_end:"Fim dos dados",account_stress_liquidated:"Risco de conta: encerramento hipotético",account_balance_exhausted:"Saldo esgotado",unresolved_data_gap:"Dados insuficientes: conta interrompida"};
    if(nonbinding!==(v.capital_mode==="nonbinding_research"))throw Error("Resultado de capital incompatível.");
    row.append(tradeEl("strong",null,v.label+" · "+(v.stop_bps===null?"Sem stop":"Stop "+crossFmt(v.stop_bps/100)+"%")+" · "+(v.order==="adverse_first"?"Adverso primeiro":"Favorável primeiro")),
      tradeEl("p","muted",(outcome[v.status]||v.status)+" · "+(v.full_entry_window_processed?"Janela anual processada":"Janela anual não concluída")),
      tradeEl("p",null,v.closed+" encerradas · "+v.wins+" positivas · "+v.losses+" negativas · "+(v.flat??0)+" neutras · "+v.open+" abertas"),
      tradeEl("p",null,"Lucros de encerradas "+crossMoney(v.closed_profit_quote)+" · perdas "+crossMoney(v.closed_loss_quote)+" · resultado "+crossMoney(v.closed_net_quote)));
    if(nonbinding){
      row.append(tradeEl("p",null,"P&L líquido realizado "+crossMoney(v.realized_net_pnl_quote)+" · P&L marcado "+crossMoney(v.marked_net_pnl_quote)),
        tradeEl("p",null,"Resultado aberto (não realizado) "+crossMoney(v.unrealized_quote)+" · parcial realizada de abertas "+crossMoney(v.open_realized_net_quote)),
        tradeEl("p",null,"Alocações acumuladas "+crossMoney(v.total_allocated_entry_margin_quote)+" · retorno sobre alocações "+(v.return_marked_on_allocations_pct==null?"Sem dados":crossFmt(v.return_marked_on_allocations_pct,true)+"%")),
        tradeEl("p","muted","P&L marcado inclui posições abertas, antes dos custos de saída ainda não realizados. Não é rentabilidade de conta."));
      const risk=document.createElement("details");
      risk.append(tradeEl("summary",null,"Exposição e referência de capital"),
        tradeEl("p",null,"Exposição máxima "+crossMoney(v.max_gross_exposure_quote)+" · capital de referência observado (limite inferior) "+crossMoney(v.reference_capital_lower_bound_quote)+" · drawdown de P&L "+crossMoney(v.modeled_mark_drawdown_quote)),
        tradeEl("p","muted","Diagnóstico, não saldo recomendado nem garantia de execução. Liquidação de conta não modelada."));
      row.append(risk);
    }else{
      row.append(tradeEl("p",null,"Saldo "+crossMoney(v.wallet_quote)+" · patrimônio marcado "+crossMoney(v.equity_quote)+" · parcial realizada de abertas "+crossMoney(v.open_realized_net_quote)),
        tradeEl("p",null,"Fechamentos por stress da conta: "+(v.closed_by.account_stress_close||0)+" · drawdown modelado "+crossMoney(v.modeled_mark_drawdown_quote)),
        tradeEl("p","muted","Encerramento por stress é hipotético, não liquidação real da corretora."));
    }
    if(v.costs_enabled)row.append(tradeEl("p",null,"Taxas "+crossMoney(v.fees_quote)+" · slippage "+crossMoney(v.slippage_quote)+" · funding (débito assinado) "+crossMoney(v.funding_quote)));
    if(v.recovery_exit_mode==="normal_partials"){
      row.append(tradeEl("p",null,"Alvos antes do reforço ou sem reforço: "+v.pre_reinforcement_target_hits.join(" / ")+" · alvos após reforço: "+v.post_reinforcement_target_hits.join(" / ")),
        tradeEl("p",null,"Reforços "+v.recovery_reinforced+" · reforçadas encerradas "+v.reinforced_closed+" · resultado líquido das reforçadas encerradas "+crossMoney(v.reinforced_closed_net_quote)));
    }else{
      row.append(tradeEl("p",null,"Quatro alvos: "+v.target_hits.join(" / ")));
      if(v.recovery_enabled)row.append(tradeEl("p",null,"Reforços "+v.recovery_reinforced+" · recuperações "+v.recovery_zero+" · stops pós-reforço "+v.recovery_stopped+" · reforços recusados por capital "+(v.counts.recovery_rejected_capital||0)));
    }
    const follow=v.followup;
    if(follow?.eligible){
      const labels={not_started:"Abertas no corte; aguardam fonte posterior autorizada.",
        preparing:"Preparação da fonte posterior.",in_progress:"Continuação ainda em processamento.",
        open_after_followup:"Posições ainda abertas após a extensão.",resolved:"Ciclos encerrados na extensão.",
        unresolved:"Continuação interrompida; dados ou risco insuficientes."};
      const section=tradeEl("section","history-section");
      section.append(tradeEl("strong",null,"Continuação pós-janela anual"),
        tradeEl("p","muted",(labels[follow.status]||"Estado indisponível.")+" Sem novas entradas após o corte; resultado original preservado."));
      if(follow.latest){
        const f=follow.latest;
        section.append(tradeEl("p",null,f.closed+" encerradas · "+f.open+" abertas · "+follow.segments_completed+" extensão(ões)"),
          tradeEl("p",null,"Resultado acumulado das encerradas "+crossMoney(f.closed_net_quote)+" · "+(nonbinding?"P&L marcado "+crossMoney(f.marked_net_pnl_quote):"patrimônio "+crossMoney(f.equity_quote))),
          tradeEl("p","muted","Observado até "+new Date(f.processed_until_ms).toLocaleString("pt-BR")+" · novos ciclos: 0"));
      }
      const control=v.followup_control;
      if(control?.request){
        const state=control.request.dispatch.state;
        section.append(tradeEl("p","muted",state==="failed"||state==="no_progress"||state==="unconfirmed"?
          "Pedido interrompido. Requer revisão; não será repetido automaticamente.":"Continuação solicitada, aguardando executor."));
      }else if(control?.sources?.length){
        const label=tradeEl("label",null,"Fonte posterior registrada");
        const select=document.createElement("select");
        for(const s of control.sources)select.append(new Option("Até "+new Date(s.cutoff_ms).toLocaleDateString("pt-BR",{timeZone:"UTC"})+" UTC · "+s.source_plan_sha256.slice(0,10),s.source_plan_sha256));
        label.append(select);
        const button=tradeEl("button","secondary","Solicitar continuação");button.type="button";
        button.disabled=!d.execution_enabled;
        button.addEventListener("click",async()=>{
          if(crossBusy||!d.execution_enabled)return;
          const s=control.sources.find(x=>x.source_plan_sha256===select.value);
          if(!s||!window.confirm("Continuar somente ciclos já admitidos com esta fonte local? Nenhuma nova entrada ou ordem real."))return;
          crossBusy=true;button.disabled=true;
          try{
            const response=await getJson("/api/cross-benchmarks/"+d.id+"/request-followup",{method:"POST",headers:{"Content-Type":"application/json","X-CIA-Paper-Profile":"1"},body:JSON.stringify({
              strategy:v.strategy,stop_bps:v.stop_bps,order:v.order,original_summary_sha256:v.summary_sha256,
              parent_summary_sha256:s.parent_summary_sha256,source_plan_sha256:s.source_plan_sha256,confirmed:true})});
            renderCrossReport(response);
          }catch(e){status.textContent="Continuação não confirmada: "+e.message;}
          finally{crossBusy=false;button.disabled=!d.execution_enabled;}
        });
        section.append(label,button,tradeEl("p","muted","Fonte local registrada; cobertura será conferida no processamento. Sem novos ciclos."));
      }else if(follow.status==="not_started"||follow.status==="open_after_followup"){
        section.append(tradeEl("p","muted","Nenhuma fonte posterior elegível registrada."));
      }
      row.append(section);
    }
    root.append(row);
  }
}
async function crossList(selected){
  const response=await getJson("/api/cross-benchmarks");
  const box=$("cross-saved"),current=selected||box.value;box.replaceChildren(new Option("Selecione uma configuração",""));
  for(const d of response.drafts)box.append(new Option(d.strategies.join(" + ")+" · "+(d.bankroll_quote===null?"Sem banca fixa":d.bankroll_quote+" USDT")+" · "+d.id.slice(-8),d.id));
  if([...box.options].some(o=>o.value===current))box.value=current;
  if(box.value)renderCrossReport(await getJson("/api/cross-benchmarks/"+box.value));
  else {crossCurrent=null;$("cross-run").disabled=true;$("cross-status").textContent=response.drafts.length+" configurações salvas. Selecione para consultar.";}
}
async function crossSave(){
  if(crossBusy)return;
  crossBusy=true;$("cross-save").disabled=true;
  try{
    const body=crossRequest();
    const result=await getJson("/api/cross-benchmarks",{method:"POST",headers:{"Content-Type":"application/json","X-CIA-Paper-Profile":"1"},body:JSON.stringify(body)});
    renderCrossReport(result);await crossList(result.id);
  }catch(e){$("cross-status").textContent="Configuração não salva: "+e.message;}
  finally{crossBusy=false;$("cross-save").disabled=false;}
}
async function crossRun(){
  if(crossBusy||!crossCurrent?.execution_enabled||crossCurrent.run_request_sha256||crossCurrent.status!=="saved_not_executed")return;
  if(!window.confirm("Solicitar a execução offline desta configuração congelada? Nenhuma ordem real será enviada."))return;
  crossBusy=true;$("cross-run").disabled=true;
  try{
    const d=crossCurrent;
    const result=await getJson("/api/cross-benchmarks/"+d.id+"/request-run",{method:"POST",headers:{"Content-Type":"application/json","X-CIA-Paper-Profile":"1"},body:JSON.stringify({config_sha256:d.config_sha256,profile_revision:d.profile_revision,confirmed:true})});
    renderCrossReport(result);
  }catch(e){$("cross-status").textContent="Solicitação não confirmada: "+e.message;}
  finally{crossBusy=false;$("cross-run").disabled=!crossCurrent?.execution_enabled||Boolean(crossCurrent.run_request_sha256)||crossCurrent.status!=="saved_not_executed";}
}
function initCross(){
  renderCrossProfiles();crossPreview();
  for(const id of ["cross-bankroll","cross-invested","cross-leverage","cross-costs"])$(id).addEventListener("input",crossPreview);
  $("cross-costs").addEventListener("change",crossPreview);
  $("cross-save").addEventListener("click",crossSave);
  $("cross-mode").addEventListener("change",crossPreview);
  $("cross-capital-mode").addEventListener("change",crossPreview);
  $("cross-run").addEventListener("click",crossRun);
  const refresh=()=>crossList().catch(e=>{$("cross-status").textContent="Consulta indisponível: "+e.message;});
  $("cross-refresh").addEventListener("click",refresh);$("cross-saved").addEventListener("change",refresh);
}

function renderLab(){
  const root=$("lab-profiles"), count=$("lab-count");
  root.replaceChildren();
  count.textContent=customProfiles.length+" combinações personalizadas + 2 controles quando selecionadas. Alterações aqui não salvam o perfil.";
  for(const {row} of customProfiles){
    const card=document.createElement("article");card.className="position-card";
    const label=document.createElement("strong");label.textContent=describeLabRow(row);
    const remove=document.createElement("button");
    remove.type="button";remove.className="secondary";remove.textContent="Remover "+row.name.replace("custom_","combinação ");
    remove.addEventListener("click",()=>{customProfiles=customProfiles.filter(x=>x.row.name!==row.name);renderLab();});
    card.append(label,remove);root.append(card);
  }
  renderCrossProfiles();
}
function addLab(){
  const status=$("lab-add-status");
  try {
    if($("r-entry_mode").value!=="indicator_combo") throw new Error("Escolha indicadores personalizáveis.");
    if(customProfiles.length>=24) throw new Error("Limite de 24 combinações.");
    const c=collectCustom(), row={
      ema:c.ema.filter(x=>x.enabled).map(x=>x.period),
      sma:c.sma.filter(x=>x.enabled).map(x=>x.period),
      pivot:c.pivot_supertrend.enabled?{pivot_period:c.pivot_supertrend.pivot_period,atr_period:c.pivot_supertrend.atr_period,atr_factor:decimal6(c.pivot_supertrend.atr_factor)}:null,
      relative_strength_bps:decimal6(numeric("lab-relative",1000))
    };
    if(c.bollinger.enabled) row.bollinger={period:c.bollinger.period,deviations:decimal6(c.bollinger.deviations),mode:c.bollinger.mode};
    if(c.rsi.enabled) row[$("lab-rsi-veto").checked?"rsi_filter":"rsi"]={period:c.rsi.period,long_min:c.rsi.long_min,long_max:c.rsi.long_max};
    if($("lab-rsi-veto").checked&&!c.rsi.enabled) throw new Error("Ative o RSI para usá-lo como veto.");
    if(!row.ema.length&&!row.sma.length&&!row.pivot&&!row.bollinger&&!row.rsi) throw new Error("Ative pelo menos um indicador de gatilho; RSI somente veto precisa de outro indicador.");
    const key=JSON.stringify(row);
    if(customProfiles.some(x=>x.key===key)) throw new Error("Essa combinação já está na bateria.");
    row.name="custom_"+(++customSerial);
    row.label=describeLabRow(row).slice(0,100);
    customProfiles.push({row,key});
    $("matrix-preset").value="custom";
    renderLab();
    status.textContent="Combinação adicionada. Edite os indicadores para adicionar outra, sem salvar o perfil.";
  } catch(e) {status.textContent=e.message;}
}
let matrixPoll=null, matrixJobId=null;
function showMatrix(job, archived=false) {
  const summary=$(archived?"lab-archive-status":"matrix-status"),
    root=$(archived?"lab-archive-results":"matrix-results"),button=$("matrix-start");
  if (job.schema_version!=="d522-owner-local-research-job-v1" ||
      job.orders_sent!==false || job.profile_modified!==false) {
    throw new Error("Resposta da pesquisa inválida.");
  }
  if(archived && job.status!=="completed") throw new Error("Resultado arquivado incompleto.");
  if(!archived) button.disabled=job.status==="running";
  if (job.status==="running") {
    summary.textContent="Pesquisa em execução: "+job.strategy_count+" estratégias / "+(job.scenario_count||job.strategy_count)+" cenários. O monitor continua disponível.";
    if (matrixJobId!==job.job_id) root.replaceChildren();
    matrixJobId=job.job_id;
    if (matrixPoll===null) matrixPoll=setInterval(refreshMatrix,3000);
    return;
  }
  if (!archived && matrixPoll!==null) {clearInterval(matrixPoll);matrixPoll=null;}
  if (job.status==="idle") {
    root.replaceChildren();
    summary.textContent="Nenhuma bateria executada neste processo.";
    return;
  }
  if (job.status==="failed") {
    root.replaceChildren();
    summary.textContent="Pesquisa indisponível. "+(job.error==="research_timeout"?
      "Tempo limite atingido.":"Confira os suplementos e o perfil salvo.");
    return;
  }
  const d=job.report;
  if (job.status!=="completed" || !d || d.schema_version!=="d520-exploratory-combination-research-v1" ||
      d.orders_sent!==false || d.profile_modified!==false || d.winner_selected!==false ||
      d.out_of_sample_results_validated!==false || d.financial_backtest_approved!==false ||
      d.funding_settlement_verified!==false || d.liquidation_verified!==false ||
      !["1h","5m"].includes(d.resolution) ||
      (job.requested_resolution && job.requested_resolution!==d.resolution) ||
      !Array.isArray(d.rows) || d.rows.length!==job.strategy_count) {
    throw new Error("Relatório exploratório inválido.");
  }
  if(!archived) matrixJobId=job.job_id;
  const show=v=>v===null?"Sem dados":Number(v).toLocaleString("pt-BR",{maximumFractionDigits:6});
  const grid=Array.isArray(d.stop_grid)?d.stop_grid:[];
  const stopSummary=grid.length?"stops "+grid.map(v=>show(v.stop_bps)).join(" / ")+" bps · detalhes do primeiro stop":
    "stop "+show(d.common_exit_policy.stop_distance_bps)+" bps · perda bruta no stop "+show(d.stop_gross_loss_margin_pct)+"% da margem";
  summary.textContent=d.rows.length+" estratégias / "+(d.scenario_count||d.rows.length)+" cenários · "+d.common_covered_symbol_hours+
    " oportunidades com trajetória comum · "+d.horizon_hours+"h / "+(d.resolution==="1h"?"1h":"5min")+" · "+stopSummary+" (liquidação não avaliada) · corte "+
    new Date(d.as_of_ms).toLocaleString("pt-BR")+
    ". Perfil lido na revisão "+job.profile_revision.slice(0,12)+
    (d.status==="no_complete_common_paths"?". Sem cobertura suficiente.":"")+
    (archived?". Arquivado; nenhuma nova execução.":job.archive_status==="saved"?". Resultado salvo no histórico.":job.archive_status==="not_saved"?". Resultado NÃO salvo. Preserve esta sessão; a próxima tentativa de pesquisa tentará salvar este resultado antes de iniciar outra.":"");
  root.replaceChildren();
  for(const r of d.rows) {
    const card=document.createElement("article"),title=document.createElement("strong");
    card.className="position-card";
    title.textContent=r.label;
    const metrics=document.createElement("div");
    metrics.className="decision-steps";
    decisionMetric(metrics,"Sinais / completos",r.candidates+" / "+r.complete);
    if(r.rsi_veto){
      decisionMetric(metrics,"Sinais originais / vetados pelo RSI",r.rsi_veto.checked+" / "+r.rsi_veto.rejected);
      decisionMetric(metrics,"Trajetórias originais / vetadas pelo RSI",r.rsi_veto.covered_checked+" / "+r.rsi_veto.covered_rejected);
    }
    decisionMetric(metrics,"LONG / SHORT",r.long+" / "+r.short);
    decisionMetric(metrics,"Cobertura",r.coverage_pct===null?"Sem sinais":show(r.coverage_pct)+"%");
    decisionMetric(metrics,"Positivos / negativos",r.positive+" / "+r.negative);
    decisionMetric(metrics,"Soma adversa / favorável (USDT)",show(r.net_adverse)+" / "+show(r.net_favorable));
    decisionMetric(metrics,"Média adversa após custos (bps)",show(r.mean_adverse_bps));
    decisionMetric(metrics,"Custos estimados (USDT)",show(r.cost_adverse));
    decisionMetric(metrics,"Com alvo / stop",r.with_targets+" / "+r.stop_count);
    decisionMetric(metrics,"Stop antes de TP1 / na primeira hora",r.stop_before_tp1+" / "+r.stop_before_tp1_first_hour);
    decisionMetric(metrics,"Stop antes de TP1, alvo tocado depois",r.stop_before_tp1_then_later_tp1);
    decisionMetric(metrics,"Positivas com stop",r.positive_with_stop);
    decisionMetric(metrics,"Excursão adversa / favorável média, caminho inteiro (bps)",show(r.mean_full_path_mae_bps)+" / "+show(r.mean_full_path_mfe_bps));
    const note=document.createElement("p");
    note.className="muted";
    note.textContent=(r.descriptive_sample_screen_met?"Amostra atende filtro descritivo.":"Amostra abaixo do filtro descritivo.")+
      " Não é aprovação estatística. Casos sensíveis à ordem: "+r.ambiguous_count+
      ". Perdas pelo menos iguais à margem: "+r.loss_at_least_margin+".";
    card.append(title,metrics,note);
    if(grid.length){
      const heading=document.createElement("h3");heading.textContent="Comparação de stops (mesmos sinais e trajetórias)";card.append(heading);
      for(const variant of grid){
        const v=variant.rows.find(x=>x.name===r.name);
        if(!v||v.candidates!==r.candidates||v.complete!==r.complete) throw new Error("Cobertura inconsistente entre stops.");
        const line=document.createElement("div");line.className="decision-steps";
        decisionMetric(line,"Stop / perda bruta teórica da margem",show(variant.stop_bps)+" bps / "+show(variant.gross_loss_margin_pct)+"%");
        decisionMetric(line,"Resultado adverso / favorável (USDT)",show(v.net_adverse)+" / "+show(v.net_favorable));
        decisionMetric(line,"Stops antes de TP1 / recuperações posteriores",v.stop_before_tp1+" / "+v.stop_before_tp1_then_later_tp1);
        decisionMetric(line,"Positivas / negativas / perda ≥ margem",v.positive+" / "+v.negative+" / "+v.loss_at_least_margin);
        card.append(line);
      }
    }
    for (const x of r.entry_examples || []) {
      const item=document.createElement("p");
      item.className="muted";
      item.textContent=x.symbol+" · "+x.side+" · "+new Date(x.decision_end_ms).toLocaleString("pt-BR")+
        " · FR "+show(x.relative_strength_bps)+" bps · abertura seguinte "+x.next_open_reference_ex_post;
      card.append(item);
    }
    root.append(card);
  }
}
let archiveOffset=null, archiveRequest=0, archiveDetailRequest=0;
async function loadLabHistory(more=false){
  const serial=++archiveRequest;
  const status=$("lab-history-status"),root=$("lab-history-list");
  try{
    const offset=more?archiveOffset:0;
    if(offset===null)return;
    const d=await getJson("/api/combination-research/history?offset="+offset);
    if(serial!==archiveRequest)return;
    if(d.schema_version!=="d572-lab-history-v1" || d.orders_sent!==false ||
        d.profile_modified!==false || !Array.isArray(d.jobs) || d.offset!==offset)
      throw new Error("Histórico inválido.");
    if(!more)root.replaceChildren();
    for(const j of d.jobs){
      if(!/^[0-9a-f]{32}$/.test(j.job_id))throw new Error("Identidade de pesquisa inválida.");
      const card=document.createElement("article");card.className="position-card";
      const label=document.createElement("strong");
      label.textContent=new Date(j.as_of_ms).toLocaleString("pt-BR")+" · "+j.resolution+" · "+j.horizon_hours+"h · "+j.scenario_count+" cenários";
      const detail=document.createElement("p");detail.className="muted";
      detail.textContent=(j.archive_origin==="legacy_d569"?"Pesquisa recuperada do arquivo anterior":"Resultado persistente")+" · matriz "+j.matrix_sha256.slice(0,12);
      const btn=document.createElement("button");btn.type="button";btn.className="secondary";btn.textContent="Ver resultado";
      btn.addEventListener("click",()=>openLabArchive(j.job_id));
      card.append(label,detail,btn);root.append(card);
    }
    archiveOffset=d.next_offset;
    $("lab-history-more").hidden=archiveOffset===null;
    status.textContent=d.stored_count+" pesquisas preservadas / capacidade "+d.capacity+
      (d.unavailable_on_page?". "+d.unavailable_on_page+" arquivo(s) indisponível(is) nesta página.":"");
  }catch(e){if(serial===archiveRequest){status.textContent="Histórico indisponível: "+e.message;$("lab-history-more").hidden=true;}}
}
async function openLabArchive(id){
  const serial=++archiveDetailRequest;
  $("lab-archive").hidden=false;
  $("lab-archive-status").textContent="Consultando resultado salvo…";
  $("lab-archive-results").replaceChildren();
  $("lab-archive-matrix").textContent="";
  try{
    const d=await getJson("/api/combination-research/history/"+id);
    if(serial!==archiveDetailRequest)return;
    if(d.schema_version!=="d572-lab-result-v1" || d.orders_sent!==false ||
        d.profile_modified!==false || d.job.job_id!==id || !d.matrix ||
        d.matrix_sha256!==d.job.matrix_sha256)
      throw new Error("Arquivo inválido.");
    showMatrix(d.job,true);
    $("lab-archive-matrix").textContent=JSON.stringify(d.matrix,null,2);
  }catch(e){if(serial===archiveDetailRequest){$("lab-archive-results").replaceChildren();$("lab-archive-status").textContent="Arquivo indisponível: "+e.message;}}
}
async function refreshMatrix(){
  try {const job=await getJson("/api/combination-research");showMatrix(job);if(job.status==="completed"&&job.archive_status==="saved")loadLabHistory();}
  catch(e){
    $("matrix-status").textContent="Pesquisa indisponível: "+e.message;
    $("matrix-start").disabled=false;
    if(matrixPoll!==null){clearInterval(matrixPoll);matrixPoll=null;}
  }
}
async function startMatrix(){
  $("matrix-start").disabled=true;
  try{
    const horizon=integer("matrix-horizon",12,1);
    const request={horizon_hours:horizon,resolution:$("matrix-resolution").value};
    if($("matrix-preset").value==="custom"){
      if(!customProfiles.length) throw new Error("Adicione pelo menos uma combinação na seção Indicadores.");
      request.matrix={schema:"d520-indicator-research-matrix-v1",ema_reference_periods:matrixReferencePeriods(),
        profiles:customProfiles.map(x=>x.row)};
    } else request.preset=$("matrix-preset").value;
    if ($("matrix-grid-enabled").checked){
      const words=$("matrix-grid").value.trim().split(/\s+/);
      const stops=words.map(Number);
      if(words.length<2||words.length>8||words.some((w,i)=>!/^\d{1,4}$/.test(w)||stops[i]<1||stops[i]>1000||(i>0&&stops[i]<=stops[i-1])))
        throw new Error("Informe 2 a 8 stops inteiros de 1 a 1000 bps em ordem crescente.");
      request.stop_grid_bps=stops;
    } else if ($("matrix-stop").value.trim()) request.stop_bps=integer("matrix-stop",1000,1);
    const response=await fetch("/api/combination-research",{
      method:"POST",headers:{"Content-Type":"application/json","X-CIA-Paper-Profile":"1"},
      body:JSON.stringify(request)
    });
    if(response.status===409){await refreshMatrix();return;}
    if(response.status!==202)throw new Error("Solicitação não aceita.");
    showMatrix(await response.json());
  }catch(e){
    $("matrix-status").textContent="Pesquisa indisponível: "+e.message;
    $("matrix-start").disabled=false;
  }
}
document.addEventListener("DOMContentLoaded",()=>{
  initWorkspace();
  $("save").addEventListener("click",save);
  $("preview").addEventListener("click",preview);
  $("compare-history").addEventListener("click",compareHistoricalStrategies);
  const updateGrid=()=>{const on=$("matrix-grid-enabled").checked;$("matrix-grid").disabled=!on;$("matrix-stop").disabled=on;};
  $("matrix-grid-enabled").addEventListener("change",updateGrid);updateGrid();
  $("matrix-start").addEventListener("click",startMatrix);
  $("lab-add").addEventListener("click",addLab);
  initCross();
  const exitInputs=["p-runner_floor_percent",...Array.from({length:8},(_,i)=>["p-partial"+(i+1),"p-basis"+(i+1)]).flat()];
  for(const id of exitInputs){
    $(id).addEventListener("input",refreshExitAllocation);
    $(id).addEventListener("change",refreshExitAllocation);
  }
  $("p-target-count").addEventListener("change",refreshExitCount);
  for(const id of ["p-stop_roi","p-leverage"]) $(id).addEventListener("input",refreshStopNote);
  $("p-trailing-enabled").addEventListener("change",refreshTrailingFields);
  $("p-budget-enabled").addEventListener("change",refreshBudget);
  for(const k of [...BUDGET_FIELDS,"cross_maintenance_bps"]) $("p-budget-"+k).addEventListener("input",refreshBudget);
  $("finance-refresh").addEventListener("click",loadFinance);
  $("cross-wallet-refresh").addEventListener("click",loadCrossWallet);
  for(const id of ["trade-refresh","trade-history-refresh","trade-finance-refresh"])$(id).addEventListener("click",()=>loadTradeDashboard());
  for(const id of ["trade-symbol","trade-outcome","trade-side","trade-period"])$(id).addEventListener(id==="trade-symbol"?"input":"change",()=>{tradePage=0;renderTradeHistory();});
  $("trade-prev").addEventListener("click",()=>{tradePage--;renderTradeHistory();});
  $("trade-next").addEventListener("click",()=>{tradePage++;renderTradeHistory();});
  refreshExitCount();refreshTrailingFields();refreshBudget();refreshStopNote();
  $("matrix-refresh").addEventListener("click",refreshMatrix);
  $("lab-history-refresh").addEventListener("click",()=>loadLabHistory());
  $("lab-history-more").addEventListener("click",()=>loadLabHistory(true));
  refreshMatrix();
  loadLabHistory();
  $("history-next").addEventListener("click",loadMoreHistory);
  $("paper-session-refresh").addEventListener("click",loadPaperSession);
  $("jump-entry-control").addEventListener("click",()=>{
    const title=$("entry-control-title");
    title.focus({preventScroll:true});
    title.scrollIntoView({block:"start",behavior:"instant"});
  });
  $("entry-control-refresh").addEventListener("click",loadEntryControl);
  $("entry-control-change").addEventListener("click",changeEntryControl);
  $("entry-control-confirm").addEventListener("change",()=>renderEntryControl(entryControl));
  for(const id of ["cost-maker","cost-taker","cost-entry-kind","cost-exit-kind","cost-entry-slip","cost-exit-slip","cost-reserve-taker","cost-maintenance"]){
    $(id).addEventListener("input",refreshCostScenario);
    $(id).addEventListener("change",refreshCostScenario);
  }
  $("cost-scenario-close").addEventListener("click",()=>{costScenario=null;$("cost-scenario").hidden=true;$("cost-scenario-result").textContent="";$("cost-risk-result").textContent="";});
  $("decision-refresh").addEventListener("click",loadDecisionFunnel);
  document.querySelectorAll("[data-decision-filter]").forEach(node => {
    node.addEventListener("click", () => {
      previewFilter = node.dataset.decisionFilter;
      showHistoricalDecisions();
    });
  });
  $("r-entry_mode").addEventListener("change",refreshCustom);
  $("custom-indicators").addEventListener("input",refreshCustom);
  $("custom-indicators").addEventListener("change",refreshCustom);
  document.querySelectorAll("input,select").forEach(node=>{
    if (["annual-","matrix-","lab-","cost-","finance-","entry-control-","trade-","cross-"].some(prefix=>node.id.startsWith(prefix))) return;
    node.addEventListener("input",()=>{edited=true;});
    node.addEventListener("change",()=>{edited=true;});
  });
  load();
  loadPaperSession();
  loadEntryControl();
  loadDecisionFunnel();
  setInterval(loadPaperSession,15000);
  setInterval(loadEntryControl,30000);
  setInterval(loadDecisionFunnel,60000);
  setInterval(maybeLoadTradeDashboard,15000);
  document.addEventListener("visibilitychange",maybeLoadTradeDashboard);
  // Heavy historical research is explicitly requested, never auto-replayed.
});
})();
