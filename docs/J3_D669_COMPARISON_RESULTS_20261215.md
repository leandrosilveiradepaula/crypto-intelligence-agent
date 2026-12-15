# D669 — comparação completa sem reforço e com 3X, 15/12/2026

## Entrega e escopo

Jornada J3, execução #877, achados #809, pacote agrupado PR #885. D669 concluída e reconciliada: **12/12 cenários**, sendo seis líquidos já preservados e seis brutos agora completos. A sessão retomou somente os cinco brutos que faltavam; não refez D666 nem cenários D669 terminados. Nenhuma estratégia promovida, ordem real, publicação ou alteração de perfil PAPER.

Janela 25/11/2025–25/11/2026 UTC, fim exclusivo; 49 ativos não BTC mais contexto BTC. Referência de pesquisa: 1 USDT de alocação inicial, 50x, quatro parciais de 25% sobre a posição inicial nos movimentos favoráveis de preço de 1,5/3/5/10%, sem stop estratégico ou encerramento compulsório no fim dos dados. Capital não vinculante: não representa uma conta financiada nem prova de sobrevivência Cross. D669 remove apenas o reforço; D666 mantém o reforço único 3X descrito em [J3_D666_RESULTS_20261214.md](J3_D666_RESULTS_20261214.md).

Bruto zera taxas, slippage e funding. Líquido usa os custos do contrato de pesquisa: 5,5 bps por fill, 3 bps de slippage e funding observado conforme o modelo, não tarifa pessoal ou settlement externo certificado. O relatório líquido e suas ressalvas continuam em [J3_D669_NET_RESULTS_20261215.md](J3_D669_NET_RESULTS_20261215.md).

## Comparação final

**PnL marcado em USDT = realizado global + não realizado das posições abertas.** Não inclui custos de saídas futuras. Cada linha representa as duas hipóteses intrabar, adverse_first e favorable_first; métricas agregadas coincidiram em cada família/modalidade, mas não são amostras independentes. Não somar famílias ou hipóteses como uma carteira executável.

| Família | Sem 3X bruto | Sem 3X líquido | Com 3X bruto | Com 3X líquido |
|---|---:|---:|---:|---:|
| Rompimento | -204.140407330381 | -640.239902382463 | -5877.150559505506 | -10679.037635862881 |
| SMA 20/50 + Pivot + Bollinger + FR/RSI | -696.391135287160 | -1196.100906100420 | -181.846746519232 | -348.564298420577 |
| Squeeze | 92.768867103570 | 87.882491267392 | -202.637713481306 | -200.808581946921 |

Retirar o reforço melhorou rompimento e Squeeze neste histórico, mas piorou SMA. O efeito não é universal. Rompimento e SMA permaneceram negativos mesmo sem custos; não atribuir suas perdas somente às taxas. Squeeze sem 3X é a única combinação família/reforço com resultado líquido positivo nesta comparação, não uma estratégia aprovada fora da amostra.

### Registros e posições abertas — D669 bruto

| Família | Admitidas / encerradas / abertas | Realizado global | Não realizado | PnL só das encerradas | Drawdown marcado |
|---|---:|---:|---:|---:|---:|
| Rompimento | 408 / 359 / 49 | 913.750000000000 | -1117.890407330381 | 875.062500000000 | 10914.017667354659 |
| SMA | 377 / 335 / 42 | 846.687500000000 | -1543.078635287160 | 816.562500000000 | 11193.796296688986 |
| Squeeze | 219 / 188 / 31 | 481.625000000000 | -388.856132896430 | 458.250000000000 | 307.507314698303 |

As encerradas brutas foram positivas, mas as abertas não desaparecem da análise. No Squeeze líquido, realizado global 476.738624163822 menos perda não realizada 388.856132896430 resulta em 87.882491267392. Suas 188 encerradas positivas não são 100% de sucesso das 219 admissões. Drawdown líquido 306.814572105233 e pico de exposição 1174.564953973348 são diagnósticos do modelo, não margem recomendada ou saldo/ROI de banca.

Decomposição bruta LONG/SHORT, reconciliada com o total: rompimento -47.863264565700 / -156.277142764681; SMA -33.650445307279 / -662.740689979881; Squeeze -71.538158189003 / 164.307025292573. É descrição retrospectiva, não autorização para excluir LONG, ativos ou perdas abertas.

