# Estado operacional — J3 D669 parcial / novos jobs indisponíveis / D666 preservada

Atualização: 15/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`. Issues #877 (contrato/execução), #809 (achados) e #875 (entrega funcional). Base desta atualização: `7c3e3d25eec6f7516890633a6d00528e96dd7f84`. Registro da retomada: #877 comentário `7735789690`; caderno #809 comentário `7735828219`.

## Marcos e limites preservados

**Implementação offline/paper** existente: o projeto **não está mais restrito à documentação**. Código integrado, validação técnica, publicação, aceite funcional/visual e aprovação financeira são estados distintos. J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada em 25/10/2026; não significa produto ou estratégia financeira aprovados.

Índice de governança: **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. São contratos existentes, não ativação: **nenhuma ordem real até gate live**, com autorização humana explícita e requisitos próprios. Esta jornada offline não autoriza chaves, acesso, configuração PAPER, serviços ou publicação.

Estado anterior D666 preservado byte a byte em [OPERATIONAL_STATE_D666_COMPLETE_20261214.md](OPERATIONAL_STATE_D666_COMPLETE_20261214.md), blob `16e27ad7422b8a00ab2a8f80c03e4c9ffaeb84b3`, commit `2a4b6139f6ba3709919454f68f5fa44ab24124d1`. O registro D669 com status ainda desconhecido permanece no histórico Git em `7c3e3d25eec6f7516890633a6d00528e96dd7f84`; a consulta terminal abaixo resolve essa indeterminação, não apaga a recusa anterior. Não apagar resultados negativos ou divergências registradas.

## Entrega comprovada D669

**Dois dos 12 cenários de controle sem reforço terminaram a janela anual e foram reconciliados: rompimento líquido adverse_first e favorable_first.** As métricas coincidiram integralmente, exceto o nome da hipótese intrabar; não são amostras independentes. SMA líquido adverse_first continua parcial, agora com checkpoint até **22/10/2026 03:05 UTC**. Bruto D669 ainda não preparado na última evidência válida.

**Duas cópias adicionais de resultados confirmadas no log terminal, uma por cenário concluído.** Primeiro snapshot `9ca24a7b93cdcd814a1205c20ff08740a5900fa460722f13be2d8b9e8d4457cd`, 766.290 bytes e 408 registros. Segundo snapshot `931d874db7d44f4759bed0308aaeb1326545c54ead56860363314d424ea82ca2`, 766.294 bytes e 408 registros. Total: **1.532.584 bytes / 816 registros**. Recibo de revisão/retenção `daee4fbb0723b9d5f97d5aca1072e7d081ff30691c8bb7f9c7e5c866fb46ba0a`. Cópias lógicas privadas na própria VPS, não backup externo ou integral, nem importação no painel. Nesta retomada foi lido o log terminal; não foi refeito o rehash dos arquivos privados.

Relatório detalhado: [J3_D669_MATCHED_CONTROL_20261214.md](J3_D669_MATCHED_CONTROL_20261214.md). Evidências originais: caderno #809 comentário `7706785759`; operação #877 comentários `7706577429` e `7707213056`.

| Rompimento líquido, por hipótese | Sem reforço D669 | Com3X D666 |
|---|---:|---:|
| Encerradas / abertas |359 /49|433 /49|
| Realizado total USDT |477.650504947918|-2110.406813789390|
| Não realizado USDT |-1117.890407330381|-8568.630822073491|
| PnL marcado USDT |-640.239902382463|-10679.037635862881|

Diferença sem3X menos com3X: +10038.797733480418 USDT, ainda com controle negativo. A única diferença de configuração é recovery=null, mas isso modifica exposição, saídas, ocupação e entradas subsequentes. Não interpretar como as mesmas operações com uma taxa retirada nem como aprovação de estratégia. Sem ROI/saldo de banca inventado, prova de liquidação/settlement ou sobrevivência Cross finita.

## Último job — término esclarecido; nenhum novo replay iniciado

Job **`59e478ec7a684e30bb69abf7d27187d8`**, antes queued/status desconhecido: consulta pelo mesmo canal autorizado retornou **completed, exit_code=0, output_truncated=false**. Duração reportada: **425.391s**. Não repetir esse job.

O log registra guardas `inactive 535`, retenção do segundo rompimento, recibo com dois snapshots, guardas `inactive 534` e CLI original líquida com orçamento452s. Ambos rompimentos permanecem `data_end` no cursor1795564800000 (25/11/2026 00:00UTC). SMA líquido adverse_first avançou ao cursor **1792638300000** (22/10/2026 03:05UTC), checkpoint **`f0f34fdfadb0431d1bfaa4fd5a07b68cd059424884e25fca435542061640731e`**. Footer `GUARDS inactive 0` e `D669_POST_RETENTION_DEFERRED_ORIGINALS_PRESERVED`: retenção posterior adiada, originais preservados. Não significa terceiro cenário concluído.

A recusa anterior de consulta por indeterminação de segurança foi real e continua registrada no histórico. A nova consulta resolveu apenas o estado desse job; nenhum transporte alternativo ou mudança de privilégio/serviço foi usado para contorná-la.

## Bloqueio atual e próxima ação autorizada

Tentativa readonly `vps_exec` retornou **blocked/exec_unavailable**; tentativa readonly `vps_start_job` retornou **blocked/job_unavailable**, sem job_id. `mcp_health` respondeu **ok/controlled_operations**. Logo, a leitura do job funcionou, mas a ferramenta não disponibilizou novas execuções. **Não há evidência de VPS caída, de falha do benchmark ou de obrigação de aguardar determinado horário.** A causa interna dessa indisponibilidade não foi diagnosticada. Não alegar execução em andamento, novos checkpoints, outra cópia ou preparação bruta nesta retomada.

**Próxima ação:** quando o canal autorizado disponibilizar execuções, verificar primeiro concorrência, worker/timers, orçamento real, runtime pinado e integridade das fontes/cadeias/summaries/snapshots; conferir o checkpoint atual, que pode mudar por outra sessão autorizada. Depois continuar **SMA e Squeeze líquidos** na CLI original com seus locks e guardas, preservar cada resultado e preparar o controle bruto pareado. Não repetir D666 ou rompimentos completos, não criar executor paralelo/residente nem abrir holdout. O retorno completed do59e elimina a necessidade de esperar seu término, mas não dispensa os guardas para a próxima execução.

Trabalho independente desta retomada: reconciliação do log terminal, conversão dos cursores UTC, conferência aritmética Decimal80 dos números transcritos, registro em #877/#809 e atualização documental coordenada. A aritmética fechou realizado/marcado/direções/decomposição e totais de bytes/registros; não é novo rehash da fonte privada nem nova validação completa do motor. Nenhum código de motor, teste ou checker alterado.

## Sequência de execução e pontos comprovados

A retomada anterior cujo chat falhou havia executado trabalho real: job `dd51e3e8cc9c43afbbaeab70dd1032f2` exit0 concluiu fonte líquida49/49, pareamento integral e primeiro checkpoint. O diagnóstico `a9e8f5f0238d466f9f5d5aa0d494f1f2` exit0 confirmou runtime limpo, fonte existente, worker inativo e ausência de outro admin. Não repetir preparação.

`fc058e4387294353981c9324c8eb3905` exit0,573.247s: CLI original com600s completou primeiro rompimento e avançou favorable_first até1788604500000/checkpoint5f118e7aa1a1084eb84672a8185797fe46ca113e5cec71c5562acf3b15c30cdd. Retenção adiada por workeractivating/orçamento0, originais intactos.

`05f4f7f1f6984a19b19937cc4d053ba8` exit0,287.299s: guardas396/393s, retenção comprovada do primeiro resultado e CLI limitada313s. Concluiu segundo rompimento e avançou SMA líquido adverse_first até1773212700000, checkpointb2d2beeaf0888341001e86543fc08f4fa137e640b20f7e4dbe3709d0883f88cc. Footer workerinactive/orçamento0 adiou segunda cópia pela janela real; não houve perda ou encerramento artificial. **Esse cursor foi superado pelo59e**, conforme seção terminal acima.

Auditorias readonly `c6689e3e2e274300ae0f717c99c11083` e `5456788a7f2d45f9b5f047dc1c2bd105`, exit0:53 checkpoints por rompimento, resumo reconstruído idêntico, contagens/fluxos/saldos de posições abertos e fechados/direções com Decimal80; nenhuma escrita/replay nesses diagnósticos. Primeiro relatório privado de retenção/comparação `comparison-net-f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58.json`, digest f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58.

## Pins, fontes e reprodução

Base privada `/home/cia-probe/agent/d666-candidate-6iqc3pgs`. Última verificação de runtime repo limpo: `8c3ad959e468cd1538c844aecb9c0a96f5059645`; workspace D669 research-d669/d660-d669-net. Snapshots D669 em research-d669/verified-result-snapshots. CLI original scripts/run_j3_cross_benchmark_d660, sem mudar código congelado. Não houve nova inspeção do checkout privado nesta retomada.

Política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`; config D669 líquida `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, config bruta preparada `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f` (não implica fonte bruta preparada ou execução). Plano original `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829` continua execution_requested=false; consentimento de sessão separado, não pedido do catálogo.

Contrato líquido D669 `79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241`; manifesto `c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f`; prova de igualdade exata `6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858`.49 SQLite,5.130.720 barras e79.481 sinais pareados com D666, não operações. Rehash/identidade/integridade verificados na execução anterior, não repetidos nesta consulta. Período25/11/2025–25/11/2026UTC fim exclusivo,49 ativos eBTC,1USDT/50x, quatro parciais1,5/3/5/10% ×25%, sem stop; líquido5,5bps/fill,3bps slippage e funding observado conforme modelo.

Guardas originais de collection_budget(720), própria unidade comprovada por cgroup, worker/timers/concorrência e owner non-root preservados. Locks de coordenação D666/D669 e locks de origem/workspace na CLI. Somente funções de guardas do coordenador b195faf1f1c1634775d5c164c0ea045551cd10b6, nunca seu main para D669. Reconstrução e direção reutilizam funções puras do D670 blob59b9e6b7364dbc21a3f4caeb876433e81acd685b, obtido do merge544db5887c6dd8a2e77529fd66fb83f7b438ccea; não usar cópia local antiga divergente. Retenção D669 tem esquema próprio explícito, escrita exclusiva/readback e reserva2GiB, não importação D668.

## D666, produto e pendências preservados

D66612/12 concluída,12 snapshots/11.394.216 bytes/5.076 registros alternativos, recibo final `8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6`. Fonte98 SQLite e12 cadeias/ledgers reconciliadas anteriormente. Ver [J3_D666_RESULTS_20261214.md](J3_D666_RESULTS_20261214.md) e histórico preservado. Todas famílias/modalidades D666 negativas no PnL marcado; nenhuma escolhida. As respostas antigas conflitantes SMA511/43 e422/43 continuam preservadas e não corroboradas pelos originais525/42; causa do transporte não estabelecida.

Importação integral D668 exige painel D667 selecionado/compatível, aceite visual, gate administrativo local e capacidade. Retenção privada não significa resultados visíveis no painel. Continuação das abertas exige fonte sucessora válida; não fechar no corte. Telegram adiado. `cia_release_status` retornou collector inactive/Result success,1 pedido de preparação,1 de publicação, publication_executor_installed=false e administrator_approval_required=true; essa leitura não comprova seleção D667, importação ou aceite visual.

Última leitura registrada da automação6b1eb25ee40481919897b8756ff0217a: paused/is_enabled=false e escopo exclusivo D666, sem autorização paraD669. Não reativada nem substituída nesta retomada. Autonomia da sessão não garante execução posterior. Sem launcher Codex exposto, nenhuma execução Codex alegada.

CI da base documental `7c3e3d25eec6f7516890633a6d00528e96dd7f84` consultada nesta retomada: workflows49343812606 (Validate documentation and Python) e49343812450 (PAPER mobile browser QA), ambos completed/success. Esta atualização documental precisa de CI própria no SHA exato; evidência posterior em #877. Nenhuma ordem real, gasto adicional, aquisição de mercado, holdout, publicação, catálogo, escolha de estratégia ou alteração PAPER/perfil/serviços/timers/acesso. Custo adicional R$0,00.
