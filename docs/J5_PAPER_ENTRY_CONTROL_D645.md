# D645 — controle de novas entradas PAPER no painel existente

## Entrega funcional

O requisito #6/#7 já prevê controle operacional. O motor AUTO2 tem pausa persistente D232, lida na mesma transação de reserva e no FILL de abertura D448/D570. O painel D643 ainda não a apresenta; desligar todos os indicadores vale apenas para a próxima sessão e não substitui essa pausa.

D645 adiciona leitura do estado existente (revisão CAS, instante UTC e última ação), aviso claro quando indisponível, confirmação explícita de pausa e retomada, feedback de persistência e reconciliação manual após erro/resposta perdida. A pausa não encerra posições, não cancela saídas e não é stop nativo. Retomar não contorna risco ou demais critérios. Não muda perfil nem cria outro estado. Comandos e retorno não incluem símbolos, caminhos ou credenciais.

## Contrato de segurança e publicação

GET /api/paper-entry-control é somente leitura do journal AUTO2 existente, owner não-root, pasta0700/arquivo0600 regular sem links, schema/digests validados. POST exige flag administrativa separada --enable-owner-paper-entry-control (OFF por padrão), mesmo Host e Origin loopback, header próprio e JSON estritamente limitado, ação e confirmação, revisão CAS. A transação abre exclusivamente o journal existente em mode=rw; nunca inicializa DB; verifica schema e identidade e usa _transition_locked do mecanismo original. O POST não altera perfil, ordens ou posições, só a chave meta já suportada. Erro ou revisão antiga não autoriza retry automático.

A flag não amplia permissões sozinha, não abre rede, não publica automaticamente, não constitui autenticação independente. Habilitação só em release revisado do painel owner-only acessível pelo túnel SSH autorizado; não modificar bind, firewall, credenciais, serviço do motor ou perfil ativo. O estado inicial não será alterado durante publicação. Nenhuma negociação real, custo ou novos GETs de mercado. O servidor HTTP atual é serial; a ação pode aguardar outro request e só é confirmada depois do commit. Não alegar pausa de emergência de corretora ou proteção contínua.

## Aceite

Testes HTTP locais sobre journal descartável: GET/POST desligado; pause/reload/resume; concorrência/revisão antiga e confirmação; origem/header/JSON inválidos; arquivos ausentes, inseguros e corrompidos; nenhuma alteração nas linhas de ordens/fills/perfil. Exercitar guard real de abertura e regressões de REDUCE_ONLY, risk, fill D570 e cursor. QA navegador existente D637 em quatro larguras com journal temporário e POST isolado: confirmação, persistência após reload e retomada sem salvar perfil. QA inclui perda de resposta após commit, revisão concorrente recusada, modo indisponível/readonly e atualização sem retry. Job inicial bea491b5cd914d379539b8510e355480 exit0:32 testes PASS e leitura real owner-only (pausa inativa, seq0, mutation_enabled=false, perfil preservado, zero market GET). Nenhum pause/resume executado em operação. CI Linux/Windows/browser e revisão exata antes de integração; prova de leitura no estado real sem alterar a pausa. Release futuro separado, somente se necessário após a D644 e gate do PO. Acesso no dispositivo real continua distinto do aceite do servidor.

## Escopo

Não iniciar pesquisa estratégica, não mudar indicadores, stops, margem, alavancagem, funding ou timer; manter D644 selecionada e testemunho existente. A entrega deste código não autoriza ativar o controle nem executar pause/resume no journal operacional.

## Evidência da unidade integrada

Job37eace66b25043aa8c29ffdc3b12f2d9 exit0 no head técnico ee95c098b1dff9adfd4eb13cec914e4df3c99b4d/tree2d8694875530fb623e01c60a2e32f3b074bafd4b:52/52 PASS incluindo HTTP, CAS concorrente, OPEN pendente, guard de fill e saídas, perfis e painel. Cópia SQLite privada via backup read-only do diário operacional:276 intenções,276 eventos,277 outros registros meta preservados byte a byte no conteúdo das linhas; dois transitions só na cópia; leitura real0.0356s, pausa real/perfil intactos, zero GET de mercado/ordens. CI browser e revisão/CI do head final pendentes.
