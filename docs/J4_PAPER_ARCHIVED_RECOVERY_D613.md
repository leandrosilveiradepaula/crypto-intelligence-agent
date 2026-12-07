# D613 — reinício PAPER sem reativar posições históricas

07/12 16:09 UTC falha primária paper_state_load/data_validation, fallback
held-only concluído (3142 callbacks financeiros, 3 contratos, 10 abstenções
não causais). Duas posições fecharam naturalmente. Job read-only
9c0eb4d68a2646c0bfa84dda949b4ed1 exit0 identificou 172 arquivos D502
reconciliados, cinco do mesmo símbolo LTCUSDT da posição atualmente aberta,
originais iguais ao plano, ausentes da lista ativa. O ramo legado D448
tenta reinseri-los e encontra "another PAPER position already owns symbol".
Não atribuir toda falha anterior a esta causa.

Reconhecer D502 terminal antes de novas mutações: verificar digest,
owner, AUTO4 flat e plano integral; conferir eventual linha remanescente
no manifesto; preservar create_position replay de registro imutável.
Não reinserir histórico, não recarregar o router por arquivo encerrado,
não contabilizar como posição recuperada ativa. Retornar status específico.
Arquivo divergente ou não reconciliado continua fail-closed. Não alterar
dados históricos, política, estratégia, risco ou feed. Teste com duas
entradas D447 mesmo ativo em horas distintas, primeira fechada e arquivada
por rollover, reinício D449, nenhuma duplicação, divergência rejeitada.
Integrar em main após CI e teste exato; combinar com D608 na publicação
única do motor para não publicar versão intermediária D609. Gate local e
preservação de posições continuam. Sem ordens reais ou custo.