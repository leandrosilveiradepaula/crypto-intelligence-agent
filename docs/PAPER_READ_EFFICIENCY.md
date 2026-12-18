# Leitura eficiente dos resultados PAPER

O painel calcula resultados a partir dos registros existentes. Na leitura em
lote, a posição era reprocessada duas vezes antes de calcular o resultado. A
leitura agora devolve também o saldo imutável validado durante a primeira
reprodução. O resultado financeiro usa esse mesmo saldo, sem cache entre
requisições e sem alterar o diário ou o esquema de dados.

A comparação com a leitura individual mantém os resultados iguais. Os testes
também verificam que um índice de posição corrompido continua impedindo o
resultado e que uma posição é reproduzida uma vez por leitura em lote.
Transações independentes entre diários e a ausência de verificação de funding
continuam explicitadas pelos contratos existentes.

Essa alteração elimina trabalho repetido, mas ainda precisa ser medida com
um histórico representativo para quantificar qualquer redução de tempo. Código
validado em testes não significa instalação no painel utilizado pelo operador.
