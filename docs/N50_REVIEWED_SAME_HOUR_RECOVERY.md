# Recuperação N50 revisada dentro da hora corrente

O ranking normal deve iniciar entre 1 e 2 minutos após a hora fechada e
terminar até 15 minutos após ela. Isso restringe uma recuperação manual mesmo
quando ainda há tempo para ler todas as 24 velas fechadas e os dois catálogos.

Esta mudança candidata permite somente à recuperação explicitamente revisada
começar mais tarde na mesma hora. Antes de criar uma claim nova, reserva-se o
orçamento mínimo pela cadência para até 400 contratos, duas passagens completas
de catálogo e margem adicional. Isso não garante o tempo de resposta do
provedor: uma falha ou prazo esgotado continua sem retry automático.
O ranking termina até cinco minutos antes da próxima hora, reservando tempo
para metadados; se a hora mudar antes de ativar o ponteiro, a ativação é
recusada. Uma falha continua terminal para a claim revisada: sem retry
automático, sem apagar ou alterar a claim anterior.

O escopo de recuperação usa schema v2 e identifica explicitamente a política
de captura. O digest inclui essa política e os tempos reais dos catálogos;
leitores atualizados validam os mesmos 50 membros, 24 horas fechadas e limites
de procedência. Os escopos v1 e o comportamento padrão da rotação continuam
com os limites anteriores. O código continua sem comprovar identidade cripto
independente ou cobertura integral do universo, sem negociação real.

Os testes são isolados e usam respostas sintéticas. Nenhuma mudança de janela,
criação de claim, coleta, serviço ou continuidade real decorre do código ou
da CI. A implantação precisa atualizar os leitores de escopo e a recuperação
de forma coordenada antes de executar uma única tentativa. Nenhum agendamento
é criado por esta mudança.
