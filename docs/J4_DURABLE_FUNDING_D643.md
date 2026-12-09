# D643 — capacidade proporcional e transparência financeira PAPER

## Contexto e operação comprovada

D642 integrada em 34066335f90b418e8b62789730a42958c1dbd351, CI push
48305097770/48305097881 SUCCESS. PO executou a seleção local em 09/12:
cap 30, histórico preservado, nenhum restart, perfil/ordem/custo.
Job 1db4fd28b79747baaceb1b3f8c062a9a exit0 confirmou receipt D642,
prefixo 8/8 intacto, 13 posições/13 GETs novos, limites30/16/128/500,
interlock runtime true, 259 fechadas/255 reconciliadas/4 fora,
nenhuma consulta pendente nos lotes. Não confundir nova capacidade
selecionada com prova de execução do primeiro lote posterior.

## Entrega estrutural

O limite técnico de 32 coortes foi dimensionado para poucos lotes grandes.
Cada lote rolling não vazio e disjunto usa pelo menos uma posição.
D643 eleva o limite interno da cadeia até MAX_POSITIONS já existente
(4096 traces no inventário), sem ampliar o inventário, a autorização
real ou a quota histórica máxima de GETs. Mantém o limite de 32 para
pins legados no marker root, e lê políticas v3 anteriores, inclusive
caps redundantes. Para capacidades acima do teto anterior, o cap não
excede a quota aprovada de posições nem o limite de inventário.

A migração proposta do marker D642 eleva somente 30→128 coortes,
igual à quota de128 posições, preservando 16 por lote,500 GETs cumulativos
e todos os planos, bytes e counters dos estados anteriores. Não agrupar
artificialmente por tempo nem atrasar funding. O teto de inventário
4096 e a autorização finita de posições/GETs continuam explícitos.

A validação de inventário fechado usa índice único por leitura de cadeia,
preserva igualdade integral de traces, rejeita sobreposição, plano vazio
ou faltante, e confirma novo e antigo conjunto em um só índice.
Benchmark exploratório job c40925505c774540a4d7d0ca747074da exit0:
partição efêmera de 254 traces reais,32 coortes0.1296→0.0293s,
128 coortes0.4740→0.0485s, resultado exato idêntico. Não é latência
integral do painel. O state rolling tem limite explícito2MiB, incluindo
writer atômico; os demais callers D448 conservam default32768 bytes.
Roundtrip de 128,512 e4094 estados sintéticos testado, sem novos GETs.

## Painel

A consulta financeira sob demanda inclui status e uso de coortes,
posições novas e GETs, obtidos da mesma cadeia de evidência e snapshot
do estado. Se a autorização ou o estado mudou durante a leitura,
recusar, não mesclar números de momentos distintos. Não expor hashes,
paths ou IDs. Exibir líquido condicional das encerradas somente quando
todas estão reconciliadas e não há pendências; separado do fluxo total
que pode permanecer indisponível enquanto houver posição ativa.
Não afirmar saldo de conta, settlement, rentabilidade ou stop nativo.
Nenhum polling de relatório integral foi acrescentado.

## Migração e evidências

Worker scripts/preflight_funding_capacity_d643.py verifica recibo root
D642, prova de prefixo dos estados8/30, planos e evidências completos,
quota preservada e compatibilidade de diário/rotas do D641. Prepara
exclusivamente um estado novo antes de selecionar o marker, sob locks
da futura publicação; órfão conflitante, falta de estado ou prefixo
divergente são bloqueados. Verificação pós-seleção permite progresso
posterior somente com prefixo imutável. Worker não escreve marker root,
não seleciona services nem realiza market GET.

Jobs owner ba7a39b0ff054997888d259929f61af3 exit0 (99 PASS) e
8963e90d627c4780a991e727efd0028d exit0 (99 PASS e preflight real,
259 posições,0 abertas/0 intents pendentes,8 lotes/13 posições/13 GETs,
242/95 legados, novo estado ausente). Job 921e14c7c7494642ad23c6ea46a4606f
exit0 no código fdcab769333f0a5d98ac31f384c5291b3aa68eb2:
103 PASS e migração em cópia isolada dos estados reais. Antes/depois
financeiro idêntico exceto limite30→128;259 fechadas/255 reconciliadas,
4 fora, líquido condicional ainda null corretamente; arquivos e
marker reais intactos, novo estado real ausente,0 GET/ordem.
CI geral/navegador e revisão do head final antes da integração.
Publicação coordenada posterior deve selecionar painel/guard/
supervisor/motor compatíveis antes do marker novo e preservar rotação
natural; requer instalador revisado e gate root/TTY. Não usar o
instalador D641 original sobre D642. Nenhuma nova intervenção do PO
até pacote de publicação pronto. D642 permanece operacional.
