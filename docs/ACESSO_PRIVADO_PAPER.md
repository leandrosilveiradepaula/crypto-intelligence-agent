# Acesso privado e aceite funcional do painel PAPER — 07/12/2026

A versão D603 do painel está publicada por D604. A VPS escuta exclusivamente em
127.0.0.1:8766; não abrir essa porta no firewall nem alterar o bind. O painel
não tem autenticação própria para acesso público. A autenticação deve ocorrer
no túnel SSH existente, usando somente uma conta já autorizada e preferencialmente
não-root. Não criar usuários, distribuir chaves ou ampliar permissões nesta etapa.

## Acesso do dispositivo do PO

Em um cliente SSH que suporte encaminhamento local, usar o mesmo endereço,
porta e método de autenticação SSH que o PO já utiliza. Configurar:

- Bind local: 127.0.0.1, porta 8766.
- Destino remoto: 127.0.0.1, porta 8766.
- Manter o túnel ativo e abrir http://127.0.0.1:8766/ no navegador do dispositivo.

Equivalente em um terminal local com OpenSSH (substituir apenas os placeholders):
```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8766:127.0.0.1:8766 USUARIO_JA_AUTORIZADO@ENDERECO_SSH_EXISTENTE
```

Não executar esse comando na VPS para acesso do celular. Não usar
StrictHostKeyChecking=no, não copiar chaves privadas para o chat ou GitHub,
não usar GatewayPorts=yes. Se o acesso existente não for adequado, obter
autorização específica para um acesso dedicado mínimo, sem improvisar outro
canal. O SSH global observado permite encaminhamento; regras específicas de
usuário e conectividade do dispositivo ainda não foram comprovadas.

## Evidência e aceite funcional

- HTTP real pós-publicação: sessão 3,165s; histórico de 10 registros 1,102s;
  perfil 0,002s; página HTML 0,005s com idioma PT, viewport e CSP. Consulta
  anual 5m disponível em 10,363s (pesquisa existente, não novo cálculo).
- 211 posições encerradas, nenhuma aberta, 215 intents no readback.
- Host externo inválido e POST com origem inválida recusados HTTP403;
  paginação malformada HTTP400. Nenhuma mutação de perfil. O primeiro
  script de leitura confundiu flags do endpoint de operador; a segunda
  leitura confirmou real_orders_sent=false e HTTP200.
- Operador HTTP200, heartbeat fresco observing_public_lease; última lease
  concluída abstida em rest_warmup por provider_rate_limit_no_retry.
  Isso não comprova interrupção persistente; coletor anual estava sem GETs.
  Manter proteção, não repetir requisições contra rate limit. Confirmar
  resultado da próxima lease e corrigir recuperação se recorrente.
- CI do painel D603 inclui Chrome offline com seis tamanhos de tela,
  recuperação, app funcional, pesquisa e saídas mistas. Isso não substitui
  a comprovação de acesso no dispositivo do PO.

Aceite restante: abrir painel no dispositivo real pelo túnel existente,
conferir navegação, configuração, posições, histórico, estado do motor;
demonstrar persistência e feedback de configuração em ambiente isolado,
e conclusão de lease real sem interrupção do fluxo. Não exigir rentabilidade,
não alterar perfil experimental para obter evidência e não negociar dinheiro real.

## Prontidão após aceite D616 — 07/12, 19:44 UTC

As seis rotas do painel instalado responderam HTTP200: página 0.024s (PT-BR, viewport e CSP), perfil 0.011s, sessão 2.535s, histórico 10 itens 1.491s, operador 0.004s, funil 0.003s. Inventário 216 CLOSED/0 OPEN/220 intents. Motor observing_public_lease, zero ordens reais. Painel running e listener loopback observado (ss com aviso netlink, não prova inventário integral da rede). Evidência #796 comentário7493991241.

O ciclo D616 está aceito. Configuração persistente e QA de layout já homologados; não repetir como novo gate. Única ação de aceite funcional restante: no dispositivo do PO, abrir a página via túnel SSH existente, navegar em posições/histórico e configuração, sem mudar o perfil ativo para efeito de teste. Se não houver acesso autorizado, comunicar a limitação para decisão específica do PO. Funding real e rentabilidade permanecem fora deste aceite funcional.

## 09/12/2026 — aceite do servidor D643; dispositivo ainda pendente

Painel instalado D643, pin 84162a2cf8f8463861c2a5c7a16325b574e973f0. D644 selecionada apenas para o motor; não republicar o painel. Job17bab935f49e468db1248a98bb93d93e exit0 confirmou listener 127.0.0.1:8766, encaminhamento SSH permitido na configuração global e GatewayPorts desativado. Isso não comprova a política efetiva de uma conta individual nem a conectividade de um cliente remoto. Não há navegador/Playwright instalado na VPS; não instalar dependências para repetir a QA offline já aprovada.

