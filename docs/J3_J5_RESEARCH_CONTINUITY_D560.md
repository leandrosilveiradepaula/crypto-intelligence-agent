# D560 — continuidade integrada P1–P5 (30/11/2026)

PO autorizou as cinco prioridades simultaneamente. D558 e D554 foram
instalados pelo PO, recibo CIA_INSTALACAO_COMPLETA=PASS e conferência
remota em #788 comentário 7291522280 e #783 comentário 7291523100.
Base trade 2.790.640/5.245.798, mark 0/5.587.323, funding consultado
648/648; pausa 10006 até 01/12 20:00:19 UTC. Não tocar no coletor.

## P1 e P5: uma cadeia offline, sem coletor novo
O timer candidato cia-post-collection é separado do timer de aquisição
D558 e não muda seu estado, serviços, guardas, ritmo ou rede. Só roda o
D547 existente após estado D558 completo, pin do executor D555 e runner
conferidos, relatório horário compatível com o plano/perfil e preflight
real. O processo é owner não-root, sem rede IP (PrivateNetwork/AF_UNIX),
prioridade CPU/IO reduzida e limite de 24h. O runner mantém lock D539.
Claim exclusivo antes de replay; falha preserva claim e relatório
temporário, sem retry/overwrite. Preflight busy adia sem claim; outros
erros ficam latched. Relatório existente é validado, não repetido.

Após relatório fino, compara D550 com horário, congela as oito entradas,
seis saídas e contrato D549 no MESMO executor D555 que fez desenvolvimento.
Não abre validation/holdout até registro externo do digest (GitHub #4).
Após registro comprovado, o owner pode usar a CLI D560 com
--register-contract-sha256 DIGEST --registered-github-comment-id ID
--confirm-external-registration. A CLI exige receipt/contrato/relatório
compatíveis, grava registro exclusivo e não lê reserva. A alegação do
operador não é verificação online. O mesmo timer offline executa D549
validation e holdout sequencialmente sob o lock D539, 96 cenários cada,
48/168h, sem seleção por lucro. Retoma apenas partição ainda não claimed
após relatório anterior íntegro; claim sem relatório ou falha antes da
claim bloqueia sem retry automático. Os
30/60/90d precisam de amostra separada.
Não confundir congelamento com teste OOS concluído. Mudança de perfil
ou engine invalida a comparabilidade; não reescrever resultados.

## P2–P4: pesquisa e monitoramento
O filtro anual aceita todas as oito entradas, combinável com seis
saídas e cinco horizontes, com identificação da hipótese/saída e média
condicional por caminho completo (indisponível se funding não casado).
Mesmo relatório/grade; sem classificação automática por lucro ou recomendação.
Resumo das oito entradas segundo filtros atuais e 600 pares D542 (8 x 5 x 15)
no mesmo relatório, diferença A-B para saídas selecionadas com funding completo.
Não calcular diferença entre resoluções/estratégias ou pares incompletos. A projeção de posição PAPER mostra progresso
de quantidade encerrada, checkpoint e lista de ordens de saída
simuladas; botão de atualização, refresh serializado, invalidação da
paginação anterior e limpeza de intenções quando diário indisponível. Não
altera regras de execução, parciais/runner, alavancagem ou perfil.
P3 aprimora leitura/comparação, não novo motor de saídas. Decisões sobre
novos parâmetros dependem de evidência e permanecem configuráveis.

## Gates
Código e testes candidatos; CI Linux/Windows/browser, revisão e
integração antes de executar o instalador root-controlado pinado
install_post_collection_d560_once.sh --confirm-offline-research-only SHA TREE HOST.
Instala somente as duas unidades offline, marker final, sem tocar D558/PAPER. Não instalar
durante coleta/replay, não modificar D558. Timer offline só será
habilitado após gate administrativo, nenhum endpoint público. Testes
mockados de espera, claim, falha, ausência de retry, congelamento,
navegação mobile de todas entradas, médias/funding e estado offline.
Sem backtest novo real, OOS, liquidação validada, ordens ou custo.
