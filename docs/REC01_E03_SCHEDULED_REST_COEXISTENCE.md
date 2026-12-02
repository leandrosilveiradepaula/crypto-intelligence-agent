# REC-01 / E03 — coexistência da pesquisa histórica com fallback REST

## Problema real e baseline

Em 02/12/2026 a publicação E01 foi efetuada localmente e o primeiro tick verificou a identidade do release. O recovery D587 no checkout efetivo reconciliou 17.920 velas, de 4.609.040 para 4.626.960/5.245.798, com mark 0/5.587.323; estado ready, block_rest=false, sem GET, sem perder dados. #788 mantém evidência e recibos. J1 WS e rotação estão desativados após expiração do universo, o timer REST N2 está ativo; o último ciclo anterior ao recovery foi skipped/exec-condition. N2 é somente pesquisa, não substitui o N50. D558 ainda exige ambos os timers WS ativos e REST inativo, mesmo quando o histórico fixo é independente do catálogo de sinais.

## Alteração única

Preservar o ramo original de WS/rotação saudáveis. Quando ambos os timers WS/rotação estiverem inativos E desabilitados, aceitar o modo REST somente se o contrato efetivo do fallback observado for confirmado pelo systemd:
- Serviço N2 com usuário, WorkingDirectory, ExecStart, ExecCondition de guarda e timeout de 15min exatos, sem outro comando; timer ativo/enabled, agenda :02 UTC, Accuracy 1s, sem jitter/persistência e Unit exata.
- LastTrigger do mesmo horário UTC, próximo acionamento :02 da hora seguinte; slot histórico original :18–:21 ou :36–:39, cutoff :34 ou :52 e pelo menos 9min até o próximo REST.
- ExecMain exit normal 0, Result success, timestamps do mesmo run, duração limitada e intervalo de pelo menos 10s desde a saída. ExecCondition skip, falha, execução antiga, horário não UTC, contrato diferente e transições entre modos não autorizam histórico. Se REST localmente falhar, continua fail-closed até avaliação de causa; não presumir saúde do provedor.
- Manter a checagem de todos os competidores antes de provar o modo, antes de I/O novamente após claim, lock de histórico/owner, state block_rest=true durante lote e guarda de REST/rotação existente. Nada de novo timer/serviço, requisições, limite ou retry. 50 GET, 10s, janelas, deadline, cooldown e permit originais. Nenhuma extensão de catálogo, aprovação de sinal, perfil, posição, ordens, recuperação da rotação ou autorização administrativa.

O estado D558 não muda de schema e o publisher D588/E01 permanece compatível. A prova de schedule é propositalmente estreita; se qualquer unidade mudar, revisar conjuntamente. O fallback observado antes do recovery não satisfaz o novo gate; a primeira execução posterior precisa demonstrar sucesso. O plano E02 de recuperação N50 continua separado, sem antecipar cooldown do claim. Não confundir CI/merge com aplicação ou aquisição real. Aceite: testes offline de ambos os slots, modos mistos, timers incorretos, REST falha/skip, comando ou guarda adulterados, timestamps inválidos/atrasados, próximo acionamento conflitante, concorrência, systemd indisponível e regressões D558/D587/D589; revisão exata e publicação autorizada pelo E01, depois dois lotes reais com progresso e evidência no journal.
