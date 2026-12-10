# Próxima jornada quantitativa — qualidade de entrada, custo e gestão de risco

## Estado e escopo (10/12/2026 UTC)

Preparação original da pesquisa. Atualização de 09/12 21h37 BRT: o PO respondeu "prossiga" após o plano, interpretado como retomada de pesquisa offline, sem alteração do perfil PAPER. D653 é a primeira entrega, com contrato e matriz em docs/J3_ENTRY_QUALITY_D653.md e #809 comentário7571067645; execução piloto e integral devem ser distinguidas. O fluxo funcional D650/D651 de entrada, gestão e encerramento e funding incremental já tem evidência real. Entrega automática privada de avisos e sessão móvel ainda têm gates externos. Respeitar a decisão PO de 07/12 em AGENTS.md: novas grades/otimizações somente após a retomada da pesquisa. Nenhuma seleção de estratégia, ordem real, alteração de alavancagem, stop, margem, perfil, publicação ou custo autorizado.

## Evidência observacional nova: diário de 263 operações encerradas

D649/D651, revisão 7aab906ae1bd12e0ece48d3b1a0c63b9530f44cb83cd508ca5163b286902ffad, 263 fechadas, zero abertas, 262 funding reconciliadas. Readbacks RO exit0: custo/duração command SHA256 33d2026d595884b5a52215f93b054405dd5f48399ea10a2e23b9a5cfc59b5d4b (sampled1796862817977); quantidade executada em stop command375a12ab9786c25825acbdfe52b675bee3cd76ad979a650c7461d22088c799ea. Nenhuma consulta de mercado, dados pessoais ou identidade privada publicados.

| Grupo | N | Vencedoras pré-funding | Bruto USDT | Líquido pré-funding USDT |
|---|---:|---:|---:|---:|
| Total |263|81|1,43932070|-21,90856193|
| LONG |125|37|-1,61106660|-12,65571503|
| SHORT |138|44|3,05038730|-9,25284690|
| Duração <1h |205|49|-10,76537860|-29,03723143|
| Duração [1h,4h) |44|22|8,33363130|4,48611551|
| Duração [4h,24h) |14|10|3,87106800|2,64255399|
| Stop em toda quantidade |169|0|-47,81757670|-62,76856768|
| Stop em parte da quantidade |32|19|2,55195890|-0,30378910|
| Sem quantidade executada em stop |62|62|46,70493850|41,16379485|

Duração e quantidade de stop são dimensões de **desfecho**, não informação ex-ante. Dos 169 stops em toda a quantidade, 149 fecharam em menos de uma hora, com fluxo agregado -55,81147460896. Doze perdas líquidas >=50% da margem inicial, nenhuma >=100% no diário modelado. Isso NÃO comprova ausência de liquidação intrabar, solvência ou segurança de 50x. Grupos por duração/stop são confundidos por sobrevivência, regime e seleção; não remover stop nem prolongar posições com base na associação.

### Custos e economia da entrada

Turnover observado total 25942,09180810 USDT, somando nominal de entrada e cada fill de saída; reconciliação exata de todas as linhas mostrou fee modelada=turnover×0,0006 e slippage modelado=turnover×0,0003. Custo agregado 23,347882627290; 93 vencedoras brutas →81 líquidas. 48 ativos distintos, 22 bruto positivo,13 líquido positivo; 11 datas UTC de entrada,4 bruto positivo,2 líquido positivo. Média ganho líquido0,51774478; média perda líquida0,35080159; taxa de acerto de equilíbrio descritiva40,38950610% mantendo o payoff observado, vs 81/263=30,80%. Não é meta prescrita nem estimativa prospectiva.

| Custo combinado simétrico por lado (bps) | Net pré-funding USDT, fills fixos | Vencedoras |
|---:|---:|---:|
|0|1,43932070|93|
|0,5|0,14221611|93|
|1|-1,15488848|93|
|2|-3,74909766|93|
|3|-6,34330684|92|
|5,5|-12,82882979|86|
|6|-14,12593438|86|
|8,5|-20,61145734|81|
|9|-21,90856193|81|

Ponto de equilíbrio0,55482060 bps por lado (0,005548206%); SHORT2,23140398bps, LONG negativo mesmo sem custos. Valores não representam taxas atuais da corretora, execução maker, custo efetivo de conta ou settlement. Funding global pós-custo indisponível enquanto a nova encerrada não estiver coberta. Sensibilidade não modifica preços, fills, sizing, risco, comportamento de execução ou seleção; não é backtest contrafactual da estratégia.

### Método reproduzível, sem motor novo

GET loopback /api/paper-trades e /api/paper-session?limit=10, revisão idêntica, inventário estável, flags orders_sent=false. /api/paper-finance só como verificação de cobertura com banca hipotética, sem salvar. Usar Decimal; para cada CLOSED verificar gross-fee-slippage=net, remaining=0, turnover=initial_units×entry_price+sum(exit_fill.units×exit_fill.price), e que as taxas/coeficientes realmente são os acima; se divergirem, recusar a premissa e reportar as taxas por posição. Agrupar duração por closed_at_ms-opened_at_ms nos intervalos semiabertos; classificar stop_filled_units=0, entre0 e initial_units, ou igual initial_units. Para cada custo bps calcular gross-turnover×bps/10000. Verificar totais exatos contra closed_net_before_funding_quote. Não preencher funding faltante, não tratar dias de entrada como curva de equity, não misturar abertas. Manter código/dados privados e registrar digest da revisão e dos comandos, sem payload bruto no GitHub.