## O efeito dos custos foi isolado no controle sem 3X

A releitura independente comparou os registros completos por símbolo, instante de entrada e direção, recusando identidades duplicadas. Excluiu da comparação somente campos contábeis de custos/retorno líquido e taxas/slippage dos fills; preços, quantidades, instantes, alocações, parciais, direção, estado e residual permaneceram comparados. **As seis projeções de trajetória D669 bruto/líquido foram idênticas**, com hashes registrados na prova. Realizado de preço e não realizado coincidiram; a diferença entre marcado bruto e líquido foi exatamente o custo líquido total.

| Família D669 | Taxas | Slippage | Funding, débito positivo | Bruto menos líquido |
|---|---:|---:|---:|---:|
| Rompimento | 21.703000000000 | 11.838000000000 | 402.558495052082 | 436.099495052082 |
| SMA | 20.034403125000 | 10.927856250000 | 468.747511438260 | 499.709770813260 |
| Squeeze | 11.519543750000 | 6.283387500000 | -12.916555413822 | 4.886375836178 |

No Squeeze, o crédito de funding do modelo compensa parte das taxas e slippage; custo líquido 4.886375836178, não custo zero. Não extrapolar essa equivalência de trajetória para D666: ali os custos também alteraram reforços e percursos em rompimento e SMA. A anomalia de funding AKE e os limites de qualidade/settlement registrados no relatório D666 continuam preservados, não resolvidos por esta reconciliação interna.

## Evidências da execução

