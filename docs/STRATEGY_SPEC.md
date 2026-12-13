# Estratégias e gestão de vencedores

## D666 — variante 3X de continuidade de lucro

Nova variante #877: reforçar 3× a alocação inicial uma vez, só com novo sinal causal na mesma direção e ciclo negativo; sem stop ou saída compulsória no zero. Recalcular AEP com quantidade residual e fill novo; preservar PnL anterior; quatro alvos normais sobre preço médio e quantidade pós-reforço. No modo não vinculante de pesquisa, nenhuma restrição por banca fictícia, PnL acumulado e retorno por alocação explícitos, custos e funding preservados. Manter margens do ambiente operacional e reportar exposição como diagnóstico, não garantia de execução. Ver docs/J3_RECOVERY_RETURN_D666.md.

## D661 — recuperação 3X em Cross

Opção de pesquisa, não perfil operacional: sem stop inicial; regras de entrada e parciais normais antes do reforço. Novo sinal na direção original durante ciclo negativo admite uma única entrada adicional de 3× (parametrizável) o investimento inicial, se banca compartilhada sustentar. Preço médio ponderado pelo saldo, stop posterior percentual explícito no preço do reforço, take-profit no zero do ciclo (incluindo parciais anteriores, taxas/slippage/funding quando ligados), sem metas antigas. LONG/SHORT simétricos; sem prometer zero em gap e sem pressupor tick/lote histórico. Comparar normal, sem stop, 3X somente após aceite. Ver docs/J3_CROSS_RECOVERY_D661.md.

## Margem cruzada obrigatória — decisão PO (10/12/2026, 15:12 BRT)

Futuros perpétuos USDT no produto em margem CRUZADA (Cross): banca total compartilhada configurável, sem liquidação isolada por perda do valor inicialmente investido. Exemplo 1 USDT a50x = nominal50 USDT; LONG −3% do preço = −1,50 USDT bruto se sustentado pela conta, banca200→198,50. Banca inicial, alavancagem, investimento, quatro parciais, stop/no-stop, custos e indicadores explícitos; não fixar os exemplos como configuração. Contabilidade conjunta de posições simultâneas, saldo realizado, patrimônio por Mark Price, IM/MM agregadas e capital disponível, sem descontar reserva como gasto. Risco hipotético no nível da conta, MMR/tier e ordem intrabar declarados; sem alegação de cascata/fill real. D658 isolada preservada apenas como evidência histórica, não usar para escolher estratégia Cross. Prioridade #875: finalizar sistema, não executar benchmark de mercado até aceite funcional; fixtures técnicas permitidas. Não alterar perfil/posições existentes, produção, Telegram ou ordens reais. Ver docs/J3_CROSS_BENCHMARK_D660.md. A referência financeira D629 já existente no PAPER será reaproveitada na adaptação do runtime; diagnósticos isolados D622/D625 não devem ser apresentados como liquidação Cross. 

## Backtest anual de ciclo completo — correção do PO (10/12/2026, 08:56 BRT)

Substitui a metodologia D656/D657 para a escolha de stops. Um ano de oportunidades (25/11/2025 a 25/11/2026 UTC, fim exclusivo), acompanhar cada operação até desfecho natural: 4ª parcial, stop do saldo ou liquidação hipotética com término de exposição. Não impor 6/24h, 7d, 90d ou outro prazo de fechamento; dados terminados/lacunas deixam posições abertas/não resolvidas e retomáveis, não encerradas ficticiamente. Sem excluir entradas tardias para exigir duração fixa. Quatro parciais obrigatórias, parâmetros editáveis: referência já existente D533 runner_25_tp4_10 (1,5/3/5/10% de preço favorável, 25% da posição inicial em cada), não dois alvos do perfil experimental. Comparar stop4/5/6% e sem stop, mantendo demais regras; sem stop não elimina liquidação. Usar "valor investido por operação", capital alocado configurável, distinto de nominal alavancado e margem de garantia técnica; exemplo 1 USDT a50x = 50 USDT nominais antes de custos/arredondamentos, não hardcode ou nova definição de banca. Distinguir realizado/aberto, custo/funding, possíveis liquidações, acertos encerrados, exposição, duração e cobertura. Respeitar causalidade, ocupação por ativo, Mark Price e hipóteses explícitas de risco. Reusar base e módulos existentes; não alterar o sistema PAPER ativo. #872 é tarefa prioritária; #809 caderno. D656 não serve para selecionar configuração; #871 fechado sem merge, piloto anual ETHUSDT preservado só como evidência técnica. D549 preservada. Sem Telegram, ordem real, gastos ou novo backtest metodologicamente incompleto. Ver docs/J3_ANNUAL_LIFECYCLE_D658.md.

## D545 — atribuição financeira de risco de manutenção (27/11/2026 UTC)

D544 integrado/instalado 98e15e594722c472fbe99b4638e5be7934dc4239, probe e summary-annual remoto PASS sem repetir replay: 240/240 casados nas duas ordens, 7 positivos/208 negativos/25 mistos; melhor 90d w04_v15 protegido TP1 +24,7763..+32,7459, 4/9 meses positivos, 9 abertos, realizado pré-funding -41,6806. Coleta D543 exata 365d 5m ativa e automação de continuidade habilitada, baseline 1412880/5245798. D545 candidato: separa primeira possível violação na entrada/redução/barra sem redução, evidência mark-only em barra posterior de exposição constante sob hipóteses D538; atribui net condicional funding casado a stress possível/sem stress observado/stress indisponível, conserva PnL e contagens, D542 compatível com relatório legado. Não prova liquidação/tiers/calendário. CI/revisão e replay D545 real pendentes. Sem nova tarefa administrativa até agrupar melhorias; não interromper coleta nem repetir anual. Sem J1/PAPER, sizing, perfil, 50x/stops alterados, ordens/release/custo. Ver docs/J3_STRESS_ATTRIBUTION_D545.md.

## D543 — pesquisa financeira real e eficiência de coleta (26/11/2026 UTC)

D541 replay remoto real PASS 13:06–13:12 UTC, 240 cenários em SHA ba803bf2: melhor 90d w04_v15 wide protegido TP1, 289/289 funding casado adverse-first, pré +26,3211, pós condicional +24,7763..+25,4949 USDT, stress hipotético 50/100/150bps possível breach 178/214/270 (não liquidação). D539 parou no lote2 retCode10006 após 100+26 GETs; consulta offline D541 PASS: 365d trade-5m 1412880/5245798, +60720 desde início, faltam 3832918; trade-1h 436320/437149. Funding/mark-1h permanecem 88382 registros/648 janelas e 465608/465609 no plano 390d; mark-5m 0. D542 integrado aae435067143b387e7e575a2de0192812cdeace1, CI 45823587561/45823587653 SUCCESS. D543 candidato --exact-missing: clip 365/730 e consulta apenas lacunas reais, reusa SQLite D528, INSERT atômico sem alterar checkpoint antigo; max50 GETs e >=10s, sem init, não alternar com modo legado. CI pendente. Executor instalado pinado anterior; atualização controlada necessária para D542/D543 e D540. Próximo: analisar relatório salvo sem replay e retomar aquisição exata após normalização da quota. Sem J1, PAPER, perfil, sizing, ordens, release ou custo. Ver docs/J3_EXACT_HISTORY_D543.md.

## D542 — continuidade autônoma e comparação financeira (26/11/2026 UTC)

D540 integrado 3d1eb48556bff990e955183fa12a57da99633396, CI 45821875157/45821875038 SUCCESS; D541 probe remoto PASS, executor fixo ba803bf2 sem exposição D540. D539 active/running em trade-5m lote 1, funding e mark horário já armazenados. Automação real criada para checar a cada hora, até 48 verificações, iniciar uma única vez replay-annual D541 após lock livre, registrar resultado terminal sem retry/ordens; não alterar serviços. D542 candidato lê JSON financeiro existente sem reexecutar, compara saídas apenas com mesma grade e cobertura de funding integral nas duas ordens, intervalos de diferença, coortes de entrada mensais e stress, realizado/aberto e concentração quando presente. Sem seleção automática ou validação financeira. Reserva 18+18 dias intacta, insuficiente para horizontes mensais; protocolo congelado antes de qualquer leitura independente, D537/D538 ainda development-only. Atualização controlada D541 necessária para D540/D542. CI/revisão pendentes. Sem J1/PAPER/perfil, sizing, 50x alterado, release, ordens ou custo. Ver docs/J3_FINANCIAL_EVIDENCE_D542.md e issue #4.

## D540 — coleta em andamento e diagnóstico de concentração (26/11/2026 UTC)

D537/D538 integrados ba803bf2d7db6aff2d18bc2a6ac9ccffc4f28fe4, CI 45704800545/45704800474 SUCCESS, revisão 6065234732. D539 serviço transitório owner iniciado; conector confirma active/running e leitura journal. Cobertura inicial exata 365d 1h 436320/437149; 5m 1352160/5245798. Funding 88382 registros e 648/648 janelas consultadas, mark-1h 465608/465609 no plano 390d, uma lacuna; zero GET nessas duas etapas, trade-5m iniciado. D540 candidato: exposição simultânea de caminhos independentes, sobreposição por ativo, frações remanescentes e concentração de ganhos pré-funding, opt-in development, duas ordenações, sem sizing/carteira. CI/revisão pendentes. Próximo: terminar D539, executar anual 1h com funding/mark/stress e exposição, completar mark-5m para pesquisa fina; não repetir D535 sem dados novos. Sem 50x alterado, stops, J1/PAPER/perfil, ordens, release ou custo. MCP consulta status/journal, mas sem UID owner. Ver docs/J3_EXPOSURE_DIAGNOSTICS_D540.md.

## D538 — avaliação de margem de manutenção em stress (25/11/2026 UTC)

Complemento D537, mesmo pacote: --observed-funding --maintenance-stress-bps com 1..3 hipóteses explícitas. Usa mark OHLC enquanto há exposição, menor fração positiva efetivamente visitada na barra, margem inicial proporcional, custos e débitos observados retidos (sem creditar lucros/créditos). Buffer <=0 sinaliza possível violação sob hipótese, não liquidação da Bybit; PnL legado não reescrito, tiers/calendário histórico não verificados. Lacunas não viram sobrevivência. Relatório por hipótese/caminho, testes offline e CI pendentes. D536 integrado; owner VPS bloqueado, sem nova coleta. Não alterar 50x, sizing (adiado PO), stops, perfil, J1, PAPER, release, ordens ou custo. Ver docs/J3_MAINTENANCE_STRESS_D538.md.

## D537 — funding condicional sobre exposição remanescente (25/11/2026 UTC)

D536 integrado e3c7192406ae63ea6a42c8aa175b30487b9665cd, árvore 44f7320d4836ea1b54becbb3c316d646ca4adba5, CI 45685488018/45685488030 SUCCESS. Conector VPS saudável mas runuser cia-probe continua sem permissão; PO sem terminal, nenhuma coleta real nova. D537 candidato integra --observed-funding em development: trilha causal de redução por barra/ordenação, taxas observadas D536 e mark da mesma resolução, limites condicionais de custo e net no subconjunto casado, indisponibilidade explícita sem imputação, manifesto de cobertura e hashes. Não prova calendário completo, settlement, liquidação, carteira ou OOS. CI/revisão pendentes. Próximo: aquisição owner D536, completar anual 5m, integrar avaliação de manutenção/liquidação, executar pesquisa com novos dados e congelar hipóteses antes de validar. Sem 50x alterado, stop/no-stop, sizing, J1, perfil, release, ordens ou custo. Ver docs/J3_FUNDING_REPLAY_D537.md.

## D536 — dados financeiros de posições longas (25/11/2026 UTC)

D535 anual 365d/1h real PASS: 240 cenários, 276395 slots pareados, 11 positivos (2/7/30/60/90d 0/0/3/2/6). Melhor 90d w04_v15 wide protegido TP1 150bps +26,3211 USDT, 289 caminhos, 9 abertos, realizado -41,6806, não realizado bruto +68,1065, PF1,2207; TP4 10% sem proteção +0,60239375 totalmente realizado, 52/289 TP4. D535 integrado 17575948eeb1d1c8babe38e7e7b74a2eca52abcc, CI 45646814867/45646814822 SUCCESS, revisão 6060609070. Não repetir. D536 candidato: coleta pública opt-in funding e mark-1h/5m no plano D528, checkpoints privados, janelas funding saturadas subdivididas, sem calendário presumido, consulta offline de cobertura de trade candles e mark/rates; primitiva de funding condicional por exposição remanescente e limites mark, ainda não ligada ao replay. Anual 5m cobertura atual desconhecida após rate limit 10006; MCP sem UID owner e sem Codex direto. Próximo: CI/revisão D536, medir cobertura sem GET, retomar dados de trade e derivativos separadamente após quota normalizada, integrar trilha de exposição/funding e mark/liquidação com tiers históricos ou stress explícito. Sem alterações de 50x, stops, sizing, J1, perfil, PAPER, release, ordens ou custo. Validação/holdout preservados; nenhuma aprovação financeira. Ver docs/J3_DERIVATIVES_HISTORY_D536.md.