## Evidência anterior a preservar

- D547 5m anual development:18/240 positivas; mesmas 240 identidades D544 1h,7 positivas/25 mistas/208 negativas. Nenhuma baseline positiva. Resultados marcados de residual não são realizados. #809/7483603503.
- D549 reservas cronológicas 18+18d:192 cenários concluídos; 3/96 identidades positivas nas duas reservas e 1/96 também positiva em desenvolvimento. Amostras pequenas, stress elevado, não aprovação OOS/carteira. #809/7483870001, #4/7483869060. Ambas reservas já lidas; não reutilizar como confirmação independente de novas hipóteses.
- D601:84+84 células de entradas combinadas em 1h/5m, 329d development, zero positivas nas duas ordenações sob custos modelados. #809/7484288577. Não repetir grade. Nenhuma estratégia vencedora autorizada.
- D558 atual halted/no_progress: trade5245706/5245798, mark5584323/5587323, lacunas92/3000. Separar cobertura canônica, waiver específico dos replays anteriores e nova exigência de dados. Não repetir GET de lacuna conhecida, preencher OHLC, reduzir denominador ou abrir reserva.

## Proposta de próxima entrega integrada (a iniciar quando elegível)

Objetivo: explicar se a qualidade econômica do sinal ANTES de entrar permite reduzir operações de baixa expectativa sem deslocar prejuízo para risco maior. Reusar motor de pesquisa existente D529/D547/D542/D601 e arquivos privados; nenhuma esteira paralela. Preflight de dados/capacidade é separado do replay.

1. **Coorte causal e comparador.** Inventariar os arquivos de desenvolvimento e as features efetivamente disponíveis antes de cada decisão. D449 mantém candidatos/FR/volume em memória; D448 sidecar congela mark, stop, targets e política de saída, não contém por si só todos os indicadores da admissão. Não rotular uma entrada retrospectivamente usando duração/fills/indicadores futuros ou presumir perfil histórico atual. Usar evidência de versão, escopo, fechamento, recebimento e política quando disponível; declarar ausência/abstenção em vez de inventar valores. Comparador reproduzível no mesmo conjunto elegível, com política congelada e timing causal.
2. **Hipóteses de qualidade econômica**, sem valores definitivos hardcoded: (a) movimento favorável potencial normalizado por custo, volatilidade e stop, estimado exclusivamente com candles encerrados anteriores; (b) combinação configurável de tendência SMA/EMA, compressão BB, volume, força relativa BTC/regime e veto RSI/Pivot já implementados; (c) assimetria LONG/SHORT por regime, sem eliminar direção com base na amostra observada; (d) controle explícito de frequência/exposição e melhoria marginal vs benchmark. Selecionar e versionar a matriz completa antes de rodar; parâmetros continuam configuráveis. Não afirmar previsibilidade de movimentos extraordinários.
3. **Avaliar entrada e saída conjuntamente** em duas ordenações intrabar; manter stop/proteção em todas candidatas, comparar parciais e residual já suportados sob mesmos custos, horizonte, dados, tamanho e política. Marcar resultados abertos, funding e possível violação de margem com origem; não contabilizar alvo posterior ao stop como fill. Não escolher stop mais largo porque perdas rápidas dominam a amostra.
4. **Economia, risco e portfólio.** Métricas de retorno líquido após custos e funding coberto, média/mediana, payoff, PF, drawdown de carteira, exposição simultânea, correlação, concentração e possíveis brechas de manutenção sob hipóteses explícitas. Incorporar mark/tiers quando evidência permitir, não inventar liquidação verificada. Controlar sobreposição de caminhos, comparar regime e estabilidade temporal. Sensibilidade fixa aos custos não substitui simulação de execução.
5. **Validação independente.** Congelar versão, hipóteses, critérios de cobertura, benchmark e orçamento antes da próxima amostra. Usar desenvolvimento para descoberta; walk-forward e amostra futura não observada para confirmar, com separação temporal/embargo adequado ao horizonte e warmup. D549 consumida fica apenas referência histórica. Se base insuficiente, reportar inconclusivo, não eleger vencedor. Resultado negativo também é entrega. Não declarar rentabilidade se risco, custos, estabilidade ou independência falharem.

Critério de conclusão da próxima entrega: comparadores rastreáveis e reprodutíveis, contagens e lacunas explícitas, resultados em ambas ordenações, custos/funding/risco e robustez por período, nenhum look-ahead, todos achados inclusive negativos registrados no #809. A seleção de configuração, Testnet e live são decisões separadas do PO. Codex preferencial se executor disponível; nenhuma disponibilidade presumida. Usar jobs curtos ou executor de pesquisa existente, sem concorrer com supervisão PAPER; não iniciar serviço administrativo residente atravessando ticks.
