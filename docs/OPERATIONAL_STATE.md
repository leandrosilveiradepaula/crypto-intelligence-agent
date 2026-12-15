# Estado operacional — D669: líquido concluído; primeiro cenário bruto reconciliado

Atualização: 15/12/2026. Repositório `leandrosilveiradepaula/crypto-intelligence-agent`. Jornada J3, issues #877 (execução), #809 (achados) e #875 (produto). O estado anterior está preservado byte a byte em [OPERATIONAL_STATE_D669_NET_COMPLETE_20261215.md](OPERATIONAL_STATE_D669_NET_COMPLETE_20261215.md), blob `7532507344c5c268c1fec206f8e9b58265cf3d17`, do commit `69d5e9b65b639becb673a019dd472d2286cff7ae`. O histórico anterior à conclusão líquida permanece em OPERATIONAL_STATE_D669_PRE_NET_COMPLETE_20261215.md. Não apagar evidências negativas, falhas ou divergências.

## Marcos e limites preservados

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026; não significa produto ou estratégia financeira aprovados. Há **Implementação offline/paper**: código integrado, validação técnica, publicação, aceite visual/funcional e aprovação financeira são estados distintos.

O contrato preserva o **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. Isso não ativa negociação: **nenhuma ordem real até gate live** e autorização humana explícita. Pesquisa offline não autoriza chaves, ampliação de acesso, alteração de configuração PAPER, serviços ou publicação.

## Entrega comprovada — sete de doze cenários D669

**Líquido: 6/6 cenários concluídos, reconstruídos e retidos. Bruto: 1/6 concluído, reconstruído e retido; cinco pendentes.** As três famílias líquidas produziram métricas agregadas iguais entre adverse_first e favorable_first; não são amostras independentes. Relatório completo: [J3_D669_NET_RESULTS_20261215.md](J3_D669_NET_RESULTS_20261215.md). Caderno #809 comentários 7736817514 e 7737002499.

| Família líquida | Encerradas / abertas sem 3X | Marcado sem 3X, USDT | Marcado com 3X, USDT |
|---|---:|---:|---:|
| Rompimento | 359 / 49 | -640.239902382463 | -10679.037635862881 |
| SMA 20/50 + Pivot + Bollinger + FR/RSI | 335 / 42 | -1196.100906100420 | -348.564298420577 |
| Squeeze | 188 / 31 | 87.882491267392 | -200.808581946921 |

Efeito misto do reforço neste histórico; nenhuma estratégia escolhida. Squeeze positivo nas duas hipóteses, mas com 31 ciclos abertos: realizado global 476.738624163822 e não realizado -388.856132896430. O PnL somente das encerradas é 441.214830524449; 188 encerradas positivas não são 100% de sucesso do conjunto. Drawdown marcado 306.814572105233 e pico de exposição 1174.564953973348 são diagnósticos, não margem recomendada, lucro totalmente realizado, saldo/ROI de banca ou sobrevivência Cross financiada.

Recibo líquido `08e737c5c9f603d60611092952c938a2ece75d033e51cbc0a69b576bb79bab20`, arquivo privado research-d669/ledger-audit-net-<digest>.json, schema d669-ledger-reconciled-audit-v1: seis snapshots, 2.008 registros entre hipóteses alternativas, 3.829.888 bytes, pending vazio. Cadeias originais reconstruídas, contagens/fluxos/direções/totais reconciliados com Decimal80, escrita exclusiva e releitura. Cópias na mesma VPS, não backup externo, proteção integral da base ou importação no painel.

Jobs 24f31beff29f4dc9a3f74bad6fdb7b99 e ab52b124c2cc48e0b9beca6a9bf1970a terminaram com exit0: rehash dos 49 SQLite, avanço de três para cinco terminais, retenção dos cinco, conclusão de Squeeze favorable e reconstrução/retenção dos seis. SMA adverse já estava concluído na primeira leitura; não atribuir esse avanço ao novo job. O job 5226559254e34ef094eed83b38d8dcec releu independentemente o recibo e os seis pares summary/snapshot. Não repetir líquido D669 ou D666.

## Fonte bruta e pareamento completos

Os 49 SQLite foram preparados pela CLI original: 5226559254e34ef094eed83b38d8dcec fez 43; d5ed5e089bbc442593db90ad8b2a6796 reutilizou esses estágios e completou os seis restantes. Outra forma de materialização foi apenas discutida e não executada. Não houve aquisição de mercado.

A conferência tornou-se retomável, sem mudar os guardas. Recibos privados d669-gross-pair-symbol-v1 em research-d669/gross-pair-verification ligam os contratos/manifests, ambos hashes SQLite, metadados e contagens das linhas integralmente comparadas. Reuso exige conteúdo exato e rehash dos dois arquivos. e3f720c4cb09438eacd3736d4d402830 reteve 17; d83439d9d82f4be4a43f671c4badedb6 reutilizou 17 e acrescentou 19; 03902ed2bf9e4696a1db75663309ef8f reutilizou os 36 e completou os 13 restantes.

