# D649 — diário de operações e resultados

## D649 — operação orientada a resultados (PO, 09/12)

O PO acessou o painel D648 pelo túnel Windows e enviou captura privada. A conectividade desktop foi comprovada, mas rejeitou a utilidade da tela inicial: havia contagem de intenções/posições e controle de pausa, sem resposta imediata sobre entradas, ganhos e perdas. P1 de composição funcional, não defeito do motor. O resultado financeiro completo existia sob demanda e dependia de banca fictícia; usuário não precisa informar banca para saber o que ganhou/perdeu. D649 entrega a visão operacional com P&L acumulado, ganhos/perdas e acertos pré-funding, funding condicional com cobertura explícita, custos, oito operações recentes com datas/preços/margem/alavancagem/ROI e saídas, histórico completo filtrável e paginado, agregação por ativo e curva de fechamentos pré-funding. Preservar ações, detalhes técnicos e pesquisa. Backend read-only usa as mesmas traces D619, flows e limites D621/D635, reconcilia por posição e total, não presume funding/mark-to-market; nenhuma ordem, alteração de perfil, requisição de mercado ou mudança de acesso. Uma leitura completa automática ao entrar na área e atualização manual, sem polling pesado a cada 15s. Não mostrar banca inventada. Capturas privadas do PO não publicadas; QA visual e aceite da nova entrega ainda necessários. Manter D648 em operação até gate.

## Critérios de aceite

- GET owner-local /api/paper-trades, no-store, mesmo host/segurança, nenhuma mutação. Relatório único e estável de até4096 posições, dados de fills e custos do D619, funding por posição somente quando a mesma reconciliação autorizada D621/D635 produz limites; soma reconciliada, sem atribuir funding ausente a zero, sem expor IDs internos. OPEN/PARTIAL exibem fluxo com custos de abertura e saídas já preenchidas, não PnL de mercado. Datas de entrada e fechamento reais do diário; preço médio de saída ponderado; ROI sobre margem inicial, não variação percentual do ativo. Filtros de resultado explícitos pré-funding; coluna separada de líquido condicional. Totais de encerradas não misturam fluxo das abertas. Nenhuma banca exigida no resumo; cenário antigo continua disponível.
- Operação prioriza resultado total/ganhos/perdas/acerto e operações recentes. Histórico pesquisa todas as posições sem pedir páginas ao servidor por filtro, 25 por página, busca ativo, direção, resultado e período pela saída (abertas: entrada). Detalhe de cada operação, sem confundir intenções ou demonstrações. Financeiro agrega encerradas por ativo e curva de PnL de operações fechadas, não curva equity. Conteúdo mobile e desktop no mesmo design system, sem dados inventados.
- Ler automaticamente uma vez na área relevante; timestamp e aviso quando revisão do diário muda, atualização manual. Não adicionar polling financeiro pesado; manter painel responsivo. Erro sem zeros presumidos. Preservar endpoints existentes, motor D644, D648, locks, permissões e gate de publicação. Testar reconciliação com diários reais de fixture, funding positivo/negativo/ausente, LONG/SHORT, parcial, filtros e screenshots. Não declarar aprovação visual a partir de CI.

## Evidência inicial

Head técnico9c2b75304896e6faef47d1f94bd73f56f24d7d05/tree c2bc90c5eec9af1e293b2c68105fc4ec345fb29f. Job3cbb3631629e44a384363ddc5d00d955 exit0: 28 PASS, HTTP real com 2 posições descartáveis, parcial e encerrada, fluxo -1.4925675 USDT, funding ausente não presumido. Job3a4128ece05d4cb49296a725ba31678f exit0: leitura da candidata em checkout temporário como owner, 261 posições reais encerradas, 261 funding reconciliadas, bruto 0.913110700, taxas 15.44504456286, slippage 7.722522281430, pré-funding -22.254456144290 e após funding condicional [-22.265362103238400000,-22.264546798841650000], idempotência de cálculo por posição versus D619 e coortes, payload 339747 bytes, leitura 0.544s, zero GET de mercado/ordens. Nenhuma publicação. Acabamento: revisão opaca idêntica D637, preços de entrada/saída média visíveis, atualização na área financeira, primeira dobra desktop e filtros de ganho/perda/direção em QA. Tests finais e capturas da candidata ainda pendentes.

Job2324009741cd4c7f9d613bc8c1692549 exit0: head e907c7400c2bc9721e8c44affff5a33461f8e045/tree1bd467f02922840905d55d8b3185133297734203, 61 testes PASS, HTTP real fixture2 posições, revisão idêntica D637, fluxo -1.4925675 USDT, sem ordens. Ajuste final de apresentação evita reconstruir histórico/foco a cada polling com fotografia desatualizada; aviso somente uma vez e refresh explícito. QA do SHA final ainda exigida.

## QA visual final e pacote D651

Produto visual exato 63dd640e3227c8e1266fad50ab487cbac5713c09/tree
ff237f94b960c527eae0a10e2b1876b581de4c71. CI48397757318/48397757327
SUCCESS. Artefato16333161733 SHA256 c9d838058b41be6b7a1384522fe3b2649b73d5664df5995560713b6cacedeb1d,
CRC OK,307 arquivos. Merge de teste12d353120db90efc5d923a8fe93e346df1a81454
com árvore idêntica à candidata:176/176 cenários em HTTP real e diário
sintético, zero overflow, mínimo contraste de tokens5,496:1, zero
rede pública/ordens, dispositivo remoto não autenticado.
Inspecionadas capturas operação/histórico/financeiro,390/1440, claro e
escuro. Desktop mostra totais e operações recentes na primeira dobra;
mobile mostra totais/custos na primeira dobra, recentes logo abaixo
da rolagem; busca e filtros na aba Histórico. Referência visual
contratual existente preservada; não alegar nova comparação direta
com todas as imagens Clinia ou aceite humano. Aceite visual do PO
continua necessário, capturas com dados sintéticos disponibilizadas
no chat privado.

D651 instala somente painel, pin exato do produto acima e helper
D648 fixo por blob, valida diff integral (job45b4957cc1064dbbb609b11c3b3c5635
exit0), mesmos locks/controle/research idle/rollback, histórico,
perfil e funding preservados. Reconciliar GET paper-trades com
financeiro D637 existente e revisão de sessão; sem POST de teste,
sem reiniciar motor. Job9970dcd9150345c29c07837783a11d2d exit0 em
a774466dfc7893c16580f23df0192995dbb422f6:26 testes do pacote/predecessor
PASS; preflight owner RO 261 posições/261 funding reconciliadas,
mesma revisão, totais e linhas reconciliadas,0,638s,0 market GETs
e ordens. Código do instalador separado do produto visual pinado.
CI do pacote e revisão final pendentes. Publicar painel antes
do motor D650 pois o helper exige D644 instalado. Root/TTY e
aceite visual obrigatórios; não executar por merge ou job remoto.
