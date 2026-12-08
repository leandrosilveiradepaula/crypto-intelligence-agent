# D641 — seleção coordenada de produto PAPER (candidata)

Uma única operação administrativa local com root/TTY, SHA e tree exatos
e quatro limites de autorização explícitos. Predecessor D636 motor/guard/
supervisor 0fa31d7d55be70223a15ee0f4f49a18981e336cb e D637 painel
6dbfc33302cf3e39bb4cff818ccfab5305c3ea1c. Pins e digests reais lidos na VPS
(command41fa430cc89cbda4c973224130d1e02063479f5d96c116d5156611053ac12d18).
Reaproveitar helper D627 verificado por SHA256 e readback D638 por blob git.
Checkout root-owned e verificação integral pelo seletor existente.

1. Stage todas as cópias verificadas. Preflight owner somente leitura,
   perfil e AUTO2/AUTO4 compatíveis, lotes antigos 242 posições/95 GETs
   completos, sem pendentes de OPEN. Não exigir posições flat se rotas
   legadas compatíveis; não ativar parâmetros de risco.
2. Sob lock do perfil, verificar pesquisa idle, substituir somente
   WorkingDirectory do painel e reiniciar **apenas** painel. Readback
   perfil, histórico, annual, HTTP privado, financeiro v2 e preservação
   dos demais units. Receipt próprio. Se falhar antes do receipt,
   restaurar a override anterior (não apagar arquivos privados).
3. Sob D539 e perfil, validar J1/slot já existentes e identidade motor,
   inicializar estado rolling vazio antes do marker, preservar lotes
   anteriores. Backup dos arquivos root, troca atômica guard, manifest,
   verificação do seletor, novo preflight, marker v3 e override motor.
   Daemon-reload sem restart motor. Validar painel v3 e chain somente
   leitura. O funding novo aguarda interlock da rotação natural.
4. Falha antes da substituição do drop motor restaura somente guard/
   manifest/marker; painel novo permanece compatível v2. Estado vazio
   não aprovado pode ser reutilizado somente se os bytes forem válidos.
   Falha após fronteira motor não desfaz seleção possivelmente ativa;
   requer revisão explícita. Receipt idempotente não exige que funding
   permaneça parado, e não recria estado aprovado ausente.

O instalador não é prova de publicação. Não habilita nova porta, SSH,
timer, estratégia, perfil, pesquisa, coleta anual ou ordem real.
Os limites usados no ensaio (8/16/128/500) não foram ativados; selecionar
valores explícitos no gate. A autorização é finita e não pode ser resetada
para renovar quota sem migração revisada. Acesso móvel autenticado
continua pendente de prova de cliente. Custo adicional zero.

Ensaio anterior job2d28bb55f419481c81d94537e48e834f exit0: 26 testes
focais PASS, preflight D636 real compatível 246 posições/0 abertas/
0 intents não finalizados; 242 funding legadas e 4 elegíveis/3 GETs
pendentes, 95 GETs anteriores preservados, marker/estado inalterados.
Nenhum GET de mercado ou execução de publicação durante o ensaio.

## Evidências finais do código ensaiado

Head f18d28d1de92e9184f69583a759be5048eb22418: job owner
da00d78b2bdf4cb1a5bed71ead64560b exit0, 84/84 testes PASS, preflight
real compatível: 246 posições, 0 abertas, 0 OPENs não finalizados, perfil
inalterado, 242 legadas e 95 GETs preservados, 4 novas/3 GETs pendentes.
Job bf6e38dfee6443a4a8d843389bc7edfb exit0: leitura financeira real v2
comparada com fixture v3 vazia (mesmo resultado exceto flag), e v3 com
novo lote em cópia privada. V3 pending: 242 reconciliadas/0 fora/3 GETs
pendentes, pós-funding global null; valores pré-funding idênticos.
Estado/evidência/perfil/diário reais preservados; estado v3 real ausente.
Browser CI 48123943932 SUCCESS, geral 48123943776 ainda em execução
na leitura. Seleção de produção PAPER e cliente móvel não executados.
