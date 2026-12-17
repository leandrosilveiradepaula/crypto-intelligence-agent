# D673 — retomada N50: uma recuperação revisada, não publicação

**Situação:** candidato de código para revisão/CI; **não significa que o coletor esteja recuperado ou que o script esteja instalado/armado**. Nenhuma publicação para VPS, timer, PAPER, alteração de perfil, ordem, backtest ou coleta ocorre por merge no GitHub.

## Incidente e evidências imutáveis

- Checkout WS instalado: `/opt/cia-n50-d605-repo`, commit `6444567e3e0e4fa82c4f8c0f05d0d429703171c4`; leia e compare novamente antes de qualquer operação. Checkout owner com suporte à recuperação D594: `/opt/cia-collection-supervisor/d594-repo`, commit `47387b17fed372d58c3055a11e6a872f266e56cb`, blob `scripts/rotate_j1_n50_ws_epoch_once.py` = `ab54df1d55c5eb9a9597326d8b1cd59df70c3793`.
- Ponteiro proprietário anterior: SHA256 `c33ae1f9d346064e49d3f1970e890f35f4ce7d64f2134bd40effcd25e1b6aaf6`, ativado `1796717612086` (08/12 08:13:32.086 UTC), já expirado e corretamente recusado na leitura por `active_n50_ws_epoch_read_abstain`.
- Tentativa original imutável: SHA256 `e70b773df6ab62c5bc960e8713abbcfd60550fb16ec4cb88cd81dad0dd827d0c`, início `1796850077705` (09/12 21:01:17.705 UTC). O log proprietário reportou `n50_ws_rotation_rank_abstain_no_retry`, quatro GETs, `attempt_claimed=true`, nenhum novo epoch; `systemd` registrou terminal failed/65 em `1796850084154`. Não inferir causa física dos quatro GETs sem mais prova.
- Progresso posterior de provedor em **outro** caminho: PAPER D644 16/12 02:00:33.332 UTC (`1797386433332`), `snapshot_rest_gets=1`, uma fonte REST e 49 locais roladas; comprova consulta REST posterior, **não** prova que o ranking N50 esteja disponível.
- Estado observado antes do PR: REST N2 fallback timer ativo/habilitado, WS/rotação desabilitados, motor PAPER D663 e painel D667 ativos; 24h fechadas 50/50 ainda **não verificadas**. Os dados D666/D669 importados e seus 24 cenários não são afetados.

## Design do candidato

Fonte única `deploy/vps/recover_j1_n50_d673_once.py`, sem cópia de coletores, sem novo endpoint de ordens e sem retry. A implantação futura requer o mesmo SHA GitHub aprovado, integridade do blob, `root`+TTY local, usuário owner real e revisão administrativa. **A execução por CI ou merge é proibida.**

Etapas de guarda: validar hostname, relógio NTP, SHA de dois checkouts, código instalado `root` e não editável, serviços/timers exatos, claim original sob usuário proprietário e ausência de reviewed claim, terminais precisos em `journald`, progresso posterior do provedor e lock D558; somente então armar **um evento transitório** para HH:01:20 UTC. Cada etapa falha fechada; se nenhum cronograma puder ser registrado, o pacote permanece não executado, sem tentativas automáticas.

Na janela HH:01:00–HH:01:52, confirmar invocação do systemd, marker único, revalidar provas e lock; isolar temporariamente N2, solicitar à função original D594 **uma única renovação** com comprovantes pinados; só aceitar nova época após verificação owner e manter claim anterior intacta. Verificar quiescência do executor antes de restaurar N2; se a captura ficar incerta e o lock continuar ocupado, **não** iniciar concorrente, exigir revisão local. Se não houver época íntegra, manter fallback N2 e parar.

Depois de época válida, o cutover reutiliza isolamento D605 e timer WS/rotação existentes; somente os timers do coletor são trocados. Se o cutover falhar, rollback N2. Não reiniciar PAPER, trocar perfil, modificar margem/stops ou fechar posições. **Nem o sucesso do cutover comprova que N50 esteja contínuo**: exigir fechamento real 50/50 na próxima hora e witness de 24 horas antes de declarar resolução.

