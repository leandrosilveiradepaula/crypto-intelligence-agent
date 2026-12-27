# PAPER — confirmação de marca em deltas do ticker

## Problema e limite da evidência

O ticker público Bybit transmite snapshots e deltas. Em um delta, a ausência
de um campo significa que seu valor permanece inalterado segundo a
[documentação da Bybit](https://bybit-exchange.github.io/docs/v5/websocket/public/ticker).
O relógio anterior exigia o reenvio explícito de `markPrice` para risco PAPER.
Assim, uma sequência contínua de deltas sem alteração da marca podia ser
recusada mesmo com o estado do ticker atualizado. Esta é uma causa possível
para faltas de marca, não uma prova de que explica todas as recusas observadas.

## Alteração candidata

Para avaliação de risco na admissão e no preenchimento PAPER, aceitar também
um estado inalterado confirmado pelo próprio livro de ticker, na mesma sessão
reconhecida por ACK, desde um snapshot ou marca explícita. Cada intervalo entre
mensagens por símbolo deve caber no limite de frescor do consumidor, de no
máximo três segundos. O estado atual precisa ser o objeto aceito pelo livro;
duplicatas, interrupção, desconexão, troca de sessão, timestamp futuro ou
expiração invalidam ou não renovam a confirmação. Depois de uma lacuna só uma
nova marca explícita ou snapshot volta a estabelecer a sequência.

O contador de sequência publicado é transversal e não comprova que todas as
mensagens de um símbolo foram emitidas pelo provedor. O fluxo ordenado recebido
e os limites de tempo detectam desconexões e lacunas observáveis, mas não
provam ausência de perda anterior à entrega pelo provedor. Este é um limite da
evidência, não uma confirmação independente do preço atual.

O relógio da última marca explicitamente recebida permanece inalterado. Stops,
saídas e o relógio causal existente para gestão de posição não são alterados.
Não são adicionadas requisições de rede, ordens reais nem dados persistentes.
A correção altera apenas o cálculo de risco para novas admissões/fills PAPER;
posições simuladas existentes continuam incluídas na avaliação da exposição.
A confirmação de marca não modifica a política de profundidade do livro usada
para decidir se uma entrada ou preenchimento simulado é executável.

## Verificação e situação

Testes locais sintéticos cobrem sequência contínua, objeto divergente, timeout,
reconexão, fronteira mais restrita, troca de livro, posição PAPER existente,
integração dos supervisores e regressões de stops. Falhas continuam fechadas
quando não há prova válida. Os testes não comprovam funcionamento na VPS,
saúde da coleta N50, continuidade de 24 horas ou recuperação integral. Validar
a instalação e os contadores reais separadamente, sem divulgar dados privados.
