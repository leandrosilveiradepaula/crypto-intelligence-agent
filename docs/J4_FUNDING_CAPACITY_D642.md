# D642 — capacidade de funding sem novo deploy

A D641 está selecionada e executando. Em 09/12 às 04:40 UTC, dez
fechamentos N50 consecutivos (500/500), sete novas coortes completas,
12 novas posições e 12 GETs, 254/254 fechadas reconciliadas, 1 aberta.
Job 7e8eb56c15f64734af29f81cb98ff275 exit0: interlock true,
242 legadas/95 GETs preservados; estado e autorização estáveis.
Restam 1 coorte, 116 posições e 488 GETs. O limite de 8 coortes foi
subdimensionado em relação à quantidade de posições e ao orçamento.

D642 prepara uma migração administrativa **somente do número de coortes**
8 para 30 (limite já suportado pelo D641: 32 no total, duas legadas).
Conserva os demais limites autorizados: 16 por coorte, 128 novas posições,
500 GETs cumulativos. Nenhum reset, troca de SHA do motor, deploy de
produto, reinício, alteração de perfil ou ordem. A cópia do estado
mantém todos os BatchState completos, seus hashes de planos, slots e
contadores. Antigo estado e recibos permanecem; novo arquivo exclusivo,
verificado antes de selecionar novo marker root. O helper exige o
gate root/TTY já existente, trava D539 e código D641 pinado.
Intenção durável antes da troca; uma falha depois da troca nunca
autoriza rollback de progresso. Reexecução exige mesmo prefixo
histórico, mesmo intent e recibo. Se houver coorte ambígua ou faltante,
recusar em vez de recomeçar.

Esta é ampliação técnica dentro do orçamento previamente aprovado, com
confirmação administrativa explícita. O limite total de 32 continua
uma restrição do runtime atual; não vender esta medida como renovação
ilimitada. Depois, consolidar capacidade de longo prazo (cadeia
dimensionada pela quota de posições e GETs, não pelo ritmo de
fechamento) em uma entrega de produto, com custo de leitura limitado.
Não alterar estratégia ou inserir espera artificial por lote maior.
A D642 não faz coleta de mercado, não precisa de deploy do motor/painel,
e não remove a necessidade de ensaio de cliente móvel.

## Ensaio

Job 2d4af2c1594340b2b5e1a2ad4508a48f exit0 no código eb374f00f5ffef545a8d3232807926a337b2f239: 39 testes PASS, incluindo D640/D635/D641 e D642. Leitura real: 7 coortes,12 posições,12 GETs preservados; 242 legadas/95 GETs intactos; estado novo ainda ausente. Preparação simulada e verificação do prefixo após progresso, conflito órfão, falta de estado, evidence gap e retomada após falha de fsync testadas sem escrita real. Seleção ainda não executada.
