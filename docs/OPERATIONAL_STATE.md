# Estado operacional — J3 D666 concluída / D670 preservada

Atualização: 14/12/2026. Repositório: `leandrosilveiradepaula/crypto-intelligence-agent`.

## Marcos e limites preservados

**Implementação offline/paper** existente: o projeto **não está mais restrito à documentação**. Código integrado, validação técnica, publicação, aceite funcional/visual e aprovação financeira são estados distintos. J0 — Fundação, contratos, autonomia, CI e backlog: issue #1 encerrada como concluída em 25/10/2026; não significa produto ou estratégia financeira aprovados.

Índice de governança: **alvo D77 = operações AUTOMÁTICAS**; D382 distingue sinais horários de gatilhos e supervisão intrahorários; D383 registra **Bybit V5 linear** como plataforma operacional-alvo. São contratos existentes, não ativação: **nenhuma ordem real até gate live**, com autorização humana explícita e requisitos próprios. Esta jornada offline não autoriza chaves, acesso, configuração PAPER, serviços ou publicação.

## Entrega comprovada nesta retomada

**D666: 12/12 cenários processaram a janela anual e os 12 resultados foram preservados e verificados.** Líquido6/6, bruto6/6; três famílias e duas ordens intrabar por modalidade. Todas as combinações família/modalidade terminaram negativas no PnL marcado. Não confundir conclusão da janela de entradas com encerramento de todas as posições, nem CI com lucro.

Último replay `eafffacfbf944670bba86a669e1fddc0` terminal exit0; auditoria final `acf6e3a2b5174a969af3499f48ef5110` terminal exit0. Não há job desta retomada ainda em execução; reconsultar jobs e guardas reais antes de atuar. Nenhum cenário completo foi repetido.

Inventário final: **12 snapshots, 11.394.216 bytes e 5.076 registros entre cenários alternativos**, não operações únicas. Cópias lógicas privadas na mesma VPS, não backup externo ou cópia integral da base. Originais, resultados negativos e posições abertas preservados.

Recibo privado consolidado `d666-complete-originals-audit-v1`: `complete-originals-8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6.json`, digest `8c443dde6d8c6c26207e81e033e50ebb926de930ae661d49fe557a5cab12c3d6`. Auditoria com runtime original: contratos/configurações/política, manifests, inventários, cadeias de checkpoints,12 summaries e98 SQLite locais (49 por modalidade) conferidos por hash/identidade/integridade. Recálculo Decimal80 dos registros, realizado/não realizado, resultado encerrado e conservação LONG+SHORT. Os12 snapshots correspondem aos ledgers reconstruídos. Isso não certifica settlement de corretora, qualidade externa integral, execução/liquidez ou sobrevivência Cross finita.

Relatório e identidades: [J3_D666_RESULTS_20261214.md](J3_D666_RESULTS_20261214.md). Caderno #809 comentário `7704849952`; continuidade #877. Issues #877 (contrato/execução), #809 (achados), #875 (entrega funcional).

## Resultado consolidado

USDT, precisão reduzida apenas nesta tabela. Realizado total inclui fluxos de ciclos ainda abertos; marcado soma realizado e não realizado e não deduz saídas ainda não executadas. Pesquisa não vinculante não inventa saldo ou ROI de banca. Cada linha representa duas hipóteses intrabar com métricas iguais, não amostras independentes.

| Família | Modalidade | Encerradas | Abertas | Realizado total | Não realizado | Total marcado |
|---|---|---:|---:|---:|---:|---:|
| Rompimento | bruto |409|49|2696.531250|-8573.681810|-5877.150560|
| Rompimento | líquido |433|49|-2110.406814|-8568.630822|-10679.037636|
| SMA20/50 + Pivot + BB + RSI/FR | bruto |525|42|2632.718750|-2814.565497|-181.846747|
| SMA20/50 + Pivot + BB + RSI/FR | líquido |521|42|2502.696117|-2851.260416|-348.564298|
| Bollinger Squeeze | bruto |212|22|764.187500|-966.825213|-202.637713|
| Bollinger Squeeze | líquido |212|22|766.016632|-966.825213|-200.808582|

Acerto das encerradas não representa lucro do conjunto. No Squeeze, funding líquido creditado supera taxas/slippage em1.829131534385; nas outras famílias custos também alteram reforços/trajetórias, não apenas débito contábil. Nenhuma configuração/direção foi escolhida ou promovida. Comparador sem reforço ainda não foi executado.

## Reconciliação e histórico — não apagar versões conflitantes

O canal autorizado de jobs voltou a permitir leitura como cia-probe. Diagnóstico `b6e102b3254641c1b33079a2b81ae444` exit0 reconstruiu os nove resultados então existentes; recibo privado `2f464ea15f74234ba481a378db82882c08fe2daf0dca5476e1594a575c54e20f`. Os arquivos atuais comprovam SMA bruto525 fechadas/42 abertas/216 reforços, marcado-181.846746519232. O SHA256 dos2944 bytes do resumo transferido, `a81d0a6fe10f8525a650bed77f61e5d5ef59f89cfc14e7b736611a410755ab92`, e o digest canônico do payload `b533757b4da29c3d793a7fd0e6f85622e96e74f698522b5917bc3541cbc97df4` também foram recalculados fora da VPS e coincidem. Hash dos bytes do envelope e hash do payload são identificadores distintos.

