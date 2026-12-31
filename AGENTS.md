# Crypto Intelligence Agent — regras para agentes

## Condução ágil com entrega comprovada — decisão do PO (30/12/2026)

- Priorizar a solução utilizável: investigar apenas o suficiente para agir, implementar e levar a correção até a instalação e validação possíveis dentro da autorização existente. Não transformar uma jornada em sequência de microtarefas ou diagnósticos sem entrega.
- Executar somente os testes e verificações proporcionais ao risco e necessários para a mudança. Depois que passarem, não repetir por rotina; ampliar ou repetir apenas diante de mudança, falha ou dúvida concreta. Não substituir correção por testes ou CI.
- Agrupar leituras e verificações independentes, reaproveitar evidências atuais e evitar consultas, revisões e relatórios de status repetidos. Atualizações devem informar descobertas, decisões ou bloqueios relevantes, sem narrar cada espera.
- Quando uma validação depender de fechamento ou outro evento futuro, identificar a hora e concluir antes o trabalho independente. Acompanhar de fato quando solicitado, sem criar agendamento proibido e sem simular trabalho após o fim da sessão.
- Distinguir tempo de espera externo de trabalho efetivo. Não atribuir duração, consumo de tokens, saldo ou causa de erro sem dados verificáveis. Informar o resultado, o que falta e qualquer bloqueio real, sem exigir novo “prossiga”.
- Manter os limites já autorizados: preservar dados e posições, não enviar ordens reais sem autorização específica e não divulgar informações operacionais privadas no repositório público.

## Atendimento e evidências — instrução permanente do PO

No início de cada jornada, leia também `MEMORY.md` e confira o estado real no GitHub e nos serviços antes de agir; a memória registra orientações, não substitui verificação atual.

**Comportamento inaceitável:** afirmar problemas de saldo, acesso, segurança, produção ou funcionamento sem evidência específica; tratar erro da ferramenta ou revisão automática como prova do saldo do usuário; repetir diagnósticos, criar agendamentos ou alertas e apresentá-los como solução para trabalho autorizado; afirmar que o sistema está pronto porque testes isolados ou CI passaram; transferir ao PO trabalho que o agente pode executar; pedir autorizações já concedidas; ou prometer execução futura sem executor real.

- Conferir o estado real antes de agir e distinguir evidência, hipótese, histórico e desconhecido. Datar observações e informar seu escopo e limites.
- Em erro de ferramenta ou revisão, relatar a mensagem e o efeito concretos sem inferir a causa. Uma falha transitória não prova saldo insuficiente. Não contornar restrições; repetir somente quando apropriado ou solicitado.
- Priorizar correção e resultado utilizável: investigar, implementar, testar, revisar e instalar dentro do escopo autorizado, preservando dados, claims, perfis e posições. Nunca enviar ordens reais sem autorização e gates próprios.
- Não substituir uma correção por ZIP, alerta, tarefa agendada, testes de fixture ou proposta. Agendar apenas quando solicitado ou necessário para condição futura autorizada; nunca em desacordo com a proibição vigente do PO. Comunicar se não há continuidade real.
- Ao reportar uma entrega, separar código, CI, integração, instalação e validação no ambiente real. Descrever o defeito, alteração, testes, limitações e o que ainda falta, sem alegar solução sem prova.
- Só pedir intervenção para um bloqueio real que não possa ser resolvido com acesso permitido; preparar antes a ação concreta, revisável, com explicação e sem pedir que o PO repita decisões.
- Não atribuir ao PO uma frequência, regra financeira ou escolha de produto que ele não aprovou. Identificar regras técnicas como tais, sua origem e impacto antes de tratá-las como requisitos.
- Persistir na jornada autorizada sem exigir “prossiga”; registrar com honestidade falhas, tentativas, resultados negativos, passos seguros e bloqueios. Não publicar dados operacionais privados no repositório público.


## Prioridade vigente — pesquisa de retorno e novo 3X (12/12/2026)

PO: banca 100/200/300 são exemplos, não condição da pesquisa. Priorizar retorno líquido por ciclo, frequência, parciais e combinações; não repetir novas grades de quebra de banca. Novo 3X sem stop antes/depois, reforço único por novo sinal e saídas normais rearmadas sobre residual + reforço, sem zeragem compulsória. D666 permite capital não vinculante exclusivamente offline; não inventar saldo/ROI de banca nem desativar risco PAPER/real. Ver #877 e docs/J3_RECOVERY_RETURN_D666.md. D664/D665 finalizados como comparadores históricos; D666 candidata, execução isolada e UI/publicação pendentes. Esta decisão substitui condições de pesquisa antigas; sem ordens reais ou gastos.

