# Estado operacional — D667 publicada; D666 e D669 importadas e verificadas no painel

## 30/12/2026 UTC — primeiro fechamento N50 confirmado

O ciclo encerrado às 04:00 UTC coletou e gravou 50 fechamentos confirmados de 50 contratos, sem faltas ou ordens reais; o processo terminou com sucesso. O timer N50 e o timer de rotação permanecem ativos; o fallback REST permanece disponível em caso de falha. Essa evidência comprova uma hora local, não 24 horas contínuas, autenticação da fonte ou elegibilidade para sinais.


## 30/12/2026 UTC — recuperação N50 selecionada; primeiro fechamento pendente

PR #903 integrada: o ranking público foi capturado (349 consultas), a claim anterior preservada e o novo leitor N50 validado e selecionado, sem ordens reais. O primeiro início encontrou o serviço REST antigo parado, mas ainda marcado pelo systemd como falho; o guard bloqueou o início WS e o fallback voltou. A marca de falha foi limpa após confirmar que não havia processo ativo; o mesmo guard passou, e os temporizadores N50 existentes foram reabilitados com fallback configurado. Nenhum fechamento pelo novo leitor foi comprovado ainda: observar o próximo fechamento natural e somente então medir a cobertura; 24 horas de continuidade não estão comprovadas. O PAPER permanece ativo; o ciclo mais recente observado recebeu 50 fechamentos e registrou uma posição simulada, com zero ocorrências de falta de cobertura de marcas no contador, mas isso não comprova todos os cenários de saída. Sem novas ordens reais ou agendamento.

## 30/12/2026 UTC — motor PAPER ativo; evidência adicional N50

O processo PAPER ativo foi lido pelo proprietário em `/opt/cia-paper-product/d675-paper-mark-repo`, commit `d8c6e01fcdee8351e4951b5a313730f2322fe793`; a VPS reiniciou e carregou a seleção sem nova intervenção. O último ciclo observado recebeu 50 fechamentos, armou uma entrada pendente e registrou zero recusas `paper_entry_fill_risk_unavailable` e zero ordens reais; não houve posição nova nesse ciclo, portanto não comprova a recuperação de marcas em todas as circunstâncias ou o ciclo de saída. Uma posição anterior recebeu cotações em ciclo posterior à inicialização. Não confundir com homologação completa.

A VPS reiniciou em 30/12 depois da claim N50 de 21/12. Como cia-probe, readquirido o bloqueio da rotação e confirmados o ponteiro e a claim originais, sem GET, alterações ou ordens. Isso fornece limite superior para atividade anterior, não prova sua causa. A implementação de bloqueio está no checkout staged e nos testes, mas falta o orquestrador de captura e seleção/rollback; N50 permanece não recuperada. Sem novo agendamento.


## 30/12/2026 UTC — PAPER selecionado, ainda não ativo

PR #902 integrada em `3d60880113f2500d60d8a8cc4acc3178ff9e2f89`, com CI aprovada. Motor `d8c6e01fcdee8351e4951b5a313730f2322fe793` e backup `57f0650729a396b8e2fb9f996a215f09963323eb` preparados e testados como owner; seleção coordenada `PAPER_SELECTION=PASS`, sem reinício e sem ordens reais. Recibo `selected_pending_rollover`: a unit aponta para a nova versão, mas o processo antigo permanece ativo. A revisão automática recusou o reinício imediato pelo intervalo sem acompanhamento das posições PAPER; não contornar. Validar PID, código carregado e nova sessão antes de declarar a correção funcional.

N50: prova por bloqueio readquirido preparada e testada offline; falta orquestração, seleção do leitor e recuperação real. Claim original preservada; sem novas ordens ou coleta nesta etapa.


Atualização: 15/12/2026. Repositório `leandrosilveiradepaula/crypto-intelligence-agent`. Jornada J3/J5; execução/integração #877, achados #809. PR #885 concluiu D669; PR #886 integrou o importador D671 em `cd792004cfb57d2b429664fefa0cf38a6e800135`, árvore `2a19403b92db3a0d729a450243c46c80481ef9c9`. CI pós-merge 49606485524 e browser 49606485558 foram confirmadas completed/success na retomada anterior. O novo registro documental não altera código, workflow ou runtime; seu SHA e validação devem ser conferidos no GitHub, sem herdar CI de outro commit.

