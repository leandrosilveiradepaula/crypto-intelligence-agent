# REC-01/E02 — recuperação única do catálogo N50 (revisão administrativa local)

## Objetivo e limites

Recuperar a coorte expirada após a tentativa de 02/12 00:01 UTC (rank_abstain_no_retry, quatro GETs; motivo detalhado não preservado). Claim anterior e ponteiro preservados. O preflight owner abde9405f75c48aea87d8c39171c4567 confirmou que a revisão não é elegível antes de 03/12/2026 00:01:16.273 UTC; a próxima janela causal é 00:01:16.273–00:02:00 UTC. O catálogo anterior tinha 364 candidatos; o universo atual não é conhecido sem nova captura, e o limite de 400/450 GETs não foi modificado. Não repetir automaticamente em caso de falha.

O pacote é **uma operação administrativa local, independente do canal remoto de publicação E01**, não um executor root remoto. O administrador revisa e instala uma cópia protegida do script exato, e arma exclusivamente o evento de 03/12 00:01:20 UTC (02/12 21:01:20 BRT). Não há comando arbitrário, fila, nova permissão MCP ou recorrência. A execução exige o próprio systemd InvocationID e o pin D591 publicado (commit 1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5, tree e39f4688730f945f74cc86c469158bdf946d94d8). Alteração do release ou perda da janela implica recusa, sem reprogramar. Não instalar ou armar antes de CI, revisão e aprovação administrativa local.

## Fluxo

1. Modo arm exige terminal root interativo, aprovação explícita, script root-owned protegido, launcher D588 e D384 pinados e inspect owner do D591; comprova o claim antigo e ausência de tentativa revisada, sem iniciar captura. Verifica modo dos timers; não exige interromper pesquisa em execução no momento de armar. Agenda um único timer transitório sem Persistent/repetição.
2. Modo _execute somente no serviço agendado e na janela estrita. Revalida release, serviços/timers e relógio NTP; estado D558 ready/complete e guarda REST permitindo. N2 e demais serviços J1 devem estar quiescentes, outros coletores J1/J3/jobs concorrentes ausentes. Cria marcador durável exclusivo antes de mutação.
3. Desabilita temporariamente somente timer REST N2, comprova isolamento, limpa estado failed do serviço sem tocar banco. O owner executa preflight de isolamento existente e mantém lease original de histórico durante a captura. A rotação D321 reviewed usa claim SHA e not-before exatos, relógio real, mesmos limites de GET, parser, deadlines e sem retry; exige catálogo/metadata válidos para ativar ponteiro. Não interrompe o monitor PAPER, não altera perfil, ordens ou stops. Não se afirma exclusividade de quota global: o motor PAPER tem REST próprio, sem lease compartilhada comprovada; falha de provider continua terminal e não autoriza nova tentativa. Se a situação do provider for incompatível ou ambígua antes de armar, não autorizar.
4. Restaura N2 sempre ao sair da captura, confirma timer. Se o rank não ativar, termina sem cutover. Se ativar, verifica o novo ponteiro pelo leitor instalado no J1 original, pin e árvore de trabalho limpos. Somente então usa o D384 já revisado (blob 1ba31cd25ba5f8212fc6192a7742f662cfe795dd), sem reescrever unidades, mantendo seus gates e rollback. O marcador não é removido; nova tentativa exige revisão.
5. Aceite real: recibo do journal, novo ponteiro válido, timers WS/rotação ativos, N2 desativado apenas após cutover bem-sucedido, primeira e 24 próximas horas de fechamentos 50/50 comprovados. Não confundir timer ativo com dados ou aprovação de sinal. Se falhar, preservar evidências, fallback e dados, sem declarar N50 recuperado.

## Operação e recuperação

Aprovado o commit exato, administrador instala o script verificado em /usr/local/sbin/cia-recover-n50-e02, root:root 0755. Invoca /usr/bin/python3 -I -B /usr/local/sbin/cia-recover-n50-e02 arm --confirm-local-admin-reviewed-once no terminal interativo antes da janela. Não executar a partir da fila MCP, CI ou via job administrativo remoto. O script imprime single_local_admin_recovery_armed somente após timer ativo. Consultar journalctl -u cia-j1-e02-reviewed-recovery.service; o modo _execute não é um comando manual de recuperação.

Interrupção normal restaura N2 pelo finally antes do D384. SIGKILL/reboot durante mutação pode deixar timer desabilitado; marcador durável exige revisão do estado e do journal. Não apagar marcador/claim nem repetir às cegas. Administrador verifica ausência de worker e situação dos timers, e usa fallback existente ou rollback D384 conforme o estado efetivo. A janela é deliberadamente fixa; pacote não autorizado para recuperação em outro dia. Não agendar com base em horário local ambíguo. Sem alteração de J1/PAPER/coletores em produção nesta entrega de código.

## Testes

Fixtures offline: janela exata (inclusive atraso), claim/flags completos, ausência de mutação diante de preflight/InvocationID inválido, restauração em rank falho/timeout/legado incompatível, falha de restauração impede cutover, sequência D384 somente após confirmação, arm fixa data e timer não persistente. Revalidar Python/Windows/browser, compatibilidade com D591 e D384 e revisão do SHA. Nenhum teste fixture prova execução real.

#788 mantém as evidências, #809 mantém achados financeiros. E03 segue com D591, sem modificar seu cronograma. E01 remoto ainda pendente.
