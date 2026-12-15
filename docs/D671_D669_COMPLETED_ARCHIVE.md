# D671 — importar o controle D669 pelo catálogo existente

## Entrega e limite

Continuação de #877, após a conclusão D669 no PR #885. Estender `scripts/archive_d666_completed_research_d668.py`, sem criar outro importador, motor, fila ou executor. A opção explícita `--study d669` reconhece as duas baterias sem reforço; `d666` continua sendo o padrão. Os resultados financeiros não foram recalculados nem selecionados: [comparação D669](J3_D669_COMPARISON_RESULTS_20261215.md).

Esta entrega separa implementação, verificação dos arquivos reais, importação no catálogo e publicação do painel. A candidata foi testada e verificou os originais; **nenhum estudo foi importado no catálogo operacional e nenhum painel foi publicado nesta etapa**.

## Contrato de integridade

A modalidade D669 exige os hashes congelados da configuração, política, contrato, manifesto e prova de pareamento, além de `recovery=null`. Reconstrói cada cadeia de checkpoints pelo loader original e reconcilia o resumo terminal. Confere os 12 snapshots retidos por seus hashes registrados: contrato, manifesto, resumo, checkpoint terminal, quantidade de checkpoints, registros completos e prova de fonte. Um snapshot ausente, simbólico, alterado ou diferente do ledger é recusado; o importador não o recria nem corrige silenciosamente. A verificação completa inclui inventário, identidade e integridade dos 98 SQLite das duas modalidades.

As duas baterias de seis cenários devem estar completas antes da primeira cópia. Fim dos dados com posições ainda abertas é um resultado válido; não inventar encerramentos para importar. As fixtures mantêm posições abertas no corte para verificar esse comportamento.

A cópia usa o mesmo staging atômico, arquivos exclusivos, hashes de origem/destino, releitura e projeção `CrossBenchmarkQueue` do D668. O recibo existente conserva seu schema e nome; somente D669 acrescenta estudo, prova e hashes das retenções verificadas. D666 preserva formato, IDs e idempotência anteriores. Os snapshots continuam na origem; o arquivo do catálogo contém os contratos, observações, summaries e cadeias completos, com a proveniência dos snapshots no recibo, não uma cópia adicional deles.

A publicação é atômica por bateria, não uma transação única das duas. Se a segunda cópia falhar, a primeira permanece íntegra; repetir a importação verifica e reutiliza a primeira sem sobrescrevê-la. Configuração ativa é conferida antes/depois de cada publicação. Limites existentes de catálogo, 2 GiB por arquivo de estudo e reserva de 2 GiB de disco permanecem. Capacidade real deve ser medida novamente antes de importar.

Não criar `run-request.json` ou `dispatch`. Reimportar um destino que já contém esses artefatos é recusado, preservando a intenção existente; não apagar nem adotar um pedido de execução. A fila automática foi exercitada nas fixtures e não chamou o runner dos estudos importados. Importação não autoriza continuação pós-corte, replays, ordens ou mudança de estratégia.

## Identidades D669 confirmadas na leitura real

| Modalidade | ID determinístico do catálogo | Contrato | Manifesto |
|---|---|---|---|
| Bruto | d660-7f11dc728f7b952d1546e656f785bbdc | 2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e | f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2 |
| Líquido | d660-55b3ca581a4b1574833dec5cdd5431c5 | 79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241 | c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f |

São IDs calculados e verificados, **não registros já importados**. Prova bruta `f8251e51e293ddeff2e9ea1bfccc3f520b00019a4fb539a116ec667eaf568fb7`; líquida `6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858`. Os hashes dos 12 pares summary/snapshot estão fixados no importador e no relatório da pesquisa.

## Execução correta e gates