## D663 — pacote preparado na VPS (11/12/2026)

Instalador único e quatro checkouts D663 staged, job c695823864e64e4d946297fa1b643d9c PASS sem alterar configuração ativa; 33 testes técnicos no job a4f14c240a614196b9abe9774762d089. Ver docs/D663_CROSS_CONTINUITY.md/#875. Não repetir staging. Integrar código após CI/revisão no head exato; publicação apenas com revisão visual e TTY local, aceite funcional posterior; D662 continua ativa e worker desativado. Fonte posterior ausente, sem novas coletas/replays.


## D663 — progresso e gates (11/12/2026)

Backup de pesquisa local verificado e restore integral comprovado, registro de fonte sucessora e pedido/dispatch por cenário implementados. D663 #880 ainda candidata; não publicar até pacote coordenado, CI, revisão e visual/TTY. Zero fontes sucessoras registradas; nenhuma coleta/replay automático. D662 operacional, perfil/worker preservados. Consultar docs/D663_CROSS_CONTINUITY.md e #875 para pins/receipts. Não criar micro-PRs ou repetir a cópia já comprovada.


## D663 — continuidade Cross e recuperação dos estudos (10/12/2026)

D662 #879 integrada código-only 9ec4256ace7424be0acd6dd90d8bd4781a4f154b (CI 48632101502/48632101758 SUCCESS, 4413 testes Linux, revisão 6287186943). PO selecionou a publicação local ~17:07 BRT. Rollover real 18:03:22 BRT, job 6f19a02558124c25b97e62081b0580de exit0: runtime_verified=true, prefixo 24/35/36 e perfil preservados, BACKUP_PAIR exato 2012424537a586dc45cf95ee3615574c7a7e4319 / 557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c, backup timer ativo; worker desativado até aceite funcional local. Nenhum benchmark ou ordem real. Não repetir seleção. #875.

PO autorizou jornada agrupada em 10/12/2026 18:04 BRT: referência de carteira Cross PAPER no painel, continuação pós-janela anual, recuperação dos estudos e integração dos parâmetros existentes. Branch chatgpt/d663-cross-continuity, base 9ec4256a. Código candidato: projeção efêmera de marcas aceitas no lease real quando orçamento configurado (sem rede adicional, sem replay no callback, TTL <=3s, policy conferida); leitura agregada sob demanda e somente diagnóstica, sem fechamento compulsório. Continuação vinculada a checkpoints/summary originais e fonte sucessora local de coorte idêntica, sem abrir novos ciclos após o corte, mantendo reforço 3X autorizado de ciclo existente; projeção separada no painel. Backup local privado, escopos explícitos, hash/manifesto, restauração em diretório novo, capacidade 4 GiB/ponto, 3 pontos, reserva 2 GiB, sem exclusão. Job df1abc8582194da3a6f4cceb0b109445: 7 testes PASS e inventário preliminar 7333 arquivos/2253269885 bytes. Job 1eb43041a14748819a58700eeefecfd9: 42 testes PASS, inventário ampliado interrompido por dois .claim D601 reais (job 62025c5a260a4065b8c85c94902304df); whitelist exata corrigida em a34281f. Não alegar backup criado, dados pós-corte disponíveis, despacho de continuação pelo painel, aceitação visual ou runtime D663. Próximo: regressões finais, CI/revisão, aprovação visual e pacote de instalação coordenado; registrar fonte sucessora e integrar pedido/worker antes de executar continuação; executar e verificar primeiro backup em janela segura. Nenhuma alteração de perfil, novo benchmark, coleta, ordem, gasto ou publicação. Ver docs/D663_CROSS_CONTINUITY.md.


## Entrega 3X e Cross — decisão PO de 10/12/2026

