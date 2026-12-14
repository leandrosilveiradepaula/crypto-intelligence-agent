# Estado operacional — J3 D666 / D670

Atualização: 14/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`.

## Jornada e tarefa atual

Concluir os 12 cenários D666 de retorno e reforço único 3X, preservando todos os resultados. Issues #877 (execução/contrato), #809 (caderno quantitativo), #875 (entrega funcional anterior). **7/12 cenários completos e 7 snapshots verificados**: líquido6/6, bruto1/6. Conclusão da janela anual de entradas não significa encerramento de todas as posições.

O histórico integral anterior foi preservado, byte a byte, em [OPERATIONAL_STATE_HISTORY_20261214.md](OPERATIONAL_STATE_HISTORY_20261214.md), blob Git `459e0601120636c40ce70761dabb38d7a04d38d5`, proveniente do commit `544db5887c6dd8a2e77529fd66fb83f7b438ccea`. Nenhuma evidência histórica foi apagada. Este arquivo concentra a retomada atual; consultar o histórico e documentos específicos antes de atuar em outras frentes.

## Execução confirmada e próxima ação

Job `88129b0181fc417fabe30fd09eb58764` terminou **exit0**, confirmou o primeiro bruto e avançou breakout favorable_first bruto até `processed_until_ms=1793024400000`, checkpoint `32ed24ce007ab069fe2b3161f16d3c6b5c2bb7b3e0a45947f888aaaf31758796`, ainda sem summary final.

Última tentativa `1af86f4592074dc186931bcf03c1ed8d`: **exit0**, `D666_DEFERRED_PROTECTED_WINDOW`, orçamento0 e `RETENTION_DEFERRED_PROTECTED_WINDOW`. Não iniciou replay nem criou snapshot. Os jobs administrativos desta sessão estão terminais; reconsultar o estado real antes de agir. Deferimento não é avanço nem falha dos dados.

**Próxima ação autorizada:** ler últimos comentários #877 e conferir jobs/timers/orçamento. Sem concorrência e com janela permitida, retomar o MESMO coordenador/runtime/workspace a partir do checkpoint acima. Após cada fatia terminal, guardar novos summaries completos pelo D670 integrado, sem concorrência e com orçamento seguro; registrar hashes/contagens/métricas em #809/#877 e neste estado. Não repetir cenários concluídos nem inventar espera de24h.

## Resultados e retenção

Job `e8d5fa195dc24315a5a8a5821782eb4e` terminou **exit0**: **7 snapshots, 6.951.599 bytes, 3.016 registros entre cenários alternativos**, não trades únicos. Seis snapshots líquidos anteriores revalidados intactos. São cópias lógicas independentes na mesma VPS, não backup externo nem cópia integral da base. Originais, observações, checkpoints e fills preservados, sem sobrescrita.

Valores em USDT, arredondados apenas nesta tabela. Realizado total inclui fluxos dos ciclos abertos; não realizado usa a marca no corte. Os JSON privados preservam a precisão integral.

| Estratégia / modalidade | Encerradas | Abertas | Realizado total | Não realizado | Total marcado |
|---|---:|---:|---:|---:|---:|
| Rompimento, líquido |433|49|-2.110,406814|-8.568,630822|-10.679,037636|
| SMA20/50 + Pivot + BB + RSI/FR, líquido |521|42|+2.502,696117|-2.851,260416|-348,564298|
| Bollinger Squeeze (`sq_w04_v15`), líquido |212|22|+766,016632|-966,825213|-200,808582|
| Rompimento, bruto adverse_first |409|49|+2.696,531250|-8.573,681810|-5.877,150560|

As duas ordens intrabar líquidas de cada família chegaram às mesmas métricas; não são amostras independentes. LONG/SHORT reconciliados com o total e registrados no caderno. No bruto, todas as409 encerradas foram positivas, mas o conjunto marcado é negativo mesmo sem custos: fechado+2558.234375000000, realizado total+2696.531250000000, não realizado-8573.681809505506, marcado-5877.150559505506. São458 admissões/269 reforços, contra482/288 no líquido; não atribuir a diferença total exclusivamente ao débito de custos, pois as trajetórias também mudaram. Nenhuma estratégia promovida ou escolhida; não confundir acerto de encerradas com resultado de todo o conjunto.

Bruto summary `2ca5d407c886247a72fbb2b32b8b7d5cbe82799f4fef294224d0350df0ea3723`; snapshot `51032c7ba88e16af32d82444e089e1e9cfe735b0b39d6ec72ba447125ef61417`,458 registros/fills, contrato, manifesto e identidade do checkpoint terminal. Evidências completas: #877 comentário `7701779308`, #809 comentário `7701923861`. Preservar todos os resultados positivos e negativos.

## Integração, revisão e testes

D670 **PR#884 integrada somente código**, merge `544db5887c6dd8a2e77529fd66fb83f7b438ccea`, tree `fb5a00e129b88f75d1add3a8b8f64dbf7c0ea17c`. Head revisado `c6a840a06457ccde3553904f760ff415d4f09540`, branch `chatgpt/d670-incremental-research-retention`. CI do head exato: workflows `49295970376` (Linux/docs e Windows) e `49295970646` (browser) **SUCCESS**; jobs finais Linux `151680171211`, Windows `151680167718`. Timeout Node anterior passou no rerun sem alterar teste. Revisões técnicas `6331438091` e `6332177476`, zero threads pendentes; não são revisão independente, aceite visual ou aprovação financeira. Prova real de retenção/readback nos jobs acima. Nenhuma publicação de produto decorre do merge.

Arquivador `scripts/archive_d666_completed_research_d668.py`, blob `59b9e6b7364dbc21a3f4caeb876433e81acd685b`. Ação `snapshot --mode net|gross --confirm-incremental-result-snapshot` reconstitui ledger original, confere config/policy/contrato/manifesto/cadeia/summary terminal, preserva formato v1, usa escrita exclusiva atômica, reserva de disco, readback, idempotência e conservação LONG+SHORT. Não altera catálogo nem dispara replay. Deve importar o loader do runtime original, não o motor atual de main.

Falha operacional `abee3d537999419aab56bc8cebfdf7a3` foi argumento120 inválido de `collection_budget`; corrigido chamador externo para720, sem relaxar guards ou alterar código, contratos e dados.

## Pins e contrato de continuidade

Runtime original D666: `8c3ad959e468cd1538c844aecb9c0a96f5059645`, checkout limpo. Política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`. Config bruto `e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928`; líquido `6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943`.