## Testes e critérios de aceite

`python -m unittest discover -s tests -p 'test_recover_j1_n50_d673_once.py' -v`, `python -m py_compile deploy/vps/recover_j1_n50_d673_once.py`, CI Python/Windows/browser; simular falta de TTY, SHA/timer divergente, prova original ausente, provedor não comprovado, janela causal expirada, pré-verificação D605 isolada, rollback e lock ocupado. Os testes offline não provam integridade de arquivos privados em VPS, nem preflight em horário efetivo, nem operação PAPER.

**Gate de release ainda pendente:** aprovar revisão técnica, conferir SHA/árvore após merge, revalidar papéis e instalação no `root`+TTY sem concorrentes, preparar comando de instalação de cópia root em `/usr/local/sbin/cia-j1-n50-d673-once` somente depois de CI; uma execução local deliberada poderá armar o evento único. Não inserir autoexecução em release nem habilitar real trading. Custo R$0.

**Fontes:** #788 e #796, `docs/J1_COLLECTOR_INCIDENT_20261216.md`, `docs/OPERATIONAL_STATE.md`, histórico D594 no repositório. O artefato que o PO viu em `cia_d673.py` era rascunho; este é o candidato revisado, cujo blob deve ser verificado novamente após integração.

## 16/12/2026 D674 — correção de pin da primeira tentativa de arm

A primeira chamada local D673 terminou `not_confirmed`, `repo_component_changed` antes de criar marcador, timer ou captura. A leitura independe de suposicoes: o script instalado era o blob aprovado `12871f95704ae4749bcae14b0df88995285416b3`; D594 HEAD limpo `47387b17fed372d58c3055a11e6a872f266e56cb`; o blob real do arquivo owner era `ab54df1d55c5eb9a9597326d8b1cd59df70c3793` (40 caracteres), mas a constante D673 tinha 39. O marcador D673 permaneceu ausente, REST N2 ativo e WS/rotacao desativados. D674 corrige o caractere e acrescenta guardas/testes para rejeitar pins truncados antes de qualquer comando externo. **Integracao de codigo nao instala a nova versao.** O executor D673 antigo continua no caminho local ate substituicao root/TTY com comparação de blob antigo/nova versao. Uma tentativa revisada so podera ser armada depois do gate local validado, sem repetir eventos nem bypass.


## 16/12/2026 — D675: corrigir avaliação do guard D558 com revisão D592

O PO executou em root/TTY o comando `_owner_probe` após a instalação correta do D674 e obteve `not_confirmed: market_collection_guard_closed` (exit 65). Não houve marker/transient timer/captura. O D673 aplicava `runner.rest_allowed(runner.read_state())` ao estado bruto, diferentemente do recoverer D594 instalado, que antes consulta a revisão owner-only `read_review(runner.STATE,state)` e valida `effective_state(review,state)`. D675 reproduz exclusivamente esta validação existente D592/D594, sob o lock D558, sem atualizar estados ou ignorar o `rest_allowed`. Se a revisão não existe, está inválida, não corresponde exatamente ao estado original de `no_progress`, ou há bloqueio real de provedor, a recuperação continua recusada. Também revela somente categorias de erro permitidas do processo proprietário, sem alterar o resultado de saída 65 ou tratar falha como sucesso.

Cinco testes offline específicos exercitam estado revisto, falta de revisão, pausa real, recibo inválido, erro proprietário sanitizado e captura 65. A prova do estado bruto e de eventual revisão da VPS ainda é pendente; isto **não garante** que a condição real agora permita nova tentativa. Após CI, revisão e merge code-only, substituir por cópia root/TTY pinada do novo blob, com conferência de marker e timer ausentes, e usar primeiro diagnóstico owner read-only ou preflight sem armar. WS N50 continua sem homologação até nova coleta real e fechamento 50/50 sustentado; PAPER e painel devem permanecer ativos. Nenhuma ordem, alteração de perfil, nem reset manual dos locks de risco é autorizado.


## 16/12/2026 — D676: desacoplar bloqueio terminal do histórico da renovação N50

