# Estado operacional — J3 D666 / D670

Atualização: 14/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`.

## Marcos preservados e continuidade

**Implementação offline/paper** existente e pesquisa em andamento; este projeto não está restrito à documentação. Código integrado, validação técnica, publicação do produto, aceite funcional/visual e aprovação financeira são estados distintos. Nenhuma ordem real está autorizada por este documento.

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada como concluída em 25/10/2026. Esse marco não significa motor, produto ou estratégia financeira aprovados.

Histórico integral anterior: [OPERATIONAL_STATE_HISTORY_20261214.md](OPERATIONAL_STATE_HISTORY_20261214.md), blob `459e0601120636c40ce70761dabb38d7a04d38d5`. Estados intermediários preservados nos commits `3c2e55e0c93edb738e1c40fac8c8aef9fb13a773` (sete resultados) e `d57405dd513db5f16e24d10cf2c52005b3f42251` (oito summaries, antes das reconciliações posteriores). Não apagar histórico, originais ou resultados negativos.

## Jornada e tarefa atual

Concluir os 12 cenários D666 de retorno e reforço único 3X, guardando todos os resultados. Issues #877 (execução/contrato), #809 (caderno), #875 (entrega funcional anterior).

**9/12 cenários completos e 9 snapshots verificados:** líquido6/6, bruto3/6. Total **9.247.575 bytes e4.028 registros entre cenários alternativos**, não operações únicas. Processar a janela anual não significa encerrar todas as posições. Cópias lógicas privadas na mesma VPS, não backup externo nem base integral.

Último replay **`437e48286b0c4a6db39725438d6f2909` terminal exit0**. A saída reconsultada confirmou `D666_PROGRESS gross 3 6`, `POST_REPLAY_GUARDS 720 612.04 inactive`, novo snapshot SMA bruto e `GROSS_SNAPSHOT_COUNT 3`. Essa prova substitui a leitura preliminar de retenção pendente. Job de retenção separado `2b3a5b443955409c94beef6049695800` retornou job_not_found, não é prova de execução nem motivo para duplicar a cópia já comprovada. Diagnóstico read-only posterior `ef1a4dece9fd4c53b162f3e74bda37f5` exit0, orçamento720, sem mutação. Não há replay comprovadamente ativo nesta atualização; reconsultar jobs/guardas antes de atuar.

Novo SMA bruto adverse_first summary `b533f78e6ed090d9c5ce6ade493d4a8c4c3fcadf939dee3b501a481befa7b7492`; snapshot `bfb71e2e9fabde439c1ad360f910186d8c58d559c7d3e5f0a3d9959009d31f85`,1.240.793 bytes/554 registros. Próximo SMA bruto favorable_first tem cursor `1771817400000` e checkpoint `dc49bc8feede8a3524ece195ccb46cd7397972c388885eb3414d144fad613b5bd5`.

**Próxima ação autorizada:** conferir #877, jobs e guardas reais. Sem concorrência e com orçamento suficiente, retomar o coordenador original no mesmo workspace/runtime a partir desse checkpoint. Restam SMA bruto favorable_first e os dois Squeeze brutos. Após cada fatia terminal, guardar novos resultados com D670 e registrar evidências. Não repetir os nove cenários prontos, não inventar espera de24h, não iniciar D669 antes de12/12.

Registro atual: #809 comentário `7703141681`, continuidade #877 comentário `7702272693`. Retenção anterior/auditoria #809 `7702645678`; decomposição dos custos `7702746847`. Os comentários e este arquivo são índices; digests e JSON privados preservam a precisão integral.

## Resultados reconciliados

Valores em USDT, arredondados apenas na tabela. Realizado total inclui fluxos dos ciclos ainda abertos; não realizado usa marca no corte. Marcado não deduz custos de saídas ainda não executadas. Modo não vinculante não inventa saldo/ROI de carteira.

| Estratégia / modalidade | Encerradas | Abertas | Realizado total | Não realizado | Total marcado |
|---|---:|---:|---:|---:|---:|
| Rompimento, líquido |433|49|-2.110,406814|-8.568,630822|-10.679,037636|
| SMA20/50 + Pivot + BB + RSI/FR, líquido |521|42|+2.502,696117|-2.851,260416|-348,564298|
| Bollinger Squeeze, líquido |212|22|+766,016632|-966,825213|-200,808582|
| Rompimento, bruto |409|49|+2.696,531250|-8.573,681810|-5.877,150560|
| SMA20/50 + Pivot + BB + RSI/FR, bruto adverse_first |511|43|+2.581,468750|-2.763,319546|-181,850796|

Cada família líquida e o rompimento bruto têm métricas iguais entre as duas ordens intrabar, não amostras independentes. O SMA bruto tem554 admissões,213 reforços,511 encerradas positivas e43 abertas; fechado+2496.718750000000, realizado+2581.468750000000, não realizado-2763.319545735013, marcado-181.850795735013. LONG211 fechadas/27 abertas, marcado-177.265870193075; SHORT300/16, marcado-4.584925541938. Custos zero, alocações acumuladas1193. Acerto das encerradas não representa resultado do conjunto.

SMA líquido tem563 admissões/224 reforços; rompimento líquido482/288, bruto458/269. Custos alteram a condição de reforço e a trajetória; não atribuir toda diferença ao débito de encargos nem transformar retorno sobre alocações em ROI de banca. Nenhuma configuração escolhida/promovida.

Rompimento bruto adverse summary `2ca5d407c886247a72fbb2b32b8b7d5cbe82799f4fef294224d0350df0ea3723`, snapshot `51032c7ba88e16af32d82444e089e1e9cfe735b0b39d6ec72ba447125ef61417`. Favorable summary `0d6e1c7e289a7afdd1b7a8019a85adf644c89f427b31cb23c1b129c8898174b1`, snapshot `38c4b1e01f64ee0db4c53c99b997ab863ef0f0c5c1e9a87cf2c4f2055bde6625`. O oitavo snapshot foi guardado/verificado no job `b7a673fd952a4812833e5e2cb8fb973f` exit0; o nono no job437e acima. Originais, observações, checkpoints e fills intactos.

## Auditoria aritmética e funding

Job `b7a673fd952a4812833e5e2cb8fb973f` exit0: recálculo independente de12 registros abertos de maior perda, três por cada um dos quatro cenários adverse_first então completos. Nove SQLite verificados por hash/integridade/identidade,11.845 eventos de funding conferidos. Sinais/preços causais de entrada/reforço, conservação de quantidade, preço médio ponderado, parciais, taxas/slippage, funding antes de saídas/reforço do mesmo candle e marca final reconciliados com Decimal80/half-even12. Nenhuma divergência na amostra. Relatório privado/readback `0c976813b38b82c911670d48f40e303c4da5e1bd3a8dee7610a980160b7030ce`, schema `d666-independent-tail-audit-v1`.

Isso verifica aritmética e ligação à fonte local congelada, não todo o motor, qualidade externa integral, liquidez executável, settlement da corretora ou sobrevivência Cross finita. A amostra de cauda é controle de qualidade, não licença para excluir ativos/perdas retrospectivamente.

Rompimento líquido: taxas71.159300781250 + slippage38.814164062500 =109.973464843750; funding líquido debitado4884.886473945640; encargos4994.859938789390. PnL de preço da própria trajetória com custos antes dos encargos=-5684.177697073491; diferença de preço vs trajetória bruta=+192.972862432015. Identidade contábil:192.972862432015-4994.859938789390=-4801.887076357375, a diferença líquido menos bruto. Não é experimento causal de retirar somente funding. Na amostra, AKE SHORT acumulou débito modelado4871.005572401383 em867 eventos, não cobrança real comprovada.

## Integração e validação

D670 PR#884 integrada somente código: merge `544db5887c6dd8a2e77529fd66fb83f7b438ccea`, tree `fb5a00e129b88f75d1add3a8b8f64dbf7c0ea17c`; head `c6a840a06457ccde3553904f760ff415d4f09540`, branch `chatgpt/d670-incremental-research-retention`. CI desse head49295970376/49295970646 SUCCESS, revisões6331438091/6332177476 e zero threads. Não é revisão independente, aceite visual/financeiro ou publicação.

A compactação documental posterior gerou falhas: commit3c2e55e omitiu J0/#1 no índice, corrigidos emd57405dd. Nesse d574, validação básica/sintaxe passaram, mas workflow49310681274 falhou na suíte unitária documental; browser49310681240 SUCCESS. A leitura do job Windows151727086195 apontou ausência da descrição explícita "Implementação offline/paper". Esta atualização restaura o estado factual acima, sem alterar teste/checker ou motor. A recuperação do arquivo de teste citado pelo conector retornou404; não alegar inspeção completa do teste. CI do novo commit precisa ser conferida: correção textual não equivale a suíte aprovada. Verificação local anterior dos marcadores foi direcionada; checkout integral local indisponível por DNS, não alegar testes gerais locais.

Arquivador `scripts/archive_d666_completed_research_d668.py`, blob `59b9e6b7364dbc21a3f4caeb876433e81acd685b`. `snapshot --mode net|gross --confirm-incremental-result-snapshot`: reconstituição do ledger original, contratos/política/manifesto/cadeia/summary verificados, escrita exclusiva atômica, reserva2GiB, readback/idempotência e conservação LONG+SHORT. Importar loader do runtime original, não motor de main. Não altera catálogo ou dispara replay.

## Pins, contrato e concorrência

Runtime `8c3ad959e468cd1538c844aecb9c0a96f5059645`; política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`. Config bruto `e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928`, líquido `6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943`.