Runtime original limpo `8c3ad959e468cd1538c844aecb9c0a96f5059645`. CLI original `scripts.run_j3_cross_benchmark_d660`. Coordenador usa as funções de guarda do blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`, removendo das consultas de concorrência somente a própria unidade comprovada por cgroup. Os guardas, locks e janelas protegidas não foram reduzidos; nenhum serviço foi parado.

Jobs de replay, todos completed/exit0: `dd8ca24d75d943b2bffb253cc385009a` concluiu rompimento favorable; `ec3df0c561634795a66819c6f26f26df` avançou SMA; `fc3d13df29324037945dac4b029e4eb9` concluiu os dois SMA; `55ecbed8d6fc47d4976811a778227cca` concluiu Squeeze adverse; `64dfae184315487c889eb0d18e8d33b8` concluiu Squeeze favorable e confirmou 6/6 bruto. Cada fatia revalidou os hashes das duas fontes dos 49 ativos. Linhas repetidas de summaries completos são reuso pela CLI, não replay novo.

A prova pareada bruta `f8251e51e293ddeff2e9ea1bfccc3f520b00019a4fb539a116ec667eaf568fb7`, já construída anteriormente, cobre 5.130.720 barras e 79.481 sinais iguais ao comparador. Essas contagens não são operações. Contrato D669 bruto `2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e`; manifesto `f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2`.

Auditoria final `9b12dbad850d4b8abaabec53ec48ffab`, completed/exit0/output_truncated=false: seis cadeias D669 e seis comparadores D666 reconstruídos pelo loader original, 53 checkpoints por cenário D669; reconciliação Decimal80 dos registros/fills, contagens, alocações, direções, realizado/não realizado e custos brutos zero. Auditor versionado `scripts/audit_j3_d669_gross.py`, blob `e43360dc9ae535214ec0500a2de66ec5ae604c25`, SHA256 `b0f80e614d0e23566b35ba2f6a84eb571d58e9c29caa5738093f9fb71a8e2d18`. Ver [J3_D669_GROSS_AUDIT.md](J3_D669_GROSS_AUDIT.md).

Recibo bruto final `c14ccde5f0c6ea29408ff7da3e19dedce0d0b92a28a4d701715335a7c533c2f6`, schema `d669-gross-ledger-reconciled-audit-v2`: seis snapshots, pending vazio, 3.657.932 bytes e 2.008 registros entre hipóteses alternativas. Recibo líquido preservado `08e737c5c9f603d60611092952c938a2ece75d033e51cbc0a69b576bb79bab20`: seis snapshots, 3.829.888 bytes e 2.008 registros alternativos. **Total D669: 12 snapshots, 7.487.820 bytes, 4.016 registros alternativos**, não operações únicas.

Releitura independente `5bddd802bd8445968075e724a906c48e`, completed/exit0, comparou originais e snapshots dos seis pares e publicou/releu a prova de custos `4f5f527022a569cd6096279236ad94fca0d141e212470a0d843d1dda514deb54`, schema `d669-gross-net-cost-trajectory-proof-v1`. Sua saída longa foi truncada no transporte; a exportação direcionada somente leitura `73209092d1db4173a5e55bfd5cb9b23b`, completed/exit0/output_truncated=false, confirmou os hashes, seis correspondências e contagens. Os payloads canônicos completos do recibo bruto (16.585 bytes) e da prova de custos (6.186 bytes) foram descomprimidos e rehashados também fora da VPS, coincidindo exatamente com esses dois SHA256. Não houve repetição do backtest para exportá-los.

### Identidades brutas finais

| Família / hipótese | Summary SHA256 | Snapshot SHA256 |
|---|---|---|
| Rompimento adverse | c23885810620dc65fce31c8803daa2608a98a41533dd88ce6414a39d53d14c6c | c12bd9b6fa2d2dabe1c82c53981928b63b976a374c99edaa1ad1130e36d38a9e |
| Rompimento favorable | 05ca5e97778d20a63465f70e49e1a0e7693f75bb93cbbade1ffa8d3289e22b04 | 09b5160b7ef83b84b3d8e79b24c41fb821d15135202ae9224a8bfe376a48c48c |
| SMA adverse | c77176c2cadf24c09653d864ebceccdaff860d0ec31c602cce515ef334916a68 | 3b10ac1f627d5f2d53f8767ce0f055807e54649537b6400daf56efcd2ad8c359 |
| SMA favorable | 86600f79906426d0773f9151ce3635c6dc9ba96f2329af5712aa501084d8ccc6 | 474e16d0a419ae793590b187b08354723408d6843e4f3febd65008504dcf1bac |
| Squeeze adverse | a874ded3dee7fdffdffeb8cb7aaf63bc8ad3959088beb621e0b0e4b9411a0920 | 7175ec9673d7a18203584f5ed42e716d30304efc676d8f841bd0be6c340cbc9f |
| Squeeze favorable | 4c43c3dd8b08156f03d86ced383d68f0a93eb16c61dc4ba8e954de7c6afca570 | 3995c88febda28286e6ec49bd9f162fba4663520b1a7c6bf95f7ef5548179e67 |

Snapshots no workspace privado `research-d669/verified-gross-result-snapshots` e `research-d669/verified-result-snapshots`; recibos e prova no próprio `research-d669`. Gravação exclusiva, releitura e idempotência; primeiro snapshot e recibos intermediários preservados. São cópias lógicas na mesma VPS, não backup externo, proteção integral da base ou importação no painel.

## Qualidade, limites e continuidade

Auditor revisado no head `ce8ce7c87ee2f171909ea68ea09cadfd585722ed`: três unittest locais PASS, incluindo nove subcasos de corrupção e recusa de Python otimizado antes de I/O; CI Linux/Windows `49577125947` e browser `49577125825` success; revisão do coordenador `6354525445`. São validações técnicas, não novos backtests, revisão Codex ou certificação financeira. O delta documental e o SHA final de integração têm revisão/CI próprias registradas no PR #885. Não confundir CI anterior com aprovação antecipada de um head posterior.

Falhas de coordenação e tentativas deferidas estão em #877 comentário7739679618 e no estado histórico preservado; não alteraram o motor ou os resultados. Divergências antigas de logs D666/D669 permanecem documentadas, sem causa inventada. Nenhum dado da reserva D549, nova aquisição, banca fictícia, stop novo, encerramento forçado, exclusão retrospectiva, ordem real ou gasto.

A entrega funcional D663 #875 foi aceita em 12/12/2026. Leitura atual somente de metadados mostrou o painel ativo com WorkingDirectory D663, não a seleção D667 exigida pelo importador. D668 atual é vinculado aos contratos D666; D669 requer extensão revisada desse mesmo importador, preservando identidades, idempotência e ausência de dispatch, além dos gates de painel compatível, publicação/visual e capacidade. Não criar outra esteira nem alegar resultados visíveis no painel. Continuação das posições abertas exige fonte sucessora válida e escopo próprio. Não repetir estas matrizes completas para preencher essas pendências.