O estado anterior está preservado byte a byte em [OPERATIONAL_STATE_PRE_D667_PUBLICATION_20261215.md](OPERATIONAL_STATE_PRE_D667_PUBLICATION_20261215.md), blob `a696a2579351ece6f2c3b0a214742bc46387a7d6`. Históricos, resultados negativos e divergências anteriores permanecem intactos. Evidências completas desta entrega: [D667_D671_PUBLICATION_IMPORT_20261215.md](D667_D671_PUBLICATION_IMPORT_20261215.md).

## Marcos e limites preservados

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026; não significa produto ou estratégia financeira aprovados. Há **Implementação offline/paper**: código integrado, validação técnica, publicação, aceite visual/funcional e aprovação financeira são estados distintos.

O contrato preserva o **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. Isso não ativa negociação: **nenhuma ordem real até gate live** e autorização humana explícita. Pesquisa ou importação offline não autorizam chaves, ampliação de acesso, mudança PAPER ou escolha automática de estratégia.

## Entrega efetivamente operacional

**Publicação local D667 concluída pelo PO e corroborada; quatro arquivos de estudo importados, com 24 cenários consultáveis pela API do painel instalado.** Catálogo anterior: 8 configurações / 84 cenários. Catálogo final: **12 configurações / 108 cenários**. Os oito estados anteriores permaneceram idênticos por digest; os resumos novos mantêm suas identidades originais. Não repetir a publicação nem refazer backtests D666/D669.

| Estudo | Modalidade | ID do catálogo | Cenários |
|---|---|---|---:|
| D666 com reforço 3X | Bruto | d660-3ff78426c6235de3d84206aa0a4e10dd | 6 |
| D666 com reforço 3X | Líquido | d660-0d94d191f7f2fb37d58a44265d1e8ef7 | 6 |
| D669 sem reforço | Bruto | d660-7f11dc728f7b952d1546e656f785bbdc | 6 |
| D669 sem reforço | Líquido | d660-55b3ca581a4b1574833dec5cdd5431c5 | 6 |

São registros históricos importados, não novas execuções ou operações reais. Cada família tem duas hipóteses intrabar sobre a mesma amostra; não somá-las como amostras independentes. Os resultados continuam nos relatórios [D666](J3_D666_RESULTS_20261214.md), [D669 completo](J3_D669_COMPARISON_RESULTS_20261215.md) e [D669 líquido](J3_D669_NET_RESULTS_20261215.md). Squeeze D669 líquido +87,882491267392 USDT no corte ainda contém 31 abertas; não houve seleção financeira, saldo de banca inventado ou fechamento artificial.

## Publicação e integridade comprovadas

PO retornou D667_SELECTION=PASS, PAPER_MOTOR=PRESERVED, MARKET_WORK_REQUESTED=NO e ORDERS_SENT=NO após executar o instalador pinado em TTY real. Job independente `753922828c4e4ae5b963232f01c7aa4f`, completed/exit0, confirmou o recibo **541abe1ad9962b250acbe96a2538126269942fda73b08698afde40d8fe58a522**, intenção `9bb0807bb710db7ce2247962b40f3b86daaa9749c3d1da7485252a6e3b1a31fb` e aceite `4dc327bce75a86567cb2ea94000cf16f16796ba12519672965e05e88081e5c05`, além dos contratos carregados e verificadores originais de HTTP/financeiro/controle. Registro inicial #877 comentário7745858768.

Pins efetivos: painel `50d6e0166aebc632c1487b68318b8e1e579c27d6`, executor offline `79b7aa90770fa54523db95d93a7fdd84a10cf3e8`, backup `4f62c4da3176b3d90defcfd8f3b14bedf30e06aa`. Motor preservado `d25541494c0102064bb119f3be7a71fb2043c454`, runtime_verified=true, state_file_unchanged=true. Perfil `7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e` e prefixo de funding 44/56/59 preservados. Compatibilidade/timer de backup confirmados, não novo ponto de recuperação criado.

Importação `c5d54c05cf4445d09eecfb574f711e57`, completed/exit0/output_truncated=false: CLI D668/D671 original, blob `f91eeda42af3657ff419abbf4569403bdca58ce0`, owner não root e loader congelado limpo `8c3ad959e468cd1538c844aecb9c0a96f5059645`. Passou pelos gates reais de painel/runtime/consentimento, guardas de coleta e locks; não chamou helper diretamente para contornar a CLI. Duas baterias por estudo verificadas antes da cópia. 1.516 arquivos / 1.561.866.004 bytes de conteúdo copiados, excluindo novos envelopes cadastrais. Restavam 4.568.469.504 bytes livres na consulta terminal, mantendo a reserva de 2 GiB. Nenhum run-request/dispatch nos quatro destinos; originals, perfil e runtime preservados. Recibos por modalidade constam no relatório desta entrega.

