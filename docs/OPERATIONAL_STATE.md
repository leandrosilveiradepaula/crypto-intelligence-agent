# Estado operacional — J3 D666 / D670

Atualização: 14/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`.

## Marcos preservados e continuidade

J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada como concluída em 25/10/2026. Esse marco não significa motor, produto ou estratégia financeira aprovados. O índice permanece explícito neste estado operacional.

O histórico integral anterior está preservado, byte a byte, em [OPERATIONAL_STATE_HISTORY_20261214.md](OPERATIONAL_STATE_HISTORY_20261214.md), blob `459e0601120636c40ce70761dabb38d7a04d38d5`. O estado de 7/12, com detalhes da integração D670 e primeiros sete snapshots, também permanece no commit `3c2e55e0c93edb738e1c40fac8c8aef9fb13a773` e nos comentários #877 `7701779308` e #809 `7701923861`.

## Jornada e tarefa atual

Concluir os 12 cenários D666 de retorno e reforço único 3X, preservando resultados positivos e negativos. Issues #877 (execução/contrato), #809 (caderno quantitativo), #875 (entrega funcional anterior).

**8/12 summaries anuais completos confirmados; 7 snapshots verificados até esta atualização**: líquido 6/6, bruto 2/6. Não confundir novo summary com cópia já verificada, nem processamento da janela anual com encerramento de todas as posições.

**Job `73b63a4a9c634402b42519329aeada5b` concluído exit0**, com `D666_ALREADY_FINISHED net 6` e `D666_SLICE d660-d666-gross replay 448`. Confirmou o novo bruto breakout favorable_first, summary `0d6e1c7e289a7afdd1b7a8019a85adf644c89f427b31cb23c1b129c8898174b1`, processado até `1795564800000`. O primeiro bruto manteve summary `2ca5d407c886247a72fbb2b32b8b7d5cbe82799f4fef294224d0350df0ea3723`. Avançou SMA bruto adverse_first até `1779737100000`, checkpoint `195ee0d676c0c5e5ee1acb7f0c8b54a3c2b141c130f70b18eba26084fb897a82`. A retenção posterior foi adiada: orçamento0 e worker em activating, sem novo snapshot. Não alegar métricas do novo cenário antes de reconciliar. Registro desta rodada: #877 comentário `7702272693`.

**Próxima ação autorizada:** consultar os últimos comentários #877 e confirmar ausência de jobs concorrentes antes de iniciar qualquer tarefa VPS. O job acima está terminal e não criou novo snapshot. Verificar orçamento/worker e guardar o oitavo resultado pelo D670 integrado, sem duplicar trabalho. Retomar somente os cenários pendentes no mesmo coordenador/runtime/workspace. Não repetir cenários prontos nem inventar espera de 24 horas.

## Concorrência realmente observada

Tentativas `b42ec52bf57043cbbfc4b00843fb4361` e `8a0af3578b84498e9a4df96ac471aeb7` terminaram exit0 sem replay novo. A segunda encontrou o worker em `activating`; não contar deferimento como progresso.

Diagnóstico read-only `c321f40eb2e448d89ff6ae6cb536b6a2` exit0 às 14:25:27 UTC: orçamento 586s, sem outra unidade admin; próximo supervisor 14:36:15 UTC. Canário J1 terminal65 reconhecido pela guarda original, sem novo GET.

Diagnóstico read-only `a148b18d1f694eacb6026c2e089c93ab` exit0 às 14:26:29 UTC: worker com ciclo 14:25:50–14:25:52, exit0, depois inactive/dead/MainPID0. Timer **active/enabled desde 12/12/2026 12:58:11 UTC**, próxima ativação observada 14:26:50. Isso substitui a suposição histórica de worker desligado; não houve ativação, desativação ou alteração de timer nesta sessão. Status de serviço não prova pesquisa executada. Journal recusado por permissão do owner; não ampliar acesso nem contornar. A retomada efetiva acima ocorreu sem relaxar guardas.

## Resultados e retenção já comprovados

Job `e8d5fa195dc24315a5a8a5821782eb4e` exit0: **7 snapshots, 6.951.599 bytes, 3.016 registros entre cenários alternativos**, não trades únicos. Seis snapshots líquidos anteriores revalidados intactos. Cópias lógicas na própria VPS, não backup externo nem cópia integral da base; originais e fills preservados sem sobrescrita.

Valores em USDT, arredondados apenas nesta tabela. Realizado inclui fluxos dos ciclos abertos; não realizado usa a marca no corte. Os JSON preservam a precisão integral.

| Estratégia / modalidade | Encerradas | Abertas | Realizado total | Não realizado | Total marcado |
|---|---:|---:|---:|---:|---:|
| Rompimento, líquido | 433 | 49 | -2.110,406814 | -8.568,630822 | -10.679,037636 |
| SMA20/50 + Pivot + BB + RSI/FR, líquido | 521 | 42 | +2.502,696117 | -2.851,260416 | -348,564298 |
| Bollinger Squeeze, líquido | 212 | 22 | +766,016632 | -966,825213 | -200,808582 |
| Rompimento, bruto adverse_first | 409 | 49 | +2.696,531250 | -8.573,681810 | -5.877,150560 |

As duas ordens intrabar líquidas de cada família têm métricas iguais, não amostras independentes. No primeiro bruto, todas as 409 encerradas foram positivas, mas o conjunto marcado é negativo; são 458 admissões/269 reforços, contra 482/288 no líquido. Não atribuir a diferença total exclusivamente ao débito de custos, pois as trajetórias mudaram. Não selecionar estratégia por acerto de encerradas.

Snapshot do primeiro bruto `51032c7ba88e16af32d82444e089e1e9cfe735b0b39d6ec72ba447125ef61417`, 458 registros, contrato, manifesto e identidade do checkpoint. Readback no job `88129b0181fc417fabe30fd09eb58764` exit0. Diagnóstico por reforço/idade/concentração no #809 comentário `7700427911`; grupos reforçados/não reforçados não estabelecem causalidade.

## Integração, revisão e validação

D670 PR #884 integrada somente código: merge `544db5887c6dd8a2e77529fd66fb83f7b438ccea`, tree `fb5a00e129b88f75d1add3a8b8f64dbf7c0ea17c`. Head revisado `c6a840a06457ccde3553904f760ff415d4f09540`, branch `chatgpt/d670-incremental-research-retention`. Workflows desse head `49295970376` (Linux/Windows) e `49295970646` (browser) SUCCESS; revisões `6331438091` e `6332177476`, zero threads. Não representam revisão independente, aceite visual ou financeiro.

**Falha documental posterior identificada:** CI push `49307266913` do commit de estado `3c2e55e0c93edb738e1c40fac8c8aef9fb13a773` falhou em Linux e Windows porque a compactação omitiu os marcos explícitos J0 e #1. Browser `49307266883` SUCCESS. Esta atualização restaura o índice factual, sem alterar `scripts/check_docs.py`, testes, código do motor ou gates. Validação local direcionada dos marcadores inclui casos negativos; CI integral do novo commit deve ser conferida antes de alegar verde. Não repetir o run antigo sem corrigir a causa.

Arquivador `scripts/archive_d666_completed_research_d668.py`, blob `59b9e6b7364dbc21a3f4caeb876433e81acd685b`. Ação `snapshot --mode net|gross --confirm-incremental-result-snapshot`: reconstitui ledger original, verifica contrato/config/policy/manifesto/cadeia/summary, escrita exclusiva, reserva de disco, readback e LONG+SHORT. Não altera catálogo nem dispara replay; usar loader do runtime original, não motor atual de main.

## Pins e contrato de continuidade

Runtime D666 `8c3ad959e468cd1538c844aecb9c0a96f5059645`; política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`. Config bruto `e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928`; líquido `6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943`.

