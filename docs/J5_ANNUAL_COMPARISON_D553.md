# D553 — comparação dos horizontes e resoluções no painel anual

D552 foi integrado em ab9a933648aa2d3cb6d9168c349cbf98c4574510,
CI 46210772345/46210772373 SUCCESS, árvore igual ao head revisado.
O painel anual existente permite consultar o relatório horário sem
aguardar o de cinco minutos. D553 amplia o mesmo painel: resumo das
48 combinações por horizonte (2/7/30/60/90 dias), seleção de todos
os horizontes para uma entrada e saída escolhidas, e modo comparação
1h × 5m. Não acrescenta motor, serviço, coleta ou execução.

O modo comparativo usa D550 com dois relatórios privados finalizados,
mesmo plano, perfil, entradas, saídas, janelas e dados horários/funding
compatíveis. Não lê reservas D549. A rota GET fixa
/api/annual-research/comparison herda o opt-in owner-only/loopback de
D552; não aceita caminhos ou parâmetros do cliente. A projeção mostra
intervalos líquidos condicionais, média por trajetória, amostra,
coortes mensais, realizado antes do funding, residual BRUTO antes
do funding/custo de saída, funding observado e stress hipotético
nas duas ordens. O resumo por horizonte apresenta cobertura de
horas-ativo e transições de sinal. Não calcula delta pareado, não
seleciona vencedor, não trata residual como realizado ou funding
ausente como zero; contagens iguais não comprovam identidade
das trajetórias. Comparação não é evidência de lucro, carteira,
liquidação ou validação independente.

Relatório 5m ausente/incompatível: estado explícito, resultados
anteriores limpos. Filtros não editam o perfil. Sem polling adicional,
POST, exportação de relatório bruto, rede de mercado ou publicação.
Testes backend D552/D550 e Chromium 320/390/768/1280 existentes
ampliados com todos horizontes, comparação de amostras distintas,
mudança de sinal, teclado e indisponibilidade; fixtures sintéticas.
CI, revisão, merge e futura instalação agrupada são gates distintos.
O relatório real 1h existe, mas acesso real pelo painel não foi
validado, pois D552/D553 ainda não estão instalados.

Estado 29/11/2026 13:42 UTC: cobertura trade-5m 2.646.760/5.245.798
(50,45%); automação de coleta habilitada, último acompanhamento sem
falha, pausa até 30/11 01:00:08 UTC sob gates. D551 integrado ainda
não instalado; D547 instalado c227a797fa3a44e3762b84c996229fe8a8bcb3ab.
Sem novo replay, 730d, alteração J1/PAPER/perfil/50x/stops/sizing,
unidade/broker, ordens, produção ou custo.