## D535 — correção do replay anual e resultado residual real (25/11/2026 UTC)

D534 integrado em 62275c93ac5ebb35c704173819e4d0fb8cbef3d9, CI 45626662806/45626662887 SUCCESS. Recibo owner anual 1h falhou antes de progresso: DataValidationError; causa determinística D529 reutilizava grid mínimo 2 de D524 e comando forneceu 150 sozinho. D535 opt-in de singleton apenas D529, regressão anual 240 cenários e estágio de erro sanitizado. Residual 90d/5m PASS 288 cenários, 52.283 slots pareados, 131/288 positivos pré-funding; w04_v15 wide protegido TP1 100bps, 168h, 75 entradas, +22,7638 USDT (60,70bps, PF1,9184), realizado -8,0172 e não realizado bruto +30,8651, 5 abertos. Não repetir D533 nem tratar marcação como lucro realizado. CI/revisão D535 e anual real pendentes. 1h 464770/465609; anual 5m rate limit 10006 em 356 GETs, páginas preservadas, cobertura atual desconhecida. Próxima ação: rodar anual 240 cenários após CI, recuperar comparação TP4 do relatório salvo, completar coleta 5m em lotes independentes após quota. 50x, sem mudança de stop inicial, sizing, J1, perfil, release, ordens ou custo; funding/liquidação/OOS pendentes. Ver docs/J3_ANNUAL_RECOVERY_D535.md, issue #4.

## D534 — horizontes de semanas e meses (25/11/2026 UTC)

PO confirmou que sete dias não é prazo obrigatório para fechar posição. D533 integrado 305aab29c990fffb0f221b9b03febad21a073b6b, CI 45625538121/45625537966 SUCCESS, revisão 6058619841, real pendente. D534 candidato: até 180 dias de observação (cap explícito), separação de realizado hipotético e saldo aberto marcado, custos incorridos versus eventual saída, conservação e contagens abertas/encerradas; prefixo de cobertura e reserva original dos 36d, não rotular histórico já visto como OOS. Horizonte longo exige base >=365d e flags explícitas; validação de meses precisa janelas inéditas maiores que 18d. Prioridade aquisição 365d/5m no plano D528 existente e expansão 730d, sem repetir 90d. CI/revisão e execução real pendentes. Mantidos 50x, stops iniciais, discussão stop/no-stop adiada, sem J1, perfil, sizing, release, ordens ou custo. Funding/liquidação não verificados; MCP sem UID owner; Codex direto indisponível. Ver docs/J3_LONG_HOLDING_D534.md.

## D533 — estudo do último 25% após D532 real (25/11/2026 UTC)

D532 integrado em d8710a58ce5b95a62ac177f162f622319278c0d7, árvore 78ee68ff1d091d0a14d62608dc6a3fac6f70c792, CI 45617888630/45617888596 SUCCESS; real 239/288 positivos, 58.163 slots 48h. SMA30/60 wide 150bps +41,8977 USDT / 168, média 49,88bps; compressão 0,4 volume 2x +20,8113 / 74, 56,25bps; EMA9/21 +52,3692 / 323, 32,43bps. PO pede residual 25% livre ou TP4 10% e possível proteção, mantém discussão stop/no-stop para depois. D533: oito entradas D532, baseline + cinco variantes (livre, TP1 proteção, TP3 proteção, TP4 10%, TP4 protegido após TP3); 100/125/150bps, 48h/168h 5m, 288 cenários, grade comum e cobertura longa obrigatória, contagens por alvo e saldo após TP3. Sem mudar stop inicial ou 50x, sem sizing. Código candidato, CI/revisão e execução real pendentes. Próximo: executar D533 development, congelar lista pequena e testar validação/holdout sem ajuste, funding/liquidação antes de aprovação financeira. Base 90d/5m completa, anual 1h parcial 464770/465609; não repetir coleta. Sem J1, perfil, release, ordens, custo. MCP sem UID owner; Codex executor direto indisponível. Ver docs/J3_RUNNER_TP4_D533.md e issue #4.

## D532 — otimização focalizada após D531 real (25/11/2026 UTC)

D531 integrado em 88686aed25fe73477ecc21a3e3abc116a24f0ffd, CI 45522079928/45522079985 SUCCESS, revisão 6051223842, árvore 5112eae8c611f3b1d59d8ee5d13c33f940362be2. D531 real PASS: 285 cenários, 51 líquidos positivos pré-funding, 58.163 slots cobertos; squeeze forte sem/com RSI 30/30 positivos. Wide sem RSI 150bps 81/182, +32,7669 USDT, 36,01bps, PF 1,4407; protected 131/182 +28,9930, 31,86bps, PF 1,6859; baseline +13,2346, trailing +12,6796. D530 90d/5m completo (1.296.000 velas), anual 1h parcial 464.770/465.609. D532 24 entradas editáveis (largura/volume, MA, BB, FR, RSI, Pivot como veto, cooldown), quatro saídas incluindo wide protegido, stops 100/125/150bps, 48h, 288 cenários focalizados; seleção explícita de nomes preserva warmup comum e evita repetir famílias anteriores. Desenvolvimento somente, depois congelar candidatos e testar validação/holdout em ordem. Código candidato, CI/revisão e execução real pendentes. Sem afirmar liquidação, funding, carteira ou OOS, sem sizing, perfil, J1, release, ordens ou custo. MCP sem UID owner; Codex executor direto indisponível. Ver docs/J3_SQUEEZE_OPTIMIZATION_D532.md e issue #4.

## D531 — saídas parciais e proteção em pesquisa (25/11/2026 UTC)

D530 integrado em dbf9d03678da8c9617c065dbfa16126dd17989d5, CI 45521088598/45521088705 SUCCESS, review 6049890764. D530 399 cenários ainda não executados; D529 real 420/420 negativos na ordenação adversa 1h. D531 acrescenta matriz JSON opt-in de saídas: perfil owner de referência e até 5 variantes de alvos/tranches/runner, proteção do preço de entrada após parcial e trailing após alvo escolhido, ambos efetivos apenas na barra seguinte e monotônicos. Não altera perfil nem comportamento padrão D517/D529. Compara as mesmas entradas e trajetórias, ambas as ordenações, custos, payoff médio e profit factor líquido pré-funding; não presume que stop no preço de entrada zere custos. Runner marcado ao fim do horizonte. Preset com 4 variantes; 19 estratégias x 3 stops x 1 horizonte x 5 saídas = 285 cenários numa triagem focalizada; grade completa opcional até 3000. Primeiro executar D530 no desenvolvimento; não repetir D529 nem consumir holdout. Coleta 5m continua bloqueada por erro não identificado, diagnóstico D530 aprovado; MCP sem UID owner. Sem ordens reais, sizing, custo, J1 ou publicação. Ver docs/J3_EXIT_RESEARCH_D531.md. Código candidato, CI/revisão e execução real pendentes.


## D530 — pesquisa de entradas e continuidade do histórico (25/11/2026 UTC)

D529 real concluído em f91de881a062c752b6e76adde922545a3645e300: 420/420 cenários adversos 1h negativos, 56987 slots elegíveis/cobertos em cada horizonte, 54d desenvolvimento, 18/18 reservados. RSI melhorou 160/231 pares e piorou 71; melhor BB reentry sem RSI -8,22 bps (250/72h, 216/372 positivas). Não repetir D529; recuperar decomposição de custos/ordenação/meses/regime do relatório privado. D528 90d 1h completo 108000/108000; anual 395280/465609 antes da retomada; retomada 365d e 90d 5m pararam J1BybitCaptureError sem causa específica, progresso posterior desconhecido. D530 adiciona hipóteses pullback/retomada e squeeze Bollinger editáveis, controles pareados sem/com RSI (19 estratégias, 399 cenários), sem alterar residente; diagnóstico sanitizado do coletor e pacing configurável. Próxima ação: revisão/CI, aquisição 90d 5m prioritária com no-retry em bloqueios e depois anual; pesquisa 5m quando coberta; 50x e sizing adiado. Não tocar holdout, J1, perfil, serviços, ordens ou custo. Ver docs/J3_ENTRY_RESEARCH_D530.md.


## D529 — pesquisa retrospectiva longa (24/11/2026)

D528 integrado em 7ae59574b1b21e6a132e083fe729df0def874f52, CI 45510118117/45510118137 SUCCESS; 38,6 GB livres na VPS via host_status; coleta real ainda pendente, MCP sem acesso owner. D529 reusa hipóteses D526 e saídas D517 em modo REST retrospectivo separado: indicadores contínuos por sequência, reset nas lacunas, RSI somente veto, 1h/5m, 24/48/72h, matriz padrão 420 cenários por partição. Partições 60/20/20 sem cruzamento de trajetórias; holdout exige parâmetros congelados e não deve ser usado para ajuste. Métricas por mês e regime, hashes e cobertura; coorte sobrevivente, não N50 histórico. Não equivaler ao reseed D526, carteira ou liquidação. Ver docs/J3_LONG_REPLAY_D529.md. Código e testes candidatos; CI e execução real pendentes. Próximo: coleta owner 90d e expansão 365d, replay desenvolvimento após aceite, 5m e universo mais amplo. Sem alteração J1, perfil, serviço, ordens ou custo.


## D528 — prioridade: base histórica de 90/365/730 dias (24/11/2026)

PO autorizou ampliação substancial da base, mantendo 50x e RSI como confirmação, sizing D527 adiado. Base de pesquisa independente do horizonte de cada trade. Primeira entrega: armazenamento privado separado da J1, coorte D451 atual congelada de 50 ativos (sobrevivência explícita, NÃO Top50 histórico), páginas opt-in 1h/5m até 1000 velas, shards de 30 dias, clipping após launch, backfill/SQLite/checkpoints existentes, leitura exata entre shards, ranking causal dentro da coorte e relatório de cobertura. 90 dias primeiro, estender para 365 (390 planejados) e 730 sem baixar novamente janelas completas. Sem alegar mercado completo/deslistados. Limites de rede/disco, sem retry automático nem publicação. Ver docs/J3_LONG_HISTORY_D528.md e issue #4. Próxima etapa: coleta owner real, adaptador D526 de replay retrospectivo de várias janelas, horizontes 24/48/72h, métricas por regime/mês e validação cronológica fora da amostra. Não falsificar D461/WS, não voltar à J1.


## Prioridade vigente — pesquisa estratégica em 50x (24/11/2026)

Decisão expressa do PO: manter 50x nesta etapa; adiar integralmente a frente de banca, margem e dimensionamento. D527 permanece no rascunho #753 (head b8a395ad4076f3eefb9731d78116ec791c508a1c) sem integrar nem publicar. D526 integrado em `b25175f88e562642830a5c1413ff6690523abca2`, CI 45486116138/45486115445 SUCCESS, RSI apenas como confirmação/veto do sinal original. A grade existente suporta 20 estratégias × 7 stops (50, 75, 100, 125, 150, 200, 250 bps) = 140 cenários, com referência 50x. Não criar outro motor ou repetir D524. Comparar controles e vetos, qualidade das entradas, stops antes TP1, recuperação posterior, MAE/MFE e resultado líquido pré-funding. Depois estudar pullback/retomada, compressão e amostras/horizontes 24/48/72h. Stops 200/250 bps são contrafactuais sem liquidação modelada, não aprovação financeira. Não alterar perfil ativo, J1, serviços ou ordens reais. D525 repinado exclusivamente ao D526, não D527; exige CI, revisão e gate explícito de publicação. Endpoint privado retorna 404 e execução owner via MCP indisponível; pesquisa real D526 ainda não executada. A próxima ação concreta é executar a bateria isolada D526 no histórico existente com os sete stops e devolver resultados, sem esperar release. Ver docs/J3_RSI_VETO_D526.md e docs/PAPER_RELEASE_D525.md.


## D526 — RSI como veto separado do gatilho (24/11/2026)

D524 revelou que o RSI integrado na transição de confluência multiplicou sinais e todos os 40 cenários com RSI avaliáveis foram negativos. Acrescentar hipótese separada de pesquisa, sem alterar perfil PAPER: RSI de Wilder somente após gatilho original e FR BTC aprovarem, podendo apenas vetar a entrada no mesmo instante. Controles pareados, 20 estratégias com rompimento e outras combinações, faixas de RSI configuráveis, contagens de sinais originais/vetados e respectivas coberturas, mesma grade de stops. Ver `docs/J3_RSI_VETO_D526.md`. Código D526 na branch `chatgpt/j3-rsi-veto-d526` (commit `a1662c5fd6ffc5fe73a50a194dfe7b8f96c0f5ea`), revisão/CI e execução real pendentes. A regra de confluência D523 permanece como hipótese distinta. Sem ordens, mudança J1, custo ou publicação; não atrasar a validação do instalador D525 por resultados desta nova hipótese.


