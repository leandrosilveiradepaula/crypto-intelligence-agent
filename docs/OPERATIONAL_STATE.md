# Estado operacional — D669 líquido 6/6; bruto preparado, pareamento retomável

Atualização: 15/12/2026. Repositório leandrosilveiradepaula/crypto-intelligence-agent. Jornada J3, controle sem reforço D669 versus D666 com 3X. Issues #877 (operação), #809 (achados) e #875 (produto). Base documental anterior: 80dbf247dfc91ddf5777d300ec6c26eba5a2dcfb. Estado anterior preservado byte a byte em [OPERATIONAL_STATE_D669_PRE_NET_COMPLETE_20261215.md](OPERATIONAL_STATE_D669_PRE_NET_COMPLETE_20261215.md), blob a968d94fbc65c20d4a42849cfcc71ebeae68ae31.

## Marcos de governança preservados

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026. Esse marco não significa produto ou estratégia financeira aprovados. Implementação offline/PAPER existente, validação técnica, publicação, aceite funcional/visual e aprovação financeira são estados distintos. D77 registra o alvo de operações AUTOMÁTICAS; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra Bybit V5 linear como plataforma operacional-alvo. Esses contratos não ativam negociação: nenhuma ordem real até gate live e autorização humana explícita. A jornada offline não autoriza chaves, ampliação de acesso, mudança de configuração PAPER, serviços ou publicação.

## Entrega comprovada nesta sessão

**D669 líquido: seis de seis cenários concluídos, reconstruídos e retidos. Matriz D669 total: seis de doze concluídos; bruto ainda sem replay.** Três famílias em duas hipóteses intrabar, cujas métricas agregadas coincidiram; não contar hipóteses como amostras independentes. Relatório completo: [J3_D669_NET_RESULTS_20261215.md](J3_D669_NET_RESULTS_20261215.md). Caderno #809 comentários 7736817514 e 7737002499.

| Família líquida | Sem 3X: encerradas / abertas | Marcado sem 3X USDT | Marcado com 3X USDT |
|---|---:|---:|---:|
| Rompimento | 359 / 49 | -640.239902382463 | -10679.037635862881 |
| SMA 20/50 + Pivot + Bollinger + FR/RSI | 335 / 42 | -1196.100906100420 | -348.564298420577 |
| Squeeze | 188 / 31 | 87.882491267392 | -200.808581946921 |

Efeito misto do reforço neste histórico. Squeeze positivo nas duas hipóteses, mas com 31 ciclos abertos: realizado global 476.738624163822 e não realizado -388.856132896430. Seu PnL das encerradas é 441.214830524449; 188 encerradas positivas não são 100% de sucesso do conjunto. Drawdown marcado 306.814572105233 e pico de exposição 1174.564953973348 são diagnósticos do caminho, não margem recomendada. Não promover estratégia, inventar saldo/ROI de banca, sobrevivência Cross finita ou lucro totalmente realizado.

Recibo final líquido: **08e737c5c9f603d60611092952c938a2ece75d033e51cbc0a69b576bb79bab20**, arquivo privado research-d669/ledger-audit-net-<digest>.json, schema d669-ledger-reconciled-audit-v1. Seis snapshots completos, 2008 registros entre hipóteses alternativas, 3829888 bytes; pending vazio. Originais e cópias conferidos por reconstrução do loader original, registros/fluxos/contagens/direções e totais Decimal80, escrita exclusiva e readback. Cópias na mesma VPS, não backup externo, base integral ou importação no painel.

## Execução e integridade do líquido

A leitura direta inicial encontrou SMA adverse já terminal e preservado, embora o estado anterior ainda registrasse dois cenários; review94bde3e1b453840cdc41fffc326fdc20ce1985996e8df693b51ceb6250925d74. Não atribuir esse avanço anterior ao novo processamento.

Job24f31beff29f4dc9a3f74bad6fdb7b99 exit0 revalidou os49 SQLite e os pins e avançou de3 para5 summaries terminais. Job2e8f1c34bd1d4729a7c414a9629be0fa exit0 conferiu novamente fontes/pins, mas adiou retenção pela janela real; não é recibo de auditoria final. Job073d565584704bcc8c8994eb99bc0d2c exit0 deferido antes de escrever. Jobab52b124c2cc48e0b9beca6a9bf1970a completed/exit0 reconstruiu/reteve os5 resultados, concluiu Squeeze favorable e reconstruiu/releu os6. O log final foi truncado no início, sem repetir replay para recuperar texto; o job5226559254e34ef094eed83b38d8dcec fez novo readback do recibo final e dos6 pares summary/snapshot. Todos esses jobs terminaram; não duplicar.

