# Estado operacional — D667 publicada; D666 e D669 importadas e verificadas no painel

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


## 16/12/2026 UTC — Contenção J1 e reparo pendente de época WS

Autorização do PO: corrigir os problemas reais da coleta, sem mexer no perfil PAPER, gerar ordens ou repetir benchmarks. Diagnóstico detalhado em [J1_COLLECTOR_INCIDENT_20261216.md](J1_COLLECTOR_INCIDENT_20261216.md). O timer **legado M1 de dois ativos** `cia-j1-rest-hourly.timer`, que estava habilitado e falhava em toda janela com `catchup_exceeds_48h_owner_review` (0 GETs, 0 candles), foi **desabilitado e parado** com `/usr/bin/systemctl disable --now cia-j1-rest-hourly.timer`; comando auditado `d1baf516ae2b6a0cd3b9383ad9bf6af2e5dbffc1b68f7a73d6e8e49802d9b31c`, exit0. Nova consulta: timer `inactive/disabled`, sem próxima execução; o estado `failed/65` do serviço permanece historicamente visível, sem reset-failed. O serviço tinha `--max-assets 2`, não era a fonte N50 do PAPER. Nenhum dado ou arquivo foi apagado.

A pesquisa PAPER (`cia-paper-research-d498.service`) e o painel D667 (`cia-paper-config-d498.service`) permaneceram `active/running`. Journal PAPER recente exibiu sessões `d644_local_warmup_complete`, algumas com 50 fontes roladas locais e zero novos GETs, e outras `held_only_fallbacks`; **isto NÃO comprova 24h de coleta N50 contínua**. A coleta WS N50 dedicada e sua rotação continuam `inactive/disabled` pelo failback protetivo anterior. Witness D323 atual: `n2_quiesced=true`, `ws_systemd_isolation_or_service_not_ready`, `ws_closed_24h_local_verified=false`, `network_requests=0`. O episódio 10/12 mostrou `ws_owner_window_epoch_unavailable`; a rotação havia produzido `n50_ws_rotation_already_attempted_no_get`. O código pinado trata a claim como tentativa irrepetível; não reativar timer, reutilizar época vencida, apagar claim ou contornar guardas.

Bloqueio externo efetivo: o canal administrativo consegue consultar unidades/journal e desabilitar o timer legado, mas NÃO ler os arquivos privados owner-only ou executar `runuser` (retornou `cannot set groups`). A recuperação WS exige conferência local owner em TTY real da época ativa, claims imutáveis, resultados terminais e progresso de provedor, seguida de novo procedimento revisado e pinado em GitHub. O D594 existente está vinculado a dois eventos de dezembro anteriores e NÃO deve ser reutilizado com constantes históricas. Não assumir que ficou restaurado; exigir nova época válida e evidência real de 50/50 no horário e cobertura continuada. O REST legado foi contido, mas J1 N50 ainda **não homologado como saudável**.

Perfil PAPER, banca Cross, posições, backup, timers restantes, código instalado e ordens reais não foram alterados; Telegram permanece adiado. Esta atualização registra ação operacional real, não CI, rentabilidade ou nova publicação. #796 / #788.