Registros anteriores511/43 e422/43, seus números/hashes/tamanhos e checkpoints divergentes **não foram corroborados nos arquivos atuais**. A causa das respostas históricas conflitantes não foi estabelecida; não alegar corrupção ou causa resolvida. Preservação exata do estado anterior em [OPERATIONAL_STATE_PRE_RECONCILIATION_20261214.md](OPERATIONAL_STATE_PRE_RECONCILIATION_20261214.md), blob `af88c8d0bdb3d14b449501dff63391ed451f0d52`, além do commit `dbf5ec6a5c78e2a15515c3526007450633ec40ea` e comentários #877 `7703370484`/`7704050527`, #809 `7703398732`/`7704113704`. Histórico mais antigo permanece em [OPERATIONAL_STATE_HISTORY_20261214.md](OPERATIONAL_STATE_HISTORY_20261214.md).

A primeira comparação de diagnóstico falhou por igualdade direta entre objetos Decimal e strings JSON; corrigida para digest canônico integral, mantendo recálculo aritmético independente. Gate de pin recusou o helper local antigo5d5f159...; utilizou-se D670 integrado59b9e6b... sem alterar runtime. Replay `97ee9e093310497f85af842368bd8e67` concluiu décimo summary, mas invólucro exit1 bloqueou retenção quando workeractivating/orçamento0. Pausa real do supervisor15:36:15UTC respeitada; nova leitura permitiu `0df6917b8f184f7d995d0e19960e0d48` exit0, retenção do décimo e conclusão/retenção do décimo primeiro. Último job e auditoria acima encerraram12/12. Não repetir resultados por causa de uma retenção adiada; nenhuma espera artificial de24h ou alteração de timer.

## Pins e execução autorizada

Runtime congelado `8c3ad959e468cd1538c844aecb9c0a96f5059645`; política `e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb`. Config bruto `e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928`, líquido `6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943`.

Workspace original `/home/cia-probe/agent/d666-candidate-6iqc3pgs/research-d666`; runtime em `repo` no mesmo pai; snapshots em `d666-verified-result-snapshots`, recibos em `d666-verified-result-audits`. Coordenador `scripts/continue_j3_return_research_d666.py`, blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`. Não usá-lo para despachar D669: seus dois contratos D666 são congelados e agora completos.

Helper `scripts/archive_d666_completed_research_d668.py`, blob `59b9e6b7364dbc21a3f4caeb876433e81acd685b`, merge D670 `544db5887c6dd8a2e77529fd66fb83f7b438ccea`. PR#884 integrada somente código, head `c6a840a06457ccde3553904f760ff415d4f09540`, CI49295970376/49295970646 SUCCESS, revisões6331438091/6332177476. Snapshot incremental não muda catálogo, não inicia replay e exige loader original. Cópia local antiga no checkout de testes foi corretamente recusada pelo pin; não aceitá-la silenciosamente.

Owner não-root, locks e guardas de worker/timers/concorrência preservados; excluir somente a própria unidade admin comprovada. Canal síncrono runuser recusado em setgroups não autoriza mudança de privilégios; jobs auditáveis funcionaram. Guardas de collection_budget não podem ser desativados. Contrato:49 ativos + BTC,365 dias25/11/2025–25/11/2026UTC fim exclusivo, fontes existentes, capital não vinculante, referência1USDT/50x, reforço único3X por novo sinal em ciclo negativo, sem stop/zeragem, quatro parciais1,5/3/5/10% ×25%. Líquido5,5bps/fill,3bps slippage,funding observado conforme modelo. Ver J3_RECOVERY_RETURN_D666.md.

## Próxima ação e pendências

**Próxima ação:** conferir os artefatos D669 preparados e a equivalência das demais condições para o controle pareado sem reforço. Não repetir D666 nem iniciar nova grade de banca/stops. D669 PREPARADO, NÃO EXECUTADO neste fechamento: plano `291562dcd4599e8837ff30fb75d4c4c6f6923c5f3e50402e448defb38c4a9829`, config líquido `456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374`, bruto `30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f`; única mudança intencional recovery:null. Exigir proveniência/identidade pareada, fonte causal e coordenação existente, sem executor paralelo. Não usar grupos retrospectivos reforçados/não reforçados como experimento causal.

D668 importação integral continua exigindo painel D667 realmente selecionado/compatível, aceite visual e gate administrativo local, capacidade de catálogo e reserva de disco.12/12 satisfaz somente o pré-requisito da matriz. Resultados privados não estão automaticamente visíveis no painel. Continuação das posições abertas exige fonte sucessora válida e gates próprios; não fechar artificialmente no corte. Telegram adiado.

Automação anteriormente observada com requires_user_action=true/resultado vazio, execução `c32267c7-b5ac-8324-8d2b-673ccf111689`; ação faltante não informada. Não reativar cegamente nem criar substituta. Esta sessão não prova continuidade posterior.

CI do último main anterior `dbf5ec6a5c78e2a15515c3526007450633ec40ea`:49317377829 e49317377758 SUCCESS. A atualização documental deste fechamento requer sua própria CI no SHA exato; registrar resultado posterior em #877, sem confundir CI com validação financeira. Nenhum motor, teste ou checker alterado.

Sem ordem real, gasto adicional, publicação, alteração PAPER/perfil/serviços/timers/acesso, abertura do holdout, aquisição de mercado ou escolha de estratégia. Custo adicional R$0,00.
