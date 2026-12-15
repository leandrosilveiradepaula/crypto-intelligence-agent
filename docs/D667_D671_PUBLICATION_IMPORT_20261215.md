# D667/D671 — publicação confirmada e estudos disponíveis no catálogo

Data: 15/12/2026. Continuação operacional da issue #877; achados financeiros em #809. Código integrado pelo PR #886, main de referência `cd792004cfb57d2b429664fefa0cf38a6e800135`, árvore `2a19403b92db3a0d729a450243c46c80481ef9c9`. Esta entrega não implementa outra esteira nem repete pesquisas: publica a versão já preparada e importa resultados concluídos pelo comando existente.

## Publicação local e confirmação independente

O PO executou o instalador pinado em terminal administrativo interativo e retornou D667_SELECTION=PASS, D667_PAPER_MOTOR=PRESERVED, D667_MARKET_WORK_REQUESTED=NO e D667_ORDERS_SENT=NO. Não houve emulação de TTY ou publicação pelo conector. O instalador usado é `deploy/vps/publish_d667_return_lab_once.py`, blob `95c2b91bc5a60ae018af788cd7a8377c61073d98`.

Job de confirmação `753922828c4e4ae5b963232f01c7aa4f`, completed/exit0/output_truncated=false: funções de leitura do instalador original verificaram recibo, intenção, aceite, bytes de seleção, runtime/cwd, sandbox, compatibilidade do backup e timers. O motor original D663 foi comprovado, sem nova seleção/restart. HTTP, controle, financeiro e histórico passaram pelos verificadores existentes. O prefixo 44 coortes / 56 posições / 59 GETs da autorização de funding foi preservado; esses números não são contagem global de trades.

| Evidência | SHA256 |
|---|---|
| Recibo de publicação | 541abe1ad9962b250acbe96a2538126269942fda73b08698afde40d8fe58a522 |
| Intenção de publicação | 9bb0807bb710db7ce2247962b40f3b86daaa9749c3d1da7485252a6e3b1a31fb |
| Aceite D667 | 4dc327bce75a86567cb2ea94000cf16f16796ba12519672965e05e88081e5c05 |
| Perfil ativo preservado | 7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e |
| Objeto de fila antes da importação | 3d5fafd3601a837e133b9ecf00c86118dbfdbe7438645983d8001bdab4cf845d |

Pins efetivos: painel `50d6e0166aebc632c1487b68318b8e1e579c27d6`, worker offline `79b7aa90770fa54523db95d93a7fdd84a10cf3e8`, backup `4f62c4da3176b3d90defcfd8f3b14bedf30e06aa`; motor preservado `d25541494c0102064bb119f3be7a71fb2043c454`. A compatibilidade e o timer de backup foram conferidos; não foi criado novo ponto de backup nesta sessão.

## Importação operacional concluída

Job `c5d54c05cf4445d09eecfb574f711e57`, completed/exit0/output_truncated=false. Executou a CLI original D668/D671, blob `f91eeda42af3657ff419abbf4569403bdca58ce0`, primeiro `import --study d666 --confirm-completed-research-archive`, depois a mesma CLI com `--study d669`. Nenhuma chamada direta ao helper interno para contornar os gates. Owner não root, painel D667 ativo e loader original limpo `8c3ad959e468cd1538c844aecb9c0a96f5059645`, preservando contratos, política congelada e fontes.

Os guardas D661/D558 e locks originais permaneceram. Orçamento inicial 720s, prazo global limitado e reconferência antes de cada estudo. Espaço inicial 6.126.993.408 bytes; limite superior das fontes adicionais 1.561.866.004 bytes; reserva de 2 GiB mantida. Após as cópias, 4.568.469.504 bytes livres na leitura terminal.

| Estudo / modalidade | ID do catálogo | Cenários | Arquivos copiados | Bytes de conteúdo |
|---|---|---:|---:|---:|
| D666 3X bruto | d660-3ff78426c6235de3d84206aa0a4e10dd | 6 | 380 | 393057877 |
| D666 3X líquido | d660-0d94d191f7f2fb37d58a44265d1e8ef7 | 6 | 379 | 395286624 |
| D669 sem reforço bruto | d660-7f11dc728f7b952d1546e656f785bbdc | 6 | 378 | 385819816 |
| D669 sem reforço líquido | d660-55b3ca581a4b1574833dec5cdd5431c5 | 6 | 379 | 387701687 |

