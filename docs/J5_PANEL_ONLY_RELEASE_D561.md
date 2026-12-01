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

## D562 — correção do gate de identidade (01/12/2026 UTC)

D561 integrado a499ffee736873481cd04b26e8b42a96d2826b7c, CI verde.
Job real b5663dac57c740748932059c375d1339 exit65 service_changed;
novo painel pronto às 00:43:21 UTC; rollback restaurou o antigo
às 00:43:27. Motor sem restart (início 30/11 23:46:34 UTC,
NRestarts 3), 0 abertas/1 fechada. A propriedade ExecStart inclui
metadados dinâmicos; igualdade textual completa é inadequada após
daemon-reload. A causa específica não foi capturada no job anterior,
pois o gate agregava vários checks. D562 separa identidade estática
(path, argv, ignore_errors, comando único) de timestamps/pid/code/status,
mantém hash da configuração do motor, PID e timestamp de início
monotônico constantes antes/depois, com motivos distintos de bloqueio.
Regressão offline dos formatos systemd e mudanças de argv/comando.
Mantém zero abertas, research idle, lock perfil e gate J1.
Nova tentativa só após CI/revisão/merge e pin do script; não alterar
D560 instalado nem executar D561 original. Ver #791 comentário 7296683709.
