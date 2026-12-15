# Estado operacional — D671: importador D669 validado; publicação separada

Atualização: 15/12/2026. Repositório `leandrosilveiradepaula/crypto-intelligence-agent`. Jornada J3/J5, execução e integração #877, achados #809; entrega funcional anterior #875 encerrada. Base confirmada `d2c4b6c571d89dfc8f227f02dace188e8fbc3707`, PR #885 integrado. Branch desta entrega: `chatgpt/d671-d669-archive`. SHA final, PR, revisão, CI e merge devem ser reconferidos pelo registro da entrega em #877; não inferir integração a partir de blobs ou testes locais.

O estado D669 completo anterior foi preservado byte a byte em [OPERATIONAL_STATE_PRE_D671_20261215.md](OPERATIONAL_STATE_PRE_D671_20261215.md), blob `31eb514124d059b3abf3a21c8020d855b7695bd4`. Históricos anteriores, resultados negativos, falhas e divergências continuam preservados.

## Marcos e limites preservados

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026; não significa produto ou estratégia financeira aprovados. Há **Implementação offline/paper**: código integrado, validação técnica, publicação, aceite visual/funcional e aprovação financeira são estados distintos.

O contrato preserva o **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. Isso não ativa negociação: **nenhuma ordem real até gate live** e autorização humana explícita. Pesquisa ou importação offline não autorizam chaves, ampliação de acesso, mudança PAPER ou publicação.

## Pesquisas concluídas — não repetir

D666 com reforço 3X e D669 sem reforço permanecem **12/12 cada**, reconstruídas e preservadas. Nenhum cenário dessas matrizes está pendente. Relatórios [D669 completo](J3_D669_COMPARISON_RESULTS_20261215.md), [D669 líquido](J3_D669_NET_RESULTS_20261215.md) e [D666](J3_D666_RESULTS_20261214.md). Esta sessão não executou backtests, nova coleta, seleção de estratégia ou reserva D549.

D669 conserva 12 snapshots, 7.487.820 bytes e 4.016 registros entre hipóteses alternativas, não operações únicas. Recibo bruto `c14ccde5f0c6ea29408ff7da3e19dedce0d0b92a28a4d701715335a7c533c2f6`; líquido `08e737c5c9f603d60611092952c938a2ece75d033e51cbc0a69b576bb79bab20`; prova de trajetórias/custos `4f5f527022a569cd6096279236ad94fca0d141e212470a0d843d1dda514deb54`. D666: recibo `8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6`. Cópias locais à VPS, não backup externo nem catálogo já importado. Squeeze D669 positivo no corte continua com 31 abertas; sem aprovação financeira, ROI fictício de banca ou fechamento artificial.

## D671 — entrega técnica comprovada

O próprio `scripts/archive_d666_completed_research_d668.py` recebeu a seleção explícita `--study d669`; D666 continua default. Ver [D671_D669_COMPLETED_ARCHIVE.md](D671_D669_COMPLETED_ARCHIVE.md). A extensão valida originais e snapshots pinados, exige as duas baterias completas antes da cópia e reutiliza staging, catálogo e projeção existentes. Mantém 2 GiB por bateria e reserva de 2 GiB, consentimento, painel compatível e loader original. Não cria pedidos de replay/dispatch, não recria snapshots ausentes e não altera o perfil. Recusa destino com pedido de execução existente em vez de apagá-lo. Reimportação idempotente e recuperação da segunda cópia interrompida foram exercitadas em catálogo temporário.

Importador candidato blob `f91eeda42af3657ff419abbf4569403bdca58ce0`; novos testes `tests/test_d671_d669_archive.py`, blob `d6ffa76103159b9e40c3d5b2a03a35da710f2556`. Nenhum motor, workflow, instalador, UI ou serviço alterado por este pacote. Codex foi procurado, mas não havia launcher exposto; implementação/revisão do coordenador, nenhuma execução Codex alegada.