Squeeze favorable final: summary2375e91215d0c8c6814c42f18e8b8d877979a58f4b4188f6d4ac5f013e291bd1; snapshotc6091d5766d6193aab481d21e23a8d4af63f9223761e4fcc5b83a6a49935acc6,435902 bytes/219 registros. Os demais pins de resultados estão no relatório completo.

## Bruto D669 — preparação completa; pareamento parcial preservado

Job5226559254e34ef094eed83b38d8dcec completed/exit0 preparou43/49. Jobd5ed5e089bbc442593db90ad8b2a6796 completed/exit0 reutilizou os43 estágios existentes e completou os6 restantes **pela CLI original**. Fonte49/49 preparada, sem aquisição de mercado. A alternativa de materialização via observações D666 discutida em #877 comentário7737087757 NÃO foi executada; não existe recibo de teste desse protótipo. Mantido o produtor original, sem mudar motor ou observações antigas.

Contrato bruto D669: **2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e**. Manifesto: **f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2**. Fonte preparada não equivale a pareamento completo ou resultado de backtest.

A conferência monolítica parou após dois símbolos quando o worker ficou activating. Corrigida a perda de progresso da conferência, não os guardas: recibos exclusivos **d669-gross-pair-symbol-v1**, em research-d669/gross-pair-verification/<symbol>.json, ligam identidades dos dois contratos/manifests/código, hashes de ambos SQLite, metadados comuns e contagens de todas as linhas comparadas. Reuso exige igualdade integral do recibo esperado e rehash dos dois arquivos; não confiar apenas em contador. O futuro agregado **d669-gross-paired-source-proof-v2** deve exigir os49 recibos válidos e incluir seus digests. Nenhum replay bruto antes da prova completa.

Progresso real: jobe3f720c4cb09438eacd3736d4d402830 exit0 reteve17 recibos antes de guardactivating/0, próximo ICNTUSDT. Jobd83439d9d82f4be4a43f671c4badedb6 exit0 reutilizou17 e acrescentou19, total **36/49**; próximo TRUMPUSDT, novamente guardactivating/0. **Último job ae1f5eaefa6f41eb9170d9dc26a34900 completed/exit0, guardinactive/0, deferido antes de processar: não acrescentou recibos.** Na última evidência não há prova bruta agregada, replay bruto ou job administrativo em andamento. Conferir o estado real na retomada, pois outra sessão autorizada pode avançar.

Falha preservada: job29f949d81f03446b987b6aa675a13885 exit1 por importar file_digest do módulo errado, antes de ler/escrever pesquisa. Correção somente no coordenador de sessão: importar de scripts.run_j3_cross_benchmark_d660, fonte original blobdcd54d60ab5ea41d5d9dc421706e4d8e03dfd9e4. Regressão de runtime (__module__ e leitura/hash da política) PASS em709eec0f830d4ed9ae1831b662189d0f, e3f720, d834 e ae1;709 foi deferido por guard0 sem escrita. Seis checks locais com fixtures do montador de comprovantes PASS: completude/somas, idempotência por ordem e rejeições de coorte incompleta, hash alterado, contagem alterada e identidade misturada. Não são testes do motor financeiro nem resultados de mercado. #877 comentários7737400939 e7737646365.

## Próxima ação concreta e autorizada

Conferir concorrência e orçamento real pelo canal autorizado. Retomar somente os13 comparativos brutos faltantes; reaproveitar os36 recibos depois de validar conteúdo e ambos hashes. Publicar/reler a prova v2 somente com49/49 válidos, mesma coorte/datas/labels/sinais/metadados, e então executar a CLI bruta original com orçamento e locks existentes. Preservar cada resultado terminal e reconciliar suas cadeias/ledgers contra D666 bruto antes de divulgar PnL. Não repetir preparação, líquido D669 ou D666, não inferir bruto por retirar custos do líquido, não fechar posições no corte e não abrir holdout.

O acesso voltou a funcionar pelo vps_start_job autorizado, sem alteração de privilégio/acesso/serviço; a indisponibilidade exec_unavailable/job_unavailable do registro anterior não é o bloqueio atual. Adiamentos desta sessão vieram dos guardas e janelas reais, não de espera arbitrária. Nenhum comando manual solicitado ao PO. Não manter job residente atravessando janelas nem usar outro transporte para evitar guardas. O worker pode ativar brevemente; a conferência deve preservar o prefixo e terminar, não aguardar residente nem desativar o timer.

