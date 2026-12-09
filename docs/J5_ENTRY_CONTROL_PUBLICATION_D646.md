# D646 — publicação isolada do controle PAPER D645

## Entrega

D645 integrada em 34a5c3a087ab37660ce96ad49186988a153ad36b/tree b59387bf594a4c959c44ea6a93e6bedd254eac31; revisão6262782457 no head fa35a5fdb30ed2eddeb8fa642503f39fb772820f; CI48330313450/48330313707 SUCCESS, sem delta head→merge. Evidência52 testes e cópia real em #796. D644 runtime efetivo desde15:00UTC, testemunho620c1ec1ebaf4efb830dcad9d1c9bb84 registrou primeira preparação50/50,39 WS locais,11 REST (4 retomados,7 GETs registrados no snapshot),0 epochs rejeitados,24h. Primeira tentativa D644 abortou por rate limit; fechamento causal ainda não comprovado nesta leitura. Não presumir zero GET total ou continuidade.

## Publicação

Um único instalador pinado, gate root/TTY obrigatório, produto D645 já integrado. Reutiliza helpers D644→D643→D641→D627/D638 verificados. Altera somente WorkingDirectory e ExecStart da override do painel; preserva bind 127.0.0.1:8766, UID/GID, sandbox e recursos, sem credencial/porta/firewall novos. Modo explícito --read-only ou --confirm-enable-paper-entry-control; a segunda opção é autorização administrativa para a mutação PAPER via canal já autorizado, não autenticação HTTP nova. Não habilitar em host com usuários locais não confiáveis sem gate de autenticação apropriado. Não utilizar o controle ou iniciar pesquisas durante a troca. Nenhum POST ao painel real durante seleção. Não pausa entradas por si só.

Stage root-owned e verificação integral por owner; lock de publicação existente e lock de perfil; sem exigir posições flat, janela de hora ou lock de rede. Preservar D644 motor/marker/manifest e históricos D643, comparação de configuração de outros serviços e inventário/quotas de funding não regressivos, perfil/arquivo de pesquisa e anual iguais, switch antes/depois idêntico, HTML/JS entregues idênticos ao produto. Intenção durável e recibo; recuperar override exata após interrupção, sem reconstruir estado de posições. Rollback exclusivo do painel antes de recibo, jamais reverter motor nem switch; conflito ou recibo escrito exige revisão. D644 e D643 instaladores anteriores tornam-se predecessores históricos e não devem ser repetidos após seleção D646. Preflight owner D644 continua independente do painel.

## Aceite

Testes de modo, pins, sequência, transação, recuperação e rollback; CI e revisão do pacote. Ensaio isolado com produto D645 e diário real em leitura/cópia privada, rotas financeiras e controle; comparar com painel anterior sem POST na instância operacional. Gate administrativo único após aprovação do pacote. Cliente móvel real ainda exige autenticação SSH existente. Nenhum gasto, GET de mercado adicional, nova estratégia, alteração de perfil ou ordem real.

Revisão da transação: a leitura integral inicial ocorre uma vez; imediatamente antes da troca conferir somente configuração, switch, revisão do perfil e pesquisa idle. Conflito pré-seleção não reinicia painel saudável. Recuperação após parada antes da override restaura apenas predecessor exato e revalida intent. Job4ed321289c224f3c94f5b70b24dd9d32 exit0 (62 testes no primeiro head), validar head sucessor.
