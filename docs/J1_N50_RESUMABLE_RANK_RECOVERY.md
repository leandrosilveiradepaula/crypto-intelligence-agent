# Recuperação N50 com reaproveitamento de candles

O ranking de 24 horas pode receber `10006` depois de já ter validado dezenas de contratos. Antes, uma nova tentativa descartava esses resultados e repetia todas as consultas. Esta alteração permite, com opção explícita na rotação regular ou em uma recuperação sucessora revisada, reutilizar em memória os candles já validados para a mesma hora UTC. Os catálogos anterior e posterior continuam sendo consultados e comparados novamente; nenhum ticker móvel substitui o cálculo de volume das 24 velas fechadas.

O processo aguarda 60 segundos depois de `10006` e realiza no máximo duas tentativas adicionais, respeitando o orçamento de GETs e a janela da hora. Rejeições de região, dados inválidos, alteração da hora ou divergência de catálogo não são repetidas. O ponteiro ativo só muda depois de uma captura completa e das validações já existentes. O cache não é persistido e não altera o diário nem envia ordens.

O consumo real e a classificação do provedor continuam desconhecidos até uma execução em rede. Os testes locais usam respostas simuladas e não demonstram que a Bybit aceitará a recuperação ou que a coleta está instalada. A rotação normal conserva sua janela original; uma recuperação exige sucessor revisado e janela estendida. Sem a opção explícita, o comportamento anterior não muda.
