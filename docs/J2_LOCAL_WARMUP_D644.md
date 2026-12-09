# D644 — warmup causal com reaproveitamento da coleta local

## Objetivo e limite

Reduzir as consultas REST repetidas durante a preparação dos 50 ativos
sem mudar o perfil, indicadores, critérios de entrada, risco, saídas,
timer, regras de frescor, universo ou autorizações financeiras.
A D643 está selecionada na VPS; D644 é candidata de código e permanece
desativada na operação. Não usar a D644 para refazer pesquisa estratégica.

## Implementação

O motor continua selecionando seu N50 atual pela admissão D451.
Reaproveita uma janela horária completa de um símbolo somente quando
a identidade do contrato (símbolo, lançamento, linear/USDT) é compatível
com a seleção atual. O leitor revalida D316 no relógio original de captura,
o digest de admissão, o escopo, as identidades, os payloads e seus recibos.
Cada vela histórica deve ter sido recebida antes do início da preparação.
Divergências de valores, ausência de qualquer vela, identidade incompatível
ou fonte indisponível impedem o reaproveitamento desse símbolo.
A consulta REST original continua como fallback para a janela inteira
do símbolo, sem retries adicionais nem alteração do pacing D539.
Os checkpoints D608 permanecem utilizáveis somente para o mesmo escopo,
hora, horizonte e fonte REST. Arquivos D461 existentes são preservados.

O arquivo exclusivo local-history-d644 contém histórico integral por
símbolo com origem real WS ou REST, comprovantes originais das velas WS,
hash da admissão histórica, janela, lançamentos, relógios e contadores.
Não reclassificar WS como REST nem REST como WS confirmado.
O snapshot é relido e validado antes da junção D462. O último fechamento
de decisão continua exigindo o próprio callback D451, journal confirmado,
mesmo escopo, lançamento, relógio e limite original de 3s. A avaliação
usa o mesmo número de velas e as mesmas fórmulas. Identidade das intenções
continua por símbolo/fechamento, não por hash de origem.

J1 permanece fonte somente leitura, não recebe novos privilégios.
Se WAL/SHM seguros já existem, usar transação SQLite read-only com
query_only. Se não existem, copiar apenas o arquivo principal estável
para diretório temporário privado, confirmar tamanho/inode/mtime/ctime
e ausência dos companions antes/depois, validar quick_check, abrir
somente a cópia como immutable. Nunca ignorar um WAL real ou abrir a
origem como immutable. Companions incompletos, corrida, corrupção ou
permissão indisponível levam ao fallback REST. Leitura limitada a oito
epochs relevantes e journals de até 64 MiB. Snapshot máximo12 MB,
horizonte24..122, sem novo processo agendado.

A opção --reuse-local-history é explícita, desativada por padrão,
real-only, depende de --auto-capture-rest-warmup e
--serialize-rest-with-history. Mantém observação das posições abertas
durante warmup. Diagnóstico d644_local_warmup_complete indica contagens
de símbolos históricos WS/REST, horas, GETs registrados no snapshot,
REST retomados e epochs rejeitados, sem IDs/símbolos. GETs registrados
no snapshot são os da criação, não novas consultas numa releitura.
Não há nova publicação automática, alteração de unit ou perfil.

## Evidências e limitações

D643: main84162a2cf8f8463861c2a5c7a16325b574e973f0,
tree9adeb700793c18dcc6eda1ece60da6bb416c0ede.
CI push48311215550/48311215559 SUCCESS. PO selecionou localmente D643;
job907bbb10401440db821cfe7a2a0e5755 exit0 confirma recibo, prefixo,
9 lotes/17 novas posições/17 GETs, limites128/16/128/500,
259/259 fechadas reconciliadas,0 pendências, líquido condicional
-23.6959707032384 a -23.69515539884165 USDT, leitura3.867s.
Painel D643 PID1469143; motor ainda PID1464617 da versão D641,
unit D643 selecionada, interlock false até rollover comprovado.
Sem reset, ordens ou custo.

D644 job611f125f84834d059ecec5599d6094bc exit0 em
7a33b6ec3496f0b346e74acea29e60c108906426: 8 testes novos e
73 regressões existentes PASS (motor, warmup, coleta e continuidade).
Job1e13d701411d440b925a990452641264 exit0, replay read-only com
perfil atual: de 12 janelas REST originais, nove tinham escopo J2
posterior completo para comprovar retrospectivamente lançamento
e último fechamento; três excluídas explicitamente. Nos nove ciclos,
450 decisões por ativo idênticas (normalizando apenas digest de
proveniência), 342 janelas locais WS completas e valores idênticos
ao REST, 108 símbolos exigiriam REST, redução potencial76%.
As 450 últimas recepções passaram no gate3s; 116 hipóteses idênticas.
Leitura local0.2448..0.5285s, zero epochs rejeitados nesses ciclos.
Nenhum GET de mercado ou ordem. A identidade derivada da recepção
J2 posterior serve exclusivamente ao ensaio retrospectivo, nunca
à admissão prospectiva. Não representa taxa de acerto, resultado
financeiro, garantia de economia live ou prova de ciclo operacional.

Job2f498668c12f463b8d7bbbee0f016e22 exit0: SQLite3.45.1,
WAL ativo read-only funcionou, WAL dormente sem companions deu
SQLITE_READONLY_DIRECTORY; seis epochs recentes tinham ambos
companions. Correção usa cópia privada estável no caso dormente.
Jobd7fc9dead1a043569dbe6f855b6c950b exit0 no head técnico
1986882a4998241c66b54cdaeea660a424aa0c70:
9/9 testes D644 e29/29 regressões PASS, incluindo cópia dormente
com diretório sem escrita e sem criar companions na origem.

