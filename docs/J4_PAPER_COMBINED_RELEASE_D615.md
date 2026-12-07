# D615 — publicação única das duas correções do motor PAPER

D610/D609 não foi instalado. Em 07/12 o usuário autorizou continuar a
entrega funcional. D613 resolve a tentativa de reinserir posições
históricas D502 na recuperação quando há posição nova do mesmo ativo.
D608 já integrado recupera warmup REST parcial dentro da mesma coorte/hora.
D614 maintenance pin c5b71d61f327fdb9cc1ff9740988055263f364e0,
tree 094830723684ed7d4c8177383b692808fa4655ae, base D609 não instalada,
por sua vez baseada exatamente em D591. Quatro arquivos adicionais D613
byte-idênticos ao head 3d05d5385bb07582240a45d0386e06f727037ca2.
Não mesclar branch de manutenção em main.

D615 substitui somente pin/cwd/drop-in/recibo motor-only D610 no instalador
existente. Modo --confirm-motor-code-only srv1319424, root/TTY, gate flat,
intents, N50, profile lock, PID/ExecStart, baseline D591 preservados.
Painel D604 e coletor D605 intocados. Rollover natural, sem restart.
Não instalar D609 intermediário. Recibo D615_MOTOR_CODE_ONLY_SELECTION=PASS
não prova execução; confirmar cwd efetivo e lease após rollover.
Aprovação exige CI completa, teste exato D614, regressões do instalador e
revisão antes da publicação local. Não modificar dados, perfil, risco,
exposição de rede ou estratégias. Sem ordem real e custo adicional.

Nota: a primeira regressão D613 usava residual50% e stop completo; a
saúde AUTO2/AUTO4 exigiu reconciliação do runner e negou reentrada.
Fixture ajustado para perfil vigente sem residual; não relaxar saúde nem
declarar execução de residual em mercado. Investigar o caso de accounting
de runner/stop em etapa funcional específica, antes de ativar residual.