Coordenador `scripts/continue_j3_return_research_d666.py`, commit `21095e5b8a097eb772b6a86595629034c805a952`, blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`. Mesmo workspace privado/owner não-root e canal autorizado; runtime/cgroup/locks/fontes/config/worker/timers revalidados. Excluir da concorrência somente a própria unidade admin comprovada. Fatias até600s, timeout externo780s; nenhum executor paralelo. Argumento120 inválido de collection_budget foi corrigido para720 dentro do contrato; não relaxar guardas.

Contrato49 ativos mais BTC,25/11/2025 a25/11/2026 UTC fim exclusivo, fontes já coletadas. Pesquisa não vinculante, referência1USDT/50x, reforço único3X por novo sinal de mesma direção durante ciclo negativo, sem stop ou zeragem compulsória. Alvos1,5/3/5/10% de preço,25% cada, rearmados após reforço; líquido5.5bps/fill,slippage3bps,funding observado de abertura conforme modelo. Ver `J3_RECOVERY_RETURN_D666.md` e JSON originais.

Diagnósticos RO `c321f40eb2e448d89ff6ae6cb536b6a2` e `a148b18d1f694eacb6026c2e089c93ab` exit0: timer worker **active/enabled desde12/12/2026 12:58:11 UTC**, não desligado como se supunha; ciclo14:25:50–14:25:52 exit0 depois inativo. Nenhum timer modificado. Tentativas b42ec52b/8a0af357 deferiram sem avanço;73b63a4a concluiu oitavo summary. Journal negado ao owner, sem contorno/ampliação. Status de serviço não prova pesquisa executada. Detalhes históricos emd57405dd e#877.

## Pendências e limites

Restam três cenários brutos. D669 sem reforço PREPARADO, não executado: plano `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829`, config líquido `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, bruto `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f`; única mudança intencional recovery:null. Iniciar depois de12/12 e prova de equivalência das demais condições. Grupos históricos reforçados/não reforçados não estabelecem causalidade.

D668 integrada `d03dd51cb4cd79198ec48c036c86a98ae0c65899`; importação integral exige12/12 e painel D667 selecionado/compatível. Aceite visual/gate administrativo local ainda pendentes. Retenção privada não significa resultado já visível no painel. Telegram adiado.

Rotina agendada observada com requires_user_action=true e resultado vazio, execução `c32267c7-b5ac-8324-8d2b-673ccf111689`; ação faltante não informada. Não reativar cegamente nem criar substituta. Autonomia interativa não prova continuidade fora da sessão.

Sem ordem real, gasto adicional, publicação, alteração PAPER/perfil/serviços/timers/acesso, abertura de holdout, nova coleta ou escolha de estratégia. Custo adicional R$0,00.