A inspeção `inspect` enviada pelo PO provou o D558 histórico como `halted/no_progress`, `block_rest=false`, `not_before_ms=1796536131278` (06/12/2026), 92 trades e 3.000 mark prices faltando, cobertura mark parcial com 5.584.323 linhas. `_owner_probe` D675 corretamente retornou 65; o job N50 não foi armado. Revisão do contrato D592 demonstra que `effective_state` somente reabre o **estado original exatamente assinado**; um estado terminal posterior com mark parcial não pode se converter em `ready`. Manter mais tentativas desse mesmo guard seria inútil.

O D676 limita o desacoplamento a **uma única recuperação N50 expressamente revisada e vinculada** ao pointer/claim anteriores, sem reabrir o D558. O histórico `halted/no_progress` só não bloqueia este processo N50 quando: o estado de owner estiver validado, `block_rest=false`, o `not_before` expirou, há progresso parcial sem `mark_gaps`, `runner.rest_allowed` é verdadeiro, existe prova imutável D592 válida se presente, o GET PAPER observado de 16/12 após a falha tem no máximo 24h e as provas root de journal/claim/epoch e os locks e serviços passam. Erros `rate_limit_no_progress`, `unclassified_failure`, `inflight`, estado futuro, lock ocupado, revisão D592 inválida ou ausência de progresso posterior **nunca** recebem exceção. A prova de GET PAPER não garante saúde do endpoint rank: somente um GET N50 pode confirmar no novo evento, sem retries.

A origem histórica `/var/lib/cia-collection-supervisor/d558-state.json`, contagens, cursores, registros de funding, D666/D669, estratégias, PAPER, saldos e ordens reais permanecem intactos. É vedado mover D558 para ready artificialmente, apagar claim original ou aumentar a exposição. A publicação do código não executa cutover. Após CI/revisão/merge, substituir executável pelo SHA exato em root/TTY, realizar `_owner_probe` somente leitura, só então um `arm`, e observar 50/50 sustentados antes de declarar J1 recuperado. Se o gate ainda recusar, registrar causa e parar; não tentar novamente no mesmo evento.


## 17/12/2026 — D677: testemunha pública recente e autenticada, sem data hardcoded

D676 ainda impedia novos owner probes depois de 17/12 02:00:33 UTC, porque a prova imutável D644 de 16/12 foi tratada também como relógio de frescor. A observação real na VPS em 17/12 18:01:14.708 UTC contém `d644_local_warmup_complete`, 12 `snapshot_rest_gets`, 15 `historical_rest_symbols`, 35 `historical_rolled_symbols`, ordens zero. Journald confirma `_SYSTEMD_UNIT=cia-paper-research-d498.service`, `_TRANSPORT=stdout` e UID owner 999. **Isso é prova de REST PAPER público, não de ranking N50 nem candles 50/50.**

D677 mantém a prova histórica imutável do evento original de 09/12 e o primeiro progresso pós-falha de 16/12 como `recovery_not_before_ms` (sem alterar claims). Além disso, root verifica em **ambos arm e execute**, dentro de uma janela móvel máxima de 12 horas, mensagens do mesmo serviço com UID owner obtido do sistema, transporte stdout, carimbo real, GETs positivos inteiros, símbolos REST/rolados contabilizando exatamente 50 e `orders_sent=false`. Recusa registros falsos, expirados, futuros, malformados e leitura truncada. A validação do estado histórico do owner D558 mantém `rest_allowed`, D592 validado quando existente, lock e negação de rate limit; remove exclusivamente o cutoff de 24h que estava ligado à prova histórica fixa. Não altera histórico D558, paper, estratégia, posição, ordem real, Claim original nem timers.

Este contrato de frescor pode ser satisfeito novamente por eventos PAPER legítimos posteriores sem novo PR a cada dia. Se 12 horas se passarem sem uma observação pública válida, arm/execute recusa e mantém N2. Código e CI não instalam nem armam a VPS. Para publicação, usar pin Git exato do novo blob em root/TTY e validar `_owner_probe` antes do `arm` único. A homologação posterior exige nova época, N50 WS fechado 50/50 com dados autenticados, continuidade e avaliação de qualidade.
