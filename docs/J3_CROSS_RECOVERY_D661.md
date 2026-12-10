# D661 — recuperação 3X e solicitação de benchmark offline

PO 10/12/2026, #875/#877: concluir desenvolvimento primeiro, sem benchmark de mercado. D660 integrado código-only em 9c11caf25453998b86d8ff498e66a16ba1196d3c; 32 testes registrados e CI verde. D661 estende a mesma conta Cross, não um segundo motor.

## Contrato de recuperação

Configuração opcional `recovery: {"multiplier":"3","post_stop_price_pct":"5"}` (5% é EXEMPLO de fixture, não escolha do PO); stops iniciais [null], multiplicador parametrizado, stop posterior explícito obrigatório. Sem reforço por queda arbitrária, sinal novo no relógio causal da fonte, somente mesma direção e ciclo com resultado negativo no preço de execução, uma vez, com reserva e manutenção conjuntas. Quantidade adicionada em fração da inicial, saldo e média ponderada pelos lotes remanescentes. Reforço não credita caixa nem apaga perdas; taxas/slippage proporcionais ao nominal de entrada e saída, funding assinado no mark, preço médio distinto do break-even líquido do ciclo. Parciais normais antes do reforço; depois, stop percentual do preço do reforço e fechamento integral no zero do ciclo, sem metas antigas. LONG/SHORT simétricos. Gaps podem impedir zero exato; modelo contínuo de preços e quantidades fracionárias, sem tick/lot real de cada símbolo nesta etapa. Limites D660 de stress e dados permanecem; não alegar liquidação real ou retorno garantido.

## Fluxo

Tela laboratório: modo normal ou 3X, parâmetros explícitos, salvar configuração congelada, consultar resumo, solicitar execução após confirmação. API separada POST same-origin, desligada por padrão, recibo imutável vinculado a hash da configuração e política, idempotente. A solicitação **não inicia processo**; não confundir com execução. Worker separado `scripts.run_j3_cross_benchmark_worker_d661` requer opt-in explícito posterior ao aceite, identificador de draft e source privada existente, bloqueio por fila, slice 180–900s, preparação/replay pelo CLI D660, checkpoint e resumo durável; nenhuma execução automática ou serviço publicado nesta versão candidata. Coordenador só aciona em janela que não interfere com coleta. O despacho automático candidato seleciona somente drafts com recibo, uma fatia por vez, respeitando timers e serviços reais de coleta/backup. Cada fatia registra início e resultado exclusivos; erro, ausência de avanço ou interrupção sem recibo bloqueia repetição automática. O operador pode retomar explicitamente após inspeção. O timer e serviço candidatos separados, sem rede e com escrita restrita ao arquivo de pesquisa, não estão instalados; publicação e backup compatível continuam sob gate. Nenhum benchmark de mercado nesta entrega.

## Risco PAPER compartilhado

D629 estendido no mesmo gate de admissão e preenchimento: opção `cross_maintenance_bps` explícita, calcula reserva maior entre margem inicial pro rata e nominal atual/alavancagem por posição; manutenção conjunta sobre nominal marcado, fluxo realizado sem deduzir reserva, patrimônio conservador com custos e reserva de funding. Sem limite de perda pela margem inicial, sem liquidação isolada, sem fechamento compulsório de posição por hipótese não verificada. Campos anteriores compatíveis; se MMR não for informada, orçamento de referência legado não estima manutenção. Perfil atual e saídas protetoras não mudam. A interface de carteira expõe hipótese opcional e aviso de Cross. Não afirmar risco real da Bybit.

## Validação

Fixtures de LONG/SHORT, 100→80 a50x com 1+3 USDT, recuperação bruto/líquida, stop/gap, margem insuficiente, funding, parciais, checkpoint, ordem intrabar, configuração e recibo, worker mock. Testes e CI devem passar no SHA exato antes da integração. Gate visual/TTY e backup coordenado permanecem. Perfil PAPER ativo, risco runtime e Telegram inalterados; adaptação Cross PAPER permanece pendente. Não enviar ordens reais, alterar perfil, abrir reserva ou gastar. 

### Evidência de desenvolvimento

Job 1289c0072537439795e595a36ebddf5e exit0, SHA 888a1f6573d1bdcb0adf30b4d55d2c158f605423, 26 testes PASS. Job 79c5dd73bf674c8a992546a809550369 exit0, SHA d13727ef4bae15b7a55dd11eb536fc4cc578f5cd, tree 031f58ed6243622917fec87cad6e52fbabbbdc87, 62 testes PASS (inclui D629/D452/risk gate). Nenhum benchmark de mercado. CI completa/navegador e publicação ainda pendentes. As configurações e checkpoints de pesquisa são mantidos em diretório privado; backup diário PAPER atual preservado, não cobre o novo arquivo anual. O gate de pesquisa permanece desativado.

### Integração e seleção D662

D661 integrada em c3726397; CI final 48626734998/48626735059 SUCCESS. A adaptação de admissão Cross está em código oficial mas ainda não selecionada na VPS. D662 pacote coordenado em docs/D662_CROSS_RELEASE.md; não publicar sem gate, nem iniciar pesquisa antes do aceite.
