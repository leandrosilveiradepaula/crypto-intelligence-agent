# Recuperação N50 após reinício comprovado

Esta recuperação específica confirma que a VPS iniciou após a claim anterior, valida o relógio, progresso REST público pós-reinício e os dois checkouts preparados. Durante a captura, mantém o timer N2 existente ativo e garante que sua próxima execução seja posterior ao prazo da captura; pausa temporariamente o timer já existente do supervisor e adquire a lease de histórico. A rotação readquire seu bloqueio e registra esse instante como limite superior da atividade anterior, não como horário exato de término.

Após captura integral e validação do ponteiro pelo leitor v2, seleciona leitor e rotação, habilita seus timers existentes e só então desabilita o fallback N2. Em falha, retorna ao N2 e restaura o timer do supervisor. Se a finalização do processo owner não puder ser reconciliada com a lease, interrompe temporariamente o timer N2 e não reinicia o supervisor para evitar duas coletas simultâneas; o estado requer revisão. Nenhum timer novo, estratégia, posição ou ordem real é criado. Uma claim revisada é de uso único; não repetir a captura após falha sem revisar as evidências.

Testes isolados não comprovam mercado ou cobertura; conferir resultado da captura, novo ponteiro, estado dos timers e primeiro fechamento 50/50. A validação de 24 horas exige observações reais, não espera artificial imposta à recuperação.
