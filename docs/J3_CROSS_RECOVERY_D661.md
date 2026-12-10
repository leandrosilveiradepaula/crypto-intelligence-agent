# D661 — recuperação 3X e solicitação de benchmark offline

PO 10/12/2026, #875/#877: concluir desenvolvimento primeiro, sem benchmark de mercado. D660 integrado código-only em 9c11caf25453998b86d8ff498e66a16ba1196d3c; 32 testes registrados e CI verde. D661 estende a mesma conta Cross, não um segundo motor.

## Contrato de recuperação

Configuração opcional `recovery: {"multiplier":"3","post_stop_price_pct":"5"}` (5% é EXEMPLO de fixture, não escolha do PO); stops iniciais [null], multiplicador parametrizado, stop posterior explícito obrigatório. Sem reforço por queda arbitrária, sinal novo no relógio causal da fonte, somente mesma direção e ciclo com resultado negativo no preço de execução, uma vez, com reserva e manutenção conjuntas. Quantidade adicionada em fração da inicial, saldo e média ponderada pelos lotes remanescentes. Reforço não credita caixa nem apaga perdas; taxas/slippage proporcionais ao nominal de entrada e saída, funding assinado no mark, preço médio distinto do break-even líquido do ciclo. Parciais normais antes do reforço; depois, stop percentual do preço do reforço e fechamento integral no zero do ciclo, sem metas antigas. LONG/SHORT simétricos. Gaps podem impedir zero exato; modelo contínuo de preços e quantidades fracionárias, sem tick/lot real de cada símbolo nesta etapa. Limites D660 de stress e dados permanecem; não alegar liquidação real ou retorno garantido.

## Fluxo

Tela laboratório: modo normal ou 3X, parâmetros explícitos, salvar configuração congelada, consultar resumo, solicitar execução após confirmação. API separada POST same-origin, desligada por padrão, recibo imutável vinculado a hash da configuração e política, idempotente. A solicitação **não inicia processo**; não confundir com execução. Worker separado `scripts.run_j3_cross_benchmark_worker_d661` requer opt-in explícito posterior ao aceite, identificador de draft e source privada existente, bloqueio por fila, slice 180–900s, preparação/replay pelo CLI D660, checkpoint e resumo durável; nenhuma execução automática ou serviço publicado nesta versão candidata. Coordenador só aciona em janela que não interfere com coleta. Ainda falta provisionar e integrar despacho automático separado com a política de agenda e backup; não instalar serviço dentro do painel. Nenhum benchmark de mercado nesta entrega.

## Validação

Fixtures de LONG/SHORT, 100→80 a50x com 1+3 USDT, recuperação bruto/líquida, stop/gap, margem insuficiente, funding, parciais, checkpoint, ordem intrabar, configuração e recibo, worker mock. Testes e CI devem passar no SHA exato antes da integração. Gate visual/TTY e backup coordenado permanecem. Perfil PAPER ativo, risco runtime e Telegram inalterados; adaptação Cross PAPER permanece pendente. Não enviar ordens reais, alterar perfil, abrir reserva ou gastar. 
