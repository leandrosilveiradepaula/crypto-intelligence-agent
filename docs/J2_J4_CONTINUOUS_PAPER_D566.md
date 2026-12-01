# D566 — preparação causal da coorte e trailing PAPER contínuo

## Escopo e decisão
D565 foi integrado em `cedd92edc86d37a7504876376c3105287ad4bc11` (CI Linux/Windows e navegador verdes). Não foi publicado na VPS. D566 continua a issue #796 em uma jornada integrada J2/J4/J5, sem modificar a coleta histórica, o perfil ativo, o sizing ou o motor anual congelado D555.

A leitura anterior de PAPER informou 50 fechamentos, 1200 candles REST e 767834 callbacks de ticker, mas não confirmou a pesquisa concluída da coorte. A causa operacional precisa de auditoria do recibo e arquivos reais; tentativa de job owner retornou blocked/job_unavailable. Não atribuir a ausência de entradas a um filtro, falta de oportunidades ou latência sem evidência.

## J2: trabalho causal limitado
O caminho D462 reabria e decodificava o mesmo arquivo REST para cada símbolo. D566 carrega o arquivo uma vez e lê os recibos WS em uma transação SQLite somente leitura, preservando as verificações de 50 símbolos, identidade, hora, lançamento, payload e atraso de 3s. Nenhuma flexibilização do gate. A tentativa REST/WS rejeitada tem intervalo mínimo de um segundo para a mesma coorte, sem atrasar a prioridade das saídas e fills pendentes. Motivos de rejeição são códigos permitidos, sem exportar recibos privados. O wrapper de símbolo único mantém o contrato anterior. Não há medição de velocidade na VPS nesta entrega.

## J4: trailing de longa duração
O replay legado de RUNNER2 continua sendo o padrão e permanece limitado a 256 ticks. O novo modo explícito continuous_checkpoint_v2 utiliza checkpoint SQLite de tamanho limitado: primeira observação, extremo favorável, última observação, gatilho imutável, contadores e digest encadeado. Não armazena o replay bruto completo e não reconstrói preços ausentes. Verifica identidade da posição, política, saldo e estado, com Decimal. Observações após lacuna são contabilizadas; a retomada depende de preço novo e fresco, nunca de preço inventado. O stop fixo e as parciais mantêm prioridade. Um gatilho persistido sobrevive à falha anterior à reserva; novo tick fresco permite continuar pela reserva AUTO4 existente, sem fabricar fill ou duplicar saída. Política congelada no plano de abertura; nenhum retroajuste em posições existentes. Habilitação exige residual positivo exatamente igual ao piso, depois de todas as parciais confirmadas. Distância e ativação configuráveis em bps do preço. Ausência de política mantém comportamento legado. Não há migração automática do journal.

## J5: configuração e visibilidade
Checkbox opt-in, validação exata de distribuição e campos de ativação/distância. Salvar exige ação explícita; laboratório não envia alteração do perfil. Leitura do painel distingue saída residual, alvo e stop; checkpoint indisponível ou antigo não implica proteção. O backtest curto de saídas fixas não simula esse trailing. O estudo anual continua congelado, separado.

## Aceite e limites
Testes candidatos: uma leitura do arquivo e uma conexão para coorte 50, igualdade ao contrato unitário, rejeições de recibo, throttle; checkpoint após mais de 256 ticks, igualdade com replay no trecho comum, gaps, reinício, digest, proteção contra duplicação, SHORT/LONG, opt-in, rejeição de residual incompatível e navegador. Execução de CI e revisão no SHA exato precedem merge; resultado de teste não presumido. Implantação PAPER é gate separado, condicionada a segurança do estado, escopo autorizado e execução disponível. Sem ordem real, taxa nova, alteração de perfil ou conclusão financeira.

## Correção de portabilidade da CI

Head inicial 1729d70894237b851a8c212799a2f8a7444ea610: Linux e browser aprovados; Windows falhou exclusivamente no cleanup de `test_policy_and_digest_mismatch_fail_closed`, WinError 32, porque o context manager SQLite confirma/reverte a transação, mas não fecha a conexão. Corrigir a fixture com `contextlib.closing`, preservar o teste de digest adulterado e executar a CI completa novamente. Sem modificar o comportamento de produção. Em 01/12 14:17 UTC, health e leituras de status VPS OK, túnel/broker ativos, zero restarts, consulta do job anterior OK; a execução owner anteriormente bloqueada ainda não está comprovada disponível.

## Integração concluída

Main c055105fe841b6dfa820d79f5bfaea6607e8ada3, tree f211839dfffd443cec4ea8fdd28301f2ea16f313, head corrigido b0d1c3588e9355b8b0d3659e047c51fc35243de2, revisão 6133655656 e CI 46666074042/46666074161 SUCCESS. D567 prepara disponibilização sem restart do motor. Não afirmar instalação ou diagnóstico real antes de recibo operacional.
