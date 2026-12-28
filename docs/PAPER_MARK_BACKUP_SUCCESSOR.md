# Compatibilidade de recuperação para o motor PAPER corrigido

O motor candidato de marcações é o commit
`e11c3df445357061b48ec99d96d42416d2ae4885`, sucessor direto do motor D663.
O backup D655 só aceita pares específicos de motor e painel. Esta alteração
acrescenta exclusivamente o novo motor e o painel D667 já compatível; não
remove pares anteriores nem ignora a conferência do serviço ativo, da árvore
Git, do interlock ou do processo em execução.

Os testes usam processos e diretórios simulados. Código integrado e testes
aprovados não demonstram instalação nem uma restauração real. A seleção do
motor e do backup exige procedimento coordenado e evidências da instância,
preservando dados, posições e controles. Não há ordens reais ou coleta novas.