Job `083894a4259240d3ba5c03f1ed3f3514`, completed/exit0/output_truncated=false: **18 testes PASS, zero falhas/erros/skips**, incluindo os testes D668 anteriores, ambas as modalidades, contratos trocados, recusa de adulteração/ausência/symlink, SQLite e prova divergentes, capacidade, gates e nenhuma execução do worker após importar fixtures. Log SHA256 `3e28aa40b0578a2d2686258d67fef8433a9ff96c9ca8979423655c408f6c7adc`.

No mesmo job, após reconferir o orçamento, `verify --study d669` passou sobre os arquivos reais com loader congelado: **12 cadeias/summaries, 12 snapshots e 98 SQLite** verificados. JSON de duas linhas preservado no checkout técnico privado; SHA256 `2d9480378c8fd91f851ccf8ce4d88bb4d1ae8a85d8a384c01da2100db01b1dc8`. Isso é prova real de integridade, não importação, novo backtest ou rentabilidade validada.

IDs D669 confirmados: bruto `d660-7f11dc728f7b952d1546e656f785bbdc`, líquido `d660-55b3ca581a4b1574833dec5cdd5431c5`. São IDs determinísticos, não entradas já publicadas no catálogo. Pins completos dos contratos/manifests/provas e snapshots estão no manual e código D671.

## Estado real da VPS e gates

Runtime original permanece limpo em `8c3ad959e468cd1538c844aecb9c0a96f5059645`, sob `d666-candidate-6iqc3pgs/repo`. Estudo em `research-d669`. A candidata foi carregada por caminho a partir de checkout técnico separado; o runtime congelado não foi atualizado. Staging `1f3462f0938e4850b453aa8e434c9a58` terminou exit0 e confirmou os blobs de AGENTS, PRODUCT_SPEC e DECISIONS. Tentativas `f016a82b98e849b888fbe13c5c7a7fa4` e `0ad00cf929b5402fa570c2d8e6bc1b37` foram deferidas antes de escrever por guardas reais, sem afrouxamento ou alteração de timer.

Painel observado: `WorkingDirectory=/opt/cia-paper-product/d663-panel-repo`, `ActiveState=active`, `NeedDaemonReload=no`; comando `33ab32301641ec85c2d5aaf34512a1d4874116ee1cea80a8ddb263edbbb427ff`. D663 funcional #875 já foi aceita em 12/12, mas isso **não é seleção nem aceite visual D667**. Importação real continua bloqueada até painel compatível D667 no pin `50d6e0166aebc632c1487b68318b8e1e579c27d6`, gate visual/administrativo e nova conferência de capacidade. Nenhum catálogo operacional foi escrito nesta sessão; somente fixtures temporárias e verificação somente-leitura dos estudos reais.

Alerta J1 anterior preservado no histórico: REST horário failed/65, resumo escopado incomplete, sem concluir ausência da base histórica ou saúde global da coleta. Não foi diagnosticado nem corrigido neste pacote; não reiniciar ou alterar serviço por inferência. Fontes sucessoras pós-corte continuam exigindo evidência genuína para acompanhar abertas. Telegram adiado.

## Validação de integração e próxima ação autorizada

CI da base após PR #885: 49587693251 (documentação/Python/Linux/Windows) e 49587693257 (browser), ambas completed/success. Não usar essa CI como aprovação automática da D671. A revisão e CI do head exato desta branch devem ser registradas em #877 antes de merge somente código/documentação. Confirmar diff, SHA esperado e árvore resultante; sem auto-merge indiscriminado, force ou publicação.

Próxima ação: reconferir a integração D671 no GitHub e preparar a disponibilização conjunta dos estudos pelo importador existente, respeitando D667/visual/admin/capacidade. Não usar `import_completed` diretamente contra catálogo real para contornar a CLI. Não repetir D666/D669, inventar resultados na interface ou criar segundo executor. Enquanto gates de publicação não estiverem satisfeitos, apenas preparação/testes técnicos isolados e diagnóstico somente-leitura são elegíveis.

Nenhuma ordem real, gasto, nova aquisição, mudança PAPER/perfil/serviço/timer/acesso ou automação foi realizada. Custo adicional R$ 0,00. Os jobs citados terminaram. Continuidade posterior exige executor/automação real; não há trabalho futuro prometido em segundo plano.
