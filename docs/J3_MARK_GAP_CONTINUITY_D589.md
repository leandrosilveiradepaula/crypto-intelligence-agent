# D589 — continuidade do Mark Price histórico com evidência de lacunas

## Problema e objetivo

D587 preserva as velas de negociação válidas quando uma resposta histórica contém lacunas. O mesmo problema podia interromper a futura fase de Mark Price: D536 arquivava uma resposta parcial como página canônica, D558 recusava a lacuna, e a página já existente não podia ser substituída. D589 trata preventivamente esse caso sem alterar o universo, o período, a autorização, os limites do provedor ou a sequência trade -> mark -> preflight.

## Contrato

- A opção explícita `quarantine_mark_gap=True` é exclusiva da aquisição supervisionada anual de mark-5m: 365 dias, permit original, até 50 GETs, espaçamento mínimo de 10 s e `stop_on_gap=True`. O restante da API conserva a semântica anterior.
- Uma resposta incompleta, inclusive vazia, só pode ser preservada após a validação original de identidade, timestamps, grade, OHLC, duplicados, tamanho e intervalo. Respostas malformadas, inconsistência de identidade, erros de rede e quota não viram lacunas classificadas por conveniência.
- A observação parcial é gravada atomicamente no arquivo privado imutável `d589-gap-d536-<hash>.json`, com identidade da página, horário, SHA-256 dos bytes recebidos, rows normalizadas e evidência de permit quando aplicável. O nome deriva da mesma identidade D536. Não sobrescrever nem repetir automaticamente o GET dessa página, inclusive em lotes posteriores. A coexistência de página canônica e evidência diferida é conflito de integridade, não resolução automática.
- A página incompleta permanece indisponível para a leitura canônica de Mark Price. As observações válidas são preservadas como evidência, mas não entram em `saved_rows` nem em cálculos de liquidação/funding. `missing_windows` inclui as páginas diferidas; `deferred_mark_windows`, `deferred_mark_observed_rows` e `deferred_mark_missing_rows` explicitam o motivo. `mark_gap_windows` continua significando as lacunas em páginas canônicas legadas. Zero nesse campo, isoladamente, não comprova cobertura integral.
- As demais páginas continuam dentro do mesmo orçamento e deadline. D558 mantém os locks, o claim antes de I/O, o cooldown, o schema do state, os guards J1, o limite de progresso e a política existente para rate limit. Ao esgotar as páginas independentes sem ganho, o latch de no_progress permanece obrigatório: não reconsultar lacunas, não avançar a fase, não fingir conclusão.
- D547 valida a coerência dos novos contadores e o preflight de uma página diferida permanece incomplete, mesmo quando todas as consultas independentes já terminaram. Não modifica a semântica legada D547 de consulta parcial já arquivada; D558 continua recusando gaps canônicos e exige denominadores integralmente atingidos.

## Compatibilidade operacional e recuperação

A alteração é de código, sem nova coleta, sem migração de estado, sem alteração de serviços ou de privilégios. Antes do primeiro uso real, validar a cobertura e a versão autorizada. Depois que uma evidência D589 existir, não publicar versão anterior incapaz de reconhecê-la: o gate de compatibilidade do release deve considerar também o formato de arquivo, não apenas o schema do state. Qualquer recuperação da lacuna requer autorização e procedimento revisado que preserve evidência, denominador e histórico; não há recuperação automática nem exclusão de arquivo implementada nesta entrega.

## Aceite

Testes offline com respostas injetadas: lacuna interna, resposta vazia, continuação de páginas independentes, reabertura sem GET repetido, evidência SHA/permit, leitura canônica incompleta, preflight bloqueado, caminho D558 com progresso e latch no final, rate limit sem repetição, opção fora de escopo, duplicado, corrupção e conflito de arquivo. CI Linux/Windows e browser no SHA exato antes de integrar. Homologação real separada da integração de código, sem atribuir dados de fixture à VPS.

D588 já integrada; recuperação D587 e migração da publicação ainda dependem do canal administrativo autorizado. D589 não afirma retomada da coleta. Não modificar paper, perfil, sizing, ordens, custos, J1, D549 ou D560. Issues #788, #796 e #809.
