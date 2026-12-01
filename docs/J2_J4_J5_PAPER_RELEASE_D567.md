# D567 — disponibilização conjunta D565/D566 sem interromper o motor

D565 integrado cedd92edc86d37a7504876376c3105287ad4bc11. D566 integrado c055105fe841b6dfa820d79f5bfaea6607e8ada3, tree f211839dfffd443cec4ea8fdd28301f2ea16f313; head b0d1c3588e9355b8b0d3659e047c51fc35243de2, revisão técnica 6133655656, CI 46666074042 e 46666074161 SUCCESS (3843 testes Linux, Windows com skips POSIX esperados). Issue #796 comentário 7314912980. Causa operacional da ausência de entradas ainda não comprovada.

## Entrega

Um instalador de código PAPER, pinado à versão integrada. Não instala dependências, não troca perfil, ledger, política de risco, alavancagem, runner ativo, dados históricos, motor anual ou permissões. O motor mantém ExecStart, limites e processo corrente: o drop-in apenas seleciona WorkingDirectory para a próxima troca de lease natural (Restart=always, max-cycles 1 já existentes). Painel muda primeiro e deve provar endpoints do laboratório, trailing opt-in, funil causal, 240 cenários/600 pares e preservação do histórico e perfil. Não há novos GET de mercado induzidos por reinício do motor. O checkout D560, D564 e engine anual D555 continuam pinados, serviços/timers e hashes de configuração preservados. A API de 5m pode estar ausente ou disponível; não ocultar relatório existente. Sem ordem real, conta externa, custo ou ampliação de acesso.

## Gates

Executar somente script revisado no SHA/blob exato, por administrador autorizado, no host confirmado. Modo --preflight-only prepara checkout root-controlado isolado em /opt/cia-paper-product/d566-repo e valida D505 como owner, perfil e endpoints, sem alteração de serviço. Modo --confirm-paper-code-only faz a mesma preparação e depois aplica somente dois drop-ins 94. Exige perfil não alterado, zero posições abertas, inventário de intenções completo/terminal e research idle; lock de perfil, último fechamento J1 50/50 e serviços de aquisição/replay quiescentes no início do cutover. Operador não deve iniciar pesquisa ou salvar perfil durante a publicação; lock de perfil não é lock do job em memória. Se gate temporário não estiver satisfeito, não publicar. Verificar identidade estática dos comandos e preservar unidades. Rollback automático somente do painel ANTES de publicar o override do motor. Depois que o override do motor existe, preservar ambos e exigir revisão se falhar: comparar PID/cwd não exclui atomicamente rollover concorrente. Nunca fazer downgrade automático do leitor do ledger. Não remover checkout antigo nem migrar banco.

## Aceite

PASS do instalador prova painel e configuração para próxima lease, não prova que o novo motor já rodou, nem que uma posição foi criada. Confirmar posteriormente PID/start novos e recibo real do D509 com campos D566 não nulos, motivo de join ou coorte concluída, não forjar resultado. Trailing continua opt-in e inativo no perfil vigente; sem validação financeira ou acesso móvel externo.

## Estado administrativo

Em 01/12 job controlado c0c3a0e6206b453498f608dbbeb8dcea (/usr/bin/true) exit0. Novo preflight D505 executado como owner foi recusado com blocked/job_unavailable, sem job id. Não confundir com VPS indisponível; não repetir/contornar execução recusada ou ampliar permissões. Implantação exige canal administrativo efetivamente autorizado, ou execução pelo administrador do servidor após revisão/CI. D567 ainda candidato neste documento.