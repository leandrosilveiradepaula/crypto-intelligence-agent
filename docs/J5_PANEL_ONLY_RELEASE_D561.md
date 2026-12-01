# D561 — disponibilização do painel PAPER sem reiniciar o motor

D560 integrado e instalado na VPS, evidências #791 comentário 7295092117.
A leitura anual real passou sob 144 MiB: 240 cenários, 600 pares D542.
O motor D555 continua no checkout D554; não há alteração do motor no
escopo de P2–P4. O novo painel reutiliza o checkout D560 root-controlado
já instalado, com SHA e árvore exatos, sem duplicar checkout nem mudar
o executor de pesquisa. Apenas WorkingDirectory do serviço de
configuração/readback recebe drop-in 93; ExecStart, limite de memória,
perfil, ledger, guarda de origem, listener loopback e código anterior
são preservados. Não reinicia motor, coleta ou supervisor.

Gates: autorização administrativa PAPER-only já registrada, flag
explícita --confirm-approved-panel-only HOST; CI/revisão antes de
executar script pinado; J1 fechamento recente 50/50; zero posições
abertas; nenhuma pesquisa local ativa ou em memória (idle); lock
de perfil; mesmos hashes/revisão e quantidade de posições; endpoints
1h/5m/comparação, pares, UI e motor verificados. Escopo desta instalação
é antes de existência do relatório fino; se já disponível, abster-se
e revisar o gate de release, não ocultar o arquivo. Falha restaura
somente override novo e painel antigo. Sem ordens, GET de mercado,
novo backtest, alteração de perfil ou ampliação de privilégios.

Status: código candidato, testes offline, instalação do painel
pendente de integração e gate real. P1 instalado; P5 executor pronto,
digest externo necessário após relatório 5m real. Não declarar OOS
ou rentabilidade aprovada.
