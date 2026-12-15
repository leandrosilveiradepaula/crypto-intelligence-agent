# D669 — controle pareado sem reforço, resultados parciais de 14/12/2026

Atualização de evidência em15/12/2026: consulta terminal do job59e, sem novo experimento. #877 comentário7735789690; #809 comentário7735828219. O nome deste relatório permanece como referência estável; o histórico anterior está preservado no Git.

## Escopo e estado comprovado

Issues #877 e #809; achados originais #809 comentário7706785759, operação #877 comentários7706577429/7707213056. Esta entrega continua a pesquisa autorizada pelo PO, sem mudar produto, perfil PAPER, fonte ou regras de entrada/saída. D66612/12 permanece preservada. D669 tem **2/12 cenários completos e reconciliados**, os dois rompimentos líquidos. SMA líquido adverse_first está parcialmente processado até22/10/2026 03:05UTC; fonte bruta D669 não preparada na última evidência válida. Não apresentar esta amostra como matriz completa.

O job59e478ec7a684e30bb69abf7d27187d8, antes com status desconhecido após recusa de consulta, foi consultado pelo mesmo canal autorizado: **completed/exit_code0/output_truncated=false**, duração425.391s. Confirmou a segunda cópia de resultado e avanço do SMA. A consulta não executou novo replay nem refez hashes dos arquivos privados. Novas execuções readonly retornaram blocked/exec_unavailable e blocked/job_unavailable; nenhum novo job_id. Detalhes e próxima ação em OPERATIONAL_STATE.md. Não confundir disponibilidade de consulta com disponibilidade de execução, nem indisponibilidade da ferramenta com falha de pesquisa.

## Desenho da comparação

Única diferença estrutural entre contratos: objeto recovery de D666 com multiplier3, exit_mode normal_partials e post_stop nulo passa a recovery=null. Período25/11/2025–25/11/2026UTC, fim exclusivo;49 ativos não BTC e contextoBTC; referência1USDT/50x por entrada, capital não vinculante, sem stop estratégico. Mantidos os mesmos indicadores/sinais, quatro parciais1,5/3/5/10% do preço ×25%, custos5,5bps por fill, slippage3bps e funding observado no modelo. Sem janela de encerramento artificial e sem abrir holdout.

Prova integral pré-replay: mesmas datas, membros, labels, política, indicadores e metadadosBTC/preço/cobertura; igualdade de5.130.720 linhas de barras (trade/mark/funding/cobertura) e79.481 linhas de sinais estratégia/instante/direção/regime em49 SQLite. Essas contagens não são operações. Fonte local já existente; nenhuma aquisição de mercado. Identidade/hash/integridade verificados na execução anterior, não repetidos nesta consulta terminal.

Reforço afeta a trajetória, ocupação por ativo, saídas e novas entradas, portanto a diferença de PnL não é obtida simplesmente retirando custos das mesmas operações. O pareamento identifica a diferença entre duas regras no mesmo simulador e histórico; não estima retorno futuro, executabilidade ou causalidade fora desse contrato. Capital não vinculante não representa carteira financiada, saldo/ROI de banca ou sobrevivência de conta Cross finita.

## Rompimento líquido — resultados anuais

Cada regra foi executada nas duas hipóteses intrabar: adverse_first e favorable_first coincidiram integralmente nas métricas, excluído apenas intrabar_order. A tabela resume uma linha de resultados por regra; não somar as duas hipóteses como amostras independentes. Valores exatos em USDT; realizado total inclui fluxos de ciclos ainda abertos; marcado=realizado+não realizado, sem antecipar custos de saídas futuras.

| Métrica | D669 sem reforço | D666 com3X |
|---|---:|---:|
| Admissões |408|482|
| Encerradas |359|433|
| Ainda abertas |49|49|
| Reforços |0|288|
| Realizado total |477.650504947918|-2110.406813789390|
| Não realizado |-1117.890407330381|-8568.630822073491|
| **PnL marcado** |**-640.239902382463**|**-10679.037635862881**|
| Taxas de fills |21.703000000000|71.159300781250|
| Slippage |11.838000000000|38.814164062500|
| Funding líquido debitado |402.558495052082|4884.886473945640|
| PnL de preço realizado |913.750000000000|2884.453125000000|

