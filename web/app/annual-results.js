/* D552/D553: owner-local annual report viewer. Read only, no profile changes. */
(() => {
  "use strict";
  const $ = id => document.getElementById("annual-" + id);
  const integer = new Intl.NumberFormat("pt-BR");
  const decimal = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 4});
  const count = n => integer.format(n);
  const money = n => n === null ? "Indisponível" : decimal.format(Number(n)) + " USDT";
  const range = a => !a || a.some(v => v === null) ? "Indisponível" : money(a[0]) + " a " + money(a[1]);
  const text = (tag, value, cls) => {
    const el = document.createElement(tag);
    el.textContent = value;
    if (cls) el.className = cls;
    return el;
  };
  const opts = (node, items) => {
    node.replaceChildren(...items.map(item => {
      const el = text("option", item.label);
      el.value = String(item.id);
      return el;
    }));
    node.disabled = !items.length;
  };
  const horizon = h => count(h / 24) + " dias";
  const labels = {positive: "Positivo nas duas referências", negative: "Negativo nas duas referências",
    mixed: "Misto ou zero", unavailable: "Funding/amostra insuficiente"};
  const shortSign = {positive: "Positivo", negative: "Negativo", mixed: "Misto/zero",
    mixed_or_zero: "Misto/zero", unavailable: "Indisponível"};
  let model = null, sequence = 0;
  function clear(message) {
    model = null;
    ["horizon", "strategy", "exit"].forEach(id => opts($(id), []));
    $("rows").replaceChildren();
    $("metrics").replaceChildren();
    $("metrics").hidden = true;
    $("horizon-summary").replaceChildren();
    $("overview").hidden = true;
    $("overview").open = false;
    $("entry-overview").hidden = true;
    $("entry-overview").open = false;
    $("entry-summary").replaceChildren();
    $("pairs").hidden = true;
    $("pairs").open = false;
    $("pair-result").replaceChildren();
    opts($("pair-a"), []); opts($("pair-b"), []);
    $("status").textContent = message;
  }
  function metric(name, value) {
    const el = document.createElement("div");
    el.className = "decision-metric";
    el.append(text("strong", count(value)), text("span", name));
    return el;
  }
  function showOverview(d) {
    const comparison = d.resolution === "comparison";
    const items = d.horizons_hours.map(h => {
      const el = document.createElement("div");
      el.className = "position-card";
      el.append(text("strong", horizon(h)));
      if (comparison) {
        const coverage = d.coverage_by_horizon[String(h)];
        el.append(text("span", "Horas-ativo com trajetória coberta: 1h " +
          count(coverage.hourly) + " · 5m " + count(coverage.five_minute), "muted"));
        for (const [key, value] of Object.entries(d.conditional_sign_transitions_by_horizon[String(h)])) {
          const [a, b] = key.split("_to_");
          el.append(text("span", shortSign[a] + " → " + shortSign[b] + ": " + count(value), "muted"));
        }
      } else {
        const counts = d.sign_counts_by_horizon[String(h)];
        el.append(text("span", Object.entries(counts).map(([key, value]) =>
          shortSign[key] + ": " + count(value)).join(" · "), "muted"));
      }
      return el;
    });
    $("horizon-summary").replaceChildren(...items);
    $("overview").hidden = false;
  }
  function comparisonCard(row, title) {
    const card = document.createElement("article");
    card.className = "position-card";
    card.append(text("strong", title),
      text("span", "Sinais candidatos: " + count(row.candidate_count), "muted"),
      text("span", "As amostras são descritas separadamente; contagens iguais não comprovam trajetórias idênticas.", "muted"));
    for (const [key, label] of [["hourly", "1 hora"], ["five_minute", "5 minutos"]]) {
      const v = row[key];
      const block = document.createElement("div");
      block.className = "decision-metric";
      block.append(text("span", label + " · " + shortSign[v.conditional_sign]),
        text("p", range(v.conditional_net_range_quote), "mono"),
        text("span", "Média líquida condicional por trajetória: " +
          range(v.conditional_mean_per_complete_path_quote)),
        text("span", "Trajetórias completas: " + count(v.complete_trade_paths) +
          " · ausentes: " + count(v.missing_trade_paths)),
        text("span", "Meses com limite inferior positivo: " +
          count(v.monthly_entry_cohorts.positive_lower_bound_months) + " de " +
          count(v.monthly_entry_cohorts.entry_months_with_complete_paths)));
      const detail = document.createElement("details");
      detail.append(text("summary", "Ver realizado, residual bruto, funding e risco — " + label));
      for (const order of ["adverse_first", "favorable_first"]) {
        const o = v.orders[order], group = document.createElement("div");
        group.style.marginTop = "10px";
        group.append(text("strong", order === "adverse_first" ? "Ordem adversa primeiro" : "Ordem favorável primeiro"),
          text("p", "Realizado antes do funding: " + money(o.realized_pre_funding_quote), "muted"),
          text("p", "Residual bruto antes do funding e do custo de saída: " +
            money(o.unrealized_gross_pre_funding_quote) + " · abertos: " + count(o.open_at_horizon), "muted"),
          text("p", "Funding observado: " + range(o.funding_cost_range_quote) +
            " · casadas: " + count(o.funding_matched_paths) +
            " de " + count(v.complete_trade_paths), "muted"));
        for (const bps of ["50", "100", "150"]) {
          const s = o.stress[bps];
          group.append(text("p", "Manutenção hipotética " + decimal.format(Number(bps)/100) +
            "%: " + count(s.possible_breaches) + " possíveis violações de " + count(s.evaluated) +
            " avaliadas · " + count(s.unavailable) + " indisponíveis", "muted"));
        }
        detail.append(group);
      }
      block.append(detail);
      card.append(block);
    }
    return card;
  }
  function showEntryOverview() {
    const h = $("horizon").value, e = $("exit").value;
    const comparison = model.resolution === "comparison";
    $("entry-summary").replaceChildren(...model.strategies.map(s => {
      const rows = model.rows.filter(r => r.strategy === s.id &&
        (h === "*" || r.horizon_hours === Number(h)) && (e === "*" || r.exit_variant === e));
      const card = document.createElement("div");
      card.className = "position-card";
      card.append(text("strong", s.label));
      for (const key of (comparison ? ["hourly", "five_minute"] : [null])) {
        const v = rows.map(r => key ? r[key].conditional_sign : r.sign);
        const n = sign => v.filter(x => sign === "mixed" ?
          (x === "mixed" || x === "mixed_or_zero") : x === sign).length;
        card.append(text("span", (key === "hourly" ? "1h · " : key === "five_minute" ? "5m · " : "") +
          "Positivos: " + count(n("positive")) + " · Negativos: " + count(n("negative")) +
          " · Mistos/zero: " + count(n("mixed")) + " · Indisponíveis: " +
          count(n("unavailable")) + " de " + count(v.length), "muted"));
      }
      return card;
    }));
    $("entry-overview").hidden = false;
  }
  function showPair() {
    const root = $("pair-result");
    root.replaceChildren();
    const available = model && model.resolution !== "comparison" &&
      Array.isArray(model.paired_exit_comparisons);
    $("pairs").hidden = !available;
    if (!available) return;
    const strategy = $("strategy").value, h = $("horizon").value;
    const a = $("pair-a").value, b = $("pair-b").value;
    if (strategy === "*" || h === "*") {
      root.textContent = "Selecione uma entrada e um horizonte específicos para comparar.";
      return;
    }
    if (a === b) {
      root.textContent = "Escolha duas saídas diferentes.";
      return;
    }
    const matches = model.paired_exit_comparisons.filter(p => p.strategy === strategy &&
      p.horizon_hours === Number(h) && p.stop_bps === model.stop_bps &&
      ((p.left_exit === a && p.right_exit === b) || (p.left_exit === b && p.right_exit === a)));
    if (matches.length !== 1) {
      root.textContent = "Comparação indisponível ou incompatível.";
      return;
    }
    const p = matches[0];
    if (p.status !== "full_match_conditional_comparison" || !Array.isArray(p.left_minus_right_quote)) {
      root.textContent = "Funding pareado insuficiente. Diferença indisponível.";
      return;
    }
    // Negate decimal strings without floating-point arithmetic.
    const neg = x => x.startsWith("-") ? x.slice(1) : "-" + x;
    const bounds = p.left_exit === a ? p.left_minus_right_quote :
      [neg(p.left_minus_right_quote[1]), neg(p.left_minus_right_quote[0])];
    const card = document.createElement("div");
    card.className = "position-card";
    card.append(text("strong", "Diferença líquida condicional A − B"),
      text("span", range(bounds), "mono"),
      text("span", "Trajetórias completas: " + count(p.complete_trade_paths), "muted"),
      text("span", "Diferença condicional no mesmo relatório. Não comprova liquidação, independência ou lucro futuro.", "muted"));
    root.append(card);
  }
  function show() {
    if (!model) return;
    showEntryOverview();
    showPair();
    const all = $("horizon").value === "*";
    const rows = model.rows.filter(r => (all || r.horizon_hours === Number($("horizon").value)) &&
      ($("strategy").value === "*" || r.strategy === $("strategy").value) && ($("exit").value === "*" || r.exit_variant === $("exit").value));
    const names = new Map(model.exit_variants.map(v => [v.id, v.label]));
    const strategies = new Map(model.strategies.map(v => [v.id, v.label]));
    const comparison = model.resolution === "comparison";
    const items = rows.map(row => {
      const label = (all ? horizon(row.horizon_hours) + " · " : "") +
        ($("strategy").value === "*" ? (strategies.get(row.strategy) || row.strategy) + " · " : "") +
        (names.get(row.exit_variant) || row.exit_variant);
      if (comparison) return comparisonCard(row, label);
      const card = document.createElement("article");
      card.className = "position-card";
      const title = text("strong", label);
      card.append(title, text("span", labels[row.sign], "muted"),
        text("span", range(row.conditional_net_range_quote), "mono"),
        text("span", "Líquido condicional agregado · não é saldo de carteira", "muted"),
        text("span", "Média condicional por trajetória completa: " +
          range(row.conditional_mean_per_complete_path_quote), "muted"),
        text("span", "Trajetórias completas: " + count(row.complete_trade_paths) +
          " de " + count(row.candidate_count) + " · sem cobertura: " + count(row.missing_trade_paths)),
        text("span", "Meses com limite inferior positivo: " +
          count(row.monthly_entry_cohorts.positive_lower_bound_months) + " de " +
          count(row.monthly_entry_cohorts.entry_months_with_complete_paths), "muted"));
      const detail = document.createElement("details");
      detail.append(text("summary", "Ver realizado, residual, funding e risco"));
      for (const order of ["adverse_first", "favorable_first"]) {
        const v = row.orders[order];
        const lines = document.createElement("div");
        lines.style.marginTop = "10px";
        lines.append(text("strong", order === "adverse_first" ? "Ordem adversa primeiro" : "Ordem favorável primeiro"),
          text("p", "Realizado antes do funding: " + money(v.pre_funding_realized_after_cost_quote), "muted"),
          text("p", "Residual marcado, após custo de saída estimado e antes do funding: " +
            money(v.pre_funding_open_after_assumed_exit_cost_quote) +
            " · posições ainda abertas: " + count(v.open_at_horizon), "muted"),
          text("p", "Funding observado: " + range(v.observed_funding_cost_interval_quote) +
            " · trajetórias casadas: " + count(v.funding_matched_paths) +
            " · indisponíveis: " + count(v.funding_unavailable_paths), "muted"));
        for (const bps of ["50", "100", "150"]) {
          const s = v.stress[bps];
          lines.append(text("p", "Manutenção hipotética " + decimal.format(Number(bps) / 100) +
            "%: " + count(s.possible_breaches) + " possíveis violações de " + count(s.evaluated) +
            " avaliadas · " + count(s.unavailable) + " indisponíveis", "muted"));
        }
        detail.append(lines);
      }
      card.append(detail);
      return card;
    });
    $("rows").replaceChildren(...items);
    $("status").textContent = count(rows.length) + " cenários exibidos de " +
      count(model.scenario_count) + (comparison ?
        " · comparação descritiva 1h × 5m, sem efeito pareado." :
        " · relatório anual de desenvolvimento " + model.resolution + ".");
  }
  function valid(d, resolution) {
    const comparison = resolution === "comparison";
    return d && d.resolution === resolution &&
      (comparison ? d.schema_version === "d553-annual-comparison-view-v1" &&
        d.status === "annual_comparison_available" &&
        d.same_hourly_inputs_and_configuration === true &&
        d.same_observed_funding_inputs === true &&
        d.paired_effect_estimated === false &&
        d.path_membership_independently_verified === false &&
        d.coverage_by_horizon && d.conditional_sign_transitions_by_horizon :
        d.schema_version === "d552-annual-results-v1" &&
        d.status === "annual_report_available" && d.sign_counts_by_horizon) &&
      d.partition === "development" && d.scenario_count === 240 &&
      d.profile_modified === false && d.orders_sent === false &&
      d.portfolio_simulated === false && d.winner_selected === false &&
      d.out_of_sample_results_validated === false &&
      d.liquidation_verified === false && d.public_gets === 0 &&
      Array.isArray(d.rows) && d.rows.length === 240 &&
      Array.isArray(d.strategies) && d.strategies.length === 8 &&
      Array.isArray(d.exit_variants) && d.exit_variants.length === 6 &&
      Array.isArray(d.horizons_hours) && d.horizons_hours.length === 5;
  }
  async function refresh() {
    const seq = ++sequence, resolution = $("resolution").value;
    clear("Lendo relatório privado existente…");
    $("refresh").disabled = true;
    try {
      const response = await fetch("/api/annual-research/" + resolution, {
        method: "GET", cache: "no-store", credentials: "same-origin"
      });
      const d = await response.json();
      if (seq !== sequence) return;
      if (!response.ok || !valid(d, resolution)) {
        clear(d.status === "annual_report_reader_disabled" ?
          "Leitura anual não habilitada neste laboratório." :
          resolution === "comparison" ?
            "Comparação indisponível: são necessários os dois relatórios anuais compatíveis." :
            "Relatório indisponível ou incompatível. Nenhum resultado inventado.");
        return;
      }
      model = d;
      opts($("horizon"), [...d.horizons_hours.map(h => ({id: h, label: horizon(h)})),
        {id: "*", label: "Todos os horizontes"}]);
      opts($("strategy"), [...d.strategies, {id: "*", label: "Todas as estratégias"}]);
      opts($("exit"), [{id: "*", label: "Todas as saídas"}, ...d.exit_variants]);
      opts($("pair-a"), d.exit_variants);
      opts($("pair-b"), d.exit_variants);
      $("pair-b").selectedIndex = 1;
      if (resolution === "comparison") {
        const total = (key, sign) => d.rows.filter(r => r[key].conditional_sign === sign).length;
        $("metrics").replaceChildren(metric("1h · positivos", total("hourly", "positive")),
          metric("5m · positivos", total("five_minute", "positive")),
          metric("1h · indisponíveis", total("hourly", "unavailable")),
          metric("5m · indisponíveis", total("five_minute", "unavailable")));
      } else {
        $("metrics").replaceChildren(metric("Positivos", d.sign_counts.positive),
          metric("Negativos", d.sign_counts.negative), metric("Mistos ou zero", d.sign_counts.mixed),
          metric("Indisponíveis", d.sign_counts.unavailable));
      }
      $("metrics").hidden = false;
      showOverview(d);
      show();
    } catch (_) {
      if (seq === sequence) clear("Não foi possível consultar o relatório anual.");
    } finally {
      if (seq === sequence) $("refresh").disabled = false;
    }
  }
  document.addEventListener("DOMContentLoaded", () => {
    if (!$("refresh")) return;
    $("refresh").addEventListener("click", refresh);
    $("resolution").addEventListener("change", () => {
      sequence++;
      clear("Consulte o relatório da resolução escolhida.");
      $("refresh").disabled = false;
    });
    ["horizon", "strategy", "exit"].forEach(id => $(id).addEventListener("change", show));
    ["pair-a", "pair-b"].forEach(id => $(id).addEventListener("change", showPair));
  });
})();