## D524 — comparação simultânea de stops (24/11/2026)

A bateria swing D523 pode executar múltiplos stops em uma passagem de sinais e caminhos 5m, sem recalcular o motor para cada stop. Grid de 2..8 valores inteiros crescentes, editáveis; exemplos 50/75/100/125/150 bps. 18 estratégias × 5 stops = 90 cenários. CLI e painel/API privados reutilizam os dados e o perfil lido, sem gravá-lo, com a mesma cobertura e indicadores de qualidade D523. Não escolher vencedor nem alterar operação. Limites financeiros e temporais de D523 mantidos. `docs/J3_STOP_GRID_D524.md`.


## D523 — RSI do ativo e pesquisa swing (24/11/2026)

Pedido PO: RSI 14 independente da FR BTC, pesquisar melhor qualidade de entrada e stops mais largos para swing. RSI Wilder configurável (faixas LONG e espelho SHORT), opcional no motor D513, sem alterar perfis salvos. Matriz independente 18 estratégias (controles e pares RSI); stop de pesquisa independente do perfil, API/painel D522 e CLI; métricas stop antes TP1, primeira hora, toque posterior, positivos com stop e MAE/MFE de caminho integral. Detalhes e experimento em `docs/J3_SWING_RSI_D523.md`. Valores são hipóteses, não recomendação; 50x exige avaliação de liquidação e não permite pressupor que stop largo seja alcançável. Horizonte de vários dias e dados funding/mark/PIT/OOS continuam pendentes; não alterar J1, perfil ativo, serviço ou ordens reais.


## D521 — Bandas de Bollinger configuráveis (24/11/2026)

Pedido explícito PO: acrescentar Bollinger ao motor de entrada e à pesquisa de combinações D520. Campo opcional `bollinger` em IndicatorSelection, desativado por padrão/ausente em perfis legados, período 2..120 (exemplo 20), multiplicador de desvio-padrão populacional 0,1..10 (exemplo 2, até seis casas decimais). Média central SMA dos fechamentos, bandas superior/inferior = SMA ± multiplicador × desvio-padrão populacional; somente velas fechadas. Dois modos selecionáveis: rompimento (LONG acima da superior, SHORT abaixo da inferior; neutro dentro); retorno (LONG quando o fechamento anterior estava abaixo da inferior anterior e o atual retorna para dentro das bandas atuais, SHORT simétrico a partir de cima; evento de uma barra). Bandas de largura zero não geram sinal. Confluência D513 exige concordância com EMA/SMA/Pivot ativos; não altera volume/cooldown/força relativa BTC nem regras de saída. Warmup apenas quando ativo, período+2 e limite de 122. Valores não são parâmetros otimizados. Compatibilidade: JSON antigo aceito sem mudanças; rollback a código anterior após salvar campo novo requer revisão do perfil.

Matriz exploratória D520 mantém as 15 hipóteses originais e adiciona oito: Bollinger isolado com FR (rompimento/retorno), SMA 20/50 + Bollinger, SMA 20/50 + Pivot + Bollinger (fatores 2 e 2,5), EMA 9/21 + Bollinger com/sem Pivot e SMA 20/50 + Bollinger retorno. Total 23 novas hipóteses + 2 controles, comparadas na mesma amostra 5m e mesmos custos. Nenhum parâmetro em produção alterado, sem OOS, funding/liquidação validados ou ordem real.


## D520 — pesquisa de combinações por confluência (24/11/2026)

Pedido explícito do PO: o agente deve propor e executar baterias de backtests de indicadores combinados (exemplo SMA 20/50 + força relativa + Pivot SuperTrend), medir frequência e direção de entradas, exemplos e resultados após custos, em vez de limitar-se a testar um indicador isolado. Reusar D435/D512/D517/D518 e a amostra congelada; não alterar o perfil PAPER. Matriz de hipóteses editável, inicialmente 15 combinações novas e dois controles de estratégia, não parâmetros hardcoded operacionais. Todos os candidatos usam volume/cooldown e força relativa 24h contra BTC; varia-se a família/periodicidade das médias, Pivot e intensidade da força relativa. A regra D513 de confluência na transição permanece; FR é filtro na hora da transição, não um gatilho posterior. Resultado após custos nos dois cenários 5m, cobertura comum, contagem LONG/SHORT, exemplos cronológicos, média e total, positivos/negativos, stop/parciais e perda >= margem. Ordenação descritiva por resultado médio no cenário adverso, separando amostras pequenas ou incompletas (mínimo inicial 20 trajetórias e 70% de cobertura, editáveis). Não é significância estatística nem escolha de vencedor. A amostra de 24h já foi vista e só serve à exploração; futuras hipóteses devem ser congeladas e avaliadas cronologicamente fora da amostra, incluindo funding, liquidação e riscos de carteira antes de qualquer conclusão financeira. Sem ordens reais.


## D518 — granularidade de avaliação das saídas

Entrada continua em vela fechada de 1h e usa D435/D512. Para avaliação retrospectiva opcional, captar candles trade-price de 5m da Bybit, sem ranking atual retroativo, para os pares de arquivos originais nas últimas 36h. Requer 12 candles fechados e contíguos para cada hora original do caminho D517, com mesmo open, high, low e close; sem correspondência, caminho indisponível (não vira zero). Dentro de cada 5m ainda há duas ordenações condicionais, não timestamps de fills. PRE1/PRE2 e o perfil salvo mantêm os parâmetros. Comparar 1h com 5m apenas na interseção de trajetórias corroboradas para evitar viés de cobertura. Nunca presumir mark, funding, liquidação, OOS ou execução. Coleta sob opt-in owner, preservando diários e perfil; transporte horário J1 por padrão não aceita a opção 5m.


## D517 — cenários condicionais de saídas sobre OHLC observado

As hipóteses D512 permanecem causais por fechamento e não são recalculadas com candles futuros. A avaliação de cada hipótese usa uma referência hipotética de entrada na abertura da primeira vela posterior e horizonte escolhido de 1..12 horas. Exige a mesma sequência original de velas e sobreposição do último candle em cada arquivo consecutivo; não usa o suplemento retrospectivo para preços posteriores. Dois cenários: extremo adverso primeiro e extremo favorável primeiro em cada barra, sempre considerando a abertura antes dos extremos. Não são caminhos realmente observados nem limites garantidos de PnL. Stop através de gap adverso usa abertura; alvos usam nível fixado, sem melhoria por gap; percentual de cada parcial segue PRE1 (posição inicial/saldo restante) e stop elimina todo o residual. Custos PRE2 usam notional inicial e média ponderada dos preços hipotéticos de saída. Residual no fim é marcado com custo estimado de fechamento, não instrução para fechar runner. Funding/liquidação/trailing dinâmico e filtros de execução não são simulados; perdas maiores que margem solicitada são apenas sinalização condicional de risco, não evento de liquidação. Mostrar ambas as alternativas e cobertura; sem escolha otimizada, OOS ou ordem.


## D516 — complemento de aquecimento retrospectivo explicitamente rotulado

O máximo 122 velas continua configurável segundo D503/D513; janelas de 73 a 122 são divididas em duas páginas de até 72 no cliente público existente, sem ampliar o contrato do transporte J1. Para comparação histórica de médias longas, recuperar preços anteriores por REST em uma coleta de pesquisa separada, ancorada nas composições N50 congeladas (até 24 pares horários). Somente barras anteriores ao primeiro arquivo de decisão do símbolo são adicionadas, desde que o trecho inteiro já congelado coincida. Dados recuperados posteriormente são rotulados retrospectivos e têm timestamp próprio; jamais gerar snapshot D461 retrodatado ou usá-los como evento WS, decisão prospectiva ou preço futuro de saída. Símbolos sem sobreposição, com gaps ou âncora ausente ficam excluídos explicitamente. A comparação mantém o modo original como padrão; não modifica o perfil, posições ou resultado operacional. Não equivale a backtest financeiro completo.


## D513 — composição causal de EMA, SMA e Pivot SuperTrend (24/11/2026)

No modo `indicator_combo`, períodos das médias ativas devem ser crescentes dentro de cada família; períodos desligados são preservados, mas ignorados nos cálculos e no aquecimento. Com uma média ativa usa-se preço versus média; duas usam curta versus longa; três exigem ainda preço do mesmo lado da terceira. SMA usa a média dos N fechamentos; EMA usa seed SMA e atualização recursiva. Todos os indicadores/famílias ativos devem concordar na direção; uma transição do estado anterior conhecido (neutro ou oposto) para confluência LONG/SHORT gera hipótese na vela fechada, sujeita a volume, cooldown, força relativa BTC e todos os filtros de execução PAPER existentes. Não exigir cruzamentos simultâneos, nem gerar entrada por aquecimento inicial indefinido. Sem indicador ativo, nenhuma hipótese.