Os argumentos `verify --study d669` fazem apenas a verificação completa. `import --study d669 --confirm-completed-research-archive` exige consentimento explícito e o painel D667 ativo no pin `50d6e0166aebc632c1487b68318b8e1e579c27d6`, com cwd do processo, configuração systemd e Git coerentes. Sem confirmação ou painel compatível, a CLI recusa antes de acessar os arquivos do estudo. `snapshot --study d669` é recusado: retenções concluídas são evidências, não saídas a regenerar nesta ferramenta.

A fonte atualizada desta CLI deve ser carregada por caminho sobre o checkout original limpo `8c3ad959e468cd1538c844aecb9c0a96f5059645`. `verify_snapshot_runtime` confere o caminho efetivo do loader, SHA e ausência de alterações. Não atualizar o runtime congelado para obter a opção nova, não trocar contratos e não executar pelo handler HTTP. A verificação D669 e todas as importações passam por esse gate; a verificação parcial D666 e seu modo incremental mantêm o comportamento anterior.

O coordenador deve usar o canal administrativo autorizado, owner não root, job curto e limitado pelo orçamento real D661/D558, sem atravessar janelas protegidas ou manter processo esperando. Locks D666/D669, dos workspaces e do catálogo são preservados. O helper `import_completed` é interno: fixtures usam catálogo temporário; operação real usa a CLI e seus gates, nunca chamada direta para evitá-los.

A versão observada do painel em 15/12/2026 permanece D663, ativa e sem daemon-reload pendente, leitura `33ab32301641ec85c2d5aaf34512a1d4874116ee1cea80a8ddb263edbbb427ff`. Publicação D667 exige revisão visual e gate administrativo próprios. Este desenvolvimento não dá esses aceites, não altera serviço, perfil, banco PAPER, backup ou acesso.

## Evidências técnicas e reais

Base `d2c4b6c571d89dfc8f227f02dace188e8fbc3707`, CI pós-merge 49587693251 e browser 49587693257 concluídas com sucesso. Candidata do importador `f91eeda42af3657ff419abbf4569403bdca58ce0`; testes novos `d6ffa76103159b9e40c3d5b2a03a35da710f2556` em `tests/test_d671_d669_archive.py`.

Job `083894a4259240d3ba5c03f1ed3f3514`, completed/exit0/output_truncated=false: **18 testes PASS, zero falhas/erros/skips**, abrangendo D668 anterior e D671. Casos: ambas as modalidades, 12/12 antes de copiar, projeção real do catálogo, posições abertas, nenhuma execução pelo worker, idempotência, segunda cópia interrompida, conteúdo alterado, snapshot ausente/symlink, SQLite/prova adulterados, modalidade/estudo trocados, capacidade/disco e gates de consentimento/painel/runtime. Log SHA256 `3e28aa40b0578a2d2686258d67fef8433a9ff96c9ca8979423655c408f6c7adc`.

No mesmo job, após reconferir os guardas, a candidata carregada sobre o runtime original executou `verify --study d669` nos arquivos reais: **6 summaries + 6 snapshots brutos e 6 + 6 líquidos verificados**, incluindo os 98 SQLite. Saída canônica de duas linhas guardada privadamente, SHA256 `2d9480378c8fd91f851ccf8ce4d88bb4d1ae8a85d8a384c01da2100db01b1dc8`. Nenhuma aquisição de mercado, replay, alteração de original ou importação no catálogo operacional. Esta é validação técnica de integridade, não nova validação de rentabilidade.

Staging isolado `1f3462f0938e4850b453aa8e434c9a58` terminou exit0. Tentativas `f016a82b98e849b888fbe13c5c7a7fa4` e `0ad00cf929b5402fa570c2d8e6bc1b37` foram deferidas antes de escrever pelos guardas reais; não houve erro de pesquisa nem relaxamento de proteção. Não atribuir a essas tentativas os testes do job posterior.

A revisão, CI do head final e eventual merge de código/documentação devem ser conferidos no PR desta entrega e registrados em #877. Não herdar sucesso de CI de outro SHA nem confundir merge com publicação. Sem Codex alegado, gasto, ordens reais, holdout D549 ou automação nova.
