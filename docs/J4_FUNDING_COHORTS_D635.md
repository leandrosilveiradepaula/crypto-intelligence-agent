# D635 — funding incremental por coortes fechadas

## Escopo e estado

D621/D624 concluiu o plano original de 219 posições com 75 consultas públicas; as 23 posições seguintes foram congeladas em um segundo plano imutável, 410e4a81421f7079109f31d0b691b0ea0520c32cbb66a09cf67c42332bdfaec0, sem GET adicional. São 17 consultas iniciais de taxas; consultas de mark dependem dos eventos encontrados. Não modificar a coorte original, as posições nem o perfil.

## Contratos

- A autorização D624 v1 continua válida e não concede aquisição de complemento. O formato v2 inclui SHA do batch primary completo e lista explícita e limitada de planos complementares distintos. O instalador futuro precisa verificar todos os frozen traces, a disjunção, o estado terminal e a identidade do runtime.
- Cada coorte adicional tem seu próprio arquivo de progresso owner-only, inicializado antes da aprovação root e nunca recriado se aprovado e ausente. Sem reset do estado original, do orçamento ou do progresso de coorte. A seleção sequencial não ultrapassa halted ou complete_with_gaps; nenhum segundo claim no mesmo slot global.
- A mesma trava D539, janela D558, limite 50 GETs por claim, intervalo, deadline, interlock de motor e J1 continuam vigentes. A guarda de J1 observa o batch ativo; código do guard e supervisor deve coincidir. Nenhum novo timer, serviço, rede ou conta.
- Antes de uma aquisição suplementar, validar todos os planos contra a leitura do diário, impedir sobreposição de posições e reconfirmar evidência dos planos anteriores. Páginas exatas D621 continuam reutilizáveis pelo hash da solicitação. Nenhuma expansão de um plano já congelado.
- O leitor D635 soma apenas valores condicionais das coortes disjuntas, conserva limites de crédito/débito, não apresenta saldo global pós-funding se houver posições ativas, posteriores ou incompletas. Não comprova calendário ou settlement real.

## Aceite e publicação

Ensaios sem rede: schema v1/v2; primary alterado; coortes duplicadas/sobrepostas; estado ausente; inicialização exclusiva; interrupção e falha latched; claim global; guarda de J1; prior evidence incompleta; soma exata e valores globais nulos com lacuna. Executar o leitor owner-only contra os dois planos reais; observar a primeira coorte D633. Revisão, CI e seleção administrativa única com D634 são requisitos separados; esta mudança não autoriza novas consultas e não instala código.
