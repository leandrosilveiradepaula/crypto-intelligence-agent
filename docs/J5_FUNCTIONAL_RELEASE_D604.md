# D604 — entrega funcional do painel PAPER

PO 07/12/2026: concluir software funcional antes de retomar otimização.
D603 integrado e6b43c39a046c612ff2b0402bdaab5291e249bca/tree
ce4b48d810b59a59369d7aa842339470c46b87e7, árvore igual ao head testado.
37 testes PASS/1 skip, CI 47843414568/47843414478 SUCCESS; benchmark read-only
6.0939s → 0.68s, JSON idêntico, 211 posições. Não equivale a HTTP publicado.

Reutilizar o instalador D600/D599/D583 existente, com uma nova opção de pin
D603/D604 estritamente --confirm-panel-code-only e root/TTY local.
Baseline D591 já instalada; novo checkout root-owned isolado e drop-in de
WorkingDirectory somente do painel. Reutilizar lock de perfil, arquivo de
pesquisa, leitura dos custos, listener, snapshot antes/depois e rollback.
Não reiniciar o motor, alterar timers, perfil, diário, dados, portas ou
autorização. Medir HTTP antes/depois (diagnóstico, não inventar SLA).
Não reexecutar publicação se já selecionado, readback independente.

Acesso móvel: preferir túnel SSH local autenticado com acesso já concedido,
somente 127.0.0.1:8766 → 127.0.0.1:8766. A VPS tem ssh.service ativo e
AllowTcpForwarding=yes / GatewayPorts=no no config global observado.
Isso não comprova acesso do celular, nem configurações Match efetivas de
um usuário. Não expor 8766 à internet, nem alterar SSH, WireGuard, firewall,
credenciais ou criar usuário sem autorização específica. Um cliente móvel
com autenticação existente e encaminhamento local pode abrir o painel em
http://127.0.0.1:8766; preferir chave e conta não-root já autorizada.
Gate de homologação: comprovar conexão no dispositivo, leitura do painel,
configuração PAPER e histórico, sem credenciais no chat/repo. Se não houver
acesso existente adequado, preparar acesso dedicado mínimo sob gate humano.
Nenhuma nova pesquisa estratégica, negociação real ou custo adicional.