## Próximas ações

Revisão e CI no head final, sem selecionar antes de confirmar o
rollover real D643. Consolidar instalador coordenado D644 que
preserve o marker de autorização128/16/128/500 e seus contadores,
sem ampliar acesso ou alterar perfil. Demonstrar em operação PAPER
pelo menos uma preparação N50 completa com diagnóstico de origem,
GETs efetivamente observados, fechamento causal e comportamento
de fallback/rate limit. Não fazer release independente de pequenos
ajustes. Acesso móvel autenticado ainda requer ensaio do cliente.

## 09/12/2026 — pacote de publicação motor-only preparado

D644 inclui deploy/vps/publish_d644_local_warmup_once.py, helper D643 pinado pelo blob765caea797e370f23dc4ebba7517f0f4147c7ab8, comparação integral das árvores com allowlist explícita. Mantém painel, supervisor, manifest e guard D643: nenhuma migração de funding, nome e bytes do state iguais, repin somente motor_commit e drop motor com --reuse-local-history. Locks D539/perfil e root/TTY; exige rollover real D643, compatibilidade e prefixo estável antes de seleção. Rollback somente antes do drop, depois recuperação de receipt com arquivos exatos; sem restart. Scratch WAL dormente no J2 já gravável, sem ampliar permissão. Pins/recibos/configs reais command2eb656ea396d9da998a4365e0334398ab25a5dfa4e7b4d8bd655230600d2a1e9. Job8151870304164dd38bb0bdf6cb1dd94b: 35 PASS mas preflight recusou checkout owner como root; corrigido para verificar interlock pelo D643 root instalado. Jobac708339d845479f9e722bdfb7f9d0df exit0 confirmou compatibilidade259/0 abertas/0 intents,9 coortes/17 posições/17 GETs, state idêntico. Jobb47021a4ce684bc5a90000b7c89ca505 falhou em fixture que usava limite legado D641; corrigido para contrato D643. Job4f7413b7563e453ca87091780f7f166e exit0 no head técnico4e2833d4f2f69a9dae0e240ad4ca7a30f896be6d/tree d466d2607c459b3288646fb63a238982544d443d:9 testes do instalador+84 regressões PASS, preflight real sem alteração, prefixo f7ebc1740aaa9f435772bef148438c3a496b6849d7c081134f2a0a33ad6f1fda. Joba7b9b5af70b54e71b48d71eb3f9c0ce3 exit0:19 arquivos alterados todos permitidos, código compartilhado idêntico, repin simulado somente em memória sobre arquivos reais, mesmo prefixo/estado/marker real. D643 motor ainda PID1464617 iniciado13:00:51UTC com lease3590s; unit selecionada D643, interlock false na última leitura. Nenhum serviço alterado, mercado GET ou ordem. Revisão/CI no head final, rollover comprovado e gate administrativo antes de selecionar D644. Mobile cliente pendente.

## 09/12/2026 — D643 runtime confirmado; D644 pronta para gate de CI

Job f9b46eb0497a4b22981713b2f5d7f9df exit0 confirma runtime D643 pelo interlock real e pin84162a2cf8f8463861c2a5c7a16325b574e973f0, nove lotes completos/17 GETs, sem ordens. Rollover natural observado às14:00UTC, sem restart manual. Job d52cc923c2e941e2a0a38d87ec9f57c6 exit0 sobre head e58c443f937ca87e11515796ffd73ddf18fb0064: runtime_verified=true, ready_for_motor_selection=true, ready_for_compatible_held_selection=true, state_file_unchanged=true, prefixo9/17/17 preservado, zero GET/ordens. Command 6dfb2138395c0b8fdcfc3eca2d0e12ea24502ac2469f6f34f50c54b1350b4bf0 confirma fechamento J1 14:00UTC 50/50 sem faltantes. Após rollover houve ciclos curtos com fallback sem posições mantidas, último funnel ainda rate_limit_no_retry/rest_warmup (command2de70ee5fa19925c8e7747f15bd436900db888eb6754b86319219528e60a78df); runtime novo não equivale a coorte de pesquisa concluída. D644 continua prioridade.

Painel D643 job2aae6af34f9b4fb2a542d312628992c6 exit0: nove rotas HTTP200 (home3ms, assets1ms, perfil1ms, posições1.767s, histórico1.289s, operador5ms, laboratório4ms, histórico de pesquisas21ms), sem escrita ou ordem; cliente móvel autenticado ainda pendente. Estado anual consultado somente leitura jobdfd47bc942044f97ae41b2f2ace03327 exit0: trade5245706/5245798, mark5584323/5587323, mark_gaps0, halted/no_progress, block_rest=false; não reabrir campanha ou pesquisa estratégica antes do aceite funcional.

CI e58c443f: docs/Linux e navegador verdes, Windows job148350888621 falhou exclusivamente no hash do helper checkout CRLF (4257 testes,850 skips; caminhos já corrigidos). Corrigir apenas teste da representação Git em Windows; manter pin byte-a-byte Linux e gate root reais. Nenhuma alteração de motor/instalador na correção. CI final e revisão do head exato, merge, seleção local D644 e prova do primeiro ciclo completo ainda pendentes. Sem alteração perfil, estratégia, acesso ou custos.
