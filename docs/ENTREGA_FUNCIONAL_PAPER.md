# Entrega funcional PAPER — versão inicial (07/12/2026)

## Objetivo e decisão de produto

Concluir o sistema utilizável em PAPER antes de retomar pesquisa estratégica.
O aceite funcional não exige rentabilidade. Não autoriza negociação real.
A especificação e a decisão do PO em 07/12 prevalecem sobre planos anteriores.
Esta é a referência consolidada de entrega; detalhes históricos permanecem
em #796, #788, #809 e docs/OPERATIONAL_STATE.md.

## Critérios de aceite e evidência

| Funcionalidade | Estado | Evidência |
|---|---|---|
| Coleta automática N50 | Operacional | D605 instalada em /opt/cia-n50-d605-repo; primeiro fechamento 07/12 16:00 UTC 50/50, 3996 frames, zero faltantes, evidence 4abedac4aaf11e2f12f86247c863276175f2466be867bd3acbfe76ef9af9d84a. |
| Motor automático PAPER | Operacional | D591, 211 encerramentos e 3 abertas no recibo D612. Entradas LONG e SHORT observadas; 215 intents no inventário anterior, 218 no D612. |
| Posições simultâneas | Operacional | D612 confirmou 3 posições ativas com rotas locais válidas e dois alvos por posição. Não equivale a cobertura contínua do mercado. |
| Stops, parciais e histórico | Operacional | D612: 157 encerramentos STOP, 54 TARGETS, 77 encerradas com pelo menos um alvo e 54 com dois ou mais. Conservação de quantidades em 214/214. |
| Configuração persistente | Homologada isoladamente no código instalado | D611 job f25a15fc01e4449989014be103273908 exit0: HTTP GET/POST200, reabertura200, leitor motor consistente, revisão obsoleta409, alocação inválida409, origem externa403. |
| Residual/trailing | Homologado isoladamente | D606 job 8b4e30abdd6740f5bbd8587995397d23 exit0 61 testes. Perfil vigente sem residual; não alegar execução de trailing em mercado. |
| Painel e custos | Publicado | D604, produto e6b43c39a046c612ff2b0402bdaab5291e249bca, HTTP20.557s→2.723s, D612 custos reconciliados em 214/214. Funding real e PnL de mercado não verificados. |
| Laboratório/backtests | Disponível | Estudos existentes consultáveis e arquivos preservados. Novas grades suspensas. |
| Recuperação do motor | Código final em validação; publicação pendente | D608 + D613, reconhecimento de stop terminal com residual. Versão combinada D616, 55 regressões PASS e instalador D615 14 PASS; CI final pendente. D609/D610 não foram publicados e estão supersedidos. |
| Interface móvel privada | Acesso do dispositivo pendente | Loopback e SSH existente, validação de layout na CI. Ver docs/ACESSO_PRIVADO_PAPER.md. Não expor porta pública. |

## Recibo D612

Job owner-only 5ebc46387dc945e28b6bc5f248ad7c6d, exit 0.
Código efetivo do painel e6b43c39a046c612ff2b0402bdaab5291e249bca,
tree ce4b48d810b59a59369d7aa842339470c46b87e7. Diário real em leitura,
sem copiar arquivos privados, sem alteração de perfil, rede de mercado ou
ordens. Inventário paginado 214 registros únicos, quantidade inicial =
saldo + quantidade encerrada em todos, soma de fills de saída consistente,
bruto menos taxas e slippage = líquido pré-funding em todos.
Readback antes/depois estável quanto a contagens e checkpoints abertos.
Digest canônico do inventário:
9ffdfe410ad23803a691e9960733fe67bf9b96bf504bc567943b96f1d947c8c2.
AUTO2/AUTO4: 211 CLOSED_FLAT_HYPOTHETICAL_ONLY,
3 PROTECTED_HYPOTHETICAL_ONLY; conjunto de rotas monitoradas coincide com
posições ativas. Sem stops nativos e sem confirmação de cobertura contínua.
A última lease finalizada antes dessa leitura ainda tinha abstenção por
limite REST; a sessão em curso gerou entradas novas. Não confundir esses
fatos com a aprovação terminal da sessão atual.

## Atualização operacional — 07/12, 15h BRT

N50 D605 fechou 18:00 UTC com 50/50, zero faltantes e zero falhas,
evidence 6626c8fb77a73e8e2f0e5848a3a44873156f53f792d2cefb508733012fb0376c.
Motor D591 completou a última lease sem fallback, uma primary lease
concluída (journal command b4179382928b5570fc6faac82a3b216748ac74855e4380b1fdc7396e962d6155).
Readback 215 posições encerradas/0 abertas, 219 intents, sem ordens.
Antes disso, uma falha paper_state_load foi seguida de fallback held-only
com 3142 callbacks e encerramentos naturais; diagnóstico D613 encontrou
cinco arquivos LTCUSDT fechados conflitantes com a nova posição.
A correção conserva histórico e não reativa posições antigas.

## Usar agora

O núcleo PAPER já pode ser utilizado pelo operador com acesso autorizado:
abrir o painel no navegador pelo túnel SSH local descrito no documento de
acesso, consultar posições e histórico e editar parâmetros para sessões
futuras. As posições existentes conservam seus parâmetros de abertura.
Nenhum usuário, chave ou regra de firewall nova é necessário se já houver
uma conexão SSH autorizada que permita encaminhamento local.

## Encerramento da entrega

Restam somente as ações concretas do aceite funcional:

1. D615/D616: substituir o plano D610/D609, ainda não publicado.
   Após CI, revisão e integração do head exato, confirmar novamente gate
   flat, intents e preflight N50; disparo administrativo local com script
   pinado ao merge aprovado, modo --confirm-motor-code-only srv1319424,
   produto 0b58a6295f2ab83a04385703c9abeb820b616065 / tree
   0a0ba7889df064386696db4c67c5fd41ffb24349. Não executar o instalador
   anterior. Confirmar seleção e execução real após rollover natural.
   Não parar posições, enfraquecer gate ou instalar antes da CI.
2. Comprovar sessão concluída e estado explícito do motor após publicação.
   D608 não elimina limites do provedor, nem atravessa janelas/coortes.
3. PO comprovar abertura do painel no dispositivo por túnel privado
   autenticado existente e navegação. Se acesso não existir, autorização
   específica para provisionamento mínimo; não criar acesso sozinho.

Não inventar aceite do dispositivo, não criar novas campanhas estratégicas
nem tornar lucro um bloqueio. Nenhuma ordem real e custo adicional zero.