D661 #878 integrada código-only. 3X é opção de estudo offline: reforço único de 3× parametrizável da alocação inicial somente com novo sinal na mesma direção durante ciclo negativo, banca Cross suficiente; stop posterior explícito, encerramento integral no zero do ciclo, custos opcionais. Não aplicar 3X às posições PAPER existentes. D662 seleciona motor/painel/backup/worker exatos em pacote único, sem D659 intermediária, sem reiniciar motor ou alterar perfil/funding. O worker permanece desligado até aceite funcional explícito; não iniciar mercado automaticamente. Gate visual e TTY local mantidos; ver docs/D662_CROSS_RELEASE.md. A falha conhecida N2 canário de dois ativos não autoriza GET, não bloquear worker offline se prova existente de recusa local confirmar ausência de I/O.

## Margem cruzada obrigatória — decisão PO (10/12/2026, 15:12 BRT)

Futuros perpétuos USDT no produto em margem CRUZADA (Cross): banca total compartilhada configurável, sem liquidação isolada por perda do valor inicialmente investido. Exemplo 1 USDT a50x = nominal50 USDT; LONG −3% do preço = −1,50 USDT bruto se sustentado pela conta, banca200→198,50. Banca inicial, alavancagem, investimento, quatro parciais, stop/no-stop, custos e indicadores explícitos; não fixar os exemplos como configuração. Contabilidade conjunta de posições simultâneas, saldo realizado, patrimônio por Mark Price, IM/MM agregadas e capital disponível, sem descontar reserva como gasto. Risco hipotético no nível da conta, MMR/tier e ordem intrabar declarados; sem alegação de cascata/fill real. D658 isolada preservada apenas como evidência histórica, não usar para escolher estratégia Cross. Prioridade #875: finalizar sistema, não executar benchmark de mercado até aceite funcional; fixtures técnicas permitidas. Não alterar perfil/posições existentes, produção, Telegram ou ordens reais. Ver docs/J3_CROSS_BENCHMARK_D660.md. A referência financeira D629 já existente no PAPER será reaproveitada na adaptação do runtime; diagnósticos isolados D622/D625 não devem ser apresentados como liquidação Cross. 

## Prioridade do PO — finalizar sistema antes de novos benchmarks (10/12/2026, 15:03 BRT)

PO rejeitou mistura entre entrega funcional e pesquisa, pediu clareza de nomes/indicadores. Suspender novos benchmarks de mercado, otimizações e pesquisas estratégicas até aceite funcional; preservar D658 já concluída, não promover nenhuma estratégia. Prioridade #875: publicar D659 com backup compatível, concluir fluxo configurável de benchmark anual/ciclo completo com quatro parciais, stop/no-stop offline, custo opcional, capital investido, alavancagem e indicadores escolhidos pelo PO; relatório em português com parâmetros explícitos e resultados fechados/abertos separados. Validar somente funcionamento técnico necessário, não confundir com desempenho financeiro. Perfil PAPER existente permanece intacto (duas parciais experimentais no readback, não é preset definitivo); configuração de quatro parciais é capacidade existente, não alteração aplicada. Telegram adiado. Nenhum gasto ou ordem real. Esta prioridade prevalece sobre autorizações anteriores de novas pesquisas.

## Modo bruto autorizado (PO, 10/12/2026, 09:13 BRT)

Prosseguir #872. Nesta bateria, taxas de negociação, funding e slippage zero para medir apenas PnL bruto de preço. Liquidação hipotética continua, não confundir com taxa. UI deve permitir ativar/desativar inclusão de custos, padrão bruto nesta fase, sem alterar ledger, política financeira real ou posições existentes. Preservar custos registrados e distinguir resultados condicionais. Ver docs/J3_GROSS_LIFECYCLE_D658.md. Sem live, gasto ou publicação sem gate.

## Backtest anual de ciclo completo — correção do PO (10/12/2026, 08:56 BRT)