Jobaba501b90de040e096a1b828d3f9090b exit0: HTML e dois scripts entregues pelo HTTP são byte a byte idênticos aos arquivos do checkout D643 pinado. Nove rotas HTTP200 e Cache-Control no-store; Host externo recusado HTTP403. Home0.025s, perfil0.001s, sessão1.640s, histórico1.296s, operador0.001s, funil0.002s, financeiro5.416s. Inventário259 encerradas/0 abertas,259 reconciliadas condicionalmente,0 pendentes e0 fora dos lotes. Nenhum POST, alteração de serviço, consulta de mercado ou ordem real.

**Aceite do dispositivo:** no cliente SSH já autorizado no celular, configurar encaminhamento local TCP 127.0.0.1:8766 para 127.0.0.1:8766 remoto; autenticar pelo método existente, manter a conexão aberta e abrir http://127.0.0.1:8766/ no navegador do mesmo dispositivo. Conferir página inicial, posições, histórico e configuração sem salvar mudanças. O endereço loopback sozinho não funciona de fora da VPS sem o túnel. Não criar chave, conta, ingresso público ou liberar firewall para este teste. Caso o cliente não suporte encaminhamento, registrar a limitação para decisão do PO. O aceite de servidor está comprovado; a sessão SSH real do dispositivo do PO e o primeiro ciclo D644 ainda não foram comprovados. Job de testemunho do motor620c1ec1ebaf4efb830dcad9d1c9bb84, sem nova coleta. Custo adicional zero.

## 09/12/2026 — D646 publicada; servidor e fluxo PAPER aceitos

PO confirmou execução local D646_ALREADY_SELECTED=YES/PAPER_CONTROL_PANEL=PASS, controle habilitado sem mudança de pausa/perfil/funding/restart/ordens. Readback painel PID1508206 desde16:12:19UTC, motor D644 PID1505022 desde16:01:10UTC preservado. Job9c46faa9bb3d45ff965e5a3761bcb8b8 exit0: D645 pin34a5c3a087ab37660ce96ad49186988a153ad36b/tree b59387bf594a4c959c44ea6a93e6bedd254eac31, receipt vinculado ao intent, 3 assets exatos, listener loopback8766, Host externo403, GET controle no-store seq0/pausa inativa/mutation_enabled=true. Sessão260 posições/259 fechadas/1 parcial ZECUSDT SHORT50x, margem0.935148 USDT, saldo0.03 unidades, realizado condicional pré-funding0.17534082 USDT,277 intenções. Finance259/259 fechadas reconciliadas,0 pending/0 fora, capacidade9/17/17. #796 comentário7557804179. Aceite servidor e fluxo causal de entrada/gestão parcial comprovados; não implica cobertura ininterrupta, rentabilidade ou live. Dispositivo do PO ainda pendente: abrir pelo túnel SSH existente, confirmar navegação, posição e controle visível, sem alterar perfil ou pausa como teste. Não repetir publicação ou iniciar nova pesquisa sem decisão PO. Sem mercado GET adicional, POST de teste, ordens reais ou custo.


## 09/12/2026 — D648 publicada e aceita no servidor

PO confirmou publicação visual/admin local: D648_CLINIA_PANEL=PASS, controle habilitado, sem mudança de sequência, pausa, perfil, funding, restart ou ordens. Painel PID1565927 desde20:04:38UTC, motor D644 PID1564509 desde20:00:45UTC preservado. Job53aa6a50088a43b289004159f26ce616 exit0: produto visual6afa19b2cbf4ec42f3db46de0619da6c2ec14106/tree d3f258cba4efa855046e940a9d20b7e11c5c5fce, checkout limpo, receipt ligado à intenção, 3 assets HTTP exatos, listener exclusivamente loopback8766, Host inválido403, controle seq0/pausa inativa/mutation_enabled=true. 261 posições encerradas/0 abertas,279 intenções,261 funding reconciliadas/0 pending/0 fora, quotas11/19/19. Operador observing_public_lease. #796 comentário7564189620. Publicação e aceite técnico do servidor concluídos, gate administrativo/visual executado pelo PO, experiência visual e sessão autenticada real no dispositivo ainda não demonstradas. Próxima ação única: abrir via túnel SSH autorizado no desktop/celular, verificar navegação e controle, sem mutação de teste. Não repetir instalação, reabrir pesquisa estratégica ou ampliar acesso. Sem lucro garantido, cobertura ininterrupta, WCAG integral ou negociação real comprovados; custo zero.


## D655 — aceite móvel confirmado e Telegram adiado por decisão do PO (10/12/2026 UTC)

Às 02:32 BRT, o PO confirmou que avaliou o painel no celular e funcionou. Aceite do dispositivo móvel concluído por declaração do PO; não exigir repetição nem inferir testes detalhados de cada funcionalidade. Telegram D654 permanece pendente por escolha do PO, sem bloquear a entrega funcional PAPER; não iniciar pareamento, solicitar token, enviar comandos de ativação ou reabrir a frente até nova autorização expressa. A verificação única já agendada às 03:30 BRT foi atualizada para somente confirmar o rollover natural D655 e a primeira execução agendada do backup, sem Telegram, novas instalações, pesquisas, ordens reais ou custo. Não há mudança de estratégia ou autorização de negociação real.

