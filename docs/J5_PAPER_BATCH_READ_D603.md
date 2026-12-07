# D603 — painel PAPER funcional: leitura em lote

Prioridade do PO 07/12: entrega funcional antes de otimizar estratégia (#796).
Evidência anterior: /api/paper-session 23s para 211 posições e janela de 50.
D454 chamava a validação completa de recibos AUTO2 duas vezes por posição.
Substituir por leitura selecionada de até 128 IDs, numa transação RO por
journal, com validação completa de schema e receipts uma vez; conferir cada
AUTO4 contra a abertura e recibo AUTO2. Reutilizar os cálculos D454, política
original, precisão Decimal e verificações de checkpoint/quantidade; nenhum
cache persistente, writer, schema, migração, custo, perfil ou contrato alterado.
A projeção D487 revalida os saldos em lote; não afirmar atomicidade cross-file.
D446 usa o mesmo leitor. Legado sem PnL precificado permanece explícito.

Aceite: equivalência de resultados, rejeição de corrupção/duplicata, um único
check global AUTO2 por lote, regressões de custos, histórico, painel e browser;
benchmark owner-only read-only comparando versão efetiva e candidata no
mesmo diário estável. Não publicar antes dos gates, nem alterar motor PAPER.
Meta técnica proposta: resposta interativa em poucos segundos, confirmar
medição real antes de declarar lentidão resolvida. Sem pesquisa estratégica.
