# D633 — seleção única do sucessor financeiro D628

Objetivo: publicar em uma única seleção administrativa o motor D629–D632, preservando o PAPER em execução. Não é um novo coletor nem uma autorização para ativar orçamento/runner/proteção parcial. O instalador anterior D627 é de primeira instalação e não deve ser repetido.

## Contrato

- Predecessor exato D628: 7995f10ad57df81c3654a59810ff60f68a7d4147 / tree 0036edfe592a4dfb46333a3cdae48a776a107447, três checkouts limpos, painel e supervisor intactos. Reusar primitivas D627 somente após verificar bytes root-owned e SHA256 b7300ddce10d8b9a623093a7990bae603e07d84aa0a42feedb55eb3d3fb12b5e; nenhuma execução de helper sem gate local.
- Novo checkout motor d633-motor-repo, supervisor d633-repo e troca atômica do guard existente. Manter argv, limites systemd, perfil legado, timers, diário, coorte funding, quotas e estado D624. Atualizar somente manifest, marker (mesmo plano, novo SHA) e drop-in já existente. Validar árvore completa via selector existente antes da seleção.
- Exigir root/TTY, confirmação distinta de sucessor com held compatíveis, SHA/tree/blob revisados, N50 saudável, locks existentes, perfil exato e três leituras owner-only. O estado D624 deve permanecer idêntico dentro da trava; inflight recusa. Não resetar halted nem alterar plano; funding só pode rodar pelo supervisor existente depois de verificar o processo novo.
- Guard e manifest/marker mudam sob trava antes do drop-in do motor. Se falhar antes do drop-in, restaurar somente identidades conhecidas. Depois da substituição do drop-in, não reverter automaticamente: pode haver rollover natural. Manter checkout anterior, backup root e recibo; repetir somente se recibo e identidade exatos, sem exigir que o funding continue congelado.
- Seleção não reinicia serviços nem faz GET de mercado. Após aceite de código e seleção local, conferir PID/cwd/argv novo, 50/50 closes, handoff das posições abertas e aquisição/reconciliação funding real. Sem custo ou ordem real. Testes simulam falhas de escrita/rename/reload, estado divergente, gate, pins e idempotência.

Estado: candidato para revisão e CI; nenhuma seleção autorizada/executada por este commit. Não gerar comando local antes da integração e confirmação do pin exato.
