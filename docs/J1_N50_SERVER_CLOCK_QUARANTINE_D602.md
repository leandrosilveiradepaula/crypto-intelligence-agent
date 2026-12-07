# D602 — continuidade N50 diante de um timestamp isolado inválido

07/12/2026: a sessão N50 01:59:31 UTC recebeu ACK e 55 frames, nenhum
fechamento confirmado, e terminou em ws_server_clock_invalid. O fallback
desligou WS e rotação, mas N2 recusou catchup >48h sem GET. D384 local
13:35 UTC restaurou os timers e revalidou a época existente (#788);
não provou a causa específica do relógio nem corrigiu o parser.

Correção: manter a validação estrita inalterada. Somente o supervisor
owner N50 de 50 membros, sem callback, com opt-in explícito, pode
descartar um snapshot rejeitado pelo relógio **antes de qualquer escrita**.
Valida estrutura integral, membro, lançamento, idade do escopo, UTC,
confirm, OHLC/decimais, quantidade/duplicatas de rows e demais relógios.
Classifica ahead até 1000ms ou stale >30s até a janela de 120s.
Limites são de **descarte**, jamais tolerância para admitir preço.
No máximo três frames descartados por lease, inclusive reconexões;
quarta rejeição ou erro estrutural/extremo continua fail-closed.
Os counters ahead/stale passam pelo supervisor e projeções owner.
Nenhum timestamp corrigido, candle fabricado, socket adicional,
ampliação de deadline, GET ou alteração de ordens/PAPER.
A evidência de 50/50 continua dependente de 50 closes válidos;
o contrato D324 de hora parcial permanece separado.

Aceite: casos ahead e stale com posterior 50/50, padrão estrito,
limite persistente, corrupções e skew extremo, sem callback,
propagação cache/owner, regressões WS e CI. Não assumir que a falha real
se enquadra na faixa limitada, pois o log anterior não separou causas.
Publicação futura coordenada e revisão administrativa do SHA exato,
sem reexecutar ranking nem tocar histórico/contrato D549.