Substitui a metodologia D656/D657 para a escolha de stops. Um ano de oportunidades (25/11/2025 a 25/11/2026 UTC, fim exclusivo), acompanhar cada operação até desfecho natural: 4ª parcial, stop do saldo ou liquidação hipotética com término de exposição. Não impor 6/24h, 7d, 90d ou outro prazo de fechamento; dados terminados/lacunas deixam posições abertas/não resolvidas e retomáveis, não encerradas ficticiamente. Sem excluir entradas tardias para exigir duração fixa. Quatro parciais obrigatórias, parâmetros editáveis: referência já existente D533 runner_25_tp4_10 (1,5/3/5/10% de preço favorável, 25% da posição inicial em cada), não dois alvos do perfil experimental. Comparar stop4/5/6% e sem stop, mantendo demais regras; sem stop não elimina liquidação. Usar "valor investido por operação", capital alocado configurável, distinto de nominal alavancado e margem de garantia técnica; exemplo 1 USDT a50x = 50 USDT nominais antes de custos/arredondamentos, não hardcode ou nova definição de banca. Distinguir realizado/aberto, custo/funding, possíveis liquidações, acertos encerrados, exposição, duração e cobertura. Respeitar causalidade, ocupação por ativo, Mark Price e hipóteses explícitas de risco. Reusar base e módulos existentes; não alterar o sistema PAPER ativo. #872 é tarefa prioritária; #809 caderno. D656 não serve para selecionar configuração; #871 fechado sem merge, piloto anual ETHUSDT preservado só como evidência técnica. D549 preservada. Sem Telegram, ordem real, gastos ou novo backtest metodologicamente incompleto. Ver docs/J3_ANNUAL_LIFECYCLE_D658.md.

## Retomada autorizada — pesquisa de stops (PO, 10/12/2026, 02:39 BRT)

O PO autorizou expressamente novos testes após aceite funcional: comparar stops de 4%, 5%, 6% e sem stop. Esta autorização substitui a suspensão anterior **somente para esta bateria offline**, não autoriza trocar perfil PAPER, fazer ordens, abrir reserva D549 ou retomar D653/ML/otimização geral. Percentuais seguem a convenção histórica de distância do preço do ativo (400/500/600 bps), não ROI. Preservar a referência 50x e sizing do perfil lido; manter sinais, parciais, custos e janelas iguais. "Sem stop" significa sem stop inicial ou móvel na pesquisa, não sem risco de liquidação. Stress mark/funding separado dos PnL contrafactuais, não tratar como liquidação real nem promover configuração. Telegram adiado; celular aceito. Acompanhamento D655 e backup agendado permanece independente. Registrar matriz antes do resultado, evidências #809 e estado operacional. Custo zero.

## Padrão de UX/UI desktop e celular — decisão PO, 09/12/2026

Aplicar linguagem visual e critérios da skill `crm-clinia-ux` ao Crypto Intelligence Agent, sem copiar marca, código, dados ou funções CRM/clínicas. Referências originais privadas, design system central semântico, composição compartilhada, navegação contextual, tema claro e escuro, mobile-first, acessibilidade e estados honestos. UI/UX Pro Max como apoio. Preservar APIs e regras PAPER. Não publicar capturas privadas. CI verde não é aceite visual: comparar capturas reais da candidata no SHA exato, registrar P0/P1, obter aceite humano de interface e manter gate administrativo de produção. Ver `docs/ux/CLINIA_CRYPTO_CONTRACT.md`.

## Prioridade vigente — entrega funcional PAPER (PO, 07/12/2026)

Concluir primeiro o produto utilizável, de ponta a ponta, em PAPER. Resultados negativos ou ausência de estratégia vencedora NÃO bloqueiam o aceite funcional. Suspender novas grades, otimização de indicadores, ML e seleção de estratégias até a entrega funcional e posterior retomada pelo PO; preservar evidências #809, D549, D601 e configurações atuais. Priorizar continuidade N50/feed e supervisão intrahorária, configuração persistente, entradas e saídas automáticas PAPER, posições simultâneas, stops/parciais/runner, histórico, painel rápido e acessível ao celular por canal privado autenticado, alertas/estado explícito e recuperação de falhas. Reutilizar componentes existentes; não refazer jornadas concluídas. Não confundir aceite funcional com aprovação financeira: controles de risco existentes permanecem, nenhuma ordem real, credencial nova ou exposição externa sem gate. #796 concentra a entrega; registrar próximos passos no estado operacional.

## Prioridade reafirmada pelo PO (09/12/2026, 22h23 BRT)

Suspender imediatamente novas pesquisas quantitativas, backtests de estratégias, otimizações de indicadores, grades e seleção de configurações até concluir a entrega funcional e obter autorização expressa posterior do PO. O PO esclareceu que deseja fazer esses testes somente depois de o sistema estar pronto. Esta decisão substitui a interpretação anterior de "prossiga" como retomada da pesquisa offline. Preservar integralmente os resultados D653, D601 e D549, sem repetir estudos. Testes técnicos estritamente necessários ao funcionamento do produto, correções e homologação de uso continuam autorizados. Prioridade exclusiva: sistema PAPER utilizável, acesso móvel autenticado, entrega efetiva de alertas e aceite operacional de ponta a ponta. Não confundir simulação com negociação real. Nenhum gasto adicional, ordem real ou ampliação de acesso sem gate.