Prova agregada publicada e relida: **f8251e51e293ddeff2e9ea1bfccc3f520b00019a4fb539a116ec667eaf568fb7**, schema d669-gross-paired-source-proof-v2. Contém 49 digests individuais; confirma igualdade de 5.130.720 linhas de barras e 79.481 sinais contra D666 bruto. Não são contagens de operações. O primeiro replay 03902 terminou exit0 e deixou rompimento adverse no checkpoint 6927494b0ca0f06852b7c5a650d9b17d9d7a5724587e3804f21ddc8bf8d3c042; esse ponto foi superado, não retomá-lo cegamente.

## Bruto — resultado reconciliado e ponto atual

Job **8e4aa60321c5431c8c4d6afa3a792880**, completed/exit0/output_truncated=false na consulta terminal: revalidou os hashes de ambas as fontes dos 49 ativos e executou a CLI original com orçamento de 450s. Concluiu somente rompimento adverse_first; favorable_first ficou parcial. Nenhum outro cenário bruto concluído foi alegado.

Auditoria posterior **8a5890b7768342d7b95c09a1b0abdcf0**, completed/exit0/output_truncated=false: reconstruiu os 53 checkpoints do resultado e a cadeia D666 correspondente, conferiu registros, contagens, fluxos, zero custos brutos e totais Decimal80; publicou/releu um snapshot completo e recibo. Não repetiu replay nem o rehash das 49 fontes já conferidas pelo job anterior.

| Rompimento bruto adverse_first | D669 sem reforço |
|---|---:|
| Admissões / encerradas / abertas | 408 / 359 / 49 |
| Encerradas positivas / negativas | 359 / 0 |
| PnL somente das encerradas, USDT | 875.062500000000 |
| Realizado global, USDT | 913.750000000000 |
| Não realizado, USDT | -1117.890407330381 |
| Resultado marcado, USDT | -204.140407330381 |
| Marcado D666 com 3X, USDT | -5877.150559505506 |
| Diferença sem 3X menos com 3X, USDT | 5673.010152175125 |

Taxas, slippage e funding são zero neste contrato bruto, por definição e verificação. O rompimento continua negativo incluindo as 49 posições abertas, mesmo sem custos. Esse resultado não confirma a segunda hipótese nem o bruto de SMA/Squeeze. As 359 encerradas positivas não representam sucesso de todas as 408 admissões. Não inferir execução real, ROI, sobrevivência Cross ou aprovação financeira.

Summary confirmado pela auditoria: `c23885810620dc65fce31c8803daa2608a98a41533dd88ce6414a39d53d14c6c`. Snapshot: `c12bd9b6fa2d2dabe1c82c53981928b63b976a374c99edaa1ad1130e36d38a9e`, 730.404 bytes e 408 registros, schema d669-gross-verified-result-snapshot-v1, coleção separada research-d669/verified-gross-result-snapshots. Recibo `224510ed6321b2883555055e7606f66c0f186fd5eebd734469292a511d65f5d8`, arquivo ledger-audit-gross-<digest>.json, schema d669-gross-ledger-reconciled-audit-v1. Não misturar sua contagem com operações únicas das hipóteses líquidas.

Pendente: **rompimento bruto favorable_first**, cursor **1781893800000**, checkpoint **3a3eaa66af724a8908363168a884237c6bb92d5dccac114fdcdd7a7188bf28ae**. SMA e Squeeze brutos, ambas as ordens, constam not_started. O estado acima foi obtido na auditoria dos arquivos, não somente no log de progresso. Consultas intermediárias haviam apresentado outros hashes/cursores para o mesmo job; eles não foram corroborados pela consulta terminal e auditoria. A causa dessa divergência não foi estabelecida; não substituir os originais ou inventar progresso para conciliá-la.

## Correção documental e validação técnica

045358614f33e953783ebc867de6fbba7e8a2856 consolidou o relatório líquido e o histórico; 69d5e9b65b639becb673a019dd472d2286cff7ae restaurou o marco J0. No SHA 69d5, CI 49560907118 falhou e browser 49560906870 passou. Sucesso do browser não significa CI completa verde.

Os detalhes devolvidos no log Linux 152600030650 citaram dez funções pytest que não foram encontradas no checkout exato 69d5; o workflow real .github/workflows/docs.yml usa unittest. O job deb930ea4f4e4e6ba5c9f15a30755298 confirmou código, SHA e blob do OP. A causa dessa divergência de log não foi estabelecida. Nenhum marco histórico foi inventado, nem teste ou checker alterado com base nesses detalhes não corroborados.

