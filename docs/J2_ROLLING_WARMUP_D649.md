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
corrigido df9843a13796350ddd266b7008c749f936cc3971, conclusão a confirmar.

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
