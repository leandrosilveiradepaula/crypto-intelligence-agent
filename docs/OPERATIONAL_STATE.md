# Estado operacional — J3 D669 em execução / D666 preservada

Atualização: 14/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`. Issues #877 (contrato/execução), #809 (achados) e #875 (entrega funcional).

## Marcos e limites preservados

**Implementação offline/paper** existente: o projeto **não está mais restrito à documentação**. Código integrado, validação técnica, publicação, aceite funcional/visual e aprovação financeira são estados distintos. J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026; não significa produto ou estratégia financeira aprovados.

Índice de governança: **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. São contratos existentes, não ativação: **nenhuma ordem real até gate live**, com autorização humana explícita e requisitos próprios. Esta jornada offline não autoriza chaves, acesso, configuração PAPER, serviços ou publicação.

Estado anterior preservado byte a byte em [OPERATIONAL_STATE_D666_COMPLETE_20261214.md](OPERATIONAL_STATE_D666_COMPLETE_20261214.md), blob `16e27ad7422b8a00ab2a8f80c03e4c9ffaeb84b3`, commit `2a4b6139f6ba3709919454f68f5fa44ab24124d1`. Não apagar históricos anteriores, resultados negativos ou divergências registradas.

## Entrega comprovada D669

**Dois dos 12 cenários de controle sem reforço terminaram a janela anual e foram reconciliados: rompimento líquido adverse_first e favorable_first.** As métricas coincidiram integralmente, exceto o nome da hipótese intrabar; não são amostras independentes. SMA líquido adverse_first tem checkpoint comprovado. Bruto D669 ainda não preparado na última leitura válida.

**Uma cópia adicional do resultado foi confirmada; não duas.** Primeiro snapshot `9ca24a7b93cdcd814a1205c20ff08740a5900fa460722f13be2d8b9e8d4457cd`, 766.290 bytes e408 registros, publicado e relido antes do segundo replay. O segundo summary e seus checkpoints originais estão preservados, mas a cópia adicional estava pendente no último término conferido. Cópias lógicas privadas na própria VPS, não backup externo nem integral.

Relatório detalhado: [J3_D669_MATCHED_CONTROL_20261214.md](J3_D669_MATCHED_CONTROL_20261214.md). Caderno #809 comentário `7706785759`; operação #877 comentários `7706577429` e `7707213056`.

| Rompimento líquido, por hipótese | Sem reforço D669 | Com3X D666 |
|---|---:|---:|
| Encerradas / abertas |359 /49|433 /49|
| Realizado total USDT |477.650504947918|-2110.406813789390|
| Não realizado USDT |-1117.890407330381|-8568.630822073491|
| PnL marcado USDT |-640.239902382463|-10679.037635862881|

Diferença sem3X menos com3X: +10038.797733480418 USDT, ainda com controle negativo. A única diferença de configuração é recovery=null, mas isso modifica exposição, saídas, ocupação e entradas subsequentes. Não interpretar como as mesmas operações com uma taxa retirada nem como aprovação de estratégia. Sem ROI/saldo de banca inventado, prova de liquidação/settlement ou sobrevivência Cross finita.

## Último job — consulta bloqueada, não duplicar

Última partida confirmada: **`59e478ec7a684e30bb69abf7d27187d8`**, unidade agente-financeiro-admin-59e478ec7a684e30bb69abf7d27187d8, timeout780s, retorno **queued**. Objetivo: primeiro reconstituir/reter os summaries completos pendentes, depois continuar a CLI líquida com orçamento real e retenção posterior condicionada aos guardas. Relatório previsto d669-net-results-review-v1 em research-d669/review-net-<digest>.json; nenhum digest desse job foi confirmado.

A consulta seguinte vps_job_status foi **bloqueada pela OpenAI por não conseguir determinar o status de segurança da solicitação**. Não retornou estado, saída ou exit_code. Não afirmar que esse job falhou, terminou, continua ativo, criou a segunda cópia ou completou SMA. Nenhum transporte alternativo ou mudança de privilégio/serviço foi usado para contornar a recusa. A documentação GitHub é trabalho independente e continua possível.

**Próxima ação:** quando o canal autorizado permitir, consultar primeiro esse job e verificar seu término. Se ainda ativo, não concorrer; se falhar, diagnosticar antes de repetir; se terminal, conferir fontes/cadeias/summaries/snapshots e incorporar apenas progresso real. Não retomar cegamente do checkpoint abaixo, pois59e pode ter avançado. Depois continuar SMA e Squeeze líquidos, preservar cada resultado e preparar o controle bruto pareado. Não repetir D666 ou rompimentos completos, não criar executor paralelo/residente nem abrir holdout.

## Sequência de execução e pontos comprovados

A retomada anterior cujo chat falhou havia executado trabalho real: job `dd51e3e8cc9c43afbbaeab70dd1032f2` exit0 concluiu fonte líquida49/49, pareamento integral e primeiro checkpoint. O diagnóstico `a9e8f5f0238d466f9f5d5aa0d494f1f2` exit0 confirmou runtime limpo, fonte existente, worker inativo e ausência de outro admin. Não repetir preparação.

`fc058e4387294353981c9324c8eb3905` exit0,573.247s: CLI original com600s completou primeiro rompimento e avançou favorable_first até1788604500000/checkpoint5f118e7aa1a1084eb84672a8185797fe46ca113e5cec71c5562acf3b15c30cdd. Retenção adiada por workeractivating/orçamento0, originais intactos.

`05f4f7f1f6984a19b19937cc4d053ba8` exit0,287.299s: guardas396/393s, retenção comprovada do primeiro resultado e CLI limitada313s. Concluiu segundo rompimento e avançou SMA líquido adverse_first até **1773212700000**, checkpoint **b2d2beeaf0888341001e86543fc08f4fa137e640b20f7e4dbe3709d0883f88cc**. Footer workerinactive/orçamento0 adiou segunda cópia pela janela real; não houve perda ou encerramento artificial. Depois iniciou-se59e, ainda não reconciliado.

Auditorias readonly `c6689e3e2e274300ae0f717c99c11083` e `5456788a7f2d45f9b5f047dc1c2bd105`, exit0:53 checkpoints por rompimento, resumo reconstruído idêntico, contagens/fluxos/saldos de posições abertos e fechados/direções com Decimal80; nenhuma escrita/replay nesses diagnósticos. Primeiro relatório privado de retenção/comparação `comparison-net-f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58.json`, digest f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58.

## Pins, fontes e reprodução

Base privada `/home/cia-probe/agent/d666-candidate-6iqc3pgs`. Runtime repo limpo `8c3ad959e468cd1538c844aecb9c0a96f5059645`; workspace D669 research-d669/d660-d669-net. Snapshots D669 em research-d669/verified-result-snapshots. CLI original scripts/run_j3_cross_benchmark_d660, sem mudar código congelado.

Política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`; config D669 líquida `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, bruta preparada `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f`. Plano original `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829` continua execution_requested=false; consentimento de sessão separado, não pedido do catálogo.

Contrato líquido D669 `79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241`; manifesto `c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f`; prova de igualdade exata `6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858`.49 SQLite,5.130.720 barras e79.481 sinais pareados com D666, não operações. Rehash/identidade/integridade novamente verificados nesta retomada. Período25/11/2025–25/11/2026UTC fim exclusivo,49 ativos eBTC,1USDT/50x, quatro parciais1,5/3/5/10% ×25%, sem stop; líquido5,5bps/fill,3bps slippage e funding observado conforme modelo.

Guardas originais de collection_budget(720), própria unidade comprovada por cgroup, worker/timers/concorrência e owner non-root preservados. Locks de coordenação D666/D669 e locks de origem/workspace na CLI. Somente funções de guardas do coordenador b195faf1f1c1634775d5c164c0ea045551cd10b6, nunca seu main para D669. Reconstrução e direção reutilizam funções puras do D670 blob59b9e6b7364dbc21a3f4caeb876433e81acd685b, obtido do merge544db5887c6dd8a2e77529fd66fb83f7b438ccea; não usar cópia local antiga divergente. Retenção D669 tem esquema próprio explícito, escrita exclusiva/readback e reserva2GiB, não importação D668.

## D666, produto e pendências preservados

D66612/12 concluída,12 snapshots/11.394.216 bytes/5.076 registros alternativos, recibo final `8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6`. Fonte98 SQLite e12 cadeias/ledgers reconciliadas anteriormente. Ver [J3_D666_RESULTS_20261214.md](J3_D666_RESULTS_20261214.md) e histórico preservado. Todas famílias/modalidades D666 negativas no PnL marcado; nenhuma escolhida. As respostas antigas conflitantes SMA511/43 e422/43 continuam preservadas e não corroboradas pelos originais525/42; causa do transporte não estabelecida.

Importação integral D668 exige painel D667 selecionado/compatível, aceite visual, gate administrativo local e capacidade. Retenção privada não significa resultados visíveis no painel. Continuação das abertas exige fonte sucessora válida; não fechar no corte. Telegram adiado.

Automação6b1eb25ee40481919897b8756ff0217a consultada somente em leitura: paused/is_enabled=false e escopo exclusivo D666, sem autorização paraD669. Não reativada nem substituída. Autonomia da sessão não garante execução posterior. Sem launcher Codex exposto, nenhuma execução Codex alegada.

Main anterior2a4b6139f6ba3709919454f68f5fa44ab24124d1 com CI49327185515/49327185406 SUCCESS. Esta atualização apenas documental precisa de CI própria no SHA exato; resultado posterior em #877. Nenhum motor, teste ou checker alterado. Sem ordem real, gasto adicional, aquisição de mercado, holdout, publicação, catálogo, escolha de estratégia ou alteração PAPER/perfil/serviços/timers/acesso. Custo adicional R$0,00.
