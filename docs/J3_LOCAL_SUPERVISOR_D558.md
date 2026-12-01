# D558 — supervisão permanente da aquisição anual na VPS

## Decisão operacional

Em 30/11 o PO solicitou eliminar a dependência de automações do chat:
a madrugada anterior não coletou porque o monitor externo foi desativado.
O D557 de recuperação J1/PAPER está efetivamente em execução; não
interrompê-lo nem iniciar concorrentes. D558 substitui a futura retomada
manual/externa do histórico por um timer systemd local persistente,
executado como o mesmo owner cia-probe, sem privilégios administrativos
no runtime, e sem outro coletor.

## Funcionamento

- Reusa plano D528, permit D551, shards, páginas, D543/D536 e os locks
  existentes. Uma chamada limitada a 50 GETs espaçados 10 s por slot.
  A janela UTC :18–:21 encerra novos pedidos antes de :34; a :36–:39
  antes de :52. Margem de 30 s, timeout de serviço 17 min, nenhum
  aumento de quota. O guard verifica J1/REST/WS e pesquisa quiescentes;
  atrasos fora da janela não fazem GET.
- Estado owner 0700/0600, canônico e atômico, preserva plano/permit,
  contagem esperada/salva, último slot, prazo, claim inflight e causa.
  Reboot durante pausa ou entre lotes não exige ChatGPT. Reboot durante
  lote ambíguo mantém a claim e bloqueia retomada cega; revisão do
  resultado é necessária. Dados parciais não são descartados.
- Cada lote é precedido de contagem offline. Divergência não é
  incorporada automaticamente. Ao 10006, interrompe imediatamente,
  reconcilia páginas preservadas sem GET; somente progresso positivo
  e ausência de outra falha permitem novo slot após pelo menos 24h
  do terminal (mais conservador que o limite observado). Zero progresso,
  acesso/region restriction, gap, erro desconhecido ou estado inválido
  param. Não aumenta pacing nem troca fonte, endpoint, IP ou identidade.
- Trade completo passa a mark 5m, preservando janela mark de 390d
  do plano anual existente. Depois preflight offline D547 com funding
  consultado. Não inicia replay automaticamente nesta primeira entrega;
  não lê reservas D549, não altera perfil nem ordens.
- Dois ExecCondition exclusivamente para REST fallback e rotação J1
  consultam o estado compartilhado: claim ativa, pausa 10006 ou
  falha ambígua bloqueiam REST sem criar nova claim de ranking. WS
  confirmado não recebe o guard. O supervisor dá prioridade à J1,
  deferindo se timers/serviços não estão saudáveis. Não se trata de
  corrigir automaticamente toda falha J1: recuperação de rank com
  causa desconhecida continua separada D556/D557; classificação de
  falha e recuperação automática limitada precisam de aceite próprio.

## Disponibilização

Somente após D557 terminal, conferência da saúde J1, ausência de
campanha/pesquisa e desativação confirmada da automação externa.
O administrador revisa último terminal real e cobertura offline:
clean budget/complete ou 10006 com ganho positivo, ausência de gaps/
outros bloqueios, plano e permit exatos, prazo de pausa conservador
(0 somente se terminal limpo). Nunca inicializar a partir de falha
desconhecida/sem progresso. Fixar SHA e árvore integrados e conferir
blob do instalador. Chamar como root, uma vez:

`install_local_supervisor_d558_once.sh --confirm-reviewed-terminal SHA TREE HOST PLAN_SHA PERMIT_SHA TRADE_SAVED MARK_SAVED NOT_BEFORE_MS DEFER_UNIT`

DEFER_UNIT é o job D557 real (terminal) ou none somente quando a
ausência de recuperação foi revisada. Instala código root controlado
separado, inicializa estado owner após leitura offline, verifica
unidades e dois drop-ins, habilita apenas o timer; não substitui o
runner, não reinicia J1, não faz GET durante instalação. Requer janela
segura e J1 saudável; falha preserva estado e código para revisão,
remove somente unidades novas e desativa o timer. Não alterar outros
projetos. Verificar job/timer, primeiro lote real e pausa/reinício
antes de declarar aceite operacional. Sem custo adicional.

## Evidência e limites

Testes offline da máquina de estado, persistência, slots, pausa,
no-progress, escopo, mark e unidades; CI não prova disponibilidade
real da API. D558 ainda não instalado no momento da implementação;
D557 continua sob gates reais. Dados históricos 2.646.760/5.245.798
(50,45%), mark 0/5.587.323, último terminal 29/11 01:00:08 UTC.
A aquisição completa não implica lucro ou validação financeira.

## D564 — separar rotação dispensada de falha e retomar com espera fundamentada

01/12 02:36 UTC: D563 antecipou o prazo após 6h24m de pausa (job
01a04676a1bb49ee83a0b38926244762 exit0); o tick real não fez GET porque
J1 rotate estava Result=exec-condition: o próprio rest-gate D558 havia
adiado a rotação às 02:01 UTC. J1 WS 50/50 às 02h, nenhum concorrente,
coorte revalidada offline (job 0260bb6b66b94b3c9703fe9b13670b0d, idade
15,416h), logo rotação de 36h ainda não devida. Não confundir com nova
rejeição do provedor. D564 mantém os gates anteriores; reconhece somente
exec-condition do guard exato com WS recente e epoch integralmente
revalidada com pelo menos 1h de margem antes de 36h. Falha real, expiração,
configuração inesperada, serviço concorrente, WS inválido ou fallback
REST ativo continuam vetos. Logs agora discriminam os motivos.

D564: para novo retCode10006 inequívoco com avanço persistido e quota
sem headers (ou reset observado válido no intervalo 0..10 min), pausa
local de 1h (>= reset observado + 60s), sem retry interno, mesmos slots,
50 GET e 10s de pacing. Não é garantia da Bybit: documentação oficial
https://bybit-exchange.github.io/docs/v5/rate-limit e /docs/v5/error
explica janela por segundo e cabeçalhos, não fixa 24h para 10006.
Headers presentes com reset desconhecido/fora do limite do parser
latch para revisão, preservando cobertura; zero progresso mantém halt
e guard de 24h originais. 403/access/region/outros erros não relaxados.
D563 antecipação única já aplicada, não encurtar estado legado novamente.
Schema D558 permanece idêntico, compatível com executor D560 instalado.
Não alterar ranking, perfil, motor PAPER, fontes/IP, limites ou reservas.
D461 já reusa snapshot exatamente igual; reaproveitamento inter-horas
exige preservar proveniência/tempo de cada vela e contrato de dados,
não foi alterado aqui. CI/revisão e release isolado do supervisor
pendentes; não substituir checkout em uso nem iniciar campanha paralela.

### Release isolado D564

`upgrade_local_supervisor_d564_once.sh --confirm-supervisor-code-only SHA TREE HOST`
reusa o timer D558, instala checkout root-controlado separado e apenas
override de WorkingDirectory/ExecStart do supervisor. Mantém o checkout
D558 original dos guards J1/REST e seus hashes, state D558 e D560 intactos.
Testes focados offline como owner, SHA/tree integrados após CI, janela
UTC :05–:08 ou :42–:49, sem coleta/pesquisa/rotação concorrente, timer
pausado somente durante a troca e restaurado antes do aceite. Sem start
manual de serviço, nova autorização de rede ou migração. Falha restaura
o override e timer e retém o checkout novo para revisão. Não instalar
enquanto houver lote ativo, não alterar deadline existente na migração.