Verificação HTTP independente `f1282da370b342719bc31801b13dee24`, completed/exit0: listagem real igual à local, quatro relatórios com 6/6, 24 hashes de summary e valores financeiros/encerradas/abertas iguais aos originais. Host externo recusado com 403. Recibo privado **e3ad4961634d0817286a184a5fc56be5e25ce2febf0c4e26f30cc9938ba98b41**, schema d671-catalogue-http-readback-v1, publicado/reaberto no checkout técnico D671. Saída longa truncada no transporte; não confundir com falha do job. A prova é do servidor e dos endpoints reais, não sessão autenticada do PO ou novo aceite visual no dispositivo.

## Preservação e próxima ação

Retenções originais continuam na mesma VPS. D669: 12 snapshots / 7.487.820 bytes / 4.016 registros entre hipóteses alternativas; recibos bruto `c14ccde5f0c6ea29408ff7da3e19dedce0d0b92a28a4d701715335a7c533c2f6` e líquido `08e737c5c9f603d60611092952c938a2ece75d033e51cbc0a69b576bb79bab20`, prova de custos `4f5f527022a569cd6096279236ad94fca0d141e212470a0d843d1dda514deb54`. D666: recibo `8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6`. Importação não é backup externo ou proteção integral adicional.

**A tarefa de publicar e disponibilizar estes estudos está concluída.** Uso: atualizar a página pelo acesso privado existente, abrir Pesquisa → Benchmark anual · retorno das estratégias → Consultar configurações e resultados → Configurações salvas. Os sufixos visíveis são 0a4e10dd (3X bruto), 5d1e8ef7 (3X líquido), f785bbdc (sem reforço bruto), dd5431c5 (sem reforço líquido). Não solicitar nova execução para ler os resultados completos. Se a tela divergir, conferir os IDs e endpoints antes de qualquer alteração; não reinstalar por inferência.

Continuam separadas: verificação no dispositivo do PO; fonte sucessora genuína para acompanhar posições de pesquisa após o corte; Telegram adiado e diagnóstico operacional da coleta. O alerta REST horário failed/65 anterior e as divergências históricas permanecem registrados, sem declarar saúde global ou falha da base por inferência. Não abrir D549, adquirir novos dados, promover estratégia ou retomar outra grade implicitamente.

Sem gasto adicional ou ordem real. A única publicação foi a execução local autorizada do PO; o coordenador verificou e importou pelo canal permitido, sem mudar perfil, serviços, timers ou acesso. Nenhum replay/aquisição/automação foi iniciado nesta entrega. Jobs de confirmação, importação e leitura HTTP citados terminaram; nenhuma continuidade futura é prometida sem executor real. #877 permanece aberta pelas pendências mais amplas, não por cenários faltantes destas matrizes.


## 16/12/2026 UTC — diagnóstico J1, teste reversível e rollback confirmado

Escopo autorizado pelo PO: corrigir coleta sem alterar PAPER, perfil, ordens ou históricos D666/D669. Detalhes em [J1_COLLECTOR_INCIDENT_20261216.md](J1_COLLECTOR_INCIDENT_20261216.md) e #788/#796. A coleta REST M1 de 2 ativos continuava com `catchup_exceeds_48h_owner_review`, zero GET/candle e failed/65; o WS N50 havia sofrido failback para REST após `ws_owner_window_epoch_unavailable` e rotação `n50_ws_rotation_already_attempted_no_get`. **N50 não está recuperado.**

Durante o isolamento foi executado `systemctl disable --now cia-j1-rest-hourly.timer` (exit0, SHA auditado `d1baf516ae2b6a0cd3b9383ad9bf6af2e5dbffc1b68f7a73d6e8e49802d9b31c`). A revisão do recuperador pinado D594 revelou dependência de `N2.timer active/enabled` antes de nova recuperação WS. **Rollback imediatamente executado:** `systemctl enable --now cia-j1-rest-hourly.timer` (exit0, SHA auditado `519da9c6d8482e2b1010fc6f8399ad4f8c5a32b588927ab6843700558d9b2629`). Readback final: `cia-j1-rest-hourly.timer active/enabled`, próxima HH:02; serviço REST ainda `failed/65` (evidência não apagada), WS/rotação `inactive/disabled`, witness D323 novamente `n2_failback_observed`. Nenhuma alteração durável de timers ficou. Não apresentar a desativação temporária como correção concluída.

