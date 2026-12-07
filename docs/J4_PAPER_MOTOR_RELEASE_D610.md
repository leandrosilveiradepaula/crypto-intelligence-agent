# D610 — publicação isolada do motor PAPER D609

D608 integrada b4cda01b8efc15d6626b196af1a86841749b9d7b, CI
47857012720/47857012724 SUCCESS, 12 testes D461 aprovados. D609 aplica
exatamente os quatro arquivos D608 à árvore instalada D591:
776fd4862960c4ce66518b49f78bc623218c7ae1 / fd16692471f0d2262e8985cd008f1e35c67e424f.
Não mesclar branch de manutenção em main. Validação exata de D609 obrigatória.

D610 reutiliza o instalador D599/D600/D604, somente modo
--confirm-motor-code-only srv1319424, root/TTY. Baseline D591 e drop-in
E04, novo checkout d609-motor-repo e novo drop-in motor-only; painel D604
permanece intocado. Conservar gate N50 50/50 da hora, lock de perfil,
flat e inventário completo de intents, PID/cwd, ExecStart, memória e
rollover natural. Sem parar/reiniciar motor, timers ou painel, sem GET de
mercado, nova pesquisa, perfil, dados, credenciais, ordens ou custo.
Recibo D610_MOTOR_CODE_ONLY_SELECTION=PASS confirma seleção, não prova
execução. Conferir cwd/PID real após rollover e resultado de lease.
Checkpoint D608 não elimina limite Bybit nem cruza horas/coortes.
Sem publicação antes da revisão, testes exatos, CI e gate local.
