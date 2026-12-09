# D649-WARMUP — continuidade causal do motor PAPER

## Prioridade vigente

Entrega funcional PAPER (#796), não otimização estratégica. D644 está
publicada e já demonstrou recuperação autônoma após rate limit; a última
preparação conhecida completou 41/50 janelas locais e 9/50 REST (4 símbolos
retomados do checkpoint, 5 novas consultas registradas no snapshot).
Ainda há falhas na preparação REST. D648 painel instalado; #863 é uma
frente independente de resultados/histórico com o mesmo identificador
D649; usar **D649-WARMUP** para este código e reservar identificador
distinto para a seleção administrativa do motor.

## Implementação candidata

Reutilizar primeiro as janelas completas J1 D644, sem alterar essa
seleção ou as admissões D451. Para os símbolos restantes, admitir apenas
predecessor D644/D649 único da hora anterior, horizonte idêntico,
identidade de lançamento atual e fechamento original do journal D451
com digest/payload, epoch, relógios e atraso máximo3s revalidados.
Conservar o lote REST original e recibos WS por vela, truncar o prefixo
quando avança a janela; materializar arquivo novo, sem cadeia recursiva.
A divergência conhecida em observação parcial J1, ambiguidade de arquivo,
falta de prova, conflito de receipts ou janela/identidade incompatível
implica fallback REST original. Checkpoint D608 mantém precedência.
Não alterar o contrato D462 da última vela, qualidade por origem,
indicadores, sizing, risco, saídas, regras de admissão, rede, pacing,
supervisor, limites financeiros ou autorização.

O arquivo local-history-d649 usa schema próprio; o leitor de D644
continua validando os arquivos antigos. REST e WS históricos permanecem
com sua qualidade original. D462 e pesquisa observada reconhecem a
sequência REST-prefixo/WS-sufixo somente no caminho causal opt-in; a
última vela da decisão ainda depende do fechamento corrente independente.
Cópia SQLite privada somente de banco estável sem companions; para
journal J2 a cópia temporária no diretório J2 já autorizado é admissível
com nome estrito. Sem escrita na origem J1, sem relabeling.

## Evidência de dados reais, 09/12/2026

Job ddbffb3af6b343309abc4efee802b081 exit0: seis snapshots D644 completos.
Job 09e490f6e7a446bc9a6c6b13f5f3a865 exit0: 28/47 janelas REST
reproduzidas exatamente por sobreposição da janela anterior e receipts
originais; não inclui GETs de catálogo nem tentativas que falharam.
Job e91d737cfea345ad84f1bcfc2b8144a3 exit0 em
df9843a13796350ddd266b7008c749f936cc3971: usando relógio original de
preparação, cinco janelas consecutivas, 47→19 símbolos com REST,
28 janelas OHLCV iguais, 16 avaliações de indicadores iguais, sem
extrapolar a amostra; zero market GET e ordens. Dois ciclos teriam
warmup REST zero, um ainda teria nove. Não é prova de cobertura live
nem garantia de economia acumulada ou retorno financeiro.
O primeiro ensaio focal no predecessor afc9b279c81057144f1d2f7ca4a5139f23449f8c
passou cinco testes novos e nove regressões D644; a bateria mista teve
dois nomes de módulos inválidos e excedeu timeout, não representa aceite
da suíte. Job 80939637ef184b678aab40cb77cbbbd6 disparado no head técnico
corrigido df9843a13796350ddd266b7008c749f936cc3971, exit0: 36 testes PASS em 225,526s. A versão técnica dos arquivos de runtime não mudou nas adições de preflight.

## Gate e próxima ação

CI Linux/Windows e regressões do motor no head exato, revisão dos
contratos e conflitos/fallback/stop, aceite do código e integração.
O produto de publicação deve ser motor-only, com árvore exata e
comparação integral contra D644 instalada. Não publicar junto ou
sobrepor a UI #863 sem coordenação: seus helpers verificam D644 e
os hashes do painel; selecionar a UI elegível primeiro, depois
preparar/validar um único sucessor do motor que preserve o painel,
controle de entradas, manifest, supervisor, guard, perfil, autorização
e bytes/counters do funding. Não resetar o estado nem reiniciar o
motor; root/TTY e rollover natural sob locks existentes. Confirmar
coorte PAPER real e continuidade após publicação. Não repetir D648.
Gate visual/móvel separado da CI. Nenhuma ordem real e custo zero.

## D650 — compatibilidade do sucessor, verificada no servidor

Job 4545999f29f846f79a2f01615dde85e5 exit0 em
e316b2b1cbf30121f4c380bd877e90c85c44aceb: preflight real somente
leitura, runtime D644 verdadeiro, prefixo e estado 11 coortes/19
posições/19 GETs preservados, zero OPEN pendente, elegível para seleção
flat/held compatível; arquivo de estado e perfil inalterados, zero
GET de mercado/ordens. O preflight ancora o recibo D644 e sua
autorização no recibo D643 anterior. Não é autorização de publicação.
Job 5af6654e669a436c8025eaab0d5e9787 exit0 em
917e5a48f55e2366aedb7225b8db9508f2484504: 14 testes PASS
(recibo/digest alterado, prefixo fora dos limites, alteração de
autorização, regressões de transação e financiamento). Nenhuma mutação
operacional. D644/D648 permanecem instaladas. PR #864 agrega a
correção, preflight e evidências; CI final/revisão e instalador único
ainda pendentes. PR #863 (interface) tem CI verde no head
63dd640e3227c8e1266fad50ab487cbac5713c09, ainda draft; não confundir
com publicação ou aceite visual. A escolha técnica é preservar a
sequência de publicação descrita acima, sem exigir comandos separados
ao PO enquanto o pacote não estiver pronto.

## D650/D651 — pacote coordenado, 09/12

Separar o produto motor do produto UI em pins imutáveis. D650 produto
b8af0c3a6b5adbd0f413bfce98223f956256c7ce/tree
e79c16120f39ecf2544bb4db2bd7605c5a97dd9c, parent D644 instalada;
somente 11 arquivos da #864/head9c6eff26e07d8e3b56cceac77cfb6a0f9444eedf
copiados por blob. Branch release/d650-motor-candidate é artefato
isolado da mesma jornada, não implementação concorrente. Nenhuma
mudança em J1/guard/supervisor/funding/transport/UI. Job
51c0469976dd4a75b52dead671ede145 exit0: pin exato e preflight
owner real,50 testes PASS no produto isolado. Pacote D650
deploy/vps/publish_d650_rolling_warmup_once.py, blob
93f686f4ec54565cb602c1a978a606067c402677. Helper D651 pinado
a36a6723aea8262ef38a6336855ad8333cd72083/blob
5585dfd6cc127aba16fb2ca3a5191a5500b93738. D650 verifica D644
recibos/estado/guard/supervisor e D651 painel/recibo antes de
selecionar; ancora painel e prefixo no backup, troca apenas
motor_commit e WorkingDirectory, mesmo flag D644, daemon-reload,
zero restart, recuperação antes/depois da fronteira. Confirma
novo painel e prefixo após repin, autoriza funding somente quando
interlock observar o novo runtime. Job5f413624ca89411889250e98177d08e5
exit0 em f90fa7e28310b3a5fd4f1fd3b7bea7cdb1ae2bb0:20 testes PASS
(pacote e predecessor). CI dos pacotes e aceite visual PO
pendentes; não declarar release pronta ou integração concluída.
D651 painel #863 pin63dd640e3227c8e1266fad50ab487cbac5713c09,
176/176 browser,26 testes de pacote e preflight owner real261/261,
mesma revisão e totais. D651 deve ser selecionada antes de D650.
A última leitura operacional continua D644/D648,261 fechadas,
0 abertas, funding261/261, abstenção rate limit no último ciclo.
Sem novas consultas de mercado por estas validações, ordens ou
gastos. Próxima ação: gates CI/revisão/aceite visual, integrar
sem produção, executar um único fluxo administrativo local
D651→D650, depois verificar o novo runtime e ciclo causal.