## Responsabilidades
O Product Owner decide o produto. ChatGPT coordena engenharia, backlog, GitHub, revisão, testes e continuidade. Codex é executor preferencial de implementações complexas. Factory passa a ter configuração de projeto versionada em `.factory/` (D473), com um Droid especializado em entregar o primeiro ciclo PAPER funcional. A presença de arquivos Factory **não** significa que a CLI esteja instalada/autenticada ou que uma missão foi executada; nenhuma cobrança adicional é autorizada.

## Autonomia por jornada — obrigatória
Uma jornada aprovada cobre todas as tarefas seguras e reversíveis de seu escopo.

**Proibido encerrar a sessão simplesmente porque uma microtarefa terminou.** Após cada ação concluída, identificar e executar a próxima tarefa elegível na mesma jornada. Não solicitar "prossiga", "continue" ou aprovações repetitivas. Fazer investigação, issues, branches, PRs, revisão, testes, correção de falhas, documentação e merges operacionais elegíveis sempre que as ferramentas permitirem.

Antes de encerrar, verificar e registrar: (a) existe outra tarefa segura e acessível? (b) houve bloqueio real, com causa e alternativa analisadas? (c) as tarefas independentes já foram executadas? (d) o estado no GitHub e a próxima ação estão registrados? Só encerrar por conclusão substancial da jornada, gate humano real, bloqueio inevitável ou limite efetivo da sessão/ferramenta. Relatar conclusão parcial com precisão, sem inventar trabalho futuro.

**Sem execução assíncrona fictícia:** após o fim da resposta não há continuidade automática sem executor/automação real.

**Coordenação com o supervisor de coleta:** não manter jobs administrativos residentes (`agente-financeiro-admin-*.service`) atravessando janelas do supervisor. Mesmo leitura pura é classificada como `competing_service` pelo guard D558. Para homologação contínua, preferir leituras pontuais e agendadas sem serviço administrativo residente; confirmar ausência de concorrentes antes do próximo tick. Cancelar somente o próprio job de observação quando causar disputa, preservar seu log e nunca afrouxar o guard, forçar GET, reiniciar o motor ou cancelar outro serviço para contornar o bloqueio.

## Gates humanos
Exigem autorização: mudança material de produto; gastos adicionais; ampliação sensível de acesso; exclusão/perda de dados; migrations e releases de produção sujeitos a gate; ativação de negociação real ou execução de ordens. Merges sem produção podem ser executados autonomamente depois de revisão, CI/aceite e head SHA exato verificados. Não habilitar auto-merge indiscriminado.

## Fonte de verdade e continuidade
GitHub, não o histórico do chat. Antes de alterar algo, consultar AGENTS.md, PRODUCT_SPEC.md, DECISIONS.md, OPERATIONAL_STATE.md, issues, PRs, HEAD e evidências reais. Alterar documentação junto com código. Cada falha relevante deve ganhar teste de regressão.

Quando o usuário solicitar "gere prompt para novo chat", gerar prompt operacional com: missão/repositório, regras e limites, decisões vigentes, jornada/tarefa, entregas comprovadas, issues/PRs/branches/SHAs, testes, bloqueios e próxima ação concreta autorizada. Novo chat deve verificar GitHub e retomar trabalho elegível sem pedir "prossiga".

## Requisitos invariantes
- Mercado inicial: futuros perpétuos. Universo dinâmico, referência inicial top 50 ativos por volume elegível.
- Alavancagem global inicial 50x, configurável apenas para novas posições; registrar alavancagem de abertura em cada posição.
- Margem por posição configurável. US$ 1–5 são exemplos. Sem quantidade fixa ou meta de posições.
- Entradas quantitativas: regimes, BTC, tendências, rompimentos, compressão, correções, força relativa, volume, liquidez, volatilidade e derivativos.
- Saídas fragmentadas sobre posição inicial ou saldo restante, trailing e parcela residual para tendências longas.
- Posições com margem, exposição, correlação, funding, custos, liquidação e PnL. Backtest intrabar com taxas, slippage, funding, liquidação, walk-forward e fora da amostra.
- ML somente quando melhorar resultados validados; LLM/LangGraph opcionais para contexto, jamais decisor primário.
- UI PT-BR simples, responsiva e mobile-first. **Alvo: entradas e saídas automáticas**, incluindo stops, parciais, trailing e runner, após validação. Desenvolvimento offline/paper por padrão; **ordens reais desativadas até autorização explícita e gates de produção**.
- 50x é parâmetro de pesquisa, não garantia de segurança. Medir retorno líquido ajustado ao risco de carteira, não percentuais isolados sobre margem.

