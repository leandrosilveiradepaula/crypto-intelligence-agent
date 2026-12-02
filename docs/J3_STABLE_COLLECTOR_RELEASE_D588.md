# D588 — ponto de entrada fixo para a coleta anual

## Problema real
D587 está integrada em ecf6e9a9415696dfff243b90df6e4b10c32aa847; staging e preflight aprovados, mas a VPS ainda aponta para D564. O comando administrativo de publicação foi bloqueado antes de execução pelo ambiente ChatGPT (sem job/recibo de instalação); a regra específica não foi informada. Não é evidência de falha interna do instalador. Não contornar essa restrição. O último estado durável está halted por ProviderGap, 4.626.960/5.245.798 velas reais, 17.920 preservadas ainda não reconciliadas no state. J1/PAPER independentes, não reiniciar. #788/#796/#809.

O problema arquitetural é atualizar WorkingDirectory/ExecStart e criar um instalador novo a cada versão, embora a operação normal do coletor não exija root. Este pacote implementa o ponto de entrada estável para o coletor existente; não cria outro supervisor, timer, serviço, daemon, agente remoto ou executor de comandos.

## Contrato permanente
- Um único launcher estável, instalado futuramente em caminho root-owned fixo, executado pelo mesmo usuário não privilegiado da unidade atual com o mesmo Python isolado. O launcher recusa root.
- Manifesto root-owned ao lado do marcador activated existente, no diretório do supervisor: collector-release-v1.json, JSON ASCII canônico ordenado, uma LF, schema cia-collector-release-v1, contract d558-local-history-supervisor-v1, checkout no padrão dNNN-repo, commit e tree SHA Git completos. Sem URL, comandos arbitrários, opções de coleta, caminhos absolutos ou modo live.
- Checkout aprovado, imutável, separado do launcher. O administrador existente publica o manifesto atomicamente SOMENTE depois de revisão, CI exata, staging, preflight do estado e confirmação de compatibilidade com os guardas D558. O launcher não publica, não faz download e não concede autorização. Um SHA fornecido pelo chat não é aprovação.
- Seleção uma única vez por execução do timer. Verificação read-only de ownership, permissões, HEAD detached, tree, bytes de todos os blobs Git, arquivos extras e limites. Falha gera diagnóstico compacto e zero GET; não escolhe outro checkout nem limpa latch. Caminho e argumento do coletor fixos; exec no mesmo processo não privilegiado. O supervisor existente conserva claims, locks, pacing, limite, deadlines, estados e guards.
- Mudança do manifesto afeta apenas o próximo tick. Não remover checkout em uso; conservar anterior para rollback revisado. Rollback exige compatibilidade com estado atual, não é reação automática a resultado financeiro nem a dados incompletos.
- Não alterar J1/PAPER/painel, perfil, 50x, sizing, ledger, funding, histórico, holdout, quotas ou mecanismo de ordens. Não ampliar privilégios, permissões do broker, rede ou custo.

## Compatibilidade observada na VPS

Readback remoto somente leitura: unidade atual User/Group cia-probe, NoNewPrivileges=yes, ProtectSystem=strict, ProtectHome=read-only. Diretório do supervisor e checkout D587 root:755; activated é arquivo marcador vazio root:644, não diretório. Manifesto será irmão desse marcador, nunca substituirá seu conteúdo. Checkout staged ocupa 17.984.930 bytes, abaixo do limite de 128 MiB; latência real de verificação ainda pendente. Nenhuma alteração administrativa foi executada.

## Migração única (não executada neste pacote)
1. Resolver D587 pelo procedimento administrativo previamente aprovado, sem atalhos; comprovar versão realmente instalada e recuperação state. Se canal administrativo bloqueado, registrar e parar publicação, não tentar contorná-lo.
2. Validar este launcher isoladamente com cópia root-protected do checkout real, medindo custo de verificação e compatibilidade com Git, permissões e sandbox da unidade; verificar que não muda state nem cria GET no modo inspect.
3. Revisar uma única mudança de unidade para apontar ao launcher estável, em janela e serviço quiescentes, com backup/rollback e gates operacionais já existentes. Não mudar os ExecCondition J1 nem contrato D558. Instalação por mecanismo administrativo autorizado; sem tarefa privilegiada arbitrária e sem credencial nova.
4. Demonstrar dois ticks reais consecutivos, progresso ou motivo de deferimento, recuperação após reboot e seleção da próxima versão sem alteração da unidade; provar o SHA efetivamente usado por recibo. Fazer ensaio de rollback offline e com state compatível.
5. Só depois aplicar a mesma ideia à publicação consolidada do PAPER/painel, respeitando posições em trânsito e gate de rollover/flat; não alterar serviços PAPER nesta entrega.

## Critérios de aceite
Fixtures Git offline para troca/rollback de seleção, pins incorretos, adulteração, arquivos extras, permissões, symlinks, traversal, contrato/argumento indevido, inspect sem execução e recusa root. CI Linux/Windows/browser; Windows pula testes POSIX. Gate de instalação e observação real permanecem separados. D588 não recupera a coleta parada, não elimina a aprovação administrativa de releases nem comprova produção. Não é bypass da restrição ChatGPT.
