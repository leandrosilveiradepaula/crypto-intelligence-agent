# Plano de validação e gates

## D666 — validação da pesquisa de retorno

Verificar ausência de stop/zeragem na modalidade nova, simetria LONG/SHORT, conservação das duas fases de parciais, gap, custos/funding, checkpoint, não duplicação de reforço, continuidade de cálculo sem banca arbitrária e regressão do modo finito. Comparação anual pareada com mesmas fontes e sinais, separar realizado/aberto, PnL por ciclo e por alocação; sem confundir PnL não vinculante com equity de conta. Preservar holdout e aceitar estratégia só por evidência reproduzível. 44 testes direcionados aprovados no SHA candidato de código; CI ampla e UI/publicação ainda pendentes. Ver docs/J3_RECOVERY_RETURN_D666.md.

## D662 — validação de montagem e publicação

D661 CI final Linux/Windows/navegador SUCCESS, 4407 testes Linux. Candidatas testadas: motor 34, painel 25 e import, worker 17. Preflight real do backup confirma par atual e preservação 24/35/36 sem GET (job ef9e32f0de9847ccb36b21ee3a67801f). Instalador 30 testes técnicos PASS (job 29e6ffecad244468970ae6d810a445fd, head 78083efcf8d4677546b3820d6ebb0f0e5b8d5a14). CI final e revisão D662, visual/TTY, seleção e rollover ainda necessários. Não confundir teste de fase com publicação real. Ver docs/D662_CROSS_RELEASE.md.

## D661 — testes técnicos, sem pesquisa de mercado

Job 1289c0072537439795e595a36ebddf5e exit0 (26 testes, SHA 888a1f6573d1bdcb0adf30b4d55d2c158f605423) e job 79c5dd73bf674c8a992546a809550369 exit0 (62 testes, SHA d13727ef4bae15b7a55dd11eb536fc4cc578f5cd): Cross/3X, fila, checkpoint, admissão/risco PAPER, despacho, guard de janelas, regressões. CI e navegador no SHA final ainda requeridos; aceite visual humano e publicação compatível com backup obrigatórios, sem modificar estado vivo. Não confundir sucesso de fixtures com rentabilidade ou fidelidade da liquidação de corretora.

## Backtest anual de ciclo completo — correção do PO (10/12/2026, 08:56 BRT)

Substitui a metodologia D656/D657 para a escolha de stops. Um ano de oportunidades (25/11/2025 a 25/11/2026 UTC, fim exclusivo), acompanhar cada operação até desfecho natural: 4ª parcial, stop do saldo ou liquidação hipotética com término de exposição. Não impor 6/24h, 7d, 90d ou outro prazo de fechamento; dados terminados/lacunas deixam posições abertas/não resolvidas e retomáveis, não encerradas ficticiamente. Sem excluir entradas tardias para exigir duração fixa. Quatro parciais obrigatórias, parâmetros editáveis: referência já existente D533 runner_25_tp4_10 (1,5/3/5/10% de preço favorável, 25% da posição inicial em cada), não dois alvos do perfil experimental. Comparar stop4/5/6% e sem stop, mantendo demais regras; sem stop não elimina liquidação. Usar "valor investido por operação", capital alocado configurável, distinto de nominal alavancado e margem de garantia técnica; exemplo 1 USDT a50x = 50 USDT nominais antes de custos/arredondamentos, não hardcode ou nova definição de banca. Distinguir realizado/aberto, custo/funding, possíveis liquidações, acertos encerrados, exposição, duração e cobertura. Respeitar causalidade, ocupação por ativo, Mark Price e hipóteses explícitas de risco. Reusar base e módulos existentes; não alterar o sistema PAPER ativo. #872 é tarefa prioritária; #809 caderno. D656 não serve para selecionar configuração; #871 fechado sem merge, piloto anual ETHUSDT preservado só como evidência técnica. D549 preservada. Sem Telegram, ordem real, gastos ou novo backtest metodologicamente incompleto. Ver docs/J3_ANNUAL_LIFECYCLE_D658.md.

## D646 — publicação isolada do controle PAPER

Testar gate, árvore exata, helpers, transação, receipt incerto, recuperação e concorrência de operador, preservação de funding e configuração não-panel. Preflight owner/root somente leitura na VPS confirmado. Job f1252a044ea747f587fc03ad2f386d0d exit0: checkout técnico ffd5fa46e11cf70623d0a4c0856102fca7b9db26/tree d0c5b333da9c14de8dd6d93ff854e9dd190530ee, 71 testes PASS, preflight owner D644 runtime_verified=true, prefixo e estado corrente9/17/17, pausa seq0 inativa, sem alteração. Job baaa4e0dbfff422ba02af4ae285f062d exit0: instalador blob b6df93293506eb266df5016d214213bbdd073422, helpers pinados, runtime D644 e D643 painel confirmados, perfil e configuração compartilhada íntegros, pesquisa idle, 259 posições fechadas/0 abertas,276 intenções,259 funding reconciliadas, quotas usadas9/17/17; intenção/receipt D646 ausentes. Somente leitura, sem publicação, mercado GET ou ordem real. Job 012b7ebbf4054dac9397311e0325beb1 exit0: head técnico e8e080adab423bc2b604bbad95527b2df0af46e9/tree 6b24a4da26cc8e3b84dcc43c570319726f52b0f5, instalador blob fbb9a88933bbf5acce9048c2d9b089933085ccb4, 72/72 PASS incluindo ação concorrente após stop durante rollback; comparação integral dos dois produtos pinados confirmou exatamente 7 arquivos de painel/fixtures e nenhum delta compartilhado. Os checks de predecessor do ensaio root anterior permaneceram idênticos; alteração somente no rollback. Nenhuma publicação. CI exata do pacote e gate local ainda necessários antes de disponibilizar; evidência causal D644 é um aceite independente e não bloqueia a publicação isolada do painel. Nenhuma mutação no diário real durante instalação.

## D645 — controle operacional de entradas

Testar journal existente, schema/owner, estado default/desligado, confirmação e concorrência CAS, origem e formato HTTP, erro/reload, persistência após reinício e guard de OPEN/reserva/fill, REDUCE_ONLY preservado. QA em quatro larguras com journal temporário, sem POST perfil. Release e ativação separados. Ver docs/J5_PAPER_ENTRY_CONTROL_D645.md.

## D644 — warmup local causal

Testar identidade launch/escopo, completude, recibos futuros, divergências, digest, snapshot exclusivo/releitura, fallback integral REST e retomada D608 sem retry, WAL protegido ativo/dormente, falta de companions, configuração OFF e join final D462. Comparar decisões com REST no mesmo perfil/horizonte; excluir escopos sem prova retrospectiva, sem usar dados posteriores na admissão real. CI/revisão e release separados; ensaio PAPER deve comprovar origem e GETs efetivos, rollover e ausência de regressão de sinais/posições. Ver docs/J2_LOCAL_WARMUP_D644.md.

## D589 — Mark Price com evidência diferida

Validar continuação após lacuna interna e vazia, integridade SHA/permit, separação entre observação e cobertura utilizável, retomada sem repetir GET, rate limit, supervisor D558 e latch sem progresso, preflight incompleto, scope inválido, duplicado, corrupção e conflito. CI no SHA exato e aceite real separado; nenhuma mudança no denominador, state ou guards. Ver docs/J3_MARK_GAP_CONTINUITY_D589.md.

## D588 — aceite de publicação estável

Testar seleção de dois commits locais, rollback explícito, estado de pin, arquivos adulterados/extras, ownership, symlink, manifesto canônico e recusa de execução root, sem rede. Medir verificação no checkout real e sandbox da unidade antes da migração. Homologar dois ticks consecutivos, reinício e mudança de pin sem mudança de unidade, com recibos de versão e compatibilidade do state/guard. CI offline não equivale a implantação, recuperação ou aceite produtivo. Ver docs/J3_STABLE_COLLECTOR_RELEASE_D588.md.

## D587 — regressão de página histórica incompleta

Testar lacunas internas/de borda/vazias, rejeitar duplicados/fora da grade/malformados, comparar cobertura real e denominador original, persistir evidência owner-only, não refazer GET de lacuna conhecida, conservar last_slot e estado anterior em recuperação revisada. Validar que nenhum replay integral é aprovado com cobertura parcial. Testes D543/D558/D587 e CI Linux/Windows, readback VPS antes e depois do release. Ver docs/J3_HISTORY_GAP_RECOVERY_D587.md.

## D542 — continuidade autônoma e comparação financeira (26/11/2026 UTC)

D540 integrado 3d1eb48556bff990e955183fa12a57da99633396, CI 45821875157/45821875038 SUCCESS; D541 probe remoto PASS, executor fixo ba803bf2 sem exposição D540. D539 active/running em trade-5m lote 1, funding e mark horário já armazenados. Automação real criada para checar a cada hora, até 48 verificações, iniciar uma única vez replay-annual D541 após lock livre, registrar resultado terminal sem retry/ordens; não alterar serviços. D542 candidato lê JSON financeiro existente sem reexecutar, compara saídas apenas com mesma grade e cobertura de funding integral nas duas ordens, intervalos de diferença, coortes de entrada mensais e stress, realizado/aberto e concentração quando presente. Sem seleção automática ou validação financeira. Reserva 18+18 dias intacta, insuficiente para horizontes mensais; protocolo congelado antes de qualquer leitura independente, D537/D538 ainda development-only. Atualização controlada D541 necessária para D540/D542. CI/revisão pendentes. Sem J1/PAPER/perfil, sizing, 50x alterado, release, ordens ou custo. Ver docs/J3_FINANCIAL_EVIDENCE_D542.md e issue #4.

## D505 — impedir desaparecimento de posição aberta no histórico

- Montar diário AUTO4 real isolado com duas posições; concluir a mais recente, mantendo a mais antiga OPEN. Reduzir apenas o limite de visualização de 50 para 1 no teste. Exigir lista J5 com ambas, posição OPEN no topo e contagens preservadas; não escrever no diário por leitura.
- Exibir as últimas 50 operações independentemente de posições antigas, fixar todas as OPEN/PARTIAL restantes (máximo técnico 50) e evitar duplicação delas no histórico paginado CLOSED. Saída do painel sem IDs, endereços ou alegação de ordens reais.
- Executar preflight owner POSIX não-root sobre arquivos owner 0700/0600 existentes, sem criar SQLite vazio, chamada pública, startup, liberação de trading ou mudança de perfil; negar permissões inseguras e apresentar apenas contagens. Gate separado: testar preflight contra uma cópia privada da VPS como `cia-probe`, comparar antes/depois do estado e só então considerar cutover reversível com supervisão do operador, sem J1.
- Testar suíte Linux/Windows/Chrome no SHA final. CI verde não atesta download de arquivos privados da VPS, supervisão contínua ou viabilidade de estratégia.


## D502/D503 — critérios adicionais da entrega integradora

- Cross EMA opt-in: períodos 10/30/60 reproduzíveis em Decimal; sinal apenas no candle fechado mais recente, com filtro de EMA longa; período inválido/insuficiente causa abstenção, sem impacto em configuração legada. Warmup até 122h preserva 50 GETs por coorte e snapshots imutáveis separados do 24h original. REST histórico nunca é contado como WS confirmado.
- Arquivo de posições: testar CLOSED arquivável, OPEN/partial não arquivável, idempotência e crash na fronteira arquivo/manifest; comparar contagens J5 vs journal intacto, acesso paginado seguro, arquivo manipulado/0600 inválido recusado, nunca alterar J1.
- CI Linux, Windows e Chrome/mobile no SHA exato; revisão após falhas e merge sem implantação quando os gates verdes. Release VPS e ordens reais continuam exigindo gates próprios.


## D446 — leitura real do PAPER persistido no Console

Testar seleção exclusivamente por manifesto D425 com dois contratos diferentes no mesmo SQLite owner, leitura RO de saldos e reservas, owner 0700/0600, symlink e troca de arquivo, manifest inválido e falha fechada. No HTTP loopback J5: GET-only, 503 sem opt-in, host/origin restritos, falha sanitizada sem path privado e resposta de tamanho limitado. No navegador mobile: contrato D407 permanece estrito e não há `localStorage` para snapshots, novo fetch apenas `/api/owner-paper-positions` quando localhost, sem credenciais, sem redirect, e importação JSON manual continua válida. Nenhuma solicitação HTTP externa, financeira ou com ordem real.


## D445 — teste integrado multicontrato PAPER

Exigir scan REST paginado completo com cursors causais e limites, reconhecimento estrito de contratos USDT lineares já presentes no diário, rejeição de contrato sumido/duplicado/sem negociação/TradFi; nenhum pedido de rede por símbolo individual. Receber ACK de uma assinatura `tickers.BTCUSDT` + `tickers.ETHUSDT` em replay hermético; disparar target BTC e stop ETH sobre *um mesmo journal AUTO4 real* de teste, verificar reservas persistentes e FILL de saída zero, reiniciar roteador e comprovar idempotência. Ausência de uma quote deve degradar a cobertura total sem cancelar reserva do outro ativo. Sem N50 como condição de saída. CI Linux/Windows/mobile do SHA final e prova real no host em gate posterior.


## D444 — worker repetido de posições PAPER, não apenas sessão finita

Em ambiente hermético, verificar sequência de leases saudáveis, duas falhas de transporte seguidas de recuperação automática sem FILL, backoff 2–60s, parada após degradação persistente, interrupção entre ciclos, programa sem flags não acessa owner nem rede, limites inválidos falham antes do transporte, relatório contraditório que alegue ordem/live/J1 é encerrado, e estado owner-only 0700/0600 fica atômico sem símbolos nem preços. Comprovar limites de temporizador e lock em Linux POSIX, sem necessidade de execução WSS pública para esta etapa de desenvolvimento. Validar também integração com D443 sobre o SQLite PAPER real de testes, e suites Linux/Windows/mobile do HEAD. O monitor não afirma stop nativo ou que a conexão permaneça ativa depois do processo terminar.


## D443 — validação de posição PAPER existente (sem reiniciar J1)

Teste integrado real do SQLite AUTO4 criado no teste, com fill de abertura explicitamente fictício anterior ao ticker. Sem mockar o writer AUTO4: ACK + ticker BTC de alvo devem reservar uma parcial (30 unidades de 100), sem alterar quantidade preenchida; ACK + ticker BTC adverso devem reservar stop protetivo antes de target; reiniciar o roteador no **mesmo SQLite** e reapresentar ticker não pode duplicar reserva. Sem ACK/sem ticker, não exibir posição protegida. Sem opt-ins e com orçamento inválido, não ler pasta privada nem abrir REST/WS. Em modo real, proibir escopo/socket/clock injetáveis e root. Testes test_j4_held_btc_public_d443.py e test_j4_held_btc_paper_d443_cli.py no Linux/Windows (POSIX gates quando aplicável), suíte completa, navegador mobile e revisão do SHA. Sem serviços, deploy, ordens ou J1.


## D442 — validação do fluxo J2 → J3 → J4

Validar no HEAD exato da branch D441/D442 os contratos de origem REST atual e ticker ACK/snapshot/delta, o cálculo J3/PRE2 com Decimal de primeira tranche e de stop hipotético na posição inteira, e o envio ao mesmo D391/D389/AUTO4 de LONG/SHORT e stop-first. Cenários negativos obrigatórios: evento pré-ACK, ausência de quote posterior, preço/relógio stale, stop com margem exaurida, custo de entrada/saída maior que alvo, cap de alavancagem insuficiente, opt-ins não fornecidos, custo NaN/float, root POSIX e funções de teste injetadas em transporte real. Nenhum fill automático a partir do ticker. Testar `python -m unittest discover -s tests -p test_j2_j3_j4_btc_paper_shadow_d442.py -v`, suite completa Linux/Windows e mobile/Chrome. Evidência de CI não equivale a captura pública, edge ou execução de ordens. Separar a eventual homologação na VPS, sempre sem escrever na J1.


Toda entrega deve vincular issue, PR, SHA, testes reais e limitações. Implementação não é evidência de retorno financeiro.

- J0: documentos e decisões coerentes, testes de integridade documental e backlog rastreável.
- J1: fixtures de APIs, UTC, fechamento de vela, limites de requests, símbolos elegíveis, falhas, backfill, lacunas, duplicatas e histórico ponto-no-tempo. CI deve permanecer offline. Smoke live exclusivamente GET público, sob comando explícito restrito ao proprietário na issue #19, 1 símbolo/3 candles/3 min, sem credenciais e fora do gate automático. Registrar URI do run, horário, resultado, erros de acesso/DNS/região/429, parâmetros e limitações; não aceitar J1 integralmente só por teste pontual.
- A J1 Kraken independente exige um probe real com contagens e taxonomia crypto-only verificada, ticker/volume cotado comparável, precisão do contrato e fechamento temporal de velas. Não inferir Top50 nem histórico ponto-no-tempo de um endpoint de instrumentos que inclui ativos tokenizados.
- Gate adicional J1: Kraken inclui tokenizados. A classificação crypto-only deve excluir ativos TradFi, demonstrar tags/categorias observadas e confirmar volumeQuote/unidades de contrato; nenhuma inferência de universo Top50 por prefixo PI_/PF_.
- Testar módulo de seleção Kraken WU9 com registro crypto-only versionado, exclusão incondicional de xStocks/TradFi, filtros de tipo/status/volume, precisão Decimal, rankings determinísticos, duplicatas conflitantes e independência de rede. Aprovação de módulos de pesquisa não habilita trading nem muda a fonte principal.
- Registro crypto-only WU10: SHA256 canônico, revisão/URLs independentes e direitos conferidos, veto a listas fictícias e logos/dados sem licença, timestamps reais point-in-time; testes contra look-ahead, revogação de base, conflito/replay, fonte obsoleta, mercado futuro, datas fracionadas e JSON malicioso. Registro não comprova verdade das fontes sem revisão externa.
- Kraken WU11: testar `volume` bruto sem unidade (não promover a ClosedCandle), OHLC Decimal estrito, tempo milissegundos versus parâmetros de segundos, sem look-ahead de candle aberto, sequência UTC, candles semanais de segunda-feira, gaps/duplicações, limite de páginas, fechamento conservador e esquema incompleto. As especificações de leverage por ativo não são equivalentes ao parâmetro global de pesquisa 50x.
- WU12: 2 GET públicos máximos em workflow owner-only/sem CI live, timestamps UTC e só 24 barras fechadas, agregados sanitizados, status 403/418/451 fail-closed, ausência de secrets, identificador PF_XBTUSD fixo, sem retry. Provar que `unit_proof=false` e não promover um comparativo de janela móvel vs UTC a volume canônico de posições.
- WU12 segundo diagnóstico: ao receber HTTP200 com schema não aceito, relatar apenas tipos/contagens de campos e horários, nunca payloads, preços ou volume bruto; teste assegura que a query GET de ticker NÃO ocorre após rejeição do chart. O campo `unit_proof` permanece false independentemente do HTTP.
- WU13: aceitar `volume` Kraken int64 documentado ou string decimal observada como `Decimal` bruto sem unidade; testar precisão exata com fração, zero, NaN/Inf/expoente/float/bool, overflow, Gaps/fechamento, agregação WU12 e prevenção de `base_volume`/`quote_volume` inventados. CI sempre sem GET live; smoke owner-only com evidência.
- Gate pós-WU13: resultado live #40201868577 comprova leitura de volume bruto como Decimal em 24 velas fechadas, mas não unidades financeiras. Verificar fonte documental de multiplicador/unidade e contrato antes de transformar o dado em `ClosedCandle.base_volume/quote_volume`; unit_proof permanece false e dados não podem alimentar backtest de PnL ou liquidação sem validação.
- WU14 alavancagem: fixtures offline de caps 100x/50x/20x/10x, confronto com 50x global, entrada em tier por exposição agregada do símbolo, fronteira half-open exata, cap decrescente, sem auto-cap, registro de versão, recusas de fonte futura/stale, números float/NaN/Inf, tabelas com gap/overlap e origem insegura. CI verde **não valida** tiers reais atuais, habilitação regional, margem/financiamento/liquidação ou ordens; J3 deverá modelar esses elementos.
- WU15 Decimal no transporte JSON Kraken: comparar `volumeQuote` com mais de 16 dígitos significativos, confirmar ordenação preservada em volumes muito próximos, exigir `Decimal` no payload decodificado e rejeitar Python float já arredondado. Cobrir JSON duplicado, NaN/Infinity, números gigantes/expoentes, UTF-8, limites de corpo, tipos inválidos e CLI sem rede; assegurar `unit_proof=false` e nenhuma alteração do gate crypto-only.
- WU16 cliente Kraken somente leitura: acesso offline por padrão mesmo com transport mock; exatamente 2 GETs instrument/ticker via opt-in, 1 GET chart validado com URL estrita e query segura, no redirects/ordens, erros 403/418/451 sem retry, resposta limitada/invalid UTF8/JSON duplicado, tempo local invertido/stale, metadata allowlist/duplicatas conflitantes, Decimal exato, exclusão de xStocks no seletor, OHLC fechado e sem mapeamento automático a ClosedCandle. CI nenhum GET live; política de 50x/risco e identidade cripto permanecem independente.
- WU17 direitos de market data: antes de release/teste com terceiros, diferenciar código público, dados/exports públicos e painel privado; verificar direitos de uso por fonte e finalidade efetiva, documentação de autorização aplicável para dados Kraken e derivados, proibição de republicar candles brutos sob licença presumida, custo R$0 e sem negociação real. Checklist de `docs/PROVIDER_RIGHTS.md`; CI de documentação exige gate `commercial_or_public_distribution_authorized = false` como declaração de estado, não autorização programática.
- WU18 Bybit linear (OFFLINE): checar `volume` base e `turnover` USDT/USDC em campos distintos, preços e valores Decimal como strings, ordem reversa validada e normalizada, janela UTC alinhada sem gaps/duplicações, `retCode=0`, category=linear, contrato LinearPerpetual/Trading com observação não futura, rejeição de candle aberto, quote USDT/USDC explícito e cobertura exata da página. Não gerar `ClosedCandle` de produção nem afirmar licença/precisão real; sem GET ou trading. Fonte de contrato deve ser verificada posteriormente.
- WU19 direitos de uso: testes offline para finalidades isoladas, escopo dataset/provedor, expiração/revisão futura, URL HTTPS sem credenciais, declaração `grant_confirmed=true` e flag `externally_reviewed_release_gate=true` incapazes de habilitar publicação, imutabilidade, ausência de rede, segregação de Binance/Kraken/Bybit e alertas derivados. Aprovação de módulo não equivale a autorização jurídica nem ao gate de release.
- WU20 auditoria de prontidão J1: `python scripts/j1_readiness_report.py` gera JSON determinístico sem rede com bloqueios #19/#32/#36/#48, desconhecidos explícitos e status técnico offline separado de evidência real. Testes asseguram que modificar saída/fixture não habilita Top50, OHLCV canônico ou release; CI offline, revisão e SHA exato antes do merge. Este checkpoint não substitui checagem jurídica ou dados live.
- WU21 proveniência de readiness: testar JSON limitado e sem duplicatas, digest SHA256 sobre claim canônico, escopo único tipado por provedor/dataset/finalidade, URL HTTPS sem credenciais, instante UTC-ms explícito, obsolescência, expiração, futuro/look-ahead, quote Kraken não verificado vs Bybit USDT/USDC sem conversão USD e rejeição de campos `verified_live` não autorizados. Hash/revisor/URLs fornecidos pelo chamador não são prova externa: flags de Top50/OHLCV/release seguem falsas mesmo em fixture recomputada e sintaticamente válida. Manter CLI original offline e modo opcional de arquivo local, sem GET e sem dados reais no repo.
- WU22 OKX V5 SWAP histórico (somente fixtures): validar retorno com [ts,o,h,l,c,vol,volCcy,volCcyQuote,confirm] de 9 strings, preservando contratos/base/quote Decimal, confirmação 1, grid UTC (1Dutc em vez de 1D UTC+8), ordem decrescente/contiguidade exata/limite 300, contratos SWAP linear live, settle currency, OHLC, fechamento temporal, ausência de conversion USD e de preço×base, limites/falhas de code/msg/data. Testar períodos faltantes/duplicados, timestamp futuro ou malformado, contrato stale, inverso/spot, equity não aprovado, payload incompleto, float/NaN/negativo, status 0. Documento oficial de esquema não autentica dados reais nem concede licença (OKX API Agreement 9.4); CI 100% offline, nenhuma mudança de provedor, `ready_for_*` sempre false.
- WU23 Vike/Hyperliquid: manifesto keyless com origem fixa, HTTPS, JSON até 64 KiB, datas UTC verificadas sem look-ahead, amostra BTC/data, nomes de arquivos exatos, schemas `fills`/`positions` incluindo carteira e tipos `Float64`, licença CC BY **alegada** e SHA-256 dos bytes. Testar duplicatas JSON/colunas, futuro/obsolescência, tipo monetário diferente, dados ausentes, resposta não-JSON/HTTP!=200/redirect e double opt-in antes de rede. CI é totalmente offline; workflow exclusivo issue #63 com comentário literal do proprietário pode fazer 1 GET ao manifesto sem credenciais/logs brutos. O resultado não verifica o conteúdo Parquet, direitos de origem, precisão Decimal, Top50, candle ou release; não armazenar carteiras em logs públicos.
- J2/PRE1 #66 — **pré-trabalho independente e sintético**, enquanto J1 #2 não foi homologada: testes de referência manual para EMA com seed SMA, TR/ATR Wilder, extremos anteriores e volume ratio com N barras estritamente anteriores e simples retorno. Comparar prefixos com séries contendo barras futuras alteradas (invariância), testar exclusão de candle aberto no instante da decisão, close safety, UTC e semana começando segunda, gaps, duplicatas, contrato/intervalo/qualidade diferente, NaN/float/Inf, degrau zero de volume, períodos 2..500, precisão Decimal independente do contexto global e saídas imutáveis não sinalizadoras. CI offline; nenhum dados real, ranking Top50, performance ou sinal legitimado.
- J1/WU24 Hyperliquid nativa /info (somente fixtures): testar array posicional metaAndAssetCtxs com universo e contexts do perp nativo, `maxLeverage` inteiro e `szDecimals`, `dayNtlVlm/markPx/openInterest/funding` em Decimal string sem float, símbolo não delisted e contexto contemporâneo. Para candleSnapshot, exigir `t/T/s/i/o/h/l/c/v/n` exatos, ordem temporal ascendente, `T=t+duration-1`, timestamps UTC alinhados, close safety e `n>0` com `v>0` para impedir preço sem trade, OHLC/trade numéricos válidos, série contígua sem gap ou mudança de moeda/intervalo, janela máxima 500 por amostra sem supor mais de 5000 históricos reais. `v` sem unidade atestada, sem derivar volume quote e sem alimentar `ClosedCandle`/features. Testar rejeição de HIP-3, spot, futuros, duplicatas, deslistagens, stale, rights fake, escopos indevidos e propriedade de autorização não alterável. CI totalmente offline; nenhum POST real ou autorização de release.
- J1/WU25 Hyperliquid nativa: *em CI 100% MOCKADO*, verificar chamada `POST /info` com no máximo dois corpos exatos sem auth, apenas owner/issue #72 e duplo opt-in, janela BTC 1h/3 candles fechados com 1h buffer, 8s/req, sem redirect/retry, limites 1MiB/32KiB. Testar impedir segundo POST após meta inválida, k-prefixed natives válidos sem aceitar `xyz:NVDA`, timeout/DNS/HTTP403/418/429/451/302, JSON duplicado, floats/NaN, MIME incorreto, clock inválido, candles n=0/volume=0/gap e sanitização de preços, volume/funding/símbolos fora da resposta. Sucesso do mock nunca habilita `ready_for_live_top50`, `ready_for_canonical_ohlcv` ou direitos. Job owner-only pode ser executado UMA vez após merge; comentário não comprova run, e não repetir trigger em caso de log inacessível.
- J1/WU26 #75 — recuperação de evidências GitHub Actions: simular API REST de runs `issue_comment` e seus jobs (somente mocks, sem rede nos unittests). Verificar URL GitHub do repositório atual, query `created=2026-10-25` e `event=issue_comment`, máximo 100 runs/jobs por página, limite de requests/bytes/timeouts, somente `actions:read` e `contents:read` em PR de branch owner-only. Recusar JSON duplicado/NaN, status inválido, run ID/job ID bool ou duplicado, actor malformed, timestamp fora da janela, job skipped, paginação truncada, HTTP não-200/redirect/erro de rede e URLs arbitrárias. Resultado só expõe job/run IDs e estados, sem preço, volume, wallet ou corpo de logs; quaisquer direitos e readiness continuam false. Só após obter IDs efetivos, revisar logs pela ferramenta GitHub de leitura já instalada, sem reenviar comandos das issues #63/#72 ou iniciar novas chamadas ao mercado. A execução especial da auditoria lê **apenas GitHub REST**, não dados de exchanges; CI comum permanece offline.
- J1/WU27 #78 — hipótese de falso negativo de `metaAndAssetCtxs` testada OFFLINE: validar alvo BTC estrito com outros símbolos sintéticos de um caractere, mixed-case e contextos nulos/deslistados. Manter alinhamento posicional completo, nomes únicos e rejeição de HIP-3 (`xyz:...`), spot (`@...`, `.../USDC`), metadados `tokens`, BTC ausente/deslistado/nulo, markPx=0, leverage/precisão malformados, floats/NaN e ausência de dados. Verificar que a resposta de falha do smoke usa somente códigos constantes sem valores de mercado, interrompe antes do 2º POST, preserva `ready_for_*=false` e não confere direitos. CI não consulta mercado; o hash do run histórico não permite saber qual campo causou a rejeição.
- J4/PRE1 #81 — fatias sintéticas de saída, matemática **independente de J1/J2/J3**: referência manual 50/60/70% do REMAINING => 6% inicial, modo INITIAL, mistura dos dois modos, runner floor relativo à posição inicial, conservação exata em cada passo, ordem determinística, 64 passos, precisão de 6 decimais em percentuais, testes de dust e invariância ao contexto Decimal ambiente. Rejeitar inicial <=0, NaN/Inf, float/bool, porcentagens 0/>100, pisos 100%, soma INITIAL acima do saldo, piso violado, passos extras após zerar, lista mutable e limites de tamanho. Output imutável, flags `orders_sent/approved_for_live_execution/exchange_lot_size_verified=false`; nenhum sinal, trailing, estado de posição, PnL, ordem, taxa ou volume real. CI offline apenas; não considerar esta unidade como aceite J4 #5 ou backtest J3.
- J4/PRE2 #83 — reconciliar **eventos sintéticos**, não fills reais: sem evento, saldo=initial; reproduzir 50/60/70% restante e 6% runner preenchido apenas quando eventos 50+30+14 chegam; duas parciais em mesma tranche, etapa seguinte só após completar anterior; evento repetido (mesmo id/payload, inclusive após eventos posteriores) contabilizado uma vez, conflito em unidades/representação Decimal/etapa/horário falha; IDs diferentes não são deduplicáveis e `persistent_idempotency_verified=false`. Rejeitar overfill, futuro, pré-criação, timestamps únicos fora de ordem, quantidade float/NaN/Inf/bool, eventos mutáveis, mais de 512 eventos, plano alterado, IDs não ASCII ou indevidos. Provar conservação Decimal sem arredondamento/fill presumido, resíduo, limites, flags imutáveis `approved_for_live_use=false` e ausência de API/ordens/storage. CI offline; não atesta idempotência durável nem J4 #5.
- J4/PRE3 #86 — abertura/snapshot exclusivamente SINTÉTICOS: configuração default 50x imutável, alteração de 50x para 20x afeta só posições criadas após a troca, margem Decimal independente por posição (não USD), LONG/SHORT enum explícito, IDs `fixture_*` delimitados e timestamps UTC-ms válidos, sem meta de quantidade fixa de posições. Rejeitar leverage bool/float/zero/acima do bound técnico, margin float/NaN/Infinity/zero/escala inválida, ID não-fixture ou Unicode, timestamp inválido, plano mutável, eventos de outra posição, lista de eventos mutável/fora do limite. Reusar PRE2 para conflito de ID, duplicata, preenchimento parcial, evento retroativo, overfill, runner floor e conservação Decimal sob precisão global adversa. Confirmar que flags `quality`, `orders_sent`, `approved_for_live_use`, `venue_lot_step_verified`, `collateral_currency_verified`, `market_data_rights_verified`, `persistent_idempotency_verified` não podem ser alteradas; nenhum efeito de rede, estado, arquivo, corretora, preço, PnL, funding, lote ou ordem. CI 100% offline. PRE3 não é aceite de J4 #5 nem liquidação/risco para J3.
- J4/PRE4 #88 — exact lot step **SOMENTE SIMULAÇÃO**: fixture Decimal positiva com `step_units`/`minimum_exit_units` e mínimo de residual não-negativo; rejeitar NaN/Inf, float/bool, precisão/exp além de limites técnicos e zero em step/min-exit. Verificar caso 100 inicial, saídas 50/30/14 e runner 6 sob passo 2, mín saída 5 e mín restante 6; regra de passo 4 recusa alvos, mínimo saída 20 recusa tranche final, mínimo residual 7 recusa runner 6, residual 0 dispensa mínimo. Validação de **cada fill único**, não só soma: dois fills 25/25 não se tornam válidos em step 2, duplicata idêntica não duplica lote, conflito de ID/cross-position/time travel/overfill ainda falham via PRE3/PRE2. Frações e dust testados sem tolerância ou arredondamento, precisão independente de contexto global, outputs e gates imutáveis falsos (`venue_lot_step_verified`, `approved_for_live_use`, `orders_sent` etc). Regras sempre hipotéticas: CI 100% offline, sem preço, venue, min notional, direitos, lot real ou J4 #5.
- J1/WU28 #91 — escopo do PRODUTO em evidências offline: `readiness_evidence.py` rejeita URL oficial **Spot OHLCVT** ou **Kraken Derivatives US CME/Bitnomial** quando usada em claim `kraken_futures`, mesmo com SHA válido. Testar variantes de locale `/br/articles/`, `/pt/articles/`, path encoded, host impostor e cruzamento de provedores. Para links compatíveis Kraken Futures, verificar rótulos insuficientes: `volume number<int64>` sem unidade, tabelas PF incluindo Apple/AAPLx e alavancagens diversas sem prova identidade crypto-only ou histórico, notice API sem grant de direitos. Origem `observed_summary` não pode vir só de página de documentação. Claims desconhecidos continuam requerendo revisão externa e campos `ready_for_live_top50`, `ready_for_canonical_ohlcv`, `ready_for_public_market_data_release` e rights seguem false; testes sem rede/trades. Não alterar a API do evidence JSON v1 nem usar docs US/Spot como fonte de lotes do perp PF_.
- J1/WU29 #99 — crosscheck fail-closed do **numerador PF_ do símbolo** com `instrument.base`, `instrument.pair` e `ticker.pair` (se presente), mantendo categorias TradFi bloqueadas e registry independente obrigatório. Fixture adversarial `PF_AAPLXUSD/base=BTC/pair=BTC:USD/category=None/tradfi=false` com enorme volumeQuote e registry BTC deve ser excluída como `symbol_base_mismatch`; testar também ETH/BTC trocados, `PF_1000PEPEUSD/base=PEPE` sem multiplicador validado e símbolos USDT/inversos/dativos. Alias oficial `PF_XBTUSD/base=BTC` e `base=XBT` com pares `BTC:USD` ou `XBT:USD` convergem somente para registry canônico BTC, e ticker pair divergente recusa. Testar entrada via `CryptoRegistryHistory.select_at`, preservando SHA/temporalidade e classificação de tokenizados. CI offline sem feed; não atesta cripto-only/rights/unidade ou ranking real.
- J1/WU30 #101 — histórico de registro aceita SOMENTE `CryptoRegistrySnapshot` revalidado contra o manifesto completo v1, mesmo quando objeto veio diretamente do construtor público. Rejeitar SHA de conteúdo não correspondente, `assets` lista/tupla vazia/subclasse inválida, tipos não exatos, evidências mutáveis, um único publisher, mesmas raízes de domínio, URLs proibidas, `publisher_root` derivado forjado com SHA do JSON intacto, revisão/observação futura, base/canonical_id duplicados, label e timestamps inválidos. Snapshot válido idêntico por dataclass direta com SHA real ainda deve passar; `CryptoRegistryHistory.append` idempotente e `as_of/select_at` causal sem regressões, sem GET/POST. A prova é somente de integridade sintática/canonicalidade — 2 URLs que o chamador afirma independentemente não certificam crypto-only/rights; J1 #32/#36/#48 mantêm gates blocked.
- J2: cálculos de indicadores conferidos por referência independente, sinais sem look-ahead, equivalência entre histórico e tempo real, deduplicação.
- J3/PRE1 #94 — intrabar **SOMENTE SINTÉTICO**: plan side LONG/SHORT tipado e criação <= primeiro open; referências de preço Decimal com stop < entry < target (LONG), target < entry < stop (SHORT), nível de liquidação opcional adverso e explicitamente hipotético. Testar target-only, stop-only, nenhum hit, abertura além de stop/target (gap sem fill garantido), stop+target e target+liquidação no MESMO candle como `MULTIPLE_LEVELS_UNORDERED` independentemente do close, e observação do primeiro toque em série temporal. Validar TODAS as velas previamente via helper compartilhado J2 (nunca ocultar vela futura atrás de hit anterior), UTC contíguo, preço/volume Decimal exatos, `quality=synthetic_fixture`, `as_of_ms` após close+safety, sem data staging; rejeitar float/NaN/Inf, alinhamento incorreto, outro venue, gaps, ordem e plan futuro. Resultado imutável marca `intrabar_path_verified`, `fill_price_verified`, `liquidation_formula_verified`, `financial_backtest_approved`, `profitable_trade_verified`, live/order como false; nenhum PnL, slippage, taxas, ordem ou dataset real. CI offline, não aceitar J3 #4 por essa entrega.
- J3/PRE2 #96 — cenários de custos **SOMENTE SYNTHETIC**: referência independente entrada notional 1000, saída 800 em unidades quote abstratas, taxa 10/20 bps, slippage adverso 5/15 bps -> fees+slippage 4.3; funding LONG +5 bps em notional1000 => 0.5 de custo, total 4.8; SHORT crédito -0.5, total3.8; taxa negativa inverte. Provar que `total_signed_cost_units < 0` por crédito de funding NÃO é lucro nem PnL. Eventos de funding com ID `fixture_funding_*`, timestamp estritamente dentro do hold, ordem cronológica de únicos, duplicata mesmo ID/payload exatos conta uma vez mesmo após outro evento, conflito de valor/rate/tempo/formatação Decimal recusa, mesmo timestamp IDs diferentes recusa. Rejeitar Decimal NaN/Inf/float/bool, rate bps inválido/escala >6, notional <=0/bounds, timestamps futuros/fora de janela, lista mutável ou >64 eventos; contexto Decimal global adverso, operações exatas e output imutável com flags de quote/venue/fill/PnL/live false. Não usar feed real, preços, leverage real, FX, broker, funding schedule ou ordens; não aceitar J3 #4.
- J3: testes numéricos de margem, taxas, slippage, funding e liquidação. Se o caminho intrabar for incerto, usar dados mais finos ou hipótese conservadora; uma posição liquidada antes do alvo não é vitória. Walk-forward, fora da amostra, benchmarks, reprodutibilidade e avaliação da carteira.
- J4: percentuais sobre inicial e restante, sequência 50% / 60% / 70% deixando 6%, idempotência, arredondamento, runner, trailing e reconciliação financeira.
- J5: autenticação de dados de usuário, PT-BR, responsividade, acessibilidade e alertas sem duplicação.
- J6: dry-run prolongado sem ordens reais, observabilidade, reconciliação e recuperação após falhas.
- J7: experimentos de ablação comparando baseline, derivativos, ML e contexto. Aceitar somente melhorias fora da amostra.

CI verde e retorno histórico alto nunca comprovam lucratividade futura ou prontidão completa do produto. Mudanças financeiras exigem testes de regressão e análise de segurança.


- J1/WU31 #104 — regressões offline de categorias: ` xStocks `, `X-STOCKS`, `x_stocks`, `Tokenized Equities`, `Pre IPO`, `Equity`, `Stock`, `Commodities`, `Index` excluídas mesmo com base presente em registry hipotético e volume alto. Categorias como DeFi não implicam aprovação crypto-only; bases ausentes no registro permanecem excluídas. Tipos não string recusados, integração WU29 XBT/BTC preservada. Sem autenticar market data, licença ou ordens.

- **J1/WU32 #107:** testar offline transporte HTTP estritamente GET, host/URL fixos, sem proxy/redirect, sem credencial, body/JSON bounded, duplicatas JSON recusadas, falha 451/429 sem retry e parser WU22 exigindo metadados reais `SWAP/linear/live/USDT`, três candles 1H confirmados contíguos, volumes Decimal base/quote distintos. CI não faz chamadas externas. Após merge CI/revisão, um único owner-only comentário exato na issue #107 aciona o experimento real, com resultado sanitizado. Mesmo sucesso não habilita direitos comerciais, identidade positiva nem Top50.
- **J1/WU32 correção de entrypoint:** workflow deve usar `python3 -m scripts.probe_okx_personal_candles` e teste subprocess `--help` sem rede deve importar o pacote a partir da raiz no runner. Run #40236605217 falhou antes de qualquer GET, portanto não é evidência do feed nem autorização para repetir sem CI verde.

- **J1/WU33 #110:** validar `registries/crypto-btc-eth-20261025-v1.json` offline com `load_registry_json`, recomputar digest SHA-256 v1, verificar quatro links HTTPS de dois publicadores distintos por base, rótulo de revisão AI, bases BTC/ETH exclusivas, proibição de retroagir `as_of`, expiração temporal e seleção Kraken em fixture adversarial com xStocks/forged symbol. Confirmar nenhuma alteração de contratos financeiros, API, `ClosedCandle`, produção ou licença. Hash não autentica origem nem concede direitos.

- **J1/WU34 #112:** testar a extensão local `SQLiteKrakenPriceOnlyArchive` com 3 candles Kraken fechados, OHLC Decimal exato, criação opt-in da tabela isolada, ausência física de qualquer coluna de volume, `ClosedCandle`/backfill canônico vazios, `prices_as_of` sem lookahead, qualidade com recibo, replay idempotente entre sessões e rollback total em conflitos. Rejeitar dataclass forjada com fonte/intervalo/tempo/volume opaco inválido, float/NaN e gaps. Script owner-only CLI `python3 -m scripts.probe_kraken_price_archive` deve importar offline e exigir duplo opt-in; um GET e banco temporário, sem log financeiro, CI sem rede. Run real apenas depois de PR/revisão/CI, uma vez; caso falhe, preservar evidência e não repetir automaticamente.

- **WU34 correção de janela inclusiva:** teste `KrakenPublicReadOnlyResearch.staged_closed_candles` deve afirmar URL `?from=36000&to=46799` para intervalo `[36000000,46800000)` em vez de `to=46800`, evitando candle com open igual a end. Regressão offline e um único owner-only retry após CI/revisão. Nunca inferir unidades monetárias da API ou causa única do run #40237870818.

- **J1/WU35 #115:** testes offline do manifesto REAL BTC/ETH com `KrakenCurrentResearchSnapshot` sintético, WU9/WU29/WU31, exclusão de xStocks mesmo com volume maior, `volumeQuote` Decimal, clock regressivo, registro futuro/obsoleto, contratos sem cobertura e negativa de zero ativos. Confrontar snapshot persistido/recarregado no SQLite TEMP, provar sem lookahead, dois GET no máximo no cliente integrado, nenhuma exportação ou print de volumes e workflow acionável apenas por proprietário na issue #115; CI offline sem rede. Run real somente após merge/review no SHA, no máximo uma execução. Resultados não fecham J1 #2 nem direitos #48/unidade #36.

- **J1/WU36 #117 — integração local persistente:** manter rede desligada sem dois opt-ins, exigir caminho absoluto fora do repo público/diretório 0700/arquivo 0600; rejeitar registry futuro/obsoleto ANTES dos GETs; cliente atual Kraken GET-only (2 instrumentos/tickers, no máximo 1 chart), `CryptoRegistryHistory.select_at` com no máximo BTC/ETH e BTC positivo obrigatório antes do chart. Validar staging de 3 candles fechados e as-of, depois armazenar em um `SQLiteKrakenPriceOnlyArchive` real de teste, leitura de snapshot idempotente e qualidade por recibos; tabela canônica `candles` vazia, nenhuma coluna de volume em preços, precificação Decimal original e replay cross-session. Testar duplicata conflitante, arquivo com permissão insegura, erro HTTP451 sem retry, sintaxe CLI/offline, zero rede quando flags ausentes e logs sem caminho/payload. Não executar cron/VPS/release na PR, CI exige docs/compileall/unittest. Sucesso da WU36 **não fecha J1** sem Top50 real, direitos e OHLCV canônico.

- **J1/WU37 #120:** recomputar SHA256 canônico v2 de 10 ativos com 8 pares de fontes URL primária+independente realmente consultadas; preservar exatamente os objetos BTC/ETH do v1, `CryptoRegistryHistory([v1,v2])` e `as_of` antes/depois do marco, expiração de 7 dias, refusar variant arbitrária e SHA alterado. Fixtures sintéticas de 10 instrumentos cripto ativos mais PF_AAPLXUSD tokenized, PF_PEPEUSD não registrado e ticker/símbolo forjado devem selecionar no máximo as 10 bases corretas com volumes USD Decimal, sem Top50 falso. WU35 CLI default v1 2 ativos e `--registry expanded-10` v2, WU36 CLI local opt-in; owner-only workflow #120 no máximo 2 GETs Kraken reais apenas após PR/CI/review/merge. Log só contagens/hash, SQLite TEMP; nenhuma rede na CI nem download de market data CoinGecko. Rights/volume permanecem bloqueados.

- **J1/WU38 #122:** provar offline default N=1; opção `--max-price-symbols=3` com BTC primeiro e dois próximos perps por ranking USD real da fixture, total até 5 GETs públicos; `max_price_symbols=5` com só quatro contratos elegíveis deve fazer no máximo 4 charts (6 GETs), sem inventar quinto. Entrada 0/6/bool/float/string falha antes de qualquer rede/DB; segundo chart inválido não cria banco, validação de todas as páginas antes de I/O; replay cross-session idempotente, SQLite de 9/12 preços distribuídos por símbolo, receipts/as-of/qualidade completos, `candles`/checkpoints canônicos sempre vazios. Nenhum volume de candles, caminho privado ou preço no log; workflow owner-only #122 usa SQLite temporário 0700 removido com trap, 2 metadata GET + até 3 charts GET; nunca cron/CI live. Não declarar J1 pronta com amostra pequena ou rights e unidades bloqueados.

## J1 — Acceptance real verificada vs gates pendentes após WU38 (25/10/2026)
**Comprovado com GitHub Actions controladas e dados REAIS:**
1. WU33 identidade inicial BTC/ETH com evidências de duas fontes (PR #111, manifesto SHA v1); WU37 ampliou para 10 bases BTC/ETH/SOL/XRP/ADA/DOGE/LTC/AVAX/LINK/DOT com manifesto v2 SHA `a95179a342289833f3b14f0c2442163acdcb32f1ca0c9569fa01adeaa3534746`, revisão AI explícita, as-of UTC, sem licença presumida.
2. WU37 run #40241888934: 2 GETs, **231 instrumentos analisados, 10 elegíveis correntes/221 excluídos** em Kraken, USD `volumeQuote` Decimal, roundtrip SQLite TEMP. Não comprova 50 elegíveis nem o ranking histórico.
3. WU34 run #40238058772: 1 GET chart, 3 candles BTC OHLC 1h fechados em SQLite TEMP; WU38 run #40242292478: **5 GETs totais, 3 contratos efetivamente selecionados, 9 candles de preço OHLC 1h** num SQLite TEMP, cobertura completa. Dados TEMP removidos; não houve retenção de mercado, feed comercial, credencial ou trade.
4. WU36/38 CLI local opt-in, com budget por sessão de 2+N GETs (N de 1 a 5) e gravação price-only no SQLite privado; testes offline **692** na CI #40242225054 e CI pós-merge #40242283400 SUCCESS. Não executado em VPS/produção, nem backfill contínuo real.

**Não aceitar J1 #2 como concluída** até evidenciar separadamente: (a) registro e point-in-time suficientes ao universo dinâmico inicial Top50 ou tamanho elegível de fato documentado #32; (b) unidade econômica *base/quote* dos candles de uma exchange com evidência do provedor e integridade histórica, não preço×volume bruto ou `volumeQuote` de ticker #36; (c) licença e elegibilidade regional para a finalidade de interface/alertas/distribuição #48; (d) persistência histórica reproduzível com lacunas, custo, slippage, funding, mark-price e liquidação quando chegar J3, sem assumir que três candles resolvam o backtest. Toda nova prova deve declarar instante, fonte, direitos e contrato, separar rede/release/trades e nunca contornar HTTP 403/451.

- **J1/WU39 #125 — contrato Bybit V5 offline:** usar retorno `instruments-info` sintético de UMA linha exata BTCUSDT, status Trading, LinearPerpetual, baseCoin BTC, quoteCoin=settleCoin USDT, no TradFi/prelisting/delivery, launch e tempo V5 coerentes, leverage/tick/qtyStep Decimal; chave point-in-time do registro real BTC/ETH ou v2 expandido. Combinar com `/v5/market/kline` sintético e a função `stage_bybit_linear_kline` existente (3 candles desc UTC, preço/volume/turnover Decimal). Confirmar `volume=base coin`, `turnover=USDT/USDC`, sem `close*volume`, `max_leverage<50` não implica 50x negociável. Rejeitar spot/inverse/linear futures, expiring/prelisting/paused, símbolo divergente, base não registrada, aliases arbitrários, settlement diferente, ST/TradFi/tags/underlying, cursor/múltiplas linhas, skew, stale, revisão futura, candle aberto, gap, NaN/float. `ClosedCandle` nunca produzido, teste sem rede e sem DB. Antes de qualquer live, revisar termos da Bybit e jurisdição/uso, **não disparar API de teste** como efeito de CI. Manter J1 #2/#32/#36/#48 aberta.

## WU39 — Evidência real de integração (não live Bybit)
A PR #126 merged SHA `bb3ecaf02f392bc8a1d06702a412d979b6ef1712` após review no HEAD `dca9326df8d675ea857bcd284470db9cda0875f1`, CI #40243415573 SUCCESS com **706 testes offline**, `compileall` e 12 documentos, pós-merge #40243468762 SUCCESS. Testes de metadados Bybit + parser V5 realizados exclusivamente com fixtures, sem network. O projeto conhece documentalmente unidade de `volume` base e `turnover` quote para linear USDT/USDC mas ainda carece de contrato de direitos e coleta real. NÃO aceitar dados Bybit como `ClosedCandle` financeiro, nem marcar #36 Kraken resolvida, #48 direitos comprovados, #32 Top50 pronto ou #2 J1 concluída.

- **J1/WU40 #128 — dYdX v4 BASE/USD conformance:** testar offline schema de market map `BTC-USD` status `ACTIVE`, registro real BTC point-in-time e candles com `startedAt` UTC, `resolution=1HOUR`, OHLC Decimal com `baseTokenVolume`/ `usdVolume` NÃO USDC, trade count coerente, 3 candles contíguos/fechados, até 6 rows brutos. Rejeitar TradFi, float/NaN/bool, duplicata/gap, candle atual, fetch/decision reversos, registro expirado, erro HTTP403/418/429/451, redirect, host fora do allowlist, JSON com chaves duplicadas, tamanho >128KiB e falta de double opt-in. Workflow issue #128 owner-only pós-merge, nenhum GET em CI. Execução real (2 GETs no máximo) deve registrar apenas hashes/contagens/status; HTTP200 não prova autorização de redistribuição nem `ClosedCandle`; jamais substituir unilateralmente a Kraken ou usar USD dYdX como USDC. BitMEX descartada por encerramento 2026-09-23.

- **J1/WU41 #130 — 24/72 horas de Kraken preço-only:** validar offline default 3 e opções inteiras 24/72, rejeitar 0/1/2/73/float/bool/string antes de rede/disco; o mesmo `KrakenPublicReadOnlyResearch` deve requisitar janela `[top - (N+1) horas, top - 1 hora)` com `to` inclusivo corrigido e fechar exatos N candles 1h. Testar replay cross-session, conflito/rollback, partial gap recusado antes de criar DB, as-of impede leitura antes de captura, `price_quality.complete` só com todos N e recibos, ausência física de volumes e tabela `ClosedCandle` canônica vazia, CLI `--price-hours` opt-in sem rede por default. Após CI/review/merge, **somente 1 owner-run #130** com N=24, um contrato BTC e até 3 GETs, SQLite TEMP descartado. Resultado só contagens/status, nenhum OHLC/volume bruto; não significa amostra histórica suficiente para backtest financeiro ou direitos de redistribuição.
\n- **Evidência REAL WU41 #130 registrada em 26/10/2026 UTC:** owner-only run #40247946123/job #121333418424 SUCCESS após merge da PR #131, 3 GETs públicos Kraken, janela histórica de 24 barras 1H BTC completamente fechadas, `price_window_complete=true`, `price_candles_in_window=24`, SQLite privado TEMP descartado, sem preço/volume em log. A extensão máxima de 72 horas tem APENAS evidência de testes offline; não declará-la feed live homologado. Esse sucesso de cobertura **de preço** não comprova base/quote candle, funding, liquidação, TCA, mercado histórico Top50 ou licença pública/comercial. Dados dYdX WU40 não fornecidos (run #40247448362 restringiu candles).\n

- **J1/WU42 #133 — integração CandleFeed Free candidata e INATIVA:** contrato offline com `status=ok`, BTCUSDT origem Binance, 24 OHLC 1h fechados UTC, registro BTC as-of, `volume` Decimal BTC e `quote_volume` Decimal USD normalizado (NÃO venue-native USDT), contagem/paginação sem cursor, precisão `decode_public_market_json_exact` inclusive nanos de casas decimais, candles sem gap/duplicata/NaN/float/bool, OHLC plausível, volumes coerentes. Transporte fake URL allowlist HTTPS, apenas 1 GET após **duas flags e `CANDLEFEED_API_KEY` privada**; sem rede/chave em CI ou por default; negar HTTP401/403/418/429/451 sem retry e redirect/proxy, corpo >128KiB ou JSON duplicate keys, não ecoar chave/URL sensível/preços/volumes. Nenhuma autenticação real de origem, contrato de Binance, rights upstream, funding/fees, `ClosedCandle` ou PnL foi homologada. Gate externo: conta criada voluntariamente e secret privado, só então avaliar teste real de 24 barras. Não configurar GitHub secret ou executar chamadas reais nesta PR.

- **J1/WU43 #135 — prova de sessão SQLite atômica e compatibilidade:** em DB existente com página ETH previamente gravada, nova captura de BTC+ETH+SOL deve falhar quando ETH conflita e deixar **0 snapshot novo/0 preços BTC novos/0 recibos BTC novos**, preservando dados ETH anteriores. Testar conflito de `UniverseSnapshot` na mesma chave primária com quote_volume diferente e nenhuma alteração de pages; rejeitar page duplicada, >5 pages, símbolos fora do universo, timestamps/janelas dissonantes antes de conexão; validar replay de 3 símbolos em duas sessões com inserção 9→0 e mesmo primeiro timestamp, APIs individuais `save_universe_snapshot` e `commit_price_only` compatíveis; simular SQLite file 0600 no diretório privado. Execute unittest offline e docs/compileall na PR #136, sem feed externo ou migrations. CI verde e squash sem produção não significam J1 pronta: volume/rights/Top50 externos ainda pendentes.

- **J1/WU44 #138 — Bybit REAL sob gate de origem:** teste OFFLINE com opener injetado para exatamente 1 GET instruments BTCUSDT e, só após `LinearPerpetual Trading` com registro BTC positivo, 1 GET klines `interval=60,limit=3,start/end` UTC; garantir Kline newest-first e unidades distintas BTC BASE e USDT QUOTE via parser WU39. Cobrir HTTP401/403/418/429/451, retCode10009/10024, sem retry nem proxy/redirect ou fallback de host, status suspenso/TradFi/inverso, contrato de outra base, candle com lacuna/duplicata/float/NaN, body >128KiB, JSON com chave duplicada, clock >30s, registry futuro/expirado, sem flags não há rede. Testar workflow proprietário na issue #138 e segredo ausente. CI offline com unittest/compileall/12 docs, revisão HEAD exato; **após merge**, no máximo UMA execução real 2 GETs pela owner, registrar SHA/contagens/status (preços e volumes nunca no log). A origem Bybit não é Kraken; sucesso de 3 candles não autoriza `ClosedCandle`, trading, Top50 histórico, uso comercial/publicação ou conclusão J1 #2. IP dos EUA pode receber HTTP403 segundo guia oficial, não repetir ou contornar.

- **Evidência REAL WU44 #138 — 26/10/2026 UTC:** CI código #40257293302 SUCCESS (760 testes offline, 12 docs, compileall), CI pós-merge #40257371491 SUCCESS, **owner-run #40257405663 FAIL-closed** no primeiro e único GET Bybit V5 `BTCUSDT instruments-info` com `bybit_access_or_region_restricted_no_retry`. Nenhum candle solicitado, nenhuma observação BASE/QUOTE real, zero trades/credenciais/preços/volume persistidos ou logados. Não repetir nem contornar; o código HTTP exato NÃO foi registrado. Isso não rejeita a semântica documentada volume BASE/turnover QUOTE da Bybit, mas mantém disponibilidade/rights não homologados. A matriz comparativa em `docs/J1_SOURCE_GATES.md` passa a orientar decisões: próxima ação depende de prova da unidade econômica `Kraken trade.volume` PF_ via fonte primária, identidade cripto ampla point-in-time e licenciamento de destino público (#36/#32/#48); CandleFeed Free só se o titular autorizar conta/secret privado. Não inferir top50, PnL financeiro ou produto pronto.


## J1/WU45 — integridade da matriz operacional de fontes
A validação documental `python3 scripts/check_docs.py` exige agora **13 documentos**, incluindo `docs/J1_SOURCE_GATES.md`, com verificação de marcadores negativos de J1 #2 e bloqueios #32/#36/#48. O unittest `tests/test_source_gates_docs.py` executa o checker offline em cópia temporária e deve rejeitar matriz ausente ou remoção de marcadores. O checker é lexical, não verificador de licenças, fonte primária, estado real de APIs ou prova de volume. Nenhuma alteração em `ready_for_live_top50`, `ready_for_canonical_ohlcv`, `ready_for_public_market_data_release` ou operações reais.


## J1/WU46 — registros de identidade versionados
Exigir hash SHA256 canônico, entradas v2 preservadas por igualdade, duas origens independentes XMR/ETC/ZEC, causalidade `as_of` antes e depois de `1792982418000`, versões explícitas `btc-eth`, `expanded-10`, `expanded-13`, invalidar variantes arbitrárias, e prova offline de que registro v3 com lista vazia de instrumentos não gera contratos fictícios. Testes sem rede; não confundir 13 referências cripto com 13 futuros perpétuos Kraken elegíveis, cobertura Top50 histórica, direitos de market data ou unidade `trade.volume`.


## J1/WU47 — Binance/Bybit como candidatas de execução manual (26/10/2026 UTC)
O Product Owner informou que tem contas na Binance e na Bybit. **Isso não é evidência de acesso a futuros, habilitação regional de API, qualidade de OHLCV, alavancagem, ou autorização para usar credenciais.** Ambas são **candidatas**, nenhuma foi selecionada. O produto mantém execução **manual**, sem endpoints de ordens, chaves ou conexão à conta. Fonte de pesquisa não precisa coincidir com a venue de eventual execução, mas um sinal só poderá ser considerado executável após reconciliação de preço, símbolo, contrato, quote/settle, lot/step/min notional, funding, taxas, liquidez, limites de risco e disponibilidade na venue específica. Kraken price-only é pesquisa auxiliar e não certifica Binance/Bybit.
Binance USD-M já tem adaptador/fixtures offline, mas o run real anterior foi bloqueado HTTP451 (#19). Bybit linear V5 possui parser documentado de volume BASE/turnover QUOTE em USDT/USDC, porém o único run real foi restrito no primeiro GET (WU44, 0 candles). Não repetir nem contornar restrições. O relatório `scripts/j1_readiness_report.py` distingue as duas candidatas com flags `account_access_verified=false`, `live_signal_approved=false`, `manual_plan_approved=false`, `order_execution_enabled=false`. Essa enumeração não concede direitos de dados, não escolhe venue nem homologa J1 #2, #32, #36 ou #48. Custo adicional R$0; sem credenciais, dados de conta, ordens, deploy ou feed público.


## D77 — aceite obrigatório para execução AUTOMÁTICA (produto final)
A alteração do Product Owner exige entradas e saídas automáticas em futura venue Binance USD-M ou Bybit V5 linear. Fase 1: testes offline, `offline_paper` default, 0 POST, 0 ordens reais, testes referenciais para estratégias, tipos/quantidades e replays. Fase 2: estado de intenção, ack incerto (timeout não implica falha), deduplicação, fills parciais, restarts, negociação de parciais `INITIAL_POSITION/REMAINING_BALANCE`, proteção reduce-only apropriada por venue, risco de liquidação, 50x limitado por tiers, fundings/taxas/slippage e kill-switch que não cancela proteção indiscriminadamente. Fase 3: simulação prospectiva e testnet apenas após consentimento/acesso; comparação fora da amostra, stress, falhas de rede, auditoria, operações em aberto e reconciliação. Fase 4 **distinta**: autorização explícita do PO para ativação de contas/credenciais e `live` após gates de risco, dados, compliance e release. A decisão D77 não concede essa autorização. Nenhuma taxa de acerto ou CI isolada comprova lucratividade.

`docs/AUTOMATED_EXECUTION_SPEC.md` integra a documentação obrigatória do projeto e o checker offline verifica marcadores de bloqueio, modos e controles essenciais; não confundir checagem textual com testes financeiros.


## J4/AUTO1 #149 — regressões de máquina de estados PAPER
Testes offline exigem: estados PENDING/ACKNOWLEDGED/UNKNOWN/PARTIALLY_FILLED/FILLED/CANCELLED/REJECTED com ACK != fill; UNKNOWN nunca tratado como rejeição/retry; evento FILL simulado explícito após timeout; duplicata com ID e payload exatos não duplica quantidade, reutilização divergente falha; overfill, evento fora de ordem/instante, rejeição após fill, alteração indevida de saldo REDUCE_ONLY, floats/NaN, side incompatível e event list mutável rejeitados. Replay deve ser determinístico, no máximo 512 eventos e sem rede. Limites de **não** homologação: nenhuma garantia de idempotência persistente/restart real, confirmação de exchange, contrato verdadeiro, precisão de lotes, PnL ou direitos; 50x e alocação real seguem sujeitos a RiskGate. Execução live bloqueada, testnet sob gate próprio.


## J4/AUTO2 #151 — testes de diário PAPER persistente e recuperação
CI deve testar reserva idempotente depois de fechar/reabrir SQLite; bloqueio de segunda OPEN com `fixture_signal_id` idêntico (também outra venue), inclusive após `UNKNOWN`; ACK sem FILL, resolução somente por evento explícito, fill parcial + cancelamento e replay idêntico sem aumento de quantidade nem cursor. Evento conflitante, retrodatado, acima do volume, no futuro ou checkpoint regressivo devem falhar antes do commit. Teste injetado de falha durante a **segunda inserção** comprova rollback conjunto de eventos e checkpoint com reabertura posterior. Testar arquivo de schema alheio, versão incompatível, corrupção de payload/digest, concorrência de reservas, Decimal/UTC e ausência de rede. `python3 -m unittest discover -s tests -v`, compileall e checker de 14 documentos obrigatórios; gates de release, direitos e 50x reais não mudam. Confirmar SHA da PR e CI antes do merge.


## J4/AUTO3 #153 — testes offline de preflight PAPER
Exigir que OPEN simulada seja recusada quando: kill-switch, ordem UNKNOWN, limite de pendências, perda diária, notional/exposição ou feed obsoleto. A idade exata no limite é válida, +1 ms não; look-ahead, quote incorreta, símbolo/venue divergentes, floats, NaN e flags booleanas falsas em string não são aceitos. REDUCE_ONLY durante pausa é **apenas plano PAPER**, sem stop real. Testar fronteiras, imutabilidade e `approved_for_live_use=false`. A CI de unittest, compileall e 14 docs não atesta margem, alavancagem 50x, PnL, liquidação, direitos ou acesso real.


## J4/AUTO4 #155 — aceitação de ledger de reservas PAPER
Verificar em CI offline: (1) posição nasce apenas de FILL real **no fixture**, não ACK, UNKNOWN ou abertura parcial não terminal; quantidade inicial igual à soma de fills e plano PRE1 versionado; (2) restrições `filled + reserved <= initial - runner_floor` e por tranche, incluindo três realizações 50/60/70% com remanescente 6%; (3) duas reservas concorrentes de 60% sobre uma posição de 100% não são ambas aceitas; (4) UNKNOWN mantém reserva, parcial+cancel libera somente parte pendente e permite replace apenas do restante; (5) evento conflitante, duplicado em outra ordem, fora de ordem/futuro ou overfill reverte a operação inteira sem alterar checkpoint; (6) crash simulado entre inserção do ID de ordem e atualização da posição causa rollback; (7) re-registro após restart não apaga fills posteriores, payload/índice com hash alterado e schema J4/AUTO2 antigo são recusados; (8) todos os flags de execução real seguem falsos e nenhuma rede é acessada. Rodar `python3 -m unittest discover -s tests -v`, `compileall` e checker 14 docs. Não inferir homologação financeira, sinal validado ou licença de dados por testes de conservação PAPER.

**Regressão de precisão AUTO4:** testar `synthetic_lot_step_units=2` com targets 50/30/14, negar intenção 5,5 e fill 1, aceitar fill 2. Rejeitar passo fracionário incompatível com 100 unidades; sem tickSize de preço (não há preço no PaperOrderIntent). Esta restrição PAPER não comprova mínimos/step/tick de exchange real.


## J4/AUTO5 #157 — ensaio de fluxo automático inteiramente offline
Validar a CLI `python3 -m scripts.demo_automated_paper_cycle` com stdout JSON determinístico e ordenado para dois candidatos independente Binance USD-M/Bybit V5. Cenário usa mark `2` e quantidade `100` inteiramente inventados, sem dados de mercado/conta. Verificar: risco `open_allowed_paper_only` não habilita live, ACK não vira FILL, abertura confirmada por evento FILL, 50/60/70% restantes produzem fills 50/30/14 e runner 6, UNKNOWN do segundo exit exige FILL explícito, persistência após restart mantém quantidades, sem ROI/retorno/custos inventados, sem rede ou credenciais. Entradas de venue não enum rejeitadas e `orders_sent=false`. CI unittest/compileall/14 docs; diferencia demonstração offline, backtest financeiro e paper trading prospectivo (os dois últimos ainda NÃO aceitos).


## J4/AUTO6 #159 — preflight persistido e reserva sem janela de corrida
Critérios offline: primeira OPEN em journal vazio pode receber apenas `allowed_for_paper_only` com recibo PAPER; segunda OPEN é negada no limite pendente mesmo que cliente alegue 0; UNKNOWN armazenado bloqueia via razão própria após restart e não é convertido em rejeição; PARTIALLY_FILLED continua pendente até FILL/CANCEL. Após terminal, outra OPEN de **sinal distinto** pode ser avaliada, mas mesmo sinal/intent não é reautorizado. Kill-switch/perdas/feed obsoleto e afirmações de risco **mais conservadoras** continuam bloqueando. Inserção e preflight em um BEGIN IMMEDIATE com teste de duas threads, uma aceitação no limite 1; corrupção do payload/índice `effect` não pode esconder OPEN; REDUCE_ONLY legítima não conta como OPEN. Testar que demo J4/AUTO5 agora usa método atômico e ainda entrega 50/30/14, runner6 e `orders_sent=false`. Executar full unittest offline, compileall e 14 docs, review SHA/CI antes de merge; isso não atesta provedores/estratégias/ordens reais.


## J5/PRE1 #161 — teste do painel offline simulado
Verificar `web/paper-demo.html`: doctype/idioma pt-BR, viewport mobile, breakpoints <=640/790, estrutura de heading, foco visível, banner `SIMULADO`, nenhum `script`, `iframe`, `form`, `button`, `input`, tracker/CDN, `href/src/action` nem recursos remotos; CSP `default-src/connect-src/form-action/frame-src none`. Números `data-metric` 100/94/6 e três linhas `data-step` 50/30/14 devem coincidir com `simulate_automatic_paper_cycle(PaperVenue.BINANCE_USDM/BYBIT_V5)`, ambos live falso. Testar avisos de PnL indisponível, posição fictícia, UNKNOWN reconciliado e gates J1/J2/J3/J6. CI unittest/compileall/14 docs; verificação visual local em celular/navegador é parte de futura homologação J5 (não atestar screenshot ou acessibilidade WCAG completa sem evidência).


## J5/PRE2 #164 — contrato versionado e exportação offline da UI
Testar `make_paper_snapshot` e `render_paper_dashboard`: aceita somente envelope `paper_dashboard_snapshot_v1`, duas candidatas distintas com `synthetic_fixture_only`, `orders_sent=false`, `approved_for_live_use=false`, `live_trading_authorized=false`, `real_financial_pnl_available=false`, fontes explicitamente inventadas e contrato/símbolo da fixture. Rejeita campos extras (incluindo PnL/chaves), tipos boolean/string alternativos, NaN, infinidade, número malicioso/unbounded, venue repetida, divergências entre cenários, ACK/UNKNOWN não preenchido, quantidades/fills sem conservação e percentuais inconsistentes com `plan_synthetic_partial_exits`. Exportação de variante fictícia coerente (200 unidades, fills 100/60/28, runner 12) deve atualizar **todos** campos/resumos/cards/tabela sem números anteriores; marcador ausente/duplicado no template falha. Garantir HTML sem scripts/form/links/rede e com CSP, idioma, foco e media queries. CLI `--format html|json` não aceita `--input`, stdout determinístico, criação exclusiva de arquivo novo e não sobrescrita. Unittest completo, compileall e validação documental; ainda pendentes QA visual em dispositivos e acessibilidade manual, dados reais e J5/J6.


## J5/PRE3 #166 — viewport e acessibilidade da interface PAPER
Regressões offline: um único link interno `href="#conteudo-principal"` é o primeiro tabbable, `main` possui `id=conteudo-principal` e `tabindex=-1`; tabela de saídas tem `role=region`, nome acessível, `tabindex=0` e dica ligada por `aria-describedby`; renderer rejeita CSS `@import`/`url()`, URL externa/asset, formulário, handler e qualquer segundo link ou link diferente. Não comprometer números sincronizados J5/PRE2 nem a CSP.

Auditoria opcional/CI com Chrome/Playwright local: larguras 280, 320, 375, 390, 768 e 1280px, sem overflow horizontal do documento, sem recorte/overflow de cards/cabeçalho, banner SIMULADO visível, foco real ao pressionar Tab, Enter no link de salto, setas do teclado na tabela rolável e contraste >=4,5:1 de amostras de texto normal. Interceptar e vetar qualquer request externo; PNG full-page e JSON por largura como evidência de runner, `orders_sent=false`. Os screenshots precisam de revisão manual para homologação visual; métricas automáticas não equivalem a leitor de tela físico, WCAG integral ou aceitação J5. Gates usuais: 14 docs, Python compileall e unittest completo, revisão SHA/diff, CI e browser QA verde antes de merge sem produção.

**Critério visual acrescido após captura real PR #167:** em largura <=420px, os quatro passos do fluxo devem ocupar **uma coluna**, com o rótulo redundante do cabeçalho oculto; o QA Chrome deve conferir número de trilhas CSS e visibilidade do rótulo. Capturas iniciais de 375/390px apresentavam duas colunas estreitas, legíveis mas densas, então houve alteração de CSS e teste de regressão. O relatório/screenshot após esse commit deve ser refeito no HEAD final antes do merge.


## J5/PRE4 #168 — inspeção RO de posição PAPER persistida
Verificar no unittest que `inspect_paper_position(path, fixture_id)`: abre SQLite já existente em `mode=ro` (não usa o construtor gravador), não altera bytes/digest/tabelas; arquivo ausente não é criado, symlink, `:memory:`, URI, schema AUTO2 no lugar de AUTO4, schema/version desconhecido, tabela extra, posição desconhecida, payload SHA adulterado são recusados. Cotejo opcional com journal AUTO2 em modo RO compara intenção/filenames diferentes e eventos de abertura exatos; corrupção ou mismatch devem falhar, sem modificar o segundo arquivo. Em posição de 100 unidades com FILL 20/50 e UNKNOWN posterior, saída obrigatoriamente mostra `filled=20`, `reserved=30`, `confirmed_remaining=80`, `unreserved=50`, piso runner 6, sem inventar cancelamento/fill; após CANCELLED posterior, `filled=20`, `reserved=0`. Testar leitura após restart, seleção de uma entre duas posições/venues distintas, inventário de campos JSON v1 sem PnL, exportação HTML sem JS/network/ordens, tabelas com foco, escape e recusa de template alterado, saída exclusive-create, ausência de `--input`, rede e credenciais. Rodar unittest completo, compileall, checker 14 docs; Chrome QA real da nova página em 280/320/375/390/768/1280px, métricas 100/20/30/50/80/6, UNKNOWN destacado, overflow e foco. Revisar evidências PNG/JSON; não afirmar QA/CI verde antes de sua conclusão. Avaliação WCAG/leitor de tela físico e integração com corretora permanecem gates futuros.

**Regressão PRE4 após a primeira CI:** a tag time deve usar marcadores únicos checkpoint_iso (atributo datetime) e checkpoint (texto), impedindo duplicação silenciosa. O HTML traduz REMAINING_BALANCE para "saldo restante", mas mantém o enum original no JSON. Revalidar Python e Chrome no último HEAD.


## J5/PRE5 #170 — múltiplas posições PAPER em snapshot RO único
Testar seleção explícita de 1–128 IDs `fixture_...` distintos, sem wildcard, `--all`, conta implícita ou listagem; preservar ordem escolhida e rejeitar duplicatas, ID inexistente e banco com posição corrompida sem emitir saída parcial. Hash e conteúdo SQLite devem permanecer inalterados. Quando uma escrita concorre no journal SQLite em WAL depois da primeira leitura, todas as posições selecionadas devem refletir o mesmo checkpoint anterior, e a leitura posterior observar o avanço novo. Testar venues/símbolos distintos sem consolidar quantidades; JSON v1 e HTML devem expor campos por posição, contagem de UNKNOWN/PENDING e avisos de inexistência de PnL e negociação. Exportação local HTML/JSON sem `--input`, sem network/JS/form/ordens, sem overwrite, com acessibilidade PRE3. Chrome em 280, 320, 375, 390, 768, 1280px deve validar dois cartões, UNKNOWN atribuído somente à segunda posição, banner SIMULADO, nenhum overflow global/request e navegação de teclado. Unittest Python completo, compileall, 14 docs, verificação de SHA/diff e QA real antes do merge. Testes não legitimam carteira financeira ou trading.



## J2/PRE2 #172 — testes da hipótese causal, sem valor preditivo alegado

Conferir manualmente caso LONG: seis candles sintéticos, ATR(2) no índice 1=20, índice 2=11, índice 3=6,5, índice 4=4,25; média baseline=15,5, média recente=5,375, sem incluir o ATR do candle de rompimento índice 5; fechamento 105 supera máxima anterior 102, EMA e razão de volume 50/10=5. Caso SHORT espelhado: fechamento 95 abaixo de mínima anterior 98, EMA e volume=5. Equaldade com barreira não é rompimento. Exigir abstenção quando falta warm-up, ATR zero/baseline não verificável, compressão fora do limiar ou volume insuficiente; cooldown explícito preserva ordem temporal dos candidatos e não define tamanho financeiro. Testar causalidade com extensão de candle futuro e alteração do futuro sem afetar prefixo, vela ainda aberta/sem margem de fechamento, lacuna, duplicata, mistura de venue/qualidade, bool/float/NaN, thresholds inválidos, reprodutibilidade Decimal sob diferentes contextos globais e ausência de rede/ordens. `SyntheticEntryResearch` não pode ser promovido a trading ao ajustar config. J1 e J2 continuam NÃO homologadas; nenhum backtest J3, edge ou lucro comprovados.



## J3/PRE3 #174 — divisões walk-forward temporais, sem backtest financeiro

`synthetic_walk_forward.py` reutiliza `validate_synthetic_closed_candles` de J2/PRE1 (exclusivamente `synthetic_fixture`, UTC, grid contíguo, fechamento mais margem de segurança) e cria folds com índices **[train_start, train_end)**, **[gap_start, gap_end)** e **[test_start, test_end)**. Configurações `train_bars`, `gap_bars`, `test_bars`, `stride_bars` são **todas explícitas**; `stride_bars >= test_bars` impede sobreposição de testes entre folds. A **última vela do treino + close_safety_ms** deve estar disponível antes do início do teste. Um gap de zero barras com segurança de fechamento de 1.000 ms é recusado para candles contíguos; sem safety (0), a fronteira close+0 < test-open pode ser válida. Sem janela inteira ou >512 folds: recusa explícita, sem inventar/pad parcial. Exemplo com 12 candles, train4/gap1/test2/stride2 => treino [0,4), gap [4,5), teste [5,7); treino [2,6), gap [6,7), teste [7,9); treino [4,8), gap [8,9), teste [9,11), sobra 1 vela sem contá-la no OOS. Tests devem cobrir transformação/replay, amostra futura mesmo se fora dos folds, fontes misturadas, gaps, sobreposição, adversarial e rede zero.

Esse plano não treina nem avalia parâmetros ou estratégias, não fornece labels/retornos/métrica, não faz backtest J3, não comprova purga de **labels com horizontes sobrepostos** ou validação fora da amostra real; dados/licenças J1 e risco financeiro permanecem exigidos. `financial_backtest_approved=false`, `out_of_sample_results_validated=false`, `approved_for_live_use=false`.


## J3/PRE4 #176 — purga/censura causal de horizontes sintéticos

Para cada fold da PRE3, um candidato na barra `i` com horizonte positivo `h` só forma rótulo observável na barra `i+h`. Uma candidata de treino permanece apenas se `i+h < test_start` e `close[i+h]+close_safety_ms <= test_first_open_ms`; caso contrário deve constar em `purged_train_indices`. Uma candidata OOS só conta se `i+h < test_end`; as demais devem constar em `censored_oos_indices`. Horizon fixo é declarado antes, inteiro 1..10000, sem defaults de otimização. Com PRE3 de 12 barras (train 4/gap 1/test 2/stride 2), h=1 mantém treino (0,1,2), (2,3,4), (4,5,6), purga (3),(5),(7), OOS (5),(7),(9) e censura (6),(8),(10). h=2 em teste de 2 barras deve falhar sem OOS elegível. Revalidar plano completo e candles antes do mapeamento, testar sem rede e sem permissões de ordens. Essa censura NÃO é execução de avaliação OOS, não impede dependência entre eventos dentro de cada teste e não valida desempenho.


## J3/PRE5 #178 — replay causal e observação ex-post

Validar PRE3 e PRE4 novamente antes de cada replay. Processar **somente** `oos_indices` purgados, limitado a no máximo 512 índices; avaliar a hipótese A J2/PRE2 com `candles[:i+1]` e decisão em fechamento + margem; proibir qualquer acesso ao candle `i+h` até depois da emissão do candidato. Observar direção posterior com três categorias de mudança de fechamento (`aligned`, `contrary`, `unchanged`), sem inferir operação, fill, stop, preço executável, custos, alavancagem, retorno monetário ou taxa de sucesso representativa. Testar fixture LONG índice 5 a 105 com futuro 111, SHORT índice 5 a 95 com futuro 90, mutação somente da barra 6 sem alterar o candidato da barra 5, empate, abstinências e ausência de rede. Verificar que o motor recebe prefixos de comprimentos 6, 8 e 10 nos três folds de referência e `decision_at=close[i]+1000ms`, e que qualquer plano ou fonte incoerente recusa antes de calcular. A configuração é declarada, mas não foi otimizada nem pré-registrada; métricas de lucro/OOS e resultado real continuam NÃO validados.

## J3/PRE6 #180 — cenários financeiros condicionais offline

Testar LONG/SHORT com preços de fixture explícitos, custos/funding positivos e negativos, perda de liquidação declarada, precisão Decimal e replay determinístico. Candle com níveis simultâneos precisa de múltiplas ramificações; cenário sem saída/perda, funding sem proveniência/moeda/sinal, identidade divergente ou ausência de barreira deve recusar antes de gerar resultado. Não testar inferência de fill, rentabilidade, execução, dados reais ou autorização de ordem: o output é cenário condicional, não backtest financeiro.



**Regressões obrigatórias de review PRE6:** rejeitar nocional de custo diferente de entrada/saída × quantidade, lado ou entrada diferentes do plano PRE1, barreira não atingida, liquidação sem nível de liquidação declarado, duas cópias de TARGET fingindo cobrir TARGET+STOP, timestamp de saída fora da vela de primeiro toque, origem ou intervalo inconsistentes, moeda sintética vazia e quantidades/contagem excessivas. Um resultado explícito de liquidação pode usar nocional de taxa de saída **somente como hipótese separada**, pois não há preço de fill. Garantir `assumed_barrier` auditável nos resultados. A CI Linux inclui o teste de regressão adicional, não apenas o conjunto original de oito testes.

**Proteção de escala:** perda de liquidação hipotética também respeita os limites financeiros Decimal de PRE2; valores com expoente extremo ou precisão excessiva devem falhar, nunca gerar números enganadores. Flags `net_pnl_verified` e `out_of_sample_results_validated` permanecem sempre falsas, ainda que `conditional_net_quote_units` seja positivo.


## J1/WU48 #182 — contrato de auditoria de arquivos locais Bybit

Testar `LocalBybitCaptureManifest` com 1h/3..72 candles, timestamps inteiros UTC-ms em sequência de até 30 s, versão de registro conhecida **no instante alegado** e duas respostas JSON com retCode/instrumento/kline consistentes. Chamadas a `stage_bybit_documented_linear_pair` e `decode_public_market_json_exact` devem ser as únicas fontes de conversão/validação; duplicata de chave JSON, NaN/float, candle incompleto, timestamps de host futuros, xStocks/TradFi, símbolo/quote divergente, metadados stale ou revisões antedatadas falham. Saída deve ser apenas hash, contagem e identificação de unidades, com todos os flags de autenticação, direitos, Top50, finanças e ordens permanentemente falsos. CLI: sem flag não abre arquivos; com flag só lê três arquivos distintos, regulares 0600 no mesmo diretório privado 0700 (POSIX), fora do GitHub, nunca envia payload; stdout/erros não imprimem preços, caminho ou dados privados; nenhuma persistência e zero rede. Rodar suíte Python completa, compileall, checker 14 docs e CI SHA+Chrome se disparada. Esta tarefa **não** comprova acesso real à Bybit e não transforma arquivos locais em OHLCV autorizado.

## J3/PRE7 #184 — integração temporal offline

Validar a diferença entre `close_safety_ms=0` e 1000, off-by-one da primeira barra elegível, término OOS sem barra futura, plano inconsistente, ausência de premissa financeira, replay determinístico e ausência de rede/ordens. O relatório expõe contagens de sinal, abstenção e ramos sem agregar alternativas como PnL de carteira.

**Regressões adicionais da revisão #185:** criar fold de teste curto (2 barras, horizonte 1) com a próxima vela disponível na série, porém já pertencente ao fold seguinte; é obrigatório abster o evento (não emprestar a vela). Para o caso válido, usar teste de 4 barras/horizonte 3 e safety=1000: sinal índice 5, primeira vela observável índice 7, fim exclusivo índice 9. Cobrir safety=0, SHORT, STOP+TARGET na mesma vela, alvo surgindo apenas após fim do horizonte, entrada financeira timestampada antes do OPEN elegível, entradas extras/ilegíveis, e todos os flags de execução/validação falsos. Executar CI no novo head SHA; o resultado verde anterior não libera commits novos.


## Qualidade #186 — triagem de portabilidade Windows vs POSIX

A execução informada pelo Codex no Windows antes desta revisão contou 947 testes, **23 erros e 3 falhas**, sem logs/tracebacks anexados: é relato, não classificação causal confirmada. Inventário por inspeção do código identifica três classes que invocam coleta privada Kraken com pasta/arquivo 0700/0600: `PrivateLocalResearchTests`, `ResearchSessionAtomicityTests` e `KrakenExtendedWindowTests`. Esses testes de integração foram mantidos integralmente no Linux e marcados `skipUnless(os.name == "posix")` no Windows. Em contrapartida, a preflight de duplo opt-in, limites, recusa de ACL incompatível e os testes de parsers/contabilidade continuam cross-platform. O único teste de symlink de `test_readonly_paper_position` foi separado do teste de rejeição de DB ausente/incorreto, sem ocultar as demais validações. `tests/test_bybit_local_json_audit.py` já isola o único teste POSIX; `scripts/audit_private_bybit_json.py` recusa `os.name != "posix"`. Adicionar job Windows offline à CI, sem provedores, credenciais ou ordens, para obter reprodução real e localizar quaisquer outras falhas; não declarar sucesso antes do run. Não remover nenhum teste financeiro de Windows e não confiar em `chmod` Windows para assegurar sigilo.


**Evidência real de CI Windows #187 (26/10/2026):** primeiro job `windows-offline` da PR no SHA `96cebc1b4a77356fda4cb7cf5b8ea246352eebbf` falhou [run #40348787279](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40348787279): 958 testes, **16 erros, 35 skips**, nenhum FAIL de assert. Os 16 tracebacks mostram `PermissionError WinError 32` no `TemporaryDirectory.cleanup` por arquivos SQLite abertos; foram associados a sete arquivos de testes sem fechamento explícito de conexões temporárias. A alteração `with closing(sqlite3.connect(...)) as con, con:` conserva commit/rollback e garante `close()` ao final. **Nova execução no head `b20fd346dc51df12e23a356167e096f773362b90`: [run #40349432290](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40349432290) SUCCESS em Ubuntu (**958 testes, 14 docs**) e Windows (**958 testes, skipped=35, 14 docs**); QA mobile [#40349432416](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40349432416) SUCCESS. O relatório anterior do Codex de 23 errors/3 failures Windows não foi reproduzido no exato SHA original; a reprodução atual foi verificada e corrigida. Os 35 skips concentram integrações que exigem POSIX e verificação de symlinks; não equivalem a suporte Windows para coleta privada.**


## J4/AUTO7 #188 — aceitação do caminho J2 → risco/diário PAPER

Regressões obrigatórias: LONG em barra atual gera `BUY OPEN PENDING` com zero FILL; SHORT gera `SELL OPEN PENDING`; candidato presente apenas em barra anterior gera abstenção e zero registros. `close_safety_ms` 0/1000 e timestamp antecipado/atrasado devem provar isolamento; não permitir fornecer candles posteriores e retroagir decisão. Verificar `requested_units` como `Decimal` finito/positivo/bounded, configuração/venue/observação/journal tipados, símbolo/quote/venue consistentes. Mark de risco fictício diferente do fechamento J2 deve alterar notional; travas kill-switch, perda, stale, notional, exposição, pending/UNKNOWN devem impedir reserva. Reexecutar o mesmo sinal, alterar threshold ou alternar Binance→Bybit não pode criar segunda OPEN; recuperar posição explicitamente sem retry. Testes sem rede ou credenciais, Windows e Linux, 14 docs e Chrome quando acionado. Nenhuma simulação desse conjunto comprova fill, rentabilidade, direito de market data, contrato real, alavancagem 50x ou autorização live.

## J4/AUTO8 #190 — saúde/proteção de FILL PAPER

Validar journals vazios independentes; OPEN FILL sem posição; posição sem FILL correspondente; evento/payload/checkpoint adulterado; duplicidade; e OPEN+posição com identidade/eventos iguais. O último caso deve declarar `PROTECTED_HYPOTHETICAL_ONLY`, `native_stop_verified=false` e ainda bloquear uma OPEN nova com `paper_open_unverified_protection`. A integração AUTO7 deve bloquear FILL antigo que já não é pending, preservando REDUCE_ONLY. Executar em Linux e Windows, sem rede/credenciais, e confirmar que o recibo não autoriza live nem ordem real.


**Regressão de concorrência AUTO8 adicionada após review:** injetar, deterministicamente, um evento FILL por outro escritor do journal **imediatamente antes de a tentativa de reserva obter o lock**. A antiga sequência auditoria RO→transação de reserva considerava saudável o estado anterior e podia admitir uma segunda OPEN; a versão corrigida avalia saúde **dentro** da transação, deve responder `paper_open_health_denied_paper_open_unprotected`, criar zero novas OPEN e manter os hashes/eventos intactos. Também cobrir FILL parcial, par de abertura/posição com eventos diferentes, índice de posição órfão, esquema/versão adulterados, sem ampliar suporte live nem esconder falha com skip Windows. Preservar 14 docs, CI Linux/Windows/Chrome no SHA final.


## J4/AUTO9 #192 — regressões de encerramento seguro

Testar OPEN FILL e saída REDUCE_ONLY terminal com fill integral, saldo `Decimal` zero, relatório FLAT e nova intenção PAPER sob risco; reprocessamento/restart sem dupla reserva. Testar uma unidade residual, runner >0, pending/UNKNOWN de saída, uma posição flat e outra ainda ativa, REDUCE_ONLY independente não resolvido, alteração de evento/índice, timestamp e checkpoint futuros, kill-switch mesmo após flat, replay determinístico e ausência de chamadas de rede/ordens. O auditor em separado é apenas diagnóstico; no runner AUTO7, usar a versão sob lock AUTO2. Verificar `closed_flat_paper_only` sem expor real PnL ou native stop, CI Linux/Windows e Chrome, compileall e 14 documentos no SHA final.


## J1/WU49 #194 — testes de paginação Bybit e proxy sem unidade comprovada

Testar em fixtures sintéticas: duas páginas e cadeia `None -> cursor -> ""`; falha para first-page-only, cursor repetido, página extra, duplicatas, captura desordenada/antiga/futura e tickers ausentes/duplicados. O filtro reaproveita o validador positivo Bybit com registro datado, recusa TradFi, pré-listing, status inelegível e quote USDC na classificação de contratos USDT. `turnover24h_raw_unverified` e `volume24h_raw_unverified` precisam ser strings `Decimal` finitas, sem NaN, float, unidade presumida ou conversão USD; zero é excluído do ranking, empate determinístico por símbolo. Testar explicitamente `ticker_turnover_unit_verified=false` e `ticker_volume_unit_verified=false` mesmo com dados estruturalmente válidos. Limitar recursos a 20 páginas, 1000 contratos/página, 10.000 instrumentos/tickers e máximo de 50 posições no ranking numérico. CI Windows/Linux, 14 docs, compileall e QA mobile Chrome no HEAD exato. Nenhuma asserção de acesso real, captura completa da exchange, licença, disponibilidade de mercado, Top50 histórico ou ordens.


## J1/WU50 #196 — regressão de escopo das unidades de ticker V5

`scripts/j1_readiness_report.readiness_snapshot` deve exibir **dois** contratos distintos: `bybit_quote_currency` com evidência documental offline, e `bybit_ticker_24h_units` com estado `blocked` e issue #196. Exigir `ticker_turnover_unit_verified=false` e `ticker_volume_unit_verified=false` para o candidato Bybit mesmo quando uma fixture ou documento paralelo apresenta quote USDT, Kline BASE/QUOTE ou legenda de UI `24H Turnover(USDT)`. Mutação em retorno anterior de JSON nunca altera o próximo snapshot; `ready_for_live_top50`, `ready_for_live_order_execution`, direitos e ordem real continuam false. `scripts/check_docs.py` e `tests/test_source_gates_docs.py` devem impedir remoção inadvertida dos marcadores da diligência J1/WU50. Testes Linux/Windows, `compileall`, 14 docs e QA Chrome no SHA final. Sem prova de unidade do endpoint, não criar normalizador positivo ou converter turnover em moeda financeira.


## J6/PRE1 #198 — critérios de replay incremental de fixture

Executar testes para (1) bootstrap neutro sem escrita, depois breakout LONG/SHORT somente na vela recém-incluída com `PENDING`/zero FILL; (2) vela seguinte sem sinal e contador sem dupla OPEN; (3) repetição da mesma vela, salto de 2, substituição de OHLC ou da escala Decimal em histórico anterior, gap UTC, qualidade não sintética, volume NaN, candle futuro e relógio atrasado/futuro; (4) kill-switch e mismatch da observação, erro de journal e retry seguros; (5) limite de janela/memória, construtor tipado, lock local concorrente, reinício com mesmo sinal bloqueado por índice SQLite; (6) patch de rede lança erro se qualquer acesso ocorrer. Uma exceção não deve avançar checkpoint nem criar intenção; no-signal e risco negado são ticks válidos sem OPEN. Verificar flags falsas de dados reais, STOP, checkpoint durável, prospectivo e PnL. Linux/Windows+Chrome CI e 14 docs no SHA final; nenhuma métrica de lucro ou cobertura de feed se torna homologada.


### J6/PRE2-A #200 — pré-requisito de integridade offline (26/10/2026 UTC)

Foi acrescentado contrato puro de selo determinístico SHA-256 para prefixos sintéticos completos e contexto versionado, com escala Decimal preservada e extensão de exatamente uma barra. É uma preparação verificável para recuperação futura, **não** checkpoint durável, transação conjunta com AUTO2, proteção de exchange, stream prospectivo ou homologação. A issue #200 permanece aberta: próximo passo é integrar cursor e reserva/no-signal na MESMA transação AUTO2, com crash tests e auditoria do schema RO, ou manter fail-closed se inviável. AUTO4 continua sem snapshot atômico cruzado. Nenhuma rede, ordem real, migration produtiva ou custo.


### J6/PRE2-B #200 — cursor transacional de fixture em AUTO2 (26/10/2026 UTC)

O módulo `offline_paper_durable_cursor.py` acrescenta API offline explícita com cursor SHA-256 e inventário de OPENs em metadado opcional do próprio banco AUTO2, sem migração de schema ou produção. Um único `BEGIN IMMEDIATE` verifica prefixo/versão, saúde AUTO8/AUTO9 e risco AUTO6, reserva intenção PENDING e atualiza cursor; no-signal e risco negado também registram progresso. A recuperação compara integralmente prefixo e contexto e rejeita replay, saltos, mudança de venue/quantidade/limites e OPEN legada sem cursor. AUTO4 continua arquivo independente, sem snapshot comum. `OfflinePaperForwardSession` PRE1 permanece in-memory. Nenhuma fonte de mercado real, rede, credencial, execução, deploy ou gasto. PR/CI e fault injection de processo ainda precisam ser validados; não declarar J6 homologada.


### J6/PRE2-C #200 — fechamento de lacunas de teste de recuperação (26/10/2026 UTC)

Adicionada cobertura offline para encerramento real de processo **após commit** com OPEN e cursor persistidos, reenvio da mesma barra recusado, avanço para próxima barra sem nova OPEN, SQLite ocupado sem progresso, inventário de OPEN adulterado, metadado inesperado e arquivo SQLite corrompido. A cobertura anterior já testava interrupção real **antes do commit**. Estes testes são regressões de engenharia PAPER, não prova de durabilidade perante falha de hardware, corretora real ou snapshot AUTO2/AUTO4. PR e CI do SHA final ainda precisam de verificação; issue #200 permanece aberta até aceite. Próxima prioridade após aceite: J1, conforme docs/EXECUTION_ROADMAP.md.


### J3/OFFLINE #208 — regressões metamórficas de custos (26/10/2026 UTC)

Em `tests/test_synthetic_cost_scenarios.py`, novas invariantes sintéticas verificam que aumentar qualquer taxa ou slippage adverso não reduz custos, funding LONG/SHORT é antissimétrico, eventos idênticos duplicados não são cobrados duas vezes e intervalo sem funding não gera custo de funding. Sem cálculo de PnL, preço de liquidação, aprovação financeira, rede ou corretora. As lacunas de intrabar/liquidação/residual ainda exigem inventário separado; não alegar cobertura de #208 completa. Dependência #205 suspensa enquanto PO está somente no celular por aproximadamente 2–3 horas a partir de 26/10/2026 22:04 UTC; não pedir SSH/chaves. Branch `work/issue-208-j3-cost-metamorphic`; CI/PR pendentes de confirmação.


### J3/OFFLINE #208 — barreiras e custos não implicam fill (26/10/2026 UTC)

Dois testes de integração em `test_synthetic_intrabar_barriers.py` mantêm separadas a observação OHLC de STOP/TARGET/LIQUIDATION e a aritmética de custos sintéticos. Custos calculados, inclusive zero, não certificam ordem intrabar, fill, preço de liquidação, PnL ou rentabilidade. A issue #208 continua aberta para cobertura residual e revisão de lacunas; #205 aguarda acesso privado do titular, que está apenas no celular. Branch `work/issue-208-j3-cross-module-invariants`; CI pendente de confirmação, sem ordens/rede/deploy.


### J4/J3 OFFLINE #208 — runner residual em prefixos (26/10/2026 UTC)

Dois testes metamórficos em `tests/test_synthetic_manual_exit_replay.py` verificam conservação `filled + remaining = initial` e piso residual após cada prefixo de fills sintéticos, além da neutralidade de eventos duplicados na reserva do runner. Nenhuma execução real, preço, PnL, funding, ledger persistente ou aprovação financeira. Branch `work/issue-208-j4-residual-metamorphic`; PR/CI a confirmar. #205 continua adiada durante acesso apenas móvel do PO.

## J1/WU53 — teste de aceitação pontual de candles Bybit (27/10/2026 UTC)

O titular reportou execução única da sonda já revisada em `scripts/probe_bybit_private_ohlcv.py`, em sua VPS Hostinger: 2 GETs públicos, BTCUSDT linear perp, três candles 1H totalmente fechados e validados, `status=private_real_bybit_base_btc_quote_usdt_observed`, timestamp de observação `2026-10-27T13:07:29+00:00`; hashes de resposta e registro documentados na issue #213 / `docs/J1_SOURCE_GATES.md`. Não foram guardados preços/volumes, nem obtidas credenciais, nem executadas ordens. Documentação oficial de KLINE: volume BASE BTC, turnover QUOTE USDT, não USD. O mesmo runner em GitHub Actions previamente recebeu bloqueio (issue #138); isso não contradiz o resultado no ambiente-alvo.

**Critério aprovado:** somente conformance mínima de três candles reais fechados BTCUSDT em uma captura owner-run. **Critérios pendentes:** coleta continuada e backfill persistido; proveniência e direitos aplicáveis; staleness, gaps, duplicações, idempotência, ordens temporais, instrumento e status em série histórica; universo Top50 point-in-time com identidade de ativos e unidade do ranking; custos/funding/mark/slippage/liquidação e validação walk-forward/OOS. A saída sanitizada contém hashes, mas os corpos não estão disponíveis para auditoria independente posterior. Mesmo com `verified` no gate de amostra mínima, `ready_for_canonical_ohlcv=false`, `ready_for_live_top50=false` e `ready_for_live_order_execution=false`; nenhuma homologação da J1 ou transação real.

**Testes de regressão do relatório:** `tests/test_j1_readiness_report.py` exige status, ambiente, intervalo, 2 GETs, 3 candles, hashes, flags negativas, conservação da observação histórica do runner restrito e isolamento entre prova de conta privada e prove de mercado público. A revisão desta work unit não executa GET real adicional; CI só offline.

## J1/WU54 #215 — validação adversarial do staging Bybit isolado (27/10/2026 UTC)

`tests/test_bybit_research_storage.py` exige exclusivamente fixture offline: entrada JSON em bytes e manifesto WU48; parser WU39, observações UTC, contrato BTCUSDT/BTCUSDC, BASE e QUOTE não intercambiáveis, Decimal com escala preservada, três candles 1H fechados, isolamento de `ClosedCandle` e das tabelas canônicas. Confere replay determinístico e persistência entre extensões adjacentes, byte-replay idempotente, conflito de bytes/quantidades/captura, sobreposição/janela faltante, origem alegada e registro divergentes, payload malicioso (NaN/chaves JSON duplicadas), lacunas/gaps, barra aberta, metadados stale, limite de 72 candles por captura e limite de consulta de qualidade. Gatilhos SQLite de falha na segunda linha e lock `BEGIN IMMEDIATE` exigem rollback e nenhuma página/candle parcial; corrupção de linha ou digest não pode produzir replay nem qualidade positiva.

**Critérios funcionais:** armazenamento disponível **apenas** quando o software chama explicitamente a API offline com seu próprio arquivo de laboratório, não alimenta `MarketDataStore.commit_candle_page`, J2, PAPER, usuário, testnet/live ou produção. Toda a CI é offline; `compileall`, documentação e testes Linux/Windows/Chrome no SHA exato antes do merge. Mesmo em caso de sucesso de testes, origem pública da fixture não é autenticada; `complete_for_offline_staging_only` significa só ausência de lacuna e integridade local, **não** aprovação financeira. WU53 tem `data_stored=false`, sem histórico real recuperável. Sem rede, credencial ou custo.

### J1/WU55-B — simulação de handoff de captura Bybit para staging (27/10/2026 UTC)

`tests/test_bybit_offline_capture_handoff.py` exercita um **transporte fake local** de exatamente duas respostas JSON sintéticas e URLs de GET imutáveis (instrumento BTCUSDT e janela 1h de 3 candles). O teste integra os contratos reais já existentes `LocalBybitCaptureManifest` e `SQLiteBybitResearchStore.commit_raw_pair`, reconcilia replay e quality_report e verifica que respostas adversariais, ordem de endpoints e orçamento de requisições fail-closed, sem página persistida. O teste bloqueia `urllib.request.urlopen` e `socket.create_connection`; **não existe transporte HTTP implementado nessa suíte**.

**Significado limitado:** demonstra compatibilidade OFFLINE de interfaces, NÃO valida origem, direitos, armazenamento de dados reais, ingestão contínua, J2/J3, Top50, trading ou licença. A aprovação externa para retenção continua bloqueada em D108 e #217; nenhum GET ou deploy no ambiente real foi realizado.

## J3/OFFLINE #208 — níveis hipotéticos de liquidação e ambiguidade intrabar (27/10/2026 UTC)

O arquivo `tests/test_synthetic_liquidation_order_regressions.py` adiciona **cinco regressões adversariais sintéticas** à engine já existente `synthetic_intrabar_barriers`. LONG/SHORT com OHLC tocando simultaneamente STOP, TARGET e nível hipotético de LIQUIDATION permanecem `MULTIPLE_LEVELS_UNORDERED`, mesmo se o fechamento for favorável/desfavorável. Gaps além de STOP e LIQUIDATION registram somente `OPEN_AT_OR_BEYOND_LEVEL`, **não uma ordem de execução ou preço efetivo**. Nível exatamente tocado é `SINGLE_LEVEL_RANGE`, ainda sem fórmula de manutenção/margem. Nenhum cenário prova que liquidação precede target, porque OHLC sem trajetória/tick/mark não permite ordenar eventos.

Reutiliza contratos sintéticos existentes; nenhum motor financeiro paralelo, backtest, chamada HTTP ou mudança de produção. Continuam `intrabar_path_verified=false`, `liquidation_formula_verified=false`, `fill_price_verified=false`, `financial_backtest_approved=false`, `orders_sent=false`. A emissão de PnL, modelagem conservadora de execução e liquidação real seguem fora deste módulo e requerem instrumentos/dados de J1, taxas, funding, maintenance margin e mark; 50x continua parâmetro de pesquisa, não fator de segurança.

## J3/PRE6 #208 — equivalência de exposição entre cenários condicionais (27/10/2026 UTC)

`tests/test_synthetic_financial_scenarios.py` acrescenta três testes de contrato, inclusive mutações independentes em `quote_currency`, quantidade, horário de entrada, entry fee e slippage de entrada. Para um mesmo conjunto de níveis atingidos, STOP/TARGET/LIQUIDATION devem compartilhar **mesma entrada/exposição**; caso contrário, `evaluate_conditional_financial_scenarios` rejeita os cenários antes da contabilidade. Casos LONG de alvo/stop e SHORT de alvo/stop/liquidação; reordenação de alternativas não deve permitir bypass. Mudanças declaradas em preços, tempos e custos **de saída** permanecem válidas e condicionais. Todos os resultados guardam `net_pnl_verified=false`, `financial_backtest_approved=false`, `liquidation_formula_verified=false`. Decisão D109.

O objetivo é comparabilidade econômica de alternativas sintéticas, não inferência de sequência intrabar nem prova de execução. A liquidação permanece perda hipotética explicitamente fornecida, sem mark/maintenance margin/tier real. Não houve HTTP, dados reais, credencial, VPS, trade, licença ou deploy. J1 #2 / direitos de retenção Bybit #217 continuam pendentes.

## J3/PRE6 #208 — consistência do calendário de funding entre saídas alternativas (27/10/2026 UTC)

Regredir LONG/SHORT com TARGET e STOP no mesmo primeiro candle: um settlement anterior à menor saída deve aparecer em todos os ramos com mesmo ID, horário, taxa e fonte, inclusive no ramo de liquidação hipotética. Ausência ou alterações de ID/hora/taxa/fonte falham antes de qualquer `ConditionalFinancialResult`. Nocionais de funding diferentes com premissas explícitas permanecem aceitos e contabilizados como hipóteses diferentes; evento posterior à primeira saída só pertence à posição que ainda estiver aberta. Fronteira temporal exata não infere ordenação dentro da vela. Validar flags `net_pnl_verified=false`, `liquidation_formula_verified=false`, `funding_schedule_verified=false`. Decisão D111. Sem feed real, licença, ordens ou rentabilidade verificada.

## J3/PRE6 #208 — cobertura exata sem duplicação de cenários (D112, 27/10/2026 UTC)

Na mesma avaliação condicional, contar exatamente um cenário por barreira observada. Rejeitar TARGET+TARGET em observação de um nível; TARGET+STOP+TARGET ou STOP duplicado em observação de dois níveis; e duplicação do TARGET em trio SHORT com liquidação hipotética. Permutações legítimas de STOP/TARGET e trio STOP/TARGET/LIQUIDATION continuam válidas. Flags de prova financeira reais permanecem falsas. Testar em CI Linux/Windows/docs/Chrome no SHA final; não inferir peso estatístico da quantidade de ramos.

## J3/PRE6 #208 — entrada não pode ocorrer após o início da vela que tocou a barreira (27/10/2026 UTC)

Regressão de causalidade em `tests/test_synthetic_financial_scenarios.py`: cenários LONG e SHORT, perda hipotética de liquidação e duas alternativas de saída com **mesmo timestamp tardio** devem falhar se `entry_at_ms > first_candidate_open_time_ms`, mesmo que `exit_at_ms` caiba na vela e a entrada seja igual entre ramos. Entradas no limite exato da abertura ou anteriores continuam válidas. Verificar que a guarda PRE6 precede a contabilidade de custos; não alterar testes de stop/target, idempotência ou funding. Decisão D110. São fixtures, não prova de ordem intrabar, preenchimento, ganho, mark, liquidação ou exposição efetiva.

## J3/OFFLINE #208 — matriz metamórfica de custos (27/10/2026 UTC)

Ampliação de regressão **sem alterar o motor** em `tests/test_synthetic_cost_scenarios.py`: LONG/SHORT × cinco taxas de funding sintéticas (incluindo extremos e zero) × três pares de notionals assimétricos; cada aumento de fee/slippage adverso mantém funding constante e aumenta o custo líquido assinado. Replays exatos de funding preservam custo e contam duplicata, mas não autorizam eventos na entrada/saída; a mesma aritmética é testada sob precisão global Decimal 2 e 400. São fixtures sem calendário de funding de venue, preço de execução, backtest ou lucro verificado. A PR #222, que corrige entrada após início da vela de toque, é independente e ainda requer merge permitido.

## J3/PRE6 #208 — cronologia estrita de funding (D113 corrigida, 27/10/2026 UTC)

LONG/SHORT: o PRE2 exige eventos de funding em ordem estritamente cronológica; inverter dois eventos deve ser rejeitado, e a sequência cronológica correta deve ser aceita. PRE6 compara exatamente a identidade, o instante, a taxa, a fonte, a moeda e a convenção dos eventos comuns anteriores à primeira saída entre ramos, sem reordenar entradas inválidas. Mudar a taxa ou a origem de um evento em apenas um ramo continua falhando. Regressões no HEAD da PR #224 devem confirmar a ordem e preservar flags de PnL, liquidação e backtest não verificados. Esta seção substitui o requisito anterior de aceitar permutações; não autoriza dados reais, licença, trading ou lucro.

## D113 — Correção de contrato PRE2 após CI (27/10/2026 UTC)

A CI no SHA e51a114bcb5bf04f8a47d453c111a34c1e623781 revelou que PRE2 exige ledger de funding estritamente cronológico. Revertida a tentativa de aceitar permutações de eventos entre ramos; PRE6 mantém comparação exata D111 e PRE2 rejeita ordem inválida. Regressões LONG/SHORT cobrem entrada ordenada aceita e inversão rejeitada. Não alterar o contrato de custo, não inferir calendário de venue, nem marcar resultados como PnL real. Esta decisão corrige/substitui a interpretação anterior de D113.

## J3/OFFLINE #208 — first-hit e gaps adversariais (27/10/2026 UTC)

Regressões PRE1 LONG/SHORT: a primeira vela com nível observado permanece a primeira mesmo que uma vela posterior toque todas as barreiras; gap favorável no OPEN só prova TARGET no OPEN, não ordena STOP/liquidação atingidos depois dentro da mesma vela; gap adverso STOP+liquidação no OPEN preserva ausência de prioridade e de fill. Exigir close_safety_ms na fronteira exata também nesses gaps. Não criar motor financeiro paralelo nem derivar preço de liquidação, PnL, mark, execução ou prioridade intrabar. Testes offline no SHA final; CI Linux/Windows/docs/Chrome obrigatória antes de merge.

## J3 #208 — bateria metamórfica financeira offline (27/10/2026)

Regressões de custos PRE2: funding positivo/negativo e zero LONG/SHORT com notionals assimétricos, antissimetria de sinal, aumento monotônico de fee/slippage, replay idempotente de eventos duplicados. PRE6: perdas de liquidação explicitamente assumidas com taxas maiores reduzindo net condicional, rejeição de preço de saída inventado e precisão Decimal do chamador (2/4/28/200). Todos os resultados permanecem hipotéticos; nenhuma fórmula de margem/liquidação de venue, feed, fill ou retorno OOS foi homologado. CI Linux/docs, Windows e Chrome/PAPER exigida no SHA exato.

## J3 #208 — invariância à permutação dos ramos PRE6 (27/10/2026)

Para três barreiras sintéticas TARGET/STOP/LIQ LONG e SHORT, permutar a ordem dos ramos não pode alterar custos ou net condicional de cada barreira nem atribuir probabilidade, prioridade intrabar ou fill. Uma mutação de slippage na entrada de apenas um ramo deve falhar em ambas as permutações. Sem validação de venue, margem, funding real, residual, OOS ou lucro. CI Linux/docs, Windows e Chrome/PAPER no SHA exato é gate obrigatório.


## J3 #208 — custos líquidos, margem abstrata e runner residual (27/10/2026 UTC)

Testes de regressão sobre contratos existentes: PRE6 LONG/SHORT com TARGET atingido e gross positivo (+20 unidades sintéticas), porém taxas e slippage adversos declarados de 600/600 e 10/10 bps podem tornar o net condicional NEGATIVO; nenhuma classificação de TARGET equivale a lucro ou fill. PRE3/J4 exercita matriz LONG/SHORT × alavancagem de pesquisa 1x/50x/200x × margem abstrata 1/3/5, com replay de 50/30/14, duplicação exata e runner final 6 invariantes; 50x NÃO converte margem em notional ou preço de liquidação. PRE4 combina LONG/SHORT × leverage × margem com step 2, mínimo de saída 2 e residual mínimo de 6 (compatível) versus 7 (incompatível), sem arredondar/autorizar ordens. Não há integração financeira de moeda/collateral/preço entre J3 e J4 nem prova de viabilidade em Binance/Bybit, resultados OOS ou PnL real. Checks Linux/docs, Windows e Chrome/PAPER exigidos para integração.



## J1/HIST #229 — fonte oficial Binance Vision e arquivo mensal exclusivamente offline (27/10/2026 UTC)

Fonte primária: [Binance public data README](https://github.com/binance/binance-public-data/blob/master/README.md) declara USD-M futures klines por /fapi/v1/klines, 12 colunas, volume BASE e volume de cotação, ZIP mensal e CHECKSUM. [Vision Dataset Terms v1.0 26/08/2026](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) §§3.1-3.4/4.1-4.5 aplica CC BY-NC-SA 4.0 e pesquisa/backtest estritamente pessoal, não produtivo; proíbe execução live com dataset e exploração comercial, com outras condições de acesso/território ainda sujeitas à avaliação. Não confundir licença MIT do código-ferramenta do repositório com licença dos DATASETS. Não baixar nem usar como feed live com base nesta análise. O contrato `offline_vision_month.py` somente recebe bytes ZIP sintéticos fornecidos pelo chamador: nome exato BTCUSDT/USDT 1h YYYY-MM, CRC/zip, 1 CSV 12 colunas, SHA256 esperado, mês inteiro fechado, timestamp contínuo, limites contra ZIP bomb, parser Binance existente, resultado de pesquisa separado de `ClosedCandle` e flags de direitos/trading todas falsas. Hash fornecido pelo chamador prova integridade relativa, NÃO autenticidade de fornecedor. J1 #2 e J3 #4 continuam bloqueadas para histórico real, universo point-in-time e validação OOS. Piloto real dependerá de revisão dos termos vigentes, elegibilidade territorial e permissão do titular, sem contornar HTTP451 via troca de host.



## J1/WU55 #217 — elo funcional offline arquivo -> SQLite Bybit (27/10/2026)

Prioridade modificada apos encerrar #208 sinteticamente: reduzir friccao ate obter historico real legal, em vez de infinitas microbaterias J3. scripts/import_private_bybit_research.py entrega importacao de manifest+instrument+kline local POSIX 0600 para SQLiteBybitResearchStore ja existente, com 3 opt-ins explicitos, permissao 0700, auditor WU48, commit atomico, replay/quality, falha sem I/O se falta consentimento, zero HTTP e nenhum arquivo real usado. Testes offline simulam ate tres candles e replay entre sessoes; resultados nunca promovem ClosedCandle/Top50/J2/J3/ordens. FAQ oficial Bybit agora traz referencia primaria de semantica generica turnover/volume e recomendacao de cache; legal/API Terms atual continua inconclusivo. **Nao alterar rights_authorized=false, nao coletar dados reais retentivos nem executar na VPS sem gate especifico.** Issue #217 continua aberta para autorizacao legal de retenção; #196 ticker 24h necessita confirmacao endpoint-specific/real; J1 #2 e J3 #4 abertas. Testar PR SHA exato com jobs docs/windows-offline/Chrome-PAPER e conferir merge/nonprod antes de considerar entrega concluida. Nenhum custo, ordem, rede market ou deploy.



## J4/J5/AUTO #232 — kill-switch PAPER duravel, sem acesso a corretora (27/10/2026 UTC)

Em resposta a necessidade concreta D77 de supervisao, o operador local pode persistir pausa de novas OPEN no journal AUTO2 SQLite existente. O modulo paper_operator_kill_switch.py grava somente chave opcional versionada paper_operator_kill_switch_v1 em paper_order_meta (sem tabelas novas), com estado active, sequence CAS, instante UTC-ms, acao pause/resume, JSON canonico e SHA256 de integridade. Ausencia de chave em banco antigo significa estado nao pausado legado; chave malformada/inesperada e bloqueada pelos leitores strict. Hash NAO autentica operador nem protege contra adversario que pode escrever no SQLite.

**Fio causal unico:** SQLitePaperOrderJournal._reserve_open_risk_locked combina (OR) a pausa persistida lida DENTRO de BEGIN IMMEDIATE com a flag do PaperRiskObservation; nenhuma fixture antiga com kill_switch_active=False pode ignorar pausa gravada. O caminho J6 step_durable_offline_paper usa o mesmo metodo e continua mantendo cursor de eventos no mesmo commit, inclusive em negacao de entrada. O metodo legado reserve tambem recusa OPEN enquanto pausado. REDUCE_ONLY PAPER hipotetico segue permitido; a chave nao cancela ordens pendentes, nao instala stops nativos, nao encerra posicoes, nao atua em qualquer exchange e nao autoriza negociacao real.

**Uso LOCAL futuro com arquivo POSIX 0600 em pasta 0700 ja existente** (nao executado na VPS): python3 -m scripts.control_paper_kill_switch --journal /arquivo/privado/orders.sqlite --action status; para pausar: --action pause --expected-sequence N; para retomar: --action resume --expected-sequence N --confirm-paper-resume. O status publica apenas sequence, UTC-ms e paused/not_paused, com flags live sempre falsas. Alteracao usa CAS e troca de estado sequencial, exige horario monotono e confirmacao de resume, nao permite escrever se o arquivo estiver ausente, com permissoes incorretas ou apontando a symlink/hardlink. Nenhum endpoint HTTP, chave ou rotina automatica de live e introduzido.

**Limites:** Gate PAPER local, nao kill-switch financeiro de producao; so protege caminhos de reserva de ordens de fixture no journal correspondente. Nenhuma autonomia de UI web sobre o estado sem autenticacao; nenhum deploy, VPS, testnet, ordem real ou custo novo. Tests adversariais incluem reinicio, corrida de duas instancias, metadado adulterado, OPEN legacy, risco com fixture stale, REDUCE_ONLY, cursor duravel, arquivos POSIX, CLI e reabilitacao explicita. CI docs, Windows offline e Chrome/PAPER no SHA final e obrigatoria; J4 #5/J5 #6/J6 #7 permanecem abertas e J1 historico permanece bloqueada.



## J6/PRE3 #234 — batch automatico FINITO de pesquisa PAPER, sem ordens reais (27/10/2026 UTC)

Entrega: `crypto_intelligence_agent/offline_paper_batch.py` reutiliza PRE2-B `step_durable_offline_paper` e `recover_durable_offline_paper` (mesmo SQLite AUTO2 e seus contratos), nao cria segundo ledger/cursor. Recebe candles ClosedCandle exclusivamente `quality=synthetic_fixture`, observacoes de risco PAPEL explicitamente ficticias e alinhadas por candle, configuracao J2/limites e journals existentes. Valida TODA a serie/identidade/horario antes do primeiro write, processa no maximo 64 candles novos por chamada, registra por passo resultado PENDING/recusa/no-signal sem produzir FILL, em `BEGIN IMMEDIATE` existente, e recupera restart comparando integralmente hash do prefixo, estrategia, venue, lot e inventario das OPENs. Novamente sobre dados totalmente processados = nenhuma nova escrita. Prefixo alterado, historico curto, risco com venue/tempo errado, metadata ou OPEN inconsistente: fail closed. Crash entre passos deixa somente commits completos, que sao retomados de maneira auditavel. O kill-switch PAPER D116 bloqueia novas OPENs sem esconder motivos de recusa nem retroemitir sinais antigos apos resume.

Comando demonstravel: `python3 -m scripts.demo_durable_offline_paper_batch` ou com `--demonstrar-pausa`. Ele cria candles inventados e sqlite TEMP, executa automaticamente uma sequencia de barras, simula reinicializacao do processo mediante reabertura do mesmo journal, completa o restante, verifica reexecucao sem duplicidade e remove os arquivos ao terminar. A saida e resumo em portugues de contagens/flags; nenhum dado bruto de mercado, chave, arquivo real ou ordem. Esta demonstracao NAO e daemon, fonte em tempo real, live feed, fluxo testnet, estrategia validada, resultado financeiro, exchange-native stop ou permissão de usar 50x. Nenhum job/cron/deploy foi ativado; custo adicional R$0.

Tests: primeiras 5 barras, abertura PAPER ficticia na sexta, checkpoint/OPEN pendente, reinicio, 0 duplicatas, pausa persistida, resume sem recuperar trade passado, limitacao de batch, validacao de todas observacoes, escala Decimal, alteracao retroativa de prefixo, falha entre passos, CLI e ausencia de rede. Aceite restrito a CI Linux/docs, Windows-offline, Chrome/PAPER no SHA exato de PR #235 (HEAD 9ae1097a71d0541c5dc56c04e04abaab76b0ddfb, integrada em e09ec9f5c9d9bb264def3c744303e929c8b5c2f8; CI pré/pós 3/3 SUCCESS), e revisao. J6 #7 permanece sem homologacao por falta de J1 canônico/licenciado, feed prospectivo verdadeiro, reconciliacao financeira, monitoramento continuo e seguranca de ordens reais; D77 destino automatico permanece.



## J5/UI #236 — tela local somente leitura com estado persistente PAPER (27/10/2026 UTC)

Problema: o dashboard de demonstração J5 mostrava apenas duas posicoes sinteticas fabricadas e NAO permitia ver se o kill-switch D116 e o cursor J6 PRE3 estavam de fato persistidos no journal em uso. Sem mudar o dashboard anterior, adicionar `crypto_intelligence_agent/paper_operator_status.py` e `scripts/render_paper_operator_status.py` com CLI `python3 -m scripts.render_paper_operator_status --journal /privado/orders.sqlite [--format html|json] [--output /caminho/novo.html]`. O leitor usa `_read_database` SQLite `mode=ro`/`PRAGMA query_only`, verifica esquema, meta keys, digest de cursor, identidade/inventario de OPENs, recupera pausa `paper_operator_kill_switch_v1` e compara o numero de OPENs pendentes/UNKNOWN pelo replay do journal. Falha fechada se houver corrupcao, chave desconhecida, caminho ausente, incongruencia de contagem ou dados de origem inesperada. So mostra estado deste arquivo AUTO2; NAO consulta conta, corretora nem posicoes AUTO4, e nao prova stop instalado. Nenhum endpoint HTTP ou credencial.

A pagina HTML offline em PT-BR apresenta um cabeçalho visivel 'SOMENTE SIMULACAO', estado de pausa de NOVAS OPENs PAPER, sequencia/horario UTC, contador de candles ficticios processados, quantidade de OPENs locais e UNKNOWN que precisa reconciliar. Layout responsivo sem overflow concebido para viewport 280..390px; CSS inline, sem script, rede, formulario ou botao que sugira dar ordens. CLI pode exibir JSON estrito ou HTML, opcionalmente criar arquivo novo com modo exclusivo sem sobrescrever. Leitura nao altera SQLite. O usuario que precisar alterar a pausa usa o controle local previamente homologado #232, nao a pagina. Nao mencionar 'robô ativo em producao' quando a pausa esta desligada: os outros gates financeiros seguem obrigatorios.

Testes: journal vazio, cursor com 6 candles e OPEN PENDING, restart, pausa/resume, UNKNOWN, checksum/meta corrompidos, arquivo ausente, HTML estatico/viewport/sem links de rede, sem leaks de caminhos/valores, JSON tipado, output exclusivo e no-network. J5 #6 continua sem produto online ou automacao de mercados; J1 #2 e J6 #7 ainda bloqueadas para dados reais/monitoramento. Nenhum release, migração, trading, acesso de conta, nova despesa nem VPS. Patch revisto; PR #237 (HEAD d38b7f6bd085e9e7cd668b72464d00743d237ac2) integrada em 4cdf6a8c51bd33a186a60a958bb3093a4280957f; CI pré e pós merge 3/3 SUCCESS no SHA exato. Nenhum review independente registrado.



## J1/HIST #239 — série histórica multi-mês somente offline (27/10/2026 UTC)

`crypto_intelligence_agent/offline_vision_series.py` recebe **2..24** objetos `OfflineVisionMonth` já inspecionados por `inspect_offline_vision_month`, e monta uma série de pesquisa de 1h contígua em UTC, incluindo virada dezembro/janeiro, fevereiro de ano bissexto, mês integral, OHLCV Decimal e limite explícito de memória. Recusa arquivo reordenado/duplicado, mês ausente, identidade/símbolo alterado, dados de futuro, timestamps internos forjados, OHLC/volume inválidos, hash e nomes não canônicos. O hash do manifesto é somente uma soma de identidades dos ZIPs **alegadas pelo chamador**, não uma assinatura de Binance nem um hash de bytes reautenticado. Saída imutável `OfflineVisionResearchSeries` distinta de `ClosedCandle`; nenhum fornecedor, licença, feed, TOP50 histórico, desempenho, lucro ou ordem é homologado. Não existe fetch de ZIP/HTTP, cron, armazenamento de dataset nem execução de mercado. Os testes usam objetos totalmente sintéticos. Binance Vision Dataset Terms v1.0 (26/08/2026) autoriza estudos históricos estritamente pessoais não produtivos sob condições, NÃO autoriza usar arquivos no bot live, onde as fontes e direitos devem ser independentes. Nenhuma captura, download, uso de dados reais, ordem ou gasto. Esse avanço habilita montagem cronológica futura de dados legalmente obtidos, não constitui backtest financeiro J3 ou gate J1 liberado. Gates continuam `dataset_rights_authorized=false`, `canonical_ohlcv_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. Issue #239 exige CI no SHA exato e merge não produtivo.


## J1/HIST #241 — validação ponta a ponta offline

Fixtures sintéticas geram dois ZIPs mensais com CSV 1h de calendário completo e hashes de seus bytes, em diretório POSIX 0700 e arquivos 0600. Testes verificam auditoria repetida idêntica, saída sanitizada, nenhuma rede nem persistência, fevereiro bissexto, recusa de falta de opt-in, manifesto inválido, nomes com travessia, hashes falsos, meses invertidos/duplicados, cutoff futuro, arquivos ausentes, permissão pública, symlink, hardlink e adulteração. A CI Windows ignora apenas a interação POSIX; imports e contratos independentes permanecem cobertos. SHA da PR e três jobs de CI devem ser inspecionados antes de merge; estes testes NÃO atestam fonte Binance, direitos, retornos financeiros ou ordens.


## J1/J3 #243 — diagnóstico mensal causal


Arquivos ZIP privados previamente obtidos sob termos aplicáveis podem ser inspecionados, sem rede, pelo comando `python3 -m scripts.audit_offline_vision_series --manifest /diretorio-privado/manifest.json --allow-personal-nonproduction-research --audit-directional-oos`. O módulo puro `vision_research_oos.py` reusa `assemble_offline_vision_months`, divide calendário em meses inteiros e seleciona **continuação ou reversão de retornos de fechamento** exclusivamente pelos resultados observados em meses ANTERIORES; a direção de referência majoritária também provém somente do treino. Para cada mês OOS retorna contagens de comparações ex-post do fechamento seguinte, sem preço, ativo ou informação de conta. Nenhum par cruza a fronteira de mês e retornos zero não geram acertos fictícios. Empates entre modelos produzem abstenção. Não há otimização dinâmica, simulação de entrada no fechamento, spread, fee, funding, liquidação, riscos de 50x, PnL ou desempenho financeiro aprovado.

A integridade estrutural e os hashes fornecidos pelo titular não autenticam provedor ou licença; o modo opcional não cria arquivos, não coleta mercados, não promove feed canônico ou execução, não calcula rentabilidade, não estabelece edge preditivo e não altera os bloqueios de direitos #217/#48, Top50 #2/#32 e J3 #4. `source_authenticated=false`, `dataset_rights_authorized=false`, `financial_backtest_approved=false`, `ready_for_trading=false`, `orders_sent=false`. Testes usam exclusivamente ZIPs sintéticos; CI Linux/Windows/Chrome e SHA exato exigidos para merge. Sem produção, custo, credenciais ou ordens.


## J1/WU56 #245 — contrato de inspeção offline

O módulo `bybit_research_series.py` lê um SQLite Bybit existente em `mode=ro` e `query_only`, verifica tabelas/metadados, hashes de páginas, integridade Decimal e continuidade UTC 1h, referência crypto-only declarada e base/quote consistente, retornando série congelada exclusivamente de pesquisa e hash determinístico de cabeçalhos. Dados não autenticados por hash continuam não autenticados. Não altera o banco, não coleta API, não entrega `ClosedCandle` canônico, ordens ou sinais. Uso somente em fixtures sintéticas até direitos e consentimento de retenção atestados. API Terms Bybit canônicos seguem insuficientemente verificáveis; recomendação de cache na FAQ não substitui licença de retenção/redistribuição. Rights #217/#48, Top50 #2/#32, ticker #196 e J3 #4 continuam bloqueados. Zero rede de mercado, credenciais, deploy, custo, migration ou trade. Testes Linux/Windows/Chrome/14 docs precisam passar no SHA exato para merge.


## D123 — Fonte de arquivos de trades públicos Bybit: pesquisa não significa licença live (28/10/2026 UTC)

Fonte identificada: Bybit official Docs https://bybit-exchange.github.io/docs/ encaminha histórico de market data e https://public.bybit.com/trading/BTCUSDT/ lista arquivos diários .csv.gz. Esses arquivos pertencem ao mercado Bybit, mas **não equivalem à API V5 candles** e trades não contêm por si só funding, mark/index, liquidação, contract point-in-time ou universo Top50. Uma tentativa de obter amostra oficial a partir deste ambiente falhou por DNS; portanto **não houve download real validado, cobertura real homologada nem schema CSV real verificado neste checkpoint**. O parser `bybit_public_trade_archive.py` é candidato estrito de esquema e somente testes sintéticos, não pode ser promovido a feed canônico. A documentação pública anuncia uso histórico para backtest, mas API Terms canônicos atuais e direitos de retenção/redistribuição/comercialização/live seguem não comprovados para o projeto; não presumir licença ampla. O uso permitido de pesquisa deve ser avaliado no escopo aplicável antes de baixar/armazenar. Não houve rede de mercado aprovada, arquivo persistido, dado privado, gasto, release ou ordem. J1 #2/#217, J3 #4 e #32 continuam abertas.


## D125 — J1/HIST #250 — continuidade estrita de sete arquivos diários (28/10/2026)

`bybit_archive_week.inspect_seven_daily_archives` reutiliza o parser offline Bybit validado por smoke real para aceitar **exatamente sete arquivos UTC diários consecutivos** BTCUSDT. O algoritmo exige dias sem duplicação/reordenação, valida cada CSV gzip sob limites preexistentes de bytes/linhas, soma trades e horas com transações, informa horas SEM transações separadamente e cria SHA-256 determinístico de recibos. Ausência de transações **não prova ausência de trades na venue**: horário sem trades fica lacuna de cobertura, nunca candle preenchido. O relatório não contém OHLC ou mercado bruto e não retém dados em disco. Testes são sintéticos; ainda não há semana real homologada. `rights_authorized=false`, `canonical_ohlcv_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`; nenhuma ordem, rede, implantação, migração ou custo. J1 #2 e direitos #217 continuam abertos. Próximo gate: amostra semanal efêmera e cobertura real com direitos vigentes verificados, depois OHLCV/custos/funding/mark antes de J3.


**Sondagem owner-only semanal preparada:** `scripts/probe_bybit_archive_week.py` realiza até 7 GETs sem credencial nem proxy/redirecionamento/retry de 2020-03-25 a 2020-03-31, todos de `https://public.bybit.com/trading/BTCUSDT/`, cada gzip limitado a 5 MB e 150 mil trades, com 10s de timeout, agregando somente contagens e digest; os bytes ficam somente em memória e não são enviados à UI, logs ou repo. A workflow `.github/workflows/bybit-public-archive-week.yml` requer comentário EXATO do owner na issue #250 e **não dispara em push, PR ou cron**. Um dia indisponível encerra sem buscar outro host. O recibo semanal é diagnóstico de dados reais, não licença, nem candles fechados, funding/mark, universo Top50, backtest ou ordem. Testes usam somente payload sintético/transport falso e gate permanece fechado. Executar apenas após CI/merge no SHA exato.


## J1/HIST #253 — regressões de reconstrução horária

Reutilizar fixtures gzip/CSV sintéticas em sete dias: ascendente e descendente com mesmo OHLC cronológico; tie de preços diferentes no primeiro e último microssegundo => fronteira `None`; desordem sub-milissegundo antes invisível => erro; soma de `0.000000000000000001` sem arredondamento; lacunas de 1h explícitas e soma de 168 buckets; corrupção gzip/calendário => fail closed; 7 GETs exatos fake e modo CLI legado inalterado; stdout sem preço, volume ou símbolo e flags de rights/canonical/backtest/live/order negativas. CI Linux, Windows, docs e Chrome/PAPER deve estar verde no HEAD exato antes de squash sem produção. A sondagem real owner-only, se executada, deve registrar apenas contagem de cobertura e fronteiras, nunca OHLC brutos.


## D128 — J1/HIST #253 — reconstrução horária real efêmera (28/10/2026 UTC)

**Prova reproduzível:** [GitHub Actions #40624688974](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40624688974), job `hourly-quality` SUCCESS em 28/10/2026 03:05:48 UTC, `main` na execução `1e7ee14270b2bfd04b2700b1d662029b957a6128`. Sete GETs fixos do arquivo público Bybit BTCUSDT 25–31/03/2020, **54.677 trades**, 158 horas 1h com negociações observadas, 10 sem negociações observadas, 1 dia parcial. Entre 158 horas com trades, **145 têm fronteiras open/close não ambíguas dentro dos trades observados** e **13 têm ao menos uma fronteira com múltiplos preços no mesmo timestamp**. O código não preenche as 10 horas, nem cria open/close arbitrário nas 13 horas ambíguas. SHA-256 do manifesto de arquivos (não assinatura da Bybit): `ffb13c6d46d539628b95ed645bd760fc4f8559604e0e2970ee3e3b5371e96b70`. Bytes brutos e OHLC/volume derivados somente em RAM transitória; stdout sanitizado inclui exclusivamente contagens, flags e digest, **não** preço, volume, arquivo privado, credencial ou símbolo. `data_stored=false`, `orders_sent=false`, 7 solicitações GET, nenhuma negociação/deploy.

**Escopo do aceite:** comprova algoritmo sobre amostra pública real e controle das fronteiras, NÃO completude de transações intra-hora, identidade econômica histórica de contratos, fidelidade ao candle da corretora, marcação de funding/mark/index/liquidação, histórico Top50, direitos de retenção/distribuição/uso comercial, rentabilidade ou prontidão de produção. `rights_authorized=false`, `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. PR de código #254 (HEAD validado `c6067c06ce663cc82c1d86fee50ae14d80928b74`) integrada no SHA acima após CI pré-merge Linux/Windows/docs #40624482097 e Chrome/PAPER #40624482139, ambas SUCCESS. J1 #2 e direitos #217 permanecem abertas; próxima ação segura: investigação documental dos direitos e confronto com fontes independentes de OHLCV e metadados de contratos antes de validar backtests financeiros, sem ordens reais.


## J1 #256 — critérios de aceite de qualidade comparativa

Testes offline geram **168 candles de referência sintéticos** em ordem reversa pelo validador V5 existente e sete ZIPs CSV de trades sintéticos; medem contagem exata de matches e divergências OHLC, 161 horas sem trades, fronteira ambígua não comparada, deslocamento de 1ms, símbolo/quote/intervalo incompatível, calendário alterado, retorno sem preços/volume, precisão Decimal de relações de `size/home/foreign`, `--audit-trade-field-consistency` e 7 GETs em transporte falso sem rede. Validar modo anterior inalterado, diretivas de direitos/canonical/J3/live falsos, Linux/Windows/docs/Chrome no SHA exato. Após merge, permitido apenas um owner-run de **mesmos sete arquivos públicos**, agregando quantidade de igualdades sem retenção; NÃO requisitar V5 real sem superar restrições de acesso/direitos.


## D130 — J1/HIST #256 — auditoria de relações numéricas em trades reais, sem promoção (28/10/2026 UTC)

**Execução comprovada**: [GitHub Actions #40629733622](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40629733622), job `report-only` SUCCESS às **03:59:27 UTC**, SHA de código `04be5240db169344640e72bb313041e557171549` (PR #257). Uma única sondagem owner-only de **sete GETs** fixos ao arquivo público `trading/BTCUSDT` de **25 a 31/03/2020**: **54.677 negociações**, 158/168 horas com trades observados, 10 sem trades observados, 13 com fronteiras ambíguas, 1 dia parcial. O relatório observacional calculou `size == homeNotional` em **54.677/54.677** registros e `foreignNotional == price * homeNotional` em **54.677/54.677** registros; divergências numéricas observadas 0 em ambas relações. Reconciliado contra o mesmo manifesto SHA-256 `ffb13c6d46d539628b95ed645bd760fc4f8559604e0e2970ee3e3b5371e96b70` da D126/D128. **Dados e derivados apenas em RAM transitória**, `data_stored=false`, `orders_sent=false`, nenhum segredo, produção ou gasto.

**Limites:** estas duas igualdades aritméticas NÃO constituem validação de unidades econômicas históricas, especificação do contrato, fidelidade de execução, volume da API V5, direitos de retenção, top50 ou backtest. O reconciliador `bybit_trade_kline_reconciliation.py` foi aprovado em CI com **referência V5 sintética**; **não ocorreu comparação com um candle V5 real**, pois o endpoint anteriormente teve restrições e a licença vigente continua não comprovada. Proibido tentar contorno por proxy/host alternativo. `volume_units_verified=false`, `rights_authorized=false`, `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. J1 #2 e direitos #217 permanecem abertos. Próxima ação: comprovação independente de direitos e acesso legítimo a referência histórica da mesma venue/contrato, verificação point-in-time de metadados, depois expansão e J3 financeira — sem ordens reais.


## J1 #259 — testes sidecar locais

Fixtures apenas sintéticas: hash 64hex, delimitadores texto/binário, LF/CRLF e basename exato; rejeitar BOM, pathname/traversal, nome de ZIP trocado, NUL, múltiplas linhas, extra blank, uppercase, hash curto, mais de 256 bytes. Testes privados POSIX 0700/0600 com dois meses ZIP: manifesto versus sidecar versus ZIP, mudança de digest, sidecar faltante, symlink/hardlink, 0644, ZIP adulterado, CLI sem opt-in e modo legado igual; sem rede e sem gravação. CI Linux/docs/Windows e Chrome/PAPER no HEAD exato antes de merge sem produção. Nenhum checksum local concede direitos/proveniência ou ordens.

## J1/D132 — criterios de aceite documental para sair do impasse historico (28/10/2026)

1. **Direitos Bybit:** confirmar em fonte primaria qual versao dos API Terms se aplica ao uso e se a licenca/termos cobrem especificamente archives em `public.bybit.com`. Registrar referencia, data, finalidade pessoal/privada, retencao local, derived data, uso em estrategia proprietaria e restricoes territoriais. PDF legivel sem comprovacao de vigencia = evidencia PARCIAL, nunca `rights_authorized=true`.
2. **Identidade historica:** obter metadados reais datados de cada periodo e contrato (venue, tipo perp, base, quote, settle, lot, lancamento/delistagem), com proveniencia verificavel. Exemplos `instruments-info` nao sao snapshots; o exemplo de 30/03/2020 nao certifica nem invalida trades do arquivo de 25/03/2020.
3. **Conciliaçao de mercado:** comparar OHLC da mesma venue/contrato/168 horas com uma fonte efetivamente acessivel e autorizada, registrando campos com fronteiras ambiguas e horas sem trades separadas. Sem referencia real, manter `fully_comparable` apenas como contrato sintético, nao evidencia de mercado.
4. **Custos financeiros:** obter serie por contrato de mark/index/funding, tiers de risco e custos na mesma janela para habilitar pesquisa J3; schemas V5 e screenshots promocionais nao suprem as series.
5. **Exclusoes:** nao reexecutar probes ja encerradas, nao tentar contornar restricoes V5, nao armazenar dados reais nem baixar dataset sob licenca nao aprovada, nao criar novo parser/CLI sem lacuna funcional, nao alterar `provider_usage_gate.py` por declaracoes autoafirmadas e nao ativar ordens.
6. **Aceite da presente work unit:** revisao de fontes publicas, documentacao coerente e CI Linux/Windows/docs/Chrome no SHA exato da PR; ausencia de novos dados, codigo de mercado, troca de venue, release e gastos. Aprovar **diligencia** nao aprova J1/J3 ou negociacao.


## J5/J6/PRE14 #288 — validação do crosscheck de múltiplas posições PAPER

Exigir IDs explícitos com 1..128 entradas; no modo padrão `opening_order_cross_checked=false` e na opção com diário AUTO2 todos os OPENs, eventos e recibos devem corresponder exatamente, ou a seleção falha inteira. Verificar dois arquivos SQLite separados, `mode=ro`, nenhuma escrita/rede, base ausente, ID ausente, segundo registro inconsistente, recibo adulterado, detecção de drift entre leituras, compatibilidade de JSON/HTML e CSP sem recursos externos. QA mobile Chrome 280..390px e Linux/Windows CI no SHA exato. Validação local não representa margem efetiva, snapshot atômico cross-file, fonte real, PnL ou live.


## J3/PRE15 #290 — envelope adversarial de margem sintética

Exigir teste de `margin_quote × leverage_at_intent == entry_notional_quote` com Decimal exato, 50x/4 quote e cenários LONG/SHORT, alvos positivos versus STOP negativo, flag de esgotamento somente hipotético, ausência de agregação/probabilidade e de inferência de preço de liquidação. Reutilizar `evaluate_conditional_financial_scenarios` para reavaliar fee/slippage acrescidos e verificar monotonicidade de todos os resultados. Invalidar floats/NaN/bool, quote/contrato divergente, branches duplicados, quantidade inválida e bps fora de bounds. CI offline Linux/Windows/Chrome, SHA exato, revisão e pós-merge; nada libera J1, J3 financeiro real ou trading.


## J3/PRE15-B — vínculo causal PRE7/OOS

Auditar todos os candidatos OOS com ramos PRE6: exigir exatamente um `SyntheticMarginBasis` e `SyntheticAdverseCostStress` por índice resolvido, comparar recálculo PRE6 idêntico ao registro PRE7, recusar mutações e moedas divergentes, limitar à janela OOS já validada. Abstenções não devem adquirir saída ou PnL. Linux/Windows/Chrome, `compileall` e SHA exato; risco é condicional, não prova financeira.


## J3/PRE16 #293 — trajetória temporal sintética mark/trade

Testar LONG/SHORT com MARK adverso e TRADE favorável simultaneamente: manutenção insuficiente deve prevalecer e recusar PnL/fill. Testar 50x versus 10x para exposição idêntica, stop em gap ao preço de trade declarado, alvo com taxas + slippage de entrada e saída calculados por PRE2, funding com sinal e timestamp, posição sem gatilho sem lucro realizado, relógio invertido/duplicado/futuro e funding no mesmo tick/após saída negados. Validar Decimal sob contexto global baixo, NaN/float/bool, sem rede nem storage, exact input boundaries, sem aceitação de origem de mercado, fórmula de liquidação ou live. Exigir CI Linux/Windows/docs/Chrome no SHA do PR e pós-merge; registrar evidências da issue #293.


## J3/PRE17 #295 — matriz de risco simultâneo de portfólio sintético

Validar 2..16 IDs distintos, relógio e moeda quote idênticos, posições LONG/SHORT com notional assinado líquido zero mas risco bruto >0, concentração 100% em um símbolo versus 50% em dois, cenário simultâneo LONG em manutenção insuficiente e SHORT TARGET com equity conjunta positiva sem resgate do primeiro. Testar leverage 50x versus 10x, STOP/TARGET/LIQ no mesmo tick, timestamps divergentes, IDs duplicados, preço inválido via PRE16, entradas não alinhadas, mudanças de quote, contextos Decimal, no-network, ausência de PnL/correlação/risco real e interrupção no primeiro trigger. CI Linux/docs, Windows e Chrome/PAPER no SHA exato, revisão diff, squash sem deploy e pós-merge.


## J1/HIST #297 — captura privada de 2 meses Binance Vision

Testar fake transporte offline em quatro GETs HTTPS fixos e ordenados de duas URLs .CHECKSUM e dois ZIP, opt-ins independentes (rede, licença pessoal não produtiva, retenção privada e território), diretório novo POSIX 0700 fora checkout, arquivos 0600 sem sobrescrita, SHA-256 `.CHECKSUM` + ZIP, parser mensal USD-M 1h e série sem lacunas; validar replay pelo auditor privado preexistente. Falhar antes de criar alvo quando faltam opt-ins, datas erradas, ZIP corrompido, hash trocado, vela aberta ou mês incompleto. Testar rollback após falha de disco e ausência de dump de preços, caminhos, dados de conta ou rede real em CI. Com acesso recusado 401/403/418/429/451, timeout/redirect, não repetir nem fazer fallback. Pós-merge verificar Linux/docs, Windows e Chrome/PAPER no SHA exato. Mesmo com arquivos locais, dados só podem ser usados em pesquisa pessoal não produtiva, nunca live; J1/Top50, mark/liquidação e retorno OOS seguem pendentes.


## J1/HIST #299 — teste de corrida de diretório privado

Com transporte falso e ZIPs sintéticos, interceptar mkdir do alvo para simular outro processo criando diretório e arquivo antes de lançar FileExistsError. Verificar que o capturador falha sem apagar arquivo/dir alheio; falhas após mkdir próprio devem limpar apenas artefatos esperados. Conferir manifesto por último, opt-ins negados sem rede, fstat/permissão e ausência de preços no stdout. CI Linux/Windows/Chrome antes e depois do merge no SHA exato. Risco remanescente: publicação de múltiplos arquivos não é atomicidade cross-file.


## J1/HIST #301 — homologação técnica de CSV e atomicidade

Cobrir arquivo mensal com header de 12 colunas exatas e sem header, header duplicado, deslocado, BOM e coluna alterada; comparar 672/696/720/744 candles conforme mês sem gap. Para captura, reabrir disco pelo auditor Vision antes de publicar, validar SHA/mês/completude, simular concorrência em rename sem substituição (diretório rival intacto), falha de escrita/fsync e reauditoria, exigir ausência de estágio residual e nenhum dado publicado. Gate Linux/Windows/Chrome e docs no SHA exato, pós-merge e nenhuma execução real de mercado/conta em CI.


## J1/HIST #303 — regressão do cabeçalho observado na VPS

Testar três formatos: sem header, nomes longos previamente aceitos, nomes curtos exatos observados em CSV USD-M. Criar ZIPs apenas sintéticos de agosto e setembro/2026 (744 + 720 = 1.464 candles), passar SHA256, cada candle UTC, continuidade, capturador privado fake HTTP, sidecars e auditor após publicação atômica. Rejeitar aliases mistos, colunas trocadas/reordenadas, extras, header duplicado/tardio, BOM e calendário incompleto. Sinalizadores de origem, canonicidade, uso live, ordens e backtest financeiro aprovado permanecem falsos. CI docs/Linux, Windows, Chrome/PAPER SHA exato, revisão e pós-merge antes de handoff único SSH.


## J1/PIT1 #306 — cobertura de arquivos privados e ordenação sem lookahead

Teste de ranking offline com dois/três ativos sintéticos em agosto/setembro UTC: janela de 24 candles **fechados antes** da decisão, soma Decimal USDT independente da precisão global, empate estável por símbolo e limite max_candidates. Alterar candle posterior à decisão não pode alterar ranking passado, mas pode alterar decisão futura. Rejeitar menos de 2 amostras no ranking, duplicatas, meses diferentes, parcial, preço/volume não-finito, relógio não horário, decisão antes de 24h ou fora da cobertura, limite bool/float. Auditor privado POSIX: um BTC existente deve produzir `observed_symbol_count=1`, `aligned_closed_1h_hours=1464`, mas Top50 FALSE; dois arquivos alinhados em pastas irmãs devem gerar digest determinístico sem imprimir símbolos/caminhos/preços. Falhar para sidecar errado, SHA, symlink, permissões/uid, roots distintos, JSON duplicado ou janelas diferentes. Rodar fake ZIP/HTTP desligado em CI Linux/docs, Windows offline (POSIX skips documentados), Chrome/PAPER, revisão SHA e pós-merge. **Não** exige nova coleta real nem promove histórico Top50/ordens.


## J1/EXIT #308 — aceite vertical antes de qualquer coleta real

Teste de cadeia paginada inteira (cursor terminal obrigatório), contratos USDT crypto-only vigentes, listagem point-in-time, 24 velas fechadas por candidato e rank quote USDT determinístico; rejeitar futuro, falta, sobreposição, candle vivo, NaN, reordenação, categoria errada, extra/missing kline e empate instável. Persistir duas observações de horas distintas com `commit_pit_research_snapshot`, idempotência de bytes, conflito de mesmo relógio, assinatura SHA local corrompida e replay read-only; tabela de pesquisa isolada das tabelas canônicas. Integração sintética ponta-a-ponta: 2 contratos, 10 páginas de 72h por contrato, 30d=720 velas por ativo, `quality_report` e `inspect_existing_bybit_research_series` positivos, zero GET e zero ordens. CI Linux/docs Windows e Chrome/PAPER antes/depois do merge. **Isso aceita engenharia**, não a J1 real: o titular só executará captura owner-only após qualidade/direitos/ambiente adequados; pipeline multiativo LIVE não é habilitado por fixture ou FAQ; 50 ativos e duas atualizações reais não foram provados.


### J1/EXIT #308 — duas observações horárias e rollover de 720 para 721 horas

A suíte `test_j1_bybit_cycle.py` testa o orquestrador completo: 2 símbolos, 20 páginas de histórico sintético de 72 candles cada, 1.440 velas inicialmente; retry idempotente; depois duas páginas de 1 vela e novo snapshot PIT na hora subsequente, 1.442 velas retidas e 721 por símbolo. Rejeitar atualização após perder uma hora, mudança de símbolos sem backfill, histórico truncado **antes de escrita**, extra de símbolo e corrupção. Rodar no Windows sem SQLite aberto durante limpeza; o teste de regressão foi adicionado após erro em Windows num handle não fechado. Isso valida somente engenharia offline, não 2 GETs reais, não piloto 50 ativos e não direitos de mercado ao vivo.


## J1/TOP50 #319 — critérios adicionais de cobertura e evidência

- Testar offline catalogação completa de `instruments-info?category=linear` com 2+ páginas, cursor exato e terminal, timestamp de cada GET, limite de 120s por censo, parâmetros oficiais, falha 10006 sem retry e status 0 de retorno. Um único GET não prova universo inteiro.
- Excluir futures com vencimento, USDC, TradFi/xStocks (marketRegion/underlyingTicker/symbolType), símbolos com base e cotação inconsistentes, contratos pré-listagem, não Trading, tags de risco e duplicatas entre páginas. Os desconhecidos podem ser **apenas candidatos**, nunca `verified_crypto_bases` por aparência.
- Testar que report de censo não revela URL, símbolo, cursor, preço, volume bruto, credenciais ou dados privados, não grava SQLite e nunca marca `marketwide_top50_verified`, `full_closed_24h_turnover_rank_verified`, direito live ou trading. Separar cadastro **13 bases** de Top50 verificado; `50 - reviewed_eligible_count` é lacuna de CAPACIDADE, não ranking nem prova de qual ativo seria Top50.
- Homologação final exige histórico PIT de candidatos elegíveis e 24 velas fechadas por candidato com turnover quote USDT verificável, ranking determinístico completo e dados temporais/30 dias íntegros para os selecionados, além de revisão cripto independente. O censo inicial não dispensa essa etapa nem promoção arbitrária de dados brutos ao canônico.
- Aceite anterior #310 já comprovado por owner output em 29/10/2026: 2 ativos, 1446 velas, 3 PIT, 2 atualizações, 26 páginas e auditoria SQLite/replay PASS, sem rede na auditoria. Nunca exigir recaptura dessa amostra como pré-condição para o novo censo.


## J1/TOP50 #319 — teste de priorização por ticker móvel (NÃO volume canônico)

- Bybit V5 `GET /v5/market/tickers?category=linear` estritamente allowlisted, GET-only, sem campos adicionais ou trocas de host, payload limitado a 1,5MB, 2s entre GETs reais, sem retry em 10006. Sem alterar `kline`, instrumentos ou endpoints de ordens.
- Antes de ticker, capturar catálogo COMPLETO com paginação, clocks individuais e critérios crypto-shaped; ranking proxy exige ticker para **todos** os candidatos revisados ou não, não apenas os primeiros 50. Ausência/duplicata relevante, Decimal NaN/infinito/negativo e timestamp >30s rejeitam a observação. Desempate exato por símbolo; candidatos com proxy zero não são selecionados como prioridade.
- Relatório padrão nunca expõe símbolos nem OHLC, preços, quantidades, credenciais ou dados da conta; flag específica de revisão revela **somente identificadores públicos**, nunca valores de ticker e sem armazenar dados. Testes no Windows verificam lógica pura, Linux testa owner POSIX com transporte fake e zero tráfego, Chrome/PAPER não altera painel.
- Não aceitar `turnover24h` ticker rolling como prova de volume de 24 velas FECHADAS UTC, Top50 global, Crypto identidade independente, lista histórica PIT, backfill 30d ou permissionamento de ordens reais. Prova final J1 exige essa cobertura separada.


## J1 #319 — revisão positiva 52 bases e próximo gate de candles fechados

- Validar arquivo `expanded-52`: SHA256 reproduzível, 52 entradas, imutabilidade exata das 13 anteriores, 39 bases novas com correspondências verificadas em duas raízes publisher distintas, sem tokenized gold, `1000PEPE`/`1000BONK`, nomes ambíguos, categorias TradFi ou campos livres. Integridade de URL/manifest é condição necessária, não garantia de fonte autorizada.
- A versão `expanded-13` continua imutável e selecionável sem alteração dos três PIT reais da VPS. Proibir `expanded-52` para datas anteriores a `1793287659000`; requer opt-in e `as_of_ms` contemporâneo, sem reescrever SQLite privado.
- O catálogo com >=50 identidades revisadas **não é suficiente** para considerar Top50 mercado. Exigir censo novo com versão 52, medição causal sobre TODOS os candidatos elegíveis: 24 velas UTC FECHADAS, `turnover` quote USDT, desempate fixo, sem queda silenciosa de ativos sem 24h ou listagem inferior a 30 dias. Registrar qualidade/cobertura/lacunas e preservar evidência 30d da amostra antiga.
- Testar fail-closed para cap de GET/relógio/paginação, resposta 10006, dados incompletos, falsos crypto/TradFi, símbolo contrato com multiplicador e duas snapshots em horas distintas. Não converter mensagens de ticker rolling em candles fechados nem ordenar mercado a partir de listas pré-selecionadas.


## J1 #319 — janela fechada de 24h para ranking dos revisados sem falso Top50

- Fixture offline de todos os 52 contratos de bases `expanded-52`, catálogo completo pré e pós com horários reais, `24 x 1h` klines por ativo, turnover quote USDT, top50 dos revisados e SHA do ranking, desempates determinísticos, sem uso de ticker rolling.
- Reprovar se qualquer perp USDT revisado com pelo menos 24h de listagem perder candles, apresentar open bar/futura, duplicata ou retorno tardio; ausência de 24h por listagem recente gera contagem explícita e reduz universo com alerta, nunca substitui valor zero. Catálogo pós captura deve manter identidade, símbolo, launchTime e filtros financeiros de todos os revisados, e hash dos candidatos não revisados.
- Testar a diferença de limite temporal `120s` da amostra curta e `360s` do lote de 52 em ritmo real 2s/GET, servidor <=30s de recebido, exatamente mesma hora de corte UTC. Sem snapshot PIT histórico inventado.
- CLI pública owner-only opt-in, até 500 GET, sem escrita SQLite/arquivo, sem ticker rolling, credentials, POST, proxies, ordens ou deploy. Report padrão contagens/hash; flag separada permite somente identificadores públicos. `marketwide_top50_verified=false` mesmo com 50 membros dos revisados, enquanto existirem candidatos não revisados ou faltar histórico 30 dias.


## J1 #324 — teste de observabilidade segura de quota Bybit

- HTTP simulado: código `200` JSON correto com `X-Bapi-Limit`, `X-Bapi-Limit-Status`, `X-Bapi-Limit-Reset-Timestamp`; validar parse estrito de inteiros até limites fixos, reset apenas se relativo e <=600000ms, sem adicionar retry. A API pública `BoundedBybitPublicClient.get()` permanece idêntica em bytes+dict.
- `10006` sintético deve manter `last_provider_retcode=10006`, falhar exatamente uma vez, oferecer apenas campos numéricos e nunca `retMsg`, símbolos, URL ou headers arbitrários. `403` e cabeçalhos inválidos/ausentes continuam fail-closed; ausência de quota não é reportada como `remaining=0`.
- CLI GET diagnóstico owner-only requer `--allow-public-network` e `--confirm-region-and-personal-research`, POSIX, 1 único GET `BTCUSDT` 1h já fechado, sem escrever banco; não declara ranking de mercado nem trading. Testes executam somente com transporte falso, sem mercado real em CI.
- Não alterar ritmo de 2s/GET, budget 500, allowlist de host, escala do timestamp de candle, ranking por 24h fechadas nem SQLite proprietário. Após CI verde, a primeira prova real será um GET diagnóstico e NÃO uma nova varredura de 52.


## J1 #326 — aceitação de eventos WS confirmados e cache (offline)

Executar `python3 -m unittest discover -s tests -p test_j1_bybit_closed_stream_cache.py -q`, `python3 -m scripts.probe_offline_bybit_closed_stream` e `python3 -m scripts.probe_offline_bybit_closed_stream --inject-disconnect` em Linux e Windows no CI. Esperado: 48 rows/2 ativos/24 horas completos gera somente `offline_reviewed_24h_complete_not_top50`; 36 rows/1 símbolo incompleto -> `offline_closed_stream_incomplete_abstain`, `rank_digest_sha256=null`. Testar evento aberto, enum/schema errado, timestamp/candle vivo, Decimal NaN, OHLC impossível, falha de relógio, duplicata, gap, rewind, registry drift, adulteração de SHA recalculado, SQLite schema/trigger inválido, continuidade após restart, recusa de sobrescrita. Sem internet, conta, endpoints financeiros, arquivos owner ou PnL. Gates antes de merge: testes no repositório verdadeiro, Linux/docs, Windows e Chrome/PAPER SUCCESS no SHA do PR, revisão de diff; pós-merge nas mesmas plataformas. Amostra sintética jamais valida marketwide Top50 ou autoriza estratégia real.


## J1 #328 — observador publico WS finito (offline na CI)

Executar `python3 -m unittest discover -s tests -p test_j1_bybit_public_ws_once.py -q`, `python3 -m compileall -q crypto_intelligence_agent tests`, checks docs e conjunto completo Linux/Windows/Chrome. Testes: subscribes exatos, ACK positivo/negativo, topico invalido, candle aberto, OHLC/Decimal invalidos, JSON duplicado, tamanho>16KiB, timeout, EOF/erro, budget de 64 frames e stop apos 1 fechamento, owner sem opt-in gera zero network e zero ordens. Sem conectar a Bybit em CI, nao gravar banco do owner. Integrar somente com todas as verificacoes verdes no SHA exato, e revalidar apos merge; uma observacao WS unica nao prova historico PIT/30d nem universo Top50.


## J1 WS2 #330 — testes de lote offline sem acesso ao provedor

`python3 -m unittest discover -s tests -p test_j1_bybit_ws_offline_pipeline.py -q`. Teste: 2 ativos x24 candles fechados com 48 inserts, idempotência de 48 replays, captura parcial de um ativo que se abstém até receber 24 horas restantes em novo batch, gap após desconexão rejeitado sem perder rows anteriores, ACK obrigatório, JSON com chaves duplicadas rejeitado, candle aberto válido não persistido e símbolo não revisado rejeitado. Validar regressões #326/#328, compileall, Linux/docs, Windows, QA Chrome no SHA pré e pós-merge. Não gerar conexão WS real nem interface de ordens. J1 Top50 marketwide permanece false independentemente do resultado.


## J1 WS3 #332 — suite de compatibilidade WebSocket public V5

Executar `python3 -m unittest discover -s tests -p 'test_j1_bybit_ws_ack_heartbeat_schedule.py' -q` e suites regressivas #326/#328/#330. Cobrir ACK V5 com/sem `req_id`, falha de autenticacao de ACK, campos extras, tipos, pong documentado, clock de ping apos ACK, limpeza de sessao, janela UTC de fechamento, dupla confirmacao owner-only e zero rede sem flag de horario. CI Linux/docs/Windows/Chrome pre e pos-merge no SHA exato. Nao realizar socket real em testes, nem declarar historico ou Top50 marketwide autenticado.


## J1 WS4 #334 — classificação fail-closed de primeira mensagem WS

Rodar `python3 -m unittest discover -s tests -p test_j1_bybit_public_ws_once.py -q` mais regressões WS3 e WS2; validar rejeição explícita (`success=false`), envelope com campos ausentes/extras/tipos inválidos, dados antes de ACK, controle de ping antes de ACK e mensagem desconhecida. Testar não vazamento de strings similares a segredo no relatório. Nenhum dado bruto salvo, rede desligada na CI. CI Linux/docs, Windows e Chrome pré/pós-merge no SHA exato. Status Top50 mercado permanece falso.


## J1 WS5 #336 — validação de sequência pre-ACK

Executar suíte `test_j1_bybit_public_ws_once.py` e regressões `test_j1_bybit_ws_ack_heartbeat_schedule.py`, `test_j1_bybit_ws_offline_pipeline.py`. Testar candle fechado antes de ACK válido, aberto antes de ACK seguido de fechado, rejeição explícita após pré-ACK, tópico malicioso, frame budget (8 pre-ACK) e falta de ACK sem aprovação; nenhuma cópia de OHLCV/ID ou acesso real na CI. SHA da PR e CI Linux/docs/Windows/Chrome antes e depois de squash merge. J1 marketwide false.


## J1 WS6 #338 — clock e categorias de falha pós-ACK

Executar testes `test_j1_bybit_public_ws_once.py` e regressões `test_j1_bybit_ws_ack_heartbeat_schedule.py`, `test_j1_bybit_ws_offline_pipeline.py`, `test_j1_bybit_closed_stream_cache.py`; validar `confirm=true` +100ms após fim da hora, skew local dentro de 5s, rejeição de skew >5s, candle falso, OHLC/decimal, schema e category allowlist sem dados. CI Linux/docs/Windows/Chrome pré/pós-merge. Sem WS real nos testes, ordens, migração ou alterações ao SQLite owner.


## J1 WS7 #340 — teste de protocolo público e envelopes separados

Rodar `python3 -m unittest discover -s tests -p test_j1_bybit_public_ws_once.py -q` e regressões #332/#330/#326. Confirmar pong `op=ping,ret_msg=pong` (linear/inverse) e `op=pong,args=[decimal timestamp]` (outros canais públicos), negar campos extras, e distinguir `kline_root_keys`, `kline_topic`, `kline_type`, `kline_rows`, `kline_fields` sem valores do provedor. Preservar recusas de malformed, pré-ACK, Decimal, relógio e falso confirm. CI GitHub docs/Windows/Chrome pré e pós-merge, sem conexão real nos testes. Não promover Top50/live.


## J1 WS8 #342 — array Kline e atomicidade de validação

Testes `python3 -m unittest discover -s tests -p test_j1_bybit_public_ws_once.py -q` e regressões WS #326/#328/#330/#332. Cobrir `data=[]` (sem candle), multiobjeto aberto+confirmado válido, segundo objeto malicioso após confirmado (nunca sucesso parcial), item não-dict, array 9+, não-lista, relógio inválido até no array vazio, contrato Decimal/OHLC e fechamento UTC. CI Linux/docs/Windows/Chrome no head final e após merge. Zero rede, credenciais, ordens ou escrita owner.

## J1 WS8 — auditoria estrutural sem candles aprovados (30/10/2026)

A PR #343 incorpora uma sonda `--diagnostic-only` separada do observador fail-closed, sem persistência: em uma única conexão com orçamento máximo de 64 frames/90s mede somente histogramas de formato `data` (ausente, nulo, escalar, objeto, array 0/1/2..8/>8), itens objeto, `confirm` booleano, erros sanitizados e fase relativa à virada UTC. O modo diagnóstico não certifica nem armazena candles; continua após mensagem inválida apenas para investigar formas, mantendo ACK e o escopo do tópico, sem retransmissões ou novas conexões. O formato oficial V5 define `data` como array e o SDK pybit repassa Kline sem remodelar, porém NENHUMA ocorrência real de lote com 0 ou >1 linha foi ainda provada. Uma futura execução depende de CI/merge e opt-in e visa esclarecer o frame `kline_rows` de 19 mensagens. O pipeline offline e cache SQLite ainda exigem exatamente uma linha; não conectar o diagnóstico aos dois nem promover feed real antes de corrigir o contrato de ponta a ponta. J1 #2/#319 continuam abertas.


## J1 WS9 #344 — lote multirregistro de verdade, relógio categórico

Com dados da sonda real apenas agregados (1 lote 2..8 após UTC), injetar frames simulados com último fechado e próximo aberto, duplicata, 2 fechados, aberto inválido depois do fechado, array vazio, array >8, item não-dict, `confirm` inválido e replay. Provar que o journal isolado não recebe commit se qualquer linha falhar; regras de integridade, lacuna, idempotência e as suites WS2/WS3/WS8 devem continuar passando. Testar clock `timestamp` fora do candle, fechamento servidor antes de end, lag e divergência de relógio com categorias estáticas. CI docs/Windows/Chrome no SHA exato pré/pós merge. Sem rede em CI, credenciais, ordens, acesso ao SQLite owner, release nem gasto.


## J1/WS10 #346 — replay de controle e PIT histórico ainda pendente (30/10/2026)

Replay offline ignora somente pong Bybit já reconhecido no observador após ACK válido; pong não altera candle, DB ou ranking. Pong malformado, controle desconhecido ou pré-ACK aborta. Testes cobrem replay idempotente e fail-closed. **Não concluído:** auditoria 720h com múltiplos escopos point-in-time validados. O contrato atual usa um snapshot e limite de sete dias: nenhum sucesso de 30d, 50 ativos de mercado, licença de dados ou live pode ser afirmado nesta entrega. Sem rede, alteração de schema, ordens ou dados privados da VPS.


## J1 #346 — auditoria histórica PIT de 720h sintéticas (30/10/2026)

A API opcional `SQLiteOfflineClosedStreamJournal.audit(..., historical_scopes=(...))` preserva a auditoria legada de 24h. Exige no máximo 64 épocas ordenadas, com mesma identidade dos contratos, registro SHA e limites de relógio, associando cada evento à época mais recente conhecida no fechamento; rejeita retrodatação, deriva, escopo omitido, corrupção e gaps. Calcula cobertura 720h (720 velas fechadas por símbolo), slots ausentes, épocas e digest somente para janela integral de todos os símbolos. Mesmo em fixtures completas, `marketwide_top50_verified=false`, direitos e autenticidade false; sem rede, dados da VPS, migração ou ordens. Testes adversariais sintéticos novos em `tests/test_j1_bybit_ws_pit720.py`. Esta implementação não comprova que o mesmo registro de identidade permanece legalmente/temporalmente válido por 30 dias, nem reconstrói os 50 ativos reais; J1 #2/#319/#217 continuam abertas. Aceite somente com CI GitHub no SHA final e merge seguro.


## J1/EXIT #349 — corrigir o gargalo de páginas 72h (30/10/2026)

A API oficial V5 Kline admite até 1.000 candles 1h por chamada. A implementação adiciona modo opt-in `--history-page-hours 720` para uma janela exata de 30 dias (720 candles) sem mudar os defaults de 72h, e revisão `--registry-variant expanded-52`, sem presumir 50 membros efetivamente elegíveis. A camada local valida uma página inteira de 720, UTC, ordem, Decimal e limite de bytes; 73..719 e >720 são recusados no manifesto de pesquisa. Para dois ativos, a etapa histórica cai teoricamente de 40 GETs (10 metadados + 10 klines por ativo) para quatro (1+1 por ativo); três GETs extras de seleção/censo no exemplo sintético. Isto não garante ausência de 10006/HTTP restrito nem autentica origem, unidade de ticker ou direitos. Dados existentes da VPS (1446 velas/2 ativos/3 PIT) permanecem intactos. Ranking de 52 bases revisadas não prova Top50 do mercado enquanto o censo contiver candidatos sem revisão. Nenhuma ordem, migração, rede real no CI ou autorização live.


## J1 #351 — censo Bybit com limite oficial de 1000 por página (30/10/2026)

O cliente GET de instrumentos reduz o limite artificial de 200 para 1000 linhas por página, mantendo validação de cursor, limite de bytes, sem redirect, origem fixa e sem retries. Um censo de 921 linhas pode, em tese, caber numa única página, mas tamanho de resposta, disponibilidade da fonte e 10006 não estão comprovados por nova execução. Chamada por símbolo conserva limit=1. Teste adversarial rejeita limit=200/1001 injetados. A triagem de identidades sem atribuição indevida de Top50 permanece como etapa separada na issue #351; nada autoriza live ou prova ranking 24h fechado. Sem rede real ou alteração em dados privados.


## J1 #351 — triagem de identidades não revisadas por proxy móvel, offline (30/10/2026)

`bybit_top50_identity_priority.py` usa somente catálogo paginado completo já validado e um ticker público fornecido pelo chamador. Para cada candidato plausível sem identidade revisada exige ticker único, fresco, Decimal e valor/volume coerentes; qualquer falta/corrupção aborta a fila inteira. Ordena somente para priorizar revisão independente de identidade, inclusive símbolos potencialmente TradFi: **não concede classificação crypto**, não autentica fonte, unidade do ticker ou ranking de 24 horas FECHADAS. Relatório padrão contém contagens, digest e flags negativas; listagem de símbolos públicos somente com `include_public_symbols=True`. `marketwide_top50_verified=false` incondicional. Sem rede, SQLite, credencial, deploy ou ordens; #319/#2/#217 continuam bloqueadas até observação real autorizada e validação.


## D177 — desbloqueio de pesquisa independente do gate de trading real (30/10/2026)

**Decisão fechada:** Bybit continua candidata preferencial para feed prospectivo, usando WS/REST/cache local, sem considerar `10006` resolvido. Binance Vision previamente retido pelo titular fica restrito à pesquisa pessoal offline não produtiva, sem alimentação de sinais/live. J1 #319/#217 permanecem gates operacionais de dados/identidade/direitos. A execução automática permanece objetivo final (D77), mas nenhuma ordem live, testnet, deploy ou credencial foi ativada. J2/J3 podem pesquisar offline sem esperar homologação integral do Top50 de produção. Não exigir novo `prossiga` para tarefas seguras em sessão.

A biblioteca `vision_dynamic_replay.py` reutiliza candles já auditados por `offline_vision_month` e `offline_vision_series`, e gera replay determinístico de decisões com volume de cotação USDT em 24h FECHADAS para uma amostra de até 50 contratos, por prefixos, em até 720 decisões. Flags de Top50 de mercado, origem autenticada, direitos live, backtest financeiro aprovado e ordens continuam negativas. Testes de alinhamento, relógio, duplicata, determinismo, não-lookahead e recursos. **Não é autenticação de fonte ou universo histórico global.**


## #354 — CLI privada integrada à decisão D177 (30/10/2026)

`python -m scripts.replay_private_vision_dynamic --manifest /caminho/privado/asset1/manifest.json --manifest /caminho/privado/asset2/manifest.json --first-decision-ms UTC_MS --last-decision-ms UTC_MS --allow-personal-nonproduction-research` audita arquivos ZIP existentes, sidecars e manifests privados em leitura, sem novos downloads, e retorna somente números agregados e SHA do replay 24h de volume cotado na amostra. Sem a autorização de pesquisa pessoal não produtiva, falha antes de ler dados. Não habilita negociação, Top50 de mercado, sinais, feed canônico ou backtest financeiro. Não executar contra arquivos reais sem revisão local do titular; arquivos permanecem privados. Nenhum deploy está incluído.


## J2/J3 #357 — avaliação causal mensal de hipótese líquida, somente pesquisa (30/10/2026)

`vision_costed_oos.costed_vision_monthly_oos` reutiliza séries de meses Vision previamente inspecionadas, alinha múltiplos ativos e ranqueia pela soma das últimas 24h de volume cotado fechado. Regra fixa de tendência/contratendência é selecionada exclusivamente no histórico anterior, com alternativa de permanecer em caixa se não houver valor líquido hipotético positivo; o mês atual nunca treina sua própria escolha. Entrada hipotética no open do candle seguinte, saída no close, taxa/slippage hipotética agregada em bps por lado, benchmark buy-long e drawdown proxy. Não incorpora mark, funding, intrabar, slippage reais, liquidação, alavancagem, fills executáveis, custos de portfólio nem valida edge; `financial_backtest_approved=false` sempre. Não encaminhar a sinal real, ordens ou conta. Amostra restrita ao dataset local; sem autenticação de fonte, direitos de live ou Top50 de mercado. Sem downloads, storage, deploy ou novos gastos.


## J3/STRESS1 #359 — limites intrabar OHLC condicionais (30/10/2026)

`vision_intrabar_stress.py` introduz estresse matemático estritamente offline para uma barra Vision, com margem sintética, alavancagem fixa por avaliação, stop, target, limiar de liquidação proxy por equity e manutenção hipotética, funding assinado e custos Decimal por lado. Como OHLC não informa a ordem dos eventos, retorna **dois limites condicionais**: downside (liquidação/stop antes de target) e upside (target antes de stop), marcando ambiguidade e toques simultâneos. A marcação e a fórmula de liquidação reais da corretora NÃO são inferidas. Não há integração com execução nem estimativa de perda garantida. `financial_backtest_approved=false`, nenhuma ordem, rede, licença, dado canônico ou homologação Top50. Testes de 50x/1x, long/short, ambiguidade, taxa, funding e corrupção. A integração com seleção OOS mensal e CLI é **pendência da issue #359**, não alegar entrega completa.

## J3/PRE21 #407 — regressões do envelope mensal integrado

Exigir: equivalência do caminho legado; ranking de 24h fechado e regra congelada apesar de mutação futura; LONG/SHORT 1x/50x; stop+alvo+liquidação simultâneos; fee/slippage/funding positivos e negativos; monotonicidade de custos com funding constante; contagens de exposição/abstenção/toques; Decimal/contexto, corrupção, determinismo e zero rede. O relatório não pode expor OHLC, símbolos ou paths e preserva todos os gates negativos. CI Linux/docs, Windows/offline e Chrome/PAPER devem validar o SHA final.


## #359 — ligação de stress à seleção mensal OOS sem refitting (30/10/2026)

`vision_stress_oos.audit_costed_vision_intrabar_oos` chama o avaliador causal mensal de J2/J3 para congelar a regra exclusivamente treinada no mês anterior e, no mês OOS, estressa o candle selecionado com os limites condicionais OHLC adverso/favorável da etapa STRESS1. Retorna contagens agregadas de exposições, toques ambiguamente ordenados, condições de liquidação hipotética e resultados condicionais quote do modelo (sem garantia de perda executável). Não refaz ranking com futuro, não otimiza parâmetros no mês de teste, não publica OHLC/ativos ou preços. Não é backtest financeiramente homologado, execução, feed live, autenticação Binance nem validação Top50. A CLI privada ainda não publica a nova modalidade; issue #359 continua aberta até integração final e gates.


## #359 — acesso explícito ao stress OOS no auditor privado (30/10/2026)

A CLI `scripts.replay_private_vision_dynamic` recebeu opt-in `--audit-intrabar-stress` com os 9 parâmetros completos `--stress-margin-quote`, `--stress-leverage`, `--stress-stop-fraction`, `--stress-target-fraction`, `--stress-maintenance-bps`, `--stress-fee-bps`, `--stress-slippage-bps`, `--stress-funding-bps` e `--stress-selection-cost-bps`; recusa parâmetros parciais ou sem opt-in, só lê os manifest/ZIPs privados já existentes, valida antes de calcular, e emite unicamente agregados anonimizados de stress e digest. Alavancagem e margem são hipóteses, não aprovação da corretora; não autentica dados, não prova trajetória intrabar/mark/funding ou liquidação real. Nenhuma ordem, credencial, escrita, rede, deploy ou lucro validado. A CI é requisito antes de merge.


## J3/ROBUST1 #367 — regressões de sensibilidade e integridade temporal

Executar `tests/test_vision_risk_sensitivity.py` e a suíte POSIX privada `test_replay_private_vision_dynamic.py` no mesmo SHA: custo/manutenção adversos não melhoram resultados condicionais sob funding constante, seleção OOS congelada, funding +/- mantidos como alternativas não monotônicas, digest dependente dos parâmetros, 50x vs 1x, perturbação da ordem da amostra, contexto Decimal, inputs inválidos, opt-in completo, nenhum símbolo/ZIP/caminho privado em report, rede e ordens zeradas. Exigir CI Linux/docs, Windows/offline e Chrome/PAPER; nenhum teste local deve ser alegado se não executado. J1/J3 financeiros não homologados.


## J3/PRE17 #369 — tiers PIT e replay de mark/trade

Testar `test_synthetic_risk_tiers.py` e `test_synthetic_mark_replay.py`: faixas contíguas e deduções contínuas, fontes/versionamento `fixture_...`, horários de observação/validade, mudanças somente futuras, marcação usada para risco, preços de trade para stop/alvo, funding cronológico, LONG/SHORT, gap entre ticks, staleness e comportamento legado imutável. CI Linux/docs, Windows offline e Chrome/PAPER no head da PR, comparar SHA e impedir merge vermelho. Resultado não autoriza liquidacão real, aplicação de calendário de funding da venue, ordens ou PnL.


## J3/PRE18 #371 — cobertura temporal de funding

Executar `tests/test_synthetic_funding_calendar.py` junto de `test_synthetic_mark_replay.py` e `test_synthetic_risk_tiers.py`; exigir teste de 0/1/N timestamps, evento perdido/extra/duplicado, igualdade de timestamps entre funding e tick, LONG/SHORT, janelas sem evento, limite de 64, ausência de rede, Decimal sob contexto baixo e caminho legado. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA final; sem dados de conta, ordem ou validação de calendário real.


## J3/PRE19 #373 — replay multi-leg com estado desconhecido

Executar `tests/test_synthetic_portfolio_replay.py` juntamente com `test_synthetic_mark_replay.py`, `test_synthetic_risk_tiers.py` e `test_synthetic_funding_calendar.py`. Validar relógio UTC comum, moeda, IDs/instrumentos únicos, múltiplas posições LONG/SHORT, no-double-count de saídas condicionais, precedência de liquidação, equity e PnL nulos após liquidação, prefix drawdown, gross/signed mark exposure, concentração, funding com calendário, tiers PIT, correlação degenerada, determinismo sob permutação e precisão Decimal. Sem rede, conta ou ordens. Exigir CI Linux/docs, Windows/offline, Chrome/PAPER no HEAD final; o gate não significa backtest financeiro aprovado.


## J3/PRE20 #375 — auditoria de limites globais offline

Executar `test_synthetic_portfolio_risk_limits.py` e `test_synthetic_portfolio_replay.py` com regressões PRE17/PRE18. Casos: net zero versus bruto alto LONG/SHORT, limite de margem agregada/por leg e cap de leverage de abertura, exposição por marcação, concentração e maior instrumento sem arredondamento indireto, saída condicional sem dupla contagem, drawdown causal por checkpoint e estado posterior de violação, liquidação simultânea e impossibilidade de conhecer PnL/exposição, Decimal inválido e contexto independente, ordem das legs determinística, ausência de rede/ordens. CI docs/Linux, Windows/offline e Chrome/PAPER no HEAD final, review e SHA antes do merge. Sem dados live ou aceitação financeira.


## J1/EXIT2 #377 — prova offline 52→50→36000

Executar `tests/test_j1_private_bybit_capture.py` e `tests/test_j1_bybit_top50_closed_hour_rank.py` no SHA da PR. Cenário de 52 bases elegíveis, ranking com 24 velas 1h fechadas por ativo e dupla varredura de instrumentos, seleção das 50 maiores, uma página 720h por ativo, 36.000 candles em SQLite privado, replay PIT e 0600, 154 GETs injetados, nenhum socket ou ordem. Cenário com 49 candidatas diante de `max_assets=50` aborta antes da criação de DB. Preservar regressões legado `expanded-13`, conferir validações de clocks e falhas 10006. CI docs/Linux, Windows/offline, Chrome/PAPER e revisão no SHA exato antes de merge; não alegar que fixtures validam universo Top50 de mercado.


## J1/EXIT3 #379 — teste único de continuidade PIT em 50 ativos

Com transporte inteiramente injetado, executar 52 identidades revisadas com 50 selecionadas; 50×720 velas fechadas iniciais, mais 2×50 velas futuras em duas janelas UTC consecutivas. Verificar 3 PIT com horários observados distintos, 36.100 candles, auditor independente `audit_private_bybit_j1_progress`, integridade SQLite, replay dos pages, modo 0600 e 462 GETs sem rede. 462 fica abaixo do cap estrito 500 do transport, não é estimativa de consumo garantido no mercado. Testar risco de mudança de ranking (falha antes de append inválido), opt-in, restrições de tempo, 10006, legado. CI Linux/docs, Windows/offline e Chrome/PAPER SHA final, revisão e merge sem produção.


## J1/EXIT4 #381 — teste adversarial de churn

Além da fixture estável de 52→50→36.100 velas/3 PIT, variar classificação das 24h fechadas: T0 exclui um candidato; T1 esse candidato sobe, desloca o membro número 50 e é backfilled 720+1 horas; T2 membro removido retorna, preenchendo só lacuna de 2h (nunca 720h novamente). Auditor deve encontrar 51 membros historicamente armazenados, 50 ativos em cada PIT, replay íntegro, total condicional 36.821 velas, 464 GETs injetados (<500) e zero sockets. Testar falha de GET/10006 ou página contaminada antes do PIT, sem limpar DB. Manter regressões antigas de 13 e de 50 estáveis; aceitar apenas com CI docs/Linux, Windows e Chrome no SHA final, revisão e merge sem produção.


## J4/RUNNER1 #383 — trailing sem envio

Executar `tests/test_paper_runner_trailing.py` com fixtures realmente armazenadas no `SQLitePaperPositionJournal`, preenchimentos 50/30/14 até runner de 6, LONG/SHORT, ratchet e gatilho no tick seguinte, preenchimento parcial/UNKNOWN que bloqueia monitor, preços/timestamps inválidos, parâmetros bps/staleness, contexto Decimal, rede desativada e banco invariável. CI docs/Linux, Windows/offline, Chrome/PAPER no SHA final, revisão e merge sem produção. A regressão comprova cálculo de limiar, não gatilho intrabar, fill, stop nativo ou sucesso financeiro.


## J5/PRE14 #385 — runner no mobile sem proteção fictícia

Regressões `test_paper_runner_mobile.py` + `test_paper_margin_mobile.py` + QA Chrome/PAPER: posição PAPER 100 inicial sem fills (aguardando), OPEN com EXIT pending/UNKNOWN (reconciliar), preenchimentos 50/30/14 para saldo 6 (runner confirmado, NÃO protegido), plano sem runner, CSP/escaping, teclado/tablet, no-network, journal imutável. Inspecionar em `PaperPositionInspection` com leitura RO, nunca abrir transação de escrita, somar exposições cross-instrument ou alegar stop nativo. CI Linux/docs, Windows offline e Chrome/PAPER no HEAD final antes do merge.


## J4/RUNNER2 #387 — sobrevivência a restart e falhas de journal

Em `tests/test_paper_runner_journal.py`, criar posição PAPER com fills 50/30/14 e runner 6, iniciar journal separado, adicionar marks 100→102→103→102, reabrir em outra conexão, conferir stop hipotético monotônico e `TRIGGERED_HYPOTHETICAL_ONLY` terminal sem ordens. Exercitar replay de último tick exato, conflito de preço com mesmo timestamp, gap/staleness, identidade ou política divergentes, arquivo ausente, hash adulterado, tabela estrangeira, posição ainda com parciais não confirmadas e conservação do banco AUTO4. Rede desabilitada, nenhuma integração Binance/Bybit. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA final, revisão e merge seguro sem produção.


### J4/RUNNER3 #391 — critérios adicionais
Exigir regressões offline do runner residual: proibição antes de preencher parciais, conservação de unidades inicial/runner, `tranche_step=0` só para residual, no-overfill/dupla reserva, UNKNOWN retém quantidade, cancel libera só parte não preenchida, replay idempotente, gatilho RUNNER2 stale/corrompido negado, LONG/SHORT, fail-closed após deriva de checkpoint, ausência de GET/POST, e nenhum stop nativo ou order sender. Validar docs/Linux, Windows/offline e Chrome/PAPER em head SHA exato, rever diff e integrar só sem produção. Mesmo sucesso total não libera J1/J4/J6, dados de mercado ou trading real.


### J5/PRE16 #393 — regressões de estados pós-RUNNER3
Reproduzir em SQLite real de fixture: runner 6 unidades após saídas 50/30/14, reserva RUNNER3, UNKNOWN, CANCEL, parcial 2, cancelamento residual, FILL4 e fechamento. Validar prioridade da reconciliação, quantidades Decimal e sinais de stop/ordem sempre false, ausência de consolidação ou rede, semantic HTML/CSP PT-BR e preservação do caminho legado sem runner. Testar long/short e recusar evidência RUNNER2 de checkpoint anterior. Gates: CI docs/Linux, Windows/offline, Chrome/PAPER no head SHA, revisão e merge não produtivo; sem J1/live.


### J6/PRE4 #395 — recuperação causal PAPER após gatilho fictício
Cenários com SQLite de fixture e sem chamada de corretora: gatilho ausente bloqueia criação, gatilho comprovado reserva `tranche_step=0` uma vez, crash/restart conserva apenas PENDING e ID, UNKNOWN/partial/cancelled nunca retentam, fechamento após FILL PAPER explícito, ambos lados LONG/SHORT, concorrência com uma reserva, corrupção/stale antes da escrita, no-network e ausência de atualizações em RUNNER2. Todos os resultados `orders_sent=false`, `native_stop_verified=false`. CI docs/Linux/Windows/Chrome, revisão SHA final e squash sem produção; não autorizar J6 de mercado real.


### J6/PRE5 #397 — demonstração operacional isolada
Executar `python -m scripts.demo_paper_runner_close_flow` somente com fixtures locais, verificar contabilidade 100=94+6, reserva PENDING 6 sem FILL, restart sem segundo ID, FILL explícito final 6, saldo 0 e UI J5 refletindo encerramento PAPER. Testes determinísticos em duas execuções, bloqueio de socket/urllib, limpeza TEMP, stdout sanitizado e rejeição de parâmetros de endpoint/credencial. CI docs/Linux, Windows/offline e Chrome/PAPER SHA exato mais revisão; nenhuma autenticação, dados de mercado, lucro ou ordem real decorrem da demonstração.

### J6/PRE6 #399 — auditoria read-only de incidentes
Executar `test_paper_runner_incident_audit.py` por discovery junto de regressões RUNNER2/RUNNER3. Cobrir runner sem proteção, NOT_ACTIVATED/TRACKING/TRIGGERED, PENDING/UNKNOWN, fill parcial e cancelamento, checkpoint superado pela reserva AUTO4, journal ausente/digest corrompido, JSON sem caminho/ID/preço e imutabilidade/no-network. Validar que relatório bloqueado não resulta em retry, ordem, stop ou confirmação financeira. CI Linux/docs, Windows/offline e Chrome/PAPER no SHA da PR continuam obrigatórios; não é homologação prospectiva ou financeira.

### J6/PRE7 #401 — matriz de incidentes reproduzível
Executar `test_paper_incident_matrix.py`, PRE6 e regressões PRE4/PRE5. Verificar determinismo de duas matrizes, limpeza TEMP no Windows, no-network, CLI sem parâmetros operacionais, 11 cenários, quatro PASS e sete BLOCKED_EXPECTED, zero FAIL, incluindo stale RUNNER2, journal RUNNER2 ausente e mudança observada entre leituras; validação exige código, severidade, reconciliação e invariantes quantitativas independentes do status, e os gates de prontidão devem ser rebaixados quando testes falham, contabilidade 100=94+6 e reserva concorrente única. O JSON não pode conter caminhos, símbolo, preço, conta ou PnL. CI verde demonstra somente replay offline de contrato.


### J6/PRE8 #403 — observabilidade batch de posições PAPER

Usar SQLite real com duas posições no mesmo AUTO4, símbolos diferentes e checkpoints diversos; exigir classificação PRE6 equivalente, snapshot único, ordem de seleção ordinal, sem ID/símbolo/paths. UNKNOWN em um slot eleva severidade global, mas não confunde a outra posição. Idade fora do cutoff/futuro bloqueia o slot. Corrupção de apenas um registro ou AUTO2 opcional inválido bloqueia **todos os slots** sem resultado parcial. Validar no-network, read-only, rejeição de IDs repetidos, limites 128/idade, CLI sem argumentos live, determinismo e regressões PRE6/PRE7. CI Linux/docs, Windows/offline e Chrome/PAPER no SHA final; revisão e merge apenas sem produção, não homologa J6.


### J6/PRE9 #405 — pipeline causal completo com somente FILL de fixture

Executar `python -m scripts.demo_full_offline_paper_lifecycle` duas vezes e comparar relatórios. Conferir mesma intenção OPEN gerada por J2/RiskGate e reconhecida em AUTO2/AUTO4, zero posição antes de evento FILL, abertura 2 unidades explícita, parciais 1+0,60+0,28, runner 0,12 REDUCE_ONLY PENDING sem FILL, replay/restart sem duplicação e fechamento somente após FILL sintético final com cross-check AUTO2 e PRE8. Testes de no-network, saneamento stdout, rejeição de flags de trading, recursos TEMP removidos e regressões PRE4-PRE8. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA final; revisão de segurança/merge sem deploy. Não confirma J1, segurança de 50x ou J6 prospectiva.


#### Revisão PRE21 — causalidade explícita e métricas por margem

A regressão adicional compara a primitiva `causal_oos_bar_choice` a uma seleção manual por volume das 24 barras anteriores e à direção dos dois closes anteriores; alterar volume/close na barra escolhida ou em barras futuras não altera o resultado da decisão. O relatório de stress deve incluir, por fold e no agregado, as somas líquidas condicionais normalizadas pela margem fixa hipotética por exposição, calculadas em contexto Decimal de alta precisão. Nenhuma métrica representa retorno composto ou exposição real da carteira.



### J3/PRE22 #409 — grade OOS financeira com seleção fixa

Executar `tests/test_vision_stress_sensitivity.py` junto com PRE21 (`tests/test_vision_stress_oos.py`) e regressões do motor intrabar. Duas alavancagens (1x/50x) sobre o mesmo histórico mensal devem preservar a **mesma** seleção e as mesmas contagens por fold; resultados das linhas devem ser os obtidos diretamente pelo auditor PRE21. Custos adicionais em cenário de exposição/termos fixos não podem melhorar o ramo líquido condicionado. Cobrir permutação de ativos, duplicidade de cenários, floats, limite 2–6, flags live/order falsas, digest, saída sem símbolos/paths, proibição de rede e detecção de contagens divergentes (falhar fechado). Documentar decisões D199 e aceitar somente com CI docs/Linux, Windows/offline e Chrome/PAPER SUCCESS no SHA exato, revisão e merge sem produção. J1 #2/#319 continua dependente de evidência privada de worker VPS, que **não** foi obtida pelo executor PRE22.


### J3/PRE23 #411 — opt-in da grade OOS 1x versus Nx em Vision privada

Criar dois manifests ZIP/CHECKSUM de fixture em POSIX; executar `private_vision_dynamic_replay` e CLI com `--audit-oos-leverage-pair`, `--audit-intrabar-stress` e todos os termos. Checar que o JSON `hypothetical_oos_leverage_pair` casa com chamada direta PRE22 para `OfflineVisionMonth` já auditados, ordinais 1x/Nx, margens iguais, nocionais distintos, contagens congeladas por fold, nenhuma chave/símbolo/caminho no stdout, nenhuma rede/escrita. Rejeitar N=1, falta de flag stress, parâmetros incompletos e modo concorrente de shock; preservar resposta sem flag. Regressão PRE21/PRE22 e toda CI Linux/docs, Windows/offline (skips POSIX) e Chrome/PAPER no SHA final; só merger após revisão segura, sem VPS/deploy.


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


## J1/OPS1 #429 — matriz de observabilidade

Executar `python3 -m unittest discover -s tests -p test_j1_ops_status.py -v` (28 testes POSIX, skips Windows esperados), `compileall`, docs gate, CI Linux/Windows/Chrome. Cobrir arquivo faltante, log em espera, recibo duplo zero, status final, 3 PITs, integridade, replay, 720h por ativo, churn 50..52, falha 10006, falha de leitura, JSON adulterado/chaves duplicadas, symlink/hardlink e limite de tamanho. Nunca atestar mercado Top50, sessão ativa ou negociação live por fixture, sem rede, SQLite, ordens, cron ou deploy.


## J1/OPS2 #429 — validação de ranking local por 24h fechadas

Testar 24h iniciais e pelo menos 3 fechamentos adicionais por fixture sem GET; 52 candidatos revisados e Top50 apenas quando todas as 52 séries tiverem 24 velas; abstenção quando faltar o 52º; alteração de ranking sob novo candle; idempotência de replay; ACK inexistente, vela aberta, frame atrasado, incompatibilidade PIT e gaps fail-closed. Executar `python3 -m unittest discover -s tests -p test_j1_ws_hourly_research.py -v`, `compileall`, documentação e CI Linux/Windows/Chrome antes e após merge. A ausência de GETs no teste NÃO constitui homologação WS live nem prova Top50 global.


## J1/OPS3 #429 — validação offline de sessão, segurança e falha

Executar python3 -m unittest discover -s tests -p test_j1_ws_supervisor.py -v, test_j1_ws_owner_lock.py -v, suíte completa, compileall, check_docs e CI Linux/Windows/Chrome. Exercitar 52 tópicos, ACKs duplicados/falsos/correlacionados, frame preACK, desconexão, reconexão, gap, vela aberta, heartbeat, orçamento e exclusão mútua owner-only 0700/0600 contra symlinks e hardlinks; testes POSIX pulados no Windows. Não interpretar fixtures como prova de feed real, mercado global ou lucro.


## J1/OPS4 #429 — piloto restrito de instrumento e WS

Testar test_j1_ws_owner_pilot.py em Linux POSIX: gate negativo sem I/O, dois GETs paginados para 52 membros, fail-stop 10006, menos de 50 candidatos, cursor repetido, propriedades 0700/0600, persistência de escopo com digest e reutilização sem GET, clock/expiração >48h, journal separado da SQLite REST, lock, estado de saúde sanitizado e zero ordens. Rodar suíte completa Linux/Windows (skips POSIX documentados), compileall, docs e Chrome/PAPER no SHA da PR e pós-merge. Uma fixture sintética não valida a disponibilidade WS live nem Top50 marketwide. Prova real owner-only fica para gate posterior; não rodar captura EXIT5.


## J1/OPS5 #429 — testes de renovação PIT sem recaptura REST

Rodar `python3 -m unittest discover -s tests -p test_j1_ws_owner_pilot.py -v`, suíte completa, `compileall`, `scripts/check_docs.py`, CI Linux/docs+Windows/offline+Chrome/PAPER no SHA exato antes/pós merge. Exercitar: primeiro catálogo 52 candidatos em 2 páginas, lease seguinte sem GETs, após 49h catálogo novo e 2 épocas imutáveis sem sobrescrever o primeiro, next lease sem GET, erro 10006 fail-stop sem criar epoch, churn 52→51 bloqueia sem iniciar WS, época com nome/permissão/código alterados recusada, auditoria não aplica revisão posterior ao fechamento anterior; nenhum GET de velas, ordem, alteração da SQLite REST ou implantação. Windows salta contratos POSIX. Fixture não certifica live nem Top50 global.


## J1/OPS6 #429 — testes de serviço desativado e health

`python3 -m unittest discover -s tests -p test_j1_ws_service.py -v` cobre 17 testes: gates antes de qualquer I/O, classe de erro e códigos de saída (10006 fatal vs transporte transitório), config inválida, paths de injeção, cancelamento de operador, template sem instalação, opt-ins e hardening, última observação recente/antiga/futura/corrupta, owner 0700/0600, symlink/hardlink e ausência de alegação de PID vivo. Executar `compileall`, opcional `systemd-analyze verify` sobre unidade **renderizada localmente**, check_docs e CI Linux/docs, Windows/offline, Chrome/PAPER antes/pós-merge; o template não pode ativar rede sozinho.


## J1/OPS7 #429 — teste de assinatura Bybit linear única

Executar `python3 -m unittest discover -s tests -p test_j1_ws_supervisor.py -v`, `test_j1_ws_owner_pilot.py`, `compileall`, docs gate e a suíte CI completa Linux/Windows/Chrome. Fixtures: 52 tópicos em **um único** pedido, ACK com `req_id` omitido, vazio ou correto, IDs incorretos, ACK duplicado, falha explícita, frames pré-ACK, replay, gap, heartbeat e ausência de rede/ordens. O sucesso offline não valida entrega live; uma futura sondagem owner-only deve comparar ACK da Bybit real e o registro sanitizado antes de habilitar `systemd`.


## J1/OPS8 #429 — piloto de handshake read-only sem REST nem SQLite

Testar `python3 -m unittest discover -s tests -p test_j1_ws_linear_live_probe.py -v`: 52 tópicos enviados num único subscribe, ACK `req_id` omitido/vazio/esperado, ID errado, NACK/ACK duplicado, pre-ACK sem certificação, vela aberta/fechada estrita, frame inesperado, clock inválido, ping/pong, timeout, transporte sem reconexão, limite 90s/1024 frames, opt-ins negativos antes de abrir socket e usuário root bloqueado. Executar compileall e CI Linux/docs, Windows/offline, Chrome/PAPER no SHA head e pós-merge. Probe live owner-only requer gate operacional separado, não é executado por CI; não altera banco REST EXIT5.


## J1/OPS9 #429 — envelope de 52 tópicos e aborto ao atingir frame cap

Testar `test_j1_ws_supervisor.py`, `test_j1_ws_service.py`, `compileall`, suíte Linux/docs+Windows/offline+Chrome/PAPER no SHA head e pós merge. Verificar: default 4.096 frames preservado, limite global 200.000, serviço 300/3300/3590 segundos = 52×duração + 4.096, 6 frames recebidos sob cap 6 após ACK não podem virar sucesso, saída 66 e restart bloqueado em cap, 10006 e integridade; opt-ins e segurança anteriores. Não realizar execução real Bybit, REST GET, intervenção na VPS, release ou ordens.


## J1 OPS23 — agendamento UTC one-shot VPS (sem deploy)

Executar `python -m unittest discover -s tests -p test_j1_ops23_once_timer.py -v` no Linux/Windows com skips POSIX justificados. Cenários: calendário absoluto, 15min de antecedência, timeout/late/cold boot fail-closed, NTP ausente/perdido durante espera, SHA trocado ou árvore suja, conta root, symlink, permissão da pasta 0700, claim 0600 atômico, segundo disparo sem rede, falha de espera, 10006 ou outras abstenções OPS22 preservadas, saída de subprocesso inesperada sem vazamento, zero dados/ordens. Verificar `systemd-analyze calendar` e `systemd-analyze verify` com unidades geradas para paths reais de um ambiente controlado; o runner CI não possui o executável VPS, logo erro de caminho inexistente em fixture CI não é prova de falha da VPS. Gates GitHub Linux/docs, Windows/offline, Chrome/PAPER no head e pós-merge. Gate VPS futuro exige revisão SHA, NTP ativo, CI, não duplicidade com serviço legado, permissões, quota e prova real. Não tocar VPS antes disso; não chamar CI de homologação de mercado.


## J1/OPS27 #474 — auditor causal offline para rollover e no-go 24h

Rodar `python -m unittest discover -s tests -p test_j1_ws_close_causal_gate.py -q` e regressões OPS21/OPS22/OPS26, pipeline WS, supervisor e serviço; verificar compileall, documentação e CI Linux/docs, Windows/offline, Chrome/PAPER no head exato e após merge. Testes incluem 6/6 same-venue sem aprovação, cada divergência financeira, bandas disjuntas (+1,2..1000,1001..5000,>5000ms) por confirmação, multirow com validação integral, close duplicado, ACK ausente, símbolo/tópico errado, relógios de recebimento invertidos, server posterior ao receipt, stale, grid irregular, OHLC inválida, período sem close, referência fora da janela e caps. Falhas retornam somente status allowlisted, contadores parciais zerados, zero GET/storage/trades; mesmo 6/6 deve ter `continuous_collector_authorized=false`. Não executar código de coleta real ou instalação systemd nesta validação. Critérios operacionais e decisão D233 em `docs/J1_OPS27_CAUSAL_ROLLOVER_GATE.md`.


## J1/OPS28 #476 — fronteira causal pré-ACK do supervisor multiativo

Rodar `python -m unittest discover -s tests -p test_j1_ws_supervisor.py -q` e regressões pipeline, lock/serviço e causal OPS27 com fakes offline: antes do ACK um close válido não é armazenado mesmo se ACK chegar depois; ACK seguido de close posterior permite **somente** esse frame; apenas frames pré-ACK + ACK + EOF não geram candles; envelopes estruturais e tópicos inesperados falham com 0 writes; 129 frames pré-ACK contra limite 128 abortam; ACK omitido/incorreto/duplicado continua fail-stop; desconexão não promove buffer, nem mascara ausência de hora no ranking causal. Mensagens anteriores ao ACK não são reprocessadas, contadores `early_frames_buffered=0` e `preack_frames_discarded` preservam sigilo, `http_gets=0`, sem ordens. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA exato antes/pós merge, sem deploy, mudança temporal canônica ou alteração SQLite REST.


## J1/OPS29 #478 — soak de 30 horas em fake transport

Rodar `python -m unittest discover -s tests -p test_j1_ws_multihour_soak.py -q`, regressões de `test_j1_ws_supervisor.py`, `test_j1_ws_hourly_continuity.py`, `test_j1_bybit_ws_offline_pipeline.py`, `test_j1_ws_close_causal_gate.py` e `test_j1_ws_service.py`, documentação/compileall, CI Linux/docs, Windows/offline, Chrome/PAPER no head exato e pós-merge. Prova sintética: 30 leases limitados de 1h já fechada, 2 contratos, 60 eventos confirmados gravados em SQLite **temporária** e 7 auditorias 24h consecutivas; reconectar apenas em transporte, pré-ACK não promovido, ACK válido por lease, mesma identidade PIT e rankings somente depois dos fechamentos. Testar gap por membro, replay idempotente, divergência do mesmo candle, timestamp > end, ACK errado, malformed, fingerprints distintos, decisão UTC não consecutiva, rank ausente e rejeição de sequência curta >72h/inputs alterados. Flags de proveniência, service liveness, marketwide Top50 e negociação sempre falsas. Sem rede real, deploy VPS, migração REST, 24/7 systemd ou ordens; simulação não autoriza coleta 24h.


## J1/OPS30 #480 — observador público WS shadow, sem ingestão

Executar `python -m unittest discover -s tests -p test_j1_ws_shadow_observer.py -q`; regressões `test_j1_ws_rest_one_candle_probe.py`, `test_j1_ws_supervisor.py`, `test_j1_ws_close_causal_gate.py` e `test_j1_ws_multihour_soak.py`, suites Python e CI Linux/docs, Windows/offline, Chrome/PAPER antes/pós-merge no SHA exato. Casos com fake session: 2 tópicos e close pós-ACK, close pré-ACK jamais promovido, nenhum ACK, ACK errado/duplicado, silêncio, idempotência e contagem de duplicatas, open update, 5 bandas de excesso, frame multirow com segunda linha inválida/sem parcial, tópico estranho, chaves/array, relógio de servidor futuro, schema financeiro inválido, limite 128 pré-ACK e orçamento, CLI sem permissões e default sem conexão. Assert de nenhuma gravação/REST/ordem e nenhum símbolo/preço/timestamp absoluto no relatório. Prova real não faz parte deste PR; avaliação de cobertura 50 global e serviço 24/7 continuam proibidas sem gate específico.


## J1/OPS31 #482 — timer finito VPS para shadow, sem integração produtiva

`python -m unittest discover -s tests -p test_j1_ops31_shadow_timer.py -q`, regressões OPS30/OPS23, CI Linux/docs, Windows/offline, Chrome/PAPER em SHA head e pós-merge. Adversariais: calendário exato UTC e lead 60s; owner non-root, NTP, git SHA/tree, concorrência service, state 0700/owner, symlink e nested paths; claim O_EXCL 0600 antes da rede e impossibilidade de retry; stdout/stderr filho nunca ecoados; validar flags de autorização false, zero REST/writes/ordens, bands de closed/open consistentes, orçamento e returncode de sucesso/abstenção; unit systemd render-only, Restart=no, Persistent=false e sem recorrência. Nenhuma validação CI significa execução real VPS nem Top50/24h homologado. Critérios em `docs/J1_OPS31_SHADOW_ONESHOT.md`.


## J1/OPS32 #484 — matriz causal Bybit/Binance offline (D238)

Foco: `python -m unittest discover -s tests -p test_j1_causal_source_decision.py -q` (15 testes locais novos, não equivalem a suíte total). Rodar também regressões OPS27/29/30/31 e CI Linux/docs + Windows/offline + Chrome/PAPER no head SHA e pós-merge. Casos: Bybit WS `confirm=true` com timestamp no intervalo ou >end, ausência de ACK, frame malformed e multirow; Bybit REST pós-cutoff +60s, retorno inválido e 10006; Binance WS `k.x=true` e evento E após T, false/clock/quantidade; Binance REST 12 colunas e endpoint sem final flag. Falso 6/6 entre horas, divergência OHLCV, volume base/turnover quote, no-lookahead, stale, price/venue mismatch, duplicata, relatório não sensível e ausência absoluta de autorização para gravar. Não fazer chamadas reais nem ativar o coletor enquanto D233 impedir admissibilidade temporal.


## J1/OPS33 #486 — prova Binance shadow finita offline D239

Teste focal `python -m unittest discover -s tests -p test_j1_binance_shadow.py -q` (20 testes locais sob shims temporários; suíte integrada GitHub deve passar independentemente); regressões OPS31/32, CI Linux/docs + Windows/offline + Chrome/PAPER no SHA head e pós-merge. Cenários: subscribe combinado `id` único, ACK inválido/duplicado, pré-ACK não promovido, congelamento do relógio limitado, frame budget 1024 e sessão 180s, wrapper/symbol mismatch, `x=true` apenas da hora UTC fechada, evento E/recepção, `x=false` aberto, volume/turnover Decimal, OHLC, duplicate/conflito, stdout sanitizado, e claimed O_EXCL sem retry, root/NTP/git/permissões e units OFF. Proibir rede real, REST/SQLite, deploy ou trading. Ver `docs/J1_OPS33_BINANCE_FINITE_SHADOW.md`.


## J1/OPS34 #488 — USD-M/crypto PIT e ranking de 24 fechamentos Binance

Testes focais `python -m unittest discover -s tests -p test_j1_binance_top50_pit.py -q`, regressões de OPS32/OPS33, docs/sintaxe e suites GitHub Linux/docs, Windows/offline e Chrome/PAPER (pré/pós-merge head exato). Cobrir catálogo exchangeInfo pre/post e digests, declaração de completude não autenticadora, metadados distintos (UM/CM, USDC, futuro com vencimento, TradFi), registry SHA e as-of, 52 candidatos sintéticos sem marketwide, 23/25 horas, gap/duplicata/reordenação, consulta antes do fechamento, requisições sequenciais sem overlaps, OHLCV/quote/base/taker, endpoint errado, preços adversariais e aggregate OPS33 não reconstituível. Proibir network real, deploy VPS, escrita SQLite, cron, ordens e uso de `serverTime` do exchangeInfo como relógio.


## J1/OPS35 #490 — snapshot metadata-only Binance finito (D241)

Foco `python -m unittest discover -s tests -p test_j1_binance_metadata_probe.py -q` (16 testes locais em shim compatível, confirmar suíte de integração no GitHub). Cobrir defaults sem rede, root/opt-in, 2 GETs exatos, fail-stop HTTP, JSON duplicate/NaN/oversize, catalog drift, clock, registry as-of antes de GET, conta de elegíveis/desconhecidos/excluídos e flags de não autorização. Regressões OPS34/33 e CI Linux/docs, Windows/offline, Chrome/PAPER head/pós-merge; nenhum deploy, acesso à VPS, API live ou SQLite enquanto a issue for implementada.


## J1/OPS35 D242 — censo sem registro PIT e regressões

Suíte focal ampliada de 16 para 26 testes em `test_j1_binance_metadata_probe.py`: registry ausente no modo catalog-only, rejeição de registro mesmo fresco, flags fail-closed, sem símbolos/segredos, opt-in nonroot, clock, delta entre snapshots, duplicate JSON, expiração da identidade no primeiro GET ou antes do segundo, e CLI sem leitura do registry em modo de censo. Regressão `test_j1_binance_top50_pit.py` 26 testes. Testes locais em ambiente shim 52/52 PASS, compileall PASS; CI GitHub Linux/docs, Windows/offline e Chrome/PAPER no SHA de head e pós-merge obrigatória. Nunca afirmar que o censo validou Top50/contrato USD-M.


## J1/OPS36 #493 — 24h de candles fechados Binance em fake transport

Executar `python -m unittest discover -s tests -p test_j1_binance_ws_24h_replay.py -q`, regressões OPS32 `test_j1_causal_source_decision.py`, OPS33 `test_j1_binance_shadow.py`, OPS34 `test_j1_binance_top50_pit.py`, compileall/docs e CI Linux/docs, Windows/offline, Chrome/PAPER em SHA head e após merge. Casos: dois símbolos ×24h, 52 sintéticos não marketwide, digests determinísticos, quote x base, gap/duplicata/UTC fora de ordem, pré-ACK/open/futuro, catálogo pré-close/recebimento WS pós-close, registro PIT stale/futuro, novos contratos e deriva da identidade de contrato selecionado. A validação é de lógica offline, NÃO comprovação de coletor ativo, dados de mercado, Top50 nem profit. Não executar nada na VPS ou negociar.

J1/OPS37 #495: regressao test_j1_binance_metadata_probe.py com 7 casos novos cobrindo root catalog, missing field, invalid or duplicated row, clock, JSON duplicate, catalog drift, unknown HTTP/fetch, e sem leaks. Regressao OPS34/36; CI Linux/docs + Windows/offline + Chrome/PAPER no SHA head final e main pos merge; sem GET/WS, VPS, dados persistidos ou ordens.


## J1/OPS1 D245 — health observacional do banco local (issue #429)

Focal `python -m unittest discover -s tests -p test_j1_local_health.py -q`; regressao `test_backfill_storage.py` e `test_storage_invariants.py`, compileall e CI Linux/docs, Windows/offline, Chrome/PAPER. Exigir testes sobre janela 24h fechada, ausencia de candle, candle adulterado, checkpoint parcial/retroativo/futuro, snapshot PIT ausente/expirado/ambiguo, JSON duplicado/rank falso, escopo exchange/market, nonroot CLI, banco ausente nao criado e bytes do SQLite inalterados. O exit code 0 e apenas integridade local, jamais `marketwide_top50_verified=true`, nem indicacao de systemd ativo. Sem VPS, coleta/ordens ou migracao. Gate J1 #2 permanece aberto.


## J1/OPS1 D246 — regressões de integridade dos valores persistidos

Testar `test_j1_local_health.py`, `test_backfill_storage.py`, `test_storage_invariants.py`; CI Linux/docs, Windows/offline, Chrome/PAPER no SHA de PR e validação pos merge. Injetar fixture SQLite com schema real de 13 colunas, 24h por símbolo, strings Decimal; alterar individualmente preços zero/negativo, high/low incoerentes, volume negativo, NaN/Inf/expoente extremo, numérico REAL/float, qualidade nao confirmada, coluna OHLC ausente, checkpoint duplicado/ausente. No Windows, abrir/concluir conexão com `closing(...), conn` antes da limpeza de arquivos temporários. `marketwide_top50_verified`, `canonical_ohlcv_approved`, serviço 24/7 e ordens permanecem false mesmo com teste verde.


## J1/OPS1 D247 - auditor independente WS owner-only

Suíte focal `test_j1_ws_owner_readonly.py` e regressões de `test_j1_bybit_closed_stream_cache.py`, `test_j1_ws_owner_pilot.py`, `test_j1_ws_multihour_soak.py`. Provar opt-in sem I/O default, checks POSIX, diretorio privado, PIT antes de close e expiry, journal invalidado, janela 24h de 52 candidatos fixture, amostra parcial sem rank, digest corrompido, sigilo e zero trades. CI PR Linux/docs, Windows/offline, Chrome/PAPER; o Windows deve skip apenas provas POSIX nonroot. Comparar SHA head e merge. Sem banco VPS nem chamadas externas.


## J3/PRE28 #500 — matriz de risco causal por correlação

Testes `test_synthetic_portfolio_correlation_gate.py` e regressões PRE19 `test_synthetic_portfolio_replay.py`, PRE20 `test_synthetic_portfolio_risk_limits.py`, mark `test_synthetic_mark_replay.py`. Cobrir LONG/LONG, LONG/SHORT, SHORT/SHORT, sem variância, min amostras, future tick alterado sem retroceder prefixo, saída condicional, liquidação desconhecida, limites PRE20, 1 leg, ordenação/digest, precisão Decimal/inputs inválidos, limite 256, ausência de network/trades. CI completa Linux/docs, Windows/offline e Chrome/PAPER e revisão SHA antes do merge. Todos os resultados permanecem sintéticos, sem rentabilidade ou trading homologado.


## J1/TOP50 D249 — auditoria plena de contrato basico por 24h UTC fechadas

Validar `python -m unittest discover -s tests -p test_j1_marketwide_closed24h.py -q` sem rede e regressões de transporte/Bybit PIT, compileall/docs e CI Linux, Windows/offline e Chrome/PAPER. Casos fixture: 822×24h em sete lotes limitados (max 121 GET por run), dados alterados, relógio UTC, contratos malformados/duplicados, OHLCV e timestamps, drift de catálogo, reentrada idempotente, atomicidade apos falha, SQLite adulterado, owner gates e symlink. Teste real só por cia-probe na VPS sem retries, após CI head/merge. Flag Top50 verdadeira permanece proibida até prova independente crypto-only, mercado elegível, ranking completo e PIT contínuo.


## J1/TOP50 D250 — diagnóstico sanitizado de abstain, sem retry

Regressões no `test_j1_marketwide_closed24h.py` devem provar códigos allowlisted para `kline_not_24_closed_hours`, OHLCV inválido, HTTP/transport e mensagens arbitrárias contendo identificadores; preservar contrato salvo e contadores em falha. Não imprimir símbolos, preço, URL, corpo ou exceção de provedor. CI Linux/docs, Windows/offline, Chrome/PAPER no head exato antes de merge. Prova VPS D249 4/822, 96 velas, sem partial e DB íntegro, NÃO diagnostica o quinto GET retrospectivamente. A próxima execução de mercado depende de análise de segurança, capacidade e janela fixa, e não reconsulta automaticamente.


## J1/TOP50 D251 — Decimal científico estritamente limitado

Testar `_dec` com `1.2E-8`, `0e-8`, `3e+2`, extremos e expiração; rejeitar `NaN`, `Infinity`, `-1e-8`, `1e49`, `1e-49`, string longa, não ASCII, float, expoente malformado. Simular 24 barras com preço/base volume/cotação científicos; preservar TEXT exatamente no SQLite e validar replay sem novo GET de contrato já concluído. Em falha de valor, mostrar apenas nome do campo allowlisted e categoria, nunca texto recebido. CI Linux/docs, Windows/offline e PAPER no SHA, sem requisições reais nos testes. Até nova evidência do servidor não atribuir `invalid_candle_decimal` antigo a notação científica.


## J1/TOP50 D252 — contrato sintático único catálogo/GET

Provar offline que `_catalog` permite bases de 1 e 28 caracteres e `kline_url` + `instruments_url` + `BoundedBybitPublicClient.get` aceitam as mesmas formas; rejeitar base vazia, 29 caracteres, caracteres não ASCII, barras, espaços, sufixo USDC, minúscula e duração da janela inválida. Teste independente de sistema operacional `tests/test_j1_bybit_symbol_shape_contract.py`, regressões do transporte e da captura `test_j1_marketwide_closed24h.py`. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA exato. A falha real foi `invalid_kline_window` com 20 contratos preservados, o comprimento do nome reprovado não foi publicado. Gate J1 ainda exige elegibilidade cripto independente/continuidade.


## J1/TOP50 D253 — survey incompleto sem falsificar ranking

Testes de 0, 8, 10 e 23 velas com horários contíguos, preço/volume/turnover válidos, contagem explícita de observações incompletas e marcações `top50_basic_count=0` e `marketwide_top50_verified=false`. Simular survey com 60 membros, 1 curto, verificar 59 completos, 1 incompleto, 0 remanescentes, 24*59 velas completas, digest do Top50 SOMENTE do subconjunto não representativo; replay não repete GET. Corromper JSON/digest do curto ou metadata launchTime e provar FAIL-STOP antes de novo GET kline. Falhas com gaps, valor inválido, futuro ou schema seguem abort. Validar CI Linux/docs, Windows/offline e PAPER no head exato, depois execução owner `--max-contracts 1` sem novo ciclo até classificação do caso real. Não afirmar causa de listagem recente sem evidência do launchTime.


## D256 — auditoria de censo owner-only sem rede

Testar prova read-only sobre SQLite real de fixtures: scope serializado e fingerprint, 24 candles UTC fechados com OHLCV Decimal e turnover, 0..23 short com digest, classificação incompleta, digest Top50 de subconjunto, recusa de corrupção de candles, scope, hash e simetria com coleta D253. Falsos positivos proibidos: prova de integridade do SQLite não prova origem HTTP por execução, identidade cripto nem qualidade de stream contínuo; `request_trace_complete_verified=false` sempre. Em observações D254=715 e D255=822/48 GET, verificar `minimum_unattributed_inspections=60` sem inventar log de execução. Falha `abstain` e relatório sanitizado sem símbolos. Validar Linux/docs, Windows/offline e Chrome/PAPER no SHA da PR. Homologar VPS read-only apenas depois do merge, sem novo GET e sem alterar dados, releases ou ordens.


## D257 — regressão de sobreposição histórica sem identidade cripto fabricada

Comparador de prioridade offline deve revalidar inteiramente o SQLite pelo replay D256, ordenar 24 candles fechados por turnover USDT Decimal sem ticker móvel, excluir da fila ranqueada os três short sem imputar volume e comparar bases com o manifesto versionado `expanded-52` de 29/10. O limite PIT de sete dias bloqueia promoção em 06/11; manifestos futuros não valem retroativamente. Fixtures sintéticas de 60 contratos e 2 bases referenciadas testam determinismo de ranking/digest, corruptelas, estado incompleto, registros expirados/futuros, gate de owner e arquivos sem escrita. Mesmo fixture de registro fresco não pode habilitar `marketwide_top50_verified`, identidade atual ou ordem. Exigir CI Linux/docs, Windows/offline e Chrome/PAPER SHA exato. Prova owner-only VPS read-only é gate separado.


## J1 D258 — opt-in de símbolos públicos sem vazamento padrão

Fixtures offline D257 devem testar ausência de símbolos na saída padrão, rejeição de flag não booleana, 50 linhas ranqueadas com `rank` e referência **histórica** apenas, nenhum preço, turnover, vela, conta ou credencial, três short separados e jamais ranqueados, bytes do SQLite inalterados, `requests_attempted=0`. CI Linux/docs, Windows/offline e PAPER no SHA exato. A opção `--include-public-symbols` deve ser usada apenas no terminal owner para diligência das 31 bases sem referência no Top50 do subconjunto; não anexar saída a GitHub público, não atribuir identidade atual/Top50 global.


## J1 D259 — negativas documentais vs identidade positiva

Testes offline validam 21 IDs exatos TradFi no Top50 bruto da prova D258, 3 contratos short TradFi, data e URL oficial de cada evidência, regressão anti-bypass: negativa nunca promove allowlist cripto, base referenciada no registro antigo continua só histórica, símbolo não listado continua `identity_unresolved`, contas de categorias somam 50, digest do Top50 fechado não muda, stdout padrão não imprime contratos/preços e opt-in é explícito. A fonte documental pode ser examinada retroativamente, mas seu tempo de publicação não foi autenticado por checkpoint PIT original; `negative_evidence_pit_authenticated=false` sempre. Não deduzir disponibilidade histórica de candles a partir da data de anúncio. Gates CI Linux/docs, Windows/offline e PAPER no head exato; VPS read-only separada.


## J1 D261 — integridade do crosswalk e fronteira de pesquisa

Testar modelo estrito de símbolos/URLs e refs, metadados de 10 candidatos, duas possíveis identidades em LIT/ARIA/BIRB, transformação 1000PEPE/PUMPFUN sem heurística genérica, token de ouro XAUT distinto de XAU, precedência veto TradFi sobre arquivo antigo e categoria de colisão/RWA sobre arquivo antigo. Fronteira de até 50 extraída de **todo** o ranking de candles completos (não dos primeiros 50 brutos), excluindo somente negativos documentados, com ordem causal e digest determinístico; jamais identidade aprovada ou mercado elegível. Arquivos e banco real permanecem inalterados; default sanitizado, opt-in explícito retorna nomes e referências de pesquisa; provas retroativas não são autenticação PIT. Rejeitar IDs duplicados, URL inválida, símbolos malformados, limites inválidos e adulteração de scope, incluindo testes reusando replay SQLite D256. Exigir CI Linux/docs, Windows/offline, Chrome/PAPER sobre SHA exato, merge sem deploy e depois auditoria VPS read-only.


## D262 — base unitária e limite real de símbolo entre D256 e D261

O teste integrado deve usar o coletor offline D256 com catálogo de 60 contratos e uma base unitária `XUSDT` posicionada por volume fora do raw Top50, alimentar o banco owner SQLite e obter no replay D261 `identity_review_queue_stale_registry_no_go`, 60 inspecionados, 50 fronteira, digest original idêntico e SQLite bytes imutáveis. Teste unitário exige aceitação `XUSDT`, `1USDT`, base de 28 caracteres e rejeição de símbolo sem base, base de 29, lowercase e sufixo diferente. Regressão forçada da função fronteira deve retornar somente `frontier_symbol_contract_invalid` (sem símbolo ou exceção), preservando `marketwide_top50_verified=false`. CI Linux/docs, Windows/offline, Chrome/PAPER sobre SHA exato; depois prova real VPS read-only. Não declarar causa da ocorrência owner sem rerun.


## D263 — metadados atuais como prova NEGATIVA, nunca Top50 positivo

Testar offline 60 contratos básicos em SQLite owner privado íntegro, catálogo simulado com `SOXLUSDT`/`XAUUSDT` com `marketRegion`/`underlyingTicker` explícitos, `BTCUSDT` sem indicador, sem inferir aprovação crypto; replay proprietário e DB inalterados byte-for-byte. 0 GET por default, 1 GET máximo após dupla flag e verificação de integridade, nenhum retry/quota/redirect/proxy, sem ordenar, prelisting/delivery/USDC não entrar como básico. Cursor não vazio, tempos futuros, duplicatas, campos malformados e inconsistência de relógio são `abstain`, sem símbolos/URLs/retMsg em saída. Churn entre catálogo atual e membros congelados é contagem distinta, não corrupção nem retrodatação. `metadata_pit_valid_for_frozen_window=false`, `marketwide_top50_verified=false`, `continuous_collector_verified=false`, `provider_negative_is_crypto_allowlist=false` invariantes. Exigir CI Linux/docs, Windows/offline e Chrome/PAPER no head exato, merge seguro sem deploy; prova owner atual exige uma execução na VPS e não autentica o histórico no passado.


## D264 — captura de indicador atual imutável e replay sem GET

Validar no POSIX: replay D256 antes de nova chamada, owner 0700/0600, escrita no-clobber com publish atômico, hash canônico e replay sem escrita/GET; nova captura usa no máximo um GET após flags duplas; arquivo existente/symlink bloqueiam ANTES do GET; churn entre membros atual/congelado não gera sidecar enganoso. Fixtures com 60 contratos, 2 indicadores TradFi SOXL/XAU, BTC sem indicador, novo membro, campos ausentes, duplicatas, cursor e tempo, adulteração de hash, digest de scope falso, tempo retrodatado e dados privados ausentes. Replay confere 60×24 candles, digest bruto preservado e fronteira exploratória 50 sem NEGATIVOS atuais/documentais, mas **não** aprova crypto. Default só counts/digests; `--include-private-symbols` local e explícito. Windows executa validação portável sem `os.geteuid`/flock; CI Linux/docs Windows/offline Chrome/PAPER SHA final, merge sem produção e prova owner VPS após merge. Falhas retornam `abstain`; nenhum retry ou ordens.


## J1/D265 — BZ Brent Oil escapa a indicador, mas não à negativa documental

Validar regressão de `BZUSDT` no catálogo D259 (anúncio oficial de 13/05/2026, classe `commodity_brent_oil_bybit_documented`), prevalência sobre base de arquivo antigo, ausência de BZ em fronteira de pesquisa D261 e overlay D264, sem modificar D256 ou hash do ranking bruto. Testar nove símbolos públicos owner com IDs externos hipotéticos, `CLANKERUSDT` colidido por dois tokens Base vs Solana, `DGAIUSDT` explicitamente sem prova, pistas positivas sem `identity_approval` e sem autenticação PIT/contrato. Testar inputs malformados e links inseguro. CI Linux/docs Windows/offline PAPER no SHA exato e prova VPS posterior *apenas replay sem rede*. Nenhuma identidade atual certificada, não promover Top50 ou habilitar ordens.


## J1/D266 — validadores de dossiê não substituem autenticação PIT

Validar schema/bytes/sha256, URLs HTTPS sem credencial/porta/query, duas origens únicas por publisher e domínio raiz, observação/revisão anteriores a `decision_at_ms`, valid_from/valid_to e classe do ativo; rejeitar BZ documental, sinal atual TradFi, CLANKER/LIT/ARIA/BIRB colididos, XAUT RWA, fontes duplicadas, datas pós-corte, arquivo adulterado e entrada malformada. Testes de aliases 1000PEPE/PUMPFUN garantem ausência de aprovação automática. O máximo resultado `research_candidate_only` permite revisão manual, não identidade autenticada, nem 50 cripto elegíveis, nem ordens. CI 3 gates exatos, sem rede/custos/alteração de banco e sidecar, antes de merge; #517/#319/#429 ficam abertas.


## J1/D267 — service-manager read-only não é certificado de fluxo 24h

Fixture Windows e Linux: systemctl show mockado e output fixo, unidade não instalada, inativa, active/running com PID e owner válido, inconsistências de PID/User, campos extras/duplicados, comando malicioso, timeout, relatórios de readiness e health desonestos, incomplete 24h, relógio inválido. Sem `--allow-private-readonly-preflight` ou sem owner POSIX, **não** chamar subprocesso nem ler arquivos; Windows só executa parser/testes portáteis. Todas as saídas: zero GET/WS/orders, `continuous_collector_verified=false` até em cenário fictício completo. Testes focais `test_j1_ws_operational_preflight.py`, `test_j1_ws_private_readiness.py`, `test_j1_ws_service.py` e `test_j1_ws_owner_readonly.py`, CI Linux/docs Windows/offline Chrome/PAPER no head. Após merge, um comando owner read-only, com caminho WS existente CONFIRMADO, sem ativação systemd e sem tocar SQLite REST.


## D268 — readiness de instalação systemd é distinto de ativação

Suíte offline verifica renderer WS sandbox `UMask=0077`, `NoNewPrivileges=true`, `ProtectSystem=strict`, `ReadWritePaths` isolado, restart limitado e fail-stop em 64/65/66/77/130; diretório existente owner 0700 ou absent sem criação, repo SHA fixo e limpo, unit fixed not-found/loaded, diretório dentro repo/venv proibido, root/no-optin/Windows não executa subprocesso. `deployment_authorized=false`, `service_activated=false`, `network_requests=0`, `orders_sent=false`, `continuous_collector_verified=false` sempre. Conferir CI Linux/docs, Windows/offline e Chrome/PAPER head final e merge sem deploy. Comando futuro proprietário D268 realiza só inspeção local; gate de provisionamento/ativação real separado, especialmente com escopo WS expirando em 48h.


## D269 — prova offline de três épocas WS em 98h e fail-stop

Executar `tests/test_j1_ws_owner_pilot.py` em POSIX: T0/T+49/T+72/T+98h geram 3 épocas (2 renovações), 0 GET na janela intermediária (last scope 23h), preservação byte-a-byte das épocas anteriores e SQLite sem candles sintéticos, validação da época efetiva em cada hora UTC e nenhuma continuidade/Top50 promovida. Em T+98h, quota 10006 retorna stop, sem WS novo, sem mutação de snapshot ou journal. Regressões existentes de churn/delist, escopo vencido, out-of-order e PIT futuras mantidas. CI Linux/docs, Windows/offline (POSIX skips esperados), Chrome/PAPER no SHA final e merge sem deploy. A aprovação de produção e observação real 24h em #429 são outros gates.


## J1/M1 — testes writer REST fechado antes do deploy

Testar opt-in falso=0 IO, D264 digest/hash/idade/50 membros, singleton owner POSIX, 24 horas iniciais para 2 hipóteses de pesquisa, próxima hora 1 candle/símbolo, replay idempotente com 0 GET, falha no segundo membro e posterior retomada de 1 GET, 10006/429 com latch antes do GET seguinte, corrupção de candle gravado/digest, gaps no meio e alteração de escopo exigindo journal separado. Garantir `published_hour` somente com N completos, sem PIT inventado, `marketwide_top50_verified=false`, sem símbolos/preços na saída. Timer `oneshot` HH:02 OFF, `Restart=no`, não habilitado por CI. Regressões existentes e CI Linux/docs Windows/offline Chrome/PAPER no head SHA. Próxima prova real owner/canário N=2 em VPS somente após gate operacional explícito.


## J2/PRE3 — contrato de causalidade BTC/força relativa sem J1 live (#533)

Cobrir referência independente numérica de retorno BTC/ativo em mesmo fechamento UTC, regime de alta/baixa/lateral, estresse ATR prioritário, aquecimento insuficiente, ativo listado depois do início do histórico BTC, defasagem de BTC sem forward-fill, gaps/duplicatas, venue/market/symbol/quality incompatíveis, NaN/Infinity/float/bool, limite temporal exato de vela fechada, invariância de prefixo e contexto Decimal, e ausência de rede e ordens. Configurar horizontes e limiares explicitamente, sem valores presumidos como edge. Rodar CI Linux/docs, Windows/offline, Chrome/PAPER no SHA revisado antes de merge seguro. A aprovação desta unidade offline NÃO representa identidade real Top50, feed de BTC confirmado, sinais autorizados ou J2/J3/J6 homologadas.


## J2/PRE4 — seleção hipotética multiativos com BTC e abstenção explícita (#535)

Testes offline: dois ativos LONG com referências numéricas independentes e ranking invariável à ordem de input; SHORT com BTC queda e força relativa negativa; transição para abstenção por mercado BTC lateral, estresse ATR, dados insuficientes, regime contrário e vantagem insuficiente; somente breakout da **última** barra fechada pode ser ranqueado; invariância de prefixo sem usar barras futuras, BTC stale, gaps, tokens de qualidade não sintética, duplicação de símbolo, barras futuras, venue/market conflitantes, float/NaN, configuração inválida, limiar e limites de batch. Verificar que nenhum item possui autoridade de sinal/ordem e que não há acesso a rede, arquivo, capital ou venue. Gates exatos: Linux/docs, Windows/offline e Chrome/PAPER com SHA conferido e revisão; merge sem produção somente se verdes. Sem homologação de ganhos ou sinais.


## J2/PRE5 — repetição point-in-time de universo e hipóteses (issue #537)

Validar **fixture de 2 horas fechadas consecutivas** com ETH presente no primeiro snapshot e SOL incluído apenas no seguinte; comparar ranking e motivos contra PRE4; proibir promoção de breakout antigo. Verificar que mudar valores de BTC/ativo em horas posteriores não altera nem o resultado nem o digest das horas anteriores; permutar a ordem das séries não altera o replay; prefixo isolado dá o mesmo hash do checkpoint correspondente; join tardio não usa histórico de listagem posterior para revisar o passado. Testar snapshots fora de ordem, timestamp registrado antes do fechamento+safety, após `as_of`, duplicações, lacuna de hora, símbolos ausentes/fora de ordem, BTC stale, ausência de vela de membro na hora, gaps, misturas de venue/qualidade, NaN, limites e contexto Decimal. Proibir qualquer rede, armazenamento, corretora, ordenação por retorno futuro e execução de ordem. Exigir 3/3 CI Linux/docs, Windows/offline e Chrome/PAPER no SHA final antes de merge sem produção. Nada aqui substitui J1 PIT real/Top50, J3 intrabar/custos ou J6 paper.

## J1/OPS2 #540 — retomada REST read-only pós-24 janelas (10/11/2026)
Validar parser SQLite `mode=ro`, janela UTC safe HH:01..HH:15, primeiro checkpoint no escopo inicial ou uma hora depois, observações de publicação efetivas e não inventadas, 100 candles/26 publicações N=2, 98/26 alternativa, cursor/digests do coletor, integridade, owner/symlink, latch, e delta 0/1/6/48/49 horas. Garantir falha segura para gaps e dados adulterados, sem rede, SQL mutável, timer, Top50, trading ou ordens. 48h é limite do worker, não liberação operacional. Testes Linux POSIX, Windows portátil e QA mobile; CI dos três gates no SHA final, revisão e merge sem deploy; mesmo CI verde não homologa #429/#319.

Complemento OPS2: usar obrigatoriamente o formato do ensaio real, com checkpoint 18:00 UTC não publicado durante catch-up 19:02, mas candles de 18:00 presentes e íntegros. A auditoria deve contar um gap histórico de publicações sem criar PIT fictício, recusar publicação terminal removida (cursor não coincide), rejeitar divergência do timestamp/scope e manter `activation_authorized=false`.


## J1/#319 — redutor de rivais do Top 50 (11/11/2026)

Validar `tests/test_j1_top50_rank_pressure.py` com 50 positivos sintéticos, concorrente acima/abaixo do corte, empates determinísticos, candidatos sem 24h, menos de 50 positivos, vetos, contaminação Decimal e nenhuma promoção de gates. A lista de rivais é condicional: somente um catálogo exaustivo e revisões independentes PIT podem permitir certificação posterior. Ver `docs/J1_TOP50_RANK_PRESSURE.md`. Sem HTTP, SQLite, sinais ou ordens nesta entrega.


## J1/D273 — prova de identidade primária retrospectiva (11/11/2026)

Executar `tests/test_j1_d273_primary_identity_research.py`: DGAIUSDT Bybit+Gate, datas de publicação versus revisão, veto BZUSDT, duas origens obrigatórias, URL HTTPS sem credenciais/queries, token ID sintaticamente válido, digest estável, entradas maliciosas, nenhuma promoção PIT/Top50/trading. Rodar Linux/docs Windows/offline Chrome/PAPER no SHA final. A aprovação da CI não autentica fontes no passado. Ver `docs/J1_D273_DGAI_PRIMARY_IDENTITY.md`.


## J1/D274 — auditoria de duas origens CLANKER (11/11/2026)

Testar `test_j1_d273_primary_identity_research.py` para D273+D274: URLs Bybit Learn e Binance Support em hosts/caminhos específicos, rejeitar URL com query/credenciais/host inválido, token Base hexadecimal, cronologia estrita, veto de símbolo negativo BZ/XAU, invariante `ticker_collision_unresolved` da D261, não aprovação PIT histórica e nenhuma ordem. CI Linux/docs Windows/offline Chrome/PAPER no head final antes de merge. Ver `docs/J1_D274_CLANKER_PRIMARY_CROSSWALK.md`.


## J1/D275 — 50 candidatos da fronteira D264 como lote (11/11/2026)

`tests/test_j1_top50_frontier_worklist.py`: exatamente 50 membros, categorias arquivadas/hipóteses/colisões/commodity/desconhecidas, duas fontes primárias não PIT, negativo documentado fail-closed, entradas duplicadas/malformadas e nenhum HTTP/SQLite. `tests/test_j1_d264_private_metadata_snapshot.py`: integração com replay owner do censo em banco sintético, opção privada e contagens sem vazamento. Gate CI Linux/docs Windows/offline Chrome/PAPER no SHA final. Ver `docs/J1_D275_FRONTIER_BATCH_REVIEW.md`.


## J1/D276 — sensibilidade do corte com substitutos de volume (11/11/2026)

Executar `tests/test_j1_top50_cutoff_sensitivity.py`: 50+10 contratos, cenário base, exclusão XAUT deslocando 1, XAUT+4 colisões deslocando 5, ordem estável, digests, privacidade por padrão, shorts não pontuados, entrada duplicada/malformada, 50 insuficientes, zero HTTP/SQLite e flags false. Integrar `tests/test_j1_d264_private_metadata_snapshot.py` para replay owner existente. Exigir Linux/docs + Windows/offline + Chrome/PAPER no HEAD final, revisão e merge sem produção. Ver `docs/J1_D276_TOP50_CUTOFF_SENSITIVITY.md`.


## J1/D277 — replay owner dos 3 contratos TradFi de série curta (11/11/2026)

Testar `tests/test_j1_d277_short_tradfi_primary.py`: 3 documentos oficiais, mesmo anúncio 06/11 11h, nomes, indicadores negativos posteriores, abstinência PIT, fonte não conhecida, duplicata, 24 candles inválidos, hint futuro, URL falsa/credenciais, padrão sem nomes e nenhuma rede/ordem. Integrar `tests/test_j1_d264_private_metadata_snapshot.py`: replay SQLite existente sem shorts e saída D277 vazia, gate owner/privacidade. CI Linux/docs, Windows/offline, Chrome/PAPER no SHA final. Revalidar na VPS em leitura após merge. Ver `docs/J1_D277_SHORT_TRADFI_EVIDENCE.md`.


## J1/D278 — dossiês primários por tipo de instrumento (11/11/2026)

`tests/test_j1_d278_cutoff_primary_batch.py`: nove símbolos, 3 fontes duplas de perpétuo nominal, ICNT só Binance, AERO spot-migração, DOT/ARIA/BIRB sem prova, CLANKER preservado. Rejeitar URL maliciosa, data inválida, prova de outro domínio, fontes duplicadas, inferência do ticker, escopo duplicado/fora da fronteira; nenhum HTTP/SQLite interno. `tests/test_j1_d264_private_metadata_snapshot.py`: integração ao replay owner read-only, resumo sem símbolos por padrão e gate opt-in. CI 3/3 no SHA final e replay real apenas owner após merge. Ver `docs/J1_D278_CUTOFF_PRIMARY_BATCH.md`.


### J1 / D283 — conversão de timer REST finito para recorrente (11/11/2026)

Validar em CI `tests/test_j1_rest_recurring_timer.py` para 24 agendas UTC fixas consecutivas, troca de **uma única diretiva lógica** para calendário recorrente do template M1, correspondência integral do serviço instalado, `Persistent=false`, clock monotônico, 21h/49h de catch-up, halo de 48h, gap histórico preservado, falha de integridade/halt e modo sem opt-in/sem IO. Regressão na suite J1 M1 `tests/test_j1_rest_incremental_owner.py` para captura 24h inicial, 1h incremental, duplicata e fail-stop quota/lag. Gates SHA head: docs Linux + Windows/offline + Chrome/PAPER. Prova owner VPS pós-merge com `scripts.audit_j1_rest_recurring_timer --allow-private-readonly-audit` e report `recurring_unit_verified_pending_operational_gate`; **isso não é implantação**. Para produção: revalidar relógio, stale gap <=48, service identity e SHA, aplicar apenas timer com rollback explícito e confirmar `SubState=waiting`/próxima execução e múltiplas publicações reais. Sem credenciais, ordens ou alteração de banco antes/durante a preflight.


A D283 também exige `test_21h_catchup_recovers_candles_without_forging_checkpoints` e `test_49h_gap_fails_before_get_and_preserves_history` sobre o M1 original: comprovar idempotência, zero publicação retroativa de 20 horas perdidas, GET zero acima da janela de 48h e histórico preservado.


### D284 — critérios pós-ativação do timer periódico (execução 11/11/2026)

A ativação D283 passou os testes Linux/Windows/PAPER (2.397 Linux), checkout VPS SHA e 31 testes locais. Primeiro disparo real às 15:02 UTC foi **aprovado** com 2 GET, 42 candles incrementais, 142 linhas SQLite íntegro, 27 publicações, próxima agenda 16:02 UTC. Para declarar continuidade 24/7, ainda exigimos **múltiplos fechamentos consecutivos reais** com `LastTrigger`, resultado `.service`, journal SQLite owner (digest/cursor), ausência de novas horas faltantes, número estável de membros N=2 e alarmes em falha. Não reescrever a única lacuna PIT histórica (21 checkpoints cumulativos depois de retomada); registrar contagem, e não tratar como corrupção de candles. Se houver provider quota/deny, latch impede próximo GET; se gap >48h, fail closed. Alavancar #319 com seleção e candles de 50 candidatos após pipeline separado, sem promover T50 ou ordens automaticamente.


### J1/D285 — auditor owner de coorte REST 1..50

Validar SQLite real de 50 símbolos x 50 candles fechados, com 26 publicações reais e uma ausência histórica de PIT. Confirmar integridade e digest por candle, 24h estritas de turnover USDT e hash determinístico de ordenação sem saída de nomes ou preços. Gate de `expected_members=2` retrocompatível com journal N2, de 1..50 válido e booleano/0/51 inválidos. Cobrir adulteração dos membros, cursor, tempo UTC, digest, grupo inconsistente, falta de opt-in, concorrência read-only e nenhum GET/SQL write. CI Linux/docs, Windows/offline e PAPER no HEAD, depois validação owner VPS N2 real. Futura prova de escala N50 requer diretório novo e janela M1, não reinicializar nem mudar timer/scope N2; o ranking da amostra D264 não certifica Top50 atual, PIT de mercado ou permissão trading.


### J1/D286 — censo corrente completo de 24h fechado com seleção automática

PR #559: teste fake Bybit de dois censos paginados concordantes e 50 instrumentos atuais, 50×24 candles fechados, 52 GETs simulados, rank determinístico Decimal de turnover USDT, sem ticker rolling. Excluir instrumentos TradFi antes dos GETs (DUOL US equity e BZ Brent); negar 10006 sem retry, lista abaixo de 50, acima de 400, série sem 24h suficientes, CATÁLOGO com drift, fora de HH:01..HH:15 e no-optin sem IO. Source report sanitizado, flags de execução/permissão sempre false, zero DB. Gates CI Linux/docs, Windows/offline e Chrome/PAPER HEAD final, revisão e merge sem deploy. Execução real somente owner POSIX não-root com público GET, início HH:01..HH:02, limite 450 GET a >=2s por GET e deadline HH:15; sem alterar serviço REST N2. Ainda não certifica identidade cripto independente ou Top50 marketwide.


### J1/D287 — prova offline de nova coorte atual N50 sem duplicar writer

Validar `tests/test_j1_auto_research_epoch.py`: relatório D286 de dois catálogos estáveis e 24 candles atuais, lista pública Top50 opt-in, SHA/digest de campos e timestamps +1..+15min, expiração 48h, símbolos duplicados/negativos TradFi/alterados, flags negativas de ordem/identidade e safe JSON 0600/O_EXCL. Validar subcomando `capture-seal` com fake D286: opt-ins devem preceder GET, consulta atual só uma vez, IDs públicos só no manifesto owner e não no relatório, sem nova captura quando arquivo selado já existir; falha D286/10006 não cria manifesto. Validar writer M1 já existente com fake API: 50x24=1200 candles na primeira decisão, +50 no fechamento seguinte, zero GET em repetição, journal SQLite digest/cursor íntegro e 2 publicações reais, impossibilidade de alterar mesma coorte em mesmo DB, no-optin/symlink/integridade reprovados. Reexecutar regressões `test_j1_rest_incremental_owner.py` e `test_j1_auto_current_closed24h_once.py`. CI Linux/docs + Windows/offline + Chrome/PAPER, revisão SHA head e merge sem deploy. Futuro owner N50 isolado só após prova D286 com símbolos e gate UTC, nunca ativar no serviço N2 existente nem promover Top50 global.


### J3/D288 — hipóteses A/B pareadas em OOS sintético

`tests/test_synthetic_ab_costed_oos.py`: a mesma sequência OOS madura PRE3/PRE4 para ambas as estratégias, candidato B só se fechamento causal, teste de prefixo isolado com alteração do futuro sem mudar a entrada, mesma referência de mark no horizonte, fees/slippage/funding exatos sintéticos (efeito em variação líquida ex post), abstenções verificáveis, plano adulterado/tempos rejeitados, sem float, rede, banco ou ordens. Gate CI docs/Linux+Windows/offline+Chrome/PAPER e code review SHA final. Nenhuma aprovação de trading, PnL verificado, trajetória intrabar ou lucro exigida/afirmada por este teste de hipótese.

### J1/D290 — política inerte de supervisão N50 e binding do journal

Testar `tests/test_j1_n50_supervision.py` com fake clock HH:00, HH:01..HH:15, fora da janela, bootstrap, reentrada idempotente, gaps passados/futuros, contagens 1.200/1.250, 36h de renovação, 48h de expiração, SHA de manifesto adulterado, scope de journal discordante, flags habilitadoras falsas, nenhum acesso a SQLite/network/systemd. Reexecutar `test_j1_rest_resume_readiness.py` com digest privado exposto somente após auditoria owner bem-sucedida, sem nomes, preços ou troca de schema. CI Linux/Windows/PAPER, revisão de SHA exato e merge sem deploy. Gate operacional externo continua obrigatório antes de criar qualquer serviço N50.

### J1/D291 — one-shot N50 supervisionado sem duplicar writer

Tests `tests/test_j1_n50_supervised_once.py` fake owner: seis opt-ins, recusa de caminhos/symlinks, manifest inválido, journal íntegro/gaps/rotação/lock, bootstrap somente com diretório privado vazio, delegação de parâmetros ao writer M1, flags de trading sempre falsas. Reexecutar D287/D290/M1/readiness. CI Linux/docs + Windows/offline + Chrome/PAPER no SHA HEAD, revisão, merge sem deploy. Release do supervisor e serialização de captura/rotação seguem gate operacional separado.


### J1/D292 — recuperar cursor parcial sem criar checkpoint

Reexecutar `test_j1_n50_partial_resume.py` e suites D287/D290/D291/M1/readiness: SQLite N50 com 13×24 candles de bootstrap e nenhuma publicação, 17 candles incrementais acima de última publicação íntegra, nenhuma recuperação por default N2, impossibilidade de retomar após HH:15 ou na próxima hora, checksum adulterado, nenhuma vela/nenhum progresso, HALT por provedor, vínculo de scope, flags de trading falsas. CI Linux/docs + Windows/offline + Chrome/PAPER no SHA final. Merge sem deploy; produção permanece gate separado.

### J1/D293 — lock global N50 entre captura e writer

Rodar `test_j1_n50_global_lease.py` em Linux POSIX com tempfile owner 0700, flock no mesmo processo e arquivo claim 0600: captura bloqueia writer da mesma hora, writer bloqueia captura, retry do mesmo action/target preserva claim, lock concorrente falha fechado, adulteração/symlink/owner/path/clock/opt-in negados antes de GET. Reexecutar tests D287–D292, M1, readiness e CI Linux/docs, Windows/offline e Chrome/PAPER HEAD final; revisar diff, SHA e merge sem deploy. Nenhum teste sintético prova serviço N50 24/7 e nenhuma execução real ocorre sem gate.

### J1/D294 — lifecycle owner-only de rotação N50

Validar `test_j1_n50_managed_cycle.py` com diretórios POSIX 0700, ponteiro 0600, tempo fake: bootstrap por D286/D287, atualização seguinte por D291 sem recaptura, rotação após 36h/51h preservando bytes dos epochs anteriores, captura que falha deixa ponteiro antigo, staged pointer crash recuperável somente se payload exato, recuperação de manifesto selado só com claim idêntica, symlink/tamper/conflito/owner/opt-in/UTC bloqueados e flock simultâneo sem GET. Reexecutar regressões D287–D293/M1/readiness; CI Linux/docs Windows Chrome/PAPER SHA final, revisão e merge sem deploy. Não inferir 24/7 da CI nem liberar trading.

### J1/D295 — package OFF de timer/service N50 e gate N2 quiesced

`tests/test_j1_n50_systemd_isolation.py`: sem opt-in -> zero systemctl; timer e service N2 ambos inactive -> preflight read-only; active/activating/failed/unknown/nonzero/stderr/timeout -> fail-closed; renderer rejeita root, injection, paths relativos/nested e mantém User, ExecStartPre obrigatório, relógio HH:01:05 UTC, Persistent=false, sem comandos de instalação. CI Linux/docs Windows/offline Chrome/PAPER no head final, revisão SHA e merge sem deploy. Antes de release VPS, requer gate separado e preflight real owner de N2 e root N50, rollback e 24 fechamentos reais + rotação; nunca autorizar ordens.


### J1/D296 — isolamento sobre reboot / preflight systemd

Teste `tests/test_j1_n50_systemd_isolation.py`: aceitar apenas N2 timer `loaded/inactive/disabled` e service `loaded/inactive/static|disabled`. Rejeitar timer `enabled` mas `inactive`, serviço `active`, unidades `not-found`, stdout com duplicatas ou campos inesperados/ausentes, falha/timeout/stderr; nenhuma chamada à rede ou modificação de unidades. CI docs+Linux, Windows e Chrome/PAPER no HEAD final, revisão de diff, merge sem deploy. Em VPS só leitura; o gate de release de produção ainda é necessário para cutover.


### J1/D297 — canário reversível do timer N50

`tests/test_j1_n50_cutover_d297.py`: preflight sem escrita; cutover só com dois opt-ins; falha no enable N50 retorna N2 ativo/enabled e remove units novas; falha durante gravação também restaura N2; auditor N2 bloqueia drift/historical gaps extras; root errado rejeitado antes de systemd. CI Linux/docs, Windows/offline e Chrome/PAPER no HEAD exato; review e merge sem deploy. Na VPS, conferir worktree SHA, ROOT 0700, owner SQLite PASS, NTP, hashes N2 pinados, `systemd-analyze verify` e etapa plan read-only; só aplicar se gates aprovados. Pós-release observar N50 real ≥24h e rotação antes de fechar #429.

**D297 failback:** validar presença de `OnFailure=cia-j1-n50-fallback.service`, arquivo fallback root-only com apenas comandos fixos para timers; travamento, não-execução e reinício pós reboot demandam watchdog independente e soak real. O teste de rollback remove service, timer e fallback.

Testar `tests/test_j1_n2_backup_d297.py` via POSIX real SQLite: origem íntegra, cópia 0600, SHA256, mesmo número de candles e checkpoints, zero escrita de origem, proibição de sobrescrita, destino com symlink e fonte corrompida bloqueados. Gate de VPS pré-cutover requer `backup_verified` em pasta owner-only antes de instalar units.

D297 teste de failback: `test_j1_n50_managed_cli_failback_d297.py` deve provar que `deferred`, `blocked`, `optin_required` geram exit=65, permitindo o OnFailure do systemd; somente captura/rotação/persistência bem-sucedida geram exit 0.


### J1/D299 — auditor owner N50 pós-release

`tests/test_j1_n50_managed_health.py`: owner POSIX 0700 e 0600, ponteiro D294 e manifesto D287 válidos, período sem journal após censo, primeiro checkpoint sem inferir 24h, leitura D290 independente, múltiplos checkpoints com gap reconhecido, symlink/adulteração, digest do scope, dados com status de integridade negado e publicação obsoleta bloqueada da classificação saudável. Verificar que output não inclui símbolo/preço e `continuous_collector_verified=false`. CI Linux/docs + Windows/offline + Chrome/PAPER HEAD exato, merge sem deploy e teste read-only via VPS após primeiro fechamento real.

D299 estados transitórios: acrescentar 1 epoch em captura sem ponteiro, rotação ainda não promovida com ponteiro antigo, primeiro writer em parcial por transação M1 e nova coorte que preserva publicações do epoch antigo mas aguarda seu próprio primeiro checkpoint; nenhum dos casos pode marcar `owner_integrity_verified=true` ou criar PIT. Após HH:15, inconsistência não resolvida permanece `blocked`.


### J2/D300 — pesquisa real somente leitura após replay integral N50

Testar `test_j2_n50_private_screen.py` com 50×24 linhas SQLite reais fictícias, manifest owner D287, pointer atômico D294 e replay real J1 D290/D292. Verificar invariantes: 1.200 candles fechados na MESMA janela, 24 por símbolo e nenhum lookahead, SHA256 linha a linha, BTC relativo à mesma janela, último breakout apenas contra as 23 barras anteriores, retorno de 24 barras com denominador na primeira abertura, métricas Decimal sem float, turno de volumes USDT; nenhum input para sinais nem POST. Casos negativos: sem opt-in ou proprietário, sem writer/publicação, scope/pointer adulterado, checksum alterado, descontinuidade e clock velho, símbolo BTC ausente (no benchmark), symlink no DB, NaN. Em POSIX 10 testes PASS no worktree candidato `e77430033b5dfba5e3e9c44027e78d105d4ea2d8`; exigir CI Linux/Windows/PAPER no HEAD final, merge sem deploy. Smoke read-only na VPS somente APÓS primeiro checkpoint owner confirmado. J2 ainda não certificado para trading.

**D300 adicional:** fixtures numéricas com fechamento final +10%/-10%, taxa de volume 2×, turnover 2.500 USDT e true range exato 142/14, inclusive sob contexto Decimal global reduzido, impedem regressões financeiras silenciosas. VPS worktree `5118e88cdab80856c257b9b5eb5c1ba5878e360f`: 11 testes D300 PASS; candidato anterior `e77430033b5dfba5e3e9c44027e78d105d4ea2d8` teve suíte offline completa 2.509 testes PASS (sem GET/trades). Gates de CI ainda requerem o SHA final.


### J5/D301 — HTML privado mobile PT-BR, sem rede e com integridade dupla

`tests/test_j5_n50_private_mobile.py`: exigir schema e 50 métricas D300 derivadas de replay válido, sem flags de trade/fonte autenticada; 50 símbolos USDT distintos e ranking histórico monotônico; timestamp coerente, decimals finitos/bounded, ruptura de BTC e agregados detectáveis; XSS e campos extras negados. Verificar HTML lang=pt-BR, viewport e breakpoints mobile 800/560/340, skip-link/teclado, CSP default-src none, zero script/form/button/network, texto grande PESQUISA PROVISÓRIA/NENHUMA ORDEM. Em POSIX owner-only verificar arquivo 0600 e pasta 0700, idempotência sem overwrite, symlink/owner/opt-ins negados. CLI tem três opt-ins e default sem consultar banco nem gravar. 10 testes PASS no candidato VPS `bb3ded25925ea75ef153fafe05be781be9b9fa10`; CI Linux/docs, Windows/offline e Chrome/PAPER no SHA final; merge sem publicar nem editar timer N50.


### J3/D302 — dois checkpoints N50 e 1250 candles com custos ex post

Reproduzir testes test_j3_n50_expost_onehour.py POSIX: 50×25 candles e 2 checkpoints reais com recibo e hash por barra; seleção de prefixo imutável mesmo quando outcome futuro muda; resultado de custos 40bps/100 USDT = 0,4 por evento, diferença exata 2 em 5 e 20 em 50; dado anterior com recibo posterior ao checkpoint bloqueado, assim como hash, gaps, relógio, owner e optin. Resultado padrão não expõe símbolos e nunca autoriza sinais/ordens/finance backtest. Testes owner VPS 10 PASS; CI Linux/docs, Windows/offline e Chrome/PAPER HEAD final, revisão SHA e merge sem deploy. Não fazer experimento real sem publicação t+1h verificável.

### J1/D303 — observabilidade de fail-stop sem vazamento

Testar M1→D291→D293→D294 com mocks offline: 7 GETs/6 candles e falha `provider_rate_limit_no_retry` ou `provider_access_or_permission_denied_no_retry` deve permanecer `status=blocked`, `orders_sent=false`, com `failure_category` conhecido em cada camada. Valores maliciosos ou mensagens contendo símbolos/URLs/retMsg devem ser substituídos por `null` (nenhuma cópia literal). Nenhuma camada cria retry ou limpa o latch. Executar testes D291/D293/D294 + suíte CI Linux/docs, Windows/offline e Chrome/PAPER em HEAD final, revisão SHA e merge sem implantação. Estado real N50 08h permanece checkpoint ausente, e restaurar N2 foi a decisão segura.


### J1/D304 — auditoria HALT sem retry e sem PIT retroativo

Validar via `test_j1_n50_halted_forensic.py`: SQLite 50×26 + 6 candles com digest real, 3 recibos válidos, 44 cursores no checkpoint anterior e 6 no próximo; `halted_reason=provider_denied_owner_review`; assinatura/counts/recibos íntegros sem autorizar retomada ou ordem; digests adulterados e symlink bloqueiam; sem HALT não marca forense positiva. Regressão de audit D292/D299 e CI Linux/docs+Windows/offline+Chrome/PAPER SHA exato. Pós-merge: owner-only CLI pinada contra journal N50 real; nada de systemd restart, GET, fill ou limpeza de banco.

### J3/D305 — estudo pós-HALT não reabre coleta

Testar (test_j3_n50_expost_onehour.py) completo com fixture de 3 publicações/6 linhas parciais: padrão D302 bloqueia HALT, opt-in de arquivo exige validação D304 independente, classifica somente 50×25 últimas linhas válidas, ordena pelos 24 retornos anteriores sem olhar t+1h, não usa as 6 linhas da hora HALT. Suportar leitura após TTL 48h sem permitir GET, adulteração de linha parcial bloqueia (mesmo fora da janela calculada), cutoff e owner inválidos bloqueiam. Testar (test_j3_n50_halted_archive_cli.py): saída contagem arredondada, sem símbolos/valores originais, flags duplas necessárias, nenhuma ordem/SQL write/rede. Rodar suite D304/D302, CI SHA Linux/docs Windows/offline e Chrome/PAPER. Merge sem deploy; futuro resultado OOS/funding/execução requer pesquisas separadas.

### J1/D306 — N50 recupera por nova coorte, nunca por reset de HALT

Testar adversarialmente recuperação N50 quando D304 comprova HALT, 3 recibos, 6 linhas parciais, scope digest original, zero gaps/ordens: com dupla flag, manager lock global e N2 quiescido, censo novo e **outro** epoch/journal/manifesto devem ser selados e ponteiro atualizado uma única vez, sem modificar hashes antigos. Sem flag, flow normal permanece; prova falsa, owner inválido, relógio errado, status não-HALT, escopo adulterado, N2 ativo/enabled, GET falhando, claim de outra ação na mesma UTC ou retCode 10006 não permitem publicar checkpoint nem perder antigo. Testar root preflight com hashes unit pinados, SHA Git, NTP, auditor N2 25 gaps reais, ausência de flags imutável, HH:01 cedo e rollback restaurando unit antiga e N2 timer. CI Linux/docs Windows/offline Chrome/PAPER HEAD, owner POSIX real e preflight root **sem flags de aplicação**, depois cutover reversível somente com gates e observação de execução real. N50 contínuo 24h e rotação >36h não podem ser certificados apenas por CI.

Ainda D306: `test_j1_n50_managed_health.py` com dois epochs (o primeiro HALT D304 com 3 recibos/6 velas parciais, o novo com 1 publicação) verifica `audited_journals=2`, 4 checkpoints reais, 6 parciais separadas e 34 horas não publicadas entre coortes; adulteração do digest arquivado bloqueia integralmente, nunca transforma parcial em PIT. O padrão D299 sem epoch arquivado não muda.

### J4/D307 — replay de cashflows sintéticos de parciais e residual

Executar `test_synthetic_partial_costed_replay.py`, testes PRE1–PRE3 e J3/PRE2, além da suite inteira e CI Linux/Windows/PAPER. Esperar 100→50→20→6 unidades em 50/60/70, inclusive funding sobre quantidade remanescente; custos de abertura sobre 100 e de saída sobre 94, preço/corte causal e runner com marca sem exit fill. Rejeitar IDs duplicados com preço diferente, funding duplicado divergente, overfill, tranche adiantada, relógio futuro/stale, tipos float/NaN e mudança retroativa de alavancagem. Exigir flags de execução/PnL/liquidação `false` antes da integração.

### J1/D311 — teste de resposta a 10006 no N50 às 16:01 UTC

Cobrir quatro GETs (3 OK, quarto retCode 10006) com tempo monotônico virtual: N50 incremental 8s entre requests, exatamente 4 tentativas e **zero retry** do quarto; N2 e censo 372 GETs não usam esse ritmo. Não criar o cliente antes dos gates de owner/auditoria/UTC, não substituir transport injetado, rejeitar NaN/Inf/bool/intervalos abaixo de 2 ou acima de 12. Falha segue bloqueando publicação, mantém contagens parciais, gatilho OnFailure e sem trading. Regredir tests `test_j1_n50_rate_limit_pacing_d311.py`, `test_j1_bybit_public_transport.py`, M1/D291/D293/D294/D303/D306/D309 e suíte geral. CI Linux/docs, Windows/offline, Chrome/PAPER no HEAD final, revisão SHA e squash merge sem alteração da VPS. Prova 24h N50/rotação só pode ser obtida após recuperação real e nova sequência de fechamentos, nunca de fixtures.

### J1/D312 — forense da epoch atual e release OFF por padrão

Teste `tests/test_j1_n50_recovery_10006_d312.py` com 1 PIT e 3 candles parciais de fixture, rejeição de pointer antigo, erro HALT incorreto, adulterações checksum/cursor, owner sem flag, pedido de execução antes da hora segura, source/units SHA drift, 10006 no novo censo e rollback N2. Testes de integração D304/D306/D311, código Linux/docs Windows/offline e Chrome/PAPER no HEAD final; merge sem release. Na VPS real, auditoria owner e preflight root somente por executor autorizado; só após gate produção recuperar em outra coorte. Não declarar 24h de coleta sem 24 recibos reais nem trading habilitado.

### J1/D314 — escopo WS exato de 50 membros dinâmicos D287

Testar `tests/test_j1_n50_ws_dynamic_scope_d314.py`: catálogo atual fornecido em 1–4 páginas com cadeia de cursores completa, 50 membros D287 presentes, metadados Bybit V5 perpétuos/Trading/USDT, exclusão de campos de bolsa/TradFi/região/underlying e contratos prelisting, `launchTime` causal, leverage/tick/step Decimal finito, limite UTC e digest do manifesto íntegro; falhas de um membro, token ausente, duplicated/páginas forjadas, retCode, NaN, skew/future/stale devem negar seleção antes do WS. Prova de interface `_topic_batches(scope)` exatamente 50 tópicos e D313 50 `confirm=true` → 50/50 no SQLite de fixture, sem HTTP/ordens/PIT REST. Regressão WS supervisor/owner/pipeline, D287/D313 e CI Linux/docs Windows/offline Chrome/PAPER no SHA final. Merge sem deploy; coleta/persistência WS real exige gates separados.

## J1/D315 — testes do adaptador N50 WS owner (sem rede)
`python -m unittest discover -s tests -p test_j1_n50_ws_owner_hour_d315.py -v` (POSIX owner não-root; positivos são skips intencionais em Windows). Fixtures incluem 50/50 e 49/50 com recomposição de lacuna, somente confirm=true, pre-ACK, ACK incorreto, limite de frames, manifesto D287 adulterado/futuro, metadados D314 inconsistentes, lock contendido, journal WS 0700/0600, privacidade count/hash, ausência de REST e systemd. Regressão do D313/D314, supervisor WS e N50 D311/D312; CI Linux/docs + Windows/offline + Chrome/PAPER no SHA de PR antes de merge. Isso **não** substitui 24 fechamentos reais, rotação >=36h, auditor #319 ou gate de release. Ver `docs/J1_N50_WS_OWNER_HOUR_D315.md`.

## J1/D316 — regressões de cache de escopo WS N50
`python -m unittest discover -s tests -p test_j1_n50_ws_private_cache_d316.py -v` em POSIX owner não-root: 50 contratos dinâmicos persistidos e reabertos sem GET; prova 50/50 D313 após reload, sem REST, rescrita negada, catálogo com TradFi negado, CRC/SHA adulterado, owner DAC 0700/0600, symlink, TTL>48h, digest de epoch errado e nenhuma exposição de símbolos no relatório. Windows pula testes POSIX; CI completa Linux/docs Windows/offline e Chrome/PAPER no SHA final. Sem homologação de rede/24h/rotação/provedor/ordens ou custos.

## J1/D317 — regressão de runner owner WS em fixtures
`python -m unittest discover -s tests -p test_j1_n50_ws_cached_runner_d317.py -v`: com temp diretórios/SQLite 0700/0600 e fake socket/clock, 50/50, 49/50, confirm=false, opt-in negado, horário fora de HH:00, manifesto e cache incompatíveis, cache adulterado, journal ausente/0644, bloqueio do diretório REST HALT e nenhum GET/ordem. `test_j1_n50_ws_owner_cli_d317.py` prova bloqueio por default/flags/root, factory pública somente injetada após opt-in e falha sanitizada sem retry. Positivos POSIX nonroot e skip Windows; CI Linux/docs Windows/offline Chrome/PAPER no SHA final, revisão e squash sem deploy se verde. Prova de 24h WS real/rotação >=36h, REST quota e identidade global (#319) **não substituídas** por esses testes.

### D317 — teste de ingresso D314 -> D316 e CLIs separados
`tests/test_j1_n50_ws_metadata_bootstrap_d317.py`: manifesto owner 0600, primeiro GET de metadados N50 válido com cache imutável, leitura D316 sem novo GET, recusa cache existente, 10006 sem retry, TradFi, lock concorrente, janela causal >15m, flags ausentes/CLI OFF, zero WS e ordens. `tests/test_j1_n50_ws_owner_cli_d317.py`: apenas injeta socket público após flags e owner; sem execução real de rede. Revalidar regressões D314/D315/D316 e suite Linux/Windows/PAPER no head final antes de merge, sem produção.

## J1/D318 — validar clock e exclusividade do novo timer WS
`python -m unittest discover -s tests -p test_j1_n50_ws_preclose_timer_d318.py -v` valida `HH:59:30 UTC`, unidade WS específica (nunca REST às HH:01:05), N2/REST preflight conservador em fake systemctl, root recusado, caminho injetado/overlap recusado, fallback seguro e nenhum install/enable no renderer. `systemd-analyze calendar '*-*-* *:59:30 UTC'` confirmou normalização e próxima execução read-only em VPS. CI Linux/docs Windows/offline e Chrome/PAPER no head final, revisão do SHA e merge sem release. Homologação da VPS com 24 fechamentos reais e rotação 36h continua independente.

## J1/D320 — root release N50 WS estritamente pinado
Rodar `python -m unittest discover -s tests -p test_j1_n50_ws_release_d320.py -v`, `bash -n deploy/vps/prepare_install_j1_n50_ws_d320_once.sh` e suite Linux/docs, Windows/offline, PAPER Chrome no SHA final. Sem opt-in não altera, host/SHA/status/digest/caminho inválidos recusados, somente 3 units novas instaladas, isolamento N2 após manifesto/cache PASS, `systemctl disable` parcialmente falho exige rollback, cenário 10006 conserva N2 e HALT REST. O MCP atual não executa root cutover; só execução real do operador via SSH após gatilho autorizado e SHA pinado comprova instalação. A prova 24h/36h é futura após serviço ativo. `docs/J1_N50_WS_ROOT_RELEASE_D320.md`.

## D321 — rotation sem VPS e sem retry sobre 10006
`python -m unittest discover -s tests -p test_j1_n50_ws_epoch_rotation_d321.py -v`: POSIX owner 0700, arquivos 0600, idempotência antes de 36h, troca após 36h sem alterar SQLite antigo, symlinks/tamper/cache mismatch bloqueados, claim único por epoch impede novo GET após falha, CLI usa novo epoch no próximo fechamento, logs só contagens/SHA. `python -m unittest discover -s tests -p test_j1_n50_ws_rotating_systemd_d321.py -v`: timer HH:01:15, coleta HH:59:30 permanece, nenhuma ativação por render, root/path inseguros recusados. Suite Linux/docs, Windows/offline, Chrome/PAPER no HEAD exato. Rotação 36h e 24 PITs REAIS requerem release root posterior; nenhuma CI offline valida isso.

## J1/D322 — gate de instalação rotativa N50 WS em um disparo
`python -m unittest discover -s tests -p test_j1_n50_ws_rotating_release_d322.py -v` e `bash -n deploy/vps/prepare_install_j1_n50_ws_rotating_d322_once.sh` verificam default OFF, preflight fail-closed, 5 units O_EXCL sem substituição do REST, resposta N2->WS->rotator, rollback N2 caso disable N2, enable WS ou enable rotator falhem parcialmente, fallback desliga os 2 timers e restauro N2. Conferir HH:01:15 dentro contrato D286 e WS HH:59:30. Linux/docs, Windows/offline (POSIX skips), Chrome/PAPER SHA final. A CI não comprova rede WS real, 24 candles ou rotação após 36h; isso depende de root SSH depois do gate.

## J1/D323 — witness WS 50 x 24 horas sem rede

A suíte tests/test_j1_n50_ws_24h_witness_d323.py cobre testemunho read-only de 1.200 candles fechados confirmados na mesma coorte (50 por hora e 24 horas consecutivas), lacunas 49/50 ou 23h, captação do snapshot SQLite audit() D313, hashes e escopo D321/D316, janela UTC de auditoria, falha do WS, failback N2 e rotação inativa. Verificar proibição de HTTP/WS, mutações, ordens, relatório com símbolos/preços, e gates owner/flags. Exigir CI Linux/docs, Windows/offline, Chrome/PAPER no commit final e revisão. Testes offline não certificam instalação VPS nem coleta/rotação reais; depois de D322 executar comando owner somente leitura e confrontar evidência 24h/36h com gates separados.

## J1/D324 — planejamento REST direcionado por lacunas WS

Em fixtures offline D313, confirmar que 50/50 WS gera zero URLs REST; 49/50 gera somente um GET de kline.60 da hora exata; 47/50 gera tres URLs; 46/50 e zero/50 recusam GETs. Testar max_gets com teto 3, relogio UTC 3 a 15 minutos apos fechamento, scope D287 e WS causal, digest SQLite/candle adulterado, URI de origem Bybit restrita e ausencia de simbolos/URLs no relatorio sanitizado ou repr. Garantir que campo privado no journal nao altera audit() legado e que nenhuma funcao realiza rede, modifica SQLite, publica PIT, mistura REST->WS ou executa ordens. CI Linux/docs + Windows/offline + Chrome/PAPER, revisar SHA final e integrar sem deploy. Plano nao certifica 24 horas nem instalacao N50 D322.

## J1/D325 — degradacao limitada com continuidade WS/N2

Verificar via tests/test_j1_n50_ws_degraded_continuation_d325.py: servico owner ativo com 47, 48 ou 49 fechamentos, lock e ACK preservados, gap marker permitido e nenhuma aprovacao PIT deve retornar exit 0, permitindo a hora seguinte; 46/50, tipo invalido, falta de opt-in, erro de rede, ACK incorreto, latencia que invalida a hora, codigo 10006 ou integrity drift devem retornar exit 65 ao systemd para restaurar N2. Provar percurso 3 horas 50 -> 49 -> 50, exatamente 149 velas confirmadas, 1 marcador de gap e ultima hora 50/50, sem inventar a hora ausente para o testemunho 24h. Regredir D313, D315, D317, D322, D324; CI Linux/docs, Windows/offline e Chrome/PAPER no HEAD final e merge sem VPS. Nao homologar 24h/36h com fixtures.

## J1/D326 — WS confirm no limite UTC sem clock artificial

Verificar offline que confirm=true com server_ms=received_ms=end_ms+1 e com +40/+90ms permite entrada e replay SQLite; confirm=false, server preclose, received preclose/futuro, atraso >120s e adulteracao permanecem rejeitados. Confirmar que auditoria fechada so permite >=+1000ms, Top50/24h nao ficam true e fonte nao e assinada. Testar classificacao generica para mensagens desconhecidas e especifica para erro interno de candle aberto apos ACK, sem valores/URL/simbolos. Regressoes D313, D315, D317, D323, D324, D325; Linux/docs, Windows/offline e PAPER no SHA revisado. Sem rede real, sem deploy, sem ordens.

## J1/D326 controlled root recovery verification

Static/offline test tests/test_j1_n50_ws_recovery_release_d326.py
validates bash -n, old source SHA pin, no D322 bootstrap calls,
revalidation of clean owner code before checkout, no systemd mutation
before offline tests, explicit fallback N2 and no destructive cleanup.
The executable itself is never invoked in CI or via the limited MCP.
After a reviewed merge and root-executed recovery, confirm N2 disabled,
WS and rotation timers enabled and first subsequent WS service result;
verify there is no full ranking GET repeat or overwriting N50 REST HALT.

## J1/D327 — rollover WS aberto nao impede candle confirmado

Em testes offline, simular confirm=false com timestamp anterior ao start e posterior ao end (ambos inteiros), mantendo envelope, topico, intervalo e grade validos. Exigir zero insercao, contador sanitizado ignored_open_trade_clock e continuidade do supervisor. Em seguida receber 50 eventos confirm=true da coorte: registrar 50/50 no SQLite da hora, sem promover 24h. Os mesmos timestamps com confirm=true devem falhar. Rejeitar topico estranho, intervalo errado, grade nao alinhada, end inconsistente e OHLC proibido; auditoria so de candles confirmados e nenhum dado inventado. Verificar CLI owner propaga somente contagem sem precos/simbolos. Regressões D313/D315/D325/D326 e CI Linux/docs, Windows/offline, PAPER no SHA final. Recovery D327 tem testes estaticos Bash e exige preflight root, codigo fonte e coorte ativa intactos, testes locais VPS antes de desligar N2, retorno automatico se ocorrer falha. Gate 50x24 e rotacao 36h permanecem reais.

## J1/D328 — triagem de CLOSED WS nao-evidenciarios

Reproduzir offline caso ACK+temporal anômalo antes do candle legítimo: parser D313 deve rejeitar o frame individual tanto antes como depois de D328; ingestor pode **somente descartar**, não criar linha SQLite/resultado 50/50. Injetar as três classes separadas: trade_ms fora da hora, confirm antes de UTC close e evento de candle antigo após 120s; comprovar contadores sanitizados e continuidade da sessão com 50 eventos fechados legítimos posteriores e 50 linhas verídicas no journal. Tópico, intervalo, tipos, OHLC, preço negativo, servidor adiantado, escopo inválido, excedente do limite de descartes seguem não-zero e ativam N2. Rodar testes D328 + regressões D313/D315/D317/D325/D326/D327, Linux/docs, Windows/offline, PAPER no head exato; PR revisão e merge sem deploy. Root recovery D328 é outro gate, com código pinado e fallback N2; ainda exigir coleta real, 50x24h D323, 36h e #319 independentes.

Regressao D328 complementar: exigir comportamento estrito padrao dos ingestors/supervisor, e somente CLI owner-active ativa o descarte temporal limitado explicitamente. Incluir tests/test_j1_n50_ws_open_trade_timestamp_d327.py e tests/test_j1_ws_multihour_soak.py em CI, que precisam preservar suas negativas antigas.

## J1/D329 — adequacao causally bounded de trade timestamp

Testar 50 mensagens confirm=true com trade_ms poucos milissegundos APOS end, mas <=server_ms<=received_ms; opt-in owner deve armazenar 50 eventos preservando timestamp, hash e replay SQLite e auditar 50/50 apenas da hora. O mesmo frame em API offline default deve falhar; trade antes de start, apos servidor, servidor no futuro, stale >120s, intervalo errado, topico nao elegivel e OHLC adulterado nao devem produzir candles. D328 com descarte original deve passar sem opt-in, D313/D326/D327 e suite completa nao regredir. Verificar novas contagens sanitizadas, nenhuma consult REST, nenhuma ordem, e nao promover 24h ou signals. CI Linux/docs + Windows/offline + PAPER no SHA exato; recovery root D329 separado e com N2 rollback, sem repetir rank/bootstrap D322.


## J5/D330 — auditoria N50 WS projetada em HTML mobile

Reproduzir D323 em fixtures independentes: estado aguardando journal com timers active deve produzir 0/24 e aviso de que isso NÃO prova candle; journal parcial com 830 rows deve exibir 0/24 mesmo com integridade; fallback N2 é aviso, não sucesso; 24h locais só com 50x24, pelo menos 1.200 rows, SHA validas, timers/isolamento e flags negativas imutáveis. Recusar 23/24, 49/50, hash adulterada, clock UTC fora de grade/futuro/stale, bool em contagem, ordens ou signals true, chaves extras e strings HTML não reconhecidas. HTML PT-BR, viewport mobile, CSP sem JS/rede/formulário e nenhuma exposição de símbolos. CLI sem 3 flags não pode sequer chamar D323/escrita; escritor exige proprietário não-root POSIX, 0700/0600 e recusa symlink e overwrite divergente. Executar `tests/test_j5_n50_ws_operator_mobile_d330.py`, regressão D323/D301, compilação, CI Linux/docs + Windows/offline + PAPER no head final. Merge sem deploy se revisão e gates verdes. O painel não é evidência live/24h/36h e não pode encerrar J1 ou J5 por si só.


## J1/D331 — determinismo e privacidade do erro após 42 confirmações

Teste `test_j1_n50_ws_halt_taxonomy_d331.py` insere 42 eventos pósclose reais em layout SQLite fixture, segue com replay diferente do mesmo fechamento: exige `ws_journal_closed_replay_conflict`, `closed_events_appended=42`, DB 42, `hour_evidence_confirmed=42`, sem aprovação 50/50 e sem exposição de símbolos/erros; não suprimir erro. Repete com 42 + OHLC incompatível: `ws_closed_ohlcv_invalid` e mesmas 42 linhas preservadas. Sessão 50/50 integral deve continuar satisfazendo auditoria local. Erro arbitrário incluindo símbolo, token ou path jamais ecoa: volta `invalid_or_gapped_market_data`. D313, D315, D325–D329, soak e defaults offline continuam estritos. Teste do script recovery `test_j1_n50_ws_recovery_release_d331.py`: SHA D329 fixado, cinco suítes no Python VPS ANTES do cutover, ponteiro D321, rollback N2, nenhum bootstrap/GET/ordens. CI Linux/docs, Windows/offline e PAPER no SHA final; revisão/merge SEM deploy. Novo root recovery é gate separado, e a primeira prova real não pode ser declarada antes do próximo lease. Contrato `docs/J1_N50_WS_HALT_TAXONOMY_D331.md`.


## J4/RUNNER-COST1 — encerramento do runner, custo e segurança sintéticos

`tests/test_synthetic_runner_costed_close.py`: plano de 100 unidades com 50%,60%,70% do saldo (50,30,14) e fechamento integral do runner (6): LONG bruto=1140, entry=15, exits parciais=15.54, runner exit=1.17, funding=1, líquido hipotético=1107.29; SHORT bruto=-1140, funding=-1, líquido=-1170.71. Regressão custo J3/PRE2, J4/PRE4, Decimal context, alavancagem 50x imutável. Negativas: runner parcial/maior que saldo, planos incompletos, runner nulo, IDs colidentes, duplicata não idêntica (inclusive escala Decimal), funding no/após fechamento, horários/símbolos/posição de fixture inválidos, entradas reais, precisão. Repetição exata conta custo uma vez sem alegar idempotência persistente. Exigir CI Linux/docs, Windows/offline e PAPER/mobile no mesmo HEAD, revisão e merge sem deploy; vedado promover PAPER/venue fills/sinais. Documento `docs/J4_RUNNER_COSTED_CLOSE_RESEARCH.md`. Issue #607.


## J1/D332 — parser Bybit one-character USDT versus coorte técnica

`test_j1_n50_ws_single_letter_usdt_d332.py`: em coorte sintética com 50 contratos, substituir o 43º por símbolo alfanumérico em maiúscula com base de 1 caráter e quote USDT, mantendo registro e recepção causal; exigir 50 novos CLOSED no SQLite fixture após ACK, hash/auditoria 50/50, sem rede, ordens ou autenticação. `parse_offline_confirmed_kline` e `stage_bybit_linear_kline` aceitam apenas se contrato, formato, quote, escopo, relógio e OHLC forem válidos. Negativas: membro externo, base longa, minúscula, sufixo/settlement errado, PreLaunch, LinearFutures, open confirm e candle com relógio/price inválido. Separar `ws_closed_symbol_format_invalid` de `ws_scope_member_invalid` sem texto de erro bruto. `test_j1_n50_ws_recovery_release_d332.py` fixa OLD_SHA D331 e roda seis suítes no Python owner antes do cutover com rollback N2, sem D322/372 GET/ordens. CI Linux/docs + Windows/offline + PAPER/Chrome no HEAD exato; merge sem deployment, gate root separado. A hora real 50/50/24h/rotação não está demonstrada por testes.


### Gate D332 owner de coorte (não duplicar coleta)

`tests/test_j1_n50_ws_symbol_grammar_d332.py` distingue caso sintético 50/50 com um único membro de base de 1 caractere (legacy_rejections=1,new_rejections=0,status `single_letter_legacy_mismatch_in_scope`) do escopo 50 normal (legacy_rejections=0,status `legacy_mismatch_not_established_abstain`), recusa duplicatas, quote não USDT e estruturas adulteradas; sem 4 flags, sem leitura privada. Mock da admissão owner comprova hash/50 membros, nenhum identificador na saída. CLI sucesso somente na hipótese corroborada; recusa em outro estado. Recovery root executa 7 suítes antes desse gate, e o CLI owner **antes** do marco `D332_RECOVERY_STAGE_2_...` e do desligamento de N2. Se absent, N2 continua ativo sem nova coleta WS.


### D332 — regressão transversa do payload SQLite

A CI inicial encontrou `DataGapError: offline candle record structure invalid` ao tentar persistir o ticker fixture de base de 1 caractere. Corrigido o regex de payload de 2..24 para 1..28 conforme gramática auto, sem alterar dados existentes; provas requerem append+audit do mesmo símbolo sintético (1 e 28 caracteres), todos 50 e negativas de escopo, clock, OHLC e idempotência. Não encerrar tarefa somente por `parse_offline_confirmed_kline` aceitar.


## J1/D333 — compensação transacional D332 antes de ativar WS

Testar novo `deploy/vps/recover_j1_n50_ws_d333_once.sh` pinado em D331: sete regressões offline + preflight owner da coorte antes de alterar timers. Teste estático exige trap registrado antes de `checkout NEW_SHA`, `PIN_CHANGED=1` antes da tentativa, rollback de código OLD_SHA verificando `rev-parse HEAD` e `status --porcelain`, `RECOVERY_FINALIZED=1` apenas no fim. `test_j1_n50_ws_atomic_recovery_d333.py` executa **somente trechos de funções com mocks** de git/N2 em subprocesso Bash: preflight abortando (return65 e pin restaurado); cutover incompleto (N2 e pin restaurados); sucesso (sem rollback); falha na compensação de N2 ou código (return75); falha antes de checkout (não alterar pin). Sem executar root, GET, SQLite, testes live ou systemctl real. CI Linux/docs, Windows/offline e PAPER/mobile no SHA revisado; merge sem deploy. Contrato `docs/J1_N50_WS_ATOMIC_RECOVERY_D333.md`. Ref #611.


### D333 — serviço após rollback parcial

`systemctl reset-failed` pode deixar `cia-j1-n50-ws.service` em `inactive` depois do fallback. O preflight do D333 aceita apenas `failed|inactive` (nunca `active`, estado de execução ou serviço desconhecido) sob N2 active/enabled e WS/rotação disabled. Verificação estática cobre ambos checkpoints antes/depois dos testes, sem acessar systemd real.


**D333 — nenhum serviço WS em paralelo ao N2:** rollback pós-cutover deve desativar timers, parar o serviço WS eventualmente já iniciado, exigir estado `inactive|failed` e somente depois habilitar N2. Caso o serviço permaneça ativo/indeterminado, compensação falha (75). Teste estático garante essa ordem; mocks garantem o tratamento do retorno, sem alteração real de unidades em CI.


## J3/PRE29 — gate condicional do runner com trajetória de mark

`tests/test_synthetic_runner_liquidation_gate.py`: combinação do J3/PRE16 com custo terminal J4/RUNNER-COST1, com 100=50+30+14+6, entrada @100 e leverage50, margem sintética200. Exigir net condicional 82.829 com custo/fee/funding explícitos e `OPEN_UNRESOLVED` em todos os 4 ticks. Inserir tick anterior mark97 e trade100: `LIQUIDATION_CONDITION` a 50x deve **suprimir PnL**, mesmo que os fills futuros sejam ficticiamente lucrativos; mesma trilha com 10x/margem1000 não deve alcançar o limiar. Stop/target anterior sempre suprime net (não implica fill). SHORT reversão do funding/custos; negativa de plano/outro lado, qty/leverage/margem, fees/slip, preço/hora de parcial ou runner, as_of desalinhado, gap de tick, funding futuro/repetido e tipos inválidos. Teste de independência do contexto Decimal e bloqueio de rede. Contrato usa proxy de notional integral e não prova risco reduzido após parciais, intrabar, venue PnL ou financiamento real. CI Linux/docs, Windows/offline, PAPER/mobile no HEAD e merge sem deploy. Issue #613, `docs/J3_RUNNER_CONDITIONAL_RISK_GATE.md`.


## J2/CONFLUENCE1 — concordância de breakout BTC e pullback sobre candle fechado

`tests/test_synthetic_entry_confluence.py`: candles fixtures end-to-end LONG e SHORT com ATR comprimido prévio, rompimento, tendência anterior e pullback de barra passada, todos no último candle fechado causal; SHORT só passa com BTC downtrend, LONG só com uptrend. Com dois ativos, preservar ordenação PRE4 e não fixar meta de posições. Ausência de pullback atual, candle anterior, side contrário, BTC sideways/stress/oposto, breakout sem gatilho e relative strength ruim devem abster sem sinal. Negar duplicatas, símbolos extras, rank alterado, clock/recebimento futuro, convenções de features diferentes, venue/intervalos, candles non-fixture e ativos fora do mesmo UTC. Contexto Decimal e network off; relatório sem IDs/símbolos, preço ou estimativa de lucro. Exigir CI Linux/docs + Windows/offline + PAPER/mobile no HEAD exato, revisão e merge sem deploy. **Ninguém ganha direito a sinal, ordens, execução ou otimização automática por concordância**. Issue #615, contrato `docs/J2_SYNTHETIC_CONFLUENCE_RESEARCH.md`.


## J3/CONFLUENCE-OOS1 — gate sintético OOS pareado (#617)
Executar `python -m unittest discover -s tests -p test_synthetic_confluence_costed_oos.py -v` e regressões J2 BTC screen, J2 confluence, J3 AB costed OOS e walk-forward/purging. Exigir baseline > confluência em fixture positiva, confluência com marks idênticos aos do mesmo evento baseline, validação de perda quando muda apenas futuro sem mudar gatilho, tarifas e slippage alterando mark mas não seleção, plano/fold corrompido rejeitado, fontes sintéticas idênticas UTC, ordem de ativos e Decimal context invariantes, sem rede/banco. `compileall`, CI Linux/docs + Windows/offline + PAPER/mobile no HEAD; inspeção e merge sem deploy. Ex-post OOS não prova lucro, liquidação, fill ou trading. Ref #617.


## J1/D335 — margem de auditoria WS N50
Reproduzir 50/50 com sessão que consome todo budget, acrescentar atraso simulado de 10s entre fim de lease e D313: não exceder +120s e auditar 50 SQLite fixtures; 49/50 não pode virar sucesso. Regressões D313/D315/D317/D323/D325/D333 e Python compileall, CI Linux/docs + Windows/offline + PAPER/mobile no HEAD. Auditoria timestamp não relaxada. Não rodar na VPS sem root gate pinado e rollback N2; nenhuma limpeza nem REST GET. #619.


## J1/D336 — release root focal para folga D335
Testar `tests/test_j1_n50_ws_root_recovery_d336.py`: `bash -n` sintético, SHA D333 pinado, exclusão da janela UTC 00–02min/58–59min (rechecagem após testes), margem +105s presente e ancestralidade origin/main, trap antes de checkout, cutover após preflight, mock Bash de rollback de pin/N2 e falhas de compensação. Rodar regressões D313/D315/D317, D326–D332 e suite completa Linux/docs, Windows/offline e PAPER/mobile no HEAD exato. Merge somente após revisão sem deploy; operação root/owner privado é separada e exige verificaçao do SHA efetivamente instalado. Provar nova hora 50/50 pós-release, sem confundir 50 rows com 50 auditados. Sem D322 bootstrap, GET, ordens ou SQLite mutation. #619/#585.


## J5/PROGRESS1 — verificações de progresso log-derived (#622)
Executar `python -m unittest discover -s tests -p test_j5_n50_ws_hour_progress.py -v`, compileall e suite Linux/docs+Windows/offline+PAPER/mobile no SHA exato. Falsificar 50 appends com status audit-abstain, duplicatas, gaps, UTC prematuro +2min, SHA ausente, tipos bool/int, JSON com chave duplicada, registros futuros e status malicioso; nenhum caso deve promover 24h formal ou renderizar símbolos, preços, SHA ou HTML arbitrário. Conferir CLI sem optin não lê stdin; com JSON <=1MiB produz só contagens ou HTML CSP no stdout. Sem deploy, banco, ordens ou chamadas REST. Referência #622 e D323.


## J2/WS-READ1 — integridade do journal WS 50×24 (#624)
Executar `python -m unittest discover -s tests -p test_j2_n50_ws_private_screen.py -v`, regressões D313/D323 e J2 D300, compileall e suíte offline (Linux/docs, Windows/offline, PAPER/mobile). Criar journal WS privado 0600 de 1.200 candles (50 contratos×24 candles), comprovar métrica BTC, rompimento, ATR e turnover reutilizando D300; negar sem opt-in, 49/50, digest adulterado, data futura, janela após +59min, escopo/registry mismatch, symlink/nome REST, diferença entre snapshots e valores privados no relatório default. Confirmar `formal_d323_24h_verified=false`, `approved_for_signals=false`, `orders_sent=false` e nenhuma conexão de rede. Verificar SHA, diff, CI e merge sem deploy. Pesquisa ao vivo só depois de 24h real + gate owner explícito. #624.


## J5/MVP1 — critérios funcionais de app (#626)
Testes `tests/test_j5_product_app_mvp.py` e `scripts.audit_j5_product_app_browser` devem confirmar HTML aberto no Chromium real, 320/390/768/1280 sem overflow, CSP sem requests, navegação, cenário inicial 3 USD × 50x, 50/60/70% sobre saldo restante com runner 6%, mudança do leverage global preservando posições prévias, pausa local, persistência/reload, importações count-only N50/J2, recusa JSON inválido e nenhuma ordem. Testes de segurança de export/entrada local, sem credenciais nem internet. CI Linux/docs, Windows/offline e Chrome/PAPER no HEAD revisado; merge sem deploy, sem afirmar produção/live aprovada. `docs/J5_PRODUCT_APP_MVP.md`.


## J5/APP-DATA1 — fluxo real de importação N50 offline (#628)
`python -m unittest discover -s tests -p test_j5_n50_ws_journald_export.py -v`: NDJSON journald sintético da unidade esperada, 50/50 de duas horas, abstenção com 50 appends, duplicata, hora futura/+2min, timestamp microsegundos boolean/inválido, mensagem malformada, JSON duplicado, 1MiB/4096, opt-in não consome stdin, saída sem símbolos/preços/paths/digests e flags D323/live false; zero network/db/systemd. CI Linux/docs, Windows/offline e Chrome/PAPER no head exato; review e merge sem deploy. `docs/J5_N50_JOURNALD_IMPORT_BRIDGE.md`.


## J5/APP-SYNC1 — refresh automático restrito a loopback (#630)
`tests/test_j5_local_readonly_server.py`: validar `journalctl` argv/timeout/bounds e read-only, Host/Origin DNS rebinding, CSP, 405 em escrita, 404 em paths externos, HTTP503 sanitizado, 24 slots count-only sem símbolo/digest, nenhuma concessão D323. `tests/test_j5_product_app_mvp.py` exige `connect-src 'self'` e origem loopback explícita no JS; a abertura `file://` não faz GET. `scripts.audit_j5_product_app_browser` exercita Chrome 320/390/768/1280, auto GET local sem importar JSON, refresh após erro descartando stale e requisições externas 0. CI Linux/docs, Windows/offline e Chrome/PAPER no SHA revisado; squash merge sem deploy. Acesso remoto, HTTPS e release de VPS dependem de gate próprio. `docs/J5_LOOPBACK_AUTO_STATUS.md`.


## J5/APP-SYNC2 — pesquisar somente após 50×24 do owner (#632)
Confirmar `read_j2_descriptive()` com wrapper J2 mockado, `allow_private_readonly_research=True` e `include_private_symbols=False`, recusar missing window, 49/50, valores fora da janela, SHA inválido, sinal/ordem, row privativa, fonte não autenticada, nunca emitir path/hash de registry. HTTP `GET /api/j2-research` apenas loopback; 503 sanitizado e métodos de escrita bloqueados. Chrome real em localhost deve carregar contagens J2 synthetic 50/50 e zerar status quando backend recusar; no modo `file://`, nenhuma requisição externa. Ciclo J1/N50 segue independente. CI Linux/docs, Windows/offline e Chrome/PAPER no head exato; merge sem deploy/ordens. `docs/J5_LOOPBACK_AUTO_STATUS.md`.


## J2/J3/#640 — maturação referencial e custos hipotéticos sem look-ahead

Executar `python -m unittest discover -s tests -p test_j3_ws_watchlist_forward_marks.py -v`, regressões de `test_j2_n50_ws_descriptive_watchlist.py`, `test_j2_n50_descriptive_watchlist.py` e `test_synthetic_cost_scenarios.py`, compileall e suíte geral Linux/docs, Windows/offline e navegador PAPER no SHA final. Cenários obrigatórios: seleção congelada antes de fechar horizonte 1/4/8/24h; resultado ainda não maduro, registro atrasado, epoch trocada, preço BTC ou candidato ausente, future contaminado, digest adulterado e entradas numéricas inválidas devem falhar fechado. Alterar apenas os preços futuros nunca deve alterar seleção; alterar taxas/slippage/funding só altera referência líquida, nunca movimentos brutos. A saída não pode conter tickers, preços, endpoints, ordens, backtest financeiro aprovado, ou alegar prova prospectiva. Não acessar SQLite, VPS ou venue neste incremental. `docs/J2_J3_WS_FORWARD_OUTCOMES.md`.

## J5/OPPORTUNITIES #642 — watchlist real J2 no browser local

Executar `tests/test_j5_product_app_mvp.py` e `scripts.audit_j5_product_app_browser` com Chromium real em viewport 320/390/768/1280: importar JSON WS com até 5 observações por direção, verificar ranking/regras/status, cartão responsivo e sem overflow; importar JSON agregado sem nomes e não fabricar tickers; adulterar símbolo com HTML, ordem, SHA, origem, ratio, shortlist parcial e contador para garantir recusa, mantendo última tela segura. Confirmar que a importação não altera `state.positions`, não chama endpoint, não usa `innerHTML`, não faz upload ou persistência de símbolos, não executa trade. Rodar Linux/docs + Windows/offline + PAPER/mobile e revisar SHA antes do merge sem deploy. Documento `docs/J5_WS_WATCHLIST_MOBILE.md`.


## J2/J3 #644 — persistência de decisões WS owner para outcomes causais

Executar `python -m unittest discover -s tests -p test_j2_ws_prospective_ledger.py -v`, regressão `test_j2_n50_ws_private_screen.py`, `test_j2_n50_ws_descriptive_watchlist.py`, `test_j3_ws_watchlist_forward_marks.py` e `test_synthetic_cost_scenarios.py`; compileall; CI docs/Linux, Windows/offline e PAPER/mobile no SHA final. Verificar exatamente dois opt-ins e relógio UTC medido pelo próprio owner: sem dados completos ou registro tardio não grava; repetição não sobrescreve; arquivo owner 0600, diretorio 0700, hash e SHA do escopo/metadados; symlink/hardlink/mode aberto, corrupção ou troca de epoch resultam em abstenção; custo maior piora a referência líquida sem mudar candidatos; sem rede/SQLite novo/ordem. `include_private_last_closes` nunca aparece em relatórios J2 default ou HTTP J5; apenas no owner explicitamente autorizado. Registrar que SHA self-owned não prova registro prospectivo independente. Sem release VPS na PR. Ref #644.

## J5/PAPER-MARK1 #646 — campo mark hipotético por posição

Regredir `tests/test_j5_product_app_mvp.py` e `scripts.audit_j5_product_app_browser` com valores positivos/negativos, entrada 100, mark 101/99, margem US$3 e 50x para LONG bruto +US$1,50/-US$1,50. Após parciais 50/60/70 do saldo restante, mark 101 deve indicar +US$0,09 bruto, nunca +US$1,50; SHORT inverte o sinal. NaN/mark inválido deve apagar resultado antigo e exibir erro. Garantir nenhuma alteração de posição, ledger, alavancagem, storage ou request por edição. Testar mobile 320/390/768/1280, sem overflow, e inspeção de CSP/sem dinâmica HTML. CI Linux/docs, Windows/offline e PAPER/browser no HEAD exato; sem deploy, mercado real, ordem ou autorização financeira. Ver `docs/J5_PAPER_MARK_REFERENCE.md`.

## J5/PAPER-BACKUP1 #648 — roundtrip export/restore somente local

Chromium real com browser downloads: abrir dois cenários PAPER, configurar 50x/20x e parciais, exportar `cia-j5-paper-local-export-v1`, resetar com confirmação, tentar restaurar **cancelando** (continuar vazio), restaurar **aceitando** (recuperar estados e alavancagens), reload (dados persistidos), mark hipotético não persistido. Rejeitar arquivo `orders_sent=true`, campo secreto extra, schema/hora inválidos e ledger corrompido sem sobrescrever estado. Verificar FileReader sem request/upload e limites de tamanho <=1MiB. Regressão `tests/test_j5_product_app_mvp.py`, `scripts.audit_j5_product_app_browser`, suíte Linux/docs, Windows/offline e PAPER/Chrome com SHA final. Sem custos extras, ordens reais ou mudanças J1. `docs/J5_PAPER_LOCAL_BACKUP_RESTORE.md`.

## J4/J5 #650 — ciclo automático PAPER por fechamentos hipotéticos

No Node e Chrome testar posição LONG/SHORT de entrada US$100 com alvo1 1%, alvo2 2%, stop adverso 1% e parcial 50% do restante: sequência LONG mark 101/102/99; SHORT 99/98/101, duas saídas sobre saldo e stop de runner. Valores/limiares calculados apenas com BigInt; preços mais extremos não executam dois alvos no mesmo passo, STOP sempre prioritário. Alvo duplicado, `step` repetido, mark NaN/zero, configuração fora de ordem e runner insuficiente devem recusar sem modificar estado ou eventos. `validateState` deve flagrar `hits` alterado, tag automática com ordem falsificada, e preservar import/export v1 de posições legadas e automáticas. Browser 320px opt-in→alvo1→reload→alvo2→STOP→reload; regressão 390px de mark manual, parciais, 2 posições, reset/restore e N50/J2, 768/1280 sem overflow nem network. Rodar CI docs/Linux, Windows/offline, PAPER/browser no SHA final; sem VPS, mercado real, ordens ou backtest financeiro. Ver `docs/J4_J5_PAPER_AUTOMATIC_EXIT_SIM.md`.

## J5/J6 #652 — replay em lote PAPER transacional

Validar no Node `CIAEngine.replayAutoPaperMarks` com lista 1..24 de string decimal positiva, LONG cenário 101/102/99/98 (dois alvos, STOP, um mark ignorado), SHORT 99/98/101, e rejeitar array vazio/25, NaN na **última linha** sem criar parcial anterior. Em cenário com parcial manual que torna impossível segunda saída automática (runner floor), verificar rollback integral por `JSON.stringify` da posição original. Revalidar conservação do ledger e ordens=false. No Chromium 768 px, preencher textarea, executar lote uma vez, conferir histórico e persistência após reload, sem overflow/rede; regressão 320px de passo individual, 390px de backup/restore e N50/J2. CI Linux/docs, Windows/offline e PAPER/Chrome no HEAD final; sem deploy. `docs/J5_PAPER_BATCH_MARK_REPLAY.md`.

## J1/Top50 #319 — aceite de pesquisa D279/D356 sem prova manual por token

Não repetir classificação manual. Verificar integridade/paginação de catálogo Bybit (LinearPerpetual, Trading, quote/settle USDT, vetos TradFi D264, ambiguidades fail-closed), output D279/D280 e combinação D281 histórica. Reusar D286/epoch D287/D294 para auditar ranking na janela PIT atual: soma de turnovers USDT das **24 velas horárias fechadas** por candidato elegível, sem ticker rolling/velas futuras, classificação explícita de dados faltantes, empate determinístico, deduplicação, veto a ranking global se houver concorrentes potencialmente maiores não observados, manifesto hash e rotação >=36h sem trocar membros retroativamente. Prova real owner somente leitura com contagens e digests, CI/review no SHA exato quando código mudar. Para J1 pesquisa não exigir duas fontes por símbolo ou mídias sociais; identidade independente e risco de negociação real são gates separados J6. Nunca rearmar N50 nem descartar 24h D323 já homologadas; sem ordens, dinheiro ou release.

## J1/D357 #319 — recibo PIT de integridade do ranking N50 (sem reabrir D279)

Testes D286 `tests/test_j1_auto_current_closed24h_once.py`: 51 candidatos, um com 23h, ranking provisional 50/50 entre completos, `insufficient_closed24h_candidates=1`, `all_provisional_candidates_have_complete24h=false`, zero ordens/marketwide. D287 `tests/test_j1_auto_research_epoch.py`: contador da pool reconcilia exatamente `complete_positive+complete_zero+incomplete`, timestamps UTC +1..15min, digests e flag consistentes; contrato inválido/falsificado falha antes de gravar scope; recibo só com contagens/hashes, sem símbolo/valor. D321 `tests/test_j1_n50_ws_epoch_rotation_d321.py`: agrega sanitizado na resposta bem-sucedida, não muda claim/no-retry/rollback nem endpoint de rede. Reexecutar CI Linux/docs + Windows/offline + PAPER/Chrome na PR; diffs/review no SHA exato e merge sem release. Prova owner real de cobertura integral PIT requer relatório de uma rotação futura implantada sob gate; logs antigos não podem ser retroativamente certificados, D323 já permanece PASS. Ver `docs/J1_TOP50_RANK_COVERAGE_AUDIT_D357.md`.

## J1/D359 #319 — prova GET-only da pool atual sem parar N50

Auditar `deploy/vps/audit_j1_top50_rank_d359_once.sh` com testes estáticos/ `bash -n` e revisão; CI Linux/docs, Windows/offline, PAPER no SHA. Somente em `srv1319424` owner `cia-probe`, NTP, timers WS ativos, checkout GitHub privado 0700 pinado, regressão D286/D287/D321 offline, não alterar nenhuma unidade. Uma tentativa D286/D287 `capture-seal` na janela exata 15/11 19:01:30 UTC; reproduzir e validar recibo de `rank_candidate_pool_count`, `rank_complete_positive_24h_candidates`, `rank_incomplete_24h_candidates`, `rank_complete_zero_turnover_candidates`, catálogos estáveis e digests. Aceitar apenas se 0 faltas/0 ordens/0 DB writes, hipótese de pesquisa explicitamente delimitada. Guardar job ID, SHA e resultado sanitizado no GitHub; ausência de prova ou rate limit = abstenção sem retry e sem reiniciar N50. `docs/J1_TOP50_OWNER_AUDIT_D359.md`.

## J1/D360 — aceite técnico da coleta/ranking Top50 para pesquisa (15/11/2026, 20:24 UTC)

**PIT real final comprovado:** na VPS, D359 job `484e99fb820b435e8096c471ec2dfc8a` status `completed`, exit 0, `D359_POOL_COMPLETENESS=PASS_RESEARCH_ONLY`, horário de captura 19:01:30–19:13:54 UTC e 24h fechadas até 19:00 UTC (`1794769200000`). **370/370 candidatos elegíveis técnicos da pool D279 tinham histórico fechado completo**, 0 incompletos, 0 zeros, catálogo pré/pós estável, 372 consultas, seleção selada de 50 com digests (pool `115eb222184de24706f585143d343d9064d52f2d2e0e329de45730e37c231c96`, rank `72141c142897c7fff84c001a1945490d3453ff3b20e5d75c756553d95fa98de8`, scope `3e41cce27e68fa0c9c267fa5adeb240161657fbe04bb1575b48b4e1f75f99258`), `orders_sent=false`, `database_modified=false`. Registros reais anteriores: D286 11/11 370/370 com janela PIT própria; rotação D321 14/11 com nova epoch e antiga preservada; D323 15/11 aprovou 24×50 e 1.200 registros SQLite WS da epoch 14/11. **Não confundir snapshots diferentes** ou promover retrospectivamente a completude da seleção 14/11.

**Código e validação:** PR #654 D357 (`dd6aab6d02de8452346b236b3c1f3ff4e28d7869`) e PR #655 D359 (`b75124c2efbfa1a2a5d1b2c38f0f597c397e2d90`) integradas. PR #655 head revisado `852646205dfa5a7bcedfccbdfcf9dd8eedf2502b`, 3/3 CI Linux/docs, Windows/offline, PAPER/Chrome verdes, 32 regressões owner locais PASS. Auditor foi instalado em checkout privado **isolado**, não houve atualização do código do serviço WS/rotador, SQL write, mudança systemd, ordem ou gasto. Timers WS/rotação permanecem ativos/habilitados na verificação de 20:23 UTC. A automação de 16:20 BRT não publicou o resultado, portanto o próprio executor reconsultou e gravou a evidência no GitHub (issue #319 D360), que foi **CLOSED/completed em 20:24:48 UTC**.

**Decisão de aceite:** J1 é aprovada **no escopo de fundação de dados e seleção dinâmica de Top50 técnico de perpétuos USDT para pesquisa pessoal**, com ingestão/read-only, histórico UTC fechado, qualidade, persistência, integridade WS, rotação e seleção PIT causal auditados. O aceite não implica catálogo crypto-only global independente, fonte autenticada para ordens, garantia de feed ininterrupto futuro, revisão de todos fornecedores Kraken/Binance, homologação operacional 24/7 para produção, rentabilidade ou execução financeira. `marketwide_top50_verified=false`, `crypto_identity_independently_verified=false`, `approved_for_signals=false`, `live_trading_authorized=false` **permanecem obrigatoriamente false**. Issues J1 auxiliares de refinamento (#429 supervisão/health avançado, #525 cenários 48h, #585 reconciliação REST de gaps) podem permanecer abertas para evolução e J6; **não reabrir a coleta/24h já comprovadas**. O produto J2/J3/J4/J5/J6 permanece em desenvolvimento e não está pronto para ordens reais.


## J2/J3 OPS-PROSPECTIVE1 #656 — aceitação do preflight, não dos retornos

Executar suites `test_j2_ws_owner_preflight.py`, `test_j2_ws_prospective_ledger.py` e `test_j2_n50_ws_private_screen.py`; CI Linux/docs, Windows/offline e PAPER/Chrome no head exato. Provar opt-in exigido antes da leitura; owner POSIX não root; diretório pai e ledger 0700/0600 sem alteração; sem symlink; `timedatectl` NTP com timeout e fail-closed; limite UTC HH:+3 inclusivo e HH:+59 exclusivo; relógio que recua/salta, mudanças de epoch e 50×24 incompleto abstêm; nenhum stdout com símbolos/preços/paths; zero novos GET, ordens, arquivos, ALTER/INSERT/UPDATE/DELETE ou alteração systemd no preflight. Confirmação real de score 1/4/8h requer captura anterior e velas posteriores observadas em tempos distintos, sob gate de implantação futuro. PR verde não significa sinal, OOS ou backtest financeiro aprovado. Ver `docs/J2_WS_PROSPECTIVE_PREFLIGHT_656.md`.


## J2/J3 D362 #658 — contrato de execução owner em VPS sujeito a gate

Executar `test_j2_ws_owner_pilot_d362.py`, `test_j2_ws_owner_preflight.py`, `test_j2_ws_prospective_ledger.py` e `test_j2_n50_ws_private_screen.py` com CI Linux/docs, Windows/offline e PAPER/Chrome no SHA da PR. Testar shell `bash -n`, modos e argumentos inválidos antes de qualquer rede, recusa de root/host/clock/timer/N50 parcial, owner/DAC/checkout SHA limpo, limites de tempo e regressões de segurança. O executor não pode ativar, reiniciar ou parar unidades; o preflight não cria diretórios, nem lê arquivo privado; a captura é gated e no máximo uma por invocação; resultado bruto de símbolos/preços nunca é exposto. A primeira captura real e score futuro são gates separados de testes offline e do merge.

## J3/J5 #661 — evidência de importação causal e UI sem sinais
Validar via Node/teste offline `E.validateProspectiveCapture` e `E.validateProspectiveScore` com chaves exatamente allowlisted, rejeição de símbolos/dados privados, flags true, timestamps futuros ou desalinhados, pontuação sem captura/digest da hora, prazo diferente, contagem falsificada, PnL numérico em captura vazia, overwrite de horizonte e valores `NaN`. Validar HTML estático, CSP, `textContent` e legibilidade responsiva nos testes PAPER Chrome. Todas as observações devem ficar fora do `localStorage` e de qualquer endpoint; nenhum sinal, lucro, score ou sucesso real presumido por fixtures.

## J2 #663 — verificação de candidato recorrente sem deploy
Testes offline: opt-ins obrigatórios, POSIX UID/GID não root, janela HH:07..HH:13 UTC, drift e mudança da hora, preflight 50×24 não pronto, flags de segurança, relatório de captura com chaves exatas, 0–10 candidatos, duplicate-hour idempotente, zero network/DB write/ordens e timer `Persistent=false`. O renderer aceita apenas SHA40 exato, gera `User=cia-probe`, rede privada, FS estrito e caminho de write no ledger J2; unit não se instala. Gate VPS posterior deve conferir `systemd-analyze verify` e executar teste one-shot sandboxed sem capturar ou mudar N50 antes do release aprovado.

## J4/J5 PAPER-RISK1 #665 — variação bruta sobre margem sem liquidação
Node offline: LONG50 entrada 100→98 = -100% bruto de margem, →97 = -150%; →101 = +50%; SHORT20 100→102 = -40%, →98 = +40%. Após saída parcial de 50%, LONG 50x 100→98 passa de -100% para -50% **sobre margem original**; alterar alavancagem global não altera `leverageAtOpen`. Reject NaN, zero, negativo, leverage inválido, posição fechada. UI mark manual não persiste no estado, exibe alerta sem simular liquidação/stop/ordem. Regressões navegador mobile, CSP, e CI Linux/docs + Windows/offline + Chrome/PAPER no HEAD exato.

## J3 #667 — score prospectivo horário de pesquisa, apenas contrato offline
Testar `test_j3_ws_owner_forward_tick.py`: opt-ins, owner POSIX, UTC HH:17–HH:24 estrita, preflight 50×24, score em 1/4/8h e validação de hora/coorte da decisão, flags de trading falsas, tipo/valores de métricas finitos, zero candidatos sem PnL e múltiplas abstenções legítimas; nunca leak de símbolo, preço, path, API/SQL write ou mutações. Validar renderer systemd read-only SHA40/PrivateNetwork/Persistent=false e CI Linux/docs + Windows/offline + Chrome/PAPER no HEAD exato. Implantação requer `systemd-analyze verify` em host isolado, preflight e gate de produção; PR verde não é resultado OOS financeiro.

## D383 — validação obrigatória da Bybit V5 escolhida

- **Inventário/Top50:** fixtures Bybit REST com paginação >500, `LinearPerpetual`, `status=Trading`, quote/settle USDT, identidade crypto-only, `turnover24h` cotado, ticks/minNotional/qtyStep/max leverage e snapshots PIT; incluir instrumentos TradFi e ativos saindo do N50 mas com posição aberta.
- **Velas e tempo real:** REST `/market/kline` newest-first, tamanho 1000, exclusão de vela aberta, gaps/digest; WS `kline.60` `confirm=true`, ticker snapshot/delta com campo ausente significando inalterado, ordem de timestamps, mark separado de last, book snapshots/resequenciamento, heartbeat, desconexão, reconexão e limites de fila/memória. REST OHLC não inventa trajetória intrabar perdida.
- **Operações:** apenas fixtures de REST create/amend/cancel/trading-stop, WS privados `order.linear/execution.linear/position.linear`, REST recuperação `order/realtime/history/execution/list/position/list`; ACK diferente de fill, múltiplos execId, duplicatas, cancel-vs-fill, timeout UNKNOWN, reduceOnly, proteção `Full/Partial`, `tpSize=slSize`, modo one-way/hedge e `positionIdx`.
- **Risco:** 50x por símbolo/posição não deve alterar posição ativa ao trocar configuração global; margem pequena abaixo do mínimo causa abstenção, nunca arredondamento silencioso; validar slippage/IOC, fees, funding, liquidação, distâncias/latências e proteção nativa efetivamente instalada.
- **Gates:** PAPER offline sem ordem/chave, piloto WS público read-only isolado e medido na VPS, testnet autenticada somente com nova autorização, live somente decisão explícita J6. Nenhuma CI com rede de corretora. Ver `docs/BYBIT_V5_ARCHITECTURE_D383.md`.

## J4/D387 — regressão de saídas parciais PAPER intrahora

Exigir testes com uma única hora UTC: entrada OPEN fictícia CONFIRMADA às 10h05, primeira intenção automática `REDUCE_ONLY` às 10h12, nenhuma duplicação sob replay/UNKNOWN e nenhuma segunda tranche sem fill confirmado, depois outra intenção às 10h19 após fill explícito e runner preservado. LONG usa bid, SHORT usa ask; Last/Mark não são preço de fill. Cotações stale, spread excessivo, book vazio, símbolo incorreto, relógio futuro ou conflito de plano suspendem reserva; cancel/reject/partial/UNKNOWN nunca recebem reenvio cego; duas threads concorrentes não geram segunda intenção. Verificar `orders_sent=false`, `order_submission_enabled=false`, `native_stop_verified=false`, `real_fill_verified=false` e `net_pnl_verified=false`. Não reivindicar proteção de stop/trailing anterior às parciais antes de nova implementação e teste específico #676. Sem rede, testnet ou live.


## D447 — testes de entrada observada em diário PAPER, sem ordens

Validar com `python -m unittest -v tests.test_j2_observed_paper_entry_d447` e suíte completa (Linux/Windows/mobile) no SHA exato. Casos: sinal LONG/SHORT no último close público; ticker D385 pós-close e fresco em relógio exchange/recepção; vedação a stale, futuro, troca de símbolo/fonte e BBO cruzado; primeiro alvo parcial líquido de taxas e slippage >0; stop hipotético+custos abaixo da margem, lembrando que isto não prova liquidação; PRE11 com leverage imutável da abertura; kill-switch, risco AUTO8, journal AUTO2 PENDING com receipt; restart/replay sem duplicação; histórico público adulterado recusado, sem reclassificar quality; nenhum FILL, posição AUTO4, rede ou ordem. EVIDÊNCIA pendente de CI e prova operacional; sem homologação de feed real 24x7, worker D444 ou retorno financeiro OOS. Detalhes `docs/J2_J3_PAPER_ENTRY_D447.md`.


## D448 — aceite da abertura observada ao monitor PAPER

Reexecutar `tests.test_j2_observed_paper_entry_d447`, `tests.test_j4_automatic_entry_materializer_d448` e `tests.test_demo_j2_j4_observed_paper_cycle_d448` em Linux não-root e suíte completa Linux/Windows/Chrome do SHA final. Verificar contrato D434/D435 sem reclassificar origem, dois ticks causais D385 com ACK e latência pós-OPEN, PRE2 custo alvo/stop, PRE11 margem 50x por posição, AUTO2 FILL explicitamente fictício e único, AUTO4 mesma intenção/evento/receipt, D425 manifesto seguro e D444/J5 leitores. Injetar crashes entre AUTO2→AUTO4 e AUTO4→manifesto, kill-switch e replay, stop-first e primeira parcial, veto custo/spread/liquidez, alteração de plano/permissão. Demonstrar sem rede/ordem `scripts.demo_j2_j4_observed_paper_cycle_d448` LONG/SHORT. CI apenas valida código; operação pública contínua, coorte N50 real, PnL OOS, funding/liquidação e release são gates independentes.


## D449/D450 — critérios de aceite da integração pública/ PAPER (20/11/2026)

Executar no SHA exato Linux (incluindo POSIX não-root, 0700/0600), Windows-offline e Chrome; o teste D449 monta 50 instrumentos de registry fixture, 25 closes/hora por contrato e verifica disciplina temporal, força relativa BTC, veto à coorte incompleta, stale e custos, D447/AUTO2 → D448/AUTO4, reserva parcial D391, retorno J5 e recuperação de restart sem duplo FILL. D450 testa dois supervisores reais do código D386 e WS-WORK1 com sockets injetados: ACK correlacionado, pós-ACK, kline pós-append, grupo 50, ticker intrahora, parcial, ausência de uma vela, ACK ruim e opt-ins. Nenhuma CI prova procedência da Bybit, equity real, disponibilidade contínua, auto-stop nativo ou rentabilidade. Prova de host, variação de universo, observação real pública, exposição/realized loss PAPER, cálculo J3 walk-forward/intrabar/funding/liquidação e gate de release são independentes.


## D451/D452 — aceite N50 dinâmico, epoch e risco PAPER

Executar Linux nonroot e Windows com testes de paginação multi-GET e turnover público, exclusão TradFi/futuros/USDC, BTC context, conversão correta qty(base)→notional(USDT), 50 membros e opt-ins sem rede. Epoch D451 deve manter mesmo journal após mudança somente na ordem de ranking; trocar membros/filtros/fonte deve criar novo journal sem relabel, rejeitando ponteiros adulterados. Risco D452 lê estado real AUTO2/AUTO4, confere cross-journal receipt, exposures e marcas frescas, blocos por kill-switch/UNKNOWN e PnL desconhecido após FILL. Runner D450 executa REST dinâmica, dois WS D386 e kline pós-ACK e PAPER com sockets inteiramente injetados, incluindo duas horas consecutivas sem perder o journal. CI Linux/Windows/mobile no SHA final; prova pública real, legalidade de fontes, J3 custos/funding/liquidação OOS, serviço VPS/J6 são gates separados, sem ordens reais. Doc docs/J2_DYNAMIC_PUBLIC_N50_PAPER_D451_D452.md.


## D453/D454 — gates finais de integração PAPER residente e PnL hipotético

Linux não-root: sessão N50 principal sucesso, REST/WS degradado acionando fallback ticker de posições existentes, ACK e quote posterior acionando reserva D391 seguida de FILL sintético D394 em AUTO4, restart sem duplicação, lock único, status final degradação sem proteção alegada, recusa sem flags, symlink/perm/JSON float/duplicate em política. D454: event JSON legado idêntico, FILL novo com BBO no AUTO2/AUTO4, custo J3 da política imutável D448, resultado condicional positivo/negativo LONG/SHORT e preço reproduzido após reinício, UI J5 opt-in marcada `true_realized_net_pnl_available=false`. Exigir CI do SHA exato; nenhum teste de fixture demonstra captura WSS genuína, lucro, funding/stop ou liberação de ordens. A execução nonroot no host segue condicionada ao caminho de execução com privilégio do usuário cia-probe; gateway Python root não conseguiu alternar UID.


## Gate D462/D463 — aceitação do produto PAPER misto (21/11/2026)

Antes de homologar, comprovar: (1) arquivo real REST D461 de 1.200 candles com hash e checksum, já observado na VPS; (2) em sessão pública ao vivo D450, ACK de 50 `kline.60` e `tickers` e pelo menos 1 fechamento horário atual por símbolo no journal WS, com `timestamp` posterior ao fim permitido somente sob clock servidor coerente; (3) leitura D462 da série mista 24+1 e pesquisa D435 com digest combinado e sem retranscrever REST como WS; (4) no cenário negativo 49/50 candles, *nenhuma* nova abertura; (5) D463 fresh public single-instrument GET revalida mesmas regras, sem GET no callback ticker, sem usar quote anterior ao contrato, e sem novas ordens quando mudou o lote/alavancagem; (6) RiskGate AUTO2/AUTO4 continua fail-closed, especialmente funding e perda desconhecida; (7) restart e retenção owner-only sem duplicações; (8) CI Linux/Windows/browser no SHA de release e trial real sem ordens; (9) instalação systemd e atualização do painel J5 somente após gate de publicação. Confiabilidade de código e testes sintéticos **não** demonstram lucratividade nem proteção de corretora.