Painel D667 e motor PAPER D663 permaneceram `active/running`; o motor completou warmups D644 locais de 50 ativos em alguns ciclos, mas também `held_only_fallbacks`, sem prova de 24h N50. REST legacy M1 não é fonte direta do PAPER. Recuperação WS exige inspeção owner de ponteiro/claims privados e terminais reais, progresso comprovado do provedor, pacote pinado com root/TTY e confirmação de novos closes 50/50 sustentados. O canal atual não lê a pasta owner (PermissionError) e `runuser` falha ao definir grupos; não contornar essas restrições. Programas E02/D594 antigos estão pinados a eventos de 02–03/12, não reutilizar sem nova revisão. Nenhuma ordem, acesso ampliado, perfil, coleta forçada, replay, política de risco, dado histórico ou gasto alterado.


## 16/12/2026 — D673: recuperação N50, candidato de código sem publicação

A inspeção owner local enviada pelo PO comprovou ponteiro expirado `c33ae1f9d346064e49d3f1970e890f35f4ce7d64f2134bd40effcd25e1b6aaf6` e claim original `e70b773df6ab62c5bc960e8713abbcfd60550fb16ec4cb88cd81dad0dd827d0c`, com ausência de claims revisadas. Journald confirmou a tentativa original 09/12 21:01:24 UTC (`rank_abstain_no_retry`, 4 GETs, sem nova época, terminal failed/65). O motor PAPER D644 confirmou um GET REST posterior em 16/12 02:00:33 UTC, sem validar o ranking N50. Causa específica do ranking não identificada; o velho ponteiro permanece inadequado para reuso.

Novo candidato `deploy/vps/recover_j1_n50_d673_once.py` recupera somente com revisão de prova original, lock D558, SHA exato de D594 e runtime D605, um evento HH:01:20, root/TTY, isolamento/rollback do fallback N2 e cutover somente após nova época owner validada. **Código e testes não implicam publicação ou ativação**, não repetir D666/D669. Documentação: [J1_D673_N50_REVIEWED_RECOVERY.md](J1_D673_N50_REVIEWED_RECOVERY.md); #788, #796. Até execução administrativa revisada e fechamentos reais 50/50 por horário, WS/rotação seguem desabilitados, REST N2 fallback habilitado; motor PAPER/painel D667 ativos. Nenhuma ordem real ou custo adicional.


## 16/12/2026 — D674: pin D594 corrigido, instalação D673 ainda bloqueada

O PO executou `arm` no terminal root/TTY com o binário D673 aprovado (Git blob `12871f95704ae4749bcae14b0df88995285416b3`); resultado `not_confirmed: repo_component_changed`. Investigação read-only comprovou D594 checkout HEAD `47387b17fed372d58c3055a11e6a872f266e56cb` limpo e componente íntegro Git blob `ab54df1d55c5eb9a9597326d8b1cd59df70c3793` (40 caracteres). O script D673 armazenava por erro de transcrição `ab54df1d55c5eb9a9597326d8b1cd59d70c3793` (39 caracteres). Marcador D673 ausente, REST N2 active/enabled, WS/rotação inactive/disabled, PAPER e painel active, ordens reais zero. Correção D674 no mesmo arquivo + dois testes de regressão: verificação de SHA Git completo antes de shell e valor exato; runbook atualizado. **Nenhum job foi armado, nenhuma tentativa de ranking consumida e nenhum deploy de código foi feito pelo conector**. Só substituir o executável instalado mediante gate root/TTY que confira blob antigo e novo exatos, sem repetir instalar com `test ! -e`; depois armar uma única tentativa. Verificar resultado antes de declarar coleta N50 restaurada. Issues #788/#796.


## 16/12/2026 — D675: guard D558 revisado (somente código)