Coordenador `scripts/continue_j3_return_research_d666.py`, commit `21095e5b8a097eb772b6a86595629034c805a952`, blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`. Mesmo workspace privado, owner não-root, canal autorizado, runtime/cgroup/locks/fontes/contratos e timers verificados; exclui somente a própria unidade admin comprovada. Fatia até600s, timeout externo780s, sem executor paralelo.

Contrato:49 ativos mais contexto BTC,25/11/2025 a25/11/2026 UTC, fim exclusivo. Pesquisa não vinculante, sem saldo/ROI de banca fictício; referência1USDT/50x, reforço único3X por novo sinal na mesma direção durante ciclo negativo; sem stop/fechamento obrigatório no zero. Quatro alvos1,5/3/5/10% de preço,25% cada, rearmados após reforço. Líquido:5.5bps/fill, slippage3bps, funding observado conforme modelo, não settlement real. Consultar `J3_RECOVERY_RETURN_D666.md` e JSON originais.

## Pendências e limites

Restam quatro cenários brutos. D669 sem reforço está PREPARADO, não executado: plano `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829`, config líquido `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, bruto `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f`; única mudança intencional `recovery:null`. Iniciar somente após D66612/12 e equivalência exata das demais condições.

D668 integrada `d03dd51cb4cd79198ec48c036c86a98ae0c65899`; importação no catálogo exige12/12 e painel D667 realmente selecionado/compatível. Aceite visual/gate administrativo local D667 permanecem pendentes. Retenção privada não significa resultado visível no painel. Telegram adiado.

Rotina agendada observada com `requires_user_action=true` e resultado vazio, execução `c32267c7-b5ac-8324-8d2b-673ccf111689`; ação específica não informada. Não reativar cegamente, criar substituta ou alegar continuidade fora da sessão.

Nenhuma ordem real, gasto, publicação, alteração PAPER/perfil/serviços/timers, abertura de holdout, nova coleta ou escolha de estratégia. Falha anterior do chamador `collection_budget(120)` corrigida para720 dentro do contrato, sem relaxar guardas. Custo adicional R$0,00.
