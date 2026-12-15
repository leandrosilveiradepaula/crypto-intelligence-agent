# D669 — auditoria reproduzível da modalidade bruta

## Escopo

Continuação de #877, caderno #809 e PR #885. O comando `scripts/audit_j3_d669_gross.py` confere resultados existentes do controle sem reforço e os compara ao D666 com 3X. Não gera sinais, não executa backtest, não importa catálogo, não adquire mercado e não altera PAPER, perfil, serviços ou timers. O contrato é específico de uma pesquisa congelada; os pins não são parâmetros hardcoded do produto.

A conclusão da pesquisa depende dos summaries originais, das cadeias reconstruídas, dos snapshots conferidos e do recibo terminal, não da presença deste comando ou de CI verde. Consultar `OPERATIONAL_STATE.md` para o andamento real.

## Origem e execução

O motor original permanece limpo no SHA `8c3ad959e468cd1538c844aecb9c0a96f5059645`. A CLI de replay é a existente `scripts.run_j3_cross_benchmark_d660`; este auditor é executado separadamente, como proprietário não root, por job administrativo auditável. Não atualizar o checkout congelado para instalar o auditor.

O coordenador obtém o arquivo candidato por revisão imutável ou blob Git, confere o Git SHA1 dos bytes e executa com Python `-I -B`, nunca `-O`. O auditor recusa execução otimizada antes de qualquer I/O, porque seus gates operacionais precisam permanecer habilitados. A função aritmética usa verificações explícitas que levantam `ValueError`.

Argumentos obrigatórios: `--confirm-d669-gross-audit` e `--source-rehash-job <ID hexadecimal de 32 caracteres>`. O ID é a atestação do coordenador de um job terminal que conferiu os dois conjuntos de 49 SQLite; não é uma consulta automática à API de jobs. O auditor valida os pins, a prova pareada e os ledgers, sem repetir essa leitura integral das fontes. Não preencher o argumento com job falho, deferido antes do rehash ou apenas prometido.

Dependências de coordenação: funções de guarda do blob `b195faf1f1c1634775d5c164c0ea045551cd10b6`; loader puro do helper D670 `59b9e6b7364dbc21a3f4caeb876433e81acd685b`. Ambos são obtidos e rehashados; seus `main` não são chamados. O helper reconstrói os checkpoints com o loader original e confirma SHA e caminho desse runtime. Não cria uma implementação concorrente do motor financeiro.

## Gates e limites

Exigir serviço de benchmark inativo e `collection_budget(720)` original. Somente a própria unidade administrativa, comprovada por cgroup, é removida da consulta de concorrentes. Preservar guardas de coleta, supervisor e recuperação; orçamento zero encerra o comando sem iniciar auditoria/escritas de resultados. Não manter processo aguardando, afrouxar guardas, parar serviços ou mudar o transporte para evitá-los.

Utilizar locks dos workspaces D666/D669 e dos dois contratos, diretórios privados conferidos e reserva de 2 GiB. Verificar prazo entre cenários; snapshots já publicados continuam válidos caso o restante precise ser retomado. A política, configurações, contratos, manifests e prova pareada têm pins próprios. `config.json`/`policy.json` são bytes JSON simples; contratos, summaries, checkpoints e recibos usam envelopes com digest. Não misturar esses formatos.

As configurações dos comparadores só podem diferir em `recovery`. D669 exige `recovery=null`, custos desligados e capital não vinculante; período e coorte permanecem iguais. Nenhum dado de reserva D549 é aberto por este comando.

## Reconciliação

Para cada cenário com summary, reconstruir integralmente sua cadeia e a cadeia D666 correspondente. Exigir fim da janela, cursor final, identidade e summary exatos. Calcular com Decimal80: admissões/ocupação/encerradas/abertas; fills e PnL realizado; taxas/slippage/funding zero; capital alocado; saldo residual; contagens de quatro parciais; ganhos/perdas/empates das encerradas; motivos de saída; realizado das ainda abertas; marcado = realizado + não realizado; conservação LONG + SHORT.

O controle D669 não pode conter reforço. Não transformar um resultado positivo das encerradas em sucesso de todos os ciclos, nem fechar artificialmente posições no fim dos dados. A comparação mantém a diferença entre hipóteses intrabar: resultados iguais não são amostras independentes.

## Retenção imutável

Reutilizar o schema já existente `d669-gross-verified-result-snapshot-v1`, preservando o primeiro snapshot confirmado. Cada arquivo usa o hash do summary como nome e contém registros completos, contrato, manifesto, prova de fonte e identidade dos checkpoints. Criação exclusiva, capacidade limitada e releitura obrigatória; arquivo existente divergente causa recusa, nunca sobrescrita.

O recibo `d669-gross-ledger-reconciled-audit-v2` preserva métricas, hashes, comparação D666, cenários ainda não terminais, diferenças intrabar, bytes e número de registros entre hipóteses alternativas. Recibos v1 e anteriores ficam intactos. Uma releitura independente posterior deve corroborar a entrega; o log de progresso isolado não basta.

Essas cópias ficam na mesma VPS. Não são backup externo, arquivo integral da base ou resultados já publicados no painel. Importação D668 e painel D667 continuam sujeitos a seus próprios gates.

## Testes e aceite

`python -m unittest discover -s tests -p test_j3_d669_gross_audit.py -v`

Três testes: lucro encerrado com perda aberta maior; nove subcasos de corrupção aritmética recusada; recusa de Python otimizado antes de I/O. São fixtures técnicas, não novos backtests. A aceitação final também exige execução sobre os originais, recibos/releitura, revisão e CI no head final do PR. Não alterar testes históricos ou motor para fazer os resultados passarem.

Capital não vinculante é uma hipótese de pesquisa, não garantia de sobrevivência Cross. Não divulgar saldo/ROI sobre banca fictícia, aprovação financeira, tarifa pessoal ou liquidação real. Nenhuma estratégia é promovida automaticamente.
