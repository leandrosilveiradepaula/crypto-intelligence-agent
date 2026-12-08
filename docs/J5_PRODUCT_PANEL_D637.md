# D637 — central PAPER e configuração completa

Entregas: posição/financeiro no topo; atualização automática de 10 recentes mais todos os ativos fixados, API de 50 preservada; histórico com revisão opaca de IDs/checkpoints/digests para rejeitar páginas deslocadas; replay financeiro integral explicitamente solicitado, banca de referência explícita, funding condicional das coortes autorizadas apenas quando evidence dir habilitado; nenhuma pesquisa automática de histórico.

Editor: 1–8 alvos e tranches, bases inicial/restante, piso residual, BigInt para conservação exata, proteção pós-parcial e trailing, orçamento opcional sem valores default. Salvar usa revisão existente e parser do motor; só próximas sessões. Preservar bps exatos em campos ROI não alterados. Limites server-side continuam autoritativos. Não editar perfil real em testes.

Aceite: browser em 320/390/768/1280px, 8 e 1 alvos com perfil temporário, orçamento inválido sem POST, opt-ins explícitos e reversíveis, screenshots e leitura financeira incompleta. Teste de paginação com posição antiga aberta; benchmark real somente leitura, compare projeções e histórico. Não afirmar UX ou performance aprovadas antes das evidências.

Escopo: loopback e Host original, sem acesso externo novo, API de conta, rede, live ou mudança de estratégia. Publicação posterior separada (painel D603 permanece ativo). Acesso privado autenticado, validação visual de release e homologação D636 ainda pendentes.

A unidade de ROI no editor não limita stops a 100% sobre margem: converter para o limite de 1000 bps do motor e informar se o movimento alcança/supera a margem inicial (exemplo de teste 125% em 50x → 250 bps), sem afirmar liquidação alcançável ou recomendar parâmetro. Sem mudar o perfil ativo.

O primeiro ensaio browser D637 falhou na própria fixture (9 casas de bps, limite existente 6; workflow48096574146/job147584205145). Corrigir fixture para 6 e converter ROI novo com BigInt e arredondamento half-even para 6 casas bps. Preservar taxa original se campo/leverage não mudaram. Adicionar teste de ROI fracionário (25.12345678 em 50x → 50.246914bps), sem relaxar o motor. Reexecutar CI no novo head.
