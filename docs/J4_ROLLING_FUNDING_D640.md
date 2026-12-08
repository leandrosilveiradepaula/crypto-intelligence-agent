# D640 — funding incremental contínuo PAPER (candidato, não ativado)

A D636 reconciliou 242/246 fechadas. Leitura real em 08/12: quatro fechadas
elegíveis novas, três GETs iniciais pendentes, ambos lotes anteriores completos,
inventário e autorização estáveis (job 0ba6dc65830242f4bd99c3744dd574d8, exit 0).
O financiamento não pode depender de um novo deploy por coorte.

D640 acrescenta uma terceira versão do marker root, opt-in, com hashes de
TODOS os lotes legados completos e limites explícitos de novos lotes, posições
por lote, total de posições novas e GETs adicionais. Sem valores implícitos.
A soma das coortes respeita o limite existente de 32; atingir capacidade ou
uma falha terminal mantém lacunas explícitas e exige revisão, não reset.
O estado novo precisa ser inicializado exclusivamente sob gate administrativo
antes da seleção do marker. Nenhum estado será criado automaticamente quando
o marker novo estiver ativo e o arquivo faltar. Mudança futura do marker
(incluindo motor) requer migração revisada; não reiniciar a autorização.

O supervisor D558 existente, sob a mesma trava de histórico D539, seleciona
as posições encerradas mais antigas cuja janela de Mark Price já fechou,
exclui as coortes anteriores, congela o plano D621 e publica atomicamente a
lista e o estado inicial. Um plano órfão antes do append não autoriza GET.
Usa as mesmas janelas, interlock, gates J1, claims persistentes, normalização,
páginas content-addressed, cap por batch e ausência de retry após ambiguidade.
Não altera a aquisição anual ou introduz timer, ledger, perfil, ordem ou rede
independente. O painel lê a cadeia autorizada completa e não exibe total
global se a cobertura ainda é incompleta; sem alegação de settlement.

Aceite: compatibilidade v1/v2, âncoras, caps, coortes disjuntas e seleção
determinística, atomicidade estado/plano, falta/corrupção de estado, crash,
sem nova claim após halted, exclusão de posição ativa, janela/lock/GETs,
readback de cadeia no financeiro. Testar em fixture e cópia privada,
sem selecionar marker v3, alterar serviços ou executar consultas reais.
A publicação coordenada de supervisor/guard/motor/painel, permissões de leitura
do estado no painel e gate root continuam separadas. Não forçar D639 por
benchmark isolado. Custo zero. #796.