Após D674 instalado, `_owner_probe` executado em root/TTY pelo PO retornou `market_collection_guard_closed`, exit65. Os checks somente leitura confirmaram D674 executável Git blob `e49fa59a9dfee8fd85d11ee5766ee10a2f0107f5`, marker e transient D673 ausentes; fallback N2 REST active/enabled, timers WS/rotação disabled, PAPER/painel D667 active. Causa exata do estado D558 interno ainda não comprovada. Revisão de código identificou divergência: D673 verificava `rest_allowed` no estado bruto, enquanto o recuperador pinado D594 valida primeiro a revisão imutável D592 com `read_review/effective_state`. D675 harmoniza essa verificação sem modificar política D558, liberar provider cooldown, apagar registro ou bypassar o lock. Expõe só categoria sanitizada do retorno owner 65, mantendo fail-closed, e adiciona testes. **CI e root/TTY de execução distintos do merge**. Antes de novo arm, confirmar estado efetivo e todos os gates. #788, #796.


## 16/12/2026 — D676: histórico D558 terminal versus N50 one-shot

PO root/TTY enviou `D558_OWNER_STATE`: `status=halted`, `reason=no_progress`, `block_rest=false`, `not_before_ms=1796536131278` (06/12 05:48:51.278 UTC); `trade_saved=5245706/5245798` (92 faltantes), `mark_saved=5584323/5587323` (3.000 faltantes), `mark_gaps=0`. D675 `_owner_probe` recusou `market_collection_guard_closed` exit65. Isso prova que D558 não está pronto, mas não prova pausa global de provedor: `no_progress` é terminal da campanha anual e não `rate_limit_no_progress`. D592 só reabre recibo original idêntico; o estado com mark parcial não pode usar esse mecanismo para virar ready. D676 cria exceção **estreita e exclusivamente para uma tentativa N50** com guardas de owner, GET posterior 24h, lock, journal, claim e `rest_allowed` preservados. Não altera on-disk D558, não autoriza GET histórico nem reinicia PAPER, não remove condição de rate-limit ou gate J1. Documentação: `docs/J1_D673_N50_REVIEWED_RECOVERY.md` e issue #788. Nenhuma publicação VPS ou arm executada no desenvolvimento do código; 50/50 futuro ainda pendente.


## 17/12/2026 — D677: substituir validade de hora fixa por prova journald recente autenticada

Próxima entrega J1: D676 main `5f393d0a8f8bf1081c7a4b404f89a56d587f2185` continua sem instalação. Código atual na VPS é D675 `5e911c76180723e1d501e0e8860d36b2813a4d21`; sem D673 marker/timer, N2 REST legacy active/enabled, WS/rotação disabled e PAPER/painel ativos. Conector remoto root não possui TTY e `runuser -u cia-probe` falha `cannot set groups: Operation not permitted`, portanto publicação e arm continuam dependentes de executor administrativo autorizado. Consulta read-only UTC 17/12 18:54:36 comprovou PAPER GET recente 17/12 18:01:14.708 UTC (`snapshot_rest_gets=12`, REST symbols 15, rolled 35, `orders_sent=false`), journald `_SYSTEMD_UNIT` e `_TRANSPORT=stdout`, UID 999. D677 altera apenas o requisito de frescor: root revalida journal nas últimas 12h em arm e execute, sem supor GET futuro, preservando a âncora original D605 e o histórico D558 sem reset. Os testes incluem expiração, UID/unidade, schema e saída de ordens. Não declarar recuperação N50 sem publicação real e testemunha 24h×50.


**Acréscimo D677 — journald histórico rotacionado:** leitura root 17/12 19h UTC: `journalctl --list-boots` mostra boot mais antigo 11/12 01:44:51 UTC, e nenhuma entrada do serviço `cia-j1-n50-ws-rotate.service` em 09/12; `systemctl show` não preserva ExecMainStatus/ExitTimestamp. Portanto D677 contém fallback **somente se** as entradas antigas estiverem totalmente ausentes e a primeira entrada do journald for posterior ao terminal original e anterior ao primeiro GET pós-falha; uma prova parcial continua negada. Assinatura SHA e campos do claim/pointer originais são novamente verificados no owner gate; root valida GET histórico de 16/12 e GET recente em janela 12h. A rotatividade do sistema não cria nova tentativa nem encerra revisão, apenas impede depender de um log já indisponível. CI e root/TTY continuam pendentes; VPS não modificada.


D677 adicional: fallback histórico válido também quando o primeiro GET pós-falha em 16/12 desaparecer integralmente de journald após rotação, mas apenas com boot mais antigo **depois do timestamp de 16/12**, ausência total das entradas e GET público recente autenticado (<=12h), mais owner claim/pointer invariantes. Se qualquer log histórico parcial permanece, recusar. Prevenir nova expiração estática por retenção; nenhuma ativação ou publicação por este PR.