Validação direta no job 404d6641e7424187992cdb8b832ed752 executou 11 testes dos três módulos reais que referenciam OPERATIONAL_STATE e reproduziu uma falha: test_d382_automatic_target_document_contract exige a frase canônica do alvo D77, anteriormente parafraseada. dea7f7e683f0417eb98ef690823c42ad confirmou a asserção. 56ed955efac4401b87d239296c3cdfff corrigiu somente a frase na cópia: 14 documentos validados e 11/11 testes PASS, blob intermediário a905dd1ade139435daaba3c266c73b5280aeafb2. O log Windows 152600031323 corroborou depois essa mesma falha: 5.052 testes, uma falha, zero erros, nove skips. Nenhuma alteração de teste, checker ou motor. O texto consolidado será validado antes da atualização da referência; resultado local e CI do novo SHA ficam registrados em #877, sem afirmar sucesso antecipado da suíte integral.

Falha operacional preservada: 29f949d81f03446b987b6aa675a13885 importou file_digest do módulo errado antes do trabalho de pesquisa. Correção somente do coordenador: usar scripts.run_j3_cross_benchmark_d660. Verificação de módulo e hash da política passou nos jobs posteriores. Seis fixtures verificaram completude/idempotência/recusa de recibos corrompidos; oito verificações sintéticas cobriram a aritmética do auditor bruto. São validações técnicas, não novos backtests nem certificação financeira.

## Reprodução e próxima ação autorizada

Runtime congelado e limpo **8c3ad959e468cd1538c844aecb9c0a96f5059645**; CLI scripts/run_j3_cross_benchmark_d660. Workspaces research-d669/d660-d669-net e research-d669/d660-d669-gross, comparadores em research-d666. Base privada e histórico originais constam nos estados preservados. Não trocar runtime, copiar resultados entre contratos ou refazer preparação.

| Identidade | SHA256 |
|---|---|
| Política | e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb |
| Config D669 líquida | 456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374 |
| Config D669 bruta | 30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f |
| Contrato D669 líquido | 79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241 |
| Manifesto D669 líquido | c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f |
| Prova líquida | 6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858 |
| Contrato D669 bruto | 2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e |
| Manifesto D669 bruto | f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2 |
| Contrato D666 bruto | 7b162c41f2c0a53bd37aeead3ca5f5c5696c33e44811512dd8b002e2b1ce20c0 |
| Manifesto D666 bruto | 75f041dba3c41474d683a935a85f0b60e1132c2ce1c03c732bd64b1d713b7320 |

Usar apenas funções de guarda do blob b195faf1f1c1634775d5c164c0ea045551cd10b6, nunca seu main D666; collection_budget(720), própria unidade por cgroup, locks D666/D669 e nativos. Helper D670 puro 59b9e6b7364dbc21a3f4caeb876433e81acd685b do merge544db5887c6dd8a2e77529fd66fb83f7b438ccea sobre loader original. Owner non-root, reserva2GiB, escrita exclusiva/releitura. Não parar serviços, alterar timers/guardas, manter job residente aguardando ou usar outro transporte para evitá-los.

Contrato anual25/11/2025–25/11/2026UTC fim exclusivo,49 ativos não BTC e contextoBTC,1USDT/50x inicial, quatro parciais1,5/3/5/10%×25%, sem stop e capital não vinculante exclusivamente offline. D669 recovery=null versus D666 reforço único3X/normal_partials. Líquido5,5bps/fill,3bps slippage/funding observado; bruto desliga esses custos. Plano291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829 permanece execution_requested=false; consentimento da sessão não é pedido no catálogo.

**Próxima ação:** consultar estado real e CI do novo SHA; confirmar ausência de concorrentes e os guardas. Retomar rompimento bruto favorable_first do checkpoint atual; depois SMA e Squeeze brutos. Preservar e reconciliar cada resultado terminal. Não repetir D666, líquido D669, o rompimento bruto adverse concluído ou o pareamento integral49/49. Não inferir bruto retirando custos do líquido. Continuação de abertas após o corte exige fonte sucessora genuína, nunca fechamento fictício. Os jobs de replay e auditoria citados já terminaram; não há novo processamento de mercado prometido após esta sessão.

## Produto e limites restantes

D666 preservada12/12,12 snapshots/11.394.216bytes/5.076registros alternativos, recibo8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6. Ver J3_D666_RESULTS_20261214.md e OPERATIONAL_STATE_D666_COMPLETE_20261214.md. Divergências antigas SMA511/43 e422/43 permanecem não corroboradas pelos originais525/42, causa não estabelecida.

Importação D668 exige painel D667 compatível, gate visual/administrativo e capacidade. Retenção privada não significa resultados no painel. Telegram adiado. Automação D666 não reativada/adaptada, última evidência paused/is_enabled=false. Sem launcher Codex exposto, nenhuma execução Codex alegada.

Nenhuma nova coleta de mercado, holdout D549, ordem real, gasto, escolha de estratégia, publicação, alteração PAPER/perfil/serviço/timer/acesso. Custo adicional R$0,00. O canal autorizado de jobs voltou a funcionar; nenhuma intervenção manual do PO foi necessária. Autonomia nesta sessão não garante trabalho posterior sem executor ou automação real.