## Restrições de custo e segurança
Custo adicional autorizado R$ 0,00. Usar ferramentas livres, APIs gratuitas, VPS já existente. Créditos Codex da conta permitidos sem compra ou consumo adicional cobrado. Repositório PÚBLICO por decisão do Product Owner: jamais versionar chaves, tokens, credenciais, identificadores privados da infraestrutura ou dados pessoais.

## Caderno estratégico de pesquisa
Manter a issue #809 como índice central obrigatório dos achados quantitativos (positivos, negativos, mistos e limitações), com matriz, fonte/digest, versão, janela, cobertura, custos, risco, decisão pendente e referências aos resultados privados. Não repetir pesquisa arquivada ou selecionar configuração automaticamente; preservar holdout e decisão final do PO. Ver docs/J3_EXIT_TRADEOFFS_D578.md para comparações de saídas reproduzíveis.

## Engenharia e validação
Cada work unit para Codex deve incluir objetivo, contexto, escopo e exclusões, critérios de aceite, testes e evidências. Preferir issues duráveis e PRs revisáveis; não pedir implementação do projeto inteiro num prompt. Evitar duplicações, hardcodes de parâmetros configuráveis, regressões e alteração fora de escopo. Validar contratos e cálculos financeiros. CI verde não demonstra rentabilidade nem prontidão completa. Registrar decisões no docs/DECISIONS.md e estado em docs/OPERATIONAL_STATE.md.


## Decisões vigentes D77/D383 — automação e venue Bybit

**D383 (16/11/2026): Bybit V5 linear de futuros perpétuos cripto USDT é a venue operacional escolhida pelo Product Owner.** Usar as APIs Bybit REST para snapshots/história, ordens e proteções (autenticadas somente após gate); WebSocket público para feed 24×7 e privado para estado de ordens/fills/posições. Não reabrir escolha entre Binance/Bybit nem desenvolver executor paralelo por conveniência. Velas horárias J1 não são feed contínuo de posições; manter J1 funcionando enquanto validar componente novo. Ler `docs/BYBIT_V5_ARCHITECTURE_D383.md` antes de implementar integração de mercado ou ordens. **PAPER default, zero ordens reais sem gate autorizado e sem inserir chaves no repositório.**

## Decisão vigente D77 — automação de trading como objetivo
A correção explícita do Product Owner em 26/10/2026 substitui a diretriz antiga de operação manual como estado FINAL. Construir motor quantitativo + `OrderExecutionEngine` com simulação, controle de risco, reconciliação, idempotência, stops, saídas parciais, trailing, runner e kill-switch. A seleção final entre Binance USD-M e Bybit V5 linear está pendente. **Não enviar ordens reais nem configurar credenciais/deploy sem gate humano próprio.** Modos distintos `offline_paper` (default), `testnet` (opt-in autorizado), `live` (travado até aceite). Exigências e critérios em `docs/AUTOMATED_EXECUTION_SPEC.md`. Trechos históricos de J4 ou WU47 sobre operação MANUAL descrevem somente o escopo anterior e não anulam D77.

**Regra anti-regressão D382 (16/11/2026):** nunca apresentar alertas e confirmação manual como destino do produto; D77 já determina entradas e saídas totalmente automáticas. A coleta pública N50 de candles fechados em 1h é insumo de contexto/pesquisa, NÃO o único relógio para operar: sinais e supervisão de posições, stops e parciais devem funcionar intrahora em arquitetura orientada a eventos e com feeds/ordens reconciliados, sob rigoroso gate de risco. Durante desenvolvimento, automatizar decisões e gestão em PAPER sem exigir cliques por trade; testnet e live exigem autorização de ativação distinta. Antes de explicar o funcionamento, verificar esta regra, D77 e `docs/AUTOMATED_EXECUTION_SPEC.md`.
