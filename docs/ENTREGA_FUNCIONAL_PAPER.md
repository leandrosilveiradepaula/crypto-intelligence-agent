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
| Recuperação do motor | Publicada; ciclo completo aprovado | D616: recuperação REST, histórico e stop terminal; 55 regressões e 14 installer PASS; D617 recuperou 215/215 registros reais em 27,607s sem alterar a cópia; D618 preflight flat/terminal PASS. CI Linux/Windows/browser aprovada. D609/D610 supersedidos. Primeira lease D616 concluída sem fallback e nova sessão iniciada automaticamente; STOP e custos reconciliados, #796 comentário7493943582. |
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

## 07/12 — primeiro fechamento após D616

Às 19:00 UTC (16h BRT), N50 coletou e persistiu 50/50, 2819 frames,
zero faltantes/falhas. Motor D616 permaneceu ativo e abriu automaticamente
uma posição PAPER SHORT às 19:00:15.699 UTC com stop e dois alvos.
Readback: 216 posições, 215 fechadas, 1 aberta, 220 intents; histórico
acessível, zero ordens reais. Operador em observing_public_lease, zero
fallback e heartbeat fresco. Ainda não há resultado terminal da lease D616
ou confirmação de saída dessa posição. Evidência #796 comentário7493042244.

## 07/12 — aceite do ciclo completo D616

Primeira sessão concluiu normalmente às 19:41 UTC, primary_leases_completed=1,
held_only_fallbacks=0, orders_sent=false; nova sessão automática iniciou
19:41:42 UTC. Funil: 50 closes, 1200 candles warmup, coorte completa,
831199 callbacks ticker, 21955 callbacks de saída, 1 entrada.
ZECUSDT SHORT encerrou por STOP às 19:06:15.348 UTC; 0.06 inicial =
0.06 encerrada + 0 restante. Bruto -0.2166, taxa modelada 0.05228676,
slippage modelado 0.02614338, líquido pré-funding -0.29503014 USDT.
216 posições encerradas, zero abertas, 220 intents na leitura.
Quantidade e custos reconciliados. Evidência #796 comentário7493943582.
Núcleo funcional PAPER aceito. Saídas parciais e residual têm evidências
anteriores/isoladas; não foram exercitados nesta operação. Funding em
runtime, proteção contínua/nativa e rentabilidade não aprovados.

## Usar agora

O núcleo PAPER já pode ser utilizado pelo operador com acesso autorizado:
abrir o painel no navegador pelo túnel SSH local descrito no documento de
acesso, consultar posições e histórico e editar parâmetros para sessões
futuras. As posições existentes conservam seus parâmetros de abertura.
Nenhum usuário, chave ou regra de firewall nova é necessário se já houver
uma conexão SSH autorizada que permita encaminhamento local.

## Encerramento da entrega

Ações de aceite funcional:

1. D615/D616 publicada em 07/12: recibo PO PASS, zero abertas, sem reinício
   forçado. Novo processo iniciou 18:38:48 UTC, serviço running, checkout
   e árvore exatos D616, painel e N50 preservados. Operador em
   observing_public_lease, zero ordens, zero fallback na leitura inicial.
   Leitura direta /proc/cwd indisponível (exit1); configuração e processo
   corroboram rollover. Evidências #796 comentário7492940576.
   Não repetir publicação.
2. Concluída: primeira sessão D616 terminou normalmente, stop executado e
   nova sessão iniciou automaticamente. D608 não elimina limites do provedor.
3. Pendente: PO comprovar abertura do painel no dispositivo por túnel privado
   autenticado existente e navegação. Se acesso não existir, autorização
   específica para provisionamento mínimo; não criar acesso sozinho.

Não inventar aceite do dispositivo, não criar novas campanhas estratégicas
nem tornar lucro um bloqueio. Nenhuma ordem real e custo adicional zero.
