# Retomada única após interrupção anterior à captura

O componente de retomada usa o coletor já instalado e mantém seu código
inalterado. Os dois arquivos são validados por identidade e permissões antes
de serem executados. Nenhuma configuração específica do ambiente é incluída
neste componente.

O marcador, o comando da unidade anterior, seu resultado e o diário da mesma
invocação são verificados duas vezes: antes de agendar e antes de executar.
Somente uma falha comprovada anterior ao começo da captura é elegível. A
retomada cria marcador e unidade independentes, preserva o registro anterior
e não faz repetição automática. As verificações existentes do coletor,
incluindo proprietário, acesso à fonte, lock e fallback, continuam necessárias.
Se a verificação de proprietário falhar, a saída adicional informa somente uma
categoria previamente permitida, sem registrar stderr nem conteúdo privado.

Os testes são offline. Integração do código não implica instalação, execução,
retorno da coleta ou verificação de continuidade. A implantação e o aceite
operacional seguem os gates específicos do ambiente.