No controle,355 encerradas positivas e4 negativas; fechado líquido818.784313273820. As posições abertas fazem o realizado total e o resultado marcado diferirem do PnL das encerradas. Alocações acumuladas408USDT não são banca, patrimônio ou limite de perda. Foram72012 oportunidades de sinais,408 admissões e71604 ocorrências de ocupação, conforme contagem do motor; não confundir oportunidades com trades executáveis.

| Direção do controle | Encerradas | Abertas | PnL marcado USDT |
|---|---:|---:|---:|
| LONG |134|30|-29.315650081885|
| SHORT |225|19|-610.924252300578|
| Total |359|49|-640.239902382463|

## Decomposição exata da diferença

Sem3X menos com3X = **+10038.797733480418 USDT**. Isso reduz a perda final no rompimento deste histórico, mas não torna o controle positivo.

| Componente da diferença | USDT |
|---|---:|
| Diferença de PnL de preço das trajetórias |+5480.037289743110|
| Menor débito de taxas |+49.456300781250|
| Menor slippage |+26.976164062500|
| Menor débito líquido de funding |+4482.327978893558|
| **Total** |**+10038.797733480418**|

Identidade conferida com Decimal80: diferença marcada = diferença de preço realizado e não realizado menos as diferenças assinadas de taxas/slippage/funding. Não atribuir toda melhora a taxas, nem chamar funding de taxa de negociação. As cobranças de uma conta real não foram verificadas. Nenhuma conclusão sobre SMA/Squeeze sem reforço é possível antes de seus próprios resultados.

## Risco de trajetória permanece

| Diagnóstico do modelo | Sem3X | Com3X |
|---|---:|---:|
| Pico de exposição nominal a mark USDT |12097.740789674917|138897.059214005962|
| Drawdown do PnL marcado USDT |11288.493320067575|138842.360647891429|

São medidas do caminho em capital não vinculante, não margem recomendada, perda realizada, retorno sobre banca ou liquidação real. O controle reduziu esses valores neste caso, mas ambos continuam elevados; menor perda no corte não certifica segurança. Não remover ativos/perdas retrospectivamente, escolher SHORT-only ou promover configuração com base neste resultado.

## Evidências, integridade e preservação

Última verificação do runtime original limpo: `8c3ad959e468cd1538c844aecb9c0a96f5059645`. CLI existente scripts/run_j3_cross_benchmark_d660, checkpoints e contratos imutáveis, sem mudança de motor. Auditorias readonly `c6689e3e2e274300ae0f717c99c11083` e `5456788a7f2d45f9b5f047dc1c2bd105`, ambas exit0, reconstituíram53 checkpoints por rompimento. Relatório reconstruído coincide com summary terminal; conferência independente Decimal80 de registros/contagens, fluxos, agregados realizado/não realizado/fechados/direções e zero reforços. Comparação integral entre summaries retornou INTRABAR_DIFFERENCES {}. Não equivale a certificação externa da fonte, auditoria de todo o motor ou validação fora da amostra.

| Identidade | SHA256 |
|---|---|
| Config líquida D669 |456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374|
| Contrato líquido D669 |79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241|
| Manifesto líquido D669 |c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f|
| Prova exata pareada |6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858|
| Summary adverse_first |801e17c28640f1ac7420de1aa9c49924b3bbd8eccce561c061314c3b5913ff6d|
| Checkpoint final adverse_first |87fe28fbba602f7e43c0d4d5c75b0eebbba55e6cf2c76b90cedbab0c42368c3f|
| Summary favorable_first |7ece2b1c0626392d11d09c891594ca072b5ad5aa7dd523f3013d31807b0fd55c|
| Checkpoint final favorable_first |1f0f61962e3928020dda30872656292087615597714c255c7e3affc85c5f0cf8|
| Snapshot adverse_first |9ca24a7b93cdcd814a1205c20ff08740a5900fa460722f13be2d8b9e8d4457cd|
| Snapshot favorable_first |931d874db7d44f4759bed0308aaeb1326545c54ead56860363314d424ea82ca2|
| Relatório de retenção/comparação inicial |f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58|
| Recibo de revisão/retenção de dois resultados |daee4fbb0723b9d5f97d5aca1072e7d081ff30691c8bb7f9c7e5c866fb46ba0a|
| Checkpoint SMA líquido adverse_first, parcial |f0f34fdfadb0431d1bfaa4fd5a07b68cd059424884e25fca435542061640731e|