Total: 24 cenários em quatro novos registros, 1.516 arquivos e 1.561.866.004 bytes de conteúdo, sem contar os novos envelopes de pedido cadastral/recibo. Não são 24 estratégias ou amostras independentes. O catálogo passou de 8 registros / 84 cenários para **12 registros / 108 cenários**. Os oito estados anteriores foram comparados antes/depois por digest e permaneceram idênticos. Perfil e checkout original também permaneceram inalterados.

| Modalidade | Recibo de importação SHA256 |
|---|---|
| D666 bruto | 916fe8ec16deca7b4ed5f5d14dd2b7468d450ede7d59a03f8ff86dc73798586d |
| D666 líquido | 8a135788bc13990889c0e77e8793f0b3d44c461402b06fc487dfe21d9b1b2275 |
| D669 bruto | 679e989fa86513c91ab280acbb74cf60570f24f40e1738317a5f883c25a03339 |
| D669 líquido | cac1b340a30ebddab307aa8f43bce61b059c59309034235a2a4774c5eb6720f0 |

Saídas completas da CLI: D666 SHA256 `2fcd15a9292b7ad18ce0ce2915a453047b8496f96db96ce4150a7ea4726ffff9`; D669 `5f8f4f7f38ef21c947691b13c010412ccec29bc9d15449004537c0f7e94860c8`. Os recibos foram relidos, os seis resumos por arquivo de estudo reconciliados com a projeção, e a ausência de `run-request.json` e `dispatch` foi confirmada nos quatro destinos. Importação não solicitou trabalho de mercado, continuação pós-corte ou ordens.

## Leitura pela API efetivamente instalada

Job independente `f1282da370b342719bc31801b13dee24`, completed/exit0: consultou o endpoint real do painel em loopback, não fixture nem resposta simulada. Listagem HTTP igual à projeção local e quatro relatórios HTTP com seis cenários cada, status finished_scenarios e pedido de execução ausente. Conferiu estudo, custos, capital não vinculante, identidades dos resumos e valores de encerradas/abertas, realizado/não realizado e marcado contra os resumos originais. Os 24 resumos da janela anual foram encontrados; não reconstruiu outra vez as cadeias ou refez backtest.

Publicou e releu o comprovante privado `d671-catalogue-http-readback-v1`, digest **e3ad4961634d0817286a184a5fc56be5e25ce2febf0c4e26f30cc9938ba98b41**, no checkout técnico D671. O log foi truncado no transporte, mas a saída terminal e o recibo persistido registram os quatro relatórios, 24 cenários importados e 108 totais. Host externo recebeu 403. Perfil preservado, zero GET de mercado, zero ordens e `remote_device_verified=false`. Essa prova do servidor não equivale a ter aberto o navegador autenticado do PO.

Os assets do painel ativo expõem Pesquisa, seção **Benchmark anual · retorno das estratégias**, botão **Consultar configurações e resultados** e seletor **Configurações salvas**. A listagem atual mostra nomes das estratégias e os oito últimos caracteres do ID: `0a4e10dd` (3X bruto), `5d1e8ef7` (3X líquido), `f785bbdc` (sem reforço bruto), `dd5431c5` (sem reforço líquido). Não clicar em solicitar nova execução para consultar estudos já completos.

## Limites preservados e continuidade

D666 e D669 continuam com resultados originais, posições abertas no corte e ressalvas dos relatórios [D666](J3_D666_RESULTS_20261214.md) e [D669](J3_D669_COMPARISON_RESULTS_20261215.md). Importação não promove estratégia, reclassifica PnL como saldo de banca, apaga perdas ou fornece dados posteriores inexistentes. Cópias do catálogo e retenções continuam na mesma VPS, não proteção externa ou novo backup integral da pesquisa.

Esta etapa de publicação/importação está concluída. Não repetir instalador ou importações por falta de atualização do navegador. A próxima verificação de uso é a consulta pelo acesso privado já existente; eventual divergência de tela deve ser diagnosticada contra os IDs e a API acima. Continuação das posições de pesquisa abertas depende de fonte sucessora genuína e escopo próprio. Telegram e diagnóstico separado da coleta permanecem pendências anteriores; não declarar saúde global da coleta com base nesta entrega.

Sem novas pesquisas, holdout D549, gasto, ordens reais, alteração do perfil ou seleção financeira. A publicação local foi feita pelo PO; o coordenador só verificou e importou pelo canal autorizado. Todos os jobs citados terminaram. A issue ampla #877 não é encerrada automaticamente pela disponibilização destes relatórios.