Pivot Point SuperTrend é implementação Python original baseada na ideia matemática pública do indicador de LonesomeTheBlue (https://www.tradingview.com/script/L0AIiLvH-Pivot-Point-Supertrend/): confirma extremos estritos com P velas à esquerda e P à direita; só atualiza o centro na vela de confirmação, com peso 2 para o centro anterior e 1 para o novo pivô; ATR de Wilder e fator configurável definem as bandas e seu trailing. Empates de extrema não contam; se ambos extremos confirmarem na mesma vela, prioriza máximo. Inicializa direção neutra até romper banda anterior. Não afirmar paridade exata com Pine/TradingView, nem usar o pivô como stop de posição automaticamente.

O D450 captura histórico REST de acordo com o máximo dos períodos ATIVOS, no limite D461 de 122 barras; mínimo 24. D435 usa o mesmo avaliador em pesquisa REST e em REST+WS causal; sem histórico suficiente abstém. D512 inclui a combinação salva lado a lado com breakout e EMA no mesmo conjunto causal, mantendo custos de referência e limites ex post. Não é backtest financeiro OOS, não prova execução, funding ou liquidação. Configuração compartilhada com o perfil futuro, sem novo ledger.


## D503 — cruzamento de médias configurável sem hardcode de períodos

A estratégia pode ser selecionada pelo usuário no perfil PAPER, sem modificar a implementação: `breakout` (compatível com o atual) ou `ema_cross`. O segundo modo recebe três períodos EMA crescentes, e.g. 10/30/60, com cruzamento somente na vela fechada mais recente e confirmação de tendência pela média longa. Volume relativo mínimo segue editável. O critério de compressão ATR/rompimento não é obrigatório no modo cruzamento; nenhum filtro financeiro de ordens/risco foi desabilitado.

As EMAs são calculadas com Decimal e seed SMA causal, sem comparação look-ahead. Para períodos superiores à janela antiga de 24h, D461 passa a consultar até EMA longa +2 velas no mesmo GET por ativo, com snapshot privado imutável e extensão explícita do nome; D462 exige evento final WS confirmado, horário, digest, universo e fonte. Sem dados suficientes ocorre abstenção, nunca backfill forjado. Perfis antigos preservam a escolha `breakout`. A interface local modifica somente sessões PAPER futuras; não altera alavancagem de posições já abertas, nem habilita ordens reais.


## D485 — pesquisa de sinais horários mais permissiva exclusivamente em PAPER (23/11/2026)

Decisão autorizada pelo Product Owner: **testar mais sinais sem esperar filtro raro**, mas **somente para PAPER**. O padrão `CompressionBreakoutConfig` permanece rigoroso (`ATR_ratio <= 1`, `volume_ratio >= 1`) quando `experimental_paper_relaxation` está ausente/`false`. Com **opt-in booleano verdadeiro** no arquivo privado D453, as faixas de pesquisa experimentais passam a aceitar `ATR_ratio <= 2` e `volume_ratio >= 0.5`. O exemplo D485 e a sessão VPS usam **1.5 e 0.7**, respectivamente. Razão ATR >1 **não é compressão comprovada**: a identificação é `experimental_paper_relaxed_breakout`. O sinal experimental não comprova expectativa de lucro.

**Invariantes mantidos**: entrada somente após vela Bybit **1h confirmada**, histórico causal/24h, rompimento e EMA2, força relativa direcional BTC, conjunto N50, identidade e validade do contrato, spread e BBO, custo líquido, idade do sinal, slippage e latência, margem/alavancagem e controles J3/J4. Nenhuma descoberta nova intra-hora; saídas PAPER acompanhadas intra-hora. Limites de risco e política de saída iguais ao padrão, sem ordem real, sem gate de liberação e sem relaxar filtro de conta. Não gerar sinal, fill ou candle falso para aumentar estatísticas.

**Evidências**: leitura de histórico REST Bybit real D480 (50x24) gerou 7 rompimentos e 5 após BTC; 2 hipóteses no perfil padrão e 5 no experimental. A leitura REST real mais recente D485 (`window_end_ms=1795438800000`, 50x24) gerou **14** hipóteses originais, **15** experimentais; **10** em cada caso após o critério BTC. Ambas são pesquisas **REST-only**, não comprovam o fechamento pelo WS, entrada PAPER ou fill na corretora. D485 foi fixada em SHA `ad889569abf42ae7085ab89b38e25f43909ae3e9`, `policy-relaxed.json` privado owner 0600 validado com risco, alavancagem e saídas idênticos ao original. **20 testes focados PASS** como `cia-probe` na VPS; CI do SHA ainda em andamento na criação da nota.

**Execução autorizada e iniciada**: `cia-d485-hourly-relaxed-paper.service` owner UID 999 com coorte WS pública, warmup REST causal, sessão única com orçamento finito **3038s** iniciada `2026-11-23T13:11:22Z`, para observar fechamento 11h de Brasília (~14:00 UTC), gravando resultados sanitizados em diretório privado isolado. A execução D483 PAPER-DEMO e timer J1 permaneceram ativos, **sem interferência entre diários**. Não classificar o serviço como operação residente permanente. Ao concluir: verificar 50 closes, ticks, candidatos depois do BTC, veto financeiro, intents, posições, saídas, e 0 ordens reais. Nenhuma oportunidade válida também é resultado legítimo. O histórico REST das 10h não deve ser reclassificado como evento WS confirmado.


## D481 — escopo fechado de operação PAPER horária + gestão intra-hora (decisão do Product Owner em 23/11/2026)

**Entradas:** identificar e classificar novas oportunidades exclusivamente após o fechamento confirmado de cada vela de **1h** da Bybit para o universo elegível dinâmico N50, usando contexto BTC, estratégia e risco. A avaliação pode consumir ticks subsequentes para verificar preço, spread, profundidade, custo, margem e registrar uma entrada PAPER elegível, mas **não recalcula nem descobre novas hipóteses intra-hora**. A análise horária deve ter um resultado visível no aplicativo: candidatos/entradas elegíveis ou **nenhuma oportunidade** com estado e critérios de abstenção; não transformar ausência de sinal em falha nem forçar operações.

**Saídas:** para posições PAPER existentes, escutar **continuamente cotações públicas por WebSocket dentro da hora**, independentemente de elas continuarem no ranking N50, e avaliar stop-loss, take-profit, múltiplas realizações parciais, trailing e runner residual, inclusive entre os fechamentos de 1h. Um gatilho local não equivale a fill ou proteção nativa Bybit: exigir cotação posterior, latência e condições simuladas de BBO, manter idempotência, posição e custos. Enquanto o serviço estiver parado/degradado, não alegar cobertura de stop.

**Prioridade de entrega:** concluir um único caminho J2 → J3 → J4 → J5 com candles reais, entradas após a hora, ordens/fills **hipotéticos** e acompanhamento intrahora no aplicativo. **Proibido expandir agora** o escopo para rastreador de novas oportunidades em 1m/5m/15m, trades, livro profundo, ML ou novo motor alternativo. Não reabrir J1 nem trocar Bybit. A meta final continua automação de entradas e saídas após gates, sem ordens reais nem publicação permanente não autorizada.


## Entradas: hipóteses, não promessas
- A: expansão depois de compressão de volatilidade, com validação de volume, liquidez e contexto.
- B: continuação de tendência após correção e retomada.
- C: força relativa frente ao Bitcoin e demais ativos.
- D: recuperação após falso rompimento como experimento posterior.

O regime de mercado deve modular elegibilidade e decisão. Dados de derivativos são candidatos a adicionar valor, não confirmação automática. Scores não podem ser tratados como probabilidades calibradas.

## Alavancagem e posições
Padrão global 50x; cada posição registra leverage_at_open e margem, e não é alterada retroativamente quando a configuração muda. Não impor número fixo de operações.

## Saídas
- INITIAL_POSITION: o percentual incide sobre quantidade inicial; soma das realizações não ultrapassa 100%.
- REMAINING_BALANCE: o percentual incide sobre o saldo de posição imediatamente anterior. Exemplo: 50%, 60% e 70% sucessivos deixam 6% da quantidade inicial.
- Runner opcional para movimentos prolongados, com trailing e invalidação baseados em regras testáveis.
- Ordem e tamanho das saídas precisam respeitar precisão e mínimos de contrato; nunca supor que uma parcial de tamanho arbitrário seja executável.

## Avaliar
PnL líquido, risco e drawdown da carteira, MAE/MFE, taxa de liquidação, sobrevivência a recuos, eficiência de captura e estabilidade fora da amostra. Não usar máximos futuros para decidir no presente; distinguir marcação de preço e preço negociado.


## Pré-trabalho J2/PRE1 — features causais com candles exclusivamente sintéticos (#66)
O módulo puro `synthetic_feature_engine.py` recebe a estrutura `ClosedCandle` já existente, porém exige **somente** `quality=synthetic_fixture`, mercado `linear_perpetual`, série de um único exchange/símbolo/intervalo, timestamps UTC contíguos alinhados e velas fechadas até `decision_at_ms - close_safety_ms`. No máximo 10.000 candles e períodos explícitos de 2 a 500; não usa rede, storage, outro ativo, cache, lookahead, alavancagem ou ordens.

Definições matemáticas configuráveis e determinísticas (Decimal com contexto interno 50 dígitos):
- **EMA(close, N):** primeiras N-1 saídas são `None`; valor inicial é SMA dos N primeiros closes; a seguir `EMA_t = EMA_(t-1) + (2/(N+1))*(close_t-EMA_(t-1))`. Não iniciar EMA artificialmente em close[0].
- **TR e ATR Wilder (N):** `TR_0=high_0-low_0`; de t>=1, `TR_t=max(high-low, abs(high-close_(t-1)), abs(low-close_(t-1)))`. `ATR_(N-1)=mean(TR_0..TR_(N-1))`; depois `ATR_t=((N-1)*ATR_(t-1)+TR_t)/N`.
- **Extremos anteriores (N):** `preceding_high_t=max(high_(t-N)..high_(t-1))` e mínimo análogo, nunca incluem a vela atual. Sem N candles anteriores, `None`.
- **Atividade de volume (N):** `quote_volume_t / mean(quote_volume_(t-N)..quote_volume_(t-1))`, sem incluir a barra atual na base. Se a média anterior for zero ou houver aquecimento insuficiente, `None` (não inventar divisão/volume).
- **Retorno simples:** `close_t/close_(t-1)-1`; primeiro retorno `None`. Volume cotado é comparável **somente dentro da mesma série e unidade**, não entre venues ou moedas. Nenhuma probabilidade, score ou regra buy/sell é produzida.

A linha de features mantém o instante do candle e propriedades de aprovação de sinal sempre `false`; a série guarda `quality=synthetic_fixture` e `approved_for_live_use=false`. Esta implementação é uma **pré-condição técnica independente**, não o início operacional ou aceite da J2. Para quaisquer dados reais, ainda serão exigidos gate J1, licença, qualidade, reconstrução point-in-time, provas quantitativas e J3. Nenhuma parametrização sugere rentabilidade.


## J4/PRE1 — Planejador puro de fatias sintéticas (issue #81)
O módulo `synthetic_partial_exits.py` formaliza **somente o tamanho relativo** das realizações. Não responde *quando* executar e não mantém estado de posições reais. Para `initial_units=100` e `REMAINING_BALANCE` com percentuais 50, 60 e 70, as saídas são 50, 30 e 14 unidades abstratas e ficam 6. Com `INITIAL_POSITION`, cada percentual da fatia incide sobre 100 independentemente do saldo corrente; percentuais podem ser misturados, mas nunca exceder o saldo disponível. Um runner configurável é piso percentual da posição **inicial**; a rotina rejeita qualquer parcial que o ultrapasse, sem ajuste ou clipping. Passos são sequenciais, determinísticos, conservam quantidade exata via Decimal e não fazem quantização de lotes.

Esta unidade não possui preços, stop, trailing, executor, exchange, multiplicador contratual, marcação de PnL, funding, taxas ou corretagem. `Decimal` limita entradas a números finitos e mantém contexto interno reproduzível, sem depender da precisão global; limitações de escala/64 passos são **de proteção do experimento**, não metas ou regras do produto. Todas as flags de execução e validação do tamanho de lote são falsas. Antes de integrar à J4 operacional será necessário definir contrato real de posição, lot size/step size, fills manuais idempotentes, proteção contra double-close, PnL e custos, interface, triggers causais e backtest com intrabar/risco. Nenhum plano percentual isolado prova ganho ou é ordem.


## J4/PRE2 — Progresso de fills manuais simulados sem execução
`synthetic_manual_exit_replay.py` recebe um plano PRE1 sintético e uma sequência **ordenada** de eventos fictícios de saída (ID, tranche 1-based, quantidade Decimal em unidades abstratas, horário UTC-ms) com instante de criação e corte `as_of_ms`. O plano preserva os alvos 50/60/70 do REMAINING (50+30+14 para 100 com runner de 6), mas o saldo **não diminui** até um evento efetivamente registrado no replay. Exemplo: preencher 30 e depois 20 unidades da tranche 1 permite avançar para a tranche 2; um evento de 10 unidades na tranche 2 preserva 40 unidades restantes, enquanto 20 da tranche 2 ainda não foram preenchidas. Passos futuros não podem saltar tranches anteriores incompletas e excessos não são aceitos.

Idempotência é limitada à mesma execução em memória: dois eventos com ID/payload exatos idênticos são contabilizados uma vez; conflito de ID é erro, nunca update silencioso. **IDs diferentes ainda podem representar a mesma execução financeira**, portanto este código NÃO é ledger confiável de operações reais. A saída representa quantidade prevista/preenchida/pendente por tranche e saldo sintético, sem preço, taxa, funding, PnL, trailing, gatilho, contrato, ordens, execução ou persistência. Isso não altera a obrigação de entradas/saídas manuais no produto nem homologa J4 operacional.


## J4/PRE3 — Posição de fixture imutável, margem variável e leverage_at_open
O contrato `synthetic_position_state.py` separa configuração global **para abertura de novas posições** (padrão 50x de pesquisa) do snapshot de cada posição. A posição fictícia recebe ID explicitamente `fixture_*`, enum LONG/SHORT, horário UTC, quantidade abstrata do `SyntheticExitPlan` PRE1, margem `Decimal` abstrata por posição e alavancagem gravada no momento de abertura. Alterar a configuração de 50x para 20x cria apenas um novo objeto de configuração; snapshots anteriores continuam em 50x. Não há quantidade fixa de posições ou meta por universo. Nenhum parâmetro confere viabilidade econômica, margem de manutenção, multiplicador, tamanho de lote executável, taxa, preço, liquidação ou exposição.

Cada `SyntheticPositionExitFill` envelopa um evento fictício PRE2 e exige exatamente o `fixture_position_id` da posição de pesquisa; eventos de posições diferentes são recusados, nunca agregados. `replay_synthetic_position` delega a conservação, deduplicação **somente in-memory**, cronologia, runner residual e overfill ao módulo PRE2, sem reescrever a matemática. Saída imutável inclui progresso por tranche, parcial efetivamente informada, quantidade restante, margem abstrata e leverage capturada, com todos os gates live/ordem/identidade/lot/rights falsos. Não se deve tratar essa camada como posição financeira, ledger de fills ou simulação de execução. Etapas futuras da J4 exigem J1/J3, fonte de preço e contrato real, persistência transacional, idempotência entre sessões e cálculo de risco/taxas verificável.


## J4/PRE4 — Viabilidade matemática dos lotes e parciais
A rotina pura `synthetic_lot_feasibility.py` recebe uma posição `fixture_*` PRE3, uma regra de lote puramente hipotética (`size_step_units`, `minimum_exit_units`, `minimum_nonzero_remaining_units` em Decimal) e, opcionalmente, eventos manuais FICTÍCIOS PRE2 já vinculados à posição. Não modifica planos, fills ou saldos, e não calcula quantidade executável nem envia ordens. A compatibilidade é calculada por múltiplos exatos, sem tolerância de ponto flutuante e sem arredondamento; uma tranche de 25 unidades não se torna válida apenas porque outra tranche de 25 completa 50 num step de 2 — cada evento parcial deve ser conferido separadamente. O residual de um plano 50/60/70 sobre inicial 100 é 6; se o mínimo hipotético restante for 7, a avaliação falha mesmo com step de 2. Fechamento total com residual zero pode satisfazer mínimos de residual apenas após evento explícito.

A regra é **fixture não homologada**: tamanho de lote, multiplicador, mín. notional, casa decimal de preço, moeda de margem e restrições dinâmicas da exchange exigirão fontes originais, temporalidade, identidade crypto-only e direitos aceitos. `arithmetically_compatible` não é `approved_for_live_use`. A J4 operacional ainda precisa de ledger durável, proteção cross-session, fills manuais reais, custo, funding, liquidação e testes J3, sem iniciar ordens automáticas.


## J3/PRE1 — Primeiro toque de barreira em OHLC SINTÉTICO: ambiguidade sem prêmio
O detector `synthetic_intrabar_barriers.py` não é motor de backtest financeiro. Recebe níveis de referência LONG/SHORT (`entry`, `stop`, `target`, e `hypothetical_liquidation` opcional), declarados antes do primeiro candle de uma **fixture sintética**. A decisão `as_of_ms` só pode enxergar velas completamente fechadas e validadas pelo mesmo contrato causal da J2. O primeiro candle com toque gera `levels_reached` em ordem de categorias fixa, **não em ordem cronológica real**. LONG considera `low <= stop/liquidation` e `high >= target`; SHORT inverte os sentidos. Quando o preço de abertura já cruza algum nível, classifica `OPEN_AT_OR_BEYOND_LEVEL` e NÃO assume o preço de fill. Quando dois ou três níveis são atingidos pela mesma faixa high/low, classifica `MULTIPLE_LEVELS_UNORDERED` independentemente de candle close ou direção. Um toque único não implica execução, lucro, liquidação financeira nem segurança da alavancagem de pesquisa 50x.

Esse método é deliberadamente conservador em *evidência*, não inventa um caminho "pior" ou "melhor". J3 posterior deverá comparar resolução mais fina, implementar regras explícitas e testáveis de caminho intrabar pessimista com fill, liquidação por mark/maintenance margin, taxas, slippage, funding, atraso e walk-forward, e sempre reconhecer limites de causalidade. Sem homologação de dados J1 e modelos de risco/contrato, `profitable_trade_verified=false` e `financial_backtest_approved=false` são invariantes.


## J3/PRE2 — Cenários de custo bruto sintético sem preço, PnL ou exchange
`synthetic_cost_scenarios.py` recebe notionals de entrada/saída em unidades **abstratas de quote** e bps hipotéticos de taxas e slippage adverso separados por perna. O custo aritmético de cada um é `notional * bps / 10000` em `Decimal` exato. Funding só é aplicado a eventos fictícios explicitamente fornecidos e conhecidos no intervalo de posse simulado, com custo assinado: LONG paga taxa positiva, SHORT recebe, e taxa negativa inverte. Exemplo de referência (unidades sintéticas): entrada 1.000, saída 800, taxas 10/20 bps e slippage 5/15 bps custam 1 + 1,6 + 0,5 + 1,2 = 4,3 unidades; um funding LONG 5 bps sobre notional 1.000 adiciona 0,5, total 4,8, enquanto o cenário SHORT subtrai 0,5, total 3,8. Isso NÃO constitui PnL de trade nem permite comparar moedas da exchange.

A função não obtém preço de execução de um toque intrabar PRE1 nem presume fills; os eventos de funding são IDs sintéticos, com deduplicação dentro da mesma chamada, e não são eventos de conta verificáveis. Um `total_signed_cost_units < 0` representa crédito hipotético líquido de funding e despesas, não uma estratégia lucrativa. O backtest financeiro J3 #4 exige dados e direitos J1, identidade e moeda reais, contract multiplier, fees maker/taker por tier, funding efetivamente liquidado, slippage por regime e profundidade, mark/liquidação e spread, gatilhos causais, margin 50x avaliada por risco e testes walk-forward/out-of-sample. Nenhum desses requisitos foi homologado por PRE2.


## J1/WU47 — Binance/Bybit como candidatas de execução manual (26/10/2026 UTC)
O Product Owner informou que tem contas na Binance e na Bybit. **Isso não é evidência de acesso a futuros, habilitação regional de API, qualidade de OHLCV, alavancagem, ou autorização para usar credenciais.** Ambas são **candidatas**, nenhuma foi selecionada. O produto mantém **execução real bloqueada** e operações exclusivamente PAPER/offline; a execução automática de entradas e saídas é requisito futuro (D77), sujeita aos gates de produção, e não está habilitada. Fonte de pesquisa não precisa coincidir com a venue de eventual execução, mas um sinal só poderá ser considerado executável após reconciliação de preço, símbolo, contrato, quote/settle, lot/step/min notional, funding, taxas, liquidez, limites de risco e disponibilidade na venue específica. Kraken price-only é pesquisa auxiliar e não certifica Binance/Bybit.
Binance USD-M já tem adaptador/fixtures offline, mas o run real anterior foi bloqueado HTTP451 (#19). Bybit linear V5 possui parser documentado de volume BASE/turnover QUOTE em USDT/USDC, porém o único run real foi restrito no primeiro GET (WU44, 0 candles). Não repetir nem contornar restrições. O relatório `scripts/j1_readiness_report.py` distingue as duas candidatas com flags `account_access_verified=false`, `live_signal_approved=false`, `manual_plan_approved=false`, `order_execution_enabled=false`. Essa enumeração não concede direitos de dados, não escolhe venue nem homologa J1 #2, #32, #36 ou #48. Custo adicional R$0; sem credenciais, dados de conta, ordens, deploy ou feed público.


## D77 — estratégia dispara entradas e saídas AUTOMÁTICAS (alvo)
Quando J1/J2/J3/J4/J6 e os gates de produção forem comprovados, uma estratégia elegível produz intenção de entrada e ordens **automáticas**, sem clique humano por trade. A mesma política controla stops, takes parciais por `INITIAL_POSITION` ou `REMAINING_BALANCE`, trailing stop, runner e fechamento, sempre a partir do saldo/fills efetivamente confirmado pela exchange. Sinais de alta pontuação não pulam avaliação de liquidez, risco, alavancagem/tier, mínimos, custos, concorrência, saúde do feed, limites de perda ou `kill-switch`. `50x` não garante margem segura nem elegibilidade por contrato. As decisões anteriores de execução manual estão substituídas como requisito FINAL; os módulos J4 sintéticos são insumos de pesquisa, não bots operacionais. Por ora `offline_paper` sem POST, `testnet` sob gate e `live` bloqueado até aprovação separada; ver `docs/AUTOMATED_EXECUTION_SPEC.md`.


## J4/AUTO1 #149 — eventos de ordens, distintos de planejamento de parciais
O módulo `synthetic_order_lifecycle.py` não produz sinais ou decisões de compra; modela eventos criados explicitamente em fixtures (`ACKNOWLEDGED`, `UNKNOWN`, `FILL`, `REJECTED`, `CANCELLED`) para preparar o controle de entradas/saídas AUTOMÁTICAS. `PaperOrderEffect.REDUCE_ONLY` exige lado oposto e teto de saldo de posição fornecido pelo teste; isto não confirma regra real da Binance/Bybit, saldo da conta ou stop instalado. PRE1 permanece fonte de percentuais, PRE2/PRE3 de quantidades de preenchimentos fictícios. Mesmo quando `status=FILLED`, `orders_sent=false`, `approved_for_live_use=false`, sem PnL/fee/funding/mark e sem aceitação J4/J6.


## J4/AUTO4 — conservation e coordenação de saídas simuladas
A execução automática requer impedir que duas realizações parciais reservem a mesma quantidade de uma posição. Para o modo PAPER, `SQLitePaperPositionJournal` compara a soma de fills e reservas ativas de todas as ordens com a quantidade inicial **confirmada por FILL** e o runner mínimo do plano; respeita cada `INITIAL_POSITION`/`REMAINING_BALANCE` da PRE1. Para 100 unidades, 50%, 60%, 70% sobre saldo remanescente produzem saídas 50/30/14 e runner 6. ACK não conta como fill; timeout UNKNOWN não libera reserva; cancelamento libera só saldo pendente. Essa contabilidade é hipótese sem execução de exchange, não protege contra encerramento inverso na Binance/Bybit real nem valida precisões, custos, funding, stops, margem ou alavancagem 50x.



## J2/PRE2 #172 — hipótese A de rompimento pós-compressão, estritamente sintética

O módulo `synthetic_entry_hypotheses.py` reutiliza `compute_synthetic_features` (J2/PRE1) e avalia a hipótese **A**, não comprovada: em uma série `ClosedCandle` com `quality=synthetic_fixture`, uma barra fechada cruza **estritamente** o máximo/mínimo das N barras anteriores, permanece do lado correspondente da EMA e possui volume cotado da própria série acima de um multiplicador configurado. Para qualificar a compressão, exige média ATR Wilder **positiva** das `compression_bars` imediatamente anteriores ao candle e compara com a média ATR positiva de `baseline_bars` **ainda anteriores**, sem sobreposição ou acesso à ATR do candle candidato. Se uma janela não está aquecida, não há sinal. `max_atr_ratio` em (0,1], `min_quote_volume_ratio` >=1 e `cooldown_bars` não negativo são parâmetros de HIPÓTESE explícitos, nunca calibrados por desempenho. O cooldown filtra candidatos de pesquisa próximos, não define carteira ou limite de posições.

Saída `SyntheticEntryResearch` / `SyntheticEntryCandidate` conserva horário de fechamento/instante mais cedo de pesquisa (fechamento + margem de segurança), símbolo, timeframe, lado LONG/SHORT, barreira anterior, EMA, médias ATR e razão de volume. **Não** gera ordem, probabilidade, edge, PnL, expectativa ou decisão operacional; `approved_for_signals=false`, `approved_for_live_use=false`, `order_capable=false`, `orders_sent=false`. Não habilitar sinais reais antes de J1 dados canônicos/licenças, validação fora da amostra e risco J3/J4. Uma observação que parece rompimento em OHLC fictício não demonstra rentabilidade real.



## J3/PRE3 — separar treino e teste sem escolher parâmetro pelo futuro

A hipótese J2/PRE2 pode futuramente ser examinada em folds walk-forward, mas `synthetic_walk_forward.py` **apenas** estabelece janelas temporais com embargo simples e teste não sobreposto. Os thresholds e testes fora da amostra continuam não validados: não retroajustar parâmetros após observar o OOS do MESMO fold; não chamar separação temporal de estratégia rentável; nenhum sinal para exchange. Gaps entre treino e teste evitam usar candle não fechado sob `close_safety_ms`; isso não resolve sobreposição de labels de trades sem horizonte explícito, nem viés de seleção/dados. J3 #4 e J2 #3 seguem abertas.


## J3/PRE5 #178 — contrato de aproximação da hipótese J2 ao OOS

`synthetic_oos_replay.py` coordena **somente pesquisa sintética**: usa a hipótese A já existente, o plano causal PRE3 e a purga/censura PRE4, sem reimplementar EMA, ATR, volume ou rompimentos. Para cada candle OOS elegível, recalcula J2 exclusivamente a partir do prefixo até seu fechamento; registra abstenção ou candidato emitido naquele candle. Só depois observa `close[i+h]` e classifica direção relativa como alinhada/contrária/estável, com identidade, índice e UTC auditáveis. O método não refaz o treinamento, não escolhe parâmetros, não impede dependência dos labels entre si e não calcula retorno, PnL, custo, slippage ou fill. Reavaliar hipótese com dados reais canônicos, composição histórica, autorização de uso e teste financeiro é obrigação futura. Não conectar esse relatório PAPER à automação de ordens de D77.

## J3/PRE7 #184 — ciclo causal com abstenção explícita

Com `close_safety_ms=1000`, a abertura da barra imediatamente posterior ocorre 1 ms após o fechamento e não é elegível para um candidato disponível 1000 ms depois. PRE7 seleciona a primeira barra posterior realmente elegível ou abstém; nunca retrodata o plano. Cenários STOP/TARGET/LIQUIDAÇÃO são hipóteses externas e alternativas, nunca escolhidas pelo fechamento futuro.

**Revisão do isolamento OOS:** o horizonte usado para examinar as barreiras não pode ultrapassar `i + horizon_bars` nem `test_end-1`. Se `close_safety_ms` deslocar a primeira barra inteira elegível para depois desse limite, o evento é recusado. Não interpretar uma observação LONG/SHORT ex-post do PRE5 como autorização para manter posição depois do fold. A entrada financeira segue hipótese explicitamente timestampada no OPEN da primeira barra elegível, nunca um preço obtido da vela anterior como fill comprovado.


## J4/AUTO7 #188 — isolamento do sinal de entrada PAPER

A emissão da hipótese J2 na barra fechada não é ordem nem evento financeiro. AUTO7 recalcula a hipótese apenas sobre histórico fechado **até a última barra passada pelo chamador**, com relógio exato (`close+safety`) e nunca escolhe parâmetros pela direção futura de PRE5. Se não houver candidato na barra atual, históricos anteriores são ignorados. A proposta de intenção PAPER exige quantidade, mark, exposição, saldo de risco, janela de observação e limites **explicitamente sintéticos**; nenhuma dessas grandezas é inferida de um resultado PRE7. Sinal estável por venue para deduplicação não valida mercado real, nem é critério de trading aprovado.


## J3/PRE15 #290 — risco condicional sobre margem solicitada, não retorno

O laboratório combina a razão de perda hipotética por cenário PRE6 com margem e alavancagem declaradas, não colateral da corretora. Para múltiplos níveis OHLC atingidos, o envelope avalia o pior e o melhor, sem selecionar o alvo ou somar alternativas como trades. Taxas e slippage adicionais são hipóteses adversas sobre a matemática PRE6, não fills. 50x magnifica a importância da validação; permanece proibido inferir probabilidade de liquidação, performance OOS ou pronto para live. Direito de dados, instrumento, mark, funding, manutenção e liquidação reais continuam pendentes.


## J3/PRE16 #293 — preço de marcação versus trade em trajetória explícita

Uma posição sintética a 50x pode atingir uma condição hipotética de manutenção mesmo quando o TRADE mostra alvo favorável: MARK governa equity e manutenção antes de qualquer indicação de alvo no mesmo tick. Replays usam timestamps explícitos e funding declarado estritamente anterior ao tick; STOP/TARGET no trade usa o preço declarado, nunca preço-limite inferido em gap. Caso a condição de liquidação hipotética ocorra, o motor retorna sem fill/PnL realizado. Nenhum desses sinais é equação de liquidação da Binance/Bybit nem demonstra edge; J3 financeira real depende de mark, tiers, fees, funding e preço executável verificados, dados J1 autorizados e validação OOS.


## J3/PRE17 #295 — exposição e concentração não equivalem a proteção

Em duas posições fictícias de 200 unidades quote, uma LONG e outra SHORT no mesmo ativo, exposição líquida assinada pode ser zero, mas exposição bruta continua 400. A perda de margem hipotética de um bucket a 50x não pode ser neutralizada pela equity positiva do outro quando o modelo está explicitamente em modo isolado. Coestresse é só observação de movimentos MARK desfavoráveis simultâneos, não coeficiente de correlação, cobertura de hedge nem evidência de desempenho OOS. A simulação interrompe o conjunto no primeiro gatilho terminal, retendo estados simultâneos sem inventar PnL agregado ou futuro após encerramento.


## J1/PIT1 #306 — proxy de volume quote não é estratégia vencedora

Para pesquisa multiativo, a ordenação local de 24 candles de 1h anteriores à decisão, em quote USDT sem conversão cambial, é apenas **estatística descritiva da amostra retida**. Não usar candle que abre na hora da decisão, não classificar dados faltantes como zero, não preservar universo retroativamente a partir da lista disponível hoje e não supor que uma posição alta em volume gera compra, retorno positivo ou liquidez executável. `historical_top50_verified` e `financial_backtest_approved` continuam FALSE. Dataset Vision nunca alimenta ordens live.


## D177 — desbloqueio de pesquisa independente do gate de trading real (30/10/2026)

**Decisão fechada:** Bybit continua candidata preferencial para feed prospectivo, usando WS/REST/cache local, sem considerar `10006` resolvido. Binance Vision previamente retido pelo titular fica restrito à pesquisa pessoal offline não produtiva, sem alimentação de sinais/live. J1 #319/#217 permanecem gates operacionais de dados/identidade/direitos. A execução automática permanece objetivo final (D77), mas nenhuma ordem live, testnet, deploy ou credencial foi ativada. J2/J3 podem pesquisar offline sem esperar homologação integral do Top50 de produção. Não exigir novo `prossiga` para tarefas seguras em sessão.

A biblioteca `vision_dynamic_replay.py` reutiliza candles já auditados por `offline_vision_month` e `offline_vision_series`, e gera replay determinístico de decisões com volume de cotação USDT em 24h FECHADAS para uma amostra de até 50 contratos, por prefixos, em até 720 decisões. Flags de Top50 de mercado, origem autenticada, direitos live, backtest financeiro aprovado e ordens continuam negativas. Testes de alinhamento, relógio, duplicata, determinismo, não-lookahead e recursos. **Não é autenticação de fonte ou universo histórico global.**


## J2/J3 #357 — avaliação causal mensal de hipótese líquida, somente pesquisa (30/10/2026)

`vision_costed_oos.costed_vision_monthly_oos` reutiliza séries de meses Vision previamente inspecionadas, alinha múltiplos ativos e ranqueia pela soma das últimas 24h de volume cotado fechado. Regra fixa de tendência/contratendência é selecionada exclusivamente no histórico anterior, com alternativa de permanecer em caixa se não houver valor líquido hipotético positivo; o mês atual nunca treina sua própria escolha. Entrada hipotética no open do candle seguinte, saída no close, taxa/slippage hipotética agregada em bps por lado, benchmark buy-long e drawdown proxy. Não incorpora mark, funding, intrabar, slippage reais, liquidação, alavancagem, fills executáveis, custos de portfólio nem valida edge; `financial_backtest_approved=false` sempre. Não encaminhar a sinal real, ordens ou conta. Amostra restrita ao dataset local; sem autenticação de fonte, direitos de live ou Top50 de mercado. Sem downloads, storage, deploy ou novos gastos.


## J3/STRESS1 #359 — limites intrabar OHLC condicionais (30/10/2026)

`vision_intrabar_stress.py` introduz estresse matemático estritamente offline para uma barra Vision, com margem sintética, alavancagem fixa por avaliação, stop, target, limiar de liquidação proxy por equity e manutenção hipotética, funding assinado e custos Decimal por lado. Como OHLC não informa a ordem dos eventos, retorna **dois limites condicionais**: downside (liquidação/stop antes de target) e upside (target antes de stop), marcando ambiguidade e toques simultâneos. A marcação e a fórmula de liquidação reais da corretora NÃO são inferidas. Não há integração com execução nem estimativa de perda garantida. `financial_backtest_approved=false`, nenhuma ordem, rede, licença, dado canônico ou homologação Top50. Testes de 50x/1x, long/short, ambiguidade, taxa, funding e corrupção. A integração com seleção OOS mensal e CLI é **pendência da issue #359**, não alegar entrega completa.

## J3/PRE21 #407 — OOS mensal condicionado por OHLC

O avaliador OOS mensal usa escolha causal compartilhada, mantendo o proxy open→close legado e adicionando apenas a visão opt-in de estresse. Cada barra exposta preserva ambos os ramos OHLC adverso/favorável; abstenção não ganha PnL. Toques simultâneos de stop, alvo e liquidação proxy são ambíguos, não vitórias. Ver `docs/J3_PRE21_MONTHLY_INTRABAR_OOS.md`.


## #359 — ligação de stress à seleção mensal OOS sem refitting (30/10/2026)

`vision_stress_oos.audit_costed_vision_intrabar_oos` chama o avaliador causal mensal de J2/J3 para congelar a regra exclusivamente treinada no mês anterior e, no mês OOS, estressa o candle selecionado com os limites condicionais OHLC adverso/favorável da etapa STRESS1. Retorna contagens agregadas de exposições, toques ambiguamente ordenados, condições de liquidação hipotética e resultados condicionais quote do modelo (sem garantia de perda executável). Não refaz ranking com futuro, não otimiza parâmetros no mês de teste, não publica OHLC/ativos ou preços. Não é backtest financeiramente homologado, execução, feed live, autenticação Binance nem validação Top50. A CLI privada ainda não publica a nova modalidade; issue #359 continua aberta até integração final e gates.


## J3/ROBUST1 #367 — sensibilidade de risco OOS em cenários privados

A auditoria `vision_risk_sensitivity.py` reutiliza a mesma seleção mensal OOS causal e compara base, custos/manutenção adversos e duas hipóteses de funding assinado. As quatro saídas são ramos de **simulação**, não quatro operações ou previsões. Uma alta de taxas não deve melhorar o envelope sob funding constante; funding com sinais opostos pode favorecer LONG e SHORT de modo diferente, logo não se conclui monotonicidade universal. Sem mark, ordem intrabar, preço executável, financiamento liquidado ou tier real de margem, não promover resultado a PnL, retorno esperado ou sinal live. Contrato e CLI opt-in em `docs/J3_ROBUST1.md`.


## J3/PRE17 — margem de manutenção sintética por nocional e ponto no tempo

Manutenção pode ser testada por faixas de nocional de marcação, taxa e dedução contínua conhecidas no instante do tick, sob snapshots `fixture_...` versionados. Trade aciona apenas stop/target; mark calcula equity e condição de liquidação hipotética, sem preço de fill, trajetória intrabar ou fórmula da corretora. Dados desconhecidos/futuros e períodos sem ticks suficientes falham quando configurados os gates; nunca inferir funcionamento real de margem cross ou alavancagem 50x. Issue #369.


## J3/PRE18 — ausência de settlement não implica financiamento zero

No replay causal, a grade de eventos de funding é fixture explícita e opt-in. Sem evento para um horário da grade, recusar a simulação em vez de assumir custo zero. Eventos com horário igual a marcação de tick não possuem ordem verificável; recusar. Rate, nocional, preço de mark, manutenção, fees e slippage reais continuam independentes da grade, sem inferência de PnL ou ganho. Issue #371.


## J3/PRE19 — visão de carteira com perdas desconhecidas

A soma de posições fictícias só é coerente com um relógio e uma moeda sintética em comum. Equity por mark e valores condicionais após stop/target não constituem PnL de fills. Se uma posição é liquidada no modelo sem preço de saída certificado, a carteira perde estado financeiro completo: não substituir por zero, margem perdida ou ganho presumido. Drawdown é apenas de prefixo verificável, e correlação pós-amostra entre séries de mark é descritiva, não decisão de entrada. Não pressupor diversificação garantida, 50x viável ou execução real. Issue #373.


## J3/PRE20 — risco de carteira não deve ser ocultado por hedge

Para long e short simultâneos, exposição bruta por marcação permanece alta mesmo quando líquido assinado é zero; dois limites são avaliados independentemente. Margem e alavancagem são fixadas para cada posição na abertura; saídas condicionais não geram automática liberação de margem ou trading. Breach de concentração, nocional por ativo e drawdown do prefixo bloqueiam nova pesquisa de entrada. Uma liquidação hipotética sem preço de fill torna desconhecido o PnL/equity de carteira, e nenhuma decisão de entrada recebe autorização. Isto é gate para pesquisa, não execução nem homologação J3. Issue #375.


## J4/RUNNER1 — trailing do runner residual (somente PAPER)

Depois de preenchimentos confirmados das tranches e sem reservas/UNKNOWN, a parcela residual configurada pode ser observada por trailing sobre mark sintético. LONG ratcheteia stop para cima com máximo favorável; SHORT para baixo com mínimo favorável. A ação resultante é sinal de pesquisa `TRIGGERED_HYPOTHETICAL_ONLY` e não ordem, fill, PnL ou stop garantido. Antes de confirmar runner, status `WAITING_FOR_CONFIRMED_RUNNER`. A política não altera posição, margem, alavancagem, ledger, nem autoriza capital real.


## J5/PRE14 — apresentação de runner não altera a estratégia

Mostrar se as parciais foram preenchidas o suficiente para deixar o runner residual no PAPER; em qualquer caso informar ausência de stop confirmado. A UI não calcula preço de disparo, não altera percentuais, não reativa trailing após restart e não pode transformar status confirmado do runner em permissão de trading. O cálculo J4/RUNNER1 permanece separado e puramente hipotético.



### J3/PRE22 — sensibilidade financeira sem seleção retrospectiva

Para um conjunto OOS com decisão por 24h já fechadas, manter regra/ativo/direção congelados entre cenários de custos, margem e alavancagem. `VisionStressAssumptions` modifica somente as hipóteses do ramo financeiro de `stress_vision_candle`, nunca os candles ou a escolha de oportunidade. O relatório registra perdas condicionais, ambiguidade, liquidação proxy e abstenções por fold; variações de alavancagem ou exposição não permitem supor monotonicidade de retorno. Desautorizar ranking de melhor configuração pós-teste, ROI de carteira, aprovação de PnL, segurança 50x ou sinal de execução. Contrato `docs/J3_PRE22_OOS_STRESS_SENSITIVITY.md`.


### J3/PRE23 — comparar alavancagem sem escolher vencedora pós-amostra

A CLI privada usa o histórico Vision já auditado e a mesma regra causal OOS treinada antes do mês de teste; varia somente o multiplicador 1x vs Nx sobre igual margem/termos, com nocional coerente em cada cenário. A diferença no resultado financeiro é hipotética e não implica segurança de 50x, retorno realizado ou melhor configuração. A escolha causal da entrada e a classificação de risco permanecem separadas de qualquer autorização real. PRE23 é opt-in exclusivo de pesquisa, contrato `docs/J3_PRE23_PRIVATE_OOS_LEVERAGE_CLI.md`.


## J3/PRE24 #413 — integridade de decisões OOS, 31/10/2026

Partindo de main 97a990c2f62fa6888e80c1c509df1ab453da7d8d (PRE23/PR #412 integrada, zero PRs abertas), PRE24 corrige a insuficiência de comparações por contagem: fingerprints de decisões OOS por fold e global permitem detectar seleção diferente com exposição igual; PRE22 falha fechado quando houver discrepância. Relatório aditivo inclui drawdown e perda máxima por margem, preservando digest financeiro PRE21. Branch work/j3-pre24-oos-decision-fingerprint-risk; issue #413. Testes/CI/revisão/merge dependem de evidência de execução, sem alegação antecipada. J1 #2/#319: worker agendado às 15:00:15 UTC, conclusão não verificável pelo GitHub, sem reiniciar. Sem dados reais, VPS, ordens, credenciais, deploy ou custo.


## J3/PRE25 #415 — benchmark LONG pareado por exposição, 31/10/2026

Base `main=fea791dfd6dfb565a5254e4bb6dbb137cc2762ca` com PRE24 #413/PR #414 integradas, todos gates pre/postmerge verdes. PRE25 adiciona LONG contrafactual nos **mesmos** ativos/barras de exposição da estratégia, reutilizando envelope LONG já calculado, sem substituir LONG integral, sem retreinar regra OOS, alterar fingerprints PRE24 ou digest financeiro legado PRE21. O relatório por fold/agregado e em PRE22/PRE23 inclui exposições, ambiguidade, toques stop/alvo/liquidação proxy, riscos condicionais e deltas adverso/favorável; não confundir deltas com alpha, fills, retorno composto ou vantagem comprovada. Testes de tendências sintéticas, LONG, reversão SHORT, abstenção, custo 1x/50x, privacidade. Issue #415 e branch `work/j3-pre25-exposure-matched-oos-benchmark`. CI/revisão/merge sujeitos a comprovação; J1 #319 worker VPS continua sem resultado verificado, sem coleta ou acesso remoto novo. Sem ordens, contas, testnet/live, deploy ou gasto adicional.


## J6/PRE10 #417 — matriz integrada de interrupção causal PAPER (31/10/2026)

Base confirmada `main=87f6221c82c4f38a6307a2daaf023ed26aeb21e8`, zero PRs abertas antes da tarefa. A demo existente `scripts.demo_full_offline_paper_lifecycle` agora usa auditoria AUTO8 e PRE8, operador AUTO6 e ramo AUTO4 descartável com FILL divergente para afirmar bloqueio nas fronteiras J2/AUTO2/AUTO4/REDUCE_ONLY/runner sem alterar caminho de sucesso. Sete checkpoints sanitizados `interruption_checks`; testes de determinismo, contadores, travas de native stop/live e auditor adulterado. Issue #417; branch `work/j6-pre10-causal-interruption-matrix`. CI, PR, revisão e merge somente após evidências no SHA exato, sem promessas antecipadas. J1 #319: worker VPS agendado no último registro mas sem resultado privado verificado, não reiniciar/coletar. Sem conta, rede, ordens, deploy ou gastos.


## J6/PRE11 #419 — cutoff causal e recuperação em PAPER, 31/10/2026

Base verificada `main=97840c8f4245ed7692b372d06ed68b611c50cbab` (J6 PRE10/PR #418 integrada, CI pós-merge verde, zero PRs abertas). PRE11 implementa fail-closed em snapshot futuro AUTO2 cursor/pause no status de operador e recuperação; runner-close PENDING/FILLED com cutoff antigo; classificação de incidente RUNNER2 com AUTO4 posterior ao cutoff. Testes adversariais de instante anterior/igual, recusa de leitura retrocausal e imutabilidade do diário. Issue #419 branch `work/j6-pre11-causal-recovery-cutoff`. CI, revisão e merge dependem de evidência verificável. J1 #319 permanece sem resultado auditado da tentativa VPS; sem novo GET, restart, trade, credenciais, release, deploy ou gasto.


## J6/PRE12 #421 — sanidade temporal completa de eventos AUTO2, 31/10/2026

Base real `main=386e364eeebfb70583b7f38bedac87444a71829d` com PRE11 #419/PR #420 integrada, testes Linux/Windows/Chrome verdes e zero PRs abertas no início. PRE12 fecha lacuna em `paper_operator_status`: cursor e pausa estavam limitados pelo cutoff, mas o scan de OPEN/REDUCE_ONLY ainda aceitava snapshots de FILL/eventos futuros. O scan agora valida `created_at_ms` e `snapshot.as_of_ms` de **todas** as intenções AUTO2 sob a mesma transação read-only, antes de calcular pendência. O modo sem cutoff permanece compatível. Recuperação anterior usa o novo bloqueio e a demonstração PAPER acrescenta dois checkpoints de impossibilidade retrocausal (abertura e runner). Testes com SQLite, abstinência de rede, sem writes e saídas sanitizadas. Issue #421 e branch `work/j6-pre12-auto2-event-causal-cutoff`. CI e merge ainda exigem evidências; nenhuma VPS, coleta J1, conta, ordem, testnet/live, release, migration ou gasto.


## J3/PRE26 #423 — diagnóstico adversarial OOS/risco multicenário, 31/10/2026

Base observada `main=bdb7fcdd7474a842e46eeb2c71249ec933b1bf95`, zero PRs abertas; J6 PRE12/PR #422 integrada e CI pós-merge verde. PRE26 introduz política tipada com limites de amostra, liquidação proxy, ambiguidade, perda por barra, drawdown e ramo adverso por fold **para cada cenário** PRE22, sem aceitação por média ou cenário melhor. Verificações de integridade cruzam contagens OOS, matched LONG e fingerprints. CLI privada reutiliza grid 1x/Nx já calculada, com opt-in e limites obrigatórios; sem novo acesso a arquivos privados. Testes para 1x/50x, tendencia sintética, flat/zero exposição, taxas, permutação, falsificação de fingerprint, limites inválidos e privacidade. Issue #423, branch `work/j3-pre26-robustness-oos-screen`. CI, revisão e merge não presumidos; J1 #319 sem resultado verificável VPS. Sem mercado, ordem, testnet/live, migration, release, deploy ou gasto.


## J3/PRE27 + J6/PRE13 — caminhos intrabar e stop ausente (#425), 01/11/2026

Base verificada `main=5c59103fa0718ed80e8e4bcb29daa40c6825eee1`, 0 PRs abertas; PRE26 #423/PR #424 integrado, Linux/Windows/Chrome verdes. PRE27 adiciona simulação determinística e explicitamente condicional em dois caminhos intrabar e dois estados hipotéticos de STOP, com custos, margem, funding e limiar de liquidação proxy PRE21. Agrega por fold/scenario nas decisões causalmente congeladas PRE22 (fingerprint e contagens validados), mede diferença frente ao pior envelope PRE21, sem trocar estratégia. Novo opt-in no replay privado `--audit-oos-path-outage` só com par 1x/Nx, sem novos arquivos. J6/PRE13 adiciona contrafactual isolado à demo PAPER sem injetar ordens/fills de execução. Testes LONG/SHORT, ambiguidade, piora por outage, 1x/50x, custos, permutação e integridade OOS. Issue #425 e branch `work/j3-pre27-stop-outage-intrabar-paper`. Aguardar CI e revisão SHA antes de merge; J1 #2/#319 permanece sem evidência privada de execução VPS, nunca reiniciar. Nenhum GET de mercado, trading real, testnet/live, credenciais, deploy, migração ou gasto.


## J1/EXIT5 #427 — recuperação da prova VPS de 50 ativos (01/11/2026)

Fatos comprovados: o usuário rodou diagnóstico read-only na VPS; `capture_exit_code=1`, `audit_exit_code=0`, 50 ativos, 36.000 candles 1h, 720h cada, 50 páginas, PIT único `2026-10-31 15:00 UTC`, `sqlite_integrity_passed=true`, `private_page_replay_passed=true`. Erro factual: `provider_rate_limit_no_retry`, retCode `10006`, etapa `closed_kline_24h`, após 157 GETs, captura já encerrada. A VPS estava no checkout `c852c4002b84b74be24b1dd986154c242971d09e`. Nenhuma mutação/GET foi executada nesta sessão pelo assistente. O caminho antigo `resume_private_bybit_j1` suporta apenas 13 ativos, então EXIT5 amplia para 50 dentro de `expanded-52` e catch-up de janelas 1..72h, preservando 720h iniciais. Dados existentes, ranking, flags live, e PIT atual não são presumidos marketwide. Issue #427, branch `work/j1-exit5-resume50-bounded`. CI e revisão obrigatórias antes do merge, sem deploy automático remoto. J1 #319 ainda aberta até 2 PIT posteriores reais confirmados pelo auditor VPS.


## J1/OPS3 — precondição de sinais com WS confirmado

Somente candles 1h confirm=true recebidos depois de inscrição validada podem alimentar o ranking local causal da OPS2. Dados incompletos/fechamentos perdidos impedem ranking e sinais; não usar ticker móvel nem candles abertos. O supervisor WS de pesquisa não habilita negociação live.


## J1/OPS4 — estado de aquecimento e abstenção

Sem 24 velas 1h fechadas de todos os integrantes do catálogo revisado, decisões locais permanecem em abstenção; o primeiro piloto WS não é automaticamente um histórico de 24 horas. Escopo privado expirado, lag, lacuna ou assinatura inválida bloqueiam ranking e sinais. Nenhum ativo extra ou PIT posterior é sintetizado. Nenhuma negociação é habilitada.


## J1/OPS5 — relógio causal de identidade e abstenção

Ranking local sobre 24 velas 1h fechadas só usa snapshots de escopo conhecidos no momento da decisão; revisão de catálogo observada depois da hora fechada não pode validar retrospectivamente aquele sinal. Churn de contratos, expiração sem refresh válido ou ausência de candidato interrompem a decisão. Não usar ticker rolling, extrapolação, candle aberto nem dados sintéticos para continuação. Sem autoridade de ordens reais.


## J1/OPS6 — continuidade de processo não equivale a sinal

Reiniciar um lease WebSocket só é permitido quando o gestor de serviço foi habilitado mediante gate e a falha é de transporte; a reconexão pode perder fechamentos UTC, tornando o ranking inválido até reparar lacunas com proveniência e quota. Estados operacionais e último health nunca autorizam posições, Top50 marketwide, fontes autenticadas ou ordens reais.


## J1/OPS7 — escopo completo exigido antes de sinais

A ingestão de ranking só é liberada após um único ACK válido para todos os candidatos da amostra revisada. ACK perdido, duplicado ou incongruente impede assumir que os 52 tópicos foram assinados, inclusive quando algumas velas chegam antes da confirmação. Nenhum sinal quando faltarem candles, sem presumir Top50 de mercado ou autorização de ordens.


## J1/OPS8 — prova de handshake não gera sinal

Um ACK único para 52 tópicos não prova que todos os tópicos enviaram frames e não valida uma janela de 24 candles fechados. O observador de protocolo reporta `closed_24h_complete=false`, `marketwide_top50_verified=false`, `data_stored=false` e zero ordens em todos os cenários. Somente o journal auditado com escopo PIT causal poderá alimentar ranking. Sem execução de negociação.


## J1/OPS9 — teto de frames não é hora fechada

Fim de sessão por esgotamento de mensagens não pode ser classificado como feed íntegro, mesmo após ACK de 52 tópicos. Estratégias se abstêm até a janela fechada 24h ser auditada, com gaps e PIT válidos. Ampliar orçamento do serviço não autoriza inferência sobre Top50, trades, preenchimento sintético, liquidez ou risco.


## J3/PRE28 — correlação sintética ajustada à direção (D248)

O bloqueio opcional por correlação em carteira não é alfa, probabilidade, hedge certificado nem substituto de gestão por nocional/exposição. Par OPEN no mesmo UTC é observado por retornos mark assinados LONG/SHORT, com amostra mínima e limite Decimal explícitos. Sem dados suficientes, não liberar nova hipótese; com limite excedido, manter veto conservador ao longo do replay. LONG e SHORT da mesma série não devem ser confundidos com duas apostas no mesmo lado. Ver PRE20 e docs/J3_PRE28_CAUSAL_CORRELATION_GATE.md.


## J2/PRE3 — Contexto BTC e força relativa causal, somente sintético (#533)

A análise pura `synthetic_btc_relative_regime.py` reutiliza os `ClosedCandle` e o validador/ATR da J2/PRE1. Recebe duas séries `quality=synthetic_fixture`, uma `BTCUSDT` explícita e outra de um ativo diferente, na **mesma venue, mercado linear perpetual e intervalo UTC**. Exige a mesma última vela completamente fechada, segurança temporal e contiguidade; não faz forward-fill de BTC nem usa dados futuros. O histórico mais antigo do BTC pode começar antes do ativo: só as horas de fechamento comuns entram na comparação. As séries nunca são tratadas como identidade externa/mercado autenticado.

Por hipótese configurável, `momentum_N = close_t/close_(t-N)-1` e `relative_strength_N = momentum_ativo - momentum_BTC` usam o mesmo par de endpoints UTC. O regime hipotético do Bitcoin é `insufficient_history` quando não há aquecimento/horizonte suficiente, senão `volatility_stress` prioritário se `ATR_Wilder(BTC)/close_BTC >= stress_ratio`; na ausência de estresse, `uptrend` se retorno BTC `>= trend_threshold`, `downtrend` se `<= -trend_threshold`, ou `sideways`. A escolha de limites de pesquisa não é uma otimização nem recomendação de trading; nenhum score probabilístico, ordem, edge ou retorno é produzido. O estudo de força relativa e do regime BTC só será acoplado a sinais depois de provar J1/J3 e risco, sem look-ahead.


## J2/PRE4 — triagem causal de hipóteses por BTC/força relativa (#535)

`synthetic_btc_breakout_screen.py` combina somente as saídas **sintéticas** já existentes de PRE2 (compressão/rompimento) e PRE3 (regime BTC e vantagem relativa), sem copiar os cálculos ou gerar ordens. Valida todas as séries com os validadores PRE1 e exige BTCUSDT, venue/mercado/intervalo e **último fechamento UTC em comum**, sem preenchimento de lacunas, barras futuras ou BTC defasado. Um breakout observado numa barra anterior nunca é promovido como candidato da barra atual. Parâmetros de compressão, volume, ATR, momentum, limiar direcional BTC e vantagem relativa são explícitos e não calibrados.

A cada ativo corresponde uma classificação auditável `no_current_breakout`, `insufficient_context`, `btc_volatility_stress`, `btc_sideways`, `against_btc_regime`, `weak_relative_strength` ou `ranked_hypothesis`. Apenas a **hipótese de pesquisa** LONG em regime BTC de alta, com vantagem relativa acima do limite, ou SHORT em BTC de baixa, com desvantagem relativa negativa suficiente, recebe ordem relativa entre as candidatas. Desempate estável: vantagem direcional absoluta, multiplicador de volume histórico comparável dentro da série e símbolo alfabético. Sem corte artificial por meta de posições: limite de 1.000 séries é somente proteção contra abuso computacional, não política de trading. Os valores não são probabilidades, scores financeiros ou alvos.

A saída conserva marcação `synthetic_fixture_hypothesis_only`, `approved_for_signals=false`, `order_capable=false`, `orders_sent=false` e `approved_for_live_use=false`. Isto não estabelece lucro, risco, aceitação de Top50, regime BTC válido no mundo real, elegibilidade em corretora, ordens nem aceite J2/J3/J6.


## J2/PRE5 — replay histórico causal com universos sintéticos observados no tempo (#537)

O replay puro `synthetic_btc_snapshot_replay.py` chama a triagem PRE4 a cada fechamento UTC registrado pela fixture, com uma lista explícita `(closed_at_ms,recorded_at_ms,members)`. Um membro só participa de um checkpoint se estava presente **naquele snapshot imutável**, sem montar o Top50 de hoje retrospectivamente. A lista deve ser ordenada, única, non-BTC, e cada histórico precisa ter uma vela de fechamento real da fixture na mesma hora — não há forward-fill de preço, BTC, universo ou estado. Cada decisão usa apenas os prefixos de dados disponíveis até o checkpoint e o horário de observação gravado, nunca o `as_of_ms` do relatório final para liberar uma decisão anterior. O replay exige snapshots consecutivos no intervalo configurado; alterações de membros entre horas são permitidas, mas não inferidas de dados posteriores.

Cada linha persiste em memória o UTC de fechamento, UTC de registro, membros, disposições/ranking de PRE4, e digest SHA256 encadeado por checkpoint, começando de um genesis fixo. Esses hashes representam exclusivamente a **reprodutibilidade da hipótese sintética**, não comprovam procedência criptográfica externa, licença, replay autêntico ou vantagem estatística. Limites técnicos conservadores de 96 snapshots, 50 históricos disponíveis, 1000 velas por série são orçamento de pesquisa, jamais meta de número de posições. O código não produz PnL, trades, fills, risco, alavancagem nem sinais habilitados; `approved_for_live_use=false`, `orders_sent=false`. Não há ingestão, API, arquivos nem deploy.


### J1 D287 — insumo para sinais, não seleção de entrada automática

O ranking D286 de contratos USDT perpétuos por 24 velas 1h fechadas é universo PROVISÓRIO para pesquisa, com filtro negativo TradFi automatizado e sem depender de dossiês manuais individuais. D287 vincula causalmente sua lista Top50 a um epoch de candles privados, sem trocar o universo retroativamente ou fornecer informação futura ao motor de estratégias. Os sinais J2/J3 só poderão consumir dados de candles e snapshots cuja captura ocorreu antes da decisão, com PIT/qualidade/custos aplicados; nem o manifesto N50 nem a classificação USDT confirmam identidade cripto independentemente ou liquidez exequível. Alavancagem 50x não muda validações de risco e não autoriza trading real.


## J2/D300 — features descritivas de N50 no mundo real, sem estratégia autorizada

A primeira ponte read-only D300 usa exclusivamente 24 barras 1h fechadas por contrato e valida todos os digests e o último checkpoint D290 antes de calcular retorno anterior, volatilidade normalizada de 14 barras, turnover USDT observado, expansão da última barra e diferença relativa à BTCUSDT. A ordenação por retorno observado NÃO é ranking de entrada, score preditivo ou geração de posição. Ausência de BTC invalida a força relativa; ausência de checkpoint integral, gaps, dados adulterados e recência excedida impedem análise. A coorte é provisória, não autentica identidade externa nem volume exequível. J2/PRE1–PRE5 permanece sintética e não recebe input real sem uma autorização futura de gates J1/J3/J4/J6. Ver `docs/J2_N50_CAUSAL_READONLY_D300.md`.


## J3/D302 — observação de desfecho sem estratégia aprovada

O ranking de retorno anterior de 24h (métricas J2 D300) pode ser testado retrospectivamente somente após um segundo checkpoint horário real. A próxima barra é rótulo ex post e não muda a escolha dos maiores/menores retornos anteriores. Custo em bps e notional abstratos são premissas, não exchange fills, PnL ou vantagem. Não otimizar janelas sobre o resultado futuro; sem mark/maintenance, intrabar, funding e OOS não aprovar sinais ou 50x.

## J4/D307 — apuração de gestão de vencedores sem falsa execução

A aritmética 50/60/70 da posição **restante** continua a deixar 6% residual. Para avaliar hipótese com preços fornecidos (não OHLC inferido), `synthetic_partial_costed_replay.py` soma marcas de referência LONG/SHORT, cobra custos de entrada sobre todas as unidades, custos de saída somente em fills fictícios confirmados, e funding assinado sobre o saldo anterior ao evento com notional sintético ao preço de entrada. Não calcula retorno sobre margem de moeda não certificada, liquidação, tax tier real ou execução; `leverage_at_open` permanece imutável. Nenhum saldo residual deve ser implicitamente vendido.


## J2/CONFLUENCE1 — combinação de hipóteses (research-only)

Integrar somente resultados do **mesmo candle UTC fechado**, obtidos das mesmas séries sintéticas pelo motor PRE4 (compressão/rompimento + regime BTC + força relativa) e pelo motor de retomada de tendência após correção. Shortlist condicional somente se os dois identificarem a **mesma direção** no mesmo fechamento e BTC não vetar; abstinências de breakout sem pullback atual, veto BTC e conflito são explícitas. Não traduzir concordância em probabilidade de acerto nem aumentar risco por consenso. Ranking segue o PRE4, sem duplicar fórmulas ou impor quantidade fixa de posições. Qualquer ingestão WS real requer antes provenance e gates J1, validação J3 e autorização do produto; nenhuma ordem real liberada pela pesquisa. Contrato em `docs/J2_SYNTHETIC_CONFLUENCE_RESEARCH.md`, issue #615.


## J2/WS-WATCH1 — watchlist quantitativa N50 WS observacional (#638)

Fonte única: o mesmo leitor WS J2/D624 que audita 50 × 24 fechamentos da epoch atual na SQLite owner read-only e revalida a rotação D321. Sem regressão para REST. A integração reutiliza as regras de observação D308 (rompimento atual dos extremos das 23 barras anteriores, força relativa ao BTC, intensidade/turnover USDT), com filtro e ordenação determinísticos, sem alterar os cálculos. A saída padrão só contém contagens; símbolos privados exigem confirmação explícita. É material de **pesquisa**, não score preditivo nem sinal autorizado: `approved_for_signals=false`, `orders_sent=false`, `financial_backtest_approved=false`. Aplicativo J5 e motores de execução não acionam esse módulo automaticamente. Documentado em `docs/J2_N50_WS_DESCRIPTIVE_WATCHLIST.md`.


## J2/J3 — observação congelada e outcome posterior N50 WS (#640, 15/11/2026)

J2 #638 produz observações descritivas de rompimento e força BTC a partir do WS auditado. J2/J3 #640 acrescenta um registro *em memória* de até cinco observações por lado com horário e referência de fechamento e um segundo estágio que usa **apenas fechamentos futuros já maturados**, em 1h/4h/8h/24h. O movimento ex-post com direção LONG/SHORT de pesquisa é comparado ao benchmark BTC de mesma direção. Taxas, slippage e funding de fixture são calculados pelo mesmo `synthetic_cost_scenarios` de J3. Não supor entrada no fechamento, fill, liquidação, probabilidade de acerto, lucro ou autenticação prospectiva. Sem credencial, coleta, ordem ou release; consulte `docs/J2_J3_WS_FORWARD_OUTCOMES.md`.


## J2/WS-DECISION1 — eventos de pesquisa congelados antes do outcome (#644)

A watchlist WS de até 5 observações LONG/SHORT da J2 só se torna mensurável em processo quando a seleção e os closes privados do **mesmo replay auditado 50×24** são congelados na hora do fechamento. Não gerar watchlist usando future para escolher símbolo. Reusar `freeze_ws_watchlist_reference` / `evaluate_ws_watchlist_forward_marks` J3, com custos declarados e BTC do mesmo intervalo. Registro owner uma vez por hora, arquivo privado e hash; nunca proclamar inalterabilidade independente, previsibilidade, garantia de acerto ou PnL. Censurar horizontes com rotação/gap. Contrato `docs/J2_WS_PROSPECTIVE_DECISIONS.md`.

## D383 — implementação futura exclusivamente na Bybit

Os sinais quantitativos e a gestão automática deste documento passam a ter Bybit V5 linear USDT perpétuo como venue operacional alvo; escolhas anteriores de Binance e demais fontes são históricas. O sinal pode utilizar contexto causal de candle fechado 1h, mas acompanha preços/mark, spread, posições e stops intrahora com feed contínuo independente. No modelo PAPER e no futuro contrato de execução usar `positionIdx`, `reduceOnly`, lot/tick/minNotional, alavancagem efetiva por símbolo/posição, tipo de trigger de stop (`LastPrice`, `MarkPrice`, `IndexPrice`) e ordens `Full/Partial` da Bybit. Dados e sinal não equivalem a fill; não inferir execução do toque de preço. `docs/BYBIT_V5_ARCHITECTURE_D383.md` é o contrato de integração, não autorização de live.

## D387 / J4 — gatilhos de realização parcial intrahorários PAPER (16/11/2026)

Primeira implementação #676 em `paper_intrahour_target_step_d387.py`. Após uma entrada PAPER **já confirmada por fill**, uma cotação tipada Bybit D385 pode disparar automaticamente uma intenção `REDUCE_ONLY` para a tranche PRE1/AUTO4 compatível. LONG usa melhor bid >= alvo; SHORT usa melhor ask <= alvo. Os níveis da política são `Decimal` e coerentes com a versão imutável do plano; a quantidade é calculada **somente** pelo journal já existente (INITIAL_POSITION / REMAINING_BALANCE, lot-step sintético e floor do runner). Preço tocado **não** gera fill nem PnL: apenas reserva PAPER com ID determinístico; UNKNOWN/pending/partial fill e ordens terminais exigem reconciliação, sem reenvio automático. Até a integração de stop anterior às parciais e trailing com gatilho intrahorário, **não declarar a J4 concluída ou pronta para execução real**. Especificação `docs/J4_INTRAHOUR_AUTO_TARGET_D387.md`.


## D462/D463 — dados da hipótese PAPER ao vivo, sem retrocausalidade (21/11/2026)

A entrada PAPER não pode tratar candles históricos REST como `confirm:true` WS. O aquecimento consiste em 24 candles **fechados no REST** e o candidato é calculado **somente após** 1 nova vela confirmada pelo WebSocket e a coorte sincronizada N50. A análise D435 calcula 25 candles contíguos, usa BTC como referência, depois D447 avalia spread, alvo/stop, taxas/slippage, risco, lote e alavancagem; D463 revalida os termos de contrato sob consulta pública limitada e exige nova cotação causal antes de qualquer reserva. Ausência de um único fechamento, mudança de regras, falta de book, PnL ou funding insuficiente continuam bloqueadores; o runner PAPER e saídas parciais não viram ordens reais. A implementação foi demonstrada em protocolo offline injetado com 50 membros, não constitui validação preditiva OOS nem homologação em mercado ao vivo.