Coordenador único `scripts/continue_j3_return_research_d666.py`, commit `21095e5b8a097eb772b6a86595629034c805a952`, blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`. Usar a mesma área privada D666 já identificada no histórico/recibos, como owner não-root, pelo canal VPS autorizado. Confere runtime/cgroup/locks, fontes, configuração, outros jobs, worker e janelas dos timers. Remove da checagem de concorrência somente a própria unidade administrativa comprovada. Fatia de replay até600s, timeout externo780s. Não substituir runtime por main nem criar executor paralelo.

Contrato congelado: fontes previamente coletadas/pareadas,49 ativos mais contexto BTC,25/11/2025 a25/11/2026 UTC (fim exclusivo). Modo não vinculante sem saldo/ROI de banca fictício; referência1USDT/50x, reforço único3X por novo sinal de mesma direção durante ciclo negativo, sem stop e sem fechamento obrigatório no equilíbrio; quatro alvos1,5/3/5/10% do preço com25% cada, rearmados após reforço conforme contrato. Custos líquidos5.5bps/fill, slippage3bps e funding observado conforme modelo, não settlement real. Ver `J3_RECOVERY_RETURN_D666.md` e os JSON originais antes de interpretar parâmetros.

## Bloqueios, pendências e limites

Restam cinco cenários brutos D666. D669 sem reforço está PREPARADO, não executado: plano `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829`, config líquido `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, bruto `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f`; única alteração intencional `recovery:null`. Iniciar somente após D66612/12 e verificar equivalência restante. Comparação retrospectiva reforçados/não reforçados não estabelece causalidade.

D668 integrada anteriormente `d03dd51cb4cd79198ec48c036c86a98ae0c65899`; importação integral no catálogo exige12/12 e painel D667 realmente selecionado/compatível. D667 segue com aceite visual/gate local administrativo pendentes, não executados nesta sessão. Retenção privada não significa resultados já visíveis no painel. PAPER/perfil/serviços não modificados; não presumir nova versão efetiva. Telegram adiado por decisão do PO.

A rotina agendada existente foi observada pausada com `requires_user_action=true` e resultado vazio, execução `c32267c7-b5ac-8324-8d2b-673ccf111689` em14/12. Não foi informada a ação específica faltante. Não afirmar execução agendada ativa, reativar cegamente ou criar substituta para contornar esse estado. A execução interativa autorizada funcionou e é distinta da continuidade agendada.

Nenhuma ordem real, compra, publicação, mudança de perfil, abertura de holdout, alteração de fontes/serviços/timers ou escolha automática de estratégia nesta atualização. Custo adicional R$0,00. Autonomia em sessão não comprova continuidade fora dela.
