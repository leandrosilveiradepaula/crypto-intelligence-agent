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
de limites ou âncoras requer migração revisada; não reiniciar a autorização.
Uma troca somente do SHA de motor conserva a identidade e o arquivo da
autorização; o interlock continua exigindo o novo processo real pinado.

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

### Ensaios de 08/12
Head 9bed95ae30c430b9a76604884aa9fb545f450312: job owner
7eab3c71e638413fadb97e512afa969a exit0, 61 testes PASS sem skips, incluindo
D621/D624/D635/D636/D637/D638 e lifecycle D640. Job owner
1effab482aa94e5e9970e4809642372b exit0: diário real 246, coortes antigas 242,
4 elegíveis, 3 raízes de funding e 3 GETs pendentes; marker/batches intactos,
nenhuma escrita ou GET. Limites usados apenas para ensaio, sem seleção.
A primeira tentativa de job usou cwd não aceito (job_unavailable);
reexecução no checkout autorizado funcionou. Painel ProtectSystem=strict,
sem InaccessiblePaths e ProtectHome=no; leitura v3 deve ser ensaiada na
seleção, sem ampliar acesso. D639 CI pós-merge completa SUCCESS.

Head 5da20e0093d0e5176003d9f5313ba122b9e4a499: job owner
65a651bdde64420892b4d40692e5f675 exit0, 63/63 PASS; preflight owner real
confirmou 242 posições/95 GETs legados, 4 elegíveis/3 GETs pendentes,
estado v3 ainda inexistente, marker e lotes legados inalterados, zero GET
e modo somente leitura. Os valores 8 coortes/16 posições por coorte/
128 novas/500 GETs foram parâmetros de ensaio, não seleção autorizada.
Nova projeção J5 distingue posições fechadas fora do lote e consultas
pendentes dentro do lote; cobertura sobre encerradas, nunca saldo real.

### D641 — publicação coordenada e continuidade sob disputa de trava

A mesma janela D558 de início de lote recebe um hint de aquisição da trava
para D640 quando o último lote terminou e ainda há capacidade, ou quando
existe lote ready com saldo de GETs. Hint somente leitura, pode ser positivo
sem novas fechadas; o tick travado valida elegibilidade e todos os gates.
Não altera timer/janela/retry de GET, nem inicia consulta sob lock ocupado.

Preflight pode combinar a validação de coortes com as verificações de
posições/rotas AUTO2/AUTO4 e perfil do predecessor D636, usando o código
D627 existente. Release coordenado proposto no mesmo PR: painel compatível
v2/v3 primeiro, depois guard/supervisor/motor e marker, preservando a
rotação natural do motor, locks e J1. Gate root/TTY local e limites explícitos.