## Pins de reprodução e regras preservadas

Base privada original: /home/cia-probe/agent/d666-candidate-6iqc3pgs. Runtime repo limpo **8c3ad959e468cd1538c844aecb9c0a96f5059645**. CLI scripts/run_j3_cross_benchmark_d660. History /home/cia-probe/agent/d528-history-20261124. Workspaces research-d669/d660-d669-net e research-d669/d660-d669-gross. Snapshots líquidos em research-d669/verified-result-snapshots. Não misturar snapshots brutos com a coleção líquida sem esquema/local próprios explícitos.

| Identidade | SHA256 |
|---|---|
| Política | e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb |
| Config D669 líquida | 456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374 |
| Config D669 bruta | 30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f |
| Contrato D669 líquido | 79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241 |
| Manifesto D669 líquido | c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f |
| Prova líquida | 6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858 |
| Contrato D666 bruto | 7b162c41f2c0a53bd37aeead3ca5f5c5696c33e44811512dd8b002e2b1ce20c0 |
| Manifesto D666 bruto | 75f041dba3c41474d683a935a85f0b60e1132c2ce1c03c732bd64b1d713b7320 |

Guardas originais de collection_budget(720), own_admin_unit por cgroup e system_read do blob b195faf1f1c1634775d5c164c0ea045551cd10b6; usar só funções de guarda, nunca seu main D666. D670 helper puro59b9e6b7364dbc21a3f4caeb876433e81acd685b obtido do merge544db5887c6dd8a2e77529fd66fb83f7b438ccea, sobre loader original. Locks D666/D669 e locks nativos de origem/workspace, owner non-root, reserva2GiB, escrita exclusiva/readback. Plano291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829 permanece execution_requested=false; consentimento de sessão separado, não pedido no catálogo.

Contrato anual25/11/2025–25/11/2026UTC fim exclusivo,49 não BTC e contextoBTC,1USDT/50x inicial, quatro parciais1,5/3/5/10% ×25%, sem stop, capital não vinculante exclusivamente offline. D669 recovery=null; D666 reforço único3X e normal_partials. Líquido5,5bps/fill,3bps slippage e funding observado; bruto desliga esses custos. Nenhuma mudança de regra de entrada, matriz, produto ou perfil PAPER.

## Produto, históricos e limites

D66612/12 permanece preservada com12 snapshots/11394216 bytes/5076 registros alternativos, recibo8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6. Fonte98 SQLite e12 cadeias/ledgers já reconciliadas na jornada anterior. Histórico em J3_D666_RESULTS_20261214.md e OPERATIONAL_STATE_D666_COMPLETE_20261214.md. Divergências antigas SMA511/43 e422/43 seguem preservadas e não corroboradas pelos originais525/42; não apagar nem atribuir causa não comprovada.

Implementação offline/PAPER, validação técnica, publicação, aceite visual/funcional e aprovação financeira são estados distintos. Governança existente D77/D382/D383 permanece, sem ativação live. Importação D668 requer painel D667 compatível, gate visual/administrativo e capacidade; snapshots privados não significam resultados visíveis no painel. Continuação de abertas após o corte exige fonte sucessora genuína. Telegram adiado. Nenhuma ordem real, gasto, aquisição de mercado, holdout, publicação, alteração PAPER/perfil/serviços/timers/acesso ou seleção de estratégia.

Automação D666 não foi reativada nem adaptada a D669; a última evidência era paused/is_enabled=false. Não há continuidade posterior prometida sem executor real. Sem launcher Codex exposto, nenhuma execução Codex alegada. Custo adicional R$0,00.

CI da base80dbf247dfc91ddf5777d300ec6c26eba5a2dcfb confirmada SUCCESS nos runs49546474073 e49546474060. Esta atualização é documental, sem alterar motor, teste ou checker do repositório; precisa de CI própria no SHA exato. Resultado posterior e quaisquer avanços desta sessão devem ser registrados em #877 e no estado correspondente, sem chamar CI pendente de verde.

Correção documental posterior: a CI do commit045358614f33e953783ebc867de6fbba7e8a2856 falhou no run49559638928, etapa Validate project documents em Linux e Windows. O log do job152595519969 apontou somente missing operational checkpoint: J0 e #1. O resumo operacional havia omitido esse marco histórico; a seção de governança acima o restaura com os limites já aprovados. Nenhum checker, teste, código financeiro ou resultado foi alterado para satisfazer a CI. A validação da correção deve ser conferida no novo SHA exato, não inferida do sucesso da base.
