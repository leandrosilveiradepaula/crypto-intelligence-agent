# Diagnóstico de admissões PAPER

O relatório do ciclo PAPER já registra contagens agregadas de recusas por
ausência de marcação do candidato, de posições mantidas e de referência da
carteira. O funil não expunha esse detalhamento, dificultando identificar a
origem de `paper_risk_mark_coverage_missing` e de recusas no preenchimento.

A projeção de leitura disponibiliza `risk_diagnostics_d639` quando o recibo
contém exatamente o conjunto de contadores permitido e validado. Recibos
anteriores, inválidos ou de ciclos com exceção retornam `null`: ausência de
evidência não é zero. Os números representam tentativas, não operações,
ativos, posições nem oportunidades únicas.

O comando `scripts.audit_paper_risk_details_once` permite uma leitura owner
isolada de um recibo existente, mediante opt-in explícito. A saída contém
somente contagens fixas e horário da observação; sem nomes de ativos, preços,
identificadores, rotas ou posições. O comando não altera o recibo, executa
requisições de mercado nem envia ordens.

Esta melhoria não afrouxa validações de risco, não autoriza uma entrada e
não demonstra que a causa operacional esteja resolvida. A identificação do
motivo real requer ler o recibo da versão em execução; deploy é separado.
