# D615 — publicação única das duas correções do motor PAPER

D610/D609 não foi instalado. Em 07/12 o usuário autorizou continuar a
entrega funcional. D613 resolve a tentativa de reinserir posições
históricas D502 na recuperação quando há posição nova do mesmo ativo.
D608 já integrado recupera warmup REST parcial dentro da mesma coorte/hora.
D616 maintenance pin 0b58a6295f2ab83a04385703c9abeb820b616065,
tree 0a0ba7889df064386696db4c67c5fd41ffb24349, base D609 não instalada,
por sua vez baseada exatamente em D591, por D614 não instalada. Quatro arquivos
D613 byte-idênticos ao head 3d05d5385bb07582240a45d0386e06f727037ca2;
mais dois arquivos de correção/teste de saúde terminal por stop, no head
39106ab669349df73d63c60a2915a0c28e4c7e2b.
Não mesclar branch de manutenção em main.

D615 substitui somente pin/cwd/drop-in/recibo motor-only D610 no instalador
existente. Modo --confirm-motor-code-only srv1319424, root/TTY, gate flat,
intents, N50, profile lock, PID/ExecStart, baseline D591 preservados.
Painel D604 e coletor D605 intocados. Rollover natural, sem restart.
Não instalar D609 intermediário. Recibo D615_MOTOR_CODE_ONLY_SELECTION=PASS
não prova execução; confirmar cwd efetivo e lease após rollover.
Aprovação exige CI completa, teste exato D616, regressões do instalador e
revisão antes da publicação local. Não modificar dados, perfil, risco,
exposição de rede ou estratégias. Sem ordem real e custo adicional.

Nota: a primeira regressão D613 usava residual50% e stop completo; a
saúde AUTO2/AUTO4 exigiu reconciliação do runner e negou reentrada.
Fixture de reabertura ajustado ao perfil vigente sem residual. D616 corrige
a classificação do stop terminal que consumiu todo saldo inclusive residual:
exige a mesma conservação integral, nenhum saldo/reserva e nenhuma saída
não reconciliada; não exige inventar fill de runner quando stop exclusivo
já consumiu todo o saldo. Regressão mantém stop pendente/parcial bloqueado.
Não declara execução de residual em mercado nem altera perfil.