Baseline D666 líquido: contratoab68bda71536508fa367490e873cca9fd55ecd0375c774fcb43709d94455da2d, manifesto4871f9bbf062a88a7962488203ca271a64ae7835c30daf974e93a9cf7ea97c63. Summaries39837696ab77376e341b9e47c05bdcbdb22b394e4605194d25080cbfcf4844c2 e855bad6fb548fa52adc5b14258e42f25e0a7761d78c040714405a7cd79bd50d5. Comparação anterior leu o snapshot D666 correspondente, conferiu sua identidade e contabilidade; nenhum baseline alterado.

Job05f4f7f1f6984a19b19937cc4d053ba8 exit0 confirmou o primeiro snapshot,766290 bytes/408 registros, sob research-d669/verified-result-snapshots/<summary>.json. Schema d669-verified-result-snapshot-v1 preserva contrato/manifesto/prova/cadeia/summary/records; funções puras do helper D67059b9e6b7364dbc21a3f4caeb876433e81acd685b sobre loader original, escrita exclusiva atômica, reserva2GiB e readback. Relatório comparison-net-f195933e973d022232278b10c54b6cd3c4983c557ef7e6bd107042d9ea602f58.json também gravado e relido. Naquela leitura a segunda cópia ainda não estava confirmada; o job59e resolveu essa pendência, conforme registro abaixo.

## Consulta terminal do job59e — evidência nova desta retomada

Retorno autorizado: statuscompleted, exit_code0, output_truncatedfalse. Principais marcadores do log:

```text
GUARDS inactive 535
D669_NEW_SNAPSHOT favorable_first: 766294 bytes; 408 records
snapshot_sha256=931d874db7d44f4759bed0308aaeb1326545c54ead56860363314d424ea82ca2
D669_REVIEW_RECEIPT 2 816 1532584 daee4fbb0723b9d5f97d5aca1072e7d081ff30691c8bb7f9c7e5c866fb46ba0a
GUARDS inactive 534
D669_ORIGINAL_NET_REPLAY 452
breakout/adverse_first: data_end; processed_until_ms=1795564800000
breakout/favorable_first: data_end; processed_until_ms=1795564800000
sma_20_50_pivot_bb_veto/adverse_first: checkpoint; processed_until_ms=1792638300000
checkpoint_sha256=f0f34fdfadb0431d1bfaa4fd5a07b68cd059424884e25fca435542061640731e
GUARDS inactive 0
D669_POST_RETENTION_DEFERRED_ORIGINALS_PRESERVED
D669_BOUNDED_SESSION_TERMINAL 425.391
```

O bloco acima é extrato normalizado do retorno, não arquivo bruto de saída. Os dois summaries de rompimento mantêm as identidades da tabela. A segunda cópia tem766294 bytes; o total das duas é1532584 bytes e816 registros. O checkpoint SMA anterior, cursor1773212700000 (11/03/2026 07:05UTC), b2d2beeaf0888341001e86543fc08f4fa137e640b20f7e4dbe3709d0883f88cc, permanece no histórico e foi superado pelo cursor1792638300000 (22/10/2026 03:05UTC). **Não foi produzido summary SMA terminal nessa saída.** A retenção posterior adiada não invalida as duas cópias já confirmadas antes do replay.

Conferência aritmética nesta retomada, usando Decimal80 sobre números transcritos do relatório/log: PASS para913.75−21.703−11.838−402.558495052082=477.650504947918; realizado+não realizado=−640.239902382463; soma LONG/SHORT; diferença versus D666=10038.797733480418 e sua decomposição; soma de bytes/registros das duas cópias. Não confundir essa checagem local com nova leitura, rehash ou auditoria das fontes privadas.

Cópias lógicas na mesma VPS, não backup externo/base integral nem resultado importado no painel. Próximo passo após restabelecimento do canal autorizado: verificar estado real/guardas e continuar a CLI líquida original a partir do checkpoint atual; não repetir rompimentos nem D666. Preservar SMA/Squeeze ao completar, preparar bruto pareado depois. Não presumir progresso adicional, preparação bruta ou lucro. Nenhuma ordem real, gasto, alteração de serviços/timers/acesso/PAPER, aquisição de mercado, holdout ou publicação nesta retomada.
