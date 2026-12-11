# STATUS — Crypto Intelligence Agent

## Instalador e staging D663 — 11/12/2026 12h59 BRT

Instalador único `deploy/vps/publish_d663_cross_continuity_once.py` blob b9b456afaeeaa9d560bab0e68de786f9edaf9536 (head código/testes 8f4e1e9a62c56c5bab60f4f64b6337bf4c3c0cf8). Gate local root+TTY permanece, não chamar publicação pelo conector administrativo. Recibos D662 fixos, quatro deltas exatos 2/7/3/8 blobs sem exclusões, motor d25541494c0102064bb119f3be7a71fb2043c454, painel 970f54d2cfe9e4b4449bba15b18ccf77f8d29e8e, backup 889783a97a00f5c17f6ca92fce5bb23d4adf29d8, worker ac2c1fb5a224e7381a1a2058afe0a711d84322d9. O worker troca só WorkingDirectory, preserva unit/timer, sandbox e marker ausente; rejeita contratos/recibos existentes em vez de alterar code_sha congelado. Drafts não executados preservados. Backup compatível antes do painel, depois marker e override do motor, sem restart. Rollback pré-motor preserva backup compatível e worker desativado. Aceite funcional separado habilita apenas pedidos offline, sem criar trabalho.

Job a4f14c240a614196b9abe9774762d089 exit0, 33 PASS (inclui gates D663/D662, backup, continuação/dispatch, referência Cross). Job c695823864e64e4d946297fa1b643d9c exit0: D663_STAGING=PASS; D663_STATIC_AND_QUEUE=PASS; D663_ACTIVE_CONFIGURATION_UNCHANGED=YES; D663_RELEASE_SELECTED=NO. Checkouts reais root-only montados em /opt/cia-paper-product/d663-motor-repo, /opt/cia-paper-product/d663-panel-repo, /opt/cia-paper-recovery-d655/d663-repo, /opt/cia-cross-benchmark/d663-repo. Não modificou units, marker, perfil, histórico, timers, ordens ou pesquisa. D662 ainda ativa; fila anual 0 drafts na leitura 15:52Z; worker desativado; 11 GiB livres. Última CI anterior e74d4b7d0c6db139e772b1dcb5c2e0b3d40c8255 48816021067/48816021076 SUCCESS. A CI do instalador e QA browser ampliada (carteira sem budget no HTTP real e cobertura incompleta em fixture, sem inventar saldo) devem ser confirmadas no head exato antes da integração código-only; visual/TTY e aceite funcional continuam gates separados. Fonte posterior ainda ausente; não coletar/replay automaticamente. #875/#880.


## D663 — backup e continuação, 11/12/2026

D663 #880 permanece candidata, 11/12/2026 12h38 BRT. D662 runtime ativo, backup PAPER diário Result=success, worker disabled. Cópia local real criada pelo job 0df59725edd84802bac0c500c048bd78 exit0 no SHA 731d7e7b1a598efa8c6eb718d3a72c358175d273: 7349 arquivos, 2320796989 bytes, 11 escopos, manifest SHA256 6bf258e9c47307cd10d40a1ddaf0886c1b259ed2f10779cba22d67aa3434d222, ponto d663-research-1797002861910330550-6bf258e9c47307cd, fonte anual incluída. Restore integral separado job 97a7b93d5f2942ffb6cf678490581575 exit0, rehash independente de cada arquivo e plano anual, somente cópia temporária de prova removida, backup original preservado. D549 contrato, validação, holdout e claims presentes no escopo D541 (job 522565d704d94271bdf9407dc40521b5, somente nomes, sem replay); base D528 preservada. Espaço livre ~12 GiB após prova. Backup local, não proteção off-host ou timer novo.

Registro explícito de fonte sucessora local por digest, preservando coorte/launch e hash de coorte original, recibo de fonte sem alegar cobertura; zero fontes registradas na VPS (job 7432fa0e50dc46568064c8d5e6a14344). Pedido por cenário via POST same-origin, vínculo ao resumo original/pai e fonte/corte, idempotência, nenhuma execução HTTP, worker D661 despacha uma fatia de extensão só após conclusão dos cenários originais, trava/recibos exclusivos, repetição automática só com avanço, retry explícito por digest após inspeção. Mantém novos ciclos=0 e 3X já admitido, sem acesso arbitrário a paths. Nenhuma nova coleta ou replay de mercado autorizada. Fixtures: 44 PASS no job 0a6413484e394c44a2ca8e7b87fce4e2 no SHA 18ca1a4c03514a530582afb472211dd56c1e7394. Candidatas isoladas abaixo; primeiro job bff56f69cd1d40a1a7236b2b924452a9 falhou 2 fixtures por caminho docs/examples, montagem corrigida; job ab6657e462e3469f815e1b86a389d9cc exit0, motor 18/painel 5/worker 26/backup 6 PASS (55 total) e preflight real runtime_verified=true, read_only=true, state_file_unchanged=true, prefixo 39/51/54, perfil 7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e, public_gets=0. Backup candidato exclui somente projeção efêmera D663 e temporários nomeados; aceita transição D662 motor/D663 painel e par D663. Head produto/backup e8745160cbd2f78504be568bcde41aab2bba5e2f/tree cf463eac976d64c8925108cec1332b0eac961621. Não publicar ainda.

| Papel | SHA candidato | Árvore |
|---|---|---|
| motor | d25541494c0102064bb119f3be7a71fb2043c454 | d0b0a5c614ffa10c8dd67230fcee538c8e819490 |
| painel | 970f54d2cfe9e4b4449bba15b18ccf77f8d29e8e | 993346582d4df0903eed38357703cbd90925732f |
| worker | ac2c1fb5a224e7381a1a2058afe0a711d84322d9 | 7359f06db404a5fccccee3ae68b2575767d6ab3c |
| backup | 889783a97a00f5c17f6ca92fce5bb23d4adf29d8 | 55c6264c00d7aa3645f1370b3e5189e1e836eee8 |

Próxima ação: concluir instalador único D663 ancorado nos recibos D662, selecionar backup compatível antes de painel/motor, worker em checkout separado e timer desativado até aceite; não sobrescrever ou retomar automaticamente contrato D660 em andamento com code_sha diverso. Conferir gate real da fila, preservar dados e parâmetros, não forçar restart. CI final/revisão/visual no SHA exato. Fonte pós-corte requer dados locais genuínos; não registrar plano fabricado nem iniciar nova aquisição sem escopo autorizado. Ativar pedidos offline somente após aceite funcional local. Política Cross agregada PAPER segue opcional e não configurada. Nenhuma ordem real, novo benchmark, alteração de perfil, publicação D663 ou gasto.


## D662 efetiva; D663 em desenvolvimento agrupado

D662 #879 integrada código-only 9ec4256ace7424be0acd6dd90d8bd4781a4f154b (CI 48632101502/48632101758 SUCCESS, 4413 testes Linux, revisão 6287186943). PO selecionou a publicação local ~17:07 BRT. Rollover real 18:03:22 BRT, job 6f19a02558124c25b97e62081b0580de exit0: runtime_verified=true, prefixo 24/35/36 e perfil preservados, BACKUP_PAIR exato 2012424537a586dc45cf95ee3615574c7a7e4319 / 557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c, backup timer ativo; worker desativado até aceite funcional local. Nenhum benchmark ou ordem real. Não repetir seleção. #875.

PO autorizou jornada agrupada em 10/12/2026 18:04 BRT: referência de carteira Cross PAPER no painel, continuação pós-janela anual, recuperação dos estudos e integração dos parâmetros existentes. Branch chatgpt/d663-cross-continuity, base 9ec4256a. Código candidato: projeção efêmera de marcas aceitas no lease real quando orçamento configurado (sem rede adicional, sem replay no callback, TTL <=3s, policy conferida); leitura agregada sob demanda e somente diagnóstica, sem fechamento compulsório. Continuação vinculada a checkpoints/summary originais e fonte sucessora local de coorte idêntica, sem abrir novos ciclos após o corte, mantendo reforço 3X autorizado de ciclo existente; projeção separada no painel. Backup local privado, escopos explícitos, hash/manifesto, restauração em diretório novo, capacidade 4 GiB/ponto, 3 pontos, reserva 2 GiB, sem exclusão. Job df1abc8582194da3a6f4cceb0b109445: 7 testes PASS e inventário preliminar 7333 arquivos/2253269885 bytes. Job 1eb43041a14748819a58700eeefecfd9: 42 testes PASS, inventário ampliado interrompido por dois .claim D601 reais (job 62025c5a260a4065b8c85c94902304df); whitelist exata corrigida em a34281f. Não alegar backup criado, dados pós-corte disponíveis, despacho de continuação pelo painel, aceitação visual ou runtime D663. Próximo: regressões finais, CI/revisão, aprovação visual e pacote de instalação coordenado; registrar fonte sucessora e integrar pedido/worker antes de executar continuação; executar e verificar primeiro backup em janela segura. Nenhuma alteração de perfil, novo benchmark, coleta, ordem, gasto ou publicação. Ver docs/D663_CROSS_CONTINUITY.md.


## Entrega Cross — D661 integrada, D662 seleção em preparação

#878 merged c3726397; CI e navegador verdes (4407 testes Linux). Motor, painel, backup e worker candidatos testados e pinados; preflight real preserva 24/35/36. Instalador único preparado, não executado. Publicação e aceite funcional pendentes; pesquisa de mercado permanece suspensa. Ver docs/D662_CROSS_RELEASE.md e OPERATIONAL_STATE.md.

## 09/12/2026 — D644 e D645; disponibilização D646

D644 runtime real testemunhado no job620c1ec1ebaf4efb830dcad9d1c9bb84; primeira lease falhou rest_warmup/provider_rate_limit_no_retry, seguinte PID1489517 completou warmup24h de 39 contratos locais e11 REST (4 checkpoints retomados,7 snapshot GETs novos,0 epochs rejeitados),78% dos símbolos via histórico local. Não atribuir economia cumulativa sem contar GETs da primeira tentativa. Fechamento causal completo ainda não observado. D645 integrada e CI verde. Job f1252a044ea747f587fc03ad2f386d0d exit0: checkout técnico ffd5fa46e11cf70623d0a4c0856102fca7b9db26/tree d0c5b333da9c14de8dd6d93ff854e9dd190530ee, 71 testes PASS, preflight owner D644 runtime_verified=true, prefixo e estado corrente9/17/17, pausa seq0 inativa, sem alteração. Job baaa4e0dbfff422ba02af4ae285f062d exit0: instalador blob b6df93293506eb266df5016d214213bbdd073422, helpers pinados, runtime D644 e D643 painel confirmados, perfil e configuração compartilhada íntegros, pesquisa idle, 259 posições fechadas/0 abertas,276 intenções,259 funding reconciliadas, quotas usadas9/17/17; intenção/receipt D646 ausentes. Somente leitura, sem publicação, mercado GET ou ordem real. Seleção D646 sob gate local, dispositivo do PO ainda pendente.

## 09/12/2026 — D645 controle operacional de entradas PAPER

Implementada pausa/retomada no painel com o mesmo switch AUTO2, confirmação/CAS e tratamento de resposta perdida. Job37eace66b25043aa8c29ffdc3b12f2d9 exit0 no head técnico ee95c098b1dff9adfd4eb13cec914e4df3c99b4d/tree2d8694875530fb623e01c60a2e32f3b074bafd4b:52/52 PASS incluindo HTTP, CAS concorrente, OPEN pendente, guard de fill e saídas, perfis e painel. Cópia SQLite privada via backup read-only do diário operacional:276 intenções,276 eventos,277 outros registros meta preservados byte a byte no conteúdo das linhas; dois transitions só na cópia; leitura real0.0356s, pausa real/perfil intactos, zero GET de mercado/ordens. CI browser e revisão/CI do head final pendentes. D644 selecionada, testemunho em curso. Release e opt-in do controle separados; sem alteração real, nova estratégia ou custo. Ver docs/J5_PAPER_ENTRY_CONTROL_D645.md.

## 09/12/2026 — D643 runtime operacional, D644 gate final

Rollover D643 confirmado, preflight D644 real apto com histórico9 lotes/17 posições/17 GETs idêntico. J1 14UTC50/50, painel9/9 rotas200. Motor ainda teve abstenções REST; D644 permanece próxima publicação. CI Windows falhou apenas no hash do checkout CRLF; corrigido teste sem tocar produção. Cliente móvel e prova de coorte D644 pendentes. Histórico anual quase completo mas halted/no_progress, pesquisa estratégica adiada. Zero ordens/custo.

## 09/12/2026 — D644 pacote motor-only validado

93 testes PASS e preflight/repin simulado sobre estado real9 coortes/17 posições/17 GETs. Painel/supervisor/guard e autorização D643 preservados; nenhuma migração. CI final, rollover D643 e publicação local pendentes. Ver docs/J2_LOCAL_WARMUP_D644.md.

## 09/12/2026 — D643 selecionada; D644 código candidato

D643 painel ativo,259/259 fechadas reconciliadas,9/128 lotes e17/500 GETs, histórico preservado. Motor D643 selecionado sem restart, rollover ainda não comprovado. D644 reuso de WS local por contrato e fallback REST, replay9 ciclos/450 avaliações equivalentes,76% redução potencial de GETs de warmup; testes novos9/9 e regressões verdes. CI/revisão e instalador D644 pendentes; não selecionada. Mobile cliente pendente. Zero ordens/custo.

## 09/12/2026 — D643 pacote coordenado preparado

116/116 testes owner PASS e preflight real compatível, instalador único com migração 30→128 preservando 16/128/500, histórico e motor. Painel compatível primeiro; recuperação pós-fronteira por receipt comprovada em fixture. D642 segue ativa; dez registros horários N50 completos na janela consultada. CI/revisão e seleção administrativa D643 pendentes; primeiro lote pós-D642 e cliente móvel ainda não comprovados. Sem ordens/custo.

## 09/12/2026 — D642 ativa, D643 preparada em código

D642 cap30 selecionado sem restart, 8 coortes/13 GETs/13 posições novos preservados,259 fechadas/255 funding reconciliadas/4 fora. D643 103 testes PASS e migração isolada idêntica salvo limite30→128, projeção de capacidade e líquido fechado condicional; teto proporcional ao orçamento, sem alterar runtime. Aguardar CI/revisão e instalador coordenado; confirmar lote D642 real e mobile autenticado. Nenhuma ordem/custo.

## 09/12/2026 — D641 efetivamente operacional

10/10 fechamentos N50 completos desde publicação, D641 runtime/interlock true, 7 coortes novas completas,254/254 encerradas reconciliadas condicionalmente,1 ativa,0 consultas pendentes. Financeiro global pós-funding ainda incompleto devido à ativa. Cap8 próximo do limite; D642 helper de migração 8→30 sem redeploy, com demais quotas intactas, 39/39 PASS e inspect real sem escrita; gate administrativo e CI/revisão pendentes. Acesso móvel cliente ainda não demonstrado. Zero ordens reais/custo adicional.

## 08/12/2026 — D641 pacote coordenado pronto para CI/revisão

D639/D640/D641 reunidos na #856. 84/84 testes owner PASS, preflight real compatível, painel financeiro v2/v3 em cópia validado (242 reconciliadas,4 pendentes incorporadas ao lote de3 consultas), nenhuma alteração real. Instalador único preparado, gate local root/TTY e limites explícitos ainda necessários. D636 e D637 permanecem ativos; CI geral pendente, browser aprovado no código ensaiado. Acesso móvel não comprovado; nenhum live/custo.

## 08/12/2026 — D640 candidata, funding automático

Motor D636/painel D637 ativos; D639 integrada com CI pós-merge verde. D640 código e preflight owner63/63 PASS, 242 legadas/95 GETs preservados, quatro fechadas elegíveis/três consultas iniciais. Estado v3 não criado e autorização antiga intacta. UI distingue cobertura de fechadas e fora dos lotes. CI/revisão/publicação coordenada pendentes; acesso móvel autenticado ainda não testado. Sem ordens ou custo.

## 08/12/2026 — D636 primeiro ciclo aceito; D639 melhoria em validação

PAPER 17:00UTC50/50,961593 tick callbacks,1 entrada,0 candidate expired, sem overflow; terceiro fechamento completo consecutivo. D639 ensaio em cópia246 registros: rejeição de mark vencido903.94ms→0.0131ms (3 amostras), paridade com marca válida,26 testes PASS. Diagnóstico adicional separado mantém painel D637. Acesso móvel autenticado ainda não demonstrado; publicação D639 não executada.

## 08/12/2026 — D638 painel publicado; J6 D639 em desenvolvimento

Painel D637 ativo na VPS, financeiro/histórico/Host validados, motor D636 preservado; acesso cliente SSH móvel ainda não testado. 246 posições fechadas,242 funding condicionalmente reconciliadas,4 posteriores fora. J1 17:00UTC50/50; recibo D636 próprio pendente na última leitura. D639 prepara abstention rápida de marca de candidato inválida e diagnóstico de admissão/fill separado, sem alterar gates/estratégia.

## 08/12/2026 — D637 integrada, D638 painel em preparação

Motor D636 efetivo16:07UTC; 242/245 funding condicionalmente reconciliadas, dois planos completos,3 novas fechadas fora, global null. Segunda coorte completa D63316:00UTC. D637 CI verde/merge 6dbfc33302cf3e39bb4cff818ccfab5305c3ea1c, controles e financeiro prontos; preparar publicação somente painel D638 e túnel SSH existente. Sem restart motor ou perfil editado.

## 08/12/2026 — D636 instalada, J5 em implementação

PAPER D633 15:00UTC 50/50 e duas entradas. D636 selecionada PASS, runtime antigo até leitura15:29UTC; primary219 completo, suplemento23/17 requests inicializado,244 posições fechadas. D637 candidato expõe controles completos de saídas/risco, leitura financeira integral sob demanda e polling reduzido. Sem alteração de perfil, serviço ou estratégia.

## 08/12/2026 — D635 integrada, D636 seleção em preparação

N50 J1 14:00UTC 50/50. PAPER D633 perdeu primeiro fechamento por rate limit no REST warmup; tentativa seguinte capturou1200 velas. D634 e D635 integradas e validadas offline; D636 reúne sua publicação sem reset de primary e sem restart, com gate local do suplemento. Motor/painel ativos; não declarar coorte PAPER aceita até evidência.

## 08/12/2026 — D634 integrada; funding complementar preparado

D634 aprovada (44.74s→1.06s em cópia real), ainda não publicada. D633 ativo. 242 posições fechadas,219 com funding condicionalmente reconciliado;23 em plano complementar congelado com17 GETs iniciais pendentes, sem ativação. D635 prepara processamento incremental no supervisor original e consolidação contábil; sem alteração de perfil/serviços.

## 08/12/2026 — D633 em execução e plano funding concluído

Motor PID1187932/cwd D633, interlock true, D624 complete 219/219 condicionais/75 GETs/0 pendentes. N50 J1 13:00UTC 50/50. Handoff D633 2/2 pares de marks e join comprovados, lacuna máxima116.9s; coorte PAPER D633 ainda aguarda fechamento14:00UTC. D634 candidato acelera recuperação das operações existentes com as mesmas validações e nenhum novo ledger; sem release. Não declarar cobertura contínua, funding global ou rentabilidade.

## 08/12/2026 — conclusão financeira, publicação em preparação

D629–D631 integradas em código; D632 validada em owner (107/107 e 47/47), preflight 3 posições abertas compatíveis. D633 prepara sucessor de código único, preservando diário e funding. D628 continua operacional; CI e gate local pendentes. Não declarar cobertura contínua, funding resolvido ou rentabilidade.

## 08/12/2026 11:58 UTC — D629 integrada, D628 coletou tiers e D630/D631 validados focalmente

D629 merge816e12fb7892fc619735621863e3608fb893366e, CI Linux/Windows/browser SUCCESS. D628 efetiva desde11:40:55 UTC, PID1173192, interlock true; warmup 3/3 held com marks frescos, joined sem falha. D625 coletou50 schedules/1462 tiers;71 deduções ausentes,1391 publicadas conferem com fórmula oficial. D630/D631 código 7052b42b904e081020677332fb1cb0949e13161c: risco opt-in mediana950→473ms (cópia242, estado financeiro idêntico), 66+19 testes focados PASS, derivação condicional reconcilia50/50 e 3/3 thresholds com marks sintéticos. Funding D624 ready/0 GET, próximo timer12:18:15 UTC, handoff principal ainda pendente. CI e revisão do pacote D630/D631 pendentes; perfil inalterado e sem nova publicação/ordens/custo. Ver docs/OPERATIONAL_STATE.md e docs/J4_MOTOR_RISK_LATENCY_D630.md.

## 08/12/2026 11:38 UTC — D629 candidato validado; D628 selecionada, runtime pendente

Quatro frentes do motor reunidas por autorização PO. D629 código 259b80dce0c098d2a88128419b088b4aa2cac1cb, job e117c8de150944c3b5daf0167134472e exit0:252/252, zero skips/falhas/timeouts; job owner f4f5397433254d659e89f1edf617e49d exit0. Orçamento opcional de carteira no OPEN/fill, análise de concentração, funding por coorte, parcelas flexíveis e causalidade Mark Price/proteção/trailing. Diário real242 posições/239 fechadas/3 abertas, fluxo pré-funding -20.896236964310; coorte219/47 ainda pendentes. Perfil preservado. D628 seleção admin já aprovada 11:13, supervisor tick11:36 success/defer guard, PID antigo observado11:37:48; próximo timer12:18:15UTC. CI/revisão/merge D629 e validação operacional D628 ainda pendentes; sem release novo. Ver docs/OPERATIONAL_STATE.md e docs/J4_INTEGRATED_MOTOR_COMPLETION_D629.md.

## 03/12/2026 17:15 UTC — N50 recuperado; D595 provada com dados reais

D594 terminou17:13:39 UTC, novo universo ativado,364/364 candidatos completos,366 GET ranking+1 metadata, zero incompletos/gaps e census coincidente. WS/rotação timers active/enabled, REST N2 inactive/disabled. Primeiro close ainda pendente, próximo WS17:59:30 UTC. #788 comentário7386184084. D595 integrada3e81ad5661af2142b25aa972c9dce032a968d6f9/tree e6b6a6620fb590febae7f5abc730605d4bc60249, CI47157967266/47157967387 SUCCESS, review6174643990. Job9d3714148fdc4276a8a989e1ef9a47e1 exit0 confirmou evidência real92 gaps, mark96040/5587323, annual_ready=false, sem GET/ordens/reserva. PAPER94 fechadas/1 aberta; E04 aguarda flat e primeiro close. #788 comentário7386211324. D596 candidato: publicar juntos os dois checkouts D595 com pins instalados reais, uma transação local, rollback, guardas e timers originais, sem iniciar replay/alterar coletor. CI/revisão/execução local pendentes. Não pedir intervenção até pacote validado. Próximo: Mark Price continuar, primeiro fechamento N50 e publicação conjunta quando livre. Sem ordens/custo.


## 03/12/2026 — D595: tratar ausências observadas sem falsear cobertura

D594 integrada merge47387b17fed372d58c3055a11e6a872f266e56cb/tree f401bd672ad096212893bf58381e06c2e819920c, CI47147998433/47147998500 SUCCESS; PO armou timer17:01:20 UTC (recibo e systemctl confirmados), execução ainda não observada nesta entrada. D592 publicou e concluiu dois lotes Mark Price: 48.200 e 96.040/5.587.323, 100 GET, trade 5.245.706/5.245.798, zero mark gaps. Job owner529d49b862c54a15bf68e665b7287e91 exit0 verificou1.496.689 negócios em arquivos Bybit LIT/MON e zero dentro dos dois prefixos faltantes; ambos development, ledger preservado. #788 comentário7385687038. D595 candidato mantém denominadores e D558, adiciona preflight revisado apenas para estes intervalos, vínculos relatório/contrato D549 e opt-in administrativo de executor D560 compatível após mark/funding completos. CI/revisão/instalação ainda pendentes; sem alteração de serviços agora. PAPER inventário93 encerradas, net pré-funding -6.23080081245, análise de custos e saídas #809 comentário7385686077, 2 abertas; gate E04 não satisfeito. Sem novas ordens reais/custo. Próximo: terminal D594 e continuidade mark, validação D595.


## D577/D578 — continuidade operacional e evidências estratégicas (01/12/2026 UTC)

D577 integrado dbc6d3e62378dc7eb63a8f09b40f682a4b2f2fec, CI 46705727655/46705727512 SUCCESS; não instalado, staging bloqueado pela ferramenta administrativa, sem job. D572 motor e painel ativos, primeiro recibo D572 ainda pendente; não contornar bloqueio/reiniciar. Lote D564 17:36–17:46 exit0 +48200, 3984960/5245798 trade, mark 0/5587323, próximo slot 18:18:15; timers coleta e pesquisa pós-coleta ativos. D578 candidato #810: comparador reproduzível 600 células e 15 contrastes, perfis de resultado realizado/residual, risco nas duas ordens e faltantes explícitos, CLI offline em relatório existente, sem ranking. CI/revisão e execução real do novo código pendentes; preservar D555/D560/D564/D572/D576. #809 caderno obrigatório, matriz completa reanalisada independentemente via D552 comment 7320008170. Próximo: CI D578, merge elegível; D577 só sob recibo e acesso autorizado; anual 5m após trade/mark e gate D547; D549 digest externo antes de reserva. Sem ordens ou custo.

## D575/D576 — motor operacional e continuidade de entradas (01/12/2026 UTC)

D572 motor efetivo confirmado em 01/12/2026 17:18:31 UTC, PID152813, SHA 8421d046b7cbb62dc85aa19db114cde9902f9320/tree c2da06d12fe2597aff3ac37faf7871e0ea3f7f3e; job d512e61dd27e4e178a577367994d9c5a exit0 D574_NATURAL_ROLLOVER_OBSERVED=PASS. Painel D572 PID151481. D575 integrada f01e3aca5ccea781de9d369a14c02d18368efd23/tree f030bc1cbb30b0c1fb34f416384ef6490bbdc25d, CI 46700696290/46700696552 SUCCESS e revisão #806. Job isolado 641dd0b44d7a4389bc655ece873b0674 exit0: SIGTERM real ao subprocesso de fixture, ambos sockets offline encerrados, estado gravado e lock livre, 0,106s; sem sinal ao motor real. Latência de rede real ainda não comprovada. D566 anterior concluiu coorte com 50 closes, 918970 callbacks, 2 hipóteses, 47 esperas D463, 2 GETs válidos, 0 fills; não inferir causa definitiva. D572 primeiro ciclo em andamento, 0 abertas/1 encerrada/2 intenções. Coleta 17:18 deferida pelo job administrativo, próximo slot 17:36:15; último total confirmado 3936760/5245798 trade, mark 0/5587323. D576 candidato preserva entrada após falta transitória de mark, não consome chance por cotação pré-close, encerra novas tentativas no limite original de idade e retém contadores de relógio. Não muda risco, custos, margem, perfil, coleta ou execução real. CI/revisão e implantação pendentes; observar ciclo D572 antes de trocar motor. #796, docs/J2_J4_ENTRY_CONTINUITY_D576.md.

## D574/D575 — atualização única e encerramento cooperativo (01/12/2026 UTC)

D572 integrada 8421d046b7cbb62dc85aa19db114cde9902f9320/tree c2da06d12fe2597aff3ac37faf7871e0ea3f7f3e, CI 46695483398/46695483548 SUCCESS. D574 integrada e0fef5ac282a414ddd0c424de029d20dcc63a1b7/tree f0b7b010a8a97ec517c9eb409d4d8ab7b7e20a31, CI 46697940358/46697940421 SUCCESS, revisão 6136037733. D571 job 2335182bbe9a4919a15c35583b89fd46 cancel_requested; unit inactive/MainPID=0, sem cutover, lock livre. D574 job c6702b1a958a4f1d99c548865a6a9c9e exit0, D574_CODE_ONLY_RELEASE/PANEL_READBACK/REAL_LAB_HISTORY_READBACK=PASS; painel D572 PID151481 desde 17:08:13 UTC, motor D566 PID144933 preservado e configurado D572 para próxima lease. Recusas HTTP transitórias durante startup recuperadas. GET real confirma 1 pesquisa/24 cenários, matriz 6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd, 0 posições abertas/1 fechada/2 intenções. Job read-only d512e61dd27e4e178a577367994d9c5a armado para comprovar cwd/PID do motor D572; ainda sem rollover observado às 17:12 UTC. J1 17:00 UTC 50/50, zero faltantes/ordens; histórico anual ainda aguardando cobertura. D575 candidato: propagação cooperativa de SIGTERM/SIGINT para ambos WS, captura REST entre páginas, refresh, fallback e estado terminal. Não publica nova versão até confirmar operação D572; latência real de shutdown ainda não validada. #796, docs/J4_COOPERATIVE_PAPER_SHUTDOWN_D575.md.

## D572 — histórico de pesquisas persistente (01/12/2026 UTC)

D570 integrado af580804ab2aa4b3e83b60a3b7950b11066fd416/tree fd1f46451b3dca4006ebeec6a071ac35b6113b9c, CI 46690629810/46690630128 SUCCESS. D571 integrado 94717e813eb717dafef70cd4dec09bf7721fcf82/tree b2cec2668a9f574af76f1ba62da29ce82a30b4cb, CI 46693348266/46693348392 SUCCESS. Job real 2335182bbe9a4919a15c35583b89fd46 running, D571_BOUNDED_STAGING_AND_ROLLOVER_GATE=ARMED; não declarar implantação. Última coleta confirmada 3888920/5245798 trade, mark 0/5587323; lote 16:36 UTC ativo na última leitura. D572 candidato: guardar resultado e matriz exata automaticamente no diretório owner já gravável, consultar e paginar relatórios separados do job corrente, leitura compatível da custódia D569, sem apagar/sobrescrever nem executar pesquisa na consulta. Se falhar a gravação, manter memória e impedir perda por nova execução; tentativa de nova pesquisa repete primeiro o save. Sem alteração de perfil/motor/coleta ou autorização. CI/revisão e implantação pendentes. #796.

## D570 — continuidade de entradas e múltiplas posições (01/12/2026 UTC)

D568 integrado 65060849987d884c47a8999f88814f5e4d3e34bb, tree 8cbd20c8b570873d84b8de1accd22eaa04a39814; preflight real e replay -0,3349488558 USDT antes de funding PASS. D569 integrado c28caa9f0ad2eefb5e7d05a3cbe8d7a0ca84d5e2, tree 2632a1ad4aae18d501f8cc941029182abc495626, CI 46686649081/46686648914 SUCCESS no head fa6f70ecd9174901cc6aa9e07eb50921cabbd387, revisão 6135056593. Custódia de 24 cenários SHA 888ad4a5ef0e1e4e0dade0a2b7a654be39ba0fe362de09371ed02479f1097b09. Job real 5af5ce6ce2fc4ad9aade9e3ed155d79f exit0, D569_CODE_ONLY_RELEASE/PANEL_READBACK=PASS; painel D568 PID 145142; motor D566 rollover 16:16:48 UTC PID 144933 preservado, configurado D568 próxima lease. Recusas HTTP transitórias durante startup recuperadas. Último recibo anterior à execução D566: 50 fechamentos, 1.025.852 callbacks, 0 coortes pesquisadas, 0 hipóteses/fills; não atribuir ao novo motor. D570 candidato: admissão concorrente exclusivamente PAPER com rotas imutáveis, um OPEN em trânsito, recheck caps no fill, preservar relógios/limite do monitor. CI/revisão pendentes; não publicado. #796, docs/J4_MULTIPLE_PAPER_POSITIONS_D570.md.

## D547 — campanha mark e pesquisa anual de cinco minutos (27/11/2026 UTC)

D546 integrado 02c20e415a4c099792ed83f087212fbd665ced3a, CI 46016567928/46016567930 SUCCESS. Terceiro lote remoto PASS +48.200, total 1.557.120/5.245.798 trade-5m 365d, 3.688.678 faltantes, zero gaps reportados. Quarto lote active/running, início 16:25:17 UTC, ainda sem resultado. D547 candidato agrupa no mesmo instalador D546: campanha mark-5m 365d (janelas D536 de 390d), após trade-5m anual completo; preflight offline, replay anual 5m de mesmas oito entradas/seis saídas/cinco horizontes/stop 150bps do anual 1h, com funding/stress/exposição e reserva D534. Relatório separado, não sobrescreve anual 1h nem repete se arquivo final existir. CI/revisão/execução real pendentes. Sem ordens, release, J1/PAPER, alteração 50x/stops/sizing/perfil, custo ou ampliação de privilégios. Ver docs/J3_FINE_RESEARCH_D547.md.

## D546 — campanha local de coleta sem dependência de automação externa (27/11/2026 UTC)

D545 integrado 2adc90c1ea34d84cff71bf3c208a1678e0d9b55b, árvore a51c5159935c7af1dfeca3666acf37c5f8419c15 igual head 70173e36, CI 45990021083/45990021234 SUCCESS, revisão 6087395171. Primeiro lote D543 real PASS: 50 GETs, 48200 novas velas, 1461080/5245798 (27,85%) exatos 365d, 3784718 faltantes, zero gaps reportados. Consulta journal com --grep=d543-exact-history-coverage-v1 --lines=1 retornou JSON integral; consultas amplas truncavam. Automação externa coleta e gate D545 desativadas com requires_user_action=true, sem motivo recuperável; não presumir continuidade. Segundo lote D544 iniciado remotamente após gates, active/running confirmado. D546 candidato: campanha local de lotes D543 sob lock owner, 50 GETs/10s, pausa 300s entre lotes bem-sucedidos, máximo 80 lotes/20h, nenhum retry após erro/gap/stall, progresso compacto; tarefas fixas campaign-trade-5m-365 e -730 (não iniciar 730 antes de decisão operacional). Preparador e instalador versionado, mesmos privilégios, somente após CI/revisão e gate administrativo agrupado. Não instalar nem interromper lote atual. Sem J1/PAPER/perfil, sizing, mudança 50x/stops, ordens/release/custo. Ver docs/J3_HISTORY_CAMPAIGN_D546.md.

## D545 — atribuição financeira de risco de manutenção (27/11/2026 UTC)

D544 integrado/instalado 98e15e594722c472fbe99b4638e5be7934dc4239, probe e summary-annual remoto PASS sem repetir replay: 240/240 casados nas duas ordens, 7 positivos/208 negativos/25 mistos; melhor 90d w04_v15 protegido TP1 +24,7763..+32,7459, 4/9 meses positivos, 9 abertos, realizado pré-funding -41,6806. Coleta D543 exata 365d 5m ativa e automação de continuidade habilitada, baseline 1412880/5245798. D545 candidato: separa primeira possível violação na entrada/redução/barra sem redução, evidência mark-only em barra posterior de exposição constante sob hipóteses D538; atribui net condicional funding casado a stress possível/sem stress observado/stress indisponível, conserva PnL e contagens, D542 compatível com relatório legado. Não prova liquidação/tiers/calendário. CI/revisão e replay D545 real pendentes. Sem nova tarefa administrativa até agrupar melhorias; não interromper coleta nem repetir anual. Sem J1/PAPER, sizing, perfil, 50x/stops alterados, ordens/release/custo. Ver docs/J3_STRESS_ATTRIBUTION_D545.md.

## D544 — atualização controlada do executor e análise do relatório existente (26/11/2026 UTC)

D543 integrado 0b73f649e9ca41d9f8baf2a35fbf3833a26ec1d1, CI 45850463569/45850463581 SUCCESS, revisão 6076849896. D539 falhou por 10006, D541 replay anual e coverage-365 concluídos; não repetir. Executor segue ba803bf2, sem autorização administrativa para autoatualização. D544 candidato: CLI D542 --compact --annual-directory, resumo de horizonte, coortes, stress e comparação livre/TP4 pareada, preservando ambos referenciais; preparador offline do runner D541 verifica digest, troca coleta trade para D543 max50, adiciona summary-annual e D540 a futuro replay. Sem alteração de unit/broker/permissões; instalação administrativa após CI/revisão, backup/lock/probe, depois summary-annual sem GET/replay. Coleta só após normalização da quota. Sem J1/PAPER/perfil/sizing/ordens/release/custo. Ver docs/J3_EXECUTOR_UPGRADE_D544.md.

## D543 — pesquisa financeira real e eficiência de coleta (26/11/2026 UTC)

D541 replay remoto real PASS 13:06–13:12 UTC, 240 cenários em SHA ba803bf2: melhor 90d w04_v15 wide protegido TP1, 289/289 funding casado adverse-first, pré +26,3211, pós condicional +24,7763..+25,4949 USDT, stress hipotético 50/100/150bps possível breach 178/214/270 (não liquidação). D539 parou no lote2 retCode10006 após 100+26 GETs; consulta offline D541 PASS: 365d trade-5m 1412880/5245798, +60720 desde início, faltam 3832918; trade-1h 436320/437149. Funding/mark-1h permanecem 88382 registros/648 janelas e 465608/465609 no plano 390d; mark-5m 0. D542 integrado aae435067143b387e7e575a2de0192812cdeace1, CI 45823587561/45823587653 SUCCESS. D543 candidato --exact-missing: clip 365/730 e consulta apenas lacunas reais, reusa SQLite D528, INSERT atômico sem alterar checkpoint antigo; max50 GETs e >=10s, sem init, não alternar com modo legado. CI pendente. Executor instalado pinado anterior; atualização controlada necessária para D542/D543 e D540. Próximo: analisar relatório salvo sem replay e retomar aquisição exata após normalização da quota. Sem J1, PAPER, perfil, sizing, ordens, release ou custo. Ver docs/J3_EXACT_HISTORY_D543.md.

## D542 — continuidade autônoma e comparação financeira (26/11/2026 UTC)

D540 integrado 3d1eb48556bff990e955183fa12a57da99633396, CI 45821875157/45821875038 SUCCESS; D541 probe remoto PASS, executor fixo ba803bf2 sem exposição D540. D539 active/running em trade-5m lote 1, funding e mark horário já armazenados. Automação real criada para checar a cada hora, até 48 verificações, iniciar uma única vez replay-annual D541 após lock livre, registrar resultado terminal sem retry/ordens; não alterar serviços. D542 candidato lê JSON financeiro existente sem reexecutar, compara saídas apenas com mesma grade e cobertura de funding integral nas duas ordens, intervalos de diferença, coortes de entrada mensais e stress, realizado/aberto e concentração quando presente. Sem seleção automática ou validação financeira. Reserva 18+18 dias intacta, insuficiente para horizontes mensais; protocolo congelado antes de qualquer leitura independente, D537/D538 ainda development-only. Atualização controlada D541 necessária para D540/D542. CI/revisão pendentes. Sem J1/PAPER/perfil, sizing, 50x alterado, release, ordens ou custo. Ver docs/J3_FINANCIAL_EVIDENCE_D542.md e issue #4.

## D540 — coleta em andamento e diagnóstico de concentração (26/11/2026 UTC)

D537/D538 integrados ba803bf2d7db6aff2d18bc2a6ac9ccffc4f28fe4, CI 45704800545/45704800474 SUCCESS, revisão 6065234732. D539 serviço transitório owner iniciado; conector confirma active/running e leitura journal. Cobertura inicial exata 365d 1h 436320/437149; 5m 1352160/5245798. Funding 88382 registros e 648/648 janelas consultadas, mark-1h 465608/465609 no plano 390d, uma lacuna; zero GET nessas duas etapas, trade-5m iniciado. D540 candidato: exposição simultânea de caminhos independentes, sobreposição por ativo, frações remanescentes e concentração de ganhos pré-funding, opt-in development, duas ordenações, sem sizing/carteira. CI/revisão pendentes. Próximo: terminar D539, executar anual 1h com funding/mark/stress e exposição, completar mark-5m para pesquisa fina; não repetir D535 sem dados novos. Sem 50x alterado, stops, J1/PAPER/perfil, ordens, release ou custo. MCP consulta status/journal, mas sem UID owner. Ver docs/J3_EXPOSURE_DIAGNOSTICS_D540.md.

## D538 — avaliação de margem de manutenção em stress (25/11/2026 UTC)

Complemento D537, mesmo pacote: --observed-funding --maintenance-stress-bps com 1..3 hipóteses explícitas. Usa mark OHLC enquanto há exposição, menor fração positiva efetivamente visitada na barra, margem inicial proporcional, custos e débitos observados retidos (sem creditar lucros/créditos). Buffer <=0 sinaliza possível violação sob hipótese, não liquidação da Bybit; PnL legado não reescrito, tiers/calendário histórico não verificados. Lacunas não viram sobrevivência. Relatório por hipótese/caminho, testes offline e CI pendentes. D536 integrado; owner VPS bloqueado, sem nova coleta. Não alterar 50x, sizing (adiado PO), stops, perfil, J1, PAPER, release, ordens ou custo. Ver docs/J3_MAINTENANCE_STRESS_D538.md.

## D537 — funding condicional sobre exposição remanescente (25/11/2026 UTC)

D536 integrado e3c7192406ae63ea6a42c8aa175b30487b9665cd, árvore 44f7320d4836ea1b54becbb3c316d646ca4adba5, CI 45685488018/45685488030 SUCCESS. Conector VPS saudável mas runuser cia-probe continua sem permissão; PO sem terminal, nenhuma coleta real nova. D537 candidato integra --observed-funding em development: trilha causal de redução por barra/ordenação, taxas observadas D536 e mark da mesma resolução, limites condicionais de custo e net no subconjunto casado, indisponibilidade explícita sem imputação, manifesto de cobertura e hashes. Não prova calendário completo, settlement, liquidação, carteira ou OOS. CI/revisão pendentes. Próximo: aquisição owner D536, completar anual 5m, integrar avaliação de manutenção/liquidação, executar pesquisa com novos dados e congelar hipóteses antes de validar. Sem 50x alterado, stop/no-stop, sizing, J1, perfil, release, ordens ou custo. Ver docs/J3_FUNDING_REPLAY_D537.md.

## D536 — dados financeiros de posições longas (25/11/2026 UTC)

D535 anual 365d/1h real PASS: 240 cenários, 276395 slots pareados, 11 positivos (2/7/30/60/90d 0/0/3/2/6). Melhor 90d w04_v15 wide protegido TP1 150bps +26,3211 USDT, 289 caminhos, 9 abertos, realizado -41,6806, não realizado bruto +68,1065, PF1,2207; TP4 10% sem proteção +0,60239375 totalmente realizado, 52/289 TP4. D535 integrado 17575948eeb1d1c8babe38e7e7b74a2eca52abcc, CI 45646814867/45646814822 SUCCESS, revisão 6060609070. Não repetir. D536 candidato: coleta pública opt-in funding e mark-1h/5m no plano D528, checkpoints privados, janelas funding saturadas subdivididas, sem calendário presumido, consulta offline de cobertura de trade candles e mark/rates; primitiva de funding condicional por exposição remanescente e limites mark, ainda não ligada ao replay. Anual 5m cobertura atual desconhecida após rate limit 10006; MCP sem UID owner e sem Codex direto. Próximo: CI/revisão D536, medir cobertura sem GET, retomar dados de trade e derivativos separadamente após quota normalizada, integrar trilha de exposição/funding e mark/liquidação com tiers históricos ou stress explícito. Sem alterações de 50x, stops, sizing, J1, perfil, PAPER, release, ordens ou custo. Validação/holdout preservados; nenhuma aprovação financeira. Ver docs/J3_DERIVATIVES_HISTORY_D536.md.

## D535 — correção do replay anual e resultado residual real (25/11/2026 UTC)

D534 integrado em 62275c93ac5ebb35c704173819e4d0fb8cbef3d9, CI 45626662806/45626662887 SUCCESS. Recibo owner anual 1h falhou antes de progresso: DataValidationError; causa determinística D529 reutilizava grid mínimo 2 de D524 e comando forneceu 150 sozinho. D535 opt-in de singleton apenas D529, regressão anual 240 cenários e estágio de erro sanitizado. Residual 90d/5m PASS 288 cenários, 52.283 slots pareados, 131/288 positivos pré-funding; w04_v15 wide protegido TP1 100bps, 168h, 75 entradas, +22,7638 USDT (60,70bps, PF1,9184), realizado -8,0172 e não realizado bruto +30,8651, 5 abertos. Não repetir D533 nem tratar marcação como lucro realizado. CI/revisão D535 e anual real pendentes. 1h 464770/465609; anual 5m rate limit 10006 em 356 GETs, páginas preservadas, cobertura atual desconhecida. Próxima ação: rodar anual 240 cenários após CI, recuperar comparação TP4 do relatório salvo, completar coleta 5m em lotes independentes após quota. 50x, sem mudança de stop inicial, sizing, J1, perfil, release, ordens ou custo; funding/liquidação/OOS pendentes. Ver docs/J3_ANNUAL_RECOVERY_D535.md, issue #4.

## D534 — horizontes de semanas e meses (25/11/2026 UTC)

PO confirmou que sete dias não é prazo obrigatório para fechar posição. D533 integrado 305aab29c990fffb0f221b9b03febad21a073b6b, CI 45625538121/45625537966 SUCCESS, revisão 6058619841, real pendente. D534 candidato: até 180 dias de observação (cap explícito), separação de realizado hipotético e saldo aberto marcado, custos incorridos versus eventual saída, conservação e contagens abertas/encerradas; prefixo de cobertura e reserva original dos 36d, não rotular histórico já visto como OOS. Horizonte longo exige base >=365d e flags explícitas; validação de meses precisa janelas inéditas maiores que 18d. Prioridade aquisição 365d/5m no plano D528 existente e expansão 730d, sem repetir 90d. CI/revisão e execução real pendentes. Mantidos 50x, stops iniciais, discussão stop/no-stop adiada, sem J1, perfil, sizing, release, ordens ou custo. Funding/liquidação não verificados; MCP sem UID owner; Codex direto indisponível. Ver docs/J3_LONG_HOLDING_D534.md.

## D533 — estudo do último 25% após D532 real (25/11/2026 UTC)

D532 integrado em d8710a58ce5b95a62ac177f162f622319278c0d7, árvore 78ee68ff1d091d0a14d62608dc6a3fac6f70c792, CI 45617888630/45617888596 SUCCESS; real 239/288 positivos, 58.163 slots 48h. SMA30/60 wide 150bps +41,8977 USDT / 168, média 49,88bps; compressão 0,4 volume 2x +20,8113 / 74, 56,25bps; EMA9/21 +52,3692 / 323, 32,43bps. PO pede residual 25% livre ou TP4 10% e possível proteção, mantém discussão stop/no-stop para depois. D533: oito entradas D532, baseline + cinco variantes (livre, TP1 proteção, TP3 proteção, TP4 10%, TP4 protegido após TP3); 100/125/150bps, 48h/168h 5m, 288 cenários, grade comum e cobertura longa obrigatória, contagens por alvo e saldo após TP3. Sem mudar stop inicial ou 50x, sem sizing. Código candidato, CI/revisão e execução real pendentes. Próximo: executar D533 development, congelar lista pequena e testar validação/holdout sem ajuste, funding/liquidação antes de aprovação financeira. Base 90d/5m completa, anual 1h parcial 464770/465609; não repetir coleta. Sem J1, perfil, release, ordens, custo. MCP sem UID owner; Codex executor direto indisponível. Ver docs/J3_RUNNER_TP4_D533.md e issue #4.

## D532 — otimização focalizada após D531 real (25/11/2026 UTC)

D531 integrado em 88686aed25fe73477ecc21a3e3abc116a24f0ffd, CI 45522079928/45522079985 SUCCESS, revisão 6051223842, árvore 5112eae8c611f3b1d59d8ee5d13c33f940362be2. D531 real PASS: 285 cenários, 51 líquidos positivos pré-funding, 58.163 slots cobertos; squeeze forte sem/com RSI 30/30 positivos. Wide sem RSI 150bps 81/182, +32,7669 USDT, 36,01bps, PF 1,4407; protected 131/182 +28,9930, 31,86bps, PF 1,6859; baseline +13,2346, trailing +12,6796. D530 90d/5m completo (1.296.000 velas), anual 1h parcial 464.770/465.609. D532 24 entradas editáveis (largura/volume, MA, BB, FR, RSI, Pivot como veto, cooldown), quatro saídas incluindo wide protegido, stops 100/125/150bps, 48h, 288 cenários focalizados; seleção explícita de nomes preserva warmup comum e evita repetir famílias anteriores. Desenvolvimento somente, depois congelar candidatos e testar validação/holdout em ordem. Código candidato, CI/revisão e execução real pendentes. Sem afirmar liquidação, funding, carteira ou OOS, sem sizing, perfil, J1, release, ordens ou custo. MCP sem UID owner; Codex executor direto indisponível. Ver docs/J3_SQUEEZE_OPTIMIZATION_D532.md e issue #4.

## D531 — saídas parciais e proteção em pesquisa (25/11/2026 UTC)

D530 integrado em dbf9d03678da8c9617c065dbfa16126dd17989d5, CI 45521088598/45521088705 SUCCESS, review 6049890764. D530 399 cenários ainda não executados; D529 real 420/420 negativos na ordenação adversa 1h. D531 acrescenta matriz JSON opt-in de saídas: perfil owner de referência e até 5 variantes de alvos/tranches/runner, proteção do preço de entrada após parcial e trailing após alvo escolhido, ambos efetivos apenas na barra seguinte e monotônicos. Não altera perfil nem comportamento padrão D517/D529. Compara as mesmas entradas e trajetórias, ambas as ordenações, custos, payoff médio e profit factor líquido pré-funding; não presume que stop no preço de entrada zere custos. Runner marcado ao fim do horizonte. Preset com 4 variantes; 19 estratégias x 3 stops x 1 horizonte x 5 saídas = 285 cenários numa triagem focalizada; grade completa opcional até 3000. Primeiro executar D530 no desenvolvimento; não repetir D529 nem consumir holdout. Coleta 5m continua bloqueada por erro não identificado, diagnóstico D530 aprovado; MCP sem UID owner. Sem ordens reais, sizing, custo, J1 ou publicação. Ver docs/J3_EXIT_RESEARCH_D531.md. Código candidato, CI/revisão e execução real pendentes.


## D530 — pesquisa de entradas e continuidade do histórico (25/11/2026 UTC)

D529 real concluído em f91de881a062c752b6e76adde922545a3645e300: 420/420 cenários adversos 1h negativos, 56987 slots elegíveis/cobertos em cada horizonte, 54d desenvolvimento, 18/18 reservados. RSI melhorou 160/231 pares e piorou 71; melhor BB reentry sem RSI -8,22 bps (250/72h, 216/372 positivas). Não repetir D529; recuperar decomposição de custos/ordenação/meses/regime do relatório privado. D528 90d 1h completo 108000/108000; anual 395280/465609 antes da retomada; retomada 365d e 90d 5m pararam J1BybitCaptureError sem causa específica, progresso posterior desconhecido. D530 adiciona hipóteses pullback/retomada e squeeze Bollinger editáveis, controles pareados sem/com RSI (19 estratégias, 399 cenários), sem alterar residente; diagnóstico sanitizado do coletor e pacing configurável. Próxima ação: revisão/CI, aquisição 90d 5m prioritária com no-retry em bloqueios e depois anual; pesquisa 5m quando coberta; 50x e sizing adiado. Não tocar holdout, J1, perfil, serviços, ordens ou custo. Ver docs/J3_ENTRY_RESEARCH_D530.md.


## Correção de inicialização D528 (24/11/2026)

Primeira tentativa owner de coleta real 90d/1h no SHA 7ae59574b1b21e6a132e083fe729df0def874f52 falhou antes de salvar plano, em freeze_cohort: AttributeError ticker_received_at_ms; o contrato real D451 expõe ticker_received_ms. Corrigido junto à entrega D529 #755, sem mudar formato do plano ou apagar dados. Regressão com snapshot D451 real produzido pelo seletor, mais fluxo CLI init/retomada em diretório owner temporário, transportes injetados, lock e armazenamento reais. A CI anterior D529 (45512585927/45512586259) foi verde, mas não cobria a fronteira de inicialização. Novo head exige CI/revisão. Retomar no MESMO diretório histórico, --init somente se plano ausente; preservar arquivos de diagnóstico e checkpoints. Não repetir J1 nem D526. Nenhuma cobertura longa ou PnL novo comprovado.


## D529 — pesquisa retrospectiva longa (24/11/2026)

D528 integrado em 7ae59574b1b21e6a132e083fe729df0def874f52, CI 45510118117/45510118137 SUCCESS; 38,6 GB livres na VPS via host_status; coleta real ainda pendente, MCP sem acesso owner. D529 reusa hipóteses D526 e saídas D517 em modo REST retrospectivo separado: indicadores contínuos por sequência, reset nas lacunas, RSI somente veto, 1h/5m, 24/48/72h, matriz padrão 420 cenários por partição. Partições 60/20/20 sem cruzamento de trajetórias; holdout exige parâmetros congelados e não deve ser usado para ajuste. Métricas por mês e regime, hashes e cobertura; coorte sobrevivente, não N50 histórico. Não equivaler ao reseed D526, carteira ou liquidação. Ver docs/J3_LONG_REPLAY_D529.md. Código e testes candidatos; CI e execução real pendentes. Próximo: coleta owner 90d e expansão 365d, replay desenvolvimento após aceite, 5m e universo mais amplo. Sem alteração J1, perfil, serviço, ordens ou custo.


## D528 — prioridade: base histórica de 90/365/730 dias (24/11/2026)

PO autorizou ampliação substancial da base, mantendo 50x e RSI como confirmação, sizing D527 adiado. Base de pesquisa independente do horizonte de cada trade. Primeira entrega: armazenamento privado separado da J1, coorte D451 atual congelada de 50 ativos (sobrevivência explícita, NÃO Top50 histórico), páginas opt-in 1h/5m até 1000 velas, shards de 30 dias, clipping após launch, backfill/SQLite/checkpoints existentes, leitura exata entre shards, ranking causal dentro da coorte e relatório de cobertura. 90 dias primeiro, estender para 365 (390 planejados) e 730 sem baixar novamente janelas completas. Sem alegar mercado completo/deslistados. Limites de rede/disco, sem retry automático nem publicação. Ver docs/J3_LONG_HISTORY_D528.md e issue #4. Próxima etapa: coleta owner real, adaptador D526 de replay retrospectivo de várias janelas, horizontes 24/48/72h, métricas por regime/mês e validação cronológica fora da amostra. Não falsificar D461/WS, não voltar à J1.

D526 pesquisa real aceita exploratória: 140 cenários (83 positivos, 43 negativos, 14 sem caminhos), 50x, mesmo corte D524; evidência registrada #752, não repetir. D525 integrado sem publicação em 64863220c7b7c2182a03fa3e7b95f0a6c6fc3044, CI 45505591002/45505591011 SUCCESS, revisão #751. D528 implementação inicial `0f1614048a6ec229ccc587f55befce2653692578` na branch `chatgpt/j3-long-history-d528`; CI, revisão, cobertura real e adaptação do backtest longo pendentes. Nenhum download ampliado confirmado. MCP não tem UID owner; execução via proprietário quando código aprovado; sem ampliar privilégios. Não publicar PAPER sem gate, nem alterar perfil/ordens reais.


## Prioridade vigente — pesquisa estratégica em 50x (24/11/2026)

Decisão expressa do PO: manter 50x nesta etapa; adiar integralmente a frente de banca, margem e dimensionamento. D527 permanece no rascunho #753 (head b8a395ad4076f3eefb9731d78116ec791c508a1c) sem integrar nem publicar. D526 integrado em `b25175f88e562642830a5c1413ff6690523abca2`, CI 45486116138/45486115445 SUCCESS, RSI apenas como confirmação/veto do sinal original. A grade existente suporta 20 estratégias × 7 stops (50, 75, 100, 125, 150, 200, 250 bps) = 140 cenários, com referência 50x. Não criar outro motor ou repetir D524. Comparar controles e vetos, qualidade das entradas, stops antes TP1, recuperação posterior, MAE/MFE e resultado líquido pré-funding. Depois estudar pullback/retomada, compressão e amostras/horizontes 24/48/72h. Stops 200/250 bps são contrafactuais sem liquidação modelada, não aprovação financeira. Não alterar perfil ativo, J1, serviços ou ordens reais. D525 repinado exclusivamente ao D526, não D527; exige CI, revisão e gate explícito de publicação. Endpoint privado retorna 404 e execução owner via MCP indisponível; pesquisa real D526 ainda não executada. A próxima ação concreta é executar a bateria isolada D526 no histórico existente com os sete stops e devolver resultados, sem esperar release. Ver docs/J3_RSI_VETO_D526.md e docs/PAPER_RELEASE_D525.md.


## D524 — bateria conjunta de stops (24/11/2026)

**D523 integrado:** squash `d4f9514a955f43541dbb019e4860659e99ea389d`, árvore idêntica ao head `7efbc72bdb24d6e4a3cbb929f7d2a9264f89d25e`; CI Linux/Windows/docs 45482153258 e QA móvel geral 45482153675 SUCCESS. Revisão técnica registrada na PR #749. Nenhuma publicação posterior confirmada.

D524 executa 18 estratégias swing/RSI × 5 stops iniciais (50,75,100,125,150 bps) em uma única passagem causal, reutilizando sinais e trajetórias 5m, sem mudar perfil, custos, alvos, margem ou alavancagem. Grid editável 2..8 stops crescentes, mutuamente exclusivo com stop avulso; CLI/API/painel D522. Cada estratégia apresenta todos os resultados e métricas D523, mesma cobertura, sem escolher vencedor. Limites de uma tarefa e timeout do worker mantidos. Ver `docs/J3_STOP_GRID_D524.md`. Branch `chatgpt/j3-stop-grid-d524`, commit `0466025ded34ab038fa03add1e73c4b411c7a2b6`: código/testes escritos, CI e revisão pendentes. Não há resultados novos de mercado. Próximo: CI/revisão/merge, execução real 90 cenários no cutoff D521, e release PAPER agrupado com gate e rollback. MCP não pode assumir UID owner; não contornar. Sem custo, J1 ou ordens reais. Horizonte atual até 12h; aumentar cobertura PIT e trajetórias de 24/48/72h é próxima frente de pesquisa, funding/mark/liquidação/OOS pendentes.


## D523 — RSI do ativo e pesquisa swing (24/11/2026)

Pedido PO: RSI 14 independente da FR BTC, pesquisar melhor qualidade de entrada e stops mais largos para swing. RSI Wilder configurável (faixas LONG e espelho SHORT), opcional no motor D513, sem alterar perfis salvos. Matriz independente 18 estratégias (controles e pares RSI); stop de pesquisa independente do perfil, API/painel D522 e CLI; métricas stop antes TP1, primeira hora, toque posterior, positivos com stop e MAE/MFE de caminho integral. Detalhes e experimento em `docs/J3_SWING_RSI_D523.md`. Valores são hipóteses, não recomendação; 50x exige avaliação de liquidação e não permite pressupor que stop largo seja alcançável. Horizonte de vários dias e dados funding/mark/PIT/OOS continuam pendentes; não alterar J1, perfil ativo, serviço ou ordens reais.

**D522 integrado** squash `23e3255f9ef8f35791791b096ae66fc27ec33a47`, árvore idêntica ao head `01a00370d224cb7ea18b41b86e5e4b58796ec9fc`, CI 45473289196 e 45473289340 SUCCESS, revisão técnica registrada na PR #748. D521 recibo real PASS registrado nessa revisão (25 estratégias, 24h sinais, 4h replay, 119/167 caminhos completos no breakout, -6,322895 USDT). Nenhuma publicação posterior confirmada. D523 código/testes em branch `chatgpt/j2-j3-swing-rsi-d523`, commit `c069d1b643491e47f6eaf7e8387e027153b60ef3`; CI, revisão e execução real pendentes. Próximo: validar, integrar, preparar release único sujeito ao gate de publicação PAPER; executar a matriz de stops RSI nos dados privados, sem repetir D521. O acesso MCP UID owner continua bloqueado, não contornar. Não existe executor Codex direto nesta sessão.


## D522 — pesquisa local acionável pelo painel (24/11/2026)

**D520/D521 integrados:** main `a43d052f18ea0badedc6aa03a2aec9fe8a2e625f`, árvore idêntica à revisão aprovada `7c411d8850cc747207fb87a2e28ad4d9b2734f50`; CI Python/docs/Windows [45471908252](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45471908252) e QA geral móvel [45471909532](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45471909532) SUCCESS. Matriz 23 hipóteses + 2 controles, Bollinger opcional, nenhuma modificação do perfil ativo. Executar primeira bateria real com este main fixado, cutoff 1795547640289 e horizonte 4h, reutilizando suplementos D518. Resultados reais ainda não recebidos. D519 roteiro integrado, mas D515 permanece a versão publicada.

**D522 em desenvolvimento:** botão de execução de pesquisa, consulta de progresso/resultados no painel existente e API loopback GET/POST /api/combination-research. POST usa as mesmas verificações Host/Origin/header/JSON do editor; não amplia bind, permissões ou credenciais. Uma única tarefa em processo filho do owner com comando fixo, prioridade reduzida, timeout 300s, matriz validada de até 24 hipóteses adicionais, horizonte 1..12h e cutoff explícito ou última captura D518 salva. CLI recebe matriz por stdin, sem execução de código arbitrário nem arquivo de entrada fornecido pela API. Confere revisão do perfil antes/durante/depois; mantém somente último relatório em memória e não grava perfil, journal ou histórico. UI padrão 25 estratégias, permite repetir com outro horizonte, mostra cobertura, LONG/SHORT, PnL condicional, custos e exemplos. A API admite matriz customizada estritamente tipada, sem rede nem ordens. Não iniciar pesquisa automaticamente nem alegar execução pelo MCP antes de validar permissões reais POST. Branch `chatgpt/j3-local-research-jobs-d522`, implementação/testes/documentação enviados; CI e publicação pendentes.

**Próximas ações:** obter recibo real D520/D521 usando checkout isolado aprovado; revisar/validar D522, preparar release único que inclua laboratório, Bollinger e execução de pesquisa pelo painel, com gate D519 atualizado ao SHA de produto e rollback; depois verificar operação da API pelo MCP. Funding, mark/liquidação, OOS e acesso móvel privado ainda pendentes. Nenhum custo adicional, ordem real ou alteração J1.


## D521 — Bandas de Bollinger configuráveis (24/11/2026)

Pedido explícito PO: acrescentar Bollinger ao motor de entrada e à pesquisa de combinações D520. Campo opcional `bollinger` em IndicatorSelection, desativado por padrão/ausente em perfis legados, período 2..120 (exemplo 20), multiplicador de desvio-padrão populacional 0,1..10 (exemplo 2, até seis casas decimais). Média central SMA dos fechamentos, bandas superior/inferior = SMA ± multiplicador × desvio-padrão populacional; somente velas fechadas. Dois modos selecionáveis: rompimento (LONG acima da superior, SHORT abaixo da inferior; neutro dentro); retorno (LONG quando o fechamento anterior estava abaixo da inferior anterior e o atual retorna para dentro das bandas atuais, SHORT simétrico a partir de cima; evento de uma barra). Bandas de largura zero não geram sinal. Confluência D513 exige concordância com EMA/SMA/Pivot ativos; não altera volume/cooldown/força relativa BTC nem regras de saída. Warmup apenas quando ativo, período+2 e limite de 122. Valores não são parâmetros otimizados. Compatibilidade: JSON antigo aceito sem mudanças; rollback a código anterior após salvar campo novo requer revisão do perfil.

Matriz exploratória D520 mantém as 15 hipóteses originais e adiciona oito: Bollinger isolado com FR (rompimento/retorno), SMA 20/50 + Bollinger, SMA 20/50 + Pivot + Bollinger (fatores 2 e 2,5), EMA 9/21 + Bollinger com/sem Pivot e SMA 20/50 + Bollinger retorno. Total 23 novas hipóteses + 2 controles, comparadas na mesma amostra 5m e mesmos custos. Nenhum parâmetro em produção alterado, sem OOS, funding/liquidação validados ou ordem real.

**Estado:** D521 incluído na branch `chatgpt/j3-combination-research-d520` / PR #747 (D520 anterior `653e6e0bdc6c4876848d3687ebf993eb9433e600` permanece imutável e só executa as 15 hipóteses). Alterações motor, parser owner, interface, matriz e testes; CI do novo head e execução real pendentes. Não alegar resultado da bateria. Próximo: validar head D520+D521 e executar as 25 estratégias no cutoff já fixado 1795547640289, sem nova coleta nem alteração de serviços. D519 instalado? Não: apenas integrado o instalador; D515 continua em operação até gate. MCP sem acesso UID owner para os arquivos privados. Sem Codex executor disponível, implementação direta via GitHub. Nenhum custo adicional.


## D520 — bateria de pesquisa de indicadores combinados (24/11/2026)

**D519 roteiro integrado** em `09c6de2af790671c2af5860c52e34167e7f291e6`, head `cbc9e193ba4ee394bbbb14f2b7cf0999de2d3c34`, CI Linux/Windows/docs 45468931413 e QA mobile geral 45468931399 SUCCESS. Não executado cutover; D515 permanece instalado. Roteiro anterior fixa D518; para evitar instalação dupla, priorizar executar a bateria D520 isolada e posterior publicação agrupada se houver nova superfície de produto.

**D520:** solicitação explícita de pesquisa por confluência. Matriz editável em docs/examples/d520_indicator_research_matrix.json, 15 combinações (SMA, EMA, Pivot SuperTrend e thresholds direcionais de FR versus BTC), mais controles breakout e EMA legado. Mesmo prefixo causal e amostra original D512; mesmas regras de saída D517/5m D518 e custos do perfil sem gravação; reuse de suplementos sem rede. CLI scripts.run_j3_combination_research_d520 congela cutoff, lista métricas comparáveis, exemplos cronológicos e hashes de dados. Ordem descritiva por média adversa após custos, limiares de amostra 20/70% explicitamente ajustáveis; sem vencedor automático ou OOS. Branch `chatgpt/j3-combination-research-d520`, implementação e testes de contrato adicionados, CI/revisão pendentes; resultados reais das combinações NÃO obtidos nesta nota. O acesso MCP existente não consegue assumir UID cia-probe e não há API batch na versão instalada; não contornar. Próxima ação: concluir validação e executar uma única bateria em checkout isolado owner usando os suplementos já salvos no recibo D518, cutoff 1795547640289, horizonte 4h, sem downloads da Bybit ou mudanças de serviços. Analisar todas as combinações, sem rejeitar amostras pequenas como se fossem provas. Posteriormente criar superfície de pesquisa local segura para repetir experimentos sem intervenção rotineira, sujeita aos gates de publicação; funding, mark/liquidação e acesso móvel continuam pendentes. Sem gasto adicional.


## D519 — resultados reais da pesquisa e publicação agrupada (24/11/2026)

**D518 integrado:** squash `549742a5f101359b26c18eee4a522f125e7b511e`, árvore idêntica ao head `198057fa9a49b10894a3e321d6e0df32918cd374`; CI [Python/docs/Windows](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45463718726) e [QA geral mobile](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45463718338) SUCCESS.

**D518 executado pelo proprietário na VPS:** terminal `=== D518 RESEARCH PASS ===` compartilhado em 24/11/2026. D516 recuperou 122 barras para 56/56 símbolos (112 GETs, 0 omitidos, retrieved_at_ms=1795547531711). D518 recuperou 15.396 candles de 5m para 55/55 símbolos (55 GETs, retrieved_at_ms=1795547640289). 26 arquivos originais, 24 pares horários, 1.176 ativos-hora elegíveis, 0 exclusões warmup/conflito; 62 barras necessárias para EMA 10/30/60. Sem J1 tocada ou ordens reais. Amostra retrospectiva, não observação prospectiva.

**Replay 4h, 5m**, margem 1 USDT, 50x, stop 50 bps, alvos 100/200 bps, duas parciais de 50% da posição inicial e runner 0, perfil breakout vigente não alterado. Resultados condicionais pré-funding:
| Regra | Hipóteses | Caminhos completos | Adverso USDT | Favorável USDT | Casos sensíveis 1h → 5m |
|---|---:|---:|---:|---:|---:|
| Breakout | 167 | 119 | -6.3228951773 | -5.1982326773 | 18 → 3 |
| EMA 10/30/60 | 11 | 8 | -2.7209 | -2.3462375 | 2 → 1 |
| Referência LONG | 1176 | 856 | -191.1249097611 | -186.6289597611 | 79 → 12 |

Breakout adverso: bruto +4.3750672622, custos 10.6979624395 USDT; 44 positivos/75 negativos. Referência horária da mesma amostra: -9.1991326773 / +1.9291298227 USDT. Refinamento 5m eliminou o resultado positivo do cenário favorável horário. Soma de hipóteses independentes, não carteira/execução/resultado real. EMA com 8 caminhos não permite conclusão robusta. Sem funding, liquidação, trailing ou OOS validados. Coleta e replay aceitos funcionalmente pelo recibo; sem afirmar rentabilidade.

**D519 preparação:** motor/painel D515 ativos, J1 ativo, checkout D515 em uso e dois drop-ins D507/D515 preservados, conforme leitura MCP. Novo roteiro fixa revisão aprovada D518, reusa suplementos sem rede, confirma zero abertas, exige autorização terminal, valida a rota real 5m após publicar o painel e antes de iniciar motor. Mantém perfil/diário e overrides anteriores; rollback remove só D519. Não exige resultado positivo nem contagem fixa (janela histórica móvel). Sem release executado. Branch `chatgpt/paper-lab-release-d519`; validação e merge do roteiro pendentes. Próximo: aprovação do roteiro e cutover PAPER único; depois funding/mark/risco de liquidação e acesso móvel privado. Sem gasto adicional.


## D518 — resolução de cinco minutos para saídas (24/11/2026)

**D517 integrado:** squash `4d29deb2f3ee551d27d7877a7d857152b2b1fa4c`; head `0bea42b3f46ba9410c16460c4cf75439baa1af6c`, CI Linux/Windows/docs [45461430184](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45461430184) e QA mobile geral [45461430589](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45461430589) SUCCESS. D516 e D517 ainda não publicados/coletados na VPS; D515 continua instalado.

**D518 em desenvolvimento:** mesma API Bybit pública kline, intervalo 5, com opt-in explícito e janela de até 36h/432 barras por símbolo; padrão do transporte J1 permanece inalterado, sem novo timer ou coleta contínua. Seleciona apenas membros históricos com observações consecutivas e sobreposição de preço corroborada; até 80 símbolos, uma GET por símbolo, sem retry ou credenciais. Suplemento owner-only separado, timestamp real de recuperação e digest. D517 refina exclusivamente caminhos horários completos cujos 12 candles de 5m por hora reproduzem OHLC original; não modifica hipótese de entrada ou membership. Mostra cenário adverso/favorável, cobertura, ambiguidade e comparação 1h sobre exatamente a amostra 5m. Seleção de resolução no painel e CLI D516 ampliado; nenhum GET do painel chama Bybit. Ainda não é trajetória tick a tick, execução, mark price, liquidação, funding, OOS ou carteira. Branch `chatgpt/j3-intrahour-replay-d518`, CI/revisão e captura real pendentes.

**Próxima ação:** validar e integrar D518, fazer uma coleta owner isolada de D516+D518 e replay D517/D518, sem parar PAPER nem J1. MCP não pode assumir UID owner; se necessário, operador executa procedimento único fixado à revisão aprovada. Agrupar futura publicação das três entregas após gate. Funding histórico/mark, risco de liquidação e acesso móvel privado são as frentes seguintes. Sem ordens reais ou gasto adicional.


## D517 — replay histórico condicional de stop e parciais (24/11/2026)

**D516 integrado:** squash `249b0bbf9ac7f97d87765e0c1499713557f65914`, head `6a6c5c1068ae699c8fa9bec8c57e0d0b5e282890`, CI [Python Linux/Windows](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45459529839) e [QA geral mobile](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45459529663) SUCCESS. A árvore do merge é idêntica à do head aprovado. Ainda sem coleta complementar real ou publicação; D515 continua instalado e MCP não consegue assumir UID owner (limite de grupos). Não refazer J1 nem D515.

**D517 em desenvolvimento:** laboratório D512 agora oferece horizonte explícito de 1..12 horas para cenários de stop, saídas fragmentadas e residual, reutilizando o perfil D453, alocações PRE1 e custos PRE2. Mesmo conjunto de hipóteses D512; replay apenas com sequência completa de velas originais consecutivas, sobreposições verificadas; ausência de preço/cobertura não vira zero. Entrada hipotética na abertura observada da próxima vela, referências ex post, dois caminhos de extremos por vela, sem inventar ticks ou horários de fills. Gap adverso usa abertura; toque do stop liquida todo o restante no cenário; alvo usa preço de referência e percentuais configurados. Residual marcado ao fim do horizonte com custo estimado de saída, sem modificar runner operacional. Contabiliza ganhos/perdas condicionais, parciais, stops, residual, ambiguidade e perdas >= margem solicitada. Não é simulação de carteira, não comprova liquidação, funding, trajetória intrabar, execução ou OOS. Nenhum novo ledger, ordem ou alteração VPS. Código e testes adicionados na branch `chatgpt/j3-partial-exit-replay-d517`; CI e revisão pendentes. Não houve executor Codex direto disponível nem execução local da suíte nesta continuidade.

**Próxima ação:** revisar/validar D517, integrar quando elegível; combinar a execução do complemento D516 e o replay D517 em checkout isolado owner, sem parar o PAPER; planejar publicação agrupada sujeita aos gates. A cobertura existente ainda não demonstra rentabilidade. Próximas lacunas J3: sequência de candles intrahorários reais (dados de trades/mark), funding observado, risco de liquidação por manutenção e protocolo holdout cronológico; acesso privado móvel. Sem gasto adicional ou ordens reais.


## D516 — histórico ampliado de pesquisa J2/J3/J5 (24/11/2026)

**D515 publicado:** SHA `4c3b123785318249c20b343ceb721dbf1a431f73`; proprietário confirmou interativamente `AUTORIZO CUTOVER PAPER`, terminal `D515_RELEASE=PASS`. MCP confirmou ambos os serviços PAPER ativos, timer J1 ativo, perfil breakout legado preservado, 0 abertas e 1 encerrada, nenhuma ordem real. Scorecard D511 responde com resultado condicional -0,3349488558 USDT antes de funding. Centro de decisões D509 responde. Laboratório D512 sobre dados arquivados reais: EMA 10/30/60 insuficiente (48 barras contíguas de 62 exigidas na consulta); comparação exploratória 2/3/4 devolveu 63 observações EMA e 163 breakout precificadas. Valores hipotéticos, não retorno de carteira nem OOS. Evidência na discussão da PR #742. Não reinstalar D515 nem refazer J1.

**D516 em desenvolvimento:** o transporte compartilhado existente aceita 72h por página (ou caso específico de 720h), enquanto D461 aceita até 122h. D516 resolve via duas páginas validadas apenas acima de 72h, mantendo o transporte e J1 inalterados. Para comparação dos arquivos anteriores, nova coleta owner-only opcional recupera até 122 velas por ativo ancorado em sua primeira presença nos últimos 24 pares horários congelados D461; sem ranking atual retroativo. Valida toda sobreposição, grava suplemento imutável e separado com hora real de recuperação. D512 injeta somente barras anteriores à âncora, na hora da âncora, sem sobrescrever originais e sem usar suplemento para preços posteriores de avaliação. UI oferece opção explicitamente retrospectiva; modo original continua default. CLI de captura/reuso e testes de paginação/causalidade/ausência de dados adicionados. Branch `chatgpt/j3-retrospective-warmup-d516`; CI/revisão pendentes. Não executado com dados reais ainda, sem deploy D516 ou gravação de perfil/diários.

**Próxima ação:** integrar D516 após gates; preparar execução isolada do CLI no UID owner, com permissões públicas de pesquisa existentes e revisão fixada. MCP consultou o painel, mas a tentativa inofensiva de identificar UID com runuser falhou por impossibilidade de alterar grupos; não contornar esse limite. Se necessário, proprietário executa uma única coleta separada, sem reinício de serviços, antes de publicar outras melhorias agrupadas. Não declarar retorno ou validade OOS. Frente seguinte: replay intrabar e funding/liquidação sobre dados verificáveis; acesso móvel privado. Sem ordens reais ou custo adicional.


## D514 — compatibilidade do selo J6 no candidato D513 (24/11/2026)

O head `1a111137646926cef044e14c03f627018a884082` da PR #741 teve QA móvel geral SUCCESS (45412740016); CI Python/docs/Windows (45412740525) terminou FAILURE. Logs Linux: 3.618 testes, 84 erros e 1 falha, todos com a mesma causa-raiz: o campo opcional `indicators` (None em perfis legados) entrou indevidamente no serializador escalar do selo v1 offline. Os sete testes específicos D513, comparação histórica personalizada e roundtrip owner D487 passaram. A correção nesta branch exclui apenas esse campo do digest histórico e rejeita explicitamente novas seleções no selo legado breakout-only, sem modificar o formato do diário nem os hashes existentes. Regressão adicionada para preservar o hash canônico anterior. Nova CI do head será necessária; sem release ou alterações VPS nesta fase.


## D513 — composição de indicadores parametrizável J2/J3/J5 (24/11/2026, código em validação)

**D512 integrado:** PR #740 squash `ad3e2ce212dfdff1b7421ed8431b7ff05b172431`; head `45527477de751c1a23b72ba82a2a67f24bfcfbaa`, CI [Python/docs/Windows](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45409956630) e [QA móvel geral](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45409956516) SUCCESS. Nenhum deploy; não comprova acesso aos arquivos históricos privados.

**D513:** solicitação explícita PO: ligar/desligar EMA, SMA e Pivot Point SuperTrend individualmente e editar valores. Branch `chatgpt/j2-configurable-indicators-d513`. Novo modo `indicator_combo` no avaliador observado existente D435, 3 slots EMA/3 SMA independentes, pivot configurável, confluência causal sem cruzamentos simultâneos. Todos off = novas entradas suspensas. D453 lê a seleção tipada, D487 salva atomicamente, D450 dimensiona warmup apenas de ativos, preflight D505 aceita o modo e D512 compara combinação salva com as regras anteriores. Compatibilidade com perfis existentes e preservação de posição/saída/risco, J1 e ordens reais. Testes de math SMA/EMA, pivôs causais, conflitos, perfil salvo, histórico e ausência de sinais adicionados; CI ainda não comprovada nesta nota. Não houve acesso a Codex executor direto, checkout local não pôde acessar DNS GitHub; implementação via GitHub, sem alegar testes locais.

**Próxima ação:** validar CI no head exato, inclusive integração owner e regressões, corrigir e integrar sem publicação. QA geral móvel não substitui inspeção específica da nova tela. Preparar release conjunto D509+D511+D512+D513 somente após gate D507, preflight com UID owner e preservação de dados. Se usuário salvar novo modo após release, rollback ao código anterior exige restaurar cópia owner do perfil anterior, sem alterar os diários. Nenhuma ativação de estratégia na VPS feita aqui, não há prova de paridade exata com TradingView nem OOS. A configuração é do usuário; não aplicar parâmetros arbitrários ao perfil em operação.


## D512 — laboratório comparativo sobre histórico REST arquivado (24/11/2026, em desenvolvimento)

**D511 integrado:** squash `3d5037f73eb688aec75716c178c34c20175d351e`, head revisado `2fe008d51c9365d749f6ddca311dd2391b2aebdf`, PR #739; runs [Python/documentação](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45406930229) e [QA mobile](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/45406930130) concluídos com SUCCESS, jobs Linux/Windows e QA geral aprovados. Não atribuir ao QA geral uma inspeção visual específica do novo cartão. A evidência verificável nesta continuidade é CI do head; não há log de uma execução local isolada dos quatro testes anteriormente mencionados. D511 não foi publicado na VPS.

**D512, branch `chatgpt/j3-archived-strategy-comparison-d512`:** compara rompimento e EMA cruzada com períodos explícitos do formulário, demais parâmetros do perfil salvo, coorte original de cada arquivo D461, warmup comum a partir de arquivos mais antigos sem conflitos, hora futura como observação ex post, custos hipotéticos PRE2, benchmark LONG e toques em stop/alvos. Integração no GET loopback /api/strategy-comparison e painel J5, sem alterar o perfil operacional. Limites: 72 arquivos, 24 pares horários, falta de preço futuro explícita, não OOS validado, sem preenchimentos ou funding/mark/liquidação reais. Testes adicionados; CI do head e revisão ainda pendentes. Documento docs/J3_ARCHIVED_STRATEGY_COMPARISON_D512.md.

**Próxima ação:** conferir CI/revisão D512, corrigir falhas e integrar quando elegível. Preparar atualização PAPER única para D509+D511+D512 (release owner sujeito a gate e rollback), sem reiniciar J1 ou alterar posições abertas. Homologar comparação sobre arquivos reais da VPS; a execução nesta sessão não teve acesso aos arquivos privados nem comprova a amostra disponível. Posteriormente completar intrabar, funding, liquidação e holdout pré-registrado. Sem ordens reais e sem custo adicional.


## D511 — scorecard de posições PAPER precificadas, desenvolvimento (24/11/2026)

A partir da main verificada `1ae9fb0aee56b0c9cdeae7071917acb4b0167e15` foi iniciada a branch `chatgpt/j3-paper-scorecard-d511` para avançar J3/J5 sem aguardar o release D509. Reusa D454/D487/D505: fechamento de posições PAPER com preços e custos hipotéticos persistidos, sem novo diário financeiro. Entrega scorecard no JSON do /api/paper-session e nos cartões móveis do painel (ganhos, perdas, retorno condicional antes de funding e drawdown entre fechamentos). A janela de 50 recentes + posições antigas ainda abertas NÃO é todo o histórico; o painel sinaliza cobertura incompleta e precificação ausente. Nenhuma conclusão OOS, PnL real, funding efetivo, liquidação real ou proteção nativa.

Situação: implementação na branch, testes focados incluídos, CI de HEAD pendente; **NÃO implantado na VPS** e não altera o release D507 anterior nem a J1. A PR D509 #738 está integrada em main porém endpoint novo retornou HTTP404 na VPS; implantação D509/D511 depende de gate de release e rollback. Próximo trabalho autorizado: CI, revisão da branch D511 e merge sem produção quando verde; depois ampliar J3 com amostra histórica causal e OOS real, mantendo PAPER.


## D510 — Centro de Decisões integrado ao produto, publicação VPS ainda pendente (24/11/2026)

**Entrega integrada e funcional em código:** PR #738 merged no SHA `30dd6a596cccbe95c2dded7c6e7e39ecb4cb52d1` após head verificado `bd3bb59fb2a5af6f36ed8843ae3ab284eff231e3`, CI Linux **3.600 PASS**, Windows **3.600 PASS (674 skips POSIX)**, QA mobile/Chrome sucesso (runs 45404676604 e 45404676501). Em vez de criar mais um motor de sinais, a mesma pesquisa REST existente agora classifica **todos os 50 contratos** por hipótese técnica e alinhamento BTC, com motivos por ativo; o mesmo diário da lease PAPER registra contadores agregados de etapas/abstenções e os expõe em `GET /api/paper-decision-funnel`, apenas loopback privado. Console mostra etapas WS confirmadas, pesquisa, candidatos e posições, lista completa de decisões históricas com filtros e atualização automática, sem modificar política ou enviar ordens reais.

**Diferença código vs execução:** após merge o MCP verificou que motor PAPER e Console continuam active/running no checkout D507 anterior e J1 N50 timer active/waiting. Novo endpoint D509 ainda HTTP404 na VPS, logo a tela nova **não foi publicada**. Diário permanece 0 OPEN / 1 CLOSED ARBUSDT STOP, `orders_sent=false`. Não dizer que os motivos novos já apareceram no aplicativo operacional, nem que a amostra REST (10 hipóteses/5 BTC na leitura anterior) corresponde a operações de mercado. Precisa de cutover PAPER separado autorizado, preservando backend e stop de posições, com rollback do D507; ao colocar D509 no ar, o novo recibo de lease só conterá contadores de motivos depois de uma lease real. Código não é rentabilidade. Próxima jornada de valor é J3 com histórico ampliado e backtest de parciais/custos reprodutível a partir dos perfis editáveis, sem ordens reais nem gastos.


## D509 — painel de decisões PAPER e funil N50 pesquisável (24/11/2026)

**Evolução funcional J2→J5, sem novo motor ou trading:** Console privado PAPER 8766 passa a expor um painel de "Por que não abriu uma posição?" a partir do **recibo verdadeiro da última lease pública D459**, com etapas e contagens da confirmação de velas WS, preparo da coorte, candidatos relativos ao BTC, intenções e posições PAPER registradas. Categorias de bloqueio seguro (contrato público pendente, lote/margem, validação de entrada e expiração) são registradas como contadores agregados permitidos, sem identificadores privados nem log de exceções. Esses dados não alegam proteção de stop nem conexão ativa: observação de atividade atual segue o heartbeat D456.

**N50 histórico real:** a mesma pesquisa REST imutável existente classifica TODOS os 50 membros como referência BTC, sem hipótese técnica, hipótese rejeitada pela força relativa BTC ou candidato histórico. A interface PT-BR filtra essas categorias, mostra o total em cada estágio e atualiza o preview automaticamente, preservando o botão de nova análise. Histórico REST **não** é apresentado como entrada PAPER, nem é usado para abrir uma posição. Perfil editável continua afetando só novas sessões, e a interface corrige a trava do preview após salvar uma edição.

**Limites:** não altera o risco J3, a estratégia escolhida, alavancagem, stops, metas, permissão de mercado, WS, diários AUTO2/AUTO4 ou J1. API nova `GET /api/paper-decision-funnel` é apenas loopback, somente leitura, com verificação de owner 0700/0600, tamanho, conteúdo, timestamps e eventos permitidos. Testes focados no funil e segurança acompanham o produto. Código integrado e deploy são fases distintas; não declarar a nova tela instalada antes de gate da VPS.


## D508 — D507 PAPER instalado e verificado na VPS (24/11/2026, 13:23 UTC)

**Release PAPER confirmado, diferente de mero merge:** operador executou `deploy/vps/paper_research/owner_paper_cutover_d507_once.sh` pinado no merge `171a549dfcce21c80dd6c13cf1a74ad9ef9b0c48` com blob Git `14a38300a19e3f4a1c13f7bccd889468106def35`. Após preflight read-only `private_owner_paper_readback_consistent`, 0 posições OPEN e confirmação explícita `AUTORIZO CUTOVER PAPER`, o script registrou `D507_RELEASE=PASS`, `D507_CODE_SHA=056845fdc46b8c2d1b08acd86be75e59dd368bac`, `D507_HISTORY_ENDPOINT=HTTP200`, `D507_J1_UNTOUCHED=YES`, `D507_LIVE_ORDERS=NO`.

**Verificação independente MCP após release:** ambos `cia-paper-research-d498.service` e `cia-paper-config-d498.service` `ActiveState=active/SubState=running/Result=success`, start 2026-11-24 13:23:11 UTC, com **mesmo novo WorkingDirectory privado D507**, drop-ins `90-cia-d507-pinned.conf`. J1 `cia-j1-n50-ws.timer` `active/waiting`, último disparo 12:59:30 UTC, próximo 13:59:30 UTC. API nova `/api/paper-history?offset=0&limit=25` responde 200 schema `d502-owner-paper-history-page-v1`, 1 registro CLOSED; `/api/paper-session` retorna 0 abertas/1 CLOSED ARBUSDT SHORT STOP, `orders_sent=false`, PnL PAPER condicional antes de funding não verificado de -0.3349488558 USDT. Perfil owner permanece `breakout`, EMA2, margem 1 USDT, leverage 50x, 2 saídas 50/50. EMA-cross 10/30/60 é **configurável mas não foi ativado**. Pesquisa REST histórica atual 50 símbolos/24 candles e 10 hipóteses (5 candidatos BTC); são hipóteses, não ordens/sinais prospectivos.

**Ocorrência no corte:** na parada do processo antigo, systemd registrou timeout e `SIGKILL` (status 9), antes de iniciar o processo novo. Como a preflight exigiu 0 OPEN e o diário/serviço posterior estão consistentes, não há evidência de perda de posição neste corte; ainda assim, **melhorar encerramento cooperativo de leases longas/timeout antes de futuros releases**. Não alegar supervisão 24×7 certificada, proteção nativa Bybit, alvos parciais prospectivos ou rentabilidade. Sem ordens reais, despesas extras ou alteração da J1.


## D507 — cutover PAPER opt-in preparado para executor root owner (24/11/2026)

Novo procedimento `deploy/vps/paper_research/owner_paper_cutover_d507_once.sh` para executar UMA vez na VPS `VPS previamente identificada no terminal do operador` sob root humano autenticado. O código de produto que será instalado é fixado em `056845fdc46b8c2d1b08acd86be75e59dd368bac` (já aprovado CI, J2 EMA cross configurável, J4 arquivo de rotas CLOSED, J5 histórico paginado/OPEN pin e preflight D505). Script primeiro verifica host/UID/propriedade de serviços, serviços PAPER/J1 ativos, clona em diretório privado 0700 de `cia-probe` sem tocar nos checkouts atuais, confere SHA exato e executa pré-teste owner read-only D505 sobre os diários existentes. Exige 0 posições abertas e `orders_sent=false`.

**Gate explícito:** nenhum serviço é alterado até o usuário digitar exatamente `AUTORIZO CUTOVER PAPER` no terminal. Com aprovação, o script para somente o motor PAPER, relê 0 posições abertas, instala drop-ins systemd que alteram **somente WorkingDirectory** dos dois serviços PAPER para o checkout novo, preserva ExecStart/ReadWritePaths/credenciais/perfil/SQLite/stop/timers J1 e verifica endpoint privado de histórico 200, serviços e pré-teste D505. Falha ativa tentativa de rollback removendo drop-ins e retomando os serviços anteriores; não faz migrations nem trading. Código versionado com testes de sintaxe bash e contrato de gate.

**Sem evidência de deploy ainda**. Próxima etapa após CI e merge do script: 1 execução humana autorizada na VPS, copiar ao chat apenas o resultado sanitizado. Após êxito, verificar estado pelos endpoints MCP e registrar o release; não confundir UNIT active com estratégia rentável ou stop nativo.


## D506 — integração D505 e bloqueio de cutover PAPER (23/11/2026 UTC)

**Código finalizado e integrado**: PR #736, head validado `62203404cebf10b65ba8e9833909b0e3cd64b001`, squash na main `e36037a72c2d58f58036a8be1f06756a11efade6`. CI HEAD Linux/documentação **3.594 testes OK** e Windows **3.594 testes OK (669 skips POSIX)** no run 45281771023, navegador mobile **SUCCESS** no run 45281771044. O fechamento foi sem produção e sem ordens. Não equiparar CI verde com lucro nem implantação.

**Valor entregue em código**: posições PAPER abertas antigas continuam no topo do painel J5 mesmo após ficarem fora das 50 operações mais recentes; CLOSED antigo permanece acessível por paginação, sem duplicar OPEN na lista de encerradas. O novo `scripts/preflight_paper_owner_d505.py` valida perfil owner, inventário do journal AUTO4 e histórico D502 em modo read-only sem criar SQLite, importar credenciais, acessar rede nem reiniciar serviços. Prova da suíte foi em arquivos de teste isolados, **não sobre o diretório real da VPS**.

**VPS atual preservada:** unidade de pesquisa D498 e serviço J5 D498 active/running, J1 N50 timer active/waiting, `orders_sent=false`; 0 abertas, 1 encerrada ARBUSDT SHORT por STOP no journal antigo. O serviço de pesquisa fechou mais uma lease com `bounded_run_completed` e reinício programado às **22:42:49 UTC**, `ExecMainStatus=0`, NRestarts=4 (não inferir falha). `/api/paper-history` continua não disponível no deploy antigo. São dois checkouts owner privados diferentes (motor e painel), logo cada um exige troca controlada.

**Bloqueio operacional verificado:** MCP VPS atual não consegue acessar/sincronizar os diretórios privados como `cia-probe` (`stat` negado; `runuser` devolveu `Operation not permitted`). Não contornar a barreira nem declarar release realizado. Para o cutover, falta executor autorizado sob o dono dos arquivos, com gate de ampliação de acesso se necessário; primeiro rodar D505 na cópia owner isolada, conferir SHA e diários, depois atualizar motor e J5 preservando J1 e oferecendo rollback, sempre sem ordens reais.


## D505 — preflight owner e posições antigas ainda abertas (23/11/2026)

**Implementação candidata, sem deploy:** o painel de PAPER D487 reserva a visão das últimas 50 operações do AUTO4, mas agora **fixa adicionalmente todas as posições atuais não encerradas**, mesmo que uma operação antiga e ainda aberta tenha saído da janela por checkpoint de operações fechadas. Posições OPEN/PARTIAL aparecem antes de CLOSED. Histórico paginado mantém operações encerradas sem duplicar posições abertas na área de histórico. O monitor financeiro, rotas e diário persistente são inalterados.

Novo `scripts/preflight_paper_owner_d505.py`: comando unprivileged/owner-only e read-only que valida o perfil D453, a integridade da leitura D487 e uma página D502 do SQLite real, com coerência de contagem, zero ordens enviadas e resposta sanitizada sem símbolos, preços, caminhos ou IDs. **Não reinicia serviços, não libera trading e não executa release.** Testes incluídos com diário real isolado e perfil EMA configurável 10/30/60.

**Situação observada na VPS antes do cutover**: D498 ativo, J1 N50 ativo, diário PAPER 0 abertas e 1 ARBUSDT SHORT CLOSED/STOP, sem ordens reais; `/api/paper-history` ainda 404 no serviço da VPS, logo funcionalidades recém-integradas **não estão implantadas**. MCP permite leitura de HTTP/systemd mas não tem permissão para entrar como `cia-probe` e escrever checkout/diretórios owner. Falta executor autorizado para a homologação com diário privado e cutover PAPER sujeito aos gates aplicáveis. Isto não é sinal de falha do produto, nem pode ser resolvido fingindo acesso.


## D504 — integração D502/D503, código validado sem release (23/11/2026 UTC)

**PR #735 integrada na main**, SHA de merge `090e4e07accb0a50958c40a9d13227625ac4300c`, HEAD revisado `9c14a0a8739e694f37d9723df360a4d4e45d87d4`. CI no HEAD: Linux/documentação **3.590 testes OK** (run 45271593728), Windows **3.590 testes OK, 665 skips POSIX esperados** (mesmo run), Chrome/mobile **SUCCESS** (run 45271593753). Nenhuma revisão ou thread impeditiva. CI após o squash não foi atestada como concluída na conferência inicial.

**Produto em código:** estratégia horária alternativa de cruzamento de três EMAs configuráveis (exemplo 10/30/60), com warmup causal REST até 122h e confirmação WS final, mantendo o perfil legado breakout por padrão; gestão J4 arquiva exclusivamente rotas PAPER totalmente encerradas em arquivos owner-only imutáveis, conserva o SQLite AUTO4 e mantém o monitor com limite de 50 rotas atuais; J5 oferece histórico paginado e read-only. Sem migração ou alteração de serviço nesta integração.

**VPS não atualizada pela PR:** `cia-paper-research-d498.service` e `cia-paper-config-d498.service` seguem active/enabled; `cia-j1-n50-ws.timer` active/waiting/enabled. Última leitura do diário existente: **0 posições PAPER abertas, 1 encerrada ARBUSDT SHORT por STOP**, sem ordens reais. Não alegar que EMA cross ou arquivamento foram exercidos sobre dados públicos no host, que 51ª operação foi observada ou que alvos duplos foram executados por sinais genuínos. Próxima etapa funcional: homologação isolada de configuração e histórico do novo código; cutover do operador VPS sujeito aos gates de release, seguido de observação prospectiva de TARGET1/TARGET2, reingresso e resultados ajustados aos custos. Sem custo adicional nem ordens reais.


## D502 — arquivo imutável de rotas CLOSED e histórico J5 paginado (código em validação, 23/11/2026)

O manifesto D425 continua limitado a **50 rotas simultâneas**, mas deixa de usar o teto como limite para a quantidade total de operações históricas. Quando uma abertura PAPER nova encontra o manifesto cheio, D448 arquiva **somente rotas totalmente encerradas**, com journal AUTO4 reconciliado, como sidecars owner-only `paper-closed-route-<SHA256>.json` imutáveis. Arquivo é gravado e sincronizado ANTES da substituição atômica do manifesto. Reinício ou erro entre os passos não perde a rota original nem duplica o arquivo; entradas de posições ativas, parciais ou reservas pendentes não são removidas. O SQLite financeiro nunca é truncado, migrado ou destruído.

J5 8766 passa a ler as últimas 50 posições do SQLite e disponibiliza `/api/paper-history?offset=N&limit=25` (limite 1..50) exclusivamente no loopback já autorizado, recuperando planos de rotas antigas pelo arquivo com digest validado, sem expor IDs financeiros. As contagens do painel incluem posições históricas além de 50 e intents recentes sem bloquear consulta. **Ainda não foi implantado na VPS**; PR #735 draft até CI e revisão. O uso de 50 como teto de **rotas ativas** é uma proteção de recursos, não meta de posições nem limite de histórico.


## D503 — EMAs configuráveis com histórico ampliado (código em validação, 23/11/2026)

Adicionado `entry_mode=ema_cross` opt-in no perfil owner, com períodos editáveis ordenados `ema_cross_periods=[10,30,60]` (faixa 2–120). A EMA rápida cruza a intermediária no último candle **confirmado** e o preço precisa ficar do mesmo lado da EMA de tendência. Volume mínimo continua configurável; o cruzamento não exige rompimento nem o veto de compressão ATR. Os cálculos usam Decimal, SMA de inicialização, somente candles fechados. Perfis legados sem novos campos permanecem no modo `breakout`.

D461 amplia, somente quando necessário, o warmup REST imutável de 24 para no máximo 122 horas por ativo, mantendo 50 GETs para a coorte N50 e timestamps de observação originais; D462 continua exigindo 1 close WS final validado, sem promover o histórico REST a sinal confirmado. A UI configura apenas **novas sessões PAPER** e não altera posições existentes. Testes e CI ainda precisam ser conferidos; **não implantado na VPS**, não há ordem real, rentabilidade nem confirmação live de cruzamento. Histórico de posições e arquivo de rotas seguem como frente distinta D502, não declarar resolvidos.


## D501 — reutilização segura de símbolos e histórico preservado (23/11/2026)

Jornada de produto PAPER continuada após ARBUSDT SHORT **automaticamente fechado por STOP** em 18:23:50 UTC com saldo 0/437,1, sem ordem real e resultado condicional antes de funding de **-0,3349488558 USDT** (não é perda real).

**Código** `4550c32387fbcf11c793c6a2b7591297b4805636`: o roteador D391 distingue **posições ativas** (`confirmed_remaining_units > 0`) de **rotas históricas encerradas**, preservando seleção por ID para J5/D446; histórico encerrado não é inscrito no ticker WS nem reserva o símbolo em `_by_symbol`. Continua proibido ter **duas posições ativas na mesma moeda** (restrição de netting). Manifest D425 de operações encerradas mantém o histórico e pode coexistir com uma nova rota ativa para o mesmo símbolo, sem duplicar ledger. D453 e D445 reconhecem manifest somente com posições encerradas como `no_held_paper_positions` em vez de simular supervisão inexistente. Leitor J5 escolhe rota pelo ID histórico, não pela moeda, para não misturar operações diferentes.

**Validações** executadas como `cia-probe` na VPS: D391 **14 PASS**, AUTO4 materializer + held public D445 **20 PASS**, residente/fallback D453 **11 PASS**; smoke owner lê ARBUSDT como CLOSED/STOP com resultado condicional e mantém a demo BTC como PARTIAL. **Implantação em PAPER concluída**, por fast-forward verificado, nos diretórios de código de pesquisa e interface na VPS, unidades persistentes `cia-paper-research-d498.service`, `cia-paper-config-d498.service` e `cia-paper-btc-demo-d498.service` **active/enabled** às **18:37:54 UTC**, sem novos restarts após substituição (`NRestarts=0` no momento da conferência). J1 `cia-j1-n50-ws.timer` continuou ativa. Endpoints privados `127.0.0.1:8766` `/`, `/api/profile`, `/api/paper-session`, `/api/paper-demo` e `/api/paper-operator` HTTP200; vista de posições automáticas **0 abertas, 1 encerrada**. Nenhuma operação real, custos adicionais, produção externa, API privada ou exchange stop. Não confundir serviço ativo com proteção ininterrupta.

**Limites ainda abertos:** manifest D425 mantém no máximo **50 rotas históricas+ativas** (não há arquivo histórico ilimitado no painel); eventual arquivamento histórico reutilizando os mesmos bancos precisa ser entregue antes de atingir esse limite. O reingresso futuro no mesmo símbolo tem suporte de código e fixture, mas **ainda não houve novo sinal real da mesma moeda para comprová-lo operacionalmente**. A primeira sequência automática com *alvo 1 + alvo 2* também não foi observada; o ciclo comprovado foi encerrado por STOP. Painel ainda é exclusivamente loopback, sem publicação móvel autenticada. Próxima ação elegível: acompanhar a próxima vela Bybit 1h, posições/saídas reais do PAPER, manutenção do monitor e desenvolvimento da visualização/histórico sem criar operações ou falsos fills.


## D499–D500 — primeira operação automática PAPER concluída e exibida (2026-11-23)

**Entrega comprovada em dados públicos Bybit, sem ordens reais:** no fechamento horário de **15h BRT / 18:00 UTC**, o motor J2/J4 gerou sinal **ARBUSDT SHORT** e registrou AUTO2 PAPER `FILLED` hipotético de **437,1 ARB** com margem configurada **0,99999738 USDT** e alavancagem registrada **50x** (`opened_at_ms=1795456814788`). Em **15:23:50 BRT / 18:23:50 UTC**, o monitor intra-hora registrou reserva REDUCE_ONLY de **STOP** (`tranche_step=-1`) e preenchimento **hipotético** de **437,10 ARB** ao preço público de referência **0,11489 USDT**; diário AUTO4 agora: `initial=437.1`, `remaining=0.00`, `filled_exit=437.10`, **1 saída STOP FILLED**, nenhuma saída TARGET, nenhum saldo residual. Resultado condicional, calculado pelo modelo com taxas/slippage antes de funding não verificado: **-0,3349488558 USDT**; **não é PnL financeiro real**, não houve ordens reais nem execução na corretora. Esta é a primeira comprovação do fluxo automático **candle real → sinal → PAPER OPEN → ticker intra-hora → STOP → CLOSED**. Os dois alvos de ganho (50% + 50% sobre a posição inicial) ainda NÃO foram atingidos/demonstrados automaticamente, logo não declarar essa parte aprovada.

**Correção de degradação pós-abertura:** serviço D498 havia reiniciado repetidamente após `ticker_failure_category=paper_execution_callback_failed`. Uma reprodução independente com WebSocket público real em **cópia isolada 0700/0600 do diário**, sem alterar posição original, capturou **`DataGapError: PAPER quote router conflicting replay`**. Em SHA **`cc7bd8eae4d85912e2fba091471f723dbd0bd2a2`**, D449 e fallback held-only D453 descartam **somente** o evento de cotação não causal `DataGapError` com contagem de abstenções, sem derrubar a observação inteira; erro de validação financeira inesperado continua fail-closed. No fallback, contagem de callbacks financeiros positivos é necessária para declarar `held_paper_lease_completed`. **17 testes focados PASS** na VPS. Mesmo diário PAPER preservado; código aplicado por fast-forward no diretório de trabalho da VPS e `cia-paper-research-d498.service` reiniciado às **18:25:46 UTC**. Serviço `active/enabled`, `NRestarts=0` até **18:31:17 UTC**, heartbeat recente; não equivale a cobertura ininterrupta nem a stop nativo Bybit. J1, painel e BTC-DEMO permaneceram ativos.

**Interface e histórico básico** em SHA **`c769eacae9382f02ea63125e54fe5c89ecaefea9`**: `scripts/serve_paper_profile_lab_d487.py`, HTML/JS apresentam posições automáticas **OPEN/PARTIAL/CLOSED**, razão STOP ou TARGETS, quantidades, preço de stop e dois alvos, margem/alavancagem de entrada, resultado PAPER condicional antes funding, e distinguem demo BTC legada sem inventar margem. Smoke owner na VPS: **0 posições automáticas abertas, 1 encerrada (ARB STOP)**, resultado `-0.3349488558` e `orders_sent=false`; demo BTC separada permanece parcial. Serviço `cia-paper-config-d498.service` relançado com novo código; `/api/profile`, `/api/paper-session`, `/api/paper-demo`, `/api/paper-operator` retornaram **HTTP200** em `127.0.0.1:8766`. Painel ainda **local/privado**, sem acesso externo móvel publicado.

**Prioridade seguinte, jornada única:** (1) manter operação contínua e observar próximo fechamento real sem reinícios; (2) resolver **reutilização de símbolo após posição integralmente encerrada**, pois manifest D425/D448 preserva rota histórica e bloqueia nova posição da mesma moeda, mantendo histórico no SQLite sem ordens fictícias; (3) comprovar duas saídas parciais + encerramento automático num próximo sinal elegível, sem forçar candles ou alterar controles; (4) disponibilizar painel ao celular com autenticação e acesso mínimo, sujeito aos gates aplicáveis. Não voltar à J1 nem abrir frente paralela de indicadores/ML. PR de desenvolvimento #734 continua revisável; CI do commit final requer conferência antes de merge. **Nenhuma publicação de produção e nenhuma ordem real.**


## D495–D498 — jornada integrada PAPER operacional e reinício após boot (23/11/2026)

**Priorização de produto:** uma única experiência, **sinal após candle 1h confirmado → entrada PAPER → monitoramento intra-hora → stop/alvos/parciais → histórico no painel**, sem estratégias novas, ordens reais ou custo. O bloqueio reconhecido em D493 era a falta de supervisão contínua de futuras posições AUTO2 depois da lease horária. D453/D449 já possuem, no mesmo operador, roteamento de posições abertas com `enable_hypothetical_exit_fills=True` e fallback held-only na falha da pesquisa N50. Substituído o antigo timer independente `cia-d493-paper-hourly.timer` por **um único motor D453**, evitando dois escritores simultâneos no mesmo journal. O código é fixado no SHA **9399e9096306e34386205eeba38757d66bdda157**, perfil owner `strategy.json` validado, capital fictício 1 USDT por posição e alavancagem inicial 50x, perfil experimental Bybit público, sem real money, sem alteração em J1. Lease WSS de **3590s**, `--max-cycles 1`, `Restart=always` com 8s entre processos para ler NOVA configuração no início da lease seguinte; se pesquisa degradar, fallback de posições existentes por ticker público. Fonte de preço e fills permanecem **não verificados na corretora**; não alegar cobertura de stop nativo ou monitor ininterrupto.

**Tela J5 de pesquisa D497** (código SHA **ef15287c70e0ad7f779ac9189ca5bfe7a659279f**) passou a mostrar status fresco D456 do operador, intenções com status/fill, posições de diário owner D446 com unidades iniciais, restantes e já saídas, e em bloco separado a posição BTC demonstrativa D482. Permanece no **localhost 127.0.0.1:8766**, sem acesso público/mobile habilitado; o antigo J5 8765 não foi alterado. O endpoint `/api/paper-operator` usa o leitor D456 de TTL para não declarar conexão quando o status estiver expirado, e /api/paper-demo é rotulado **entrada inventada**, não sinal J2. UI não apresenta rentabilidade real.

**Persistência após reinício:** três unidades PAPER internas versionadas em `deploy/vps/paper_research/` (commit **4663c4eadcd3bf84e74bd175f9e7bd779f3c7bad**) foram conferidas com `systemd-analyze verify`, instaladas em `/etc/systemd/system` com owner UID999, `NoNewPrivileges`, CPU/memória limitados, `ProtectSystem=strict` e permissões owner. Unidades `cia-paper-research-d498.service`, `cia-paper-config-d498.service` e `cia-paper-btc-demo-d498.service` foram **enabled + active** às **16:50 UTC**, zero restarts e `Result=success`. O timer J1 permaneceu **active** e J5 preexistente 8765 respondeu HTTP200. HTTP200 também verificado para `/`, `/api/profile`, `/api/paper-session`, `/api/paper-demo` e `/api/paper-operator` na interface privada. O diário BTC separado mostrou **0,004085902003 BTC inicial**, **0,00204295100150 BTC residual (50%)** e `orders_sent=false`, a partir de fills hipotéticos do D483. O operador PAPER reportou `observing_public_lease`, heartbeat válido e `real_orders_sent=false`; **nenhuma nova posição automática estava preenchida**. Os três serviços estão configurados para subir após reboot; **reboot real ainda não foi testado** (não reiniciar VPS inteira apenas para prova).

**Próximo aceite funcional obrigatório:** concluir coorte pública das **14h BRT (17:00 UTC)** com o novo operador D498, registrar frames/hipóteses e eventuais intenções/fills, conferir que toda posição criada recebe cotações/saídas depois da hora, sem assumir resultados quando não houver sinal. Caso não haja sinal, aguardar próxima coorte e acompanhar integridade do operador; não adulterar candles, não forçar sinais para alegar sucesso. Próxima entrega de produto: disponibilizar acesso móvel seguro com controle de acesso e interface de histórico detalhado, sujeito ao gate aplicável para publicação externa. Não reiniciar J1, não publicar painel sem autenticação, não mudar parâmetros financeiros automaticamente.


## D494 — regressão e verificação de continuidade após 13h BRT (23/11/2026, 16:17 UTC)

Auditoria independente e somente leitura no servidor confirmou o resultado D491 descrito em D492–D493: **50/50 velas horárias WS confirmadas no SQLite, 1.200 candles REST de histórico, 146.372 callbacks ticker aceitos, 0 hipóteses após BTC, 0 novas intenções, 0 fills, 0 novas posições, 0 ordens reais**. O AUTO2 mantém apenas `ZROUSDT LONG CANCELLED, filled_total_units=0` herdado da D487; AUTO4 não tem posição nem rota D491 e não há recibo PRE11 novo, pois não houve abertura. `d491-result.json` informa `bounded_run_completed`, `cycles_attempted=1`, `orders_sent=false`; stderr vazio. O `--paper-demo-ignore-book-depth` **não foi exercitado por candidato elegível** neste fechamento.

**Testes na VPS (owner POSIX, SHA pinado D491 `1dd9c8d7c971c29c3cadf605551366a94dfe7f54`): 22/22 PASS em 45,011 s**, módulos `test_j4_automatic_entry_materializer_d448`, `test_j2_j4_public_paper_cycle_d449`, `test_run_j4_persistent_public_demo_d482` e `test_demo_j2_j4_observed_paper_cycle_d448`. A primeira tentativa citou por engano o nome inexistente `test_j4_persistent_public_demo_d482`; a invocação correta passou integralmente. Ambos os workflows **Validate documentation and Python** e **PAPER mobile browser QA** estavam verdes nos commits `1dd9c8d7...` e `3305dd5d...` da PR #734.

**Às 16:17 UTC:** `cia-d492-btc-paper-residual-monitor.service` estava `active/running`, supervisor de **outro diário** (BTC demo D482) com 6 leases concluídos com saúde e um sétimo em andamento, 2.588 tickers aceitos, 0 falhas consecutivas, `orders_sent=false`; **não** supervisiona futuras posições do diário D491. `cia-d493-paper-hourly.timer` estava `active/waiting`, próxima janela **16:55 UTC**, ainda **sem execução da próxima sessão**. J1 timer e serviço SQLite continuaram ativos, UI owner 8766 ativa. D493 é timer transient (reinício após reboot não comprovado), e a cobertura contínua das saídas de eventuais posições futuras D493 permanece **pendente de implementação/validação**, sem autorização de ordens reais. A demo acelerada de BTCUSDT 30%/20%/50% usa preços de saída artificiais; nenhuma dessas saídas representa fill da Bybit nem resultado financeiro realizado.


## D492–D493 — resultado real da coleta das 13h BRT e continuidade PAPER (23/11/2026)

**Coleta das 13h BRT (16:00 UTC) D491** — sessão iniciada `15:55:32 UTC`, fechada `16:04:45 UTC` com `bounded_run_completed`, `cycles_attempted=1`, `primary_leases_completed=1`, `last_failure_class=null`, `orders_sent=false`, log stderr vazio. Diário J1/D491 confirmou **50/50 closes** com 1 ACK kline, zero descartes temporais; ticker pública **146.372 callbacks aceitos** e 1 ACK ticker, sem reconexões; warmup REST **1.200 candles**. A coorte foi completa, **0 hipóteses elegíveis após força relativa BTC**, **0 novas intenções PAPER** e **0 novas posições**. A única intenção no journal continua `ZROUSDT LONG CANCELLED, filled=0`, oriunda da hora anterior, não desta. **Conclusão: sem sinal elegível, NÃO foi bloqueada por liquidez neste fechamento**, logo não alegar posição executada. A mudança D491 `--paper-demo-ignore-book-depth` é uma **hipótese de fill apenas para PAPER**, habilitada na sessão e sem alterar ordens reais, spreads, veto financeiro, confirmação de candle ou lógica de geração de sinal.

**Posição BTC demonstrativa D482/D483 em outro diário:** relida com **0,004085902003 BTC inicial**, duas saídas hipotéticas **FILLED** pelo supervisor com ticker público (30%=0,00122577060090 BTC; 20%=0,00081718040060 BTC), **0,00204295100150 BTC (50%) residual**. Os fills são pressupostos PAPER associados a cotação pública posterior; não há execução na Bybit nem PnL efetivo demonstrado. Monitor anterior `cia-d483-paper-demo-monitor.service` finalizou normalmente `completed_finite_cycles` após **240/240 leases saudáveis**, não era monitor permanente. **Correção operacional autorizada, reversível, apenas PAPER:** `cia-d492-btc-paper-residual-monitor.service`, usuário owner UID999, SHA fixo `1492eb4a98843a4075ca69b9e0578f3b342abc4c`, iniciado com `--max-cycles 0 --simulate-explicit-demo-exit-fills`, `Restart=on-failure`, inicialmente **3 leases saudáveis, 1.296 tickers, 0 falhas**, ativo às `16:14:51 UTC`. Transient unit, reinício após reboot não garantido; não é proteção nativa de corretora.

**Retomada automática da pesquisa horária experimental PAPER:** timer transient de systemd `cia-d493-paper-hourly.timer` criado na VPS para `*-*-* *:55:00 UTC` (13:55 BRT próxima ocorrência, fechamento 14h BRT), **ativo e esperando às 16:14:51 UTC**. No disparo, cria diretório privado por hora, executa pesquisa D453/D491 (SHA `1dd9c8d7c971c29c3cadf605551366a94dfe7f54`) com REST causal, WebSocket de 50 candles 1h e ticker, perfil de pesquisa editável pelo usuário `strategy.json` (`margin_quote=1 USDT`, 50x, 50%+50% alvos brutos da margem, saída sem residual), persistindo novos sinais/intenções no **mesmo journal PAPER owner-only**; preenche hipoteticamente entradas elegíveis sem veto de profundidade, mas mantém spreads/custos/latência e pode produzir zero candidatos. Timer recorrente **não sobrevive necessariamente a reboot**; não equivale a release de produção. O serviço original J1 `cia-j1-n50-ws.timer`, J1 SQLite e a página loopback configuradora `cia-d488-owner-paper-profile.service` estavam ativos. **Limitação vigente:** o monitor D492 observa somente o BTC demo existente; posições abertas futuramente pelo D493 ainda precisam de supervisão intra-hora persistente específica, evitando dois escritores concorrentes durante lease horário. Não declarar essa cobertura como pronta até prová-la. Não modificar limites de risco financeiro nem enviar ordens reais.


## D491 — PAPER de demonstração sem veto de profundidade e ciclo completo (23/11/2026)

O Product Owner pediu explicitamente **não bloquear simulação por liquidez do melhor nível** e ver entrada, parciais e encerramento imediatamente. Implementado SHA `1dd9c8d7c971c29c3cadf605551366a94dfe7f54`: flag CLI `--paper-demo-ignore-book-depth` (default **false**) faz apenas `D448` assumir a quantidade inteira preenchida no melhor preço público num **FILL fictício**, ignorando exclusivamente tamanho do BBO; preserva post-ACK, carimbo/cotação fresca, evento causal, política de stop/alvos, custo/stop-buffer, spread, contrato, margem, risco e **nenhuma ordem real**. `D449` propaga a flag somente na abertura PAPER, não altera J1, não afeta preenchimento das saídas, contas ou execuções de exchange. **12 testes D448 PASS** em owner VPS, incluindo modo padrão veto e modo experimental fill + recibo de margem/alavancagem, além de veto de spread mantido. CI browser mobile PASS, CI geral pendente na última leitura. Isto **não é teste de liquidez nem desempenho de trading**.

A sessão finita `cia-d491-relaxed-fill-paper.service` (timer `cia-d491-relaxed-fill-paper.timer`) foi agendada para 15:55 UTC e observada **active/running** em 15:55:43 UTC, UID 999, código fixado no SHA, usando o perfil owner `strategy.json` (margem 1 USDT, 50x, alvo 1 100 bps = +50% bruto sobre margem, alvo 2 200 bps = +100%, duas saídas de 50% sobre posição inicial, runner 0%), pesquisa experimental ATR 1,5/volume 0,7, diário `paper_live` com ZRO anterior CANCELLED sem fill; J2 novo `j2_live_d491`, sem dupla sessão D490 (timer antigo interrompido). Verificar após 16:00 UTC: closes WS, candidatos BTC, intenções, FILLs hipotéticos, posições e monitor J4. **Não alegar posição real aberta pela sessão D491 até leitura de journal.**

**Demonstração imediata concluída em diretório isolado owner `/home/cia-probe/agent/d491-immediate-demo-20261123`**: D482 abriu uma posição **BTCUSDT LONG, referência pública Bybit post-ACK real 62.829,73 USDT**, margem fictícia 1 USDT, 50x, 168 frames ticker post-ACK, 166 após abertura, persisted AUTO4 + leitor J5, **sem sinal J2**. Para evitar espera de mercado, sequência de preços **INJETADA/ARTIFICIAL** exclusivamente na simulação disparou alvo 1 de 30% sobre inicial, alvo 2 de 20%, e stop do saldo residual de 50%. D391/D394/AUTO4 gravaram **3 ordens hipotéticas REDUCE_ONLY preenchidas**, total de saída `0.00079580160500 BTC`, saldo `0`, releitura J5 com uma posição encerrada, sem ordens/collateral de corretora. Evidência `open-report.json` e `accelerated-scenario-report.json`, no diretório privado. Não representar preço de saída como preço real, resultado/PNL como real nem confundir este plano antigo 30/20/50 com o **novo plano 50/50/0** do D491. A fixture D482 **não** carrega recibo PRE11 de margem na AUTO4 (`requested_margin_quote=None`); política de 50x/1 USDT é apenas configuração, não receipt contábil. Este ciclo comprova encadeamento **em demo acelerada**, não negociação automática financeira.


## D488–D490 — perfil editável, primeiro sinal PAPER e continuidade (23/11/2026)

**Decisão:** o usuário configura indicadores e plano financeiro PAPER em tela, sem hardcode de parâmetros de produto. D487/D488 serviu em loopback `127.0.0.1:8766` no usuário privado `cia-probe` (sem acesso público), testado via GET HTML/JS/config e POST same-origin com revisão/validação do JSON D453. Configurações alteráveis pelo navegador: EMA, ATR, lookback de extremos, volume, compressão/baseline, limiares experimentais/cooldown; alavancagem, margem, stop, alvos expressos na interface como retorno bruto sobre a margem, percentuais sobre posição inicial e runner. As opções escritas foram verificadas pelo parser D453 e são aplicadas **somente à próxima sessão**, sem hot-edit das posições. A tela apresenta pesquisa **REST real, mas histórica e não autorizadora**, e estados verificáveis das intenções/posições do diário PAPER; não inventa cruzamentos EMA 10/30/60 (ainda não integrados) nem dados além dos 24 candles REST disponíveis. O servidor J5 D423 original (8765) não foi substituído e não há publicação externa/mobile comprovada.

**Evidência operacional D487:** sessão pública finita (SHA `968e39a4d3ca12232c1d8d4fa3f9773bf03e531e`, UID999) completou 50 closes WS e **137.638 callbacks ticker aceitos**, com histórico REST 1.200 candles, **3 hipóteses após força relativa BTC** e **1 intenção AUTO2 `ZROUSDT` LONG BUY, 196,9 unidades**, inicialmente `PENDING`, **0 FILLs / 0 posições**, 0 ordens reais. `finite_public_paper_research_closed` e 1 lease concluído, sem erro de conexão registrado. Cotação REST pública posteriormente observada: ask size 469,5 ZRO; 25% do melhor nível = 117,375, inferior à quantidade pendente 196,9, **compatível com veto de liquidez**, mas a razão específica não foi capturada por evento, portanto não atribuir causa definitiva. Nenhum fill forçado.

**Correção D489 (SHA `e5de6e8ed26a2ad7d3310de84560d9f9a55bc2e4`)**: entrada PAPER pendente além de `max_fill_wait_ms` passa a `CANCELLED` com evento AUTO2 idempotente e sem preço/fill, inclusive recuperação em novo processo. Não fica PENDING eternamente, não vira posição fictícia e não bloqueia recuperação. **15 testes focados PASS** em owner VPS. A intenção real de pesquisa D487 expirada foi reconciliada com o mesmo código: `PENDING (0 FILL) → CANCELLED (1 evento CANCELLED, 0 FILL, 0 posições)`. Não houve migração, ordem externa ou alteração em J1.

**Perfil da próxima pesquisa D490 (apenas PAPER):** margem por nova entrada **1 USDT**, alavancagem inicial **50x**, alvos brutos sobre margem **50% e 100%** equivalentes aos movimentos de preço configurados `100bps` e `200bps`, duas saídas sobre posição inicial **50% + 50%**, runner **0%**, stop bruto na política **50bps**, filtros de spread/participação/taxas/slippage e limites J3 intactos. Configuração atual da estratégia de pesquisa experimental foi preservada; objetivo técnico é obter um full fill hipotético elegível com notional menor, **não comprovar lucratividade**. Serviço não permanente programado pelo systemd transient timer `cia-d490-configured-paper.timer` para **15:55 UTC / 12:55 BRT** observar fechamento das **16:00 UTC / 13:00 BRT**, lendo arquivo owner salvo ao iniciar, com duração limitada e diretório J2 isolado, reutilizando diário PAPER com CANCELLED auditado. Timer J1 e monitor D483 permaneceram ativos na última consulta. Próxima ação: conferir sessão e dados J5 D488, quantidades, veto/abstenção, eventual fill e posições; não elevar participação real nem ativar ordens/produção.


## D487 — configuração PAPER pelo usuário, sem estratégia hardcoded (23/11/2026)

Decisão do Product Owner: períodos de indicadores, entradas e metas de saída são **parâmetros editáveis**, não decisões definitivas do ChatGPT. Preferir ciclos de produto completos (sinal → intenção PAPER → posição → parciais → encerramento), não mais ajustes de limiar sem resultado operacional. Modo de entrada continua **exclusivamente por vela de 1h confirmada**, com monitor de saída intra-hora. Na versão D487, **editor local e privado**, na porta loopback 8766, alterável por interface responsiva em português: EMA/ATR/extremos/volume/compressão/cooldown e perfil experimental explícito; margem/alavancagem para novas posições; stop, alvos e duas tranches, expressos na interface em retorno bruto sobre margem e convertidos em distância de preço de acordo com a alavancagem. Permite somar 100% em parciais e runner=0, ou reter parcela residual sem vencimento.

API D487 aceita alterações apenas com ação local explícita, POST same-origin e validação da política owner D453, diretório 0700, arquivo 0600, revisão SHA com bloqueio de conflito e troca atômica. Nenhuma operação de corretora, migração, execução de trading ou hot-edit de posição; perfil salvo é lido por **sessões PAPER futuras**. Tela inclui preview com pesquisa pública **REST já congelada** 50x24, usando o mesmo avaliador existente e filtro BTC, sem confundir pesquisa histórica com novo sinal WS/ordem. **Limite declarado:** EMA acima do histórico carregado (por exemplo 30/60 com apenas 24h) deve abster em vez de inventar candles. Cruzamento simultâneo de EMA 10/30/60 não é regra ativa ainda; sua integração deve usar histórico suficiente e o motor J2 existente, não outro gerador paralelo. O J5 instalado D423 permanece intacto (read-only, porta 8765); D487 é prévia separada, sem publicação pública. Não alegar utilização no app até serviço D487 efetivamente iniciado, testado e acessível.


## D485 — pesquisa de sinais horários mais permissiva exclusivamente em PAPER (23/11/2026)

Decisão autorizada pelo Product Owner: **testar mais sinais sem esperar filtro raro**, mas **somente para PAPER**. O padrão `CompressionBreakoutConfig` permanece rigoroso (`ATR_ratio <= 1`, `volume_ratio >= 1`) quando `experimental_paper_relaxation` está ausente/`false`. Com **opt-in booleano verdadeiro** no arquivo privado D453, as faixas de pesquisa experimentais passam a aceitar `ATR_ratio <= 2` e `volume_ratio >= 0.5`. O exemplo D485 e a sessão VPS usam **1.5 e 0.7**, respectivamente. Razão ATR >1 **não é compressão comprovada**: a identificação é `experimental_paper_relaxed_breakout`. O sinal experimental não comprova expectativa de lucro.

**Invariantes mantidos**: entrada somente após vela Bybit **1h confirmada**, histórico causal/24h, rompimento e EMA2, força relativa direcional BTC, conjunto N50, identidade e validade do contrato, spread e BBO, custo líquido, idade do sinal, slippage e latência, margem/alavancagem e controles J3/J4. Nenhuma descoberta nova intra-hora; saídas PAPER acompanhadas intra-hora. Limites de risco e política de saída iguais ao padrão, sem ordem real, sem gate de liberação e sem relaxar filtro de conta. Não gerar sinal, fill ou candle falso para aumentar estatísticas.

**Evidências**: leitura de histórico REST Bybit real D480 (50x24) gerou 7 rompimentos e 5 após BTC; 2 hipóteses no perfil padrão e 5 no experimental. A leitura REST real mais recente D485 (`window_end_ms=1795438800000`, 50x24) gerou **14** hipóteses originais, **15** experimentais; **10** em cada caso após o critério BTC. Ambas são pesquisas **REST-only**, não comprovam o fechamento pelo WS, entrada PAPER ou fill na corretora. D485 foi fixada em SHA `ad889569abf42ae7085ab89b38e25f43909ae3e9`, `policy-relaxed.json` privado owner 0600 validado com risco, alavancagem e saídas idênticos ao original. **20 testes focados PASS** como `cia-probe` na VPS; CI do SHA ainda em andamento na criação da nota.

**Execução autorizada e iniciada**: `cia-d485-hourly-relaxed-paper.service` owner UID 999 com coorte WS pública, warmup REST causal, sessão única com orçamento finito **3038s** iniciada `2026-11-23T13:11:22Z`, para observar fechamento 11h de Brasília (~14:00 UTC), gravando resultados sanitizados em diretório privado isolado. A execução D483 PAPER-DEMO e timer J1 permaneceram ativos, **sem interferência entre diários**. Não classificar o serviço como operação residente permanente. Ao concluir: verificar 50 closes, ticks, candidatos depois do BTC, veto financeiro, intents, posições, saídas, e 0 ordens reais. Nenhuma oportunidade válida também é resultado legítimo. O histórico REST das 10h não deve ser reclassificado como evento WS confirmado.


## D484 — primeira posição PAPER-DEMO persistente com preço público REAL, monitor J4 e J5 (23/11/2026)

Resultado comprovado na VPS em ambiente privado owner-only `cia-probe`, fora da J1 e separado do J2/D480, SHA `556e5e890052d8a44a5ec497d039d2704f90361d` (D482): `scripts/run_j4_persistent_public_demo_d482.py` validou contrato público BTCUSDT e ticker após ACK, recebeu **181 frames ticker**, **179 atualizações após a abertura**, `lease_completed`, `market_failure_category=null`, abriu **uma posição fictícia LONG persistida**; mark de referência **61186 USDT**, stop 60880,07, alvos 62409,72 e 63021,58 USDT, margem experimental 5 USDT, alavancagem **configurada** 50x, notional aproximado 250 USDT. São preços públicos de referência; a **entrada e seu fill são inventados de forma explícita (fixture)**, não sinais J2 nem ordens da Bybit. O journal owner `paper-positions.sqlite` guardou **0,004085902003 BTC** e o manifesto D425 foi relido pelo monitor e pelo leitor J5/D446 com exatamente **1 posição**, `orders_sent=false`. Um primeiro ciclo D444 separado processou **120 cotações** com resultado saudável. Testes D482 no owner: **3 PASS**; QA mobile/Python/docs do SHA D482 ficaram verdes.

**Limite financeiro real descoberto:** o caminho D426 de fixture usado nesta primeira demonstração **não persiste recibo AUTO2 de alavancagem/margem** no balanço AUTO4: `leverage_at_intent=None`, `requested_margin_quote=None`. A exposição configurada 50x/5 USDT foi verificada na política e no relatório do lançamento, **não** como margem real de posição nem como metadado de abertura persistido. Não apresentar a demonstração como contabilidade de margem final. Corrigir isso antes de homologar J3/J4 definitivo.

D483 (SHA `1492eb4a98843a4075ca69b9e0578f3b342abc4c`) integrou opt-in **somente para manifesto fixture D482** de simulação de saídas após reserva, usando D391/D394; fallback padrão mantém somente reserva. Testes owner **4 PASS**, mais **28 PASS** regressões D445/D444/D425. O monitor transitório `cia-d483-paper-demo-monitor.service` foi iniciado no UID999 e estava **active/running**, PID **3347714** na última verificação, com `J1=active`; o monitor anterior D482 foi interrompido antes do início deste (sem disputa de lock). Monitor planejado para **240 leases de 45s**, com cota de CPU/memória e limite de tempo, **não é serviço permanente** nem garantia de supervisão/stop por dias: a posição continua gravada após parada, mas sua proteção local não. Nenhum gatilho real de saída havia sido alcançado na observação; **0 intents de saída, 0 fills de saída**, sem ordens reais, stop nativo ou execução de corretora. Monitorar estado terminal, interrupções, reservas e fills hipotéticos com causalidade. J5 instalado em localhost estava respondendo mas **não está provado que esteja apontado para esta pasta demo**; leitura pelo módulo D446 sim. Próxima entrega: sincronizar UI do J5 com a posição demonstrativa sem trocar indiscriminadamente o servidor existente; reforçar recibo de abertura e gestão integral, sem alterar motor horário J2 ou instalar release produtivo.


## D483 — preenchimento de saídas hipotéticas na demonstração (23/11/2026)

Correção integrada J4: D445/D444 aceitam parâmetro **opt-in** `simulate_explicit_demo_exit_fills`, exposto pelo CLI `--simulate-explicit-demo-exit-fills`, apenas quando o manifesto de uma posição existente é exatamente a fixture D482/D426. O caminho padrão permanece **sem fills criados pelo monitor**. Com o opt-in, reusa o `D425.load_private_paper_routes(enable_hypothetical_exit_fills=True)`, que aplica D391/D394 à reserva reduce-only já existente com **cotação posterior à intenção**, latência, spread, volume do melhor nível e idempotência. Não cria sinal, nova posição, execução de corretora, stop nativo nem preço fictício; o fill hipotético é registro de simulação com condições explícitas e pode não ocorrer. O processo que já rodava com SHA D482 mantém comportamento antigo até reimplantação explícita e sem concorrência de locks. Nenhum release de produção nem ordens reais.


## D482 — demonstração PAPER durável com preço público real (23/11/2026)

O Product Owner autorizou **explicitamente testar a gestão abrindo uma operação fictícia sem esperar o sinal horário**; a estratégia de entradas reais/PAPER não deve ser relaxada silenciosamente. `scripts/run_j4_persistent_public_demo_d482.py` abre, com opt-ins específicos, **uma** posição LONG/SHORT `BTCUSDT` etiquetada `EXPLICIT_PAPER_DEMO_NOT_J2_SIGNAL`: valida contrato público REST, recebe apenas cotação ticker Bybit após ACK WSS, aplica J3 custos e buffer mínimo de margem, ancora um **FILL totalmente fabricado** via AUTO4 D426, persiste o diário e manifesto owner-only 0600, valida restauração D425 e leitura J5 D446. **Nenhum sinal quantitativo aprovado, conta, ordem, dinheiro, fill de corretora, stop nativo ou prazo fixo de permanência.** Diretório deve estar vazio 0700 e owner não-root. Não desabilitar risco financeiro para forçar demonstração; caso mercado não ofereça cotação elegível, registrar abstenção. Seguir demonstrando monitoração intra-hora com o mesmo D444/D445 e saída reduzida PAPER; tudo isolado da J1 e do operador de pesquisa D453. A prova com dados públicos reais e a monitoração devem ser documentadas após executar este SHA, nunca inferidas do teste offline.


## D481 — escopo fechado de operação PAPER horária + gestão intra-hora (decisão do Product Owner em 23/11/2026)

**Entradas:** identificar e classificar novas oportunidades exclusivamente após o fechamento confirmado de cada vela de **1h** da Bybit para o universo elegível dinâmico N50, usando contexto BTC, estratégia e risco. A avaliação pode consumir ticks subsequentes para verificar preço, spread, profundidade, custo, margem e registrar uma entrada PAPER elegível, mas **não recalcula nem descobre novas hipóteses intra-hora**. A análise horária deve ter um resultado visível no aplicativo: candidatos/entradas elegíveis ou **nenhuma oportunidade** com estado e critérios de abstenção; não transformar ausência de sinal em falha nem forçar operações.

**Saídas:** para posições PAPER existentes, escutar **continuamente cotações públicas por WebSocket dentro da hora**, independentemente de elas continuarem no ranking N50, e avaliar stop-loss, take-profit, múltiplas realizações parciais, trailing e runner residual, inclusive entre os fechamentos de 1h. Um gatilho local não equivale a fill ou proteção nativa Bybit: exigir cotação posterior, latência e condições simuladas de BBO, manter idempotência, posição e custos. Enquanto o serviço estiver parado/degradado, não alegar cobertura de stop.

**Prioridade de entrega:** concluir um único caminho J2 → J3 → J4 → J5 com candles reais, entradas após a hora, ordens/fills **hipotéticos** e acompanhamento intrahora no aplicativo. **Proibido expandir agora** o escopo para rastreador de novas oportunidades em 1m/5m/15m, trades, livro profundo, ML ou novo motor alternativo. Não reabrir J1 nem trocar Bybit. A meta final continua automação de entradas e saídas após gates, sem ordens reais nem publicação permanente não autorizada.

## D481 — prova real D480 da coorte das 09h BRT e próximo aceite funcional (23/11/2026)

A execução pública finita `cia-d480-paper-20261123T1139Z.service`, usuário `cia-probe`, SHA fixado `0a53606d7159767f35b9195da139a4187d88563d`, terminou `Result=success`, `ExitMainStatus=0`, `bounded_run_completed` e **1 lease primário concluído** sem fallback nem falha sanitizada. Relatório privado D459: `finite_public_paper_research_closed`, `ws_budget_ended_research_only`, `lease_completed`, **50 callbacks fechados confirmados de 50 símbolos**, **229.707 callbacks ticker pós-ACK**, **0 hipóteses de força relativa ao BTC**, **0 intenções de abertura e 0 posições**, **real_orders_sent=false**. Diário J2 continha 50 candles fechados; arquivo de erros da execução tinha 0 bytes. J1 timer permaneceu ativo e J5 localhost retornou HTTP 200; **esse J5 instalado não é prova de que o resultado D480 apareça nele**.

Conclusão: integração de dados reais, processamento da coorte e conclusão dos dois WS passaram na D480; a inexistência de entrada neste horário foi **abstenção legítima**, não falha do callback. **Ainda não está demonstrado no feed público o ciclo candidato → intenção PAPER → fill hipotético → stop/parcial/trailing → persistência e visibilidade no Console**. Não afrouxar filtros ou fabricar sinais para produzir uma posição. Prosseguir no mesmo trabalho integrado sem descoberta intra-hora nova, sem daemon PAPER permanente e sem ordens reais. Requer resultado horário visível, separando sem sinal de erro; manter monitoramento de posições existentes intrahora.


## D479 — correção de integração PAPER após dados reais D476 (23/11/2026)

D476 concluiu cinco coortes com **2.468.755** callbacks ticker públicos, closes **50+50+0+0+0**, seis hipóteses relativas ao BTC no ciclo 2, mas zero intenções e posições. Ciclos 1/2: `paper_cycle_callback_failed` sem causa interna preservada; ciclos 3/5: `frame_budget_exhausted`; ciclo 4: `ws_journal_gap_limit`. Não atribuir a falha antiga à Bybit ou ao motor de risco sem a exceção exata.

D479 resolve duas incompatibilidades da integração: **(a)** D385 tolera até 30s de atraso/5s de skew futuro de envelopes para transporte, enquanto D452 só admite quote não futura com idade <=3s para pesquisa PAPER. D450 agora rejeita **somente essa cotação para ações PAPER** e mantém a sessão WSS, sem criar sinais, fills ou marcas artificiais; a saída interna registra `paper_quote_clock_abstentions`. **(b)** D450 utiliza `allow_declared_gaps=True` no journal J2 existente: horas não observadas entre leases ficam marcadas como lacunas transacionais limitadas a 168 horas, **nunca preenchidas por candles fictícios**, e a leitura causal J2 continua exigindo série válida antes de novas entradas. D478 já corrigiu o teto de 50k frames kline.

Falhas desconhecidas continuam **fail-closed**, mas agora recebem classificação segura por estágio: `paper_risk_callback_failed` ou `paper_execution_callback_failed`; D453 e J5 leem apenas esses rótulos fixos. Regressões cobrem uma cotação transportada mas temporalmente inelegível, skew futuro, falhas de estágio e ativação do marcador de lacunas. **Implementação em branch não é prova de uma entrada PAPER pública**: exigir CI do SHA exato e nova prova pública FINITA antes de aceitar saúde, sem forçar sinal ou alterar regras financeiras. J1, serviço J5 instalado e negociações reais intocados; custo adicional zero.


## D478 — resultado real D476 e limite de frames J2 ajustado (23/11/2026)

Na VPS `cia-d476-paper-20261122T211706Z.service` terminou **5/5 ciclos** (`D476_FIVE_CYCLES_FINISHED`, serviço inativo, saída 0) sob código fixado `ed2914aeef5430f496cba8513ae545f467595ad4`. Os closes reais confirmados por callback foram **[50, 50, 0, 0, 0]** e as cotações ticker públicas **[295328, 436380, 593925, 560061, 583061]**, total **2.468.755**. Todas as cinco tentativas terminaram `finite_public_paper_research_degraded`, com **0 intenções, 0 PENDING, 0 posições PAPER, nenhuma ordem real**. Primeiro ciclo: `ticker_failure_category=paper_cycle_callback_failed`, 0 hipóteses relativas ao BTC; segundo: mesma falha, mas **6 hipóteses relativas ao BTC**, ainda sem abertura. A causa interna do callback não consta no diagnóstico sanitizado, portanto não foi atribuída à Bybit ou ao risco sem prova. Terceiro e quinto: `kline_failure_category=frame_budget_exhausted`; quarto: `ws_journal_gap_limit`, sem fabricar candles faltantes. **Saída 0 do processo não significa operação PAPER saudável.**

Incremento D478 **apenas no código desta branch**: orçamento `WSRunBudget.max_frames` kline deixa de ser 50.000 fixos e passa a `min(MAX_FRAMES, max(50_000, lease_seconds * 64))`, respeitando hard cap de **200.000** existente no supervisor. Regressões de 1.500s/3.580s adicionadas. Isso remove a limitação conhecida do launcher, **não** resolve nem explica o callback do PAPER e o gap de journal, e **não** foi implantado na VPS. CI/HEAD novo devem ser verificados antes de qualquer nova captura. Próxima frente funcional única: identificar etapa exata da falha de callback usando categorias seguras, restaurar avanço após lacunas explicitamente registradas sem dados fictícios e somente então demonstrar entrada PAPER elegível, fill hipotético, parcial e Console J5. J1 D360 continua aceita, serviço N50 intocado; nenhum daemon PAPER permanente, nenhuma ordem, custo adicional R$0.


## D446 — posições AUTO4 salvas aparecem diretamente no console localhost (20/11/2026)

Implementado leitor read-only de todas as posições explicitamente roteadas no manifesto privado D425, usando `inspect_paper_positions` e o formato D407 já aceito pelo navegador. O servidor local J5 requer opt-in independente `--allow-owner-paper-positions-loopback --owner-paper-positions-directory` e só atende em 127.0.0.1. A UI deixa de exigir importação de JSON quando este opt-in está ativo; atualiza a cada 15s, identifica origem local e remove snapshot antigo se a leitura falhar, sem adulterar cenários locais. Sem novas posições, fills ou ordens; nenhuma escrita no journal, J1 ou produção. Proteção da corretora não é inferida. Testes exercitam owner 0700/0600, duas posições no mesmo SQLite, conteúdo de resposta no loopback e bloqueio de Host e métodos de escrita.


## D445 — múltiplas posições PAPER sem depender do N50 (20/11/2026)

Implementado código J4 capaz de acompanhar todos os contratos de posições existentes no arquivo AUTO4 (limite 50) numa mesma assinatura WS, inclusive aqueles fora do ranking corrente. A lista vem do manifesto privado D425 em cada ciclo; a elegibilidade de *monitorar posição já aberta* independe da classificação de oportunidades da J2. REST usa paginação limitada para verificar o instrumento, não per-symbol GET; D443 foi generalizada com compatibilidade do piloto BTC, e D444 chama a nova rotina multicontrato. Testes cobrem BTC e ETH simultâneos no mesmo SQLite com parcial, stop protetivo, nenhuma redução artificial por ticker, replay idempotente e caminho sem opt-ins. **Não implica nova posição, sinais autorizados nem cobertura comprovada.** Sem merge/deploy/VPS, sem J1 ou ordens reais. Próximo marco de desenvolvimento: seleção N50 dinâmica como fonte de *novas* oportunidades e J3 prospectivo/OOS com custos reais de pesquisa; worker de posições já não depende desse ranking.


## D444 — desenvolvimento de worker PAPER em ciclo contínuo (20/11/2026)

O código passou de sessões J4 finitas isoladas para um **worker de ciclo contínuo** com D443, reutilizando D425/D390/D391/AUTO4 e a posição PAPER persistida. Possui reconexão/backoff, orçamento por lease, limite de degradação, lock do worker e estado owner-only para interface futura, com CLI opt-in. A cada novo ciclo preserva journal/ordens PAPER; só declara último lease saudável quando há cotação pós-ACK válida. Limites: ainda BTCUSDT, não há serviço implantado, a operação real não foi demonstrada, e não há cobertura ininterrupta/ordem real. Nenhum diagnóstico ou mudança na J1. Próximo marco de produto: conectar worker às rotas de todas as posições existentes e seleção N50 dinâmica; depois interface J5 com estado terminal/stale e sinal J2/J3 validado. Documento `docs/J4_CONTINUOUS_PAPER_MONITOR_D444.md`.


## D443 — J4 PAPER persistido, cotação pública BTC, sem dependência da J1 (19/11/2026 UTC)

Entrega codificada na mesma branch/revisão draft de J2/J3/J4: D443 carrega rotas PAPER existentes via D425 e mantém o lock de exclusividade, valida BTCUSDT em REST D441 e usa D390/D385/D386 para alimentar apenas o D391/D389/AUTO4. Diferentemente da demonstração D442 que descarta a posição fictícia, D443 preserva o **arquivo de posição PAPER** e a reserva REDUCE_ONLY ao fim de uma sessão FINITA. Os testes verificam (em SQLite de teste) parcial, stop-first, ausência de fill por ticker e não duplicação no reinício. Sem diagnóstico/alteração da J1, ranking N50, fill real, lucro, proteção de stop nativo ou daemon 24x7. Os gates de CI para o HEAD final e uma futura captura pública real ainda precisam ser concluídos; PR permanece draft. CLI com cinco opt-ins em scripts/run_j4_held_btc_paper_d443_once.py. Prioridade seguinte: liveness/reconexão 24x7 J6, N50 dinâmico/posições fora do ranking, sinais J2 validados OOS e J3 custos/risco realista, sem autorizar ordens.


## J2→J3→J4 D442 — triagem de custos e margem no fluxo PAPER (19/11/2026)

Integração de **um único contrato de pesquisa** BTCUSDT, desacoplada da J1 e restrita a uma sessão pública finita: D441 REST para metadados atuais → D385/D386 ticker ACK/snapshot/delta → J3/PRE2 custos explícitos + veto de stop hipotético que já exauriria a margem → D426/D391/D389/AUTO4 para abertura declaradamente fictícia e reserva de saída automática sem FILL inferido. Sem nova estratégia, ranking N50, orders, testnet, mudanças VPS ou aceitação de retorno. CI/verificação e prova pública ainda são gates separados. Documento: `docs/J2_J3_J4_BTC_SHADOW_D442.md`.


## J2 — piloto Bybit isolado D441 (19/11/2026)

J1 D360 mantém o aceite de pesquisa. Corrigida a dependência indevida D438/D439 que levava piloto público J2 a revalidar a J1. Novo piloto é single-BTCUSDT com um REST público de metadados e uma sessão WSS finita; isolado de estado, bancos e timers J1. A CI e captura pública genuína são gates separados. Sem ordens e sem produção. Referência: `docs/OPERATIONAL_STATE.md`.

## D436 — pesquisa J2→J5 supervisionada integrada, somente offline verificado (18/11/2026 UTC)

Na branch `codex/issue-677-prospective-research-feed`, a pesquisa de closes públicos Bybit confirmados foi conectada ao supervisor WS injetável existente, D434/D435 e projeção owner-only 0700/0600 no J5. A demonstração `python -m scripts.demo_j2_prospective_bybit_research_d436` executa agora um **socket FAKE sem rede**, com ACK, frame aberto, close confirmado, journal, hipótese LONG/SHORT/sem hipótese, projeção terminal explícita e retransmissão sem duplicação. Browser J5 usa módulo `prospective-research.js` com validação estrita v2, polling somente loopback, revogação em HTTP 503, resposta atrasada e sessão encerrada. Testes backend, Node e navegador passaram na **PR #733**, merge `4ca5f3db8417771154e28341e1636405a148d782`, com HEAD revisado `7c41d285ceb14ba6c7c0d8945e0d39a0320665be` e CI de PR Linux/Python/docs, Windows/offline e Chrome/mobile **SUCCESS**. A CI após o merge é evidência independente. Não alegar observação pública real, 24×7, entrada PAPER, PnL, stop nativo, ordem, credencial ou liberação do RiskGate. Nenhum serviço J1 owner/VPS foi alterado. Custo R$0.


## J2 #677 / D436 — replay determinístico integrado localmente (18/11/2026)

A branch `codex/issue-677-prospective-research-feed` compõe close confirmado → SQLite isolado → D434 → D435. `python -m scripts.demo_j2_prospective_bybit_research_d436` gera hipótese LONG pública não autorizada com digest auditável e flags de ordem/RiskGate/AUTO2/AUTO4 falsas. É replay descartável; não é observação Bybit real, Console J5 atualizado, serviço 24×7, PAPER ou release. O próximo incremento é acoplar o consumidor ao receptor WebSocket supervisionado opt-in e publicar a projeção J5; J1/VPS, segredos e ordens seguem intocados.

## D435 — pesquisa causal sobre candles observados (ainda sem autorização de sinais)

A D435 avalia compressão, rompimento, ATR e volume da série D434 confirmada usando Decimal. O resultado é somente uma hipótese no **último candle fechado** (`observed_hypothesis_not_authorized`) ou abstenção (`observed_no_hypothesis`), com digest de origem; jamais passa por RiskGate/AUTO2, não opera ou modela lucro. A revisão corrigiu propagação da EMA ao motor J2 e preservou reconciliação com a D434 existente. Testes LONG/SHORT/no-signal, cooldown, clocks e paridade com referência sintética. **Integrada na main pela PR #732, SHA caf9fcfc688434b0b2f47d0ae1fc67b933f48503**, após CI Linux/Python/docs, Windows/offline e Chrome/mobile **SUCCESS** no HEAD revisado `66aa214d65d64e9929b46624ce676ab10c634d91`. Não equivale a feed público real contínuo, aprovação de sinais ou resultado financeiro validado.


## D434 — candles confirmados disponíveis para pesquisa J2 não autorizante

O journal Bybit de closes confirmados agora tem uma fronteira tipada para pesquisa J2. É replay read-only, separado da J1 owner, com qualidade pública não autenticada e sem sinal/ordem. Esta entrega não é operador prospectivo completo nem valida dados live.

## D433 — fills PAPER automáticos sob hipótese explícita

O caminho intrahorário D391 pode agora aplicar D394 de forma opt-in sobre intenções AUTO4 pendentes. Não representa fill Bybit: requer cotação causal posterior, latência configurada, BBO válido e liquidez limitada. O comportamento padrão continua abster-se; UNKNOWN e duplicatas permanecem bloqueados.

## D432 — projeção automática local do ciclo PAPER (18/11/2026)

O Console loopback passa a consultar `/api/integrated-paper-cycle` quando configurado no modo local já restrito. Se consulta posterior falhar, limpa a projeção antiga e exibe indisponibilidade; não afirma atualização atual. O produtor `python -m scripts.publish_integrated_paper_cycle_d432 --directory DIRETORIO_0700` gera atomicamente a projeção owner-only 0600 a partir da prova J2/AUTO2/AUTO4/runner e também exige a prova intrahorária Bybit-shaped D392. Não abre socket, não cria ordens, não substitui o feed prospectivo ou serviço PAPER; ausência/arquivo inseguro resulta em 503, nunca em estado atual inventado.

## D431 — visualização local do ciclo PAPER integrado (18/11/2026)

O Console PAPER local agora aceita, pelo seletor JSON já existente, o relatório estrito de `python -m scripts.demo_full_offline_paper_lifecycle`. A visualização resume a sequência causal J2/RiskGate → intenção AUTO2 → FILL fictício explícito → AUTO4 → três parciais → runner → reinício/auditoria e o bloqueio de proteção simulada. O navegador valida flags negativas (`orders_sent=false`, sem mercado real, sem PnL financeiro validado, sem autorização live) e não faz rede adicional. Esta é evidência reprodutível offline; não é serviço PAPER contínuo, feed real, proteção nativa, conta ou homologação J6.

## J0 — Fundação
Concluída; issue #1 e PRs #10/#11 integradas. Requisitos, arquitetura, autonomia, jornadas e decisões versionados.

## J1 — Dados (épica #2 concluída para pesquisa em D360; refinamentos operacionais separados)
| Unidade | Issue / PR | SHA integração | Evidência |
| --- | --- | --- | --- |
| WU1 contratos e adaptador Binance read-only | #9 / #12 | `c9bf70c3f8429b1474a9b68cc1aeb0a3cd209193` | testes offline |
| WU2 backfill SQLite e checkpoints | #13 / #14 | `f3567eb063f0b7cfeffe40169ba0b8e9fce1da96` | 42 testes offline |
| WU3 CLI offline e auditoria | #15 / #16 | `9631e4445678bc4c7067964b537da924b5b89a0b` | 58 testes |
| WU4 validação clock exchange | #17 / #18 | `8fc2f75460e93ef898ae14e3c48ef0348692c857` | 65 testes |
| WU5 Binance erro/restrição | #19 / #20/#21/#22 | `32c63d0beccdf4734cf06d0f37d04f9ae833fc1f` | live HTTP451, run 40197499250 |
| WU6 Kraken instrumentos | #23 / #24 | `76490ac8790138642f34de710c5f2e4bb2cf3d09` | GET200, 231 instrumentos, run 40198042787 |
| WU7 Kraken ticker/candles BTC | #25 / #26/#27 | `1c982eed74516ac70407c49ff5d2c98c2f88ee5b` | 3 GET200, run 40198745112, 99 testes |

**WU8 #28 concluída:** PR #29 integrada SHA `7e9b73bf3b5b19f5a56288326784d2280121c9d9`. Run `40199111677` SUCCESS, 1 GET HTTP200: 231 instrumentos, `category=xStocks` em PF_AAPLXUSD mas `tradfi=false` (mesmo valor que BTC/ETH), categorias DeFi/Meme/Equities/Forex etc; 102 testes offline verdes. Não existe filtro crypto-only automático aprovado ainda.

**WU9 #30 concluída:** PR #31 merged SHA `82236f2ee5345277fb3ffc92391594fb9d01fa3f`; CI pós-merge run 40199470161 SUCCESS com **115 testes Python offline** e 10 docs. Seletor conservador Kraken exige registro positivo e versionado de ativos cripto, exclui tokenizados e só então ranqueia volumeQuote USD até 50. Nenhum Top50 real validado.

**WU10 #32 parcialmente entregue:** PR #33 merged SHA `6be53f170edb81656d43d8ebf6e25c4ecdaaa9ed`, run CI pós-merge `40200232080` SUCCESS com **135 testes offline** e **11 docs**. Infraestrutura de registro/versionamento SHA256 e proteção point-in-time pronta, mas **issue #32 permanece aberta** porque falta validar fontes e licenças de ativos reais; não existe lista real aprovada.

**WU11 #34 concluída:** PR #35 merged SHA `a93f967cc4c5127e492f2878b62ccc9ce5f76428`, CI pós-merge run `40200619598` SUCCESS (**149 testes offline + 11 docs**). Parser estrito de OHLC Kraken fechado, sem volume/base/quote canônico fabricado. A issue #34 foi encerrada.

**WU12 #36 aberta, diagnóstico parcialmente executado:** PR #37 integrada no SHA `b607e2f32c5df8144790e58471133fb4fb9559a0`; CI pós-merge run 40201054020 SUCCESS (**163 testes offline + 11 docs**). Primeiro owner-run [40201172859](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40201172859) em 25/10/2026 14:12:51 UTC: chart GET HTTP200 (~144ms), porém `invalid_chart_or_insufficient_data`; **somente 1 GET** realizado, sem ticker nem sumário financeiro. `unit_proof=false`. PR #38 integrada SHA `af0e431e5fba56e6fb5eb09c9c2e4e3418b93d1c` (CI pós-merge 40201436568 SUCCESS, 166 testes offline/11 docs). Segundo run [40201488833](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40201488833) identificou causa precisa: **27 candles, 26 fechados e 27 volumes como strings decimais** apesar da documentação int64. Não houve segundo GET ou prova de unidade. WU12 continua em investigação.

**WU13 #39 CONCLUÍDA:** PR #40 merged SHA `e9b3b52b252b9319790ea188633392d13178b38f`; run CI pós-merge `40201833937` SUCCESS (**169 testes offline, compileall, 11 docs**). `volume` Kraken documentado int64 mas observado como string decimal agora é lido como Decimal exato, sem unidade base/quote. Run live [40201868577](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40201868577) SUCCESS: **2 GET HTTP200**, 24 candles fechados, soma `volume` bruto `4122.747600000000`, ticker `vol24h=3928.2499` e `volumeQuote=314801204.5661`. `unit_proof=false`; **WU12 #36 permanece ABERTA** para comprovar unidades do dado e contrato. Nenhum `ClosedCandle` canônico, Top50 real, estratégia ou trading habilitado.

**WU14 #42 concluída:** PR #43 merged SHA `3f1e829467ada401e607ab6d857751f75ae2903d`, CI pós-merge [40202688033](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40202688033) SUCCESS (**185 testes offline, compileall, 11 docs**). Gate de exposição agregada por símbolo/tier, recusa 50x se teto de pesquisa for 10x; não altera parâmetro global nem opera ordens. Sem tabela real aprovada.

**WU15 #44 concluída:** PR #45 merged SHA `c1d2c714d30daefe76804d1ed8d1792b919f8fee`, CI pós-merge [40203238118](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40203238118) SUCCESS (**197 testes offline, compileall e 11 docs**). Frações de JSON Kraken são `Decimal` desde os bytes e qualquer float financeiro previamente arredondado é recusado, preservando ranking; sem mudar `unit_proof=false`.

**WU16 #46 concluída:** PR [#47](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/pull/47) merged SHA `6d5b37aba154b0fb6a950fbffa4ba3e18d01410e`; CI pós-merge [40203821568](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40203821568) SUCCESS (**213 testes offline, compileall e 11 docs**). Cliente Kraken estritamente GET-only, rede desligada por padrão, snapshot de instrumentos/tickers e staging de OHLC fechado; não há `ClosedCandle` canônico, trading, Top50 real ou deploy.

**WU17 #48 — documentação integrada:** PR #49 merged SHA `4d06ce7fee2ddb459fbf08a7efa98d6d2bff4997`, CI pós-merge [40204178129](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40204178129) SUCCESS (**213 testes offline e 12 documentos**). `docs/PROVIDER_RIGHTS.md` registra direitos Kraken e condições pré-release. **Issue #48 permanece ABERTA como gate externo**: nenhuma autorização comercial/redistribuição comprovada. Sem alteração de finalidade, gasto ou deploy.

**WU18 #50 concluída no escopo offline:** PR [#51](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/pull/51) merged SHA `6f147844a514f2b83b29084fb3bc5d4b2377355d`; CI pós-merge [40204649232](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40204649232) SUCCESS (**229 testes offline, compileall, 12 docs**). Parser sintético Bybit V5 linear distingue `volume` base e `turnover` USDT/USDC, mas **não houve GET, feed real, licença comercial, troca de fornecedor ou `ClosedCandle` canônico**. Issue #50 encerrada. J1 #2 ainda aberta.

**WU16 #46 concluída:** PR #47 integrada SHA `6d5b37aba154b0fb6a950fbffa4ba3e18d01410e`, CI 213 testes offline. Cliente Kraken público GET-only, opt-in, Decimal e OHLC em staging, sem ordens.

**WU17 #48 parcialmente entregue:** PR #49 de política de direitos integrada SHA `4d06ce7fee2ddb459fbf08a7efa98d6d2bff4997`, 12 documentos validados; autorização de distribuição ainda não obtida.

**WU18 #50 concluída em pesquisa offline:** PR #51 integrada SHA `6f147844a514f2b83b29084fb3bc5d4b2377355d`, CI pós-merge **229 testes offline, 12 docs**; parser Bybit linear com base volume e quote turnover documentados em USDT/USDC, sem rede ou licença de uso homologada.

**WU19 #52 integrada:** PR #53 merged SHA `f19ce8b854bd024e22ccaf6bc6b0d276b70efec2`, CI PR run #40205837293 SUCCESS (240 testes offline segundo revisão). Gate de finalidade em código sem direitos externos autenticados.

**WU20 #54 integrada:** PR #55 merged SHA `7c0642d2d2769a8d12f5651af3f7280fce06ed88`, CI #40209121605 SUCCESS (docs, syntax, unittest offline). Relatório estático conservador, sem Top50/candles canônicos live. **WU21 #56 integrada:** PR #58 merged SHA `c73817ddda007355696ed0649b43c6ca59da9fcf`, CI #40212786207 SUCCESS (docs, sintaxe, unittest offline). Validador e CLI de proveniência aprovam apenas forma/digest/tempo dos claims, jamais direitos ou feed real. Issue #56 encerrada. WU12 #36 segue aberta: a especificação Kraken Market Candles não define a unidade financeira de `volume`.

**WU22 #60 concluída no escopo offline:** PR #61 merged SHA `ee8c36d09a90192cbf5220c10ec28b876852508c` com CI #40214317197 SUCCESS (**279 testes offline, compileall, 12 docs**). Parser OKX SWAP com volume contrato/base/quote, confirmação de candle, direitos/proveniência sempre fail-closed. Não houve GET, licença de mercado, Top50 real, candle canônico, troca de venue, trade ou deploy.

**WU23 #63 — CONCLUÍDA NO ESCOPO DE MANIFESTO:** run #40215045758/job #121234257255 SUCCESS, log original 2026-10-25T17:08:57Z confirma manifesto Vike BTC (fills/positions) schema correto e CC BY 4.0 **declarada**. SHA256 `9329c928aba6fc710a981ee9f985a75006af61147ac887bd960a544a6812ce7a`. Nenhum Parquet/rights upstream/Top50 verificado; issue #63 fechada, direitos externos #48 abertos.

**J2/PRE1 #66 — concluída como pré-trabalho offline, sem iniciar J2 operacional:** PR #67 merged SHA `cf1c4cacffa4f5b46475a73dcc6bc9f5631b2e5d`, CI #40216432146 SUCCESS (315 testes offline, compileall e 12 documentos). EMA/ATR/extremos prévios/volume/retorno calculados com Decimal somente em candles sintéticos; saída não sinalizadora e temporalidade verificada. J1 #2 e J2 #3 seguem abertas, sem fonte live, estratégia validada ou execução.

**WU24 #69 — concluída no escopo OFFLINE:** PR #70 merged SHA `49458f5db870651035d77c2470fe62386cfab652`, CI PR #40217228473 SUCCESS (**338 testes offline, compileall, 12 docs**). Contratos de metadados perp e candles nativos Hyperliquid com volumes brutos sem unidades atestadas, recusa de candles sem trades, gates de direitos/impossibilidade de usar em produção e Top50 sempre fail-closed. Nenhum HTTP real ou mudança de fonte. CoinGecko/CoinPaprika Free não cobrem uso comercial a R$0; Vike #63 continua sem prova do run.

**WU25 #72 — RUN REAL FALHOU EM SCHEMA:** job #121243633007/run #40218132668 FAILURE: 1 POST informativo /info, metadata hash `00e4595b1ba9e0dc718ee0f2ad38e6719a488588a1b100056dd97e56bb77e2c7`, status `invalid_provider_schema`; nenhum candleSnapshot executado. Não há corpo bruto persistido para identificar campo incompatível. Nenhuma unidade, rights ou Top50 liberados; issue #72 aberta para diagnóstico offline.

**WU26 #75 — AUDITORIA CONCLUÍDA:** PR #76 merged SHA `9d20a34404146f3ee7a8290542cd46d519dfb7c7`, CI #40219481048 SUCCESS (**378 testes offline**, compileall, 12 docs), auditoria GitHub Actions read-only #40219481021 SUCCESS. IDs e logs originais das sondagens anteriores recuperados sem repetição de chamadas de mercado, permissões write ou novos gastos. Issue #75 fechada.

**WU27 #78 — CONCLUÍDA OFFLINE:** PR #79 merged SHA `da62b41f69596c756d04cc5188b755bfaa97f862`, CI #40221224643 SUCCESS (**387 testes offline, compileall, 12 docs**). Parser valida BTC alvo com rigidez e preserva instrumentos não-alvo como dados inertes; agora oferece categorias de falha sanitizadas. Issue #78 encerrada. Falha histórica #72 permanece sem causa específica comprovada, nenhum novo POST, direitos/licença, Top50 ou produção liberados.

**J4/PRE1 #81 — CONCLUÍDA apenas como matemática sintética:** PR #82 merged SHA `c4f6b94fd5a89724185b9a486818a6c8fa84adf0`, CI #40223997038 SUCCESS (**414 testes offline, compileall, 12 docs**). Quantidades INITIAL/REMAINING e runner exato com propriedades live/order/fill não autorizadas; #81 encerrada.

**J4/PRE2 #83 — CONCLUÍDA como replay exclusivamente sintético:** PR #84 merged SHA `f051ab5c681bb9b4bd15e0384fb779a142330475`, CI #40224464764 SUCCESS (**443 testes offline, compileall, 12 docs**). Eventos de preenchimento fictício por tranche, deduplicação de ID/payload somente em memória, validação temporal, controle de overfill e conservação Decimal; nenhuma idempotência persistente, PnL, contratos reais ou ordem. Issue #83 fechada; J1 #2, J3 #4 e J4 #5 permanecem abertas. Unidade Kraken #36 e licenças #48 ainda não homologadas.

**J4/PRE3 #86 — CONCLUÍDA como domínio sintético:** PR #87 merged SHA `afb034d3435162402af673a8946bb2d747950326`, CI #40225049332 SUCCESS (**473 testes offline**, compileall, 12 docs). Configuração 50x para novas posições e leverage_at_open capturado, margem abstrata, vínculo de eventos PRE2 ao ID da posição fictícia; issue #86 encerrada. Não existe moeda, trade real, lot/step, PnL ou idempotência cross-session.

**J4/PRE4 #88 — CONCLUÍDA somente em aritmética SINTÉTICA:** PR #89 merged SHA `677f0c299cbfc1b0dc772f6d5d110a63c277dea9`, CI #40225440872 SUCCESS (**502 testes offline**, compileall, 12 docs). Passo Decimal/mínimo de tranche, fill individual e residual com regra hipotética e sem arredondamento. Issue #88 fechada; J4 #5, J3 #4 e J1 #2 não homologadas. Nada de lot/step real, USD/notional, order/trade ou idempotência persistente.

**J1/WU28 #91 — CONCLUÍDA como proteção de evidência documental:** PR #92 merged SHA `d3af3088088c7e7f638cb745ca5848ddbb2b9a43`, CI #40227134838 SUCCESS (**515 testes offline, compileall, 12 docs**), issue encerrada. Auditor recusa Kraken Spot/Derivatives US como prova de PF_ Futures; mantém etiquetas de insuficiência para volume, registro crypto-only e rights. Não libera Top50, OHLCV canônico, 50x real ou licença; issues #32/#36/#48 e J1 #2 abertas.

**J3/PRE1 #94 — CONCLUÍDA somente como observação SINTÉTICA:** PR #95 merged SHA `3a30150268d6ead7daabe16884827b655b5b1e7c`, CI #40229271296 SUCCESS (**548 testes offline, compileall, 12 docs**); reconhece gap e toques múltiplos sem ordem, nenhuma execução/liquidação real, PnL ou lucro. Issue encerrada, J3 #4 aberta.

**J3/PRE2 #96 — CONCLUÍDA apenas em matemática SINTÉTICA:** PR #97 merged SHA `ea13ea60c617eb57973a6b6e708b06fc325afc96`, CI PR #40229681278 SUCCESS (**577 testes offline, compileall, 12 docs**), issue fechada. Fees/slippage por perna e funding assinado em quote abstrata com precisão Decimal e dedup in-memory. Total de custo negativo não é lucro; flags de PnL/venue/FX/ordens permanecem false. J1 #2, J2 #3, J3 #4 e J4 #5 não homologadas.

**J1 #32/#36/#48 — diligência complementar registrada em issues:** padrão CAIP-19 identifica ativos por chain+namespace+reference, mas não atesta crypto-only/venue; SLIP-0044 é lista de derivação de wallets, não registro de perpétuos; CoinGecko Demo não inclui direitos comerciais; chart/analytics Kraken não provam unidade de volume. Sem feed real e mantendo gates abertos.

**J1/WU29 #99 — CONCLUÍDA como correção de integridade do seletor Kraken:** PR #100 merged SHA `2fcc768ea878ce1a78060fbb9abb5be7bbffb97a`, CI PR #40231112282 SUCCESS (**591 testes offline, compileall, 12 docs**); issue encerrada. Bloqueia `PF_AAPLXUSD` rotulado indevidamente como BTC, mesmo com categoria ausente; mantém alias oficial XBT/BTC e não libera registro real/Top50.

**J1/WU30 #101 — CONCLUÍDA como proteção de integridade do histórico crypto-only:** PR #102 merged SHA `e7f62a5fd56d1cc30ee84238cb313d18a029d9d1`, CI #40231467471 SUCCESS (**610 testes offline, compileall, 12 docs**); issue encerrada. Inserção no histórico revalida manifesto/sha/fonte/tempo inclusive dataclass direta, mas **não autentica a verdade de fontes externas**. Issues J1 #2/#32/#36/#48 ainda abertas.

**J1/WU31 #104 CONCLUÍDA apenas OFFLINE:** PR #105 merged squash SHA `7a97d5e239ab98fb61107dc60e3503a902146e98`, HEAD `f27d106edc0f7aa55148c6d245bad6f0d330975c`, CI PR #40233629730 SUCCESS (**613 testes offline, compileall, 12 docs**) e CI pós-merge #40233741828 SUCCESS. Issue #104 fechada; bloqueio de variantes textuais TradFi não valida identidades cripto. Sem feed real, unidade econômica de candle ou autorização comercial; J1 #2/#32/#36/#48 seguem abertas.

**J1/WU32 #107 — PR #108 integrada, prova live pendente:** merge `9b66a359d1fa1d7a3ce83f66e1e002aa825de354`, CI PR #40236541641 SUCCESS (626 testes), CI pós-merge #40236593184 SUCCESS. Primeiro owner-run #40236605217 FALHOU antes de qualquer GET com `ModuleNotFoundError` no entrypoint. Correção com execução como módulo e teste subprocess em `fix/j1-wu32-okx-entrypoint`; sem observação real OKX até reexecução controlada. Dados de mercado de uso pessoal, não publicação; nenhuma prova de identidade, histórico Top50 ou permissão comercial. Docs D57; issues J1 #2/#32/#36/#48 abertas.


**J1/WU33 #110 CONCLUÍDA no escopo BTC/ETH:** PR #111 merged SHA `9f364a244bedba42803ca9803585023777813bb1`, CI #40237458174 SUCCESS (**633 testes offline, compileall e 12 docs**); duas referências documentais independentes por ativo e proteção temporal. Uso interno; registro positivo real não é Top50.



**J1/WU34 #112 CONCLUÍDA como trilha price-only:** PR #113 merged `87b3f96653f97ef05798e918686b7fbe951622c2`, correção de URL inclusiva PR #114 merged `e7a5c21c639b14917216dc30df001daa083cfe0f`, CI PR #40237998812 SUCCESS (**652 testes offline, compileall, 12 docs**). Execução REAL #40238058772/job #121303793854 SUCCESS: 1 GET Kraken Futures PF_XBTUSD/1h, **3 candles fechados de preço guardados em SQLite TEMP**, qualidade `complete`; sem volume financeiro, retenção de mercado, Top50, ordem ou direito de publicação. Issue #112 encerrada.


**J1/WU35 #115 CONCLUÍDA como universo corrente REAL de até 2 bases:** PR #116 merged `7d54f5b13a1430d94cc9344781d8a63035bafbce`, CI PR #40238326403 SUCCESS (**663 testes offline, compileall, 12 docs**) e pós-merge #40238366580 SUCCESS. Owner-run #40238374774/job #121304703192 SUCCESS em 2026-10-25T22:03:34Z: 2 GETs instruments/tickers Kraken, **231 instrumentos observados, 2 elegíveis e 229 excluídos** sob registro BTC/ETH real, roundtrip SQLite TEMP; zero volume publicado ou armazenado permanentemente, sem ordens. Não equivale a Top50 histórico. Issue #115 fechada.

**J1/WU36 #117 CONCLUÍDA APENAS COMO IMPLEMENTAÇÃO LOCAL:** PR #118 merged squash SHA `4d6ba02ea61ceeb64fe65ae4ea04c37d0972ea6d`, HEAD revisado `6c286d302b92757bfe0339badfe5d5671cd10859`, review #5645586105, CI PR #40238785901 SUCCESS (**675 testes Python offline**, compileall, 12 docs), pós-merge #40238834784 SUCCESS. CLI privada reúne universo BTC/ETH + 3 candles BTC price-only em um SQLite local persistente, **sem deploy/execução na VPS**; diretório 0700/arquivo 0600, banco fora do Git público, duplo opt-in, 3 GETs no máximo e sem ordens. O comando combinado não tem run live próprio; as duas partes já tiveram smokes reais separados WU34/WU35. J1 #2/#32/#36/#48 ainda abertas.


**J1/WU37 #120 CONCLUÍDA COM 10 CONTRATOS REAIS NO UNIVERSO CORRENTE:** PR #121 merged `c967d244c4ce289387a8c381f331e51dcfaf292c`; CI #40241827002 SUCCESS (**685 testes offline**, compileall, 12 docs) e pós-merge #40241879286 SUCCESS. Owner-run #40241888934/job #121315259119 SUCCESS UTC 2026-10-25T22:48:27Z: **231 instrumentos Kraken examinados, 10 elegíveis e 221 excluídos**, 2 GETs e roundtrip SQLite TEMP. Registro v2 de dez bases revisadas com fontes externas de identidade e SHA256 verificável; nenhum dado bruto ou direito comercial. Não é Top50 histórico; issue #120 fechada.

**J1/WU38 #122 CONCLUÍDA COMO COLETA REAL MULTI-CRYPTO PRICE-ONLY:** PR #123 merged squash SHA `42887e8338bc45e65cc58f5f32cf0ccbf8034d6b`, review #5645766424 no HEAD `8ed058a27f230e80e142fa2c4721aab3de5e471f`, CI #40242225054 SUCCESS (**692 testes Python offline**, compileall, 12 docs), pós-merge #40242283400 SUCCESS. Run owner-only REAL #40242292478/job #121316477151 SUCCESS às 2026-10-25T22:53:58Z: 5 GETs Kraken, universo 10 elegíveis e 221 excluídos, **3 contratos coletados, 9 candles OHLC de 1h no MESMO SQLite TEMP**, qualidade completa; dados e DB do runner descartados. CLI local default BTC=1, opção 1..5 BTC+ranked crypto, nenhum volume base/quote canônico, direito de distribuição/ordens/Top50 histórico ou VPS liberados. Issue #122 FECHADA; J1 #2/#32/#36/#48 seguem abertas.

**J1/WU39 #125 CONCLUÍDA COMO CONTRATO OFFLINE DE UNIDADE DOCUMENTADA:** PR #126 merged squash SHA `bb3ecaf02f392bc8a1d06702a412d979b6ef1712`, HEAD revisado `dca9326df8d675ea857bcd284470db9cda0875f1`, review #5645815578, CI PR #40243415573 SUCCESS (**706 testes Python offline**, compileall e 12 docs), pós-merge #40243468762 SUCCESS. O parser Bybit V5 existente agora é encadeado a validação de `instruments-info` de linear perp USDT/USDC, status Trading, base/quote/settle, registro cripto com as-of e exclusões TradFi, sem inferir unidades ou alavancagem 50x. **ZERO GET Bybit, ZERO OHLCV real homologado, ZERO ClosedCandle/SQLite/VPS/ordens.** Direitos comerciais Bybit restringidos; documentação de outra exchange não soluciona volume Kraken #36. Issues J1 #2/#32/#36/#48 ABERTAS.

**J1/WU40 #128 ENCERRADA como diagnóstico de fonte ALTERNATIVA RESTRITA:** PR #129 merged squash `2119fd6cf37efec52d279313abed45af87ca60aa`, CI #40247354874 **722 testes offline**, pós-merge #40247418673 SUCCESS, review #5646077354. Run REAL proprietário #40247448362/job #121331921437: 2 GETs dYdX BTC-USD; metadata respondeu 200/status ACTIVE, candles bloqueados por `access_or_geographic_restriction` (HTTP/cabeçalho específico não preservado); **0 candles dYdX**, 0 volumes reais/market data armazenados. Não repetir nem contornar o bloqueio. BitMEX encerrada em 2026-09-23, descartada.

**J1/WU41 #130 CONCLUÍDA no escopo price-only:** PR #131 merged squash SHA `e2b7db5d30864ba57c5ab5b6c438049ae35dc488`, HEAD `ce228f3ac35c1394d9f277f16e27ba48fd4fb2cc`, review #5646098358; CI PR #40247855472 SUCCESS (**730 testes Python offline**, compileall, 12 docs), pós-merge #40247914420 SUCCESS. Owner-run REAL #40247946123/job #121333418424 SUCCESS em 2026-10-26T00:09:15Z: exatamente 3 GETs Kraken, **24 candles fechados de preço BTC 1h** com `price_window_complete=true` em SQLite TEMP descartado; 10 elegíveis e 221 excluídos no universo corrente de 10 bases. CLI permite janela 3..72h (default 3), **72h somente testadas offline**. Sem volume Kraken validado, Top50 histórico, direitos de mercado ou produção. J1 #2/#32/#36/#48 continuam abertas.



**J1/WU42 #133 CONCLUÍDA no escopo CÓDIGO OFFLINE:** PR #134 merged SHA `dcdaf90a07c36c5db044a31f041dd3ae2e08b2ea`, CI PR #40255910737 SUCCESS (**744 testes offline**, compileall e 12 docs), CI pós-merge #40255988914 SUCCESS. Candidato CandleFeed Free: volume BASE BTC + USD normalizado, somente 5 símbolos/30 dias/100 calls/dia, direitos §5.3 internos/§6 upstream; SEM conta, key, GET real, `ClosedCandle` ou backtest financeiro homologado.

**J1/WU43 #135 CONCLUÍDA na integridade do SQLite LOCAL:** PR #136 merged SHA `8e2a61d352bd4f0d40a4b1de86bfccf039cad4cb`, HEAD revisado `f55e2da431561a913bf34f6bb295ec135476637f`, review #5646590380, CI PR #40256399524 SUCCESS (**750 testes Python offline**, compileall e 12 docs), CI pós-merge #40256467576 SUCCESS. O coletor Kraken usa UMA transação para UniverseSnapshot+1..5 páginas price-only, rollback integral de conflito em banco EXISTENTE, replay idempotente; nenhum volume econômico ou rights liberado. Issues #133 e #135 fechadas, J1 #2/#32/#36/#48 seguem abertas.

**J1/WU44 #138 CONCLUÍDA como sonda Bybit BLOQUEADA:** PR #139 merged squash `61566e2d9377f7565579c1516d738f1f7748ecae`, review #5646635581, CI PR #40257293302 SUCCESS (**760 testes offline**, compileall 12 docs), CI pós-merge #40257371491 SUCCESS. Owner-run #40257405663/job #121362109826 (26/10/2026 02:06 UTC) fez **1 GET de instrumento BTCUSDT, 0 GET candles**; status `bybit_access_or_region_restricted_no_retry`, causa exata não registrada. Nenhum retry, mudança de domínio, dado financeiro ou ordem. Bybit base BTC/quote USDT documentada mas não validada com candle REAL neste ambiente. **J1 segue BLOQUEADA** por registro Top50 histórico #32, unidade de candle Kraken #36 e direitos públicos/comerciais #48. Fonte de verdade de candidatos: `docs/J1_SOURCE_GATES.md`.

## Riscos/pendências
A Binance respondeu HTTP451 no runner gratuito, sem candles. Kraken respondeu HTTP200 para instrumentos, tickers e 3 candles BTC (amostra pontual), com `volumeQuote` em USD, porém inclui instrumentos tokenizados não cripto (`PF_AAPLXUSD`). **213 prefixos PI_/PF_ não equivalem a 213 criptoativos elegíveis.** Falta classificação confiável, precisão das unidades, fechamento intrabar, cobertura histórica e homologação em ambiente operacional. J1 continua **ABERTA**, sem estratégias validadas, trades ou produção.

Restrições: custo R$0, repo público sem segredos, nenhum trade real, deploy, gasto ou migration sensível. Ler OPERATIONAL_STATE.md e verificar GitHub vivo antes de agir.


## J1/WU45 #141 — gate documental de matriz de fornecedores
A PR da WU45 reforça a proteção **offline** de `docs/J1_SOURCE_GATES.md`, agora incluída nos 13 documentos obrigatórios, com regressões para matriz ausente e marcadores críticos perdidos. Pesquisa oficial Kraken não encontrou definição explícita de unidade econômica de `trade candles.volume` PF_; minuta à Kraken na #36 permanece **não enviada**. Direitos #48 e Top50 point-in-time #32 continuam sem prova externa. Não confundir este incremento com homologação J1 #2 nem divulgar dados de mercado.


## J1/WU46 #143 — expansão causal das identidades sob revisão
O manifesto v3 propõe 13 identidades documentadas para **pesquisa interna**, acrescentando XMR/ETC/ZEC à base v2, preservando SHA/instante das dez anteriores. A variante `expanded-13` é opt-in; defaults existentes intactos. Sem GET de exchange, sem afirmação de 13 contratos Kraken, ranking Top50 ou histórico de listagens, sem direitos de redistribuição. Gate de volume #36, identidade histórica #32, rights #48 e J1 #2 continuam abertos.


## J1/WU47 — Binance/Bybit como candidatas de execução manual (26/10/2026 UTC)
O Product Owner informou que tem contas na Binance e na Bybit. **Isso não é evidência de acesso a futuros, habilitação regional de API, qualidade de OHLCV, alavancagem, ou autorização para usar credenciais.** Ambas são **candidatas**, nenhuma foi selecionada. O produto mantém execução **manual**, sem endpoints de ordens, chaves ou conexão à conta. Fonte de pesquisa não precisa coincidir com a venue de eventual execução, mas um sinal só poderá ser considerado executável após reconciliação de preço, símbolo, contrato, quote/settle, lot/step/min notional, funding, taxas, liquidez, limites de risco e disponibilidade na venue específica. Kraken price-only é pesquisa auxiliar e não certifica Binance/Bybit.
Binance USD-M já tem adaptador/fixtures offline, mas o run real anterior foi bloqueado HTTP451 (#19). Bybit linear V5 possui parser documentado de volume BASE/turnover QUOTE em USDT/USDC, porém o único run real foi restrito no primeiro GET (WU44, 0 candles). Não repetir nem contornar restrições. O relatório `scripts/j1_readiness_report.py` distingue as duas candidatas com flags `account_access_verified=false`, `live_signal_approved=false`, `manual_plan_approved=false`, `order_execution_enabled=false`. Essa enumeração não concede direitos de dados, não escolhe venue nem homologa J1 #2, #32, #36 ou #48. Custo adicional R$0; sem credenciais, dados de conta, ordens, deploy ou feed público.


## D77 / issue #147 — mudança no alvo do produto, 26/10/2026 UTC
**Requisito vigente:** entradas e saídas automáticas, incluindo parciais/trailing/runner, com Binance USD-M e Bybit V5 linear candidatas. A interpretação 'trading final manual' de WU47 foi substituída expressamente pelo Product Owner. O robô ainda **não foi implementado nem homologado**: estratégias J2, risco/backtest J3, ledger de execução J4, UI J5 e simulação contínua J6 dependem de integração e gates. A J1 segue com acesso Binance HTTP451, Bybit bloqueada no primeiro GET, Kraken price-only e sem Top50 histórico nem direitos públicos homologados. Nova `docs/AUTOMATED_EXECUTION_SPEC.md` descreve modo `offline_paper`, testnet condicionada e live proibido até autorização separada. A WU48 atualiza documentação e readiness; nenhuma operação/credencial/deploy.


## J4/AUTO1 #149 — base de ordens simuladas, não robô pronto
A implementação proposta adiciona `synthetic_order_lifecycle.py` e testes offline de estados e fills fictícios, como pré-requisito para controle automático de ordens. O estado nunca envia ordens nem cria PnL; lida com ACK vs FILL, timeout UNKNOWN, duplicações, parciais e REDUCE_ONLY puramente hipotético. Ausentes: estratégia J2 homologada, venue de execução selecionada, estado persistente/reconciliação REST+WS reais, stops, RiskGate global, licença de dados, controle regional e liberação live. #5 e #7 continuam abertos; nenhuma ordem real.


## J4/AUTO2 #151 — diário SQLite de ordens simuladas (em validação)
Incremento PAPER: intenções fictícias reservadas de forma durável, eventos hipotéticos de ACK/UNKNOWN/FILL/cancel e checkpoints reconstruíveis em transação SQLite atômica. Replays no mesmo arquivo não duplicam OPEN por sinal nem fills por IDs idênticos; corrupção e conflito interrompem o processamento. Ainda não há executor, integração privada Binance/Bybit, orçamento de risco, saldo agregado real, parciais coordenadas por posição, stops no livro da exchange ou PnL homologado. Nenhuma credencial/POST/ordem real, sem testnet, sem produção, sem seleção final de venue. A J4 #5 permanece aberta, além da J1 #2 e bloqueios de dados #19/#32/#36/#48.


## J4/AUTO2 concluída / AUTO3 em revisão (26/10/2026 UTC)
AUTO2 #151/PR #152 integrada SHA `47d51ac33142bcbd9672fbbe041f922948adca70`, CI pós-merge [#40279479428](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40279479428) SUCCESS: **797 testes offline**, compileall e 14 docs; ordens continuam simuladas. AUTO3 #153 propõe preflight de risco para PAPER: cap de ordem, exposição, perdas, ordens incertas e kill-switch; não possui verdade de conta/venue, stops reais, estratégia validada nem habilitação de trading. J1/J4/J6 abertas, `live` desativado e R$0 adicional.


## J4/AUTO4 #155 — over-close agregado PAPER (em validação)
A branch `codex/issue-155-j4-auto4-paper-position-reservations` acrescenta um agregado SQLite exclusivo para posições fictícias, em que quantidade inicial vem de FILL, reservas REDUCE_ONLY e fills por tranche compartilham um único saldo e runner. Inclui replay/idempotência/crash concorrente e os casos 50%/60%/70% => 6% residual. **Não** é executora de exchange, nem migra DB AUTO2, confirma conta real ou homologa J4; aguardar PR/CI antes de afirmar integração. A J1 #2 segue aberta; ordens reais, chaves e deploy continuam não autorizados.


## J4/AUTO4 integrada; AUTO5 #157 — ciclo automático PAPER demonstrativo
AUTO4 issue #155/PR #156 integrada SHA `355c12c30f70a972721592be38f4393bbfa030b3`, [CI pós-merge #40297847492](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40297847492) SUCCESS, **824 testes offline**, compileall e 14 documentos. AUTO4 contém saldo e reservas de saídas por posição, com passo de lote **fictício**; não há tick de preço, ordens reais ou reconciliação da corretora.
AUTO5 #157 propõe uma CLI de percurso automático **somente fixtures**, reunindo risco PAPER, OPEN, ACK/FILL, saídas parciais, runner e restart para os dois candidatos, sem desempenho validado. A PR/CI da AUTO5 ainda exigem comprovação. J1 #2 e J4/J6 permanecem não homologadas e `live` bloqueado.


## J4/AUTO5 integrada; AUTO6 #159 — pendências do journal no RiskGate PAPER
AUTO5 #157/PR #158 foi integrada SHA `2861207076aea3d2c5cd4f2a079e61825ef599ec`; [CI pós-merge #40298681391](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40298681391) SUCCESS com **830 testes offline**, compileall e 14 docs. O comando `python3 -m scripts.demo_automated_paper_cycle` reproduz cenário sintético de entrada e saídas, sem financeiro real.
AUTO6 #159 acrescenta preflight/reserva OPEN numa única transação PAPER, calculando pendências/UNKNOWN dos registros locais, não confiando em zeros fornecidos pelo fixture, e atualiza o demo. A PR/CI AUTO6 ainda exigem revisão; J1/J4/J6 continuam abertas e nenhuma autorização live foi dada.


## J5/PRE1 #161 — tela em português offline, execução PAPER visualizada
A branch `codex/issue-161-j5-pre1-mobile-paper-demo` introduz `web/paper-demo.html` com prévia mobile e indicadores de fluxo J4 exclusivamente sintéticos, sem scripts/contas/rede/ordens. A PR/CI desta tela exigem validação antes de integração. Base confirmada: AUTO6 #159/PR #160 integrada SHA `830bdc6705458a7e3f9bb88623a22d8eaf1c1dab`, pós-merge [CI #40299720648](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40299720648) SUCCESS **843 testes offline**, compileall e 14 docs. J1, J2, J3, J4, J5 e J6 ainda não aceitas para operação real; interface é uma amostra, não release.


## Checkpoint consolidado pós-J4/AUTO6 e J5/PRE1 — 26/10/2026 UTC (prevalece sobre notas "em revisão" acima)
- **GitHub `main`**: `c9ed28ca6c979895441807e2611d50a617d26939`; PRs abertas **zero** na verificação. [CI pós-merge #40300735438](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40300735438): **SUCCESS, 848 testes offline, compileall, 14 documentos**.
- **AUTO4** issue #155 / PR #156: `355c12c30f70a972721592be38f4393bbfa030b3`, proteção conjunta de REDUCE_ONLY, rollback, recovery, lote fictício.
- **AUTO5** issue #157 / PR #158: `2861207076aea3d2c5cd4f2a079e61825ef599ec`, `python3 -m scripts.demo_automated_paper_cycle` para duas venues **somente em fixtures**, 50/30/14 e runner 6.
- **AUTO6** issue #159 / PR #160: `830bdc6705458a7e3f9bb88623a22d8eaf1c1dab`, pendências/UNKNOWN locais auditadas em transação única de gate/reserva OPEN PAPER.
- **J5/PRE1** issue #161 / PR #162: `c9ed28ca6c979895441807e2611d50a617d26939`, `web/paper-demo.html` standalone em PT-BR, responsivo, sem JS e sem controles de negociação; **QA visual física/abrangente ainda não realizada**.
- **Jornadas**: J0 concluída; J1 #2 continua **não homologada** (fontes/rights #19/#32/#36/#48); J2 #3 sinais reais não homologados; J3 #4 backtest financeiro real não homologado; J4 #5 tem componentes PAPER mas não é executor de exchange; J5 #6 tem protótipo estático, não UI operacional; J6 #7 sem homologação contínua; J7 #8 condicionado a resultado validado.
- **Próxima prioridade independente**: construir UI local consumindo snapshot PAPER versionado e testar visual/acessibilidade sem rede, enquanto J1 continua requerendo evidência primária de OHLCV econômico/licença e a futura escolha de venue. Nunca habilitar ordens/testnet/live ou deploy por default. Custo adicional R$0,00.


## J5/PRE2 #164 — renderização do replay no painel PAPER (em validação)
Em `codex/issue-164-j5-pre2-render-paper-snapshot`, a CLI `scripts/render_paper_dashboard.py` gera snapshot v1 de duas execuções J4/AUTO5 **inteiramente artificiais** e preenche a página `web/paper-demo.html` por marcadores seguros, sem JavaScript ou rede. Rejeita fontes/flags live, PnL, dados arbitrários e divergência de quantidades. Os arquivos HTML/JSON são exportados somente localmente com criação exclusiva; o HTML prévio continua válido. Esta WU ainda exige PR, CI, revisão de SHA e merge; não confundir com UI conectada, dados financeiros ou produto pronto. Base confirmada: `main=c7f6b2d8b19e45d132e37006e4137b507cb162b7`, zero PRs abertas antes da WU; J1 #2, J2 #3, J3 #4, J4 #5, J5 #6, J6 #7 permanecem abertas.


## J5/PRE3 #166 — prévia mobile acessível, auditoria em navegador em validação
Foi iniciada a branch `codex/issue-166-j5-pre3-mobile-a11y-browser-audit` a partir da `main=2f4d6303af66fc02e24ea17752b2ba86d7f748dc` (PRE2 PR #165 integrada, pós-merge CI #40307747119 SUCCESS, 860 testes offline, 14 docs). Melhoria: salto de teclado para main, scroll horizontal identificado/focável, rótulos que quebram em telas estreitas e validador HTML que recusa recursos externos. Auditoria Chrome/Playwright em seis viewports com screenshots/JSON sintéticos foi adicionada em workflow separado. **Não alegar QA visual aprovado até observar CI e evidências**, nem concluir J5; sem contas, APIs, ordens, produção ou custo.

**QA efetiva inicial da PR #167:** [Chrome run #40311401806](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40311401806) SUCCESS sobre o primeiro HEAD da PR, com seis larguras, zero overflow global, zero elementos fora, navegação Tab/Enter e rolagem por setas. Contraste em amostras 9,43:1–12,7:1. Arquivo de 7 evidências no artifact `paper-mobile-qa-40311401806`; capturas 280/320/375/390/1280 foram examinadas e a densidade dos quatro cards em 375–390 motivou layout em coluna única até 420px. **A nova alteração exige CI/browser QA no SHA final**. Sem teste físico/leitor de tela completo, J5 permanece aberta.


## J5/PRE4 #168 — leitura de posição persistida PAPER (em validação)
Base real inicial: `main=e4c2e7daaf451971222b7567be8155d9431b35ac`, zero PRs abertas, J5 épica #6 ainda aberta. PRE3 issue #166/PR #167 integrada, CI pós-merge docs/Python #40312209141 SUCCESS (**861 testes offline**, 14 docs) e Chrome #40312209355 SUCCESS em seis larguras, sem rede/overflow. Branch PRE4: `codex/issue-168-j5-pre4-readonly-paper-position`. Entrega prevista/implementada na branch: leitor SQLite `mode=ro` de AUTO4 com cotejo OPEN opcional AUTO2, saída local JSON v1 e HTML responsivo individual com reservas UNKNOWN separadas dos fills, testes de corrupção/restart/RO, Chrome QA adicional via workflow existente. **Aguardam PR/CI/merge no SHA final**; J1 #2 e demais jornadas continuam sem homologação real, custo R$0.

**Evidência intermediária PR #169:** primeira CI Python #40319478992 falhou em quatro testes por duplicação do marcador UTC checkpoint no template; correção e regressão adicionadas. CI Python posterior #40319653489 SUCCESS: 875 testes offline e 14 docs. Chrome #40319653749 SUCCESS: seis viewports, zero overflow ou requisições externas, snapshot 100/20/30/50/80/6 com UNKNOWN preservado e rolagem por teclado. Artifact paper-mobile-qa-40319653749 contém 12 PNG e 2 JSON. Capturas da posição em 280/390/1280px foram inspecionadas; nenhum corte global, porém o rótulo técnico REMAINING_BALANCE foi traduzido no HTML. **Nova CI no HEAD pós-tradução ainda é necessária** antes de merge. J5 não homologada.


## J5/PRE4 homologada somente como pesquisa PAPER; J5/PRE5 #170 em validação
PRE4 issue #168/PR #169 integrada no squash SHA `3ab6f99c81f1a72336f5df90d2297ab8dbe3445b`. CI pós-merge [#40320499557](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40320499557) SUCCESS (**875 testes offline**, compileall e 14 docs) e Chrome [#40320499417](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40320499417) SUCCESS em seis larguras e sem rede. A PRE4 é leitura isolada de **uma** posição fictícia com fill/UNKNOWN/reserva. A nova PRE5 issue #170 / branch `codex/issue-170-j5-pre5-multi-paper-positions` amplia para consulta consistente de vários IDs explicitamente escolhidos de UM SQLite RO, JSON/HTML por posição e nenhum somatório financeiro; adicionou QA Chrome e testes de concorrência. **PR/CI PRE5 ainda precisam de evidência**, J1/J2/J3/J4/J5/J6 ainda não homologadas para operação real, R$ 0.



## J2/PRE2 #172 — hipótese de entrada estudável sem feeds/ordens

Foi iniciada a implementação do primeiro **avaliador matemático de entrada** (compressão ATR histórica, breakout estrito, filtro EMA/volume) com candles exclusivamente sintéticos e causalidade explícita. A engine J2/PRE1 fornece todos os indicadores, sem recálculo duplicado. Testes quantitativos de referência LONG/SHORT e adversariais foram adicionados. `ResearchCandidate` é hipótese e `approved_for_live_use=false`; não é sinal operacional, backtest, feed real ou rentabilidade. A J1 não está homologada e ainda não há dados históricos permitidos/representativos. A WU depende de CI e revisão no SHA da PR antes de integração, sem publicação ou ordem real.



## J3/PRE3 #174 — validade temporal antes de pesquisa de resultados

Implementação da estrutura offline de walk-forward: janelas de treino, gap e teste não sobreposto, fechamento confirmado antes de cada teste, regras de replay e recusa de períodos incompletos. J2/PRE2 #172/PR #173 integrada merge `d241dc8e025d88c98b7c5bc8cd7b366d63b25e14`, CI PR #40327807689 SUCCESS (**896 testes offline**, 14 docs), browser #40327807652 SUCCESS e ambas CI pós-merge #40327984929/#40327984911 SUCCESS. J5/PRE5 #170/PR #171 integrada merge `4c66aa7f9a3f4542396ff79a13e8f99b3d3a86de`, Python pós-merge #40326996341 e Chrome #40326996359 SUCCESS (**884 testes PR**). PRE3 aguarda CI própria; suas janelas ainda **NÃO** produzem resultados financeiros, ganhos, sinal autorizado ou PnL. J1–J6 não homologadas operacionalmente.


**J3/PRE4 issue #176 (em revisão, 26/10/2026):** após PRE3 PR #175 integrada SHA `b524da877ea6f3cf7b9c4f84f9f6f707a85b73f0` com CI pós-merge Python #40329036508 e Chrome #40329036488 SUCCESS, foi aberta unidade de purga de labels sintéticos em horizontes fixos. Branch `codex/issue-176-j3-pre4-purged-label-horizons`. PRE4 não executa backtest, não mede estratégia nem valida dados reais e permanece pendente de PR/CI/revisão/merge. J1/J3/J6 não homologadas, nenhuma ordem real.


**J3/PRE5 issue #178 (em revisão):** a base inicial é `main=6924f2545704954d695db66520ee71f2667d7235`, PR #177 PRE4 integrada, 915 testes offline/14 docs e CI Python/Chrome pós-merge SUCCESS. Branch `codex/issue-178-j3-pre5-causal-oos-replay` introduz integração J2→J3 com prefixos temporais e categorias ex-post de alteração de fechamento em dados 100% sintéticos, sem PnL/ordens/otimização de parâmetros. A nova PR e CI/merge ainda precisam ser comprovadas e revisadas. J1/J2/J3/J6 não homologadas.

## J3/PRE6 #180 — cenários financeiros condicionais offline, em revisão

A issue #180 adiciona branches financeiras sintéticas com premissas explícitas, custos PRE2 e ambiguidade PRE1. Não infere fill, não calcula liquidação de venue e não valida estratégia, lucro, backtest ou execução. Consultar GitHub para PR/CI/SHA antes de declarar integração; J1 #2, J2 #3 e J3 #4 continuam abertas.



**Revisão PR #181 / issue #180:** o primeiro SHA do Codex `f750712f9802e5a2212d7ca8cc8f451fa218db8c` teve CI Python Linux (929 testes/14 docs) e Chrome SUCCESS. A revisão financeira encontrou incompatibilidade possível entre preço×quantidade e nocionais de taxas, ausência de vínculo com o plano/barreira PRE1 e cobertura incompleta de níveis intrabar. Correção e testes adicionais foram incorporados **na mesma PR**, exigindo nova verificação no HEAD final antes de integrar. Não interpretar CI antiga como aceite dos commits posteriores.


**J1/WU48 issue #182 (em execução no checkpoint inicial, 26/10/2026):** `main=82aacf78bf8718846ab7530867353e3773331db7`, PR #181 J3/PRE6 integrada, CI pós-merge Python #40337579169 SUCCESS (934 testes, 14 docs) e Chrome #40337579002 SUCCESS. Nenhuma PR aberta ao iniciar. Nova branch `codex/issue-182-j1-wu48-offline-bybit-json-audit`: auditoria local pura de instrumento+kline JSON **fornecidos voluntariamente**, sem acesso externo; protege precisão/qualidade e não emite OHLCV canônico/ordens. PR/CI/merge da WU48 ainda sujeitos a verificação; J1 e direitos reais permanecem bloqueados. R$0 adicional.

## J3/PRE7 #184 — integração causal sintética, em revisão

A issue #184 integra J2/PRE2 e J3/PRE1–PRE6 com abstenção temporal e ramos condicionais explícitos. Não cria backtest, PnL agregado, ordem PAPER, feed real ou autorização live. Consultar a PR/CI antes de declarar integração.

**Revisão da PR #185:** SHA inicial `0f5a6d2bbc2293fdee6e9114d0e77dbbf215c3fa`, Python Linux #40343107820 SUCCESS (**948 testes**, 14 docs), Chrome #40343107890 SUCCESS. A revisão identificou consumo indevido de candles de outros folds/períodos posteriores ao horizonte por PRE7, contratos extras ignorados e necessidade de timestampar entradas hipotéticas no primeiro OPEN permitido. Adicionadas correções e regressões na mesma PR; obter novos SHA/CI antes de aceitar. Em ambiente Windows, o Codex relatou 23 erros e 3 falhas locais de casos dependentes de POSIX; não classificar essa execução como PASS ou alegar suporte Windows sem triagem específica.


**Qualidade/portabilidade issue #186 (em validação 26/10/2026):** base `main=260d101792c313a21c7455cf896aae28889842ea`; PR #185 J3/PRE7 merged, CI Python Linux #40346976828 (954 testes/14 docs), Chrome #40346976852 SUCCESS; PRs abertas zero no início. Criada branch `codex/issue-186-quality-windows-private-paths` para estabelecer fail-closed explícito no coletor Kraken quando Windows não fornece semântica POSIX de filesystem; testes de coleta privada POSIX continuam no Linux, enquanto validação de domínio e preflight permanecem cross-platform. Adicionada CI Windows offline em runner padrão do repositório público para diagnóstico real; **resultado Windows ainda não verificado neste checkpoint**. Não altera J1, trading, direitos ou execução real.


**Qualidade #186 — regressões Windows resolvidas no head provisório da PR #187:** execução GitHub Windows inicial [#40348787279](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40348787279) revelou 16 erros de limpeza SQLite (`WinError 32`), não asserções financeiras. Corrigido fechamento de conexões no conjunto de testes via `contextlib.closing`, sem alterar semântica transacional. Novo run [#40349432290](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40349432290) **Linux SUCCESS 958/958; Windows SUCCESS 958 testes, 35 skips POSIX**; Chrome [#40349432416](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40349432416) SUCCESS, SHA provisório `b20fd346dc51df12e23a356167e096f773362b90`. PR permanece pendente de verificação final/merge, nenhum release/trade. O relato Windows do Codex 23 erros/3 falhas não foi reproduzido exatamente, pois código e suíte diferem.


**J4/AUTO7 issue #188 (entrega em revisão no checkpoint inicial, 26/10/2026):** base confirmada `main=895fc61c83d71fbc332305d4d99f76b768313290`, PR #187/issue #186 integradas, CI Linux+Windows pós-merge [#40350094916](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40350094916) SUCCESS (**958 testes**, Windows 35 skips POSIX), Chrome [#40350094892](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40350094892) SUCCESS, zero PR aberta na verificação. Branch `codex/issue-188-j4-auto7-causal-paper-intent` integra hipótese J2 no último candle causal ao preflight e reserva transacional PAPER AUTO6, sem PRE5/PRE7 ex-post, sem fill, sem dados de mercado ou ordens. **CI, SHA final e merge desta issue sujeitos a revisão**, não presumir aceitação J1/J2/J3/J4/J6.

**J4/AUTO8 issue #190 (em implementação/revisão):** adiciona saúde fail-closed de FILL PAPER antes da próxima OPEN causal. O auditor somente leitura relaciona AUTO2 e AUTO4, distingue `UNPROTECTED`, `UNKNOWN` e `PROTECTED_HYPOTHETICAL_ONLY`, e não chama um plano sintético de stop real. Enquanto houver FILL/posição a provar, novas OPEN são bloqueadas; REDUCE_ONLY não é cancelado. Evidências de branch, SHA e CI Linux/Windows devem ser registradas na PR antes de merge; nenhuma ordem, rede, conta, credential, deploy ou custo.


**Revisão de segurança da PR #191 (J4/AUTO8):** o HEAD enviado `1d5c556c5c901137da071f5a9311b813ee00eb74` tinha CI Linux/Windows e Chrome SUCCESS, mas foi identificado um intervalo TOCTOU: auditoria fora da transação podia ser seguida por FILL de outra thread antes de reservar OPEN. Corrigido pela operação guardada com auditoria/esquema dentro do `BEGIN IMMEDIATE` AUTO2, mantida auditoria AUTO4 somente leitura e nenhuma atomicidade cross-DB alegada. Testes adversariais novos verificam corrida de FILL, FILL parcial, mismatch de eventos e índice órfão. **Novos commits exigem CI no SHA final antes de merge.** J1/J2/J3/J4/J6 não homologadas, R$0.


**J4/AUTO9 issue #192 (revisão iniciada em 26/10/2026):** base verificada `main=25b4861d9b67916ef41a12644345684cca73fa5e` após merge #191; CI pós-merge Linux/Windows [#40356540982](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40356540982) SUCCESS (980 testes, Windows 35 skips POSIX-only, 14 docs), Chrome [#40356541029](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40356541029) SUCCESS. Branch `codex/issue-192-j4-auto9-paper-flat-reconciliation` implementa relatório de encerramento PAPER 100% por eventos explícitos, com relógio de decisão causal, sem proteger posição real. **PR, CI do SHA final e merge desta WU ainda devem ser verificados**. J1/J2/J3/J4/J6 não homologadas; nenhum endpoint, conta ou gasto adicional.


**J1/WU49 issue #194 (em revisão, 26/10/2026 UTC):** base confirmada `main=b7697ecedfb5e97dc0c91fb42462397db0cd07f9` após PR #193, CI Linux/Windows 991 testes (35 skips POSIX Windows), 14 docs e Chrome SUCCESS. Na pesquisa documental Bybit V5, `instruments-info` exige paginação quando há mais de 500 contratos. O ticker `turnover24h` não declara unidade explícita, diferentemente de `turnover` do endpoint de velas. A issue #194 e PR #195 documentam essa diferença, e a branch `codex/issue-194-j1-bybit-paginated-universe` verifica o encadeamento de cursores, contrato cripto registrado, filtro USDT e ordenação apenas do **valor bruto, sem unidade** do ticker, mantendo flags de direitos/volume/Top50/live falsas. CI final e merge desta PR ainda exigem verificação do SHA; J1 #2/#19/#32/#36/#48 bloqueadas. Nenhum GET/POST de mercado ou gasto.


**J1/WU50 issue #196 (diligência em revisão, 26/10/2026):** base GitHub confirmada `main=6401848d6b2e431a7ccc9c18fa07cbd1f2b20502` após PR #195 integrada (CI pós-merge Linux/Windows [#40365930592](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40365930592) SUCCESS 1.007 testes, Windows 35 skips POSIX; Chrome [#40365930850](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40365930850) SUCCESS). A pesquisa oficial Bybit mostrou **legendas de 24H Turnover(USDT)/24H Volume(BASE) na UI**, porém os campos REST `turnover24h`/`volume24h` não têm unidade explicitada no schema V5, e Kline e WebSocket não comprovam o endpoint REST. Branch `codex/issue-196-j1-bybit-ticker-unit-diligence` adiciona gate negativo `bybit_ticker_24h_units` ao relatório, testes e pergunta formal **NÃO enviada**. Não há novo GET/POST, conexão, contrato positivo, Top50 financeiro ou autorização de uso. PR/CI final/merge ainda requerem revisão. J1 #2/#19/#32/#36/#48 não homologadas; R$0.


**J6/PRE1 #198 (implementação em revisão, 26/10/2026 UTC):** base auditada `main=cffac3bc5dca30e64308618014e861f19265febe` após PR #197 integrada, CI pós-merge 1.008 testes Linux/Windows, QA Chrome e 14 documentos SUCCESS. A investigação J1 #36 do endpoint Kraken Futures charts confirmou que `volume` é tipado int64 mas unidade econômica não é declarada; documentos de ticker `volumeQuote` e interface BTC/USD não atestam a unidade da vela. Portanto J1 permanece bloqueada. Branch `codex/issue-198-j6-forward-only-paper-session` entrega replay **offline de candles artificiais**, limitado a um novo candle por passo, preservando prefixo, timestamp, risco AUTO6/8/9 e ausência de fill/ordens; checkpoint de sessão NÃO durável. **CI/PR/head/merge desta work unit ainda precisam de evidência exata.** J1 #2/#19/#32/#36/#48/#196, J2/J3/J4/J6 ainda não homologadas; custo extra R$0.


### J6/PRE2-A #200 — pré-requisito de integridade offline (26/10/2026 UTC)

Foi acrescentado contrato puro de selo determinístico SHA-256 para prefixos sintéticos completos e contexto versionado, com escala Decimal preservada e extensão de exatamente uma barra. É uma preparação verificável para recuperação futura, **não** checkpoint durável, transação conjunta com AUTO2, proteção de exchange, stream prospectivo ou homologação. A issue #200 permanece aberta: próximo passo é integrar cursor e reserva/no-signal na MESMA transação AUTO2, com crash tests e auditoria do schema RO, ou manter fail-closed se inviável. AUTO4 continua sem snapshot atômico cruzado. Nenhuma rede, ordem real, migration produtiva ou custo.


### J6/PRE2-B #200 — cursor transacional de fixture em AUTO2 (26/10/2026 UTC)

O módulo `offline_paper_durable_cursor.py` acrescenta API offline explícita com cursor SHA-256 e inventário de OPENs em metadado opcional do próprio banco AUTO2, sem migração de schema ou produção. Um único `BEGIN IMMEDIATE` verifica prefixo/versão, saúde AUTO8/AUTO9 e risco AUTO6, reserva intenção PENDING e atualiza cursor; no-signal e risco negado também registram progresso. A recuperação compara integralmente prefixo e contexto e rejeita replay, saltos, mudança de venue/quantidade/limites e OPEN legada sem cursor. AUTO4 continua arquivo independente, sem snapshot comum. `OfflinePaperForwardSession` PRE1 permanece in-memory. Nenhuma fonte de mercado real, rede, credencial, execução, deploy ou gasto. PR/CI e fault injection de processo ainda precisam ser validados; não declarar J6 homologada.


## Plano operacional aprovado — 26/10/2026 UTC

Fonte de execução por etapas: [`docs/EXECUTION_ROADMAP.md`](EXECUTION_ROADMAP.md). Prioridade: (1) finalizar revisão/CI/merge seguro da PR #202 J6/PRE2-B; (2) desbloquear por evidência legítima J1 #2/#19/#32/#36/#48/#196, sem novos probes restritos; (3) validar sinais e risco J2/J3 com dados reais; (4) implementar executor e UI J4/J5 após os gates; (5) homologar J6 com PAPER prospectivo e autorizações específicas de testnet/live. Sem cronograma ou porcentagem arbitrários. Nenhuma ordem real, deploy ou gasto extra autorizado.


### J6/PRE2-C #200 — fechamento de lacunas de teste de recuperação (26/10/2026 UTC)

Adicionada cobertura offline para encerramento real de processo **após commit** com OPEN e cursor persistidos, reenvio da mesma barra recusado, avanço para próxima barra sem nova OPEN, SQLite ocupado sem progresso, inventário de OPEN adulterado, metadado inesperado e arquivo SQLite corrompido. A cobertura anterior já testava interrupção real **antes do commit**. Estes testes são regressões de engenharia PAPER, não prova de durabilidade perante falha de hardware, corretora real ou snapshot AUTO2/AUTO4. PR e CI do SHA final ainda precisam de verificação; issue #200 permanece aberta até aceite. Próxima prioridade após aceite: J1, conforme docs/EXECUTION_ROADMAP.md.


## Checkpoint atual — transição J6/PRE2 para J1 (26/10/2026 UTC)

J6/PRE2 #200 encerrada como engenharia PAPER sintética: PRs #201/#202/#203 integradas, último merge SHA `5ee3312b362387a37bc3f403914741a5a33676ea`, CI pós-merge #40392712218 (Linux/Windows + 14 docs) e #40392711941 (Chrome) SUCCESS. J6 épica #7 e negociação real seguem bloqueadas.

Prioridade ativa: **J1 #2**. Matriz WU51 em `J1_SOURCE_GATES.md` diferencia provas e bloqueios por fonte e determina próximas ações sem burlar acesso: Kraken price-only/unidade chart #36 + direitos #48, Bybit acesso negado + ticker #196, Binance HTTP451 #19, registro crypto #32. Não foi homologado OHLCV financeiro, Top50, estratégia lucrativa ou venue real. R$0 extra.


## J1/AUTH1 #205 — autorização read-only do Product Owner (26/10/2026 UTC)

O usuário autorizou **somente conexão de leitura** de suas contas Binance e Bybit na VPS existente. Contrato e procedimento em `docs/PRIVATE_EXCHANGE_READONLY.md`; scripts e testes mockados na branch `work/issue-205-readonly-exchange-probe`, sem requisição autenticada real. Consulta ao plugin DigitalOcean retornou **zero droplets visíveis**; acesso à VPS/chaves não comprovado. Próximo gate é revisar CI Linux/Windows/QA, confirmar infraestrutura existente sem gasto, e executar diagnóstico somente em ambiente privado permitido com credenciais read-only. Nenhuma ordem, saldo divulgado, credential em chat, proxy, deploy ou alteração produtiva. J1 #2 e J6 #7 permanecem abertas.


### J1/AUTH1 — instalação offline real, autenticação pendente (26/10/2026 UTC)

O titular demonstrou as duas saídas `offline_network_disabled` na VPS Hostinger e checkout SHA `3dd2980eb8d1ddb93c8d8928a3336f8aac53c00b`. Próxima entrega na issue #205 é launcher seguro de credenciais `scripts/run_private_exchange_readonly_tty.py` para **uma GET autenticada por corretora** somente após verificação de chave exclusivamente de leitura; CI/PR sob avaliação. Nenhuma solicitação autenticada, ordem, saldo ou deploy.

## Checkpoint AUTH1 e J4 — 27/10/2026 UTC

**Bybit:** GET assinada privada HMAC com chave somente leitura foi autenticada na VPS do titular, retornando `authenticated_read_only_key_confirmed` e flags de ordens/saldo/trading negativas. **Binance:** titular criou chave HMAC de leitura com allowlist do IP da VPS e direitos de negociação desativados na interface; GET assinada retornou `access_or_region_restricted` (erro HTTP preciso **desconhecido**; a categoria inclui 401/403/418/451). Evidências sanitizadas: issue #205. Não repetir requisição negada ou transferir segredo/identificador ao GitHub.

**J1 #2 permanece BLOQUEADA:** não há GET público de candles validado nessa VPS, autorização de dados, volume canônico, universo Top50 histórico, feed operacional ou homologação financeira. Autenticação de chave Bybit ≠ validação do feed. O relatório offline J1 inclui observação de autenticação datada, sem concessão de negociação ou dados. Próximo caminho: evidência legítima de market data e direitos, mantendo regressões sintéticas independentes.

**J4/J3:** PR #211 de conservação do residual e duplicatas sintéticas integrada sem produção em `552aa5cb0b5a5c10e65ddcadade226e9ae67ac5e`, com CI da PR #40426971446/#40426971471 e CI pós-merge #40505375800/#40505375696 SUCCESS. Não há ordens, deploy ou custo adicional.

## J1/WU53 — observação pública Bybit real no ambiente-alvo (27/10/2026 UTC)

**Prova delimitada:** titular executou na VPS Hostinger uma sonda read-only pública sem credenciais: **2 GETs**, informações de perpétuo BTCUSDT + **3 candles 1H fechados validados**, `status=private_real_bybit_base_btc_quote_usdt_observed`, `observed_at_utc=2026-10-27T13:07:29+00:00`. `volume` em BTC (BASE) e `turnover` em USDT (QUOTE), conforme contrato de KLINE da Bybit. Identificadores SHA256 e flags `data_stored=false`, `orders_sent=false` constam na issue #213. O script já tinha revisão CI na PR #139 e o mesmo blob foi conferido no checkout da VPS e na main. O resultado não comprova direitos comerciais nem operação contínua.

**Distinção:** observação anterior de bloqueio no GitHub Actions continua verdadeira **naquele ambiente**; não era prova de bloqueio na VPS. A autenticação privada da Bybit (issue #205) é independente do GET público da WU53. A Binance permanece sem autenticação pública/privada de mercado nessa VPS.

**Permanece pendente:** J1 #2 para histórico persistido, qualidade multiativo, universo Top50 point-in-time, direitos de uso (#48), ticker 24h (#196), e validação J2/J3; flags de ordens, OHLCV canônico, redistribuição e release continuam desativadas. Próxima ação de engenharia: contrato offline de ingestão Bybit → armazenamento e testes sem novas chamadas ou dados financeiros reais no GitHub. R$0,00.

## J1/WU54 #215 — staging SQLite Bybit somente offline (27/10/2026 UTC)

Implementação proposta na branch `work/issue-215-j1-bybit-isolated-staging`: módulo `bybit_research_storage.py` com SQLite opt-in **distinto do banco canônico**, bytes JSON strict + manifesto WU48 validados pelo parser WU39 em cada commit, persistência Decimal BASE/QUOTE e idempotência, replay verificado, qualidade de lacunas e rollback por falhas/lock. Testes adversariais em `tests/test_bybit_research_storage.py` usam só fixtures; CI/PR e revisão de SHA pendentes neste checkpoint. Nenhuma integração de fonte real, cron, ordem, credencial, VPS ou deploy. O probe real #213 validou 3 candles, mas `data_stored=false`, e **não** forneceu esses corpos ao staging. J1 #2, licenciamento #48, universo #32 e ticker Bybit #196 continuam pendentes. R$0 adicional.

## J1/WU55 — diligência de direitos Bybit sem liberação de retenção (27/10/2026 UTC)

A WU54 #215 foi concluída por PR #216, main `5005de6a53b5b67a65c922dbd57587a9926c6354`, com staging SQLite de pesquisa **sintético/offline**, testes e CI aprovados; os 3 candles reais da WU53 não foram retidos. Na WU55 #217, a fonte oficial atualizada dos API Terms Bybit remete a conteúdo legal dinâmico que não pôde ser verificado integralmente. Referências oficiais anteriores restringem comercialização/redistribuição, mas não atestam retenção histórica local privada. **Gate de retenção permanece bloqueado**, `rights_authorized=false`. Preparar apenas contrato offline, sem consultar mercado, chaves, implantação, ordens, custos ou publicação. Fonte e restrições em `PROVIDER_RIGHTS.md`, decisão D108; J1 #2 não homologada.

## J1/WU55-B — ensaio offline de captura e staging (27/10/2026 UTC)

Branch `work/issue-217-j1-offline-capture-handoff-tests` acrescenta testes de integração simulando **duas respostas Bybit sintéticas** para `SQLiteBybitResearchStore` já implementado, com transporte fake estritamente limitado, replay e QA offline, proibição de endpoints errados e não-persistência após erro. O estudo documental de direitos da PR #218/D108 continua **sem licença de retenção privada comprovada**: não existe novo cliente live, GET, credencial, captura de candles reais ou alteração da VPS. PR/CI devem ser verificados antes de alegar aceite. J1 #2 e #217 abertas.

## J3/OFFLINE #208 — regressões de ambiguidade intrabar LONG/SHORT (27/10/2026 UTC)

Branch `work/issue-208-j3-intrabar-liquidation-order-regression`: cinco cenários de teste exclusivamente sintéticos sobre OHLC para STOP/TARGET/LIQUIDATION, incluindo toques múltiplos, gaps adversos e igualdade no nível. Nenhuma prioridade de fill ou precedência de liquidação é inferível de OHLC; testes mantêm flags de liquidação, fill e backtest falsas. **A issue #208 permanece aberta** para custos, risco e executabilidade real não modelados. Essa tarefa não altera J1 #2, gates de licença Bybit #217, trading, VPS ou dados reais; PR/CI e merge a verificar.

## J3/PRE6 #208 — base única de entrada nos cenários condicionais (27/10/2026 UTC)

Novo gate de engenharia no módulo existente `synthetic_financial_scenarios.py`: um conjunto de alternativas STOP/TARGET/LIQUIDATION **da mesma posição** deve conservar quantidade, moeda sintética, horário/notional e taxa/slippage de **entrada**, sem confundir risco entre branches. Permite diferenças explícitas de saída. Regressões LONG/SHORT e de liquidação em `test_synthetic_financial_scenarios.py`, decisão D109. Branch `work/issue-208-j3-shared-position-branch-invariants`, PR/CI/revisão pendentes nesta etapa; nenhuma nova estratégia, backtest financeiro validado, rede ou ordens. J3 #208 permanece aberta; J1 #217 continua sem autorização comprovada de retenção real.

## J3/OFFLINE #208 — calendário de funding pré-saída coerente (27/10/2026 UTC)

Branch `work/issue-208-j3-shared-funding-calendar`, base `2e9e5f4b3dbd12ca2169e9c82da0d921194375f7`: inspeção de PRE6 encontrou possibilidade de omitir/alterar um settlement já ocorrido antes da saída mais cedo entre alternativas de uma mesma posição sintética. Gate D111 compara ID/hora/taxa/fonte/moeda/sinal sem fixar nocional path-dependent; permite eventos após a primeira saída só em ramos ainda abertos. Regressões LONG/SHORT, STOP/TARGET, liquidação, mutações e fronteira; CI, revisão e merge ainda sujeitos a confirmação. PRs #222/#223 independentes permanecem abertas com checks aprovados e bloqueio anterior de merge; não presumir integração. J3 #208, J1 #217 e trading real continuam abertos/bloqueados. R$0 adicional.

## J3/OFFLINE #208 — ramificações únicas por barreira (D112, 27/10/2026 UTC)

Na revisão da PR #224 foi identificada cobertura de PRE6 baseada só em igualdade de conjuntos, admitindo duplicar um nível atingido com `scenario_id` diferente. A branch existente `work/issue-208-j3-shared-funding-calendar` recebeu gate de cardinalidade + igualdade de barreiras e regressões LONG/SHORT, inclusive liquidação hipotética. Reapurar HEAD/CI antes de revisão e merge; PRs #222/#223 permanecem abertas com CI anterior aprovada. A contagem de ramos não significa probabilidade e o motor não é homologado para PnL real ou trading.

## J3 #208 — reconciliação documental D113 e requisito D77 (27/10/2026 UTC)

Revisão de consistência na PR #224: `VALIDATION_PLAN.md` ainda continha um critério D113 de aceitar funding fora da ordem, apesar da correção de CI exigir cronologia estrita PRE2; substituído pelo contrato efetivo. `STRATEGY_SPEC.md` ainda dizia que o produto mantém execução manual como requisito, apesar da decisão D77 estabelecer execução automática como objetivo futuro; corrigido para separar alvo automático de bloqueio de live atual. Não altera motor, testes, gates financeiros ou habilita ordens. A PR #224 continua sem merge, com CI a ser revalidada no novo SHA.

## J3/OFFLINE #208 — first-hit e gaps adversariais (27/10/2026 UTC)

Regressões PRE1 LONG/SHORT: a primeira vela com nível observado permanece a primeira mesmo que uma vela posterior toque todas as barreiras; gap favorável no OPEN só prova TARGET no OPEN, não ordena STOP/liquidação atingidos depois dentro da mesma vela; gap adverso STOP+liquidação no OPEN preserva ausência de prioridade e de fill. Exigir close_safety_ms na fronteira exata também nesses gaps. Não criar motor financeiro paralelo nem derivar preço de liquidação, PnL, mark, execução ou prioridade intrabar. Testes offline no SHA final; CI Linux/Windows/docs/Chrome obrigatória antes de merge.

## J3 #208 — bateria metamórfica financeira offline (27/10/2026)

Regressões de custos PRE2: funding positivo/negativo e zero LONG/SHORT com notionals assimétricos, antissimetria de sinal, aumento monotônico de fee/slippage, replay idempotente de eventos duplicados. PRE6: perdas de liquidação explicitamente assumidas com taxas maiores reduzindo net condicional, rejeição de preço de saída inventado e precisão Decimal do chamador (2/4/28/200). Todos os resultados permanecem hipotéticos; nenhuma fórmula de margem/liquidação de venue, feed, fill ou retorno OOS foi homologado. CI Linux/docs, Windows e Chrome/PAPER exigida no SHA exato.

## J3 #208 — invariância à permutação dos ramos PRE6 (27/10/2026)

Para três barreiras sintéticas TARGET/STOP/LIQ LONG e SHORT, permutar a ordem dos ramos não pode alterar custos ou net condicional de cada barreira nem atribuir probabilidade, prioridade intrabar ou fill. Uma mutação de slippage na entrada de apenas um ramo deve falhar em ambas as permutações. Sem validação de venue, margem, funding real, residual, OOS ou lucro. CI Linux/docs, Windows e Chrome/PAPER no SHA exato é gate obrigatório.


## J3 #208 — custos líquidos, margem abstrata e runner residual (27/10/2026 UTC)

Testes de regressão sobre contratos existentes: PRE6 LONG/SHORT com TARGET atingido e gross positivo (+20 unidades sintéticas), porém taxas e slippage adversos declarados de 600/600 e 10/10 bps podem tornar o net condicional NEGATIVO; nenhuma classificação de TARGET equivale a lucro ou fill. PRE3/J4 exercita matriz LONG/SHORT × alavancagem de pesquisa 1x/50x/200x × margem abstrata 1/3/5, com replay de 50/30/14, duplicação exata e runner final 6 invariantes; 50x NÃO converte margem em notional ou preço de liquidação. PRE4 combina LONG/SHORT × leverage × margem com step 2, mínimo de saída 2 e residual mínimo de 6 (compatível) versus 7 (incompatível), sem arredondar/autorizar ordens. Não há integração financeira de moeda/collateral/preço entre J3 e J4 nem prova de viabilidade em Binance/Bybit, resultados OOS ou PnL real. Checks Linux/docs, Windows e Chrome/PAPER exigidos para integração.



## J1/HIST #229 — fonte oficial Binance Vision e arquivo mensal exclusivamente offline (27/10/2026 UTC)

Fonte primária: [Binance public data README](https://github.com/binance/binance-public-data/blob/master/README.md) declara USD-M futures klines por /fapi/v1/klines, 12 colunas, volume BASE e volume de cotação, ZIP mensal e CHECKSUM. [Vision Dataset Terms v1.0 26/08/2026](https://github.com/binance/binance-public-data/blob/master/TERMS_AND_CONDITIONS.md) §§3.1-3.4/4.1-4.5 aplica CC BY-NC-SA 4.0 e pesquisa/backtest estritamente pessoal, não produtivo; proíbe execução live com dataset e exploração comercial, com outras condições de acesso/território ainda sujeitas à avaliação. Não confundir licença MIT do código-ferramenta do repositório com licença dos DATASETS. Não baixar nem usar como feed live com base nesta análise. O contrato `offline_vision_month.py` somente recebe bytes ZIP sintéticos fornecidos pelo chamador: nome exato BTCUSDT/USDT 1h YYYY-MM, CRC/zip, 1 CSV 12 colunas, SHA256 esperado, mês inteiro fechado, timestamp contínuo, limites contra ZIP bomb, parser Binance existente, resultado de pesquisa separado de `ClosedCandle` e flags de direitos/trading todas falsas. Hash fornecido pelo chamador prova integridade relativa, NÃO autenticidade de fornecedor. J1 #2 e J3 #4 continuam bloqueadas para histórico real, universo point-in-time e validação OOS. Piloto real dependerá de revisão dos termos vigentes, elegibilidade territorial e permissão do titular, sem contornar HTTP451 via troca de host.



## J1/WU55 #217 — elo funcional offline arquivo -> SQLite Bybit (27/10/2026)

Prioridade modificada apos encerrar #208 sinteticamente: reduzir friccao ate obter historico real legal, em vez de infinitas microbaterias J3. scripts/import_private_bybit_research.py entrega importacao de manifest+instrument+kline local POSIX 0600 para SQLiteBybitResearchStore ja existente, com 3 opt-ins explicitos, permissao 0700, auditor WU48, commit atomico, replay/quality, falha sem I/O se falta consentimento, zero HTTP e nenhum arquivo real usado. Testes offline simulam ate tres candles e replay entre sessoes; resultados nunca promovem ClosedCandle/Top50/J2/J3/ordens. FAQ oficial Bybit agora traz referencia primaria de semantica generica turnover/volume e recomendacao de cache; legal/API Terms atual continua inconclusivo. **Nao alterar rights_authorized=false, nao coletar dados reais retentivos nem executar na VPS sem gate especifico.** Issue #217 continua aberta para autorizacao legal de retenção; #196 ticker 24h necessita confirmacao endpoint-specific/real; J1 #2 e J3 #4 abertas. Testar PR SHA exato com jobs docs/windows-offline/Chrome-PAPER e conferir merge/nonprod antes de considerar entrega concluida. Nenhum custo, ordem, rede market ou deploy.



## J4/J5/AUTO #232 — kill-switch PAPER duravel, sem acesso a corretora (27/10/2026 UTC)

Em resposta a necessidade concreta D77 de supervisao, o operador local pode persistir pausa de novas OPEN no journal AUTO2 SQLite existente. O modulo paper_operator_kill_switch.py grava somente chave opcional versionada paper_operator_kill_switch_v1 em paper_order_meta (sem tabelas novas), com estado active, sequence CAS, instante UTC-ms, acao pause/resume, JSON canonico e SHA256 de integridade. Ausencia de chave em banco antigo significa estado nao pausado legado; chave malformada/inesperada e bloqueada pelos leitores strict. Hash NAO autentica operador nem protege contra adversario que pode escrever no SQLite.

**Fio causal unico:** SQLitePaperOrderJournal._reserve_open_risk_locked combina (OR) a pausa persistida lida DENTRO de BEGIN IMMEDIATE com a flag do PaperRiskObservation; nenhuma fixture antiga com kill_switch_active=False pode ignorar pausa gravada. O caminho J6 step_durable_offline_paper usa o mesmo metodo e continua mantendo cursor de eventos no mesmo commit, inclusive em negacao de entrada. O metodo legado reserve tambem recusa OPEN enquanto pausado. REDUCE_ONLY PAPER hipotetico segue permitido; a chave nao cancela ordens pendentes, nao instala stops nativos, nao encerra posicoes, nao atua em qualquer exchange e nao autoriza negociacao real.

**Uso LOCAL futuro com arquivo POSIX 0600 em pasta 0700 ja existente** (nao executado na VPS): python3 -m scripts.control_paper_kill_switch --journal /arquivo/privado/orders.sqlite --action status; para pausar: --action pause --expected-sequence N; para retomar: --action resume --expected-sequence N --confirm-paper-resume. O status publica apenas sequence, UTC-ms e paused/not_paused, com flags live sempre falsas. Alteracao usa CAS e troca de estado sequencial, exige horario monotono e confirmacao de resume, nao permite escrever se o arquivo estiver ausente, com permissoes incorretas ou apontando a symlink/hardlink. Nenhum endpoint HTTP, chave ou rotina automatica de live e introduzido.

**Limites:** Gate PAPER local, nao kill-switch financeiro de producao; so protege caminhos de reserva de ordens de fixture no journal correspondente. Nenhuma autonomia de UI web sobre o estado sem autenticacao; nenhum deploy, VPS, testnet, ordem real ou custo novo. Tests adversariais incluem reinicio, corrida de duas instancias, metadado adulterado, OPEN legacy, risco com fixture stale, REDUCE_ONLY, cursor duravel, arquivos POSIX, CLI e reabilitacao explicita. CI docs, Windows offline e Chrome/PAPER no SHA final e obrigatoria; J4 #5/J5 #6/J6 #7 permanecem abertas e J1 historico permanece bloqueada.



## J6/PRE3 #234 — batch automatico FINITO de pesquisa PAPER, sem ordens reais (27/10/2026 UTC)

Entrega: `crypto_intelligence_agent/offline_paper_batch.py` reutiliza PRE2-B `step_durable_offline_paper` e `recover_durable_offline_paper` (mesmo SQLite AUTO2 e seus contratos), nao cria segundo ledger/cursor. Recebe candles ClosedCandle exclusivamente `quality=synthetic_fixture`, observacoes de risco PAPEL explicitamente ficticias e alinhadas por candle, configuracao J2/limites e journals existentes. Valida TODA a serie/identidade/horario antes do primeiro write, processa no maximo 64 candles novos por chamada, registra por passo resultado PENDING/recusa/no-signal sem produzir FILL, em `BEGIN IMMEDIATE` existente, e recupera restart comparando integralmente hash do prefixo, estrategia, venue, lot e inventario das OPENs. Novamente sobre dados totalmente processados = nenhuma nova escrita. Prefixo alterado, historico curto, risco com venue/tempo errado, metadata ou OPEN inconsistente: fail closed. Crash entre passos deixa somente commits completos, que sao retomados de maneira auditavel. O kill-switch PAPER D116 bloqueia novas OPENs sem esconder motivos de recusa nem retroemitir sinais antigos apos resume.

Comando demonstravel: `python3 -m scripts.demo_durable_offline_paper_batch` ou com `--demonstrar-pausa`. Ele cria candles inventados e sqlite TEMP, executa automaticamente uma sequencia de barras, simula reinicializacao do processo mediante reabertura do mesmo journal, completa o restante, verifica reexecucao sem duplicidade e remove os arquivos ao terminar. A saida e resumo em portugues de contagens/flags; nenhum dado bruto de mercado, chave, arquivo real ou ordem. Esta demonstracao NAO e daemon, fonte em tempo real, live feed, fluxo testnet, estrategia validada, resultado financeiro, exchange-native stop ou permissão de usar 50x. Nenhum job/cron/deploy foi ativado; custo adicional R$0.

Tests: primeiras 5 barras, abertura PAPER ficticia na sexta, checkpoint/OPEN pendente, reinicio, 0 duplicatas, pausa persistida, resume sem recuperar trade passado, limitacao de batch, validacao de todas observacoes, escala Decimal, alteracao retroativa de prefixo, falha entre passos, CLI e ausencia de rede. Aceite restrito a CI Linux/docs, Windows-offline, Chrome/PAPER no SHA exato de PR #235 (HEAD 9ae1097a71d0541c5dc56c04e04abaab76b0ddfb, integrada em e09ec9f5c9d9bb264def3c744303e929c8b5c2f8; CI pré/pós 3/3 SUCCESS), e revisao. J6 #7 permanece sem homologacao por falta de J1 canônico/licenciado, feed prospectivo verdadeiro, reconciliacao financeira, monitoramento continuo e seguranca de ordens reais; D77 destino automatico permanece.



## J5/UI #236 — tela local somente leitura com estado persistente PAPER (27/10/2026 UTC)

Problema: o dashboard de demonstração J5 mostrava apenas duas posicoes sinteticas fabricadas e NAO permitia ver se o kill-switch D116 e o cursor J6 PRE3 estavam de fato persistidos no journal em uso. Sem mudar o dashboard anterior, adicionar `crypto_intelligence_agent/paper_operator_status.py` e `scripts/render_paper_operator_status.py` com CLI `python3 -m scripts.render_paper_operator_status --journal /privado/orders.sqlite [--format html|json] [--output /caminho/novo.html]`. O leitor usa `_read_database` SQLite `mode=ro`/`PRAGMA query_only`, verifica esquema, meta keys, digest de cursor, identidade/inventario de OPENs, recupera pausa `paper_operator_kill_switch_v1` e compara o numero de OPENs pendentes/UNKNOWN pelo replay do journal. Falha fechada se houver corrupcao, chave desconhecida, caminho ausente, incongruencia de contagem ou dados de origem inesperada. So mostra estado deste arquivo AUTO2; NAO consulta conta, corretora nem posicoes AUTO4, e nao prova stop instalado. Nenhum endpoint HTTP ou credencial.

A pagina HTML offline em PT-BR apresenta um cabeçalho visivel 'SOMENTE SIMULACAO', estado de pausa de NOVAS OPENs PAPER, sequencia/horario UTC, contador de candles ficticios processados, quantidade de OPENs locais e UNKNOWN que precisa reconciliar. Layout responsivo sem overflow concebido para viewport 280..390px; CSS inline, sem script, rede, formulario ou botao que sugira dar ordens. CLI pode exibir JSON estrito ou HTML, opcionalmente criar arquivo novo com modo exclusivo sem sobrescrever. Leitura nao altera SQLite. O usuario que precisar alterar a pausa usa o controle local previamente homologado #232, nao a pagina. Nao mencionar 'robô ativo em producao' quando a pausa esta desligada: os outros gates financeiros seguem obrigatorios.

Testes: journal vazio, cursor com 6 candles e OPEN PENDING, restart, pausa/resume, UNKNOWN, checksum/meta corrompidos, arquivo ausente, HTML estatico/viewport/sem links de rede, sem leaks de caminhos/valores, JSON tipado, output exclusivo e no-network. J5 #6 continua sem produto online ou automacao de mercados; J1 #2 e J6 #7 ainda bloqueadas para dados reais/monitoramento. Nenhum release, migração, trading, acesso de conta, nova despesa nem VPS. Patch revisto; PR #237 (HEAD d38b7f6bd085e9e7cd668b72464d00743d237ac2) integrada em 4cdf6a8c51bd33a186a60a958bb3093a4280957f; CI pré e pós merge 3/3 SUCCESS no SHA exato. Nenhum review independente registrado.



## Checkpoint operacional verificado — J6/PRE3 e J5/UI (27/10/2026 UTC)

**Repo:** leandrosilveiradepaula/crypto-intelligence-agent; branch `main` conferida no commit `4cdf6a8c51bd33a186a60a958bb3093a4280957f`; nenhuma PR aberta no instante da verificação anterior ao checkpoint. **J6/PRE3 issue #234 (closed):** PR #235 merged squash, HEAD revisado `9ae1097a71d0541c5dc56c04e04abaab76b0ddfb`, main resultante `e09ec9f5c9d9bb264def3c744303e929c8b5c2f8`; CI pré e pós merge (docs/Linux unittest, windows-offline, Chrome/PAPER) 3/3 SUCCESS. Recuperação de cursor de fixtures, 1..64 passos de lote, pausa D116, pending paper e idempotência são funções realmente entregues, mas não há feed de mercado nem ordem real. Primeiro job Linux falhou exclusivamente porque um teste novo esperava DataValidationError para candle duplicado; teste corrigido para MarketDataError e CI reexecutada verde.

**J5/UI issue #236 (closed):** PR #237 merged squash, HEAD revisado `d38b7f6bd085e9e7cd668b72464d00743d237ac2`, merge/main `4cdf6a8c51bd33a186a60a958bb3093a4280957f`; docs/Linux, windows-offline e Chrome/PAPER pré/pós 3/3 SUCCESS. Leitor de journal read-only e HTML/JSON mobile PT-BR de status do cursor/pausa/OPEN pendentes/UNKNOWN foram entregues e testados; não controla exchange, não é rede, release ou produto hospedado.

**BLOQUEIOS REAIS:** J1 issue #2 ainda aberta: direitos de dados para uso histórico/produção (#217, #48), unidade/identidade/ticker e cobertura top50 histórica (#196, #32, #36, #19) não homologadas; J3 #4 segue sem backtest financeiro com dados reais; J4 #5 e J5 #6 sem execução/monitoramento de broker homologado; J6 #7 sem paper prospectivo de feed autorizado. Evidências sintéticas não provam lucro, custo, volume confiável, funding ou liquidação. D77 define ALVO de entradas e saídas automáticas, mas não concede chave, live/testnet/ordens ou deploy.

**Próximo passo seguro e autorizado:** priorizar diligência primária de direitos e acesso para J1, usando documentação e verificações sem credenciais nem market GET não aprovado, ou componentes internos PAPER/J5 independentes. Nenhum scraping para contornar HTTP451, nova coleta histórica real em SQLite, credencial, negociação/testnet, deploy, migration de produção ou gasto adicional sem gates pertinentes. Não abrir novas mini-PRs J3 apenas para repetir variações de cenários sintéticos. Orçamento R$0. Em nova sessão, verificar `main`, issues e CI antes de agir; nenhum executor assíncrono ficou ativo.



## J1/HIST #239 — série histórica multi-mês somente offline (27/10/2026 UTC)

`crypto_intelligence_agent/offline_vision_series.py` recebe **2..24** objetos `OfflineVisionMonth` já inspecionados por `inspect_offline_vision_month`, e monta uma série de pesquisa de 1h contígua em UTC, incluindo virada dezembro/janeiro, fevereiro de ano bissexto, mês integral, OHLCV Decimal e limite explícito de memória. Recusa arquivo reordenado/duplicado, mês ausente, identidade/símbolo alterado, dados de futuro, timestamps internos forjados, OHLC/volume inválidos, hash e nomes não canônicos. O hash do manifesto é somente uma soma de identidades dos ZIPs **alegadas pelo chamador**, não uma assinatura de Binance nem um hash de bytes reautenticado. Saída imutável `OfflineVisionResearchSeries` distinta de `ClosedCandle`; nenhum fornecedor, licença, feed, TOP50 histórico, desempenho, lucro ou ordem é homologado. Não existe fetch de ZIP/HTTP, cron, armazenamento de dataset nem execução de mercado. Os testes usam objetos totalmente sintéticos. Binance Vision Dataset Terms v1.0 (26/08/2026) autoriza estudos históricos estritamente pessoais não produtivos sob condições, NÃO autoriza usar arquivos no bot live, onde as fontes e direitos devem ser independentes. Nenhuma captura, download, uso de dados reais, ordem ou gasto. Esse avanço habilita montagem cronológica futura de dados legalmente obtidos, não constitui backtest financeiro J3 ou gate J1 liberado. Gates continuam `dataset_rights_authorized=false`, `canonical_ohlcv_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. Issue #239 exige CI no SHA exato e merge não produtivo.


**J1/HIST #241 — auditor local multi-mês em desenvolvimento:** novo `scripts/audit_offline_vision_series.py` valida 2..24 ZIPs já disponíveis em diretório privado, hashes, meses e fechamento de candles, com JSON sanitizado. Tests sintéticos de cadeia completa e entrada hostil; nenhuma ingestão real, rede, licença, feed J2/J3, PnL ou ordem. Verificar PR, SHA e CI antes de concluir; J1 #2 e bloqueios de direitos persistem.


## J1/J3 #243 — diagnóstico mensal causal


Arquivos ZIP privados previamente obtidos sob termos aplicáveis podem ser inspecionados, sem rede, pelo comando `python3 -m scripts.audit_offline_vision_series --manifest /diretorio-privado/manifest.json --allow-personal-nonproduction-research --audit-directional-oos`. O módulo puro `vision_research_oos.py` reusa `assemble_offline_vision_months`, divide calendário em meses inteiros e seleciona **continuação ou reversão de retornos de fechamento** exclusivamente pelos resultados observados em meses ANTERIORES; a direção de referência majoritária também provém somente do treino. Para cada mês OOS retorna contagens de comparações ex-post do fechamento seguinte, sem preço, ativo ou informação de conta. Nenhum par cruza a fronteira de mês e retornos zero não geram acertos fictícios. Empates entre modelos produzem abstenção. Não há otimização dinâmica, simulação de entrada no fechamento, spread, fee, funding, liquidação, riscos de 50x, PnL ou desempenho financeiro aprovado.

A integridade estrutural e os hashes fornecidos pelo titular não autenticam provedor ou licença; o modo opcional não cria arquivos, não coleta mercados, não promove feed canônico ou execução, não calcula rentabilidade, não estabelece edge preditivo e não altera os bloqueios de direitos #217/#48, Top50 #2/#32 e J3 #4. `source_authenticated=false`, `dataset_rights_authorized=false`, `financial_backtest_approved=false`, `ready_for_trading=false`, `orders_sent=false`. Testes usam exclusivamente ZIPs sintéticos; CI Linux/Windows/Chrome e SHA exato exigidos para merge. Sem produção, custo, credenciais ou ordens.


## J1/WU56 #245 — contrato de inspeção offline

O módulo `bybit_research_series.py` lê um SQLite Bybit existente em `mode=ro` e `query_only`, verifica tabelas/metadados, hashes de páginas, integridade Decimal e continuidade UTC 1h, referência crypto-only declarada e base/quote consistente, retornando série congelada exclusivamente de pesquisa e hash determinístico de cabeçalhos. Dados não autenticados por hash continuam não autenticados. Não altera o banco, não coleta API, não entrega `ClosedCandle` canônico, ordens ou sinais. Uso somente em fixtures sintéticas até direitos e consentimento de retenção atestados. API Terms Bybit canônicos seguem insuficientemente verificáveis; recomendação de cache na FAQ não substitui licença de retenção/redistribuição. Rights #217/#48, Top50 #2/#32, ticker #196 e J3 #4 continuam bloqueados. Zero rede de mercado, credenciais, deploy, custo, migration ou trade. Testes Linux/Windows/Chrome/14 docs precisam passar no SHA exato para merge.


## D123 — Fonte de arquivos de trades públicos Bybit: pesquisa não significa licença live (28/10/2026 UTC)

Fonte identificada: Bybit official Docs https://bybit-exchange.github.io/docs/ encaminha histórico de market data e https://public.bybit.com/trading/BTCUSDT/ lista arquivos diários .csv.gz. Esses arquivos pertencem ao mercado Bybit, mas **não equivalem à API V5 candles** e trades não contêm por si só funding, mark/index, liquidação, contract point-in-time ou universo Top50. Uma tentativa de obter amostra oficial a partir deste ambiente falhou por DNS; portanto **não houve download real validado, cobertura real homologada nem schema CSV real verificado neste checkpoint**. O parser `bybit_public_trade_archive.py` é candidato estrito de esquema e somente testes sintéticos, não pode ser promovido a feed canônico. A documentação pública anuncia uso histórico para backtest, mas API Terms canônicos atuais e direitos de retenção/redistribuição/comercialização/live seguem não comprovados para o projeto; não presumir licença ampla. O uso permitido de pesquisa deve ser avaliado no escopo aplicável antes de baixar/armazenar. Não houve rede de mercado aprovada, arquivo persistido, dado privado, gasto, release ou ordem. J1 #2/#217, J3 #4 e #32 continuam abertas.


**Implementação de sonda one-shot:** `scripts/probe_bybit_public_trade_archive.py` só permite GET exato de `https://public.bybit.com/trading/BTCUSDT/BTCUSDT2020-03-25.csv.gz` quando flags `--allow-public-network --allow-one-public-archive-probe` estão ambas presentes. Limite 5 MB gzip/30 MB CSV, timeout 10s, nenhum redirect, proxy, retry, armazenamento ou credencial; relatório apenas contagens/UTC/digest, flags live/canonical/rights falsas. Workflow `bybit-public-archive-once.yml` **não executa em push/PR/cron**, apenas comentário exato de autor titular `/probe-bybit-archive-once-v1` na issue #247, main já integrada. CI usa transporte falso e gzip sintético. A fonte alternativa não muda as restrições jurídico-territoriais e o smoke pode falhar por formato, tamanho, licença ou rede; proibir tentativas de bypass. A descrição técnica de campos segue candidata, pendente de amostra oficial; este contrato falha fechado se surgirem colunas novas/arquivo real com outro esquema.


## D124 — J1/HIST #247 — primeiro arquivo de trades Bybit REAL verificado, sem retenção (28/10/2026 UTC)

**Execução comprovada:** workflow owner-only https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40613330522 (SUCCESS em 28/10/2026 01:09:47 UTC), proveniente da PR #248 integrada por squash na main `910a557f92a0aec15c5d82514a0f964d17d77bb8`. Foi realizada **uma única requisição GET** ao arquivo público da Bybit `https://public.bybit.com/trading/BTCUSDT/BTCUSDT2020-03-25.csv.gz`. O parser validou seu formato CSV gzip, 2.693 trades de BTCUSDT, 14 horas UTC distintas com negociações, primeiro timestamp `1585132572982`, último `1585180700064`, SHA-256 sobre o gzip obtido `cbca6933a8f0a11429661cfa93b04056055d776ee199209e8af9719ad2060a33`. Não há evidência de continuidade 24h neste primeiro dia parcial, nem cobertura de 50 ativos. O primeiro download tentado em outro ambiente falhara por DNS; esta execução no GitHub foi bem-sucedida. Bytes permaneceram em RAM transitória do runner, **nenhum dado bruto foi persistido ou publicado**. CI pré-merge Linux/docs/Windows #40612939369 SUCCESS, Chrome/PAPER #40612939237 SUCCESS. Nenhuma ordem, conta, segredo, deploy ou gasto.

**Limite de aceite:** isto comprova disponibilidade e esquema da amostra de 25/03/2020, não contrato/licença de retenção histórica ou redistribuição, dados comerciais, funding/mark/index/liquidação, histórico point-in-time Top50, viés sobrevivência ou resultados de estratégia. `dataset_rights_authorized_for_production=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `real_financial_backtest_approved=false`, `live_trading_authorized=false`. J1 #2 e Bybit rights #217 permanecem abertas. Próxima ação substantiva: separar direitos de pesquisa privada vs retenção longa/produção e validar série histórica contínua com origem, qualidade e custos correspondentes à venue. Nunca usar este smoke como autorização de trading real.


## D125 — J1/HIST #250 — continuidade estrita de sete arquivos diários (28/10/2026)

`bybit_archive_week.inspect_seven_daily_archives` reutiliza o parser offline Bybit validado por smoke real para aceitar **exatamente sete arquivos UTC diários consecutivos** BTCUSDT. O algoritmo exige dias sem duplicação/reordenação, valida cada CSV gzip sob limites preexistentes de bytes/linhas, soma trades e horas com transações, informa horas SEM transações separadamente e cria SHA-256 determinístico de recibos. Ausência de transações **não prova ausência de trades na venue**: horário sem trades fica lacuna de cobertura, nunca candle preenchido. O relatório não contém OHLC ou mercado bruto e não retém dados em disco. Testes são sintéticos; ainda não há semana real homologada. `rights_authorized=false`, `canonical_ohlcv_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`; nenhuma ordem, rede, implantação, migração ou custo. J1 #2 e direitos #217 continuam abertos. Próximo gate: amostra semanal efêmera e cobertura real com direitos vigentes verificados, depois OHLCV/custos/funding/mark antes de J3.


**Sondagem owner-only semanal preparada:** `scripts/probe_bybit_archive_week.py` realiza até 7 GETs sem credencial nem proxy/redirecionamento/retry de 2020-03-25 a 2020-03-31, todos de `https://public.bybit.com/trading/BTCUSDT/`, cada gzip limitado a 5 MB e 150 mil trades, com 10s de timeout, agregando somente contagens e digest; os bytes ficam somente em memória e não são enviados à UI, logs ou repo. A workflow `.github/workflows/bybit-public-archive-week.yml` requer comentário EXATO do owner na issue #250 e **não dispara em push, PR ou cron**. Um dia indisponível encerra sem buscar outro host. O recibo semanal é diagnóstico de dados reais, não licença, nem candles fechados, funding/mark, universo Top50, backtest ou ordem. Testes usam somente payload sintético/transport falso e gate permanece fechado. Executar apenas após CI/merge no SHA exato.


## D126 — Evidencia semanal real J1 #250

Execucao GitHub Actions `40620522744` SUCCESS, 28/10/2026 UTC: 7 GETs de BTCUSDT 25–31/03/2020; 54.677 trades, 158/168 horas com trades, 10 sem trades observados, um dia parcial; manifesto SHA256 `ffb13c6d46d539628b95ed645bd760fc4f8559604e0e2970ee3e3b5371e96b70`. Dados apenas em RAM efemera, sem persistencia ou ordens. Cobertura observada nao prova feed integral; direitos de retencao/live e backtest financeiro continuam nao aprovados. J1 #2 e rights #217 permanecem abertas.


**J1/HIST #253 — próximo contrato de pesquisa:** reconstrução trade-derived horária Decimal, microssegundos ordenados, 168 slots explícitos e flags de ambiguidades; relatório privado de qualidade sem preço, volume, símbolo nem retenção. Acesso real semanal D126 comprovado, porém backtest financeiro, licença de retenção e feed canônico continuam pendentes. PR e CI devem ser verificadas antes do aceite; dados de mercado reais não foram salvos e nenhuma negociação foi autorizada.


## D128 — J1/HIST #253 — reconstrução horária real efêmera (28/10/2026 UTC)

**Prova reproduzível:** [GitHub Actions #40624688974](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40624688974), job `hourly-quality` SUCCESS em 28/10/2026 03:05:48 UTC, `main` na execução `1e7ee14270b2bfd04b2700b1d662029b957a6128`. Sete GETs fixos do arquivo público Bybit BTCUSDT 25–31/03/2020, **54.677 trades**, 158 horas 1h com negociações observadas, 10 sem negociações observadas, 1 dia parcial. Entre 158 horas com trades, **145 têm fronteiras open/close não ambíguas dentro dos trades observados** e **13 têm ao menos uma fronteira com múltiplos preços no mesmo timestamp**. O código não preenche as 10 horas, nem cria open/close arbitrário nas 13 horas ambíguas. SHA-256 do manifesto de arquivos (não assinatura da Bybit): `ffb13c6d46d539628b95ed645bd760fc4f8559604e0e2970ee3e3b5371e96b70`. Bytes brutos e OHLC/volume derivados somente em RAM transitória; stdout sanitizado inclui exclusivamente contagens, flags e digest, **não** preço, volume, arquivo privado, credencial ou símbolo. `data_stored=false`, `orders_sent=false`, 7 solicitações GET, nenhuma negociação/deploy.

**Escopo do aceite:** comprova algoritmo sobre amostra pública real e controle das fronteiras, NÃO completude de transações intra-hora, identidade econômica histórica de contratos, fidelidade ao candle da corretora, marcação de funding/mark/index/liquidação, histórico Top50, direitos de retenção/distribuição/uso comercial, rentabilidade ou prontidão de produção. `rights_authorized=false`, `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. PR de código #254 (HEAD validado `c6067c06ce663cc82c1d86fee50ae14d80928b74`) integrada no SHA acima após CI pré-merge Linux/Windows/docs #40624482097 e Chrome/PAPER #40624482139, ambas SUCCESS. J1 #2 e direitos #217 permanecem abertas; próxima ação segura: investigação documental dos direitos e confronto com fontes independentes de OHLCV e metadados de contratos antes de validar backtests financeiros, sem ordens reais.


**J1/HIST #256 — validação contratual offline:** novo reconciliador de OHLC hourly trade-derived vs schema V5 linear e contagens de relações Decimal dos trades, com workflow owner-only de até sete GETs fixos. Comparação contra dados V5 reais ainda bloqueada por acesso/direitos e NÃO homologada. Sem armazenamento, ordens, custos adicionais ou promoção de sinais. Evidência de acesso semanal D126 e qualidade horária D128 preservadas; J1 #2 e rights #217 abertas.


## D130 — J1/HIST #256 — auditoria de relações numéricas em trades reais, sem promoção (28/10/2026 UTC)

**Execução comprovada**: [GitHub Actions #40629733622](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/40629733622), job `report-only` SUCCESS às **03:59:27 UTC**, SHA de código `04be5240db169344640e72bb313041e557171549` (PR #257). Uma única sondagem owner-only de **sete GETs** fixos ao arquivo público `trading/BTCUSDT` de **25 a 31/03/2020**: **54.677 negociações**, 158/168 horas com trades observados, 10 sem trades observados, 13 com fronteiras ambíguas, 1 dia parcial. O relatório observacional calculou `size == homeNotional` em **54.677/54.677** registros e `foreignNotional == price * homeNotional` em **54.677/54.677** registros; divergências numéricas observadas 0 em ambas relações. Reconciliado contra o mesmo manifesto SHA-256 `ffb13c6d46d539628b95ed645bd760fc4f8559604e0e2970ee3e3b5371e96b70` da D126/D128. **Dados e derivados apenas em RAM transitória**, `data_stored=false`, `orders_sent=false`, nenhum segredo, produção ou gasto.

**Limites:** estas duas igualdades aritméticas NÃO constituem validação de unidades econômicas históricas, especificação do contrato, fidelidade de execução, volume da API V5, direitos de retenção, top50 ou backtest. O reconciliador `bybit_trade_kline_reconciliation.py` foi aprovado em CI com **referência V5 sintética**; **não ocorreu comparação com um candle V5 real**, pois o endpoint anteriormente teve restrições e a licença vigente continua não comprovada. Proibido tentar contorno por proxy/host alternativo. `volume_units_verified=false`, `rights_authorized=false`, `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`. J1 #2 e direitos #217 permanecem abertos. Próxima ação: comprovação independente de direitos e acesso legítimo a referência histórica da mesma venue/contrato, verificação point-in-time de metadados, depois expansão e J3 financeira — sem ordens reais.


**J1 #259 — pipeline mensal offline Binance Vision:** adicionada conferência opcional de sidecars ZIP.CHECKSUM locais, reaproveitando parser/replay existentes; não é novo feed. Direitos já documentados D114, reconfirmados D131: datasets CC BY-NC-SA somente pesquisa não produtiva e proibição de trading live (§4.2). Sem download real, ordens, custos ou deploy. J1 #2 e rights #217 abertas até histórico licenciado e venue validada; testes e CI necessários para aceite.

## J1/D132 — evidencia primaria de direitos Bybit e alerta de identidade 2020 (28/10/2026)

Checkpoint sincronizado: PR #260 integrada, issue #259 encerrada e `main=390ce4a34100b87cbb0790c2363e8a19d18066e1` na abertura desta unidade. CI #40631665959/#40631665982 (HEAD pre-merge) e #40631860169/#40631860194 (HEAD pos-merge) verificadas SUCCESS; 0 PRs abertas nesse instante. Progresso documental: PDF oficial Bybit de 7 paginas efetivamente lido (regras para APIs e Service Data), mas a pagina canonica recente nao exibiu texto integral, e a aplicabilidade dos termos a arquivos publicos de trades nao foi comprovada. Exemplo de `launchTime` BTCUSDT de 30/03/2020 nao prova identidade historica dos trades reais observados desde 25/03/2020; exige registro point-in-time. Matriz de fontes oficiais para Kline/Mark/Index/Funding atualizada sem GET. Nenhum dado novo coletado, codigo alterado, ordem, custo ou release. J1 #2/#217 abertas; todos os gates de dados canônicos, direitos, backtest financeiro e live permanecem falsos. Detalhes D132 / PROVIDER_RIGHTS / J1_SOURCE_GATES.


## J6/PRE7 #266 — matriz de recuperacao PAPER com evidencia de replay (28/10/2026)

Unidade coesa: utilizar o replay duravel sintetico AUTO2 e o journal AUTO4 para cobrir sem cursor, cursor sem OPEN, OPEN pendente/UNKNOWN, FILL orfao, hipotese de posicao, REDUCE_ONLY parcial e total, runner residual, kill-switch e dados corrompidos. A API `inspect_local_paper_recovery_status` passa a comparar duas leituras read-only de cada diagnostico; qualquer divergencia observada retorna UNVERIFIED. A comparacao nao prova atomicidade entre bancos nem elimina races nao observadas. CLI preserva apenas JSON sanitizado e os gates `new_open_authorized=false`, `native_stop_verified=false`, `live_trading_authorized=false`. Issue #266; entrega sujeita a CI Linux/Windows/Chrome, revisao e merge no SHA exato. Sem ordens, mercado real, deploy ou dados autorizados de J1.


## J5/J6/PRE8 #268 — visualizacao estatica de recuperacao PAPER no celular (28/10/2026)

O diagnostico multi-journal PRE7 ganha opcao CLI HTML PT-BR com aviso de estado e gates de seguranca sempre negados, mantendo JSON anterior intacto. Documentos gerados apenas localmente: sem frontend remoto, autenticacao, servidor, JavaScript ou botao de negociacao. QA Chrome das seis dimensoes existentes para tres estados diagnosticos, testes de output exclusivo, sanitizacao e regressao de replay verdadeiro. Aceite sujeito a 3 checks de CI e merge SHA exato; o painel nao e produto pronto/live, backtest financeiro, venue ou dados legitimamente homologados.


## J5/J6/PRE9 #270 — painel de operador PAPER com posições explicitamente selecionadas (28/10/2026 UTC)

Base de código: `main=9e4a33e5961fdcd725237faccb5a028437364f92` antes da issue #270 (PR #269 integrada, CI pós-merge Linux/Windows/Chrome aprovada; zero PRs abertas). Unidade ativa `work/issue-270-j5-operator-overview`: composição read-only dos diagnósticos AUTO2/AUTO4 com posições AUTO4 apontadas via `--position-id` na CLI existente `scripts.inspect_paper_recovery`; nenhuma listagem automática ou soma entre símbolos, nenhum novo schema SQLite. O JSON sem seleção continua exatamente como PRE8; seleção gera objeto `paper_operator_overview_v1` e HTML insere cartões já suportados pelo renderizador de múltiplas posições, com aviso explícito de recorte parcial e sem autorização de ordens.

Aceite requerido: teste E2E de cursor, FILL hipotético, estado BLOCKED, runner, saída encerrada, mudança entre consultas, corrupção/IDs inválidos, CLI JSON/HTML sem vazamento de caminhos, export exclusivo e proibição de rede; QA Chrome da página unificada em seis larguras, além das três condições anteriores. Validar Python/docs Linux, Windows e browser Chrome, revisar SHA exato, integrar somente com CI verde e verificar pós-merge. Não autorizar negociações ou deploy; J1 #2/#217, J3 e J6 #7 continuam independentes e bloqueadas conforme seus aceites.


## J6/PRE10 #272 — alertas locais de mudança PAPER sem motor real (28/10/2026 UTC)

Checkpoint anterior verificado: PR #271/#270 encerradas, `main=a9c1412427db9791ff1a66417768ab5a4a73c3aa`; CI pós-merge Linux/docs/Windows e Chrome em SUCCESS. Próxima unidade autorizada #272 na branch `work/issue-272-j6-observer-alerts`: reusar inspectores PRE7/PRE9 e sua página estática para observar 1..16 amostras em sequência MANUAL, detectar mudança de estado e saldos de posições selecionadas sem divulgar saldos, e evitar alertas repetidos. Exigir saída sanitizada, alerta CRITICAL para UNVERIFIED, nenhum falso sinal de segurança/execução e no máximo 60s de atraso programado por execução. Nenhum daemon, cron, push, ordem, mercado real, PnL ou deploy. QA Chrome adiciona cenário de timeline às dimensões existentes, testes e CI com SHA exato; aceite e integração só após revisão e gates verdes. J1 #2/#217, J3 #4, J5 #6 e J6 #7 seguem abertas.


## J1/WU56 #274 — auditoria de integridade do armazenamento Bybit sob concorrência (28/10/2026 UTC)

A próxima correção da J1 foi escolhida por defeito concreto e reproduzível, não por novo protótipo de rede: `quality_report` no SQLite isolado Bybit contava candles e validava páginas em transações distintas e podia apresentar evidências misturadas sob escritor concorrente. WU56 centraliza todas as leituras de qualidade e replay em um único snapshot estritamente read-only (`mode=ro`), reutiliza o mesmo validador de página, verifica schema, origem, foreign keys, digest e valores econômicos exatos e mantém diagnóstico explícito de lacunas. Testes devem demonstrar que o escritor WAL não é bloqueado e o relatório antigo não incorpora página nova parcialmente. Não alterar SQLite canônico, ingestão real, sinais, negociação ou direitos.

**Documentos primários revisados:** o FAQ Bybit API recomenda cache/banco local por resiliência, mas isto não substitui os API Terms aplicáveis; PDF oficial hospedado pela Bybit restringe revenda/exploração comercial e não prova licença geral de arquivo histórico; página canônica não expôs texto integral atual. Logo `rights_authorized=false`, `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`. J1 #2 e #217 não são homologadas. Issue #274 / branch `work/issue-274-j1-bybit-snapshot-quality`. Aceite exige CI Linux/docs, Windows e Chrome, revisão de diff/head SHA, merge sem produção e CI pós-merge com evidências vinculadas.


## J1/WU57 #276 — integridade uniforme do replay privado Bybit (28/10/2026 UTC)

Nova unidade após a WU56/PR #275, base `main=e9fd81ac98e4ebe9d36105188ac91ca4ca0d2b16`. O auditor de séries `bybit_research_series.inspect_existing_bybit_research_series` passa a reutilizar o mesmo validador estrito de páginas já empregado por `replay_page` e `quality_report`, dentro do próprio snapshot `mode=ro` existente. Também exige `PRAGMA foreign_key_check` para recusar dados órfãos; entradas com SHA de metadados sinteticamente falsificado não podem passar somente por contiguidade e hash dos headers. Testes de WAL concorrente, duas páginas, hash inválido e órfãos exigidos. Sem expansão de endpoints, ingestão de mercado, informações reais, canonização, ordens ou produção.

J1 #2 e direitos #217 continuam bloqueados; sucesso em fixture somente significa integridade técnica de pesquisa, não direitos, origem, funding, universo histórico Top50 ou retorno financeiro. Issue #276, branch `work/issue-276-j1-bybit-series-reuse`. Gate de aceite: CI Linux/docs, Windows e Chrome no SHA exato, revisão do diff, merge sem produção e checagens pós-merge documentadas.


## J4/J3/PRE11 #278 — pré-voo de margem e alavancagem PAPER somente offline (28/10/2026 UTC)

O contrato `paper_margin_preflight` conecta os existentes `PaperOrderIntent`, `SyntheticLeverageSettings`, `PaperRiskLimits` e `PaperRiskObservation` a uma fixture linear de Binance USD-M/Bybit V5. Inspeciona entrada OPEN apenas em simulação: igualdade exata de margem em quote × alavancagem com quantidade base × mark fictício, cap de alavancagem, step de quantidade, mínimo de quantidade/notional e teto de notional, validade temporal e precedência do kill-switch/UNKNOWN/RiskGate. Sem arredondamento silencioso ou conversão USDC/USDT/USD. Inclui regressões de margens exemplificativas 1/5 em 50x. O tick da fixture é metadado e não executa preço limite. Função não está conectada à reserva AUTO7, pois ainda faltam regras reais de venue, conta/mark e ledger de margem por posição.

**Não promove** dados J1, contrato da corretora, backtest financeiro ou operações reais. Issue #278, branch `work/issue-278-j4-margin-open-preflight`; gates: Linux/docs, Windows e Chrome verdes no SHA exato, revisar diff, squash merge sem deploy e confirmar CI pós-merge. J1 #2/#217, J3 #4, J4 #5 e J6 #7 abertas. Direitos de retenção histórica Bybit seguem pendentes de comprovação externa conforme comentário novo de #217; nenhum GET real ou custo adicional.


## J4/J6/PRE12 #280 — pré-voo de margem incorporado opcionalmente a OPEN causal PAPER (28/10/2026 UTC)

Depois da #278/PR #279 integrada (`main=022bbc1ea5e3ce65fad8bd3bbfe22ed3df0a79e0`, CI pós-merge Linux/Windows/Chrome verde), o mesmo preflight de margem 50x/lote/notional será acionável por `margin_preflight=PaperMarginPreflightRequest(...)` no fluxo `prepare_causal_paper_open` / `reserve_causal_paper_open`. Sem solicitação, comportamento anterior intacto e nenhuma aprovação implícita de margem. Com solicitação, negar incompatibilidades antes de transação AUTO2; quando compatível, ainda reexecutar health e RiskGate existentes sob lock. Snapshot `CausalPaperOpening.margin_assessment` é apenas em memória, não posição persistida; nenhuma nova OPEN real e nenhuma mudança REDUCE_ONLY. Regressões com journal SQLite sintético, 1/5 USDT, 50x/20x, kill-switch/UNKNOWN, pausa, double-open, contrato cruzado, no-signal e no-network.

**Gates:** CI Linux/docs/Windows/Chrome e revisão SHA; merge squash apenas se 3 checks verdes, verificar pós-merge e registrar issue #280. J1 #2/#217, J3 #4, J4 #5 e J6 #7 seguem abertas. Não implementar preço real, funding, stop, exposição de conta, deploy ou ordens.


## J4/AUTO9 #282 — recibo versionado de margem na mesma transação OPEN PAPER (28/10/2026 UTC)

`PaperMarginIntentReceipt` com versão `paper-margin-intent-v1` grava, opcionalmente, a configuração de margem quote/50x e notional hipotético no mesmo commit SQLite da OPEN AUTO2. Vincula a configuração ao SHA256 da intenção completa e preserva entrada PENDING sem inventar FILL. Novo leitor read-only `read_margin_receipt` realiza inspeção estrita de schema/meta, vínculo causal e dados exatos, com fail-closed de órfãos, duplicações/corrupção; retorno `None` para legacy sem opt-in significa **configuração não verificada**. Atualizar configuração global não reescreve recibos anteriores.

**Não** grava colateral ou alavancagem efetiva na posição AUTO4, não prova exchange, não homologa J1/J3/J4/J6 nem conecta API real. Issue #282, branch `work/issue-282-j4-atomic-margin-receipt`; próxima WU independente deverá vincular receipt à posição confirmada sem supor cross-file atomicity. Exigir CI Linux/docs, Windows, Chrome e pós-merge no SHA exato, revisão/merge seguro sem deploy. Bloqueio direitos históricos Bybit #217 inalterado; custo adicional R$ 0,00.


## J4/AUTO10 #284 — recibo 50x de OPEN incorporado à posição PAPER confirmada (28/10/2026 UTC)

Depois da PR #283/issue #282 (`main=b4aa10e178ca16d091be2f4b187b98831ba39d7f`, CI pós-merge verde), a criação opcional de posição AUTO4 com `opening_order_path` exige leitura RO do OPEN completo AUTO2 e importa seu recibo de margem/alavancagem somente se o replay terminal contiver **FILL positivo**. `PaperPositionBalance` expõe leverage/margem quote **solicitados**, não colateral real ou resultado. O payload antigo permanece imutável sem envelope; nenhuma migration. Auditoria cruzada `inspect_paper_position` e `paper_open_health` recusa receipt ausente num lado, falsificado ou inconsistente; saúde retorna UNKNOWN e bloqueia novas OPENs. O bundle de testes adversariais cobre reinício, parcial cancelada, saídas, no-network e corrupção re-hash.

**Issue #284**, branch `work/issue-284-j4-filled-position-margin-binding`. Aceite exige CI Linux/docs, Windows e Chrome verdes no SHA exato, revisão de diff, merge sem produção e pós-merge + evidências. Ainda faltam marcações reais de margem/alavancagem/funding/stop/fees/liquidação, J1 #2/rights #217 e J3 #4/J4 #5/J6 #7. Sem ordens, mercado real, credenciais, gasto ou deploy.


## J5/PRE13 #286 — exibição móvel conservadora de margem/leverage solicitados (28/10/2026 UTC)

Após #282/#284 e seus gates integrados, a leitura individual e múltipla de posições PAPER exibe os parâmetros solicitados presentes no recibo versionado, sem confundi-los com margem real aceita pela exchange. JSON v1 mantém `margin_intent_requested` allowlisted (ou `null` em posição legacy), e HTML mostra o valor 50x/5 USDT somente se registrado; “não registrada” caso contrário. Sem preço, notional, saldo, PnL, conversão entre moedas ou posição live. Testes Python e Chrome para seleção mista, ausência de rede, CSP e tamanhos mobile; revisão SHA/CI antes de merge. Issue #286, branch `work/issue-286-j5-paper-margin-mobile`. Homologações J1/J3/J4/J5/J6 ainda dependem de dados/venue/financeiro reais e gates humanos.


## J5/PRE13 #286 — configuração de margem/alavancagem solicitadas visível em telas PAPER (28/10/2026 UTC)

Após WU #284/PR #285 integrada (`main=106ebd5f14ed289238124ede56a30c232671d51a`, CI pré/pós-merge Linux/Windows/Chrome SUCCESS), a UI read-only PT-BR de posição individual e cartões de múltiplas posições passa a mostrar margem e leverage **solicitados** no recibo `opening_margin_intent_v1`, apenas de fixtures PAPER. Campos de JSON estritamente permitidos, flags de moeda e venue não verificadas; não exportar mark, PnL, saldo ou notional, não somar quotes, nem converter USD. Registros legados exibem “Não registrada”, não 50x por padrão. A visualização cross-file opcional só diz conferida se AUTO2/AUTO4 realmente comparados com D142; CSP bloqueia scripts/rede, layout responsivo e acesso por teclado mantidos.

Issue #286, branch `work/issue-286-j5-paper-margin-mobile`. Gate: testes offline de JSON/HTML, negativos/legado/CSP, Chrome nas seis larguras, CI Linux/docs, Windows, revisão do diff no SHA exato, squash merge sem produção e CI pós-merge. J1 #2/#217, J3 #4, J4 #5, J6 #7 abertas; nada autoriza mercado ou ordens reais.


## J5/J6/PRE14 #288 — seleção PAPER com crosscheck local opt-in (28/10/2026 UTC)

A PR #287/#286 foi integrada em `90830b2497e82a9a8c91e5660edbbffc05a690a6` com checks pré e pós-merge verdes. A branch `work/issue-288-j5-multi-paper-crosscheck` estende o leitor multiposição com conferência facultativa do AUTO2 e sinalização explícita de proveniência no mobile. Sem crosscheck o comportamento legado persiste. A conferência é all-or-nothing, estritamente local e sem atomicidade entre bancos; não autentica exchange. Aceite depende de CI Linux/docs/Windows/Chrome e SHA revisado antes do merge sem produção. J1 #2/#217, J3 #4, J4 #5, J5 #6 e J6 #7 permanecem abertas.


## J3/PRE15 #290 — faixa condicional de risco de margem em fixtures (28/10/2026 UTC)

Base `main=57eec4553af9df94f42469c0e31fa7ca87bd4bcb` após #288/#289 integrada e CI pós-merge verde, sem PRs abertas no início. Branch `work/issue-290-j3-adverse-margin-envelope`. Implementação de resultado condicional pior/melhor sobre margem fictícia em 50x e revalidação de aumento adverso de fees/slippage por PRE6, testes de precisão/ausência de FX e limites. Gatilho de possível perda acima da margem é APENAS cenário assumido, não equação de liquidação; não há backtest financeiro real ou ordem. Gates de CI Linux/Windows/Chrome e revisão SHA antes de merge sem deploy; J1 #2/#217, J3 #4, J4 #5, J6 #7 seguem abertas.


## J3/PRE15-B #290 — ligação de envelopes com PRE7/OOS (28/10/2026 UTC)

Após PR #291 integrada em `main=676ac1582493f97d1ec2ca4aa6578d053ccc2659`, branch `work/issue-290-j3-oos-margin-audit` acrescenta auditoria causal dos eventos com resultados condicionais: requer margem e choque por candidato e revalida PRE6 contra o resultado PRE7 exato. Eventos abstidos continuam sem resultado; nenhum lucro, perda financeira real ou liquidação de exchange. Exigir CI Linux/Windows/Chrome, revisão SHA, merge seguro e pós-merge. J3 #4 permanece não homologada.


## J3/PRE16 #293 — replay causal de mark/funding/manutenção (28/10/2026 UTC)

Verificado `main=4576ebcab57a6b7dce9f4b5fdbf44824ce298cce` após duas PRs #291/#292 integradas e CI verde; nenhuma PR aberta no começo. Issue #293 e branch `work/issue-293-j3-temporal-mark-replay`: motor financeiro sintético de posição única, mark/trade distintos, manutenção hipotética, funding e custos PRE2, precedência de liquidação, gatilhos de STOP/TARGET sem inferência de OHLC. Testes adversariais e D146/arquitetura/validação. Gate para integração: CI Linux/Windows/Chrome e revisão SHA exato, squash sem produção, pós-merge. Nenhuma ordem real; J1 #2/#217, J3 #4 e J6 #7 abertas.


## J3/PRE17 #295 — coestresse, exposição e concentração em carteiras fictícias (28/10/2026 UTC)

Base verificada `main=8127c77f3abfa353bb98d2346fe15856bffcc7f7` (issue #293/PR #294 integrada com CI pós-merge verde); nenhuma PR aberta antes deste bloco. Issue #295 e branch `work/issue-295-j3-portfolio-mark-risk`. Novo agregador de 2..16 posições de fixture em relógio comum que reutiliza PRE16, contém risco bruto/assinado, margem/equity/maintenance de buckets isolados, concentração e marks adversos simultâneos. Não produz PnL de carteira, correlação estatística nem fórmula de cross margin. Gates: CI pré-merge Linux/Windows/Chrome, SHA revisado, squash sem produção, CI pós-merge e evidência em issue; J1 #2/#217, J3 #4 e J6 #7 abertas.


## J1/HIST #297 — aquisição controlada do primeiro histórico privado (28/10/2026 UTC)

Fonte de verdade inicial `main=d96691aaff1ece7fec8f2d1fbae8e210be21f25f`, zero PRs abertas; issue #297 e branch `work/issue-297-j1-private-vision-capture`. Rota escolhida **para pesquisa, não trading**: termos Binance Vision CC BY-NC-SA v1.0/26-08-2026 concedem backtest pessoal não produtivo, vedam datasets para execução live. Entregue CLI owner-only para 2 meses contíguos BTCUSDT USDT-M 1h, com 4 GETs ao host fixo (ZIP+checksum), sem retry/redirect/proxy e sem dados de mercado em log, staging privado condicionado a 4 opt-ins. CI somente com fake transporte e ZIPs sintéticos; nenhum download real, aceite contratual, criação de arquivo em VPS ou alteração de release. J1 #2 e Bybit rights #217 abertas. Próxima ação após CI/merge: execução owner-only somente com aceite pessoal de termos, território e acesso a diretório privado; reportar contagem e checksum sanitizados. Dados nunca para live.


## J1/HIST #299 — aceite de termos e correção de segurança de captura (28/10/2026)

Titular manifestou 'Li e aceito' para termos Binance Vision de pesquisa pessoal não produtiva. O ambiente ChatGPT atual não oferece SSH/shell na VPS; não inventar arquivo retido ou origem real. PR de correção da captura #298: limpeza agora só remove diretório criado pela própria execução (protege concorrente). Manifesto last-write, sem alegar transação atômica. Ainda requer confirmação territorial/acesso e execução owner-only na VPS, nunca no GitHub Actions; nenhum dataset para live (Vision §4.2). J1 #2, Bybit #217 abertas.


## J1/HIST #301 — segurança da primeira retenção de histórico (28/10/2026)

Base `main=ef3893334c690e7f1025e6066bc6a8e2eca3e910` após #300 integrada e pós-merge Linux/Windows/Chrome aprovados, zero PRs abertas na abertura. Issue #301 / branch `work/issue-301-j1-vision-real-archive-readiness`: header Vision exato opcional; estágio privado temporário, reauditoria de disco e publicação Linux atômica sem substituição. Não há acesso SSH ao VPS nem coleta real verificada nesta sessão, embora licença para pesquisa pessoal não produtiva tenha sido aceita pelo titular. J1 #2 e Bybit #217 continuam abertas; dados não são autorizados para trading live, sem deploy ou custo.


## J1/HIST #303 — falha real de header Vision identificada em SSH (28/10/2026 UTC)

Main verificada em 1a73bf7e34bee89b182555bb0151e623dcf446eb antes da branch work/issue-303-j1-vision-observed-header, com zero PRs abertas. A execução SSH do titular localizou DataValidationError em VALIDACAO_CSV no ZIP de agosto, após GET e SHA: aliases nominais curtos, não dados inválidos comprovados. Issue #303 corrige o parser de headers exatos, com regressões sintéticas e fluxo de 1.464 candles via fake HTTP. Nenhuma captura real publicada. Gates CI Linux/docs, Windows e Chrome e revisão do SHA; merge seguro sem deploy. J1 #2 e Bybit #217 seguem abertas e trading live não está autorizado.


## J1/HIST — primeira captura privada real BTCUSDT 1h (28/10/2026 UTC) — bloqueio de primeira retenção superado

**Marco comprovado por duas saídas JSON de SSH fornecidas pelo titular:** código `46e394462b2e3141f675225c5bd1c682ec7384ec`, Binance Vision BTCUSDT USD-M 1h, agosto e setembro 2026, `archive_count=2`, `closed_candle_count=1464`, `data_stored_locally=true`, `network_requests=4`. Auditoria local read-only passou com os mesmos 1.464 candles, 2 sidecars e digest de manifesto `9f6a43b32573fe1aa5e80b2cf9d696d998e4d93850f9a02bcfd1397284af87a0` igual ao da captura. Intervalo [2026-08-01, 2026-10-01) UTC, sem lacunas pela validação mensal. Não foi executada verificação SSH direta pelas ferramentas do chat; são evidências produzidas pelo operador na VPS. O campo `data_stored=false` da **auditoria** significa que ela não gerou escrita adicional.

**Avanço:** primeira aquisição e retenção privada de histórico real de pesquisa **resolvida**; não voltar a alegar ausência completa de histórico local. **J1 #2 permanece aberta:** Top50 ponto-no-tempo, direitos de uso live, fonte canônica, qualidade multiativo/prospectiva e integração end-to-end não estão aceitos. `source_authenticated=false`, `canonical_ohlcv_approved=false`, `historical_top50_approved=false`, `financial_backtest_approved=false`, `live_trading_authorized=false`; nenhum trade, deploy ou gasto. Bybit rights #217 ainda aberta. Evidência operacional: issue #2.


## J1/PIT1 #306 — auditor multiativo e ranking temporal local (28/10/2026 UTC)

Base real conferida `main=f6520595d73927d458ae8662152d5e12b0e8eaa7`, zero PRs abertas. A primeira captura privada real BTCUSDT 1h de ago/set 2026 foi documentada por PR #305 e issue #2, com 1.464 candles, dois sidecars e digest de manifesto igual; não repetir download. Issue #306 / branch `work/issue-306-j1-vision-multiasset-pit`: módulo puro que ordena 2..50 séries alinhadas pela soma de 24h de volume quote USDT **até antes da decisão**, e CLI read-only que verifica manifestos locais de 1..50 ativos, com relatório agregado sem vazamento. Registro positivo de identidade/listagem retroativa, cobertura Top50 histórica, USD comparável, feed canônico e direitos live ainda não comprovados. Gates Linux/docs Windows Chrome no SHA, squash sem deploy, pós-merge e evidência; J1 #2, #32, #196, Bybit rights #217 continuam abertas.


## J1/EXIT #308 — reorientação para integração completa, sem bloqueio documental artificial

Product Owner exigiu J1 com fim definido e apontou que FAQ Bybit recomenda cache/banco local. Orientação oficial confirmada e aceita: desenvolver/validar coleta, armazenamento e replay privado, sem exigir prova de autorização de redistribuição comercial para testes offline. Gate de uso live e de acesso regional continua separado. Base `main=cb476487bb54a5e74f3c8b5cc2efbf36c51c8a5d`, zero PRs abertas ao iniciar. Issue #308 une instrumento paginado completo + ranking pelas últimas 24 velas fechadas com QUOTE USDT documentado + snapshots PIT imutáveis no SQLite privado já existente + teste E2E sintético com 720 velas por ativo/replay. A única captura REAL até este checkpoint continua BTCUSDT Vision 1464 velas 1h, permitida apenas pesquisa pessoal não produtiva. Bybit real 30d multiativo/Top50/aquisições horárias na VPS **ainda não comprovados**. Não encerrar #2 por testes sintéticos.


## J1 #310 — primeira prova VPS interrompida em validacao de instrumentos (29/10/2026 UTC)

Titular executou owner-only na VPS o codigo da PR #311, `main=b669dce6929326ee51d7e383c61db8cdbbd2bca8`. Saida sanitizada: `status=instrument_registry_or_pagination_rejected`, `partial_data_may_remain=true`, `marketwide_top50_verified=false`, `orders_sent=false`. A validacao falhou dentro do scan ANTES da chamada de criacao do banco, portanto nao ha evidencia de persistencia dessa tentativa; nao repetir a mesma coleta. Correcao de contrato/observabilidade em desenvolvimento: relogio por resposta, jitter de servidor limitado, exemplo oficial sem campos TradFi opcionais, categorias de erro sanitizadas e testes adversariais. Sem GET novo por esta revisao. J1 #2 ainda nao homologada.


## J1/EXIT #310 — resultado real após PRs #312/#313 e correção da filtragem (29/10/2026 UTC)

No SSH sob `cia-probe`, `main=b115a760859b50d1d2462b6bf90975815604829c`: 24 testes offline (5+4+15) aprovados. Resposta do coletor real: `instrument_scan_duplicate_instrument`, com `marketwide_top50_verified=false` e `orders_sent=false`. O scan não chega à criação do SQLite. O diagnóstico atual não distingue símbolo malformado de duplicado, pois a mensagem interna antiga agrupava ambas as causas. **Não presumir duplicata real da Bybit.**

Branch de correção de escopo contida na #310: permitir contratos lineares não elegíveis (futuros de vencimento, USDC, TradFi e bases desconhecidas) sem aplicar a eles o regex estrito dos perpétuos cripto, enquanto duplicata de perpétuo revisado ou identidade insegura continuam falhas. Adicionar testes regressivos, CI Linux/Windows/Chrome, revisão, merge e CI pós-merge antes da próxima captura. J1 #2 aberta; o histórico Bybit real de 30 dias, duas atualizações e universo Top50 continuam sem prova.


## J1/EXIT #310 — falha Bybit após longa execução e preservação do progresso privado (29/10/2026 UTC)

Em `main=ecc3b74707493a3114051aac155df81e57968945` o titular informou 30 testes locais aprovados (5 + 5 + 4 + 16). A captura foi iniciada por volta de 11h25 UTC, permaneceu em execução durante a espera horária e mais tarde retornou `status=provider_ret_code_failure_no_retry`, com `partial_data_may_remain=true`; o stdout não permite comprovar qual endpoint/retCode falhou, nem afirmar quantidade gravada. Como o script grava páginas e PIT antes de aguardar as horas, preservar banco privado e **auditar sem rede antes de qualquer repetição**.

Uma entrega coerente na issue #310 disponibiliza relatório estritamente read-only do SQLite (schema, digests, contiguidade, 720h, snapshots) e detecção controlada do erro de API. Próximo passo depois de CI/merge e um SSH de auditoria: decidir com evidência se deve aproveitar a base existente, corrigir parâmetro, respeitar limite ou refazer somente lacunas. Sem download ou ordem real nesta entrega. Universo real Top50 e homologação J1 #2 ainda não demonstrados.


## J1 #310 — amostra Bybit real 30d salva, próxima entrega é RETOMADA (29/10/2026 UTC)

**Evidência histórica concluída:** o titular rodou na VPS a auditoria read-only da PR #315 no SHA `008c810c800526bb302d9f2a5e8c30f612ae1787`. JSON confirmou 2 ativos elegíveis da amostra, 720 velas 1h fechadas por ativo, 1440 candles, 20 páginas, 1 snapshot PIT, SQLite íntegro, replay e cobertura completa. Decisão horária PIT inicial: 2026-10-29T11:00:00Z. Nenhuma atualização horária subsequente foi completada; Top50 mercado = false.

O próximo bloco de implementação J1 #310 cria `scripts.resume_private_bybit_j1` para preservar e estender essa mesma DB (sem re-fetch dos 30 dias), auditar antes da escrita, recuperar somente horas fechadas e acompanhar um novo snapshot atual e, se necessário, a próxima hora, até existirem pelo menos 2 atualizações PIT distintas verificadas além do snapshot inicial (sem exigir consecutividade artificial entre lacunas históricas). Se houver falha, guardar histórico/contadores e informar etapa/retCode sanitizado, sem repetir histórico. Critérios J1 #2: fonte real e retenção 30d **comprovados para 2 ativos**; Top50 completo e duas atualizações **ainda abertos**. Nenhum deploy, ordens reais ou custo.


## J1/EXIT #310 — primeira atualização PIT real e limite 10006 na segunda (29/10/2026 UTC)

Depois da PR #316 integrada, o titular executou na VPS o script de retomada; 5 testes OK e auditoria anterior de 1.440 candles/2 ativos/720h/PIT inicial íntegro. O processo reportou `phase=current_pit_verified`, `distinct_pit_updates_after_initial=1`, 26 GET, depois aguardou nova hora e falhou em `retCode=10006`, `last_request_stage=closed_kline_24h`, 42 GET no total, `existing_database_preserved=true`, `orders_sent=false`. Isso indica throttling da API, **não** comprova que a atualização adicional tenha passado por auditoria final. Não rebaixar os 30 dias já verificados nem reenviar o capturador original.

Correção #310: aplicar espaçamento conservador de 2s entre GETs reais, testes offline com relógio determinístico e fail-stop em 10006; publicar PR/CI verde e integrar somente com SHA exato. Na próxima execução owner-only, primeiro auditar SQLite privado e confirmar 2 PITs reais. Se houver apenas uma atualização após o inicial, retomar somente a hora fechada restante, sem recapturar 720h nem exigir duas viradas de hora adicionais. J1 #2 ainda aberta pelo Top50 de mercado e pela 2ª atualização pendente.


## J1/EXIT #310 — 1444 candles e 2 PITs confirmados, correção do relógio de lote em análise (29/10/2026 UTC)

Na VPS, a auditoria privada confirmou **2 ativos, 722 horas por ativo, 1.444 candles, 24 páginas, 2 snapshots PIT íntegros e 1 atualização real após o inicial**; todos os testes de retomada passaram. O ciclo seguinte falhou em `pit_review_page_capture_clock` após 18 GET de consulta de 24h, sem nova gravação confirmada, preservando o SQLite. A queda de velocidade dos GETs desde D159 expôs uma limitação do código: contratos recebidos no início do lote eram confrontados à hora final do ranking com idade rígida de 30s, enquanto o lote multiativo demora mais. A correção mantém a validade de cada página no seu instante de recebimento e permite lote limitado a 120s, sem afrouxar regras de fechamento UTC ou a idade padrão de 30s. PR e CI pendentes; não repetir o script anterior. J1 #2 continua aberta para a segunda atualização e Top50; nenhum sinal real ou deploy habilitado.


## J1 — vertical da amostra concluída; Top50 de mercado ainda pendente (29/10/2026 UTC)

**Aceite real na VPS:** `main=36b6b25895d133339ce3383af6b76b19f2d504aa`, 10 testes offline PASS, `private_j1_two_distinct_updates_verified_not_top50`, saída 0, auditoria independente posterior sem rede PASS. **2 ativos x 723 horas = 1.446 candles**, 26 páginas, 3 snapshots PIT imutáveis (inicial 11h + atualizações 13h/14h UTC), histórico inicial de 720h preservado, SQLite integrity/replay PASS, nenhuma ordem, `marketwide_top50_verified=false`. **Issue #310 fechada pelo escopo vertical de 2 ativos.** Não repetir coleta inicial, não apagar nem publicar dados privados.

**J1 #2 permanece ABERTA**: o cadastro revisado `expanded-13` contém somente 13 bases e o mercado Bybit linear inclui derivados não cripto. Issue #319 documenta o gate Top50 independente. Work unit inicial: censo owner-only do catálogo paginado Bybit sem OHLC ou escrita de banco, com números exatos de contratos revisados, candidatos ainda sem prova e excluídos TradFi/USDC/temporários; hash de fila de revisão, flags de Top50 e ranking 24h sempre falsos nesta etapa. Código offline não é evidência live. Sequência seguinte: ampliar registro com fontes verificadas, classificar/revisar novos ativos, homologar ranking sobre 24 candles fechados por candidato e 30d por selecionado, sem perder causalidade PIT. Nenhum trading live/testnet nem release.


## J1/TOP50 #319 — censo real aceito, priorização da revisão dos 348 candidatos (29/10/2026 UTC)

Censo real owner-only: 921 instrumentos em 5 páginas (5 GET), 13 cripto perpétuos revisados elegíveis, 348 candidatos ainda não revisados, 522 outras/exclusões e 38 bases conhecidas com contratos inelegíveis. `marketwide_top50_verified=false`. SQLite privado 1446 candles/2 ativos e 3 PIT reconfirmado intacto e auditado. O bloqueio de mercado inteiro já é medido; não precisa recapturar 30d.

Entrega #319 seguinte: classificar **prioridade de revisão de identidade** a partir de um ÚNICO ticker rolling 24h para os 361 contratos de aparência cripto da página completa, antes de pesquisar evidências independentes. O resultado não aprova Top50 nem combina ticker rolling com 24 candles UTC fechados. Por padrão relatório só agregado; identificadores públicos da fila no máximo 75 via flag de saída explícita, sem valores de mercado, dados privados ou commit desses identificadores. Testes offline e CI Linux/Windows/Chrome necessários antes do SSH proprietário; próxima fase será revisar candidatos selecionados e validar ranking verdadeiro por velas. J1 #2 aberta.


## J1 #319 — nova revisão observada de 52 bases, sem declarar Top50 (29/10/2026 UTC)

**Pesquisa externa:** a saída real do proprietário em `main=45e32d32...` aprovou 17 testes, consultou 921 contratos e 928 tickers (6 GET), classificou 361 candidatos com ticker positivo e 63 identificadores públicos prioritários ainda não revisados entre 75 primeiros; entre o Top50 *proxy rolling*, 38 identidades ainda não revisadas e 12 revisadas. O snapshot não valida ranking real por candles fechados nem autoriza trading. Histórico privado já confirmado: 2 ativos x723h = 1446 candles, 3 PIT e integridade/replay PASS.

**Entrega em curso:** nova versão opt-in `expanded-52` (13 identidades anteriores + 39 novas com referências CoinGecko e CoinMarketCap, além de documentação oficial para 9) com hash de integridade e observação de 29/10/2026. Preserva `expanded-13` para os PITs históricos e testes antigos. O marco **52 identidades no cadastro** não implica que as 52 tenham contratos elegíveis AGORA, histórico 30d nem que componham o Top50 por volume; auditar catálogo em tempo real com a versão explícita, depois coletar 24h de candles fechados para ranking global e histórico para selecionados. J1 #2/#319 seguem ABERTAS; nenhuma ordem/deploy.


## J1/TOP50 #319 — ranking de 24 candles FECHADOS para bases comprovadas (29/10/2026 UTC)

A revisão opt-in `expanded-52` (13 anteriores + 39 novas correspondências com duas fontes independentes) passou em CI Linux/Windows/Chrome e foi integrada pela PR #322 em `main=6232a85906e376f310917c785d9a26fe46acddd7`; **não toca SQLite proprietário**. Trabalho atual: API pública read-only para coletar 24 velas horárias fechadas por cada perpétuo USDT aprovado na revisão, validar TODOS os candles e turnover de cotação USDT, duplo censo paginado pré/pós sem deriva, gerar ranking exato de até 50 dos revisados, sem rede em testes e sem inserir os 348 candidatos ainda não revisados. Janela de captura até 360s em ritmo 2s/GET; sem trading, dados sensíveis ou deploy. Não confundir "50 de 52 bases revisadas" com "50 maiores do mercado"; J1 #2 e #319 ainda ABERTAS. A amostra já validada de 2 ativos/1446 candles/3 PIT permanece preservada na VPS.


## J1 #324 — diagnóstico de quota antes de repetir rank 52 (29/10/2026 UTC)

O proprietário confirmou ao vivo, após iniciar na janela correta, **52 contratos elegíveis** no cadastro `expanded-52` via 5 páginas de instrumentos Bybit. O segundo GET de kline 24h falhou com `retCode 10006` após 7 chamadas totais; o script parou sem retry. **Ranking de 24 candles fechados continua NÃO homologado**. SQLite owner-only continua íntegro: 1446 candles/2 ativos, 26 páginas, 3 PIT reais e replay PASS, nenhuma ordem. A documentação Bybit mostra limite API `10006` por segundo/UID com cabeçalhos de quota; ritmo já era conservador de 2s/GET, logo causa efetiva NÃO inferida de contagem isolada.

Work unit segura: instrumentar apenas headers numéricos sanitizados de rate-limit, sem novas requisições, e criar script proprietário de exatamente um GET fechado para diagnóstico controlado antes de qualquer nova coleta de 52. Novos testes offline de sucesso, 10006, 403, header inválido/ausente e opt-in negado. D165/docs versionadas e CI três plataformas. J1 #2/#319 continuam abertas: ainda faltam evidência de 24h FECHADAS global e 30d dos selecionados.


## J1 #326 — cache WS confirmado somente em fixtures (29/10/2026)

Implementação isolada: eventos sintéticos Bybit V5 `kline.60` confirmados, parser reuse de candle e contratos cripto revisados, journal SQLite exclusivo sem sobrescrever banco privado, auditoria RO que se abstém em lacunas e jamais afirma Top50 global. CLI `python3 -m scripts.probe_offline_bybit_closed_stream` e `--inject-disconnect` usam somente fixture temporária, sem GET/sockets/ordens. Testes `tests/test_j1_bybit_closed_stream_cache.py`; resultados locais iniciais 13/13 PASS em sandbox com stubs dos contratos (CI deve validar módulos reais). Isso não resolve quota anterior 10006 (um GET diagnóstico devolveu cabeçalhos ausentes), histórico de 30d de 50 elegíveis ou direitos live. #2/#319 continuam abertas; não coletar dado real por esta entrega.


## J1 #328 — observacao finita de kline publico (29/10/2026 UTC)

Adicionado observador read-only com `session_factory` injetavel, CLI `scripts.probe_bybit_public_ws_once` desativada sem opt-ins, no maximo 64 frames/90 segundos e limpeza de conexao, sem fallback REST. Testes de fake socket verificam ACK, close, open, duplicatas JSON, limites e erros; nenhuma conexao real nesta work unit. O binario opcional `websockets` nao faz parte de dependencies obrigatorias do projeto; sem biblioteca instalada, o diagnostico deve falhar de modo sanitizado. **J1 #2/#319 segue aberta**, 50 ativos e 30 dias de historico reais nao verificados. Sem ordens, deploy ou gasto.


## J1 WS2 #330 — integração multiativo de fixtures WS ao SQLite causal (29/10/2026)

Agregador de lote finito e injetado, sem rede, para ACK, eventos kline.60 abertos/fechados, replay idempotente e suspensão por gap. Reusa decoder de #328 e SQLite/auditoria de #326; testes de 24h/2 ativos, batch com ativo faltante, continuação explícita, replay, topic não revisado, ACK e JSON duplicado. A captura e o streaming reais não foram executados; quota 10006, cobertura de mercado e histórico 30d continuam pendentes. #2 e #319 permanecem abertos. Testes específicos locais inicialmente 7/7 PASS em ambiente com dependências simuladas; CI completa será a prova integrativa obrigatória.


## J1 WS3 #332 — ACK opcional, heartbeat e janela UTC (29/10/2026)

Correcao offline para aceitar `req_id` na ACK V5 documentada, heartbeat aplicativo a cada 20s apos ACK, pong estrito e sonda owner-only com janela de candle fechado, consentimento e timeout finito. Nao conecta em CI, nao guarda dados de mercado nem toca SQLite privado. Testes novos de compatibilidade, input malicioso e opt-in + regressao #328/#330. A execucao real owner-only, se desejada futuramente, depende de gate externo; #2/#319 permanecem abertas para 50 ativos e dados historicos reais.


## J1 WS4 #334 — primeiro frame real não reconhecido (29/10/2026)

A VPS executou com código `15187f34c66ab72a4b088e221ae9bc3dfc3dd910`, `websockets==15.0.1`, testes 10/10 e 7/7 PASS. A primeira sessão pública de `kline.60.BTCUSDT` recebeu 1 frame e retornou `ws_subscription_not_acknowledged`; a causa não é conhecida. Este patch adiciona diagnóstico por categorias sanitizadas, mantendo o tratamento fail-closed. Não houve candle confirmado nem escrita no banco privado; J1 #2/#319 abertas.


## J1 WS5 #336 — dado antecipado e ACK tardia (29/10/2026)

Última sonda owner-only na VPS sob SHA `4a6a28d5b6d528a437e6d6e9bb3239d9faa914fd`: 11/11 e 7/7 testes PASS, `frames_seen=1`, `status=ws_market_data_before_ack`, zero candles aprovados/ordens, dados locais preservados. Correção: kline pré-ACK estrita é apenas pendente e não dá sucesso até ACK válida; sem confirmação permanece recusada. #2/#319 seguem abertos.


## J1 WS6 #338 (30/10/2026 UTC)

Terceiro teste real na VPS: 16/16 + 7/7 testes offline PASS; ACK reconhecido, 19 frames, `ws_failed_closed`, 0 candles, 0 ordens/storage. Causa pendente; alteração offline elimina espera extra de 1000ms e reporta categoria de falha pós-ACK sem conteúdo do frame. J1 #2/#319 ainda ABERTAS por Top50 marketwide, 30d e direitos live.


## J1 WS7 #340 — envelope real ainda não validado (30/10/2026)

Owner executou um WS público real após 19+7 testes PASS, recebeu 21 frames com ACK positiva, mas `failure_category=kline_envelope`; nenhum candle validado. Implementação offline diferencia chaves raiz, tópico, tipo, rows e campos, reconhece variantes de controle público documentadas sem credenciais; nenhuma nova sonda real nesta entrega. J1 #319/#2 e direitos live permanecem abertos; não afirmar Top50 marketwide.


## J1 WS8 #342 — cardinalidade de linhas Kline (30/10/2026 UTC)

Sonda pública owner-only confirmou ACK e 19 frames, mas falhou `kline_rows` sem candle validado. A implementação offline deixa de exigir exatamente um registro em `data`, valida lotes limitados com rejeição total em caso de linha inválida e ignora lista vazia sem sucesso. A causa real ainda depende de uma única observação futura com SHA homologado. J1 #2/#319/#217 abertas.

## J1 WS8 — auditoria estrutural sem candles aprovados (30/10/2026)

A PR #343 incorpora uma sonda `--diagnostic-only` separada do observador fail-closed, sem persistência: em uma única conexão com orçamento máximo de 64 frames/90s mede somente histogramas de formato `data` (ausente, nulo, escalar, objeto, array 0/1/2..8/>8), itens objeto, `confirm` booleano, erros sanitizados e fase relativa à virada UTC. O modo diagnóstico não certifica nem armazena candles; continua após mensagem inválida apenas para investigar formas, mantendo ACK e o escopo do tópico, sem retransmissões ou novas conexões. O formato oficial V5 define `data` como array e o SDK pybit repassa Kline sem remodelar, porém NENHUMA ocorrência real de lote com 0 ou >1 linha foi ainda provada. Uma futura execução depende de CI/merge e opt-in e visa esclarecer o frame `kline_rows` de 19 mensagens. O pipeline offline e cache SQLite ainda exigem exatamente uma linha; não conectar o diagnóstico aos dois nem promover feed real antes de corrigir o contrato de ponta a ponta. J1 #2/#319 continuam abertas.


## J1 WS9 #344 — prova real de array múltiplo e integração offline (30/10/2026)

Owner VPS: 27/27 + 7/7 PASS, 64 frames, ACK=true, 61 eventos de mercado; `data_array_1=60`, `data_array_2_to_8=1`, um `confirm=true`, `first_validation_failure=kline_clock`, `strict_rejected_frames=1`, sem aprovar candles/ordens/storage. Corrigido ingresso do pipeline offline de array V5 e granularizadas causas de relógio no observador. Próxima evidência: CI e review no SHA da PR #344, sem sondagem repetitiva até necessário. J1 #319/#2 e direitos #217 abertas.


## J1/WS10 #346 — replay de controle e PIT histórico ainda pendente (30/10/2026)

Replay offline ignora somente pong Bybit já reconhecido no observador após ACK válido; pong não altera candle, DB ou ranking. Pong malformado, controle desconhecido ou pré-ACK aborta. Testes cobrem replay idempotente e fail-closed. **Não concluído:** auditoria 720h com múltiplos escopos point-in-time validados. O contrato atual usa um snapshot e limite de sete dias: nenhum sucesso de 30d, 50 ativos de mercado, licença de dados ou live pode ser afirmado nesta entrega. Sem rede, alteração de schema, ordens ou dados privados da VPS.


## J1 #346 — auditoria histórica PIT de 720h sintéticas (30/10/2026)

A API opcional `SQLiteOfflineClosedStreamJournal.audit(..., historical_scopes=(...))` preserva a auditoria legada de 24h. Exige no máximo 64 épocas ordenadas, com mesma identidade dos contratos, registro SHA e limites de relógio, associando cada evento à época mais recente conhecida no fechamento; rejeita retrodatação, deriva, escopo omitido, corrupção e gaps. Calcula cobertura 720h (720 velas fechadas por símbolo), slots ausentes, épocas e digest somente para janela integral de todos os símbolos. Mesmo em fixtures completas, `marketwide_top50_verified=false`, direitos e autenticidade false; sem rede, dados da VPS, migração ou ordens. Testes adversariais sintéticos novos em `tests/test_j1_bybit_ws_pit720.py`. Esta implementação não comprova que o mesmo registro de identidade permanece legalmente/temporalmente válido por 30 dias, nem reconstrói os 50 ativos reais; J1 #2/#319/#217 continuam abertas. Aceite somente com CI GitHub no SHA final e merge seguro.


## J1/EXIT #349 — corrigir o gargalo de páginas 72h (30/10/2026)

A API oficial V5 Kline admite até 1.000 candles 1h por chamada. A implementação adiciona modo opt-in `--history-page-hours 720` para uma janela exata de 30 dias (720 candles) sem mudar os defaults de 72h, e revisão `--registry-variant expanded-52`, sem presumir 50 membros efetivamente elegíveis. A camada local valida uma página inteira de 720, UTC, ordem, Decimal e limite de bytes; 73..719 e >720 são recusados no manifesto de pesquisa. Para dois ativos, a etapa histórica cai teoricamente de 40 GETs (10 metadados + 10 klines por ativo) para quatro (1+1 por ativo); três GETs extras de seleção/censo no exemplo sintético. Isto não garante ausência de 10006/HTTP restrito nem autentica origem, unidade de ticker ou direitos. Dados existentes da VPS (1446 velas/2 ativos/3 PIT) permanecem intactos. Ranking de 52 bases revisadas não prova Top50 do mercado enquanto o censo contiver candidatos sem revisão. Nenhuma ordem, migração, rede real no CI ou autorização live.


## J1 #351 — censo Bybit com limite oficial de 1000 por página (30/10/2026)

O cliente GET de instrumentos reduz o limite artificial de 200 para 1000 linhas por página, mantendo validação de cursor, limite de bytes, sem redirect, origem fixa e sem retries. Um censo de 921 linhas pode, em tese, caber numa única página, mas tamanho de resposta, disponibilidade da fonte e 10006 não estão comprovados por nova execução. Chamada por símbolo conserva limit=1. Teste adversarial rejeita limit=200/1001 injetados. A triagem de identidades sem atribuição indevida de Top50 permanece como etapa separada na issue #351; nada autoriza live ou prova ranking 24h fechado. Sem rede real ou alteração em dados privados.


## J1 #351 — triagem de identidades não revisadas por proxy móvel, offline (30/10/2026)

`bybit_top50_identity_priority.py` usa somente catálogo paginado completo já validado e um ticker público fornecido pelo chamador. Para cada candidato plausível sem identidade revisada exige ticker único, fresco, Decimal e valor/volume coerentes; qualquer falta/corrupção aborta a fila inteira. Ordena somente para priorizar revisão independente de identidade, inclusive símbolos potencialmente TradFi: **não concede classificação crypto**, não autentica fonte, unidade do ticker ou ranking de 24 horas FECHADAS. Relatório padrão contém contagens, digest e flags negativas; listagem de símbolos públicos somente com `include_public_symbols=True`. `marketwide_top50_verified=false` incondicional. Sem rede, SQLite, credencial, deploy ou ordens; #319/#2/#217 continuam bloqueadas até observação real autorizada e validação.


## D177 — desbloqueio de pesquisa independente do gate de trading real (30/10/2026)

**Decisão fechada:** Bybit continua candidata preferencial para feed prospectivo, usando WS/REST/cache local, sem considerar `10006` resolvido. Binance Vision previamente retido pelo titular fica restrito à pesquisa pessoal offline não produtiva, sem alimentação de sinais/live. J1 #319/#217 permanecem gates operacionais de dados/identidade/direitos. A execução automática permanece objetivo final (D77), mas nenhuma ordem live, testnet, deploy ou credencial foi ativada. J2/J3 podem pesquisar offline sem esperar homologação integral do Top50 de produção. Não exigir novo `prossiga` para tarefas seguras em sessão.

A biblioteca `vision_dynamic_replay.py` reutiliza candles já auditados por `offline_vision_month` e `offline_vision_series`, e gera replay determinístico de decisões com volume de cotação USDT em 24h FECHADAS para uma amostra de até 50 contratos, por prefixos, em até 720 decisões. Flags de Top50 de mercado, origem autenticada, direitos live, backtest financeiro aprovado e ordens continuam negativas. Testes de alinhamento, relógio, duplicata, determinismo, não-lookahead e recursos. **Não é autenticação de fonte ou universo histórico global.**


## #354 — CLI privada integrada à decisão D177 (30/10/2026)

`python -m scripts.replay_private_vision_dynamic --manifest /caminho/privado/asset1/manifest.json --manifest /caminho/privado/asset2/manifest.json --first-decision-ms UTC_MS --last-decision-ms UTC_MS --allow-personal-nonproduction-research` audita arquivos ZIP existentes, sidecars e manifests privados em leitura, sem novos downloads, e retorna somente números agregados e SHA do replay 24h de volume cotado na amostra. Sem a autorização de pesquisa pessoal não produtiva, falha antes de ler dados. Não habilita negociação, Top50 de mercado, sinais, feed canônico ou backtest financeiro. Não executar contra arquivos reais sem revisão local do titular; arquivos permanecem privados. Nenhum deploy está incluído.


## J2/J3 #357 — avaliação causal mensal de hipótese líquida, somente pesquisa (30/10/2026)

`vision_costed_oos.costed_vision_monthly_oos` reutiliza séries de meses Vision previamente inspecionadas, alinha múltiplos ativos e ranqueia pela soma das últimas 24h de volume cotado fechado. Regra fixa de tendência/contratendência é selecionada exclusivamente no histórico anterior, com alternativa de permanecer em caixa se não houver valor líquido hipotético positivo; o mês atual nunca treina sua própria escolha. Entrada hipotética no open do candle seguinte, saída no close, taxa/slippage hipotética agregada em bps por lado, benchmark buy-long e drawdown proxy. Não incorpora mark, funding, intrabar, slippage reais, liquidação, alavancagem, fills executáveis, custos de portfólio nem valida edge; `financial_backtest_approved=false` sempre. Não encaminhar a sinal real, ordens ou conta. Amostra restrita ao dataset local; sem autenticação de fonte, direitos de live ou Top50 de mercado. Sem downloads, storage, deploy ou novos gastos.


## J3/STRESS1 #359 — limites intrabar OHLC condicionais (30/10/2026)

`vision_intrabar_stress.py` introduz estresse matemático estritamente offline para uma barra Vision, com margem sintética, alavancagem fixa por avaliação, stop, target, limiar de liquidação proxy por equity e manutenção hipotética, funding assinado e custos Decimal por lado. Como OHLC não informa a ordem dos eventos, retorna **dois limites condicionais**: downside (liquidação/stop antes de target) e upside (target antes de stop), marcando ambiguidade e toques simultâneos. A marcação e a fórmula de liquidação reais da corretora NÃO são inferidas. Não há integração com execução nem estimativa de perda garantida. `financial_backtest_approved=false`, nenhuma ordem, rede, licença, dado canônico ou homologação Top50. Testes de 50x/1x, long/short, ambiguidade, taxa, funding e corrupção. A integração com seleção OOS mensal e CLI é **pendência da issue #359**, não alegar entrega completa.


## #359 — ligação de stress à seleção mensal OOS sem refitting (30/10/2026)

`vision_stress_oos.audit_costed_vision_intrabar_oos` chama o avaliador causal mensal de J2/J3 para congelar a regra exclusivamente treinada no mês anterior e, no mês OOS, estressa o candle selecionado com os limites condicionais OHLC adverso/favorável da etapa STRESS1. Retorna contagens agregadas de exposições, toques ambiguamente ordenados, condições de liquidação hipotética e resultados condicionais quote do modelo (sem garantia de perda executável). Não refaz ranking com futuro, não otimiza parâmetros no mês de teste, não publica OHLC/ativos ou preços. Não é backtest financeiramente homologado, execução, feed live, autenticação Binance nem validação Top50. A CLI privada ainda não publica a nova modalidade; issue #359 continua aberta até integração final e gates.


## #359 — acesso explícito ao stress OOS no auditor privado (30/10/2026)

A CLI `scripts.replay_private_vision_dynamic` recebeu opt-in `--audit-intrabar-stress` com os 9 parâmetros completos `--stress-margin-quote`, `--stress-leverage`, `--stress-stop-fraction`, `--stress-target-fraction`, `--stress-maintenance-bps`, `--stress-fee-bps`, `--stress-slippage-bps`, `--stress-funding-bps` e `--stress-selection-cost-bps`; recusa parâmetros parciais ou sem opt-in, só lê os manifest/ZIPs privados já existentes, valida antes de calcular, e emite unicamente agregados anonimizados de stress e digest. Alavancagem e margem são hipóteses, não aprovação da corretora; não autentica dados, não prova trajetória intrabar/mark/funding ou liquidação real. Nenhuma ordem, credencial, escrita, rede, deploy ou lucro validado. A CI é requisito antes de merge.


## J3/ROBUST1 #367 — pacote de robustez proposto (30/10/2026)

Após #363/PRs #364–#366 integradas, a nova issue #367 implementa comparação de quatro cenários condicionais em dados históricos Vision já privados, com choques explícitos de taxa, slippage, manutenção e funding, sem alteração do calendário OOS ou suposta liquidação real. Arquivos `crypto_intelligence_agent/vision_risk_sensitivity.py`, `tests/test_vision_risk_sensitivity.py`, CLI e docs/J3_ROBUST1.md em branch de revisão `work/j3-robust1-sensitivity`; **não afirmar aceite até teste/CI e merge**. Nenhuma conta, API, ordem, VPS, credencial, deploy ou gasto. J1 #2/#217/#319 e J3 #4 abertas.


## 30/10/2026 — J3/PRE17 #369 em implementação

Após #367/#368 integradas, pesquisa sintética continua sem dados reais de mark/funding. Issue #369 e branch `work/j3-pre17-risk-snapshot-pit` adicionam risco por tiers e snapshots PIT opcionais no replay mark/trade, com regras de dedução contínua, controle de staleness e intervalo de ticks. Regressões offline e documentação junto ao código. **Não afirmar merge, CI ou homologação da #369 até evidência real**. J1 #2/#217/#319, J2 #3 e J3 #4 abertas; orçamento R$0 e ordens live desabilitadas.


## 30/10/2026 — J3/PRE18 #371 em desenvolvimento

Após PR #370/issue #369 integradas em `cccca495b823c9fa4f7f465ca4ae5eb68e7c59d0`, a issue #371 acrescenta cobertura completa de horários de funding fictício no replay mark/trade. Arquivos `synthetic_funding_calendar.py`, extensão opt-in de `synthetic_mark_replay.py`, testes e `docs/J3_PRE18_FUNDING_CALENDAR.md`; nada habilita conta, Bybit real, ordens ou release. CI/merge desta issue dependem de resultados e SHA próprio, sem antecipar sucesso. J1 #2/#217/#319, J2 #3 e J3 #4 abertas.


## 30/10/2026 — J3/PRE19 #373 em implementação

Após PRs #370/#372 integradas em `cccca495b823c9fa4f7f465ca4ae5eb68e7c59d0` e `a69be5202ff2afe5f16202d4e2767e57458ec30a`, issue #373 e branch `work/j3-pre19-portfolio-replay` implementam agregador puro de carteira de pesquisa multi-posição, no mesmo UTC e quote `SYNTHETIC_USDT`, reusando marcação/custo/funding. Reporta exposição e drawdown prefixo e deixa PnL desconhecido após liquidação. Arquivos e critérios em `docs/J3_PRE19_PORTFOLIO_REPLAY.md`. **Integração depende de CI e merge ainda não alegados**. J1 #2/#217/#319, J2 #3 e J3 #4 permanecem abertas; R$0 adicional, sem ordens nem deploy.


## 30/10/2026 — J3/PRE20 #375 (não homologada)

Depois da PR #374/issue #373 integrada em `19d74c71a04d1bbef7015024bd0861ab9a34ec87`, iniciou-se work unit #375 na branch `work/j3-pre20-portfolio-risk-limits`. O bloco incorpora auditoria de risco global por margem, gross/net exposure, concentração, nocional individual por mark, drawdown causal e alavancagem por posição, com trava de incerteza pós-liquidação. Arquivos `synthetic_portfolio_risk_limits.py`, `test_synthetic_portfolio_risk_limits.py`, `docs/J3_PRE20_PORTFOLIO_RISK_LIMITS.md` e D182. Não afirmar CI/merge desta work unit antes de verificá-los. J1 #2/#217/#319, J2 #3, J3 #4 abertas; execução real desabilitada.


## J1/EXIT2 #377 — corrigindo o gargalo efetivo de 50 ativos (30/10/2026)

A captura anterior não conectava `expanded-52` ao validador de manifesto, e usava seleção PIT com orçamento de 120s, insuficiente a 52 consultas 24h sob intervalo de 2s por GET. A issue #377 cria helper compartilhado de ranking fechado com orçamento 6min e seleção tipada para 50, libera manifesto expandido com validação estrita e adiciona teste ponta a ponta de 36.000 velas com armazenamento 0600. Por exigência de uso pessoal, não apresentar direito de redistribuição comercial como bloqueio técnico do cache privado. Até CI/merge, a implementação está na branch `work/j1-exit2-top50-private-capture`, **não** declarada pronta. Banco de 2 ativos e PIT originais permanecem intocados; #2/#319 ainda exigem observação real owner-only para aceite de mercado.


## J1/EXIT3 #379 — conclusão de ciclo único 50×722, ainda requer owner-run

A PR #378 integrada corrigiu time budget de 6min e manifesto `expanded-52`, com 1.618 testes Linux PASS. O novo bloco #379 habilita `--two-hourly-updates` no modo 50×720h, mantendo cliente com cap 500 GET e falhas seguras; teste completo fake calcula 36.100 velas em novo SQLite privado e 3 PIT consecutivos. Não transformar o resultado fake em prova de Top50 real. O único owner-run na VPS deve ser realizado após CI/merge, em DB novo sob diretório 0700, sem tocar banco existente de 2 ativos ou habilitar ordens.


## J1/EXIT4 #381 — Top50 dinâmico em desenvolvimento, 30/10/2026

Após PRs #378 e #380 integradas em `main=667045a3d18e703f382e28a87fc45c0153e96ea2`, corrigir causa real adicional: seleção Top50 entre três PIT não deve exigir mesma composição, pois entrada/saída de um ativo é normal. Branch `work/j1-exit4-dynamic-top50-pit`: captura incremental por cursor, backfill somente de novo integrante, replay de retornante, auditor por PIT para até 52 históricos, testes adversariais e D185. Sem CI/merge desta issue até verificação; nenhum download real, acesso VPS, ordem ou gasto. #2/#319 continuam abertas até o owner-run comprovado.


## 30/10/2026 — J4/RUNNER1 #383 em implementação, independente da VPS

J1 EXIT4 (#381/PR #382) integrada em `main=c58c6845d5f1be97cf27ec1ffb50a54d4a9704ca`; execução owner-only de captura na VPS adiada pelo proprietário e registrada em #2/#319, sem solicitar ações repetidas. Jornada ativa J4 #5: issue #383 e branch `work/j4-runner1-offline-trailing` implementam observação de trailing para runner PAPER após fills confirmados, com estados e teste sem rede. `docs/J4_RUNNER1_PAPER_TRAILING.md` e D186 definem limitações: sem persistência de stop, fill, ordens ou lucro real. Testes, CI, merge e fechamento somente após verificação real do head SHA; R$0 extra.


## 30/10/2026 — J5/PRE14 #385, sem VPS

J4/RUNNER1 #383/PR #384 integrada na `main` em `08cae66c40779562fa15a07e5be77fce157d5c51` após CI docs/Linux, Windows e Chrome/PAPER verdes. Na J5 #6, issue #385 e branch `work/j5-pre14-paper-runner-state-mobile` mostram no cartão mobile e tabela o estado do runner obtido somente do ledger PAPER: aguardando parcial, reconciliar ordem incerta, sem runner ou runner confirmado sem stop verificado. Sem consultar marcação do mercado nem presumir trailing ativo. CI e merge desta nova work unit ainda sujeitos a confirmação. J1 #2/#319 continuam com execução owner-run na VPS explicitamente adiada; nenhuma nova solicitação ao proprietário.


## 30/10/2026 — J4/RUNNER2 #387, persistência offline sem VPS

Base confirmada `main=1f15409e09c9f3072cf4c526dd57edf90b085e80`, PRs abertas zero no início. Issue #387 e branch `work/j4-runner2-durable-paper-trailing` introduzem SQLite separado de eventos mark sintéticos, leitura RO do diário de posições e replay monotônico via RUNNER1. Os cenários de recuperação, corrupção, idempotência e staleness foram codificados em testes; CI/merge devem ser verificados. A coleta J1 #2/#319 segue pendente de ação externa quando possível, sem solicitar VPS agora. Nenhuma API financeira, ordem, credencial ou custo.


## J5/PRE15 #389 — recuperação de trailing PAPER no painel (30/10/2026)
Base confirmada: J4/RUNNER2 #387/PR #388 integrada em main SHA `125c5c8a30d20f6f3c479ca64bea654bd48a4051`, J5/PRE14 #385/PR #386 já integrada. Branch `work/j5-pre15-durable-runner-mobile` implementa visualização local RO opt-in dos estados hipotéticos recuperados RUNNER2, com policy completa, posição explicitamente selecionada, teste de drift e JSON/HTML aditivos. Nova issue #389, testes `test_paper_runner_recovery_mobile.py`. PR, CI e merge desta unidade exigem confirmação independente; nenhuma VPS, dados novos J1, stop nativo, ordem, lucro ou deploy. J1 #2/#319 permanecem pendentes de owner-run adiado por decisão do PO.


## J4/RUNNER3 #391 — fechamento da alocação runner PAPER, 30/10/2026
Base auditada: `main=2ec2025b2a2f0673024ee79ea0c0fec1b2048ad7`, PR #390 integrada e #389 fechada; nenhuma PR aberta ao iniciar. Issue #391, branch `work/j4-runner3-residual-paper-reduce-only`. Implementado saldo residual como passo zero de EXIT REDUCE_ONLY somente PAPER em AUTO4 com conservação e rollback, e preview puro após gatilho RUNNER2. `tests/test_paper_runner_close.py` inclui LONG/SHORT, parcial/UNKNOWN/cancel/overfill, restart e no-network. O código ainda exige PR, revisão e CI SHA final; não presumir merge ou homologação. J1 #2/#319 continua pendente do owner-run VPS adiado. Sem stop nativo, ordens, deploy, nova despesa ou promessa de lucro.


## J5/PRE16 #393 — visualização do fechamento runner PAPER, 30/10/2026
Confirmado `main=60f9ec4aaf41a05495b25c56085f6ac1d096054c` após squash merge de J4 RUNNER3 #391/PR #392, issue #391 encerrada com CI 41137713503 Linux/Windows e 41137713508 Chrome/PAPER SUCCESS, review #5719329610. Issue #393 e branch `work/j5-pre16-runner-exit-mobile-status` distinguem runner PAPER pendente, parcial, cancelado e encerrado na UI, mantendo status e flag de stop real falsos. Testes SQLite e docs D191 adicionados; PR/CI/merge desta etapa ainda precisam ser verificados. J1/Top50 VPS owner-run continua adiado pelo PO, sem credenciais, trades ou deploy.


## J6/PRE4 #395 — gatilho runner para reserva PAPER, 30/10/2026
Base verificada `main=cb10525a0c32a0fd89ee9b49153814ac4a8db514` após PR #394 integrada, CI 41138259201 Linux/docs/Windows e 41138259179 Chrome/PAPER SUCCESS, revisão #5719361203; issue #393 encerrada. J6 PRE4 issue #395 e branch `work/j6-pre4-durable-paper-runner-close` introduzem função explícita `step_durable_paper_runner_close` para reservar a saída residual PAPER após gatilho RUNNER2, sem FILL presumido e com recuperação via ledger AUTO4. Testes de restart/UNKNOWN/cancel/partial/corrupção/concorrência e D192; CI/PR/merge da nova unidade ainda não afirmados. J1 #2/#319 aguarda owner-run privado na VPS adiado pelo PO, sem trading real ou gasto.


## J6/PRE5 #397 — ciclo completo demonstrável sem rede, 30/10/2026
Confirmado J6/PRE4 #395/PR #396 integrada em `main=870bdfc2969af6a2c6fb87e91e4bb23f3a87e6ec`, CI 41138778211 Linux/docs/Windows e 41138778276 Chrome/PAPER SUCCESS, revisão #5719397733; #395 encerrada. Issue #397 e branch `work/j6-pre5-runner-e2e-demo` acrescentam `scripts.demo_paper_runner_close_flow`: 100→50→20→6, trailing fictício, reserva REDUCE_ONLY sem FILL, restart e preenchimento explicitamente sintético final. Teste de determinismo, no-network e limpeza temporária; D193 e documentação. PR/CI/merge desta etapa ainda não verificados. J1/VPS owner-run adiado, nenhum trade, stop nativo ou gasto.

## J6/PRE6 #399 — auditoria local de incidentes em preparação, 30/10/2026
Branch `codex/issue-399-j6-pre6-paper-incident-audit` parte de `main=7819e05c8d1913b15c220b0f0bd5531e5e0c87c7`. Implementa observador read-only de um AUTO4 selecionado e RUNNER2 explicitamente opt-in, com saída JSON sanitizada e estados estáveis para runner não protegido, trailing hipotético, reserva/UNKNOWN/parcial/cancelamento, encerramento PAPER, checkpoint RUNNER2 superado e journal inválido. A tela mobile PAPER existente ganhou cartão de incidente por seleção explícita, sem controles de trade. Ainda requer PR e CI do novo head; nenhum dado de corretora, VPS, credencial, ordem, stop nativo, testnet/live, deploy ou gasto foi usado.

## J6/PRE7 #401 — matriz offline em desenvolvimento, 30/10/2026

Branch `codex/issue-401-j6-pre7-paper-readiness-matrix` parte de `main=0959c86fc611a1a313514fde1ab728925ac333ea`. Acrescenta laboratório temporário com 11 cenários após revisão de integração e relatório `paper_incident_matrix_v1`, incluindo saúde/restart, UNKNOWN, parcial/cancelamento, concorrência, incompatibilidade e corrupção. D195 e contrato PRE7 registram que os resultados são evidência offline, não homologação financeira. PR/CI ainda pendentes.

## J3/PRE21 #407 — OOS mensal com estresse intrabar condicionado

A branch `codex/issue-407-j3-pre21-monthly-intrabar-oos` parte de `main=51df143e0a689b59f7874132d1fe1a328e787465`. Ela centraliza seleção/direção causal por barra em `causal_oos_bar_choice` para que o proxy legado e o auditor intrabar usem a mesma janela de 24h fechadas, e amplia os agregados do fold com abstenções e toques stop/alvo. `docs/J3_PRE21_MONTHLY_INTRABAR_OOS.md` e D198 delimitam os envelopes hipotéticos. A PR #408 teve o primeiro SHA `bb40654b71ba98231b9c47ff56d54422a7317263` aprovado em docs/Linux+Windows `41204360350` e Chrome/PAPER `41204360372`; o SHA documental posterior requer a mesma validação antes de revisão. Nenhum dado externo, VPS, credencial, ordem, testnet/live, deploy ou gasto foi usado.


## J6/PRE8 #403 — auditoria de uma carteira PAPER selecionada, 31/10/2026

Base verificada `main=6ab7b3558b44bf03bc6fbede62f6060f76d1a250`, PRs abertas=0 no início. PRE7 #401/PR #402 integrada com 11 cenários, SHA revisado `d400cb752cff605f5c71123c25241648b95298e9`, CI Linux/docs+Windows `41173066212` e Chrome/PAPER `41173066163` SUCCESS. Issue #403 e branch `work/j6-pre8-batched-paper-incident-readonly` implementam classificador puro PRE6 compartilhado e auditor de 1–128 posições PAPER no mesmo snapshot AUTO4, cutoff/idade, blocos de integridade sem publicação parcial e JSON/CLI sanitizados. Testes e decisão D196; PR/CI/merge dessa etapa permanecem pendentes até validação do SHA. J1 owner-run VPS adiado; sem exchange, ordens, deploy, migrations ou gasto.


## J6/PRE9 #405 — mesma intenção J2/RiskGate no ledger AUTO4, 31/10/2026

Base verificada `main=46975938ec727489647edcc8173bf98f2e7657a8`, após PR #404/J6 PRE8 integrada com CI 41174110832 Linux/docs+Windows e 41174110831 Chrome/PAPER SUCCESS, review 5721532250. Issue #405 e branch `work/j6-pre9-causal-open-to-runner-paper` implementam demonstração de cadeia J2→AUTO2→AUTO4→RUNNER2→PRE4→PRE8 com intenção OPEN recuperada do cursor real e FILL de fixture isolado, parciais/trailing/runner e relatório sanitizado. Testes e D197 adicionados; PR/CI/merge ainda não presumidos. J1 VPS owner-run adiado, nenhuma ordem/endpoint/gasto.



## J3/PRE22 #409 — grade de robustez de custos/alavancagem OOS, 31/10/2026

Base verificada `main=c852c4002b84b74be24b1dd986154c242971d09e`, zero PRs abertas ao iniciar. PRE21 #407/PR #408 integrada com seleção causal 24h fechado, envelope OHLC condicional, D198, CI final Linux/Windows/Chrome SUCCESS. PRE22 #409 na branch `work/j3-pre22-oos-sensitivity-grid` adiciona comparador read-only de 2–6 cenários `VisionStressAssumptions` sobre mesmos folds e contagens, com sumário de fragilidade sob custos, alavancagem e liquidação proxy, testes numéricos/fail-closed/privacidade e D199. PR, CI e merge permanecem sujeitos a verificação. Última evidência de J1 VPS: worker agendado para 31/10 15:00:15 UTC, não comprovou captura nem status final. Sem reiniciar/coletar, credencial, ordem, deploy ou novos gastos.


## J3/PRE23 #411 — CLI de pesquisa privada OOS 1x vs Nx (31/10/2026)

Base `main=8dccd85d7d33836577a82a681b32a0f77f6b60e6`, nenhuma PR aberta antes da branch `work/j3-pre23-private-oos-leverage-cli`. PRE22 #409/PR #410 integrou comparador de 2–6 hipóteses com CI verde, review `5723543953`, D199. PRE23 integra esse mesmo comparador à CLI privada Vision já auditada, sem recarregar arquivos, com opt-in explícito, comparação 1x/Nx e todos os termos declarados; testes POSIX com manifests fictícios, retorno sanitizado e D200. Gate PR/CI SHA final pendente até comprovação. J1 #319 worker VPS teve apenas agendamento confirmado para 15:00:15 UTC, status final desconhecido; nenhum novo processo/SSH/retry. Sem live/testnet, ordem, deploy, gasto ou dados reais usados nesta engenharia.


## J3/PRE24 #413 — integridade de decisões OOS, 31/10/2026

Partindo de main 97a990c2f62fa6888e80c1c509df1ab453da7d8d (PRE23/PR #412 integrada, zero PRs abertas), PRE24 corrige a insuficiência de comparações por contagem: fingerprints de decisões OOS por fold e global permitem detectar seleção diferente com exposição igual; PRE22 falha fechado quando houver discrepância. Relatório aditivo inclui drawdown e perda máxima por margem, preservando digest financeiro PRE21. Branch work/j3-pre24-oos-decision-fingerprint-risk; issue #413. Testes/CI/revisão/merge dependem de evidência de execução, sem alegação antecipada. J1 #2/#319: worker agendado às 15:00:15 UTC, conclusão não verificável pelo GitHub, sem reiniciar. Sem dados reais, VPS, ordens, credenciais, deploy ou custo.


## J3/PRE25 #415 — benchmark LONG pareado por exposição, 31/10/2026

Base `main=fea791dfd6dfb565a5254e4bb6dbb137cc2762ca` com PRE24 #413/PR #414 integradas, todos gates pre/postmerge verdes. PRE25 adiciona LONG contrafactual nos **mesmos** ativos/barras de exposição da estratégia, reutilizando envelope LONG já calculado, sem substituir LONG integral, sem retreinar regra OOS, alterar fingerprints PRE24 ou digest financeiro legado PRE21. O relatório por fold/agregado e em PRE22/PRE23 inclui exposições, ambiguidade, toques stop/alvo/liquidação proxy, riscos condicionais e deltas adverso/favorável; não confundir deltas com alpha, fills, retorno composto ou vantagem comprovada. Testes de tendências sintéticas, LONG, reversão SHORT, abstenção, custo 1x/50x, privacidade. Issue #415 e branch `work/j3-pre25-exposure-matched-oos-benchmark`. CI/revisão/merge sujeitos a comprovação; J1 #319 worker VPS continua sem resultado verificado, sem coleta ou acesso remoto novo. Sem ordens, contas, testnet/live, deploy ou gasto adicional.


## J6/PRE10 #417 — matriz integrada de interrupção causal PAPER (31/10/2026)

Base confirmada `main=87f6221c82c4f38a6307a2daaf023ed26aeb21e8`, zero PRs abertas antes da tarefa. A demo existente `scripts.demo_full_offline_paper_lifecycle` agora usa auditoria AUTO8 e PRE8, operador AUTO6 e ramo AUTO4 descartável com FILL divergente para afirmar bloqueio nas fronteiras J2/AUTO2/AUTO4/REDUCE_ONLY/runner sem alterar caminho de sucesso. Sete checkpoints sanitizados `interruption_checks`; testes de determinismo, contadores, travas de native stop/live e auditor adulterado. Issue #417; branch `work/j6-pre10-causal-interruption-matrix`. CI, PR, revisão e merge somente após evidências no SHA exato, sem promessas antecipadas. J1 #319: worker VPS agendado no último registro mas sem resultado privado verificado, não reiniciar/coletar. Sem conta, rede, ordens, deploy ou gastos.


## J6/PRE11 #419 — cutoff causal e recuperação em PAPER, 31/10/2026

Base verificada `main=97840c8f4245ed7692b372d06ed68b611c50cbab` (J6 PRE10/PR #418 integrada, CI pós-merge verde, zero PRs abertas). PRE11 implementa fail-closed em snapshot futuro AUTO2 cursor/pause no status de operador e recuperação; runner-close PENDING/FILLED com cutoff antigo; classificação de incidente RUNNER2 com AUTO4 posterior ao cutoff. Testes adversariais de instante anterior/igual, recusa de leitura retrocausal e imutabilidade do diário. Issue #419 branch `work/j6-pre11-causal-recovery-cutoff`. CI, revisão e merge dependem de evidência verificável. J1 #319 permanece sem resultado auditado da tentativa VPS; sem novo GET, restart, trade, credenciais, release, deploy ou gasto.


## J6/PRE12 #421 — sanidade temporal completa de eventos AUTO2, 31/10/2026

Base real `main=386e364eeebfb70583b7f38bedac87444a71829d` com PRE11 #419/PR #420 integrada, testes Linux/Windows/Chrome verdes e zero PRs abertas no início. PRE12 fecha lacuna em `paper_operator_status`: cursor e pausa estavam limitados pelo cutoff, mas o scan de OPEN/REDUCE_ONLY ainda aceitava snapshots de FILL/eventos futuros. O scan agora valida `created_at_ms` e `snapshot.as_of_ms` de **todas** as intenções AUTO2 sob a mesma transação read-only, antes de calcular pendência. O modo sem cutoff permanece compatível. Recuperação anterior usa o novo bloqueio e a demonstração PAPER acrescenta dois checkpoints de impossibilidade retrocausal (abertura e runner). Testes com SQLite, abstinência de rede, sem writes e saídas sanitizadas. Issue #421 e branch `work/j6-pre12-auto2-event-causal-cutoff`. CI e merge ainda exigem evidências; nenhuma VPS, coleta J1, conta, ordem, testnet/live, release, migration ou gasto.


## J3/PRE26 #423 — diagnóstico adversarial OOS/risco multicenário, 31/10/2026

Base observada `main=bdb7fcdd7474a842e46eeb2c71249ec933b1bf95`, zero PRs abertas; J6 PRE12/PR #422 integrada e CI pós-merge verde. PRE26 introduz política tipada com limites de amostra, liquidação proxy, ambiguidade, perda por barra, drawdown e ramo adverso por fold **para cada cenário** PRE22, sem aceitação por média ou cenário melhor. Verificações de integridade cruzam contagens OOS, matched LONG e fingerprints. CLI privada reutiliza grid 1x/Nx já calculada, com opt-in e limites obrigatórios; sem novo acesso a arquivos privados. Testes para 1x/50x, tendencia sintética, flat/zero exposição, taxas, permutação, falsificação de fingerprint, limites inválidos e privacidade. Issue #423, branch `work/j3-pre26-robustness-oos-screen`. CI, revisão e merge não presumidos; J1 #319 sem resultado verificável VPS. Sem mercado, ordem, testnet/live, migration, release, deploy ou gasto.


## J3/PRE27 + J6/PRE13 — caminhos intrabar e stop ausente (#425), 01/11/2026

Base verificada `main=5c59103fa0718ed80e8e4bcb29daa40c6825eee1`, 0 PRs abertas; PRE26 #423/PR #424 integrado, Linux/Windows/Chrome verdes. PRE27 adiciona simulação determinística e explicitamente condicional em dois caminhos intrabar e dois estados hipotéticos de STOP, com custos, margem, funding e limiar de liquidação proxy PRE21. Agrega por fold/scenario nas decisões causalmente congeladas PRE22 (fingerprint e contagens validados), mede diferença frente ao pior envelope PRE21, sem trocar estratégia. Novo opt-in no replay privado `--audit-oos-path-outage` só com par 1x/Nx, sem novos arquivos. J6/PRE13 adiciona contrafactual isolado à demo PAPER sem injetar ordens/fills de execução. Testes LONG/SHORT, ambiguidade, piora por outage, 1x/50x, custos, permutação e integridade OOS. Issue #425 e branch `work/j3-pre27-stop-outage-intrabar-paper`. Aguardar CI e revisão SHA antes de merge; J1 #2/#319 permanece sem evidência privada de execução VPS, nunca reiniciar. Nenhum GET de mercado, trading real, testnet/live, credenciais, deploy, migração ou gasto.


## J1/EXIT5 #427 — recuperação da prova VPS de 50 ativos (01/11/2026)

Fatos comprovados: o usuário rodou diagnóstico read-only na VPS; `capture_exit_code=1`, `audit_exit_code=0`, 50 ativos, 36.000 candles 1h, 720h cada, 50 páginas, PIT único `2026-10-31 15:00 UTC`, `sqlite_integrity_passed=true`, `private_page_replay_passed=true`. Erro factual: `provider_rate_limit_no_retry`, retCode `10006`, etapa `closed_kline_24h`, após 157 GETs, captura já encerrada. A VPS estava no checkout `c852c4002b84b74be24b1dd986154c242971d09e`. Nenhuma mutação/GET foi executada nesta sessão pelo assistente. O caminho antigo `resume_private_bybit_j1` suporta apenas 13 ativos, então EXIT5 amplia para 50 dentro de `expanded-52` e catch-up de janelas 1..72h, preservando 720h iniciais. Dados existentes, ranking, flags live, e PIT atual não são presumidos marketwide. Issue #427, branch `work/j1-exit5-resume50-bounded`. CI e revisão obrigatórias antes do merge, sem deploy automático remoto. J1 #319 ainda aberta até 2 PIT posteriores reais confirmados pelo auditor VPS.


## J1/OPS1 #429 — observabilidade do EXIT5 (01/11/2026)

Titular VPS: pré-auditoria 50 ativos/36.000 candles/1 PIT, backup e SHA `c3e199487e9ac807d8cc2a26b78529dcbb641b7a`, quatro testes PASS. O worker owner-only PID 905841 reportou `current_pit_verified` com 156 GETs e `waiting_for_next_closed_hour` às ~06:18 UTC. Não há auditoria final no checkpoint de engenharia; **não declarar 3 PITs comprovados**. Issue #429: novo leitor local de relatório `scripts.observe_private_j1_exit5` com 28 testes POSIX offline PASS, sem rede nem SQLite, e contrato `docs/J1_OPS1_STATUS.md`. Coletor 24/7 ainda não existe em produção. J1 #2/#319 abertas.


## J1/OPS2 #429 — ranking por janela local WebSocket offline (01/11/2026)

A execução EXIT5 da VPS terminou com `resume_exit_code=1`, Bybit `retCode=10006` após 168 GETs; auditoria `audit_exit_code=0` atestou 37.470 candles, 51 ativos históricos, 50 no último PIT, 2 snapshots, cobertura inicial 720h e replay/SQLite íntegros. **Ainda faltam prova de 3 PITs e Top50 mercado** (#319/#2 abertas). A próxima implementação #429/OPS2 calcula ranking local causal por 24 velas fechadas usando journal WebSocket offline; abstenção se qualquer candidato revisado faltar, sem repetir GET em fixture. Nenhum serviço 24/7 ou conexão real ativado.


## J1/OPS3 #429 — controlador WebSocket finito (01/11/2026)

Entrega proposta no ramo work/issue-429-ops3-ws-ack-supervisor-lock, base main=8b4a358a3e6f96dd7b0cce1a388ab2dbaa5116e3. Implementa protocolo de subscribe/ACK com até 52 tópicos, heartbeat/pong, conexão/reconexão sob orçamento, lock exclusivo POSIX e relatórios sanitizados, usando journal WS já existente. EXIT5 owner-only terminou com 10006 após 168 GETs; auditoria íntegra 37.470 candles, 51 históricos, 50 seleção, 2 PIT, faltando terceiro PIT. Não há serviço WebSocket real ativado nem acesso remoto VPS; J1 #2 e Top50 #319 continuam abertos.


## J1/OPS4 #429 — piloto finito WS sem ranking REST repetitivo (01/11/2026)

Entrega de engenharia no ramo work/issue-429-ops4-owner-ws-catalog-pilot, sobre main=2756b583c82235bf41ebebc37f3933543b99ebd0 (OPS3 integrado e CI pós-merge verde). Contrato privado owner-only coleta no máximo quatro páginas de catálogo na primeira sessão, valida o escopo revisado de 50 a 52 contratos, persiste metadados em 0600, reutiliza sem GETs posteriores e recusa metadata expirada. Piloto invoca controlador WS OPS3 sob lock de escritor, audita janela de 24h de candles confirmados em journal distinto da SQLite REST, grava último status sanitizado. Não instala serviço 24/7 nem prova feed público ou Top50 global. Evidência VPS preservada: 37.470 candles, 2 PIT, 51 ativos históricos, 10006 em 168 GETs. J1 #2/#319 abertas.


## J1/OPS5 #429 — renovação causal de escopo WS (01/11/2026)

Branch `work/issue-429-ops5-causal-catalog-renewal` derivada da main `3828fefa02b8ee00f145f357423e03ea95381d20`. O piloto passa a renovar catálogo `instruments-info` só ao expirar (48h), com máximo quatro GETs, sem refazer ranking 24h por REST e sem retry 10006. Escopo compatível é acrescentado como epoch PIT privado imutável e journal WS é auditado causalmente; churn bloqueia. Falta serviço 24/7 instalado e homologação WS live. VPS EXIT5 original permanece 37.470 candles, 2 PIT, 51 históricos, 10006 após 168 GETs. J1 #2/#319 seguem abertas. Evidências da PR/CI precisam ser verificadas antes de registrar integração.


## J1/OPS6 #429 — blueprint de serviço off-by-default (01/11/2026)

Prepara pacote de supervisão operacional no branch `work/issue-429-ops6-ws-systemd-service-health`, base `main=cb6455bc7ae630856f5cdb5232b360662e7c8caa`: adaptador de lease 3300s, classes de exit para impedir restart em 10006, template systemd com isolamento, renderizador sem install/enable e leitor seguro de último health owner-only. Testes POSIX locais 17 PASS e compileall PASS, unit `systemd-analyze verify` local PASS; CI/revisão/merge ainda devem ser conferidos. Não instalado na VPS, nenhum mercado ou ordem ativados. Banco REST antigo permanece 37.470 candles, 2 PIT e última falha 10006 após 168 GET. #429 e #319 seguem abertas.


## J1/OPS7 #429 — compatibilidade do ACK WS linear (01/11/2026)

A implantação real segue pendente: OPS7 troca os seis `subscribe` por uma solicitação única de todos os 52 candidatos revisados, permitindo `req_id` ausente/vazio conforme formato Bybit linear sem ambiguidade entre lotes. Testes offline cobrem assinatura única, ACK duplicado/errado, pré-ACK e ausência de ordens. Branch `work/issue-429-ops7-linear-single-ack` derivada de `main=896f5bde924dfe5135faad42172c4744d8c798d7`; confirmar CI/merge SHA antes de declarar integrado. O serviço supervisonado OPS6 continua desativado na VPS. Coleta REST EXIT5: 37.470 candles, 2 PIT, 51 históricos, 10006 após 168 GET. J1 #2/#319 abertas.


## J1/OPS8 #429 — sonda isolada de handshake linear (01/11/2026)

Base main `b46424485e911dd4daebed8c35729ec0161b4ed7`; branch `work/issue-429-ops8-live-linear-52-handshake-proof`. Sonda POSIX owner-only com 52 tópicos candidatos revisados numa inscrição, janela finita <=90s/<=1024 frames, sem persistir, sem REST/ordens, ACK explícito e contadores sanitizados distinguindo assinatura/frames/candle fechado. Documentação D216 e `docs/J1_OPS8_LINEAR_HANDSHAKE_PROOF.md`; confirmar CI e revisão antes de merge. Piloto de persistência e systemd continuam **não homologados** na VPS. Histórico EXIT5 anterior 37.470 candles, 2 PIT, 51 históricos, erro 10006 após 168 GET permanece intocado; #319 marketwide e J1 #2 abertas.


## J1/OPS9 #429 — envelope de frames proporcional ao lease (01/11/2026)

Branch `work/issue-429-ops9-hourly-frame-budget` baseada em `main=7dd4224fb9a854e31d4f9c2d92ee3868ac38d704`, engenharia sem deploy. Serviço OPS6 configurava 3.300 segundos mas usava orçamento implícito de 4.096 frames; OPS9 explicita até 175.696 frames para os 52 tópicos e transforma esgotamento precoce em abstenção / exit 66 sem reinício automático. Default da sonda curta mantido. CI/revisão/merge ainda a comprovar. Prova real VPS 37.470 candles/2 PIT EXIT5 permanece; J1 #2, #319 e OPS1 #429 abertas. Detecção de gaps, retenção, homologação VPS e Top50 global ainda não concluídas.


## J1/OPS11 #440 — rotação segura ao fechamento UTC (02/11/2026)

Branch `work/issue-440-j1-ops11-utc-lease-rotation`, base main `0e7125693037b04c184396529d5ea9c6e80f906f`: política offline de duração adaptativa do serviço WS para encerrar 3 a ~8m após candle UTC, teste exaustivo 3600 fases, template systemd continua desligado. Código de engenharia, não homologação VPS nem prova marketwide. Aguardam-se PR/CI/revisão/merge no SHA. Histórico EXIT5 intocado; J1 #2/#319 e OPS #429 abertas.


## J1/OPS12 #442 — retomada de WS após lacunas (02/11/2026)

Base main `98eba1dbae5b7dbd3a27e0087f6df68fb1594fa3`, branch `work/issue-442-j1-ops12-ws-explicit-gaps`. Modificação offline do journal separado WS: marcadores privados de gap atômicos com candle real, default estrito, opt-in owner pilot; auditoria valida salto e rejeita órfãos, ranking 24h continua abstendo até janela limpa. Testes e docs em revisão/CI; não afirmar PASS/merge sem resultado. Sem SSH/VPS, GET, ordem, custo, deploy ou mudança na SQLite REST EXIT5. J1 #2/#319/#429 permanecem abertas.


## OPS13 #444 — diagnóstico WS privado de 24h e capacidade (02/11/2026)

Branch `work/issue-444-j1-ops13-private-readiness`, base `main=8e37e0e4e7bf78831f15cf9ba08ad92d6e755329`. Implementado auditor read-only owner-only com integridade do journal WS, escopo PIT, grade 24h, gaps, contagem de linhas e projeção de dias; testes POSIX offline e documentação, CI/merge ainda a validar. Sem rede/SQLite REST, ordens ou deploy. J1 #2/#319/#429 ainda abertas, VPS não homologada.


## J1/OPS14 — corrigir teto do probe WS real (02/11/2026)

Base GitHub `cf35e2acefe05f47be2fabed09b066976f0243b6`, branch `work/issue-429-ops14-live-probe-frame-budget`: a OPS8 mantém prova única read-only de 52 tópicos, mas sobe cap de 1024 para 8192 frames (52×90s) e diferencia saturação antecipada como abstenção. Testes adversariais e CLI/documentação atualizados. CI, revisão SHA e merge ainda pendentes. A VPS não foi acessada, #429/#319/#2 seguem abertas.


## J1/OPS15 — prova GitHub-only WS52, isolada da VPS (02/11/2026)

Base main `85c87d5c36ba12b1a3dc04cd816f166e0642c3c2`, branch `work/issue-429-ops8-github-ws52-one-shot`. Workflow owner-only por comentário exato em #429 prepara uma única sonda pública de 45s com até 8192 frames no runner efêmero e logs sanitizados. Testes estáticos, decisão D222 e contrato OPS8 alterados. PR/CI/revisão/merge e execução real ainda por comprovar; VPS e SQLite REST não foram acessados. Validade do registro encerra em 05/11/2026 15:27:39 UTC. J1 #2, universo #319, OPS #429 abertas.


## J1/OPS15 — protocolo público WS52 comprovado no GitHub, VPS pendente (02/11/2026)

Workflow owner-only #41492753422 SUCCESS no `main=ed1f3235445741e82a82b68e7cb3f43aec5e0797`: 52 tópicos solicitados, ACK=1, frames totais=1.069, frames válidos pós-ACK=1.014, 52 tópicos distintos observados, 0 velas fechadas durante 45s. Fonte rede do runner GitHub, não VPS; sem SQLite/REST/ordens/credenciais. `all_topics_delivered_verified=false` e `marketwide_top50_verified=false`; Top50 #319/J1 #2/OPS #429 continuam abertas. A sonda pública não precisa ser repetida para a mesma prova de protocolo. CI pré-merge PR #447 verde; pós-merge validar SHA/run. Próximo gate real: homologar em VPS owner-only sem recomeçar EXIT5; registrar ACK, closes UTC, integridade 24h e soak controlado.


## J1/OPS16 — prova de candle fechado ao cruzar UTC (02/11/2026)

A prova pública GitHub WS52 anterior 41492753422 confirmou ACK e frames pós-ACK de 52 candidatos, mas nenhuma vela `confirm=true` em 45s. OPS16 branch `work/issue-429-ops16-hour-close-proof` prepara uma execução **única**, comentário exato owner-only #429, espera UTC limitada 20min, inicia 30s antes do próximo fechamento, recebe 90s/8192 frames e reporta somente contagens sanitizadas. Nenhum serviço contínuo, credencial, REST, persistência, ordem ou uso da VPS. CI/merge e execução real ainda pendentes até evidência. Top50 #319 e J1 #2 permanecem abertas.


## J1/OPS17 — diagnóstico de validação no fechamento real (02/11/2026)

OPS16 PR #449 integrada em main `145d9074a365f8ba75e8809dd7828bfebe82eb2d`; prova real GitHub runner `41505630514` cruzou janela UTC com sucesso (start 18:59:30Z) e falhou em 19:00:00.429Z: `ws_frame_invalid_abstain` categoria genérica `validate`, 1 ACK, 52 tópicos, 448 frames e 393 válidos após ACK, sem candle fechado comprovado. É erro de validação, **não** prova de incompatibilidade da Bybit nem de falha da VPS. Issue #450/OPS17 branch `work/issue-450-j1-ops17-close-frame-categories` instrumenta apenas categorias allowlist sem dados sensíveis, com testes adversariais. CI/revisão/merge ainda dependem do SHA. Sem repetição de probe, GET REST, dados armazenados ou ordens.


## J1/OPS18 — diagnóstico causal do timestamp no rollover (02/11/2026)

Prova real #41514590636 em SHA `bb58414a032fa9848ef9f439e05e29b1e7e01814`: ACK 1, 52/52 tópicos, 702 frames válidos, 0 closes, `clock_trade_stamp` no fechamento 20:00 UTC. Não sabemos se `timestamp` ficou antes de `start` ou depois de `end`, nem se era vela aberta ou fechada. Issue #452/branch `work/issue-452-j1-ops18-close-stamp-diagnostics`: categorias fixas before/after/open/closed, contagem atômica de fechamentos e modo de quarentena observacional opt-in na **mesma** sonda owner-only. O coletor/SQLite mantêm gates originais; testes/CI/merge pendentes de evidência. Não houve execução live OPS18, acesso VPS, ordens ou alteração do histórico REST.


## J1/OPS19 — endurecer diagnóstico sem perder outras anomalias (02/11/2026)

Revisão em OPS18 mostrou que um `break` após timestamp inválido poderia impedir validação das linhas posteriores e esconder OHLC/confirm inválidos no mesmo row. Issue #456/branch `work/issue-456-j1-ops19-full-frame-quarantine` elimina esse atalho, exige a validação integral das demais regras e só registra quarentena de frame após examinar todas as linhas. O modo normal segue estrito; SQLite, REST e execução real não mudaram. Testes adversariais e D226 adicionados. A prova anterior OPS18 `41521829843` já está em andamento no commit `cd256e13` e não deve ser repetida ou confundida com esta correção. PR/CI/revisão pendentes no momento deste registro.


## J1/OPS20 — medir deslocamento temporal para decisão fundamentada (02/11/2026)

A prova observacional real `41521829843` no runner GitHub (20:59:30–21:01:00 UTC, checkout OPS18 `cd256e13`) terminou SUCCESS, mas `status=ws_timestamp_diagnostic_unverified`: 1 ACK, 52/52 tópicos, 1.931 frames, 1.820 válidos, 52 frames confirm=true e 2 open em quarentena, 54 com `timestamp>end`, zero com timestamp antes do início, zero closes aprovados. O excesso não foi mensurado. OPS19 #456/PR #459 integrada em `main=b0701af94d8c014f6ca5b5a62d7d7792bb75b068` para validar todas as linhas; CI pós-merge ainda a confirmar. OPS20 #460 mede somente excesso em bandas anônimas fixas, sem relaxar parsers. PR/CI e nova prova ainda não concluídos. VPS/Top50/24h continuam pendentes.

OPS20 — Regra de agregação revisada na PR #461: em frames com múltiplas linhas, registrar **somente a banda de maior excedente por categoria open/closed, uma vez por frame**, após validação integral das linhas. A soma das quatro bandas por categoria não pode exceder o número de frames em quarentena dessa categoria. Isso evita dupla contagem e não aprova eventos confirmados.


## J1/OPS21 — auditoria OHLCV puramente offline para anomalia de timestamp (03/11/2026)

Prova GitHub runner [#41569434229](https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/41569434229), 02:59:30–03:01:00 UTC, 52 tópicos; 52 frames confirm=true com `timestamp>end`, sendo 50 na banda 2..1000ms e 2 na 1001..5000ms. Zero closes validados, zero dados gravados/GET/ordens. OPS20 #460/PR #461 integrada `main=bd453bb65ee0b0b9cc6f67f3d2580a5435c34038`; CI pós-merge Linux+Windows `41525893334` e Chrome `41525893272` SUCCESS. A documentação Bybit descreve `timestamp` como último negócio da vela, sem exceção de rollover; os dados não permitem pressupor correção automática. OPS21 issue #462/branch `work/j1-ops21-ws-rest-offline-corroboration`: comparação apenas entre entradas sintéticas/previamente validadas por esquema, com hora, símbolo, clocks, confirm e todos os seis decimais exatos coerentes, retornando relatório sanitizado e **sempre** `ws_candle_approved=false`. Falta CI/revisão/PR/merge; nenhuma validação real REST independente executada. J1 #2/Top50 #319/OPS #429 e contrato de ingestão estrito permanecem abertos.


## J1/OPS22 — corroborar um fechamento real WS×REST sem persistência (03/11/2026)

J1/OPS18–21 confirmaram 52 frames `confirm=true` em quarentena com `timestamp>end` na rede GitHub; a prova 03/11/2026 03:01Z separou 50 excedentes 2..1000ms e 2 excedentes 1001..5000ms, nenhum candle aprovado. OPS21 compara seis campos apenas de entradas sintéticas offline (não comprova proveniência real). Issue #464, branch `work/issue-464-j1-ops22-ws-rest-one-candle`, base main `090780470927bed9a0cd4b16e60763c1c5a7cbf2`: planeja uma prova owner-only de 1 tópico BTCUSDT, uma conexão WS, no máximo um GET REST público após UTC close +1s, comparação OHLCV6 usando auditor OPS21 non-authorizing, com resposta sanitizada e sem armazenamento, ordenação ou ordens. Padrão temporal do auditor e parser persistente permanecem estritos; flag só de comparação com WS cedo não altera journal/ingestão. Código/testes/CI/PR e evidência real pendentes no checkpoint; não declarar proveniência independente, Top50 ou VPS. #2/#319/#429 abertas.


## J1/OPS23 — temporização de coleta pela VPS, desativada por padrão (03/11/2026)

Issue #466; branch `work/j1-ops23-systemd-once-timer` baseada em `main=0c180200189271b91f0e0f001cabb2d465e189f5` e OPS22 PR #465 integrada/CI verde. O disparo por automações ChatGPT falhou repetidamente (registro `requires_user_action=true` e zero comentário-gatilho da OPS22), enquanto a prova WS52 OPS20 precisou de chamada direta no GitHub. O novo design usa `systemd.timer` com data UTC absoluta e uma execução única, que verifica NTP, SHA/árvore, horário, conta POSIX não-root, diretório privado e marker atômico `O_EXCL` antes de aguardar UTC; sem recuperação após atraso. Templates NÃO estão instalados, habilitados ou rodando. Testes adversariais em `tests/test_j1_ops23_once_timer.py`, especificação em `docs/J1_OPS23_VPS_SYSTEMD_ONCE.md`, decisão D230. PR/CI/merge devem ser confirmados antes de liberar deploy. Mesmo após CI o bloqueio de J1 #2, Top50 #319, OPS #429 e prova real OPS22 #464 continua; nenhuma vela confirmada aprovada, trade, REST/WS nem alteração de banco neste bloco.


## J1/OPS25 — problema de frame pré-ACK no teste VPS de 03/11/2026

A VPS comprovou início do timer `22:45:00Z` e tentativa finita até `22:59:32Z`, mas primeiro frame WS antes da confirmação de subscribe causou `ws_preack_abstain` (`ws_frames=1`, `rest_gets=0`, `fields_compared=0`). O claim de uso único permanece presente. Issue #469/branch `work/issue-469-j1-ops25-preack-bound` implementa descarte bounded de até oito envelopes de mercado antes do ACK e exige ACK válido + frame **posterior** para qualquer comparação. Nenhuma leitura REST, coleta histórica, ordem, reinício ou instalação foi executada nesta correção de código; teste real de WS×REST e homologação de Top50/J1 continuam pendentes. CI/revisão/merge devem ser provados antes de marcar integrado.


## J1/OPS26 — teste VPS 2 e correção estrutural (04/11/2026)

A segunda sonda de candle na VPS foi de fato executada pela janela UTC: 26 frames WS, `ws_envelope_abstain`, 0 GET REST, 0 campos comparados, tentativa isolada consumida. Hipótese plausível, não confirmada, é incompatibilidade com formato multirow; a saída sanitizada não identifica o motivo exato. Issue #472 implementa diagnóstico por categorias fixas, tratamento de até oito linhas pós-ACK com validação completa e seleção única de candle fechado apenas para auditor não autorizador, sem mudar ingestão. Código/CI/merge e nova homologação da VPS devem ser evidenciados separadamente; cron antigo não deve ser reexecutado. J1 e Top50 continuam abertos.


## J1/OPS27 #474 — gate de timestamp WebSocket antes de 24h (04/11/2026)

OPS26 comprovou timer one-shot e igualdade 6/6 WS×REST de um único candle BTCUSDT do mesmo provedor na VPS (29 frames, 1 GET, 0 ordens/armazenamento); três markers preservados, timers desabilitados, sem 24h ativado. A anomalia `timestamp>end` observada em OPS18–20 permanece incompatível com o parser estrito da coleta: coincidência de valores de mercado não certifica causalidade. OPS27 prepara auditor offline por bandas de excedente e confirmação, testes de referência/duplicata/multirow/clock adversariais, e critérios de no-go em `docs/J1_OPS27_CAUSAL_ROLLOVER_GATE.md`; código da ingestão não é afrouxado. J1 #2/Top50 #319/OPS1 #429 ainda abertas e sem prova de serviço 24/7. CI/merge específicos devem ser confirmados.


## J1/OPS28 #476 — política causal pré-ACK para supervisor (04/11/2026)

A revisão da OPS1 detectou que o supervisor multiativo `bybit_ws_supervisor.py` permitia replay de frames de mercado guardados antes da confirmação de assinatura, divergindo do probe OPS22/decisão D231. A OPS28 altera somente supervisor/testes: pré-ACK estrutural do tópico esperado é contado e descartado sob limite 128; ACK só libera quadros **novos**; frames inesperados ou acima do limite falham fechados sem escrita. `early_frames_buffered=0` e `preack_frames_discarded` tornam comportamento observável de forma sanitizada. Parser temporal estrito e quarentena D233 não são alterados. Branch/CI/merge devem ser verificados; serviço 24h e Top50 marketwide não estão homologados.


## J1/OPS29 #478 — simulação de continuidade trans-horária (04/11/2026)

A correção OPS28 foi integrada em `main=87f135a50bb4f40a1b7b205c0874ec37c73a0232` e 3/3 CI pós-merge aprovadas; nenhuma PR aberta na revisão inicial. A OPS29 adiciona `j1_ws_multihour_soak.py` e regressões para 30 horas sintéticas de 2 membros, uma sessão limitada a cada hora, 24h de warm-up e 7 decisões fechadas sucessivas, incluindo reconexão e descarte pré-ACK. O contrato exige auditoria SQLite real da fixture a cada fechamento, ACK e o mesmo fingerprint PIT, abstenção em gap, replay, conflito, clock inválido ou falha de integridade; sem legitimidade de feed real. Branch `work/issue-478-j1-ops29-multihour-soak`, CI/merge devem ser provados. VPS, sistema operacional e dados financeiros permanecem intocados. J1 #2, OPS1 #429 e Top50 #319 abertas.


## J1/OPS30 — observação WS shadow sem gravação (04/11/2026)

Após simulação offline OPS29 de 30 horas e a prova real OPS26 de igualdade 6/6 em um candle BTCUSDT, a admissibilidade causal `timestamp>end` ainda bloqueia a promoção automática do feed ao journal 24/7. A issue #480 acrescenta observador independente de uma sessão WS finita, somente contadores anônimos por tópico/fechamento e bandas de timestamp (inclusive fora de end), preservando todas as validações de row exceto o predicado de pesquisa D233. Nenhum candle, símbolo, preço ou horário de negociação é armazenado/logado. CLI owner-only requer opt-ins de rede/WS/região; padrão não conecta. CI/merge e qualquer ativação VPS são etapas separadas. J1 #2, OPS1 #429 e Top50 #319 abertas.


## J1/OPS31 #482 — preparo do piloto shadow owner-only na VPS (04/11/2026)

OPS30 #480/PR #481 integrada, CI pré e pós-merge 3/3 SUCCESS em `main=6bf647aa354abfe5228a34be0a84a5ff687ca0f3`. Issue #482, branch `work/issue-482-j1-ops31-shadow-one-shot`: novo launcher de timer absoluto, claim privado, render-only systemd, validação de retorno/histogramas e regressões adversariais; D237 e `J1_OPS31_SHADOW_ONESHOT.md`. Código aprovado não equivale a coleta real. VPS ainda no SHA observado `229969952c3c0bcd06b35f7b828eac21c9bd1498`, três claims intactos, serviço contínuo off. PR/CI/merge do OPS31 exigem provas separadas; #429 OPS1, #319 Top50 e #2 J1 abertas.


## J1/OPS32 #484 — decisão causal offline (05/11/2026)

OPS31 #482 está concluída com evidência real da VPS: 229 frames, 2 fechamentos únicos, ambos com `timestamp>end`, sem REST/writes/ordens, serviço SUCCESS, timer desabilitado e 4 claims preservados. D238 declara NO-GO para promoção dos candles Bybit WS e para coletor 24h. Branch `work/issue-484-j1-ops32-causal-source-decision` desenvolve avaliador offline Bybit V5/Binance USD-M WS/REST com fechamento explícito, clocks, anti-lookahead, OHLCV Decimal, unidade de volume e quarentena; 15 testes focais executados localmente e PASS. **PR/CI/merge ainda precisam de confirmação independente**; código offline não prova feed live nem escolhe venue final. Próxima gate: CI, review e merge sem deploy se verde. J1 #2/OPS1 #429/Top50 #319 continuam abertas.


## J1/OPS33 #486 — preparação da alternativa causal Binance (05/11/2026)

OPS32 #484/PR #485 integrada em `main=ccbb62406c8af46b1a3e23cedab7db0e327450f9`, CI pré e pós-merge 3/3 verde. OPS33 branch `work/issue-486-j1-ops33-binance-shadow-once`: implementação offline de 2 tópicos públicos Binance com `k.x` e gate OPS32, clock/ACK, contador sanitizado, opt-in non-root, lançador isolado one-claim e templates `systemd` sem instalação; 20 testes locais PASS sob shims de dependência para unidade focal (não prova integração completa). CI/PR/merge exigem gates reais SHA. Ainda NO-GO para serviço 24h e Top50. VPS OPS31 teve 2/2 closes Bybit em quarentena; timer desativado e claims preservados.


## J1/OPS34 #488 — auditoria de contrato e Top50 Binance offline (05/11/2026)

OPS33 #486 fechada: VPS Binance 178 frames, dois closes causais, timer disabled, cinco claims preservados, nenhuma gravação/ordem. Branch `work/issue-488-j1-ops34-binance-pit-top50` a partir de `main=7964fa4d149eca64ddfe82df7851470b1b5c7a3a`, sem PR aberta na inspeção inicial. `j1_binance_top50_pit.py` e regressões adversariais (26 testes locais via shims compatíveis, **CI integrada ainda gate separado**) + guia D240. `marketwide_top50_verified=false` e `usdm_contract_verified=false` sem autenticação/censo/24h reais de todo o mercado. Próximo: review, CI PR Linux/Windows/Chrome, merge sem deploy se verde e CI pós-merge. Não repetir sondas OPS31/33, nem iniciar 24h/ordens.


## J1/OPS35 #490 — preparação de auditoria Binance metadata-only (05/11/2026)

OPS34 #488/PR #489 integrada em main `1dffc83277aacd73c29207fc942674a9ce2ec253`, CI 3/3 pré e pós verde. OPS35 branch `work/issue-490-j1-ops35-binance-metadata-once` desenvolve GET-only exchangeInfo via cliente limitado (2 GETs, 2MiB, 8s, sem retry e sem credenciais), catálogo pre/post, registry PIT as-of, saída sanitizada e zero escrita/ordem. 16 testes locais PASS com shims; CI e merge ainda precisam ser verificados separadamente. Região, quota e registros atuais não foram testados na VPS. Top50 marketwide, contrato autenticado e coletor 24/7 continuam NO-GO.


## OPS35 D242 — separação de censo e identidade (05/11/2026)

Branch `work/issue-490-ops35-catalog-only-observation` preparada a partir de `main=b3c4473cd7d961642a6ccd9813aada1c5db36e9e`; implementa modo catalog-only explícito para metadata Binance sem registro PIT, flags sempre false, e reforça expiração do modo de identidade durante a janela de dois GETs. 26 testes locais do probe + 26 do ranking OPS34 em ambiente de shims PASS; integração GitHub/CI/merge requer comprovação independente neste checkpoint. Nenhum acesso real de mercado, deploy ou alteração SQLite/ordens. #490 permanece aberta até prova owner-only de metadados. J1 #2, #319 e #429 abertas.


## J1/OPS36 #493 — replay Binance WS 24h offline (05/11/2026)

O titular não tem acesso à VPS; OPS35 #490 execução real fica pendente. Na main `ad0022e3cd94c8672013183eb7e5079a40f5a8c5` foi iniciado módulo offline `j1_binance_ws_24h_replay.py` + testes adversariais e guia D243, sem rede, SQLite, timer ou trading. Contratos OPS32/34 reutilizados para 24 fechamentos de cada ativo de amostra revisada, quote turnover determinístico. É pesquisa sintética não homologada e não prova Top50. PR/CI/merge devem ser comprovadas antes de declarar prontidão. J1 #2, OPS1 #429, Top50 #319 e OPS35 #490 abertas.

J1/OPS37 #495: VPS OPS35 #490 atualizou main ad7b8f03e8ae1ccbec2d43b25513b5d4ff5e7de5, passou 52 testes, criou claim unico, teve requests_attempted=1/responses_validated=0/status=metadata_transport_or_validation_abstain, 0 writes/ordens. A causa nao foi observada. OPS37 prepara status de estagio e categorias fixas, testes e D244, sem repetir a captura; CI/merge exigem comprovacao. J1 #2, Top50 #319, OPS1 #429, OPS35 #490 abertas.


## J1/OPS1 D245 — observador de saude local (06/11/2026)

Primeiro bloco seguro sem VPS da #429: auditor `j1_local_health.py` sobre SQLite existente em modo somente leitura, 24 candles 1h fechados, checkpoint e PIT de amostra. CLI isolada sem rede, writes, ordens ou agendamento. Testes locais em fixture: 15 PASS no desenvolvimento focal; CI integrada na PR e pos-merge sao evidencias separadas. Nunca classificar amostra 50 como Top50 marketwide; #319/#429/#2 continuam abertas. Ver docs/J1_LOCAL_HEALTH_READONLY.md.


## J1/OPS1 D246 — observador SQLite v2 (06/11/2026)

Inspecionada main `4023aae65f7eea4a291e2ad55878350870b91adf` (#497), issue #429 e supervisor WS preexistente. Escolhido corrigir falsa sensação de saúde do observador D245: a v1 lia apenas timestamps/quality e nao verificava os preços/volumes, permitindo linha malformada em amostra estruturalmente completa. Branch `work/issue-429-j1-ohlcv-health-integrity` adiciona verificação integral dos OHLCV Decimal, schema e unicidade dos checkpoints + testes adversariais. Resultado local e CI ainda precisam ser comprovados; zero acesso VPS, rede, SQLite real ou trades. Top50 e J1 permanecem abertas.


## J1/OPS1 D247 - leitura isolada de WS owner research (06/11/2026)

Main de base verificada `115cd8f38f6f135702d3dcf2a530d67b0ad021d2`; #429 aberta e nenhuma PR aberta no preflight. Branch `work/issue-429-j1-ws-owner-readonly-audit` prepara auditor offline do SQLite `ws-confirmed.sqlite`, que nao tem as mesmas tabelas do SQLite historico de D246. Reusa validadores reais do journal e PIT, nao cria segundo supervisor. Prova offline e CI no SHA da PR pendentes neste registro inicial; nenhum deploy, GET, VPS ou ordem. Top50 segue nao homologada.


## J3/PRE28 #500 — risco causal de correlação (06/11/2026)

Verificada main `22abacd43307346cba658f180f04d224c6a3dfae`, sem PR aberta, J1 #2/#319/#429 bloqueada por provas operacionais reais. Issue #500 criada; branch `work/issue-500-j3-pre28-causal-correlation-gate` desenvolve política opt-in de correlação por pares e check de risco PRE20 por prefixo de marcação (sem olhar futuro). Limites e limitações em D248 e docs/J3_PRE28_CAUSAL_CORRELATION_GATE.md. CI, SHA da PR e merge exigem comprovação independente; nada foi executado na VPS, exchange, testnet ou live.


## J1/TOP50 D249 — prova real e censo integral preparado (06/11/2026)

Prova owner VPS `VPS previamente identificada no terminal do operador`: re-auditoria SQLite exit0, 37470 candles reais em 51 series/50 selecionados, 2 PITs (0 consecutivos no final), último PIT 01/11 06:00 UTC; Bybit catálogo real 930, filtros basicos 822, ticker 822; 50 candidatos ticker consultados com 1200 klines fechadas UTC de 24h, 52 GET, 10/10 Top10 coincidente só na amostra, 0 writes/ordens. Falta cobertura dos outros 772 e identidade independente. Issue #502 e branch `work/issue-502-j1-basic-marketwide-24h-replay` preparam recenseamento offline TDD e replay de lote com DB separado, sem rede no CI; CI e prova real global ainda pendentes neste checkpoint. D249, docs/J1_TOP50_CLOSED24H_MARKET_CENSUS.md.


## J1/TOP50 D250 — falha real e correção de diagnóstico (06/11/2026)

Titular VPS executou D249 #503 com SHA `ec8a7d15e30252fea2e585945dd8ceaf0462e136` e recebeu `status=abstain`, `failure_stage=kline`, `requests_attempted=6`, `completed_contracts=4`, `validated_closed_1h_rows=96`, `remaining_contracts=818`; `provider_ret_code=null`. Nova leitura **sem rede** confirmou 822 escopo, 4 concluídos, 96 velas, 0 parciais, SQLite íntegro, UTC window 06/11 13:00. Resposta do quinto GET não está em cache, causa exata não é recuperável. Branch `work/j1-502-abstain-classification` desenvolve status/failure_code allowlisted e regressão, sem novos GET/ordens/deploy. #502/#319/J1 abertas; somente CI e nova prova real poderão promover o estado.


## J1/TOP50 D251 — correção de parser após prova real (06/11/2026)

VPS realizou re-prova D250 (1 catálogo + 1 kline): 822 contratos técnicos, 4 concluídos, 96 velas, 818 pendentes, janela 06/11/2026 13:00 UTC, `status=abstain`, `failure_code=invalid_candle_decimal`, `failure_category=candle_integrity_or_time`. Sem comprovante do campo e lexical do valor; somente rejeição decimal foi demonstrada. Branch `work/issue-502-j1-census-bounded-decimal-lexemes` passa a aceitar notação científica Decimal finita/limitada e disponibiliza campo inválido como enum seguro; sem trocar janela, pular ativo, remover contrato, rede ou ordens. Evidência de CI/merge e nova observação VPS continuam gates separados.


## J1/TOP50 D252 — 20 contratos reais, incompatibilidade de símbolo (06/11/2026)

VPS executou lote sequencial no SHA `8fa321ef04a8cabeaead88b2c4ba61e4f94caa47`, encerrou `abstain` em `kline/invalid_kline_window` depois de 16 GETs, com 20/822 contratos completos, 480 candles e 802 pendentes, sem writes ao histórico legado nem ordens. Comparação do código revelou `_catalog` aceitando até 32 caracteres e transporte limitando `[A-Z0-9]{2,24}USDT`; rejeição local anterior ao GET é compatível com divergência, mas símbolo exato não foi registrado. Branch `work/issue-502-j1-symbol-shape-contract` alinha forma técnica base 1..28 + USDT e testes de fronteiras. Integração e nova prova VPS ainda requerem CI e SHA. Preserve janela original 2026-11-06 13:00Z, sem reset, retry ou skip silencioso.


## J1/TOP50 D253 — 247 completos, curto histórico observado (06/11/2026)

VPS owner com SHA `a82bd25b48951984d18e6d55ae7c326305513025`: 5 testes de forma + 16 de censo OK, lotes: 21/504 (2 GET), 141/3384 (121 GET), 247/5928 (108 GET) e `abstain/kline_not_24_closed_hours` em 822 candidatos técnicos, 575 pendentes. Nenhuma ordem, histórico original intacto. Causa curta ainda SEM prova de listagem recente. Branch `work/issue-502-j1-incomplete-24h-survey` D253 implementa observações incompletas persistentes 0..23 com replay/hash e survey completo com abstenções, preservando janela UTC e posição no catálogo. Ranking marketwide segue não verificado se um membro for curto; CI/PR/merge/prova VPS necessários separadamente.


## D256 — auditor de censo somente leitura (06/11/2026)

Prova D255 owner no SHA `cdc2a125bb224b143010044675facdbe4f8be89e`: 822/822 contratos básicos inspecionados; 819 completos, 3 short, 19.656 candles completos + 6 observações short, 0 pendentes. Digest apenas do Top50 entre completos `b4e4884d28e4a4b385c94ea521201006242d449828d575a56f01cb2b70b8faaa`. Top50 global, crypto-only e continuidade continuam não validados. D256 implementa auditor independente, offline e owner-only de replay do SQLite privado e identifica que entre os 715 inspecionados da D254 e 822 da D255 há 107 novos, mas a última execução informou somente 48 GETs. Se as provas forem adjacentes, mínimo de 60 inspeções carecem de proveniência por sessão observada; não inferir ausência de coleta, nem afirmar causa. Script, teste e guia em `scripts/audit_j1_marketwide_checkpoint.py`, `tests/test_j1_marketwide_checkpoint_audit.py`, `docs/J1_D256_MARKETWIDE_READONLY_AUDIT.md`. PR/CI/merge não comprovados neste checkpoint inicial. #502/#319/#429/#2 permanecem abertas até os critérios faltantes.


## J1 D257 — fila de identidade com censo já auditado, sem GET (06/11/2026)

Ponto de partida real D256 na VPS: 10 testes PASS; 822/822 contratos técnicos inspecionados, 819 históricos 24h completos, 3 short (6 velas), 19.656 candles validados, zero GET/write/ordens, hash do Top50 subset `b4e4884d28e4a4b385c94ea521201006242d449828d575a56f01cb2b70b8faaa`. A próxima revisão não consulta Bybit novamente. Nova `scripts/triage_j1_marketwide_identity.py`, teste adversarial e documento D257 com reuso de D256 e `CryptoRegistryHistory`, auditam sobreposição e fila de revisão com registro de 52 bases vencido para 06/11. Ainda não é elegibilidade contemporânea. CI/merge/prova de VPS específicas D257 são gates separados, não foram comprovados nesta nota inicial. J1 #319/#502/#429/#2 abertas.


## J1 D258 — identificadores de prioridade somente com opt-in local (07/11/2026)

VPS D257 owner: 8 testes PASS; 822 técnicos inspecionados, 819 completos, 3 curtos, 52 bases com referência histórica dentre completos, 19/50 no Top50 completo-subset e 31/50 sem referência; 767 completos ausentes do registro. Manifesto histórico com idade `682341000ms` (>7d), portanto **não elegível temporalmente**. D258 adiciona opção local `--include-public-symbols` ao CLI de triagem, desativada por padrão, para mostrar identificadores públicos e sinal de referência histórica das 50 linhas prioritárias e dos short separados, sem divulgar valores financeiros nem liberar negociação. PR/CI/merge e prova real D258 devem ser registrados separadamente. #319/#502/#429/#2 abertas.


## J1 D259 — TradFi misturado no Top50 bruto identificado (07/11/2026)

D258 owner VPS confirmou 819 completos/3 curtos, 11 testes PASS, top50 19 referências de registro vencido e 31 sem referência. Evidência oficial Bybit data de 26/08 e 19/10 permite identificar 21 dos 50 como contratos TradFi; os 3 short `DUOLUSDT/FISVUSDT/FNUSDT` foram listados em 06/11 às 11h UTC como TradFi, duas horas antes do corte 13h. D259 registra evidências negativas versionadas, marca 21 como `bybit_tradfi_documented_retrospective`, mantém 19 como `archived_crypto_reference_only` e 10 como `identity_unresolved` na amostra REAL, mas estas contagens ainda dependem de execução de código D259 na VPS. Todos estão bloqueados para operações. Não presumir que 21 sejam a totalidade TradFi entre 822, nem que 19 sejam crypto-only no PIT atual. Próximos gates: CI/PR/merge sem deploy, depois prova VPS read-only. #319/#502/#429/#2 abertas.


## J1 D261 — fronteira offline de revisão de identidade (07/11/2026)

Prova VPS real D259: 14 testes OK, 822 inspecionados, 819 séries 24h, 3 short, Top50 bruto 21 TradFi/19 registros antigos/10 não resolvidos, zero GET/ordem/escrita e digest `b4e4884d28e4a4b385c94ea521201006242d449828d575a56f01cb2b70b8faaa`. D261 cria catálogo hipotético de identidade (10 símbolos) com colisões, aliases, metais tokenizados e URLs de pesquisa, sem afirmar verificação. Triagem D257 reusa o SQLite existente para preparar uma **fronteira pesquisável, não negociável**, de até 50 séries completas fora do conjunto de negativos documentados, que não é exaustivo. Contagem e digest sanitizados; rank e nomes só sob opt-in. Nenhum reset de censo ou mudanças de sistema. Head/CI/PR/merge D261 exigem prova específica, não inferir de commits antes da verificação. J1 #319/#502/#429/#2 continuam abertas.


## J1 D262 — regressão de contrato de símbolo diagnosticada (07/11/2026)

Prova D261 na VPS: 6 testes de crosswalk e 16 de triagem PASS, mas CLI real `abstain/sqlite_replay/registry_or_storage_validation_invalid` com 0 GET, 0 DB write e 0 ordens. O problema provável é divergência entre contrato de base unitária D256 e regex D261, não corrupção comprovada dos dados. D262 corrige regra da fronteira (base 1..28, sufixo USDT) e adiciona testes SQLite completos para `XUSDT` fora do Top50, limites 32 total e sanitização de falha. **Nenhuma evidência nova da VPS ainda**: manter D261 sem aceite operacional até rerun. PR/CI/merge sujeitos a gates; #319/#502/#429/#2 permanecem abertas.


## D263 — triagem negativa de metadados atuais, com J1 ainda aberta (08/11/2026 UTC)

#502 encerrada como **survey básico + auditoria** com provas owner de 822/822 inspecionados, 819 completos e 3 short documentados, 19.656 velas completas e 25 testes D262 PASS na VPS; não homologou Top50. Issues #319/#429/#2 continuam abertas. Nova auditoria D263 read-only compara catálogo contemporâneo Bybit de instrumentos lineares com membros do SQLite congelado, classifica apenas indícios TradFi atuais de `marketRegion`/`underlyingTicker`, 1 GET owner opt-in sem rebaixar freios de rede, logs só contagens e timestamps. Qualquer falta de campos, paginação ou temporalidade não autentica identidade cripto; CI e prova owner D263 são gates separados, ainda não comprovados no momento deste registro.


## D264 — sidecar de indicadores contemporâneos sem rebaixar gates (08/11/2026 UTC)

D263 owner PASS (8/8): 297/822 com indicadores atuais TradFi, 525 sem indicação e **não cripto aprovados**, 24 negativos D259 documentados (3 sem indicação). D264 acrescenta opção privada explícita para persistir apenas a lista atual dos indicadores em artefato imutável, novo GET owner-only se autorizado, com replay offline read-only do censo 819 completos e pesquisa de 50 após overlays contemporâneos. A execução real D264 e classificação independente PIT não estão provadas nesta nota; CI/PR/merge separados. #502 CLOSED somente censo técnico; #319/#429/#2 OPEN. Detalhes em `docs/J1_D264_PRIVATE_CURRENT_NEGATIVE_SNAPSHOT.md`.


## J1/D265 — descoberta de Brent Oil e revisão de dez nomes (08/11/2026 UTC)

Owner D264 repetiu replay offline exibindo 10 símbolos públicos, não valores de candles: BZ, WLFI, CAP, CYBER, CLANKER, XPL, FARTCOIN, DGAI, PONS, ASTER. D265 encontrou anúncio oficial da Bybit `BZUSDT` como Brent Oil, mesmo sem sinal `marketRegion`/`underlyingTicker` na captura D264. Filtro negativo documental cresce para 25; sete pistas de token, um caso CLANKER colidido e DGAI sem ID. A classificação segue `research-only`, não Top50 elegível; #517/#319/#429/#2 continuam abertas. O código/CI/merge e replay privado D265 exigem provas distintas.


## J1/D266 — validador offline de evidências sem promoção (08/11/2026 UTC)

D265 VPS operacional: 30 testes PASS; 297 vetos TradFi atuais + BZ Brent Oil documental = 298 dos 819 completos excluídos somente da pesquisa; fronteira 50 = 30 referências antigas, 18 hipóteses, 2 desconhecidas, raw digest e snapshot D264 inalterados. D266 fornece verificador offline de dossiês de contratos, com checks causais de URLs independentes, segurança, SHA256 e vetos; `identity_approved=false`, `eligible_top50=false` invariantes. Testes, docs e PR têm gates próprios; sem evidências reais adicionais de token/mint, nenhum dos 50 foi certificado, nem coleta 24/7 homologada.


## J1 OPS/D267 — pré-voo read-only do serviço WS (#521)

D265 owner aprovado com 30 testes, 819 históricos, 298 vetos de pesquisa, 50 fronteira (30 referências antigas + 18 hipóteses + 2 desconhecidos). D266 PR #520 já merged/CI completa no SHA `203758c563ac59b51ad484b5e6533daae6ee8491`, entrega validador offline de dossiês. D267 #521 é bloco paralelo em #429: diagnóstico único do status systemd, janela privada WS e último health, sem ativação ou GET. Main preflight SHA `203758c563ac59b51ad484b5e6533daae6ee8491`; validar PR/CI/merge e VPS antes de afirmar qualquer continuidade. #319/#429/#2 abertas. Nenhum sistema contínuo ativado por esta mudança.


## D268 — pré-voo de instalação WS sem deploy (09/11/2026)

Prova D267 VPS: 9 PASS, unidade `cia-j1-ws-owner.service` not-found/inactive, nenhum `ws-confirmed.sqlite` na árvore pesquisada, 0 requests/ordens/DB modified; #521 CLOSED, #429 OPEN. D268 cria ferramenta de validação POSIX owner-only do template/off-by-default e da pasta privada planejada, sem instalar unidade, criar banco/diretório ou emitir WS/GET. Faltam gate de implantação, refresh causal de escopo <=48h, identidade crypto-only #319 e prova de 24h contínuas. CI/PR/merge e avaliação VPS D268 exigem evidência própria.


## D269 — replay multi-epoch do escopo WS existente (09/11/2026)

D268 owner VPS **10 testes PASS** em `be6af1747436a990e7a1720adfe93896e24aa591`: `private_directory_requires_owner_provisioning`, template válido, serviço ausente, checkout limpo, 0 rede/writes/ordens. Issue #523 CLOSED apenas para pré-voo. Revisão de #525 identificou renovação de 48h existente e testes de expiração/quota/churn. D269 adiciona testes de 98h/3 épocas e rejeição tardia sem perda silenciosa; CI/PR/merge ainda exigem prova separada. #429 ainda serviço WS não instalado, #319 identidade crypto-only e #2 J1 abertas.


## J1/M1 — primeiro writer REST incremental hourly, sem instalação (09/11/2026)

Preflight `main=68d9d72677fd6dc11a8848d7f2b0b7c0c6cbba0e`, zero PRs abertas. Após uma sequência de auditores offline sem serviço instalado, M1 implementa `j1_rest_incremental_owner.py` (janela fechada UTC, novo SQLite, cursor+digest por contrato, no overlap com censo D264, fail-stop provider), CLI, modelos systemd oneshot+timer OFF e testes de persistência/retomada. Não afirmar CI, merge ou prova VPS antes de conferi-los. #429/#319/#517/#2 permanecem abertas; nenhum deploy, envio de ordens ou acesso financeiro.


## J1/M2 — hardening do writer REST (09/11/2026)

Issue #528; branch `work/issue-528-j1-m2-hourly-rest-safety`. Inspeção do M1 integrado detectou que o check da janela UTC no começo aceitava resposta lenta após HH:15 dentro da mesma hora. M2 adiciona guard após GET e antes de publicação, e latch de quota/integridade sob flock do escritor, com regressões de tempo fake. Este registro documenta somente código proposto; CI, revisão, merge e provas da VPS precisam ser confirmados separadamente. #429/#319/#2 abertas; não há autorização de serviço/ordens/marketwide.


## J1/M3 — canário REST de duas horas preparado (09/11/2026)

Preflight main `01bffb798737d7da8eeef1659f18f6ddc3bb8b30`, PRs abertas=0. Issue #530: orquestrador novo `scripts/run_j1_rest_twohour_canary.py`, testes fake-clock `tests/test_j1_rest_twohour_canary.py` e runbook `docs/J1_M3_REST_TWOHOUR_CANARY.md`. Duas horas UTC consecutivas N=2, base D264 somente leitura, saída separada e auditoria SQLite independente (50 velas, 2 publicações, digests e cursores); sem timer, sem GET no CI. Evidências CI, revisão e merge exigem verificação; VPS não acessada/acionada. #429/#319/#2 abertas.


## J1 — Top 50: fila de rivais por dominância matemática (11/11/2026)

A questão prioritária é identidade de ativos cripto, não funcionamento do worker incremental. O censo histórico já fornece 819 séries completas de 24h, com negativas TradFi atuais/documentais que não constituem classificação cripto positiva nem são retrospectivamente PIT. O redutor puro da branch `work/issue-319-top50-proof-by-dominance` calcula a fila mínima de concorrentes desconhecidos acima do corte do 50º positivamente revisado; qualquer volume faltante bloqueia certificação. Estado inicial de implementação em branch, sem prova de CI/merge neste registro; `marketwide_top50_verified=false`. A coleta contínua #429 e ativação do timer recorrente são frente independente. Ver `docs/J1_TOP50_RANK_PRESSURE.md`.


## J1/D273 — diligência primária DGAIUSDT (11/11/2026)

Dois anúncios primários distintos Bybit/Gate sustentam a hipótese de DGrid AI para DGAIUSDT e identificam o token BNB Chain publicado pela Gate. Implementação de lead versionado e testes adversariais na branch `work/issue-517-d273-dgai-primary-identity`; **sem CI/merge comprovados neste checkpoint**. Fontes foram revisadas depois do censo de 06/11, logo não aprovam identidade PIT, não garantem Top50 nem habilitam trading. Ver `docs/J1_D273_DGAI_PRIMARY_IDENTITY.md`.


## J1/D274 — segunda identidade com fontes primárias (11/11/2026)

CLANKERUSDT: fonte Bybit Learn sobre tokenbot (CLANKER) e listagem perpétua; fonte Binance Futures sobre tokenbot e endereço Base 0x1bc0c42215582d5a085795f4badbac3ff36d1bcb. Branch `work/issue-517-d274-primary-clanker-crosswalk` agrega evidências de pesquisa e regressões; validação e merge devem ser conferidos à parte. Sem reabrir coleta, sem aprovação PIT ou Top50. Ver `docs/J1_D274_CLANKER_PRIMARY_CROSSWALK.md`.


## J1/D275 — frente de identidade Top50 em lote (11/11/2026)

Branch `work/issue-319-d275-frontier-review-batch`: módulo puro para anexar ao replay D264 existente a fila de pesquisa de todos os 50, combinando referências arquivadas e evidências primárias D273/D274 sem promover aprovação. Saída padrão somente contagem/digest, opt-in owner para nomes; testes unitários e SQLite. **Este checkpoint de branch não é CI/merge nem prova owner real.** O conector VPS não consegue executar como `cia-probe` por permissão; não relaxar isolamento. Ver `docs/J1_D275_FRONTIER_BATCH_REVIEW.md`.


## J1/D276 — cenários do corte Top50 no banco real (11/11/2026)

Replay real owner somente leitura em 819 séries completas e 3 incompletas revelou substitutos LYN (sem XAUT) e LYN/DOT/ICNT/ELSA/AERO (sem XAUT + 4 colisões). Nenhum desses cenários aprova ativos ou resolve retrospectivamente PIT. Branch `work/issue-319-d276-top50-cutoff-sensitivity` integra relatório determinístico ao D264 e testes. **CI/merge não confirmados neste checkpoint**, verificar head final. Ver `docs/J1_D276_TOP50_CUTOFF_SENSITIVITY.md`.


## J1/D277 — shorts incompletos com fontes primárias (11/11/2026)

Prova owner real 822 catalogados = 819 completos + DUOLUSDT/FISVUSDT/FNUSDT com 2 candles cada, e os três com indicadores negativos TradFi D264. Bybit publica anúncios oficiais de perpétuos TradFi de Duolingo, Fiserv, Fabrinet às 11h UTC 06/11. Branch `work/issue-319-d277-short-tradfi-primary-proof` implementa anotação read-only no replay D264 e testes; CI/merge ainda não estão comprovados neste checkpoint. Ver `docs/J1_D277_SHORT_TRADFI_EVIDENCE.md`.


## J1/D278 — nove rivais pesquisados em lote (11/11/2026)

Branch `work/issue-517-d278-batch-cutoff-primary-crosswalk`: matriz de 9 símbolos da fronteira D276 (LYN, DOT, ICNT, ELSA, AERO, LIT, ARIA, BIRB, CLANKER), fontes oficiais por tipo venue perp/independente perp/migração spot, tests e integração no replay D264 sem rede. LYN/ELSA/LIT têm duas fontes nominais, ICNT só uma independente e AERO migração spot que não comprova perpétuo. Todas identidades ainda research-only, D261/PIT sem promoção. Este checkpoint de branch não prova CI/merge. Ver `docs/J1_D278_CUTOFF_PRIMARY_BATCH.md`.


## J1 — seleção automática de candidatos USDT perpétuos (11/11/2026)

Nova branch `work/issue-319-j1-auto-usdt-perp-research-filter` separa pesquisa automática de contratos USDT lineares perpétuos de autorização de negociação. Filtro puro, sem registro positivo individual para **pesquisa**, exclui TradFi documentado e marcadores de metadados, reconhece desconhecidos e ranqueia somente 24 candles 1h fechados com turnover USDT positivo. Não substitui registro de identidade para trading, não promove Top50 marketwide e não realiza GET, VPS, ordens ou alteração do banco. Este checkpoint não prova CI, PR ou merge; verificar SHA/gates 3/3. Detalhes em `docs/J1_AUTOMATIC_CRYPTO_USDT_RESEARCH.md`.


## J1/D280 — observação atual do universo com seletor automático (11/11/2026)

PR #551/D279 integrada SHA `ca174b8dc4b98b95bce7fa967ba3ab3668bb34bf`, Linux 2374, Windows e PAPER sucesso. Novo `scripts.scan_j1_auto_usdt_perps_once` na branch `work/issue-319-j1-auto-usdt-catalog-readonly-cli` permite uma consulta pública GET-only por páginas, explicitamente opt-in e sem armazenamento para aplicar o filtro automático, sem revisar moeda por moeda. Pesquisa não equivale a universo Top50 comprovado, nem operação real; nenhuma VPS acessada para a nova rotina. Evidências CI/merge D280 ainda pendentes neste checkpoint.


## J1/D281 — prova real de filtro automático e união com histórico sem recaptura (11/11/2026)

VPS owner `cia-probe` atualizada via fast-forward até `72f6ec7cfab1ad7f343ee37d850bb4fb7e1417e0`, 15 testes J1 auto aprovados; GET-only real Bybit D280 em 11/11 com 930 linhas/1 página e 370 candidatos provisórios (388 marcadores TradFi, 25 negativos documentados, 108 outros produtos, 39 ambíguos; 1 GET). Sem ordens, gravação ou serviço. D281 na branch `work/issue-319-j1-auto-vps-readonly-reconcile` conecta esses candidatos ao D256 histórico e snapshot D264 já existentes, reutilizando replay SQLite em read-only e explicitando que cruzamento posterior não é Top50 PIT/mercado homologado. Ver `docs/J1_AUTO_USDT_PRIVATE_RECONCILIATION.md`. Gates CI/merge D281 não alegados neste checkpoint.


## J1/D281 — prova real do classificador e ranking fechado retrospectivo (11/11/2026)

**Concluído:** PR #553 integrada, SHA `d4b8afb9b8623a488227d515cf5c2abc7743a602`; CI Linux 2387, Windows e PAPER verdes. VPS owner atualizado no SHA, 20 testes específicos OK. Novo classificador consultou Bybit (1 GET, 930 instrumentos), identificou 370 candidatos técnicos USDT após exclusões; cruzamento read-only com D256/overlay D264 comprovou 370/370 séries de 24 velas históricas, 0 incompletas, ranking retrospectivo Top50 digest `173688c7b6fd8fde0f49ef970b797757e57a1b655f60a7b457adada`. Sem SQL writes, nova coleta histórica, deployment, timer ou ordens. **Não é Top50 atual, PIT de 06/11, nem certificação positiva de cripto.** Uma discrepância de telemetria (classificador puro 0 GET vs wrapper 1 GET) é corrigida no branch `work/issue-319-j1-auto-real-proof-and-get-accounting`, CI pendente. #319/#429 abertas por continuidade atual de dados; #517 encerrada como diligência manual abandonada.


## J1/D283 — agendamento REST finito identificado; substituição recorrente isolada em PR (11/11/2026)

Confirmado diretamente na VPS: timer `cia-j1-rest-hourly.timer` `active/elapsed/enabled`, `NextElapse` vazio, 24 calendários explícitos até 10/11 18:02Z. Template do repo **já** possui agendamento periódico `*-*-* *:02:00 UTC` com serviço M1 idêntico. Journal SQLite owner íntegro: 2 amostras, 100 candles, 26 publicações, 21h de catch-up até próximo UTC, 20 horas sem observação e uma publicação histórica ausente; não extrapolar PIT. Branch `work/issue-429-j1-recurring-rest-timer-preflight` acrescenta auditoria de diff exato + integridade read-only, testes e runbook de rollback para gate de produção; **nenhum timer foi alterado/ativado, nenhum GET ou escrita foi feito**. CI/PR/merge não alegados até evidências. #429 coleta contínua e #319 Top50 atual seguem abertas.


## J1/D284 — coleta REST recorrente efetivamente ativada, primeiro fechamento comprovado (11/11/2026)

**Gargalo 'timer finito sem próxima execução' solucionado na VPS.** PR #555 MERGED SHA `20757b7ca48d11fdacbce0ce5c597b419c8607cb`, Linux/docs **2.397 testes** + Windows/offline SUCCESS (run `43043024350`), PAPER SUCCESS (run `43043024364`). VPS `cia-probe` sincronizada nesse SHA, testes específicos 8+13+10=31 OK. Timer unit alterada **apenas** para `OnCalendar=*-*-* *:02:00 UTC`, serviço M1 `max-assets=2` idêntico, backup privado root preservado. `systemctl`: timer active/waiting/enabled, disparou em 11/11 15:02 UTC, serviço sucesso/exit 0 com **2 GETs, 42 candles novos**, banco agora **142 candles e 27 publicações** (antes 100/26), íntegro. Próxima execução real agendada 16:02 UTC. `historical_unpublished_hours=21` documentado, sem criar PIT retroativo. Sem ordens, custos, novo banco ou mudança de universo Top50; `continuous_collector_verified=false` até múltiplas horas de soak, `marketwide_top50_verified=false`. #429 e #319 abertas; próximo passo operacional: evidência de mais fechamentos consecutivos por auditoria somente leitura, sem novo comando de coleta.


## J2 — hipótese causal de retomada após correção (11/11/2026)

A PR #550 `work/j2-trend-pullback-causal-paper` entrega estratégia B de pesquisa PAPER long/short por tendência EMA medida **antes** da correção, confirmação de rompimento no candle fechado, ATR/volume/cooldown; testes e `docs/J2_TREND_PULLBACK.md`. Correção CI mede a inclinação pré-pullback (o candle de correção invertia o sinal EMA). Esta nota registra escopo, NÃO alega lucro, live trading ou merge; validar CI Linux/Windows/PAPER no head exato, revisar e integrar sem deploy. Próximo: avaliação por replay com custos e OOS de A vs B.


## J1/D285 — capacidade de prova 50 contratos sem modificar coleta recorrente (11/11/2026)

Branch `work/issue-429-j1-rest-fifty-cohort-readonly-audit`: auditor owner-only read-only M1 agora aceita de 1 a 50 membros, preservando default 2, com revalidação completa de SQLite 0700/0600, digest/cursor e cálculo digest-only de ranking de turnover USDT por 24 candles fechados em cada membro. Inclui testes com SQLite real 50×50=2500 velas, sem output de símbolos. A implantação recorrente N2 D284 **continua intocada**. Futura prova N50 será somente uma amostra de pesquisa no novo journal, ainda distinta da pool automática D279/N370 e do Top50 corrente de #319; nenhum efeito em ordens. PR, CI e prova VPS ainda dependem de gates.


## J1/D286 — ranking corrente por 24 candles fechados da pool automática (11/11/2026)

PR #559 em validação: scripts/run_j1_auto_closed24h_rank_once.py consulta todos os candidatos D279 atuais (VPS: 370), 24h fechadas por ativo com Bybit V5 público, scanner de catálogo ANTES e DEPOIS, janela HH:01..HH:15 e GET budget <=450 a 2s de intervalo, sem retries em 10006. Um GET separado mostrou que 44/50 ativos D264 históricos permanecem na pool atual; portanto não reutilizar o frontier antigo para N50. Ranking determinístico Decimal de turnover USDT 24h, somente contagens/digest (nomes públicos sob opt-in) e flags de pesquisa, sem storage/ordens. CI e execução real ainda dependem de gates. Coleta REST N2 em produção permanece intocada; projeto ainda não alega Top50 atual marketwide ou identidade cripto certificada.


## J1/D287 — handoff entre ranking D286 atual e persistência M1 por epoch (11/11/2026)

Branch `work/issue-429-j1-auto-current-ranked-epoch-journal`: fluxo de manifest research-only privado (N50 atual D286, SHA binding de lista ordenada e horários, 48h expiração, sem overwrite), novo runner explícito que injeta seleção ao writer M1 EXISTENTE sem alterar worker, timer e journal N2, e testes de 50×24=1.200 candles +50 incrementais, rotação rejeitada no mesmo DB e zero GET sem opt-in. Relatório D286 para manifesto exige opt-in de símbolos públicos e armazenamento 0600, distinto do job de captura 16:01 UTC agendado sem saída de símbolos. Nenhum deploy ou N50 real confirmado nessa branch; CI/PR/merge ainda sujeitos a evidência. Sem ordens ou Top50 certificado.


D287 acrescenta ainda o subcomando `capture-seal`: captura o ranking corrente D286 e sela a coorte N50 numa única operação owner-only, sem nomes de símbolos no stdout, sem arquivo intermediário obrigatório e sem alterar o serviço REST N2. O job D286 anterior, agendado para 16:01 UTC, segue independente; nenhum manifesto ou journal N50 foi instalado nesta PR.


## J2/J3 — D288 A/B custo-OOS sobre calendário igual (11/11/2026)

Em branch `work/j3-synthetic-a-b-costed-oos-same-folds`, entregue módulo offline de comparação A (compressão/rompimento) versus B (EMA-pullback-retomada) nos **mesmos índices OOS purgados**, sinais sobre prefixos fechados, marks futuros somente depois da decisão e custos hipotéticos parametrizados (fee/slippage/funding) via motor J3 existente. Testes adversariais, explicação de limitações e documentação `docs/J3_AB_COSTED_OOS_D288.md`. **Não declarar CI ou merge até verificação**, nem rentabilidade/backtest real. Coleta N50 owner D287 segue independente na VPS e não é requisito de testes sintéticos; nenhuma ordem, rede ou SQLite novo na D288.


## J1/D289 — N50 real: duas rodadas consecutivas na VPS (11/11/2026)

O job owner de captura/selagem D287 `08212abda5374f658db32b95c25aafff` terminou `exit=0` (21:01–21:13 UTC): catálogo + 24 candles fechados da pool automática, 372 GETs, manifesto privado selado com 50 contratos provisórios atuais, `scope_digest=b022c1211b230e0be4503bed52858954c7deb68c60a03976e5cd74243f1335cb`, sem escrita no SQLite N2. O job isolado `5d207d7d4dd9463594a67abb3958308f` terminou `exit=0`: primeira rodada 22:03 UTC = 50 GETs/1.200 candles; segunda 23:03 UTC = 50 GETs/**50** candles novos, sem refazer 24h. Auditoria SQLite owner read-only: **50 contratos, 1.250 candles, 2 checkpoints UTC consecutivos, PASS**, sem ordens. É **piloto N50 de 2 horas**, não um coletor N50 24/7 instalado nem Top50 elegível certificado. O timer N2 anterior continua independente. Próxima etapa de #429: execução supervisionada e renovação de coorte antes dos 48h, com epochs/journals imutáveis e gate operacional próprio para instalação de serviço permanente.

## J1/D290 — plano de supervisão N50 e renovação em epoch (11/11/2026)

D289 real concluiu 50 contratos/1.250 candles/2 horas consecutivas. D290 adiciona decisão pura `j1_n50_supervision.plan_n50_supervision`, com bloqueios de gaps, falsa PIT, identidade, scope drift, relógio, contagens, replays sem comprovação e reexecução duplicada. Aos 36h exige transição controlada e serializada para novo manifesto/journal (limite D287 de 48h), sem instalar serviço nem sobrepor censo e GETs do coletor. Auditor owner precisa expor binding scope de forma independente antes de habilitar operação real. Ver docs/J1_N50_SUPERVISION_D290.md. PR/CI/merge exigem prova separada.

## J1/D291 — runner seguro da hora N50 (12/11/2026 UTC)

D290 PR #563 merge SHA `a678d0dccb96c390bc0cf1071976b5fff2e63288`; D291 adiciona execução única owner de coleta N50 baseada na decisão read-only D290, seis opt-ins, journal existente auditado ou novo output 0700 vazio, janela UTC e renovação fail-closed antes de 48h. Usa **o mesmo writer D287/M1** em vez de duplicar REST, SQLite ou lock. Branch `work/issue-429-j1-n50-supervised-hourly-runner`; sem timer/release/ordens. PR/CI/merge D291 exigem evidências próprias.


## J1/D292 — correção de retomada após parada parcial (12/11/2026 UTC)

Após o piloto D289 e merge D291, D292 adiciona ao auditor read-only N50 (opt-in, N2 inalterado) reconhecimento de bootstrap e incremento incompletos, permitindo retomar pelo próprio M1 apenas dentro da mesma janela horária e sem fabricação de checkpoints. Adversariais de SQLite/cursor/digest e CI ainda exigidos; nenhum timer, produção, ordem ou ativação introduzidos.

## J1/D293 — lease compartilhada para censo e writer N50 (12/11/2026 UTC)

Implementados ponto de entrada coordenado, flock global, claim owner-only imutável por fechamento e testes adversariais: não executar censo D286/D287 e writer D291/D292 na mesma janela nem trocar destino por retry, manter recuperação D292 de ação idêntica. Escopo OFF por padrão, sem serviço permanente/deploy; o coletor N2 continua independente. J1 #429 exige ainda rotação automática, instalação supervisionada e soak 24h; #319 exige validação de Top50/identidade para negociação.

## J1/D294 — ciclo N50 gerenciado com renovação por epochs (12/11/2026 UTC)

D294 adiciona `managed_n50_tick_once` e CLI owner OFF por padrão: primeira seleção/selagem, atualização incremental horária no manifesto corrente e troca causal para epoch novo a partir de 36h, protegendo a transição com lock/claim D293 e ponteiro owner-only atômico. Testes offline de crash/conflito/retomada/idade e preservação de journals. **Não é N50 24/7 instalado**; nenhum serviço, timer, ordem ou migration. CI/revisão/merge exigidos; J1 #429 precisa ativação operacional com soak real e #319 ainda qualificação independente.

## J1/D295 — pacote de implantação N50 ainda OFF (12/11/2026 UTC)

Após D294 (PR #567 integrada, SHA a verificar no gate), adicionados service/timer systemd N50 inertes com entrada única no gerenciador D294, renderer de owner/paths e preflight que **recusa N50 enquanto N2 timer ou worker estiver ativo**. Não houve instalação ou mudança na VPS. Próximo gate: CI/revisão/merge sem deploy, preparação owner/root/rollback de produção e autorização de release antes de substituir agendamento, seguido de soak real >=24h e rotação causal. Sem ordens reais.


## J1/D296 — validação read-only e correção do gate N2→N50 (12/11/2026 UTC)

Consulta real ao systemd VPS confirmou N2 timer `loaded/active/enabled`, N2 service `loaded/inactive/static`, N50 timer `not-found/inactive`. Corrigido gate D295 para exigir N2 timer tanto `inactive` quanto `disabled` antes de qualquer start N50 (evita dupla execução após reboot); também exige `LoadState=loaded` e service N2 `inactive/static|disabled`. Novos testes adversariais de resultados systemctl. Nada foi instalado, parado, iniciado ou negociado. Status real do N50 24/7 permanece falso.


## J1/D297 — caminho de cutover N2→N50 sem operar manualmente cada hora (12/11/2026 UTC)

VPS N2 auditado pelo proprietário `cia-probe`: SQLite íntegro, 166 velas, 39 checkpoints e 21 horas históricas sem publicações (não fabricar PIT). Worktree N50 separado D296 SHA verificado e 45 testes N50 PASS; raiz 0700 criada sem ativar N50. D297 agrega instalador one-shot de release com preflight N2 owner, pin SHA, escrita de unidades N50, parada reversível de N2 e rollback automático se falha; só aplica com flags explícitas. J1 #429 em aberto até soak real de 24h/renovação, #319 identidade ainda não certificada. Nenhuma operação financeira.

**Aprimoramento D297:** falha explícita do serviço N50 aciona unidade `OnFailure` que desabilita N50 e reabilita N2 sem ordens nem escrita no banco. Ainda falta monitorar falhas silenciosas/ausência de execução para declarar supervisão 24/7.


## J1/D298 — impedimento real de release corrigido em código (12/11/2026 UTC)

D297 PR #570 integrada, backup N2 SQLite owner 0600 verificado, 166 candles/39 publicações. Preflight N50 real foi bloqueado sem alterar systemd: venv Python é symlink oficial e Git root recusa checkout owner. D298 endurece liberação para aceitar somente symlink Python pinado resolvendo para `/usr/bin/python3.12` e faz revisão Git sob `cia-probe`, sem relaxar proteção Git. Gate ainda requer CI/merge, preflight root PASS e rollout reversível; não declarar N50 24/7.


## J1/D299 — coleta N50 agora agendada na VPS; observabilidade sem fabricar PIT (12/11/2026 UTC)

D297/D298 realizaram cutover autorizado com rollback: N50 timer active/enabled, N2 timer inativo/disabled e backup íntegro preservado, zero ordens. D299 adiciona auditor read-only owner de epochs D294, scope D287 e journals M1/D290, retornando contagens reais, lacunas e cobertura dos 24 fechamentos. Código/testes offline não instalam nada. N50 24/7 e rotação continuam **não verificados** até observações reais; #429/#319 abertas.


## J2/D300 — análise descritiva de dados privados N50 (12/11/2026 UTC)

Criada ponte para a primeira observação de mercado real de 24 candles 1h por cada um dos 50 ativos N50, com replay integral da J1, last published checkpoint, manifest/provenance, digests por candle e métricas Decimal: retorno observado, volatilidade/true range, turnover, último rompimento e comparação BTC quando BTC estiver na coorte. Não gera sinais nem ordens, não reutiliza fixtures sintéticas para dados reais. Testes POSIX locais na VPS: 10 PASS no candidato D300; só executar CLI real após primeiro writer N50. Primeira captura automática N50 de 04:01–04:13 UTC consumiu 372 GETs e criou o epoch, sem candles ainda. Monitor de continuidade segue ativo; J1 não encerrada.

D300 QA adicional: 11 testes de tela de pesquisa N50 PASS na VPS após adicionar fixtures numéricas determinísticas de alta/baixa; 2.509 testes completos PASS no worktree anterior sem mudanças de lógica além de testes. Fonte N50 real: 50 membros USDT, BTC referência presente, identidade externa ainda não certificada; primeira publicação horária futura precisa de evidência independente, sem trading.


## J5/D301 — panorama privado mobile para N50 (12/11/2026 UTC)

A partir da ponte J2/D300 (PR #573 integrada, squash SHA `95edb62a52ba2fd0619457371281db3b02df2fd0`), D301 entrega HTML único PT-BR com CSP fechada, cards e tabela responsiva, somente dados de pesquisa N50 auditados, data UTC, contexto BTC e avisos de não-trading. CLI opt-in tríplice pode salvar relatório local owner 0600, nunca publicar. Testes de privacidade, acessibilidade, injeção e modo somente leitura: 10 PASS na VPS candidata. Não é produto web online, não libera ordens e não atesta 24h coletadas.


## J3/D302 — primeira avaliação observacional de 2 horas N50 (12/11/2026 UTC)

Concluída a implementação do estudo owner-only J3 com 50×25 candles consecutivos de uma mesma coorte, seleção fixada apenas por retornos anteriores, marcação posterior t+1h e custos explícitos hipotéticos. **10 testes PASSED** no worktree VPS candidato ca7f513d157673575e6e4b1156afd6d1bc6d4e73. Não é PnL, backtest OOS validado, fill ou sinal. Dados reais precisam de duas publicações; primeiro censo N50 já ocorreu, mas não antecipar outcome.

## J1/D303 — falha do provedor observada no N50; fallback N2 comprovado (12/11/2026 UTC)

Primeiro N50 owner checkpoint: 1.200 candles de 50 contratos, seguido por 3 checkpoints reais até 07 UTC. Às 08:01 UTC, 7 GETs e 6 candles avançados, com `provider_denied_owner_review` no SQLite; `PRAGMA quick_check=ok`, 50 cursores e 1.306 candles no total. N50 terminou exit 65 e acionou OnFailure, deixando timer N50 disabled/inactive e N2 enabled/active. Subtipo exato da resposta do provedor não é reconstituível dos logs já registrados. D303 adiciona telemetria de `failure_category` whitelist M1→D291→D293→D294 para futuras falhas, sem relançar provedor e sem mexer no banco. Homologação 24h e renovação >36h seguem pendentes; #429 continua aberta.


## J1/D304 — forense da falha N50 e preservação dos checkpoints (12/11/2026 UTC)

N50 completou 3 publicações horárias; a quarta falhou após 7 GETs e 6 candles parciais com HALT `provider_denied_owner_review`. Fallback N2 foi confirmado ativo, N50 timer inativo. D304 acrescenta auditor owner-only de journal halted, validando SQLite/cursors/manifesto/PIT sem qualquer GET nem liberação de retomada. Nenhuma conclusão de 24h, continuidade Top50, causa específica HTTP ou rentabilidade.

## J3/D305 — primeira comparação histórica real após HALT (12/11/2026 UTC)

Implementado modo J3 de estudo ex post do arquivo HALT (opt-in e D304 obrigatório), sem recolher dados ou limpar latch. Amostra real de 50 contratos, 25 candles cada e um único horizonte t+1h: marcações líquidas de referência hipotéticas para top5 LONG +US$ 24,72, bottom5 SHORT −US$ 5,19 e todos50 LONG +US$ 13,00 sob 18 bps de custos supostos (US$100 de referência por ativo). **Não é PnL nem backtest OOS**, não comprova trading, liquidação ou previsão; J1 N50 continua parado após fallback N2. Testes CI e merge sem deploy exigidos.

## J1/D306 — resolver N50 diretamente, sem desvio para J2–J5 (12/11/2026 UTC)

Primeiro N50 chegou a 3 horas reais, mas parou em 08:01 UTC (7 GETs, 6 candles). Identificado o 7º contrato HYPEUSDT e comprovado com 2 GETs distintos de diagnóstico que o contrato segue ativo e uma vela fechada pode ser obtida hoje. O erro remoto das 08:01 não foi registrado em subtipo; não atribuir causa sem prova. D306 implementa nova coorte de coleta com D304 forensic gate, mantém antiga SQLite intacta, exige N2 quiescido, altera unit N50 só com release root duplo e preserva rollback N2. Preflight N2 considera 25 lacunas históricas reais após failback em vez de 21 do piloto. J1 permanece aberta até CI/cutover, 24 horas consecutivas e rotação real. Ordens zero.

## J4/D307 — pesquisa de parciais e runner com custos hipotéticos (12/11/2026 UTC)

Sem interromper a observação N50 J1, adicionado módulo puro de marcação financeira sintética de exits parciais, runner e funding assinado, compatível com PRE1–PRE3 e custos J3/PRE2; inclui dedup de fills e controle de causalidade/marca obsoleta. Apenas fixtures, sem rede/ordens/fills reais ou alteração de serviço. J4 #5 segue aberta, sem backtest financeiro aprovado. Evidência: `docs/J4_PARTIAL_COSTED_REPLAY_D307.md`.

## J2/D308 — watchlist descritiva privada de 50 contratos, sem sinais (12/11/2026 UTC)

Composição causal e offline da leitura auditada D300: rompimento do fechamento acima/abaixo dos 23 candles anteriores, retorno relativo ao BTC e intensidade do turnover da barra fechada, com ordenação determinística e no máximo cinco observações por direção. Dados insuficientes/corrompidos recusados, lista de símbolos OFF por padrão e nenhuma ordem, GET, alteração de SQLite ou systemd. Testes adversariais em `tests/test_j2_n50_descriptive_watchlist.py`, contrato em `docs/J2_N50_DESCRIPTIVE_WATCHLIST_D308.md`. CI/revisão/merge a validar; não declarar estratégia validada, alpha, Top50 global nem homologação J1. N50 D306 supervisionado, com 24h/rotação ainda pendentes.

## J1/D309 — testemunho de 24h N50 somente leitura (12/11/2026 UTC)

D309 adiciona `j1_n50_24h_witness.py`, CLI owner-only e testes adversariais: compõe o replay privado D299 (todas as epochs, incluindo HALT forense) com estado read-only de quatro unidades systemd para distinguir 24 PITs fechados reais, janela ainda incompleta, failback N2, serviço falho e falta da última publicação. Nunca declara `continuous_collector_verified=true` apenas por contar 24 candles, nem converte 24h em prova de rotação após 36h ou Top50 crypto-only global. Sem deploy, ordens, GET, mudança de banco/systemd ou credenciais. Contrato em `docs/J1_N50_CLOSED24H_WITNESS_D309.md`; testes e CI/PR a validar antes de merge.

## J5/D310 — apresentação móvel da watchlist D308 (12/11/2026 UTC)

Extensão da página HTML privada J5/D301 para exibir observações determinísticas D308 com BTC/turnover/rompimento, contagens e limite de cinco por sentido. A interface usa a função pura D308 existente, abstém se o relatório não passa no mesmo audit/digest e não mostra lista sem BTC; símbolos privados apenas no HTML salvo com as três flags pré-existentes. Testes regressivos próprios e contrato em `docs/J5_N50_D308_WATCHLIST_MOBILE_D310.md`; CI/revisão/merge a validar. Sem deploy, ordens, serviços novos, banco ou alteração de pesquisa de mercado. J1 #429/#319 seguem abertas.

## J1/D311 — limite Bybit 10006 no writer N50, fallback N2 real (12/11/2026 16:11 UTC)

Incidente confirmado pelo journald: N50 falhou 16:01:12 UTC, exit65, `provider_rate_limit_no_retry`, 4 GETs, 3 candles parciais sem recibo da hora; N50 timer disabled e N2 active/enabled pelo OnFailure. N2 concluiu 16:02:04 UTC em success0 com 2 GETs e 6 candles, coorte de apenas 2 contratos. A janela de 24h N50 e rotação permanecem NÃO homologadas. D311 acrescenta cadência opcional entre GETs reais de 2–12s e usa 8s somente no writer incremental N50, preservando captura de universo N50 e N2 em 2s e **sem retry no 10006**. Correção é apenas código/CI, sem nova recuperação VPS; auditoria forense e gate root necessários antes de qualquer cutover. Detalhes e critérios em `docs/J1_N50_RATE_LIMIT_MITIGATION_D311.md`.

## J1/D312 — preparação de recuperação da nova epoch HALT 10006 (12/11/2026)

Com N50 timer inactive/disabled e N2 active/enabled após o incidente real 16:01 UTC (10006, 4 GETs, 3 parciais), o script D306 anterior (fixo a epoch antiga com 3 PITs/6 parciais) não pode ser reaproveitado. D312 introduz auditoria owner-only da epoch ativa `epoch-1794492000000` via forense D304 e um release root OFF por padrão, SHA e units pinadas, com dupla confirmação apenas após gate produção, novo censo/epoch, preservação do HALT e rollback para N2. Não é deploy, homologação 24h ou permissão de trading. Contrato e testes em `docs/J1_N50_RATE_LIMIT_RECOVERY_D312.md`. Em paralelo, #585 é a rota WS-first para deixar de requisitar ~50 candles REST por hora.

## J1/D314 — escopo dinâmico D287→WebSocket sem lista fixa (12/11/2026 UTC)

Integração pura offline de 50 símbolos USDT perpétuos do manifesto D287 com metadados V5 atuais de catálogo paginado, e ingress GET público opt-in não-root de 1–4 páginas com 10006 sem retry, em um `OfflineReviewedStreamScope` estritamente **provisório** para uso por `bybit_ws_supervisor`, cache e auditoria D313. Valida paginação completa, campos contra TradFi, timestamps, tipo perpétuo, precisão financeira, hashes e todos os 50 membros. Teste ponta a ponta offline gera 50/50 no journal WS e falha fechado em caso incompleto. Código, testes e `docs/J1_N50_WS_DYNAMIC_ADMISSION_D314.md` ainda sujeitos a CI/revisão. Não executado na VPS; N50 continua disabled e fallback N2 ativo, com #585/#429/#319 abertas.

## J1/D315 — ponte N50 WS owner por hora (12/11/2026 UTC, candidato sem release)
A partir de main `d503da20a059be7284ba3b40fa430233ea2c8d91`, branch `work/issue-585-j1-d315-n50-ws-owner-lease` liga admissão de 50 perpétuos D314 ao supervisor WS existente, ao lock owner e à auditoria D313 de 50/50, sem REST/cutover. Testes em fixtures com journal SQLite, ACK, 49/50, drift, lock e controles de tráfego em `tests/test_j1_n50_ws_owner_hour_d315.py`. **Candidato para CI/revisão; não declarar teste final ou merge antes de evidência.** Evidência VPS owner D304 atual: HEAD instalado `75b93b2dc2a0ace537927b55e94292a73466a27f`, stored=1203, published=1, partial=3, integrity=true, sem gaps, sem GET, ordens ou writes pela auditoria. N50 REST failed/disabled; N2 active/enabled. J1 #429/#319 e WS-first #585 abertas; 24h/36h e identity não verificados. Contrato `docs/J1_N50_WS_OWNER_HOUR_D315.md`.

## J1/D316 — cache owner do escopo dinâmico WS (12/11/2026, candidato)
Branch `work/issue-585-j1-d316-ws-dynamic-owner-cache` dependente de D315/PR #589. O D316 grava de forma imutável um único recibo owner 0700/0600 do manifesto D287 mais páginas completas D314, cursor e relógio, com limite 8 MiB, SHA e replay independente do mesmo validador; leitura posterior não faz GET por hora e exige digest da coorte ativa, TTL 48h e hash correto. Testes adversariais de tamper, symlink, DAC, expiração, drift e 50/50 sintético. **Código/PR/CI não equivalem a deploy, feed 24h, N50 global ou ordens.** N50 REST continua OFF após 10006 e N2 ativo até novo gate. Contrato `docs/J1_N50_WS_PRIVATE_CACHE_D316.md`.

## J1/D317 — executor offline de janela WS N50 com cache D316 (12/11/2026)
Branch `work/issue-585-j1-d317-ws-owner-runner` em base D316/PR #590. A composição owner `j1_n50_ws_cached_runner.py` lê o manifesto D287 0600 e cache D316 da mesma epoch, valida relógio UTC e início 10–60s antes do fechamento, cria/abre somente SQLite WS separado sob opt-in explícito, delega 50 tópicos/ACK/lock a D315 e recebe D313 50/50 ou 49/50 sem PIT. Sem GET, daemon, systemd ou ordens. Novo CLI `scripts.run_j1_n50_ws_owner_cached_once` permite sessão pública somente com cinco flags explícitas owner/nonroot; ainda não executado na VPS. Testes POSIX injetados e contrato `docs/J1_N50_WS_CACHED_RUNNER_D317.md`. Candidato a PR/CI; NÃO declarar feed real, 24h ou implantação. N2 ativo; N50 REST HALT preservado.

### D317 — ponte de bootstrap metadata agora completa em código
A captura pública D314 retorna recibos privados de páginas/cursores/horários (omitidos em repr/relatório); `cache_current_n50_ws_metadata_once` lê D287 já selado, trava owner antes do GET e persiste D316 uma única vez, sem retry em 10006. Dois CLIs separados, ambos OFF por padrão: capturar metadados 1–4 GET com cinco opt-ins; coletar hora WS cacheada 50/50 com cinco opt-ins, sem REST kline. Código ainda não instalado/executado na VPS. CI e revisão desta ampliação D317 pendentes.

## J1/D318 — corrigido horário do agendamento WS N50 (12/11/2026 UTC)
Novo timer WS `HH:59:30 UTC` (pré-fechamento) separado do timer REST N50 legado `HH:01:05`, com serviço owner chamando D317, preflight N2 e REST quiescidos, fallback N2 e renderer inerte. Expressão systemd confirmada diretamente na VPS com `systemd-analyze calendar`. Esta é alteração **de código/template**, não implantação: N2 continua ativo e N50 REST disabled; ainda é necessário manifesto D287 atual+cache D316, gate de instalação e habilitação do WS, depois prova real 24h/rotação. `docs/J1_N50_WS_PRECLOSE_TIMER_D318.md`.

## J1/D320 — kit executável de instalação WS N50 em uma só execução (12/11/2026 UTC)
Após D318 (timer HH:59:30), D320 acrescenta instalador owner/root para novos diretórios, checkout exato, censo D287 + metadata D314/D316, units WS e fallback N2. **Ainda não executado na VPS:** conexão MCP atual root restrita não consegue acessar `cia-probe` nem gravar em systemd; não confundir com aceite J1. Código de release OFF sem duas flags, root SSH independente após CI/revisão. N2 permanece ativo; N50 REST antigo desligado e preservado. `docs/J1_N50_WS_ROOT_RELEASE_D320.md`.

### J1/D321 — resolver expiração do manifesto/cache N50 em 48h sem alterar produção
Novo epoch pointer privado atômico rotaciona a cada >=36h somente se D287+D314/D316 nova coorte 50/50 estiverem válidas, sem misturar journal antigo. Rotator owner tem claim de uma tentativa por coorte e não repete 10006; novo WS CLI seleciona epoch ativo por ponteiro ao HH:59:30. Templates de rotação HH:01:15 separados e OFF. Código candidato a CI/PR; não instalado na VPS nem habilita N50. Contrato `docs/J1_N50_WS_EPOCH_ROTATION_D321.md`.

### J1/D322 — um único cutover root para N50 WS + rotação 36h (12/11/2026)
D321 PR #594 em `main=5d80e722f9f38a1b2ce75c841c23749a230d018f` corrigiu início D286 para HH:01:15 e implementou epoch pointer/rotation, mas seu instalador ainda montaria WS estático. D322 branch `work/issue-585-j1-d322-rotating-ws-one-shot-release` traz `prepare_install_j1_n50_ws_rotating_d322_once.sh` e `release_j1_n50_ws_rotating_once.py`: bootstrap D321 de ranking/cache/pointer, cinco units WS+rotação (HH:59:30 e HH:01:15), failback N2 em qualquer falha de cutover. Root-only e OFF sem flags. Testes de serviço/rollback; nenhum deploy VPS ainda. Após CI SHA final e review, integrar sem produção; único comando root será fornecido quando operador tiver SSH. Não usar D320/D321 installers antigos. Contrato `docs/J1_N50_WS_ROTATING_RELEASE_D322.md`.

## J1/D323 — witness owner-only de 24 horas N50 WS (12/11/2026 UTC)

Após D322 integrado em main 951f03ca32786cc42cf2efb52174ba9422d63816 com CI declarada na PR #595, o N50 WS ainda **não foi instalado na VPS**; N2 REST segue ativo e o N50 REST anterior desligado após 10006. D323 adiciona auditor somente leitura para 50 x 24 candles WS fechados da mesma coorte, snapshot SQLite íntegro, status de cinco units e diagnóstico sanitizado. 49/50, lacuna de hora, timer falho ou fallback N2 não obtêm aprovação. Não prova mercado global, origem, 36h real ou estratégia; #585/#429/#319 abertas. Código e testes no branch work/issue-585-j1-d323-ws-24h-owner-witness, sujeitos a CI/revisão/merge, **sem deploy**. Contrato: docs/J1_N50_WS_24H_WITNESS_D323.md.

## J1/D324 — GET REST apenas para lacunas de N50 WebSocket (12/11/2026 UTC)

Branch work/issue-585-j1-d324-rest-gap-targeting baseada na main 019126a2c68d20fe4bd3fec3c0064761aaefb693. O replay D313 do SQLite WS passa a expor internamente a tupla imutavel de membros ausentes do fechamento sem divulgar simbolos no relatorio. Novo planejador puro compara 50 membros D287/WS e gera 0 GET se 50/50; no maximo 3 URLs privadas para lacunas comprovadas; 4+ falham fechado, sem retry do retCode 10006. Nao executa HTTP nem insere REST em WS. Codigo/testes/doc sujeitos a CI/revisao/merge, sem VPS. N2 continua ativo como fallback; N50 WS ainda sem instalacao D322, #585/#429/#319 abertas e 24h/36h nao atestadas. Contrato: docs/J1_N50_WS_REST_GAP_PLAN_D324.md.

## J1/D325 — preservar WS apos lacunas pequenas (12/11/2026)

Codigo em trabalho na branch work/issue-585-j1-d325-bounded-ws-gap-continuity baseada em main 76a8d5731a2bd13c0a296cae92ac2e5428266658. Falha arquitetural identificada: D322 OnFailure transformava o simples 49/50 de uma hora em retorno N2 permanente; gap SQLite impedia registrar proxima hora quando faltava candle intermediario. D325 permite somente no servico WS owner-active do D321 continuar com 1..3 ausencias sob ACK/lock/audit e gravar marcadores explicitos, preservando 50/50 como requisito de prova e falhando para perdas graves. Sem alteracao na VPS, sem GET REST, trading ou publicacao PIT. Testes e gate CI sao precondicao para merge; #585/#429 abertas. D322 ainda nao instalado e N2 segue ativo conforme ultima inspecao.

## J1/D326 — primeira tentativa real D322 teve rollback seguro, correção do WS em revisao (13/11/2026)

A instalacao root D322 com SHA 70dec97d0a3974ca15ead1dd3d3095532b9c6803 relatou n50_ws_with_36h_rotation_enabled e epoch N50 criado. Primeira execucao WS de 02:59:31 a 03:00 UTC falhou exit 65: 1 ACK, 0 confirmed rows, 0 GET, invalid_or_gapped_market_data. OnFailure restaurou N2 as 03:00:02; timer N50 WS/rotacao loaded/inactive/disabled, N2 loaded/active/enabled (conferido 04:16Z). N50 WS NAO coleta de forma continua. D326 corrige hipoteses de restricao temporal subsegundo confirm=true e adiciona diagnosticos sanitizados. Não afirmar causa definitivamente comprovada ate proximo observador. Sem nova instalacao/root/retry. Issues #585/#429 abertas; 24h e 36h reais nao evidenciadas.

## J1/D327 — primeiro WebSocket real rejeitou candle aberto, N2 restaurado (13/11/2026 UTC)

O D326 foi aplicado por root e reativou timers WS/rotacao às 04:39 UTC. Primeira execucao 04:59:31Z terminou 05:00:02Z exit 65: 569 frames, ACK 1, 50 pre-ACK descartados, 0 candles confirmados, failure_category=ws_open_candle_clock_invalid. Fallback systemd desativou WS/rotação e restaurou N2 (confirmed live 05:11:30Z). A regra estrita sobre ultimo timestamp de negociacao em confirm=false pode bloquear o coletor mesmo quando esses dados nunca entram no SQLite. D327 tolera SOMENTE timestamp fora de grade em candle aberto, contagem sanitizada, mantendo validação integral de candle fechado. Nova branch work/issue-585-j1-d327-skip-unfinalized-ws-trade-timestamp e testes/recuperacao root in-place sujeitos a CI/revisão/merge. Nenhuma nova mudanca VPS; N2 ativo, WS/rotacao disabled; J1 nao concluida e sem ordens reais.

## J1/D328 — tratamento de CLOSE invalido sem perda de toda a sessão (13/11/2026 UTC)

VPS verificada 12:14:58Z: N50 WS iniciado 10:59:31Z e encerrou 11:00:02Z com exit65; relatório sanitizado ACK=1, 412 frames, 2 snapshots open temporais ignorados, 0 fechamentos, falha `ws_closed_temporal_invalid`. Fallback N2 ativo/success; WS/rotação timers disabled. A documentação oficial distingue `confirm=true`, `ts` do servidor e `timestamp` da última negociação, mas o frame privado que falhou não foi retido e não se deve declarar causa exata. D328 introduz triagem conservadora de três temporalidades *sem prova*, nunca aceitas como candle, limite por lease e contagem sanitizada. Novo script recovery in-place pinado em D327, sujeito CI/testes/merge, sem VPS alterada durante implementação. J1 segue sem primeiro 50/50 comprovado, sem 24h/36h, nenhuma ordem. #585/#429 abertas.

## J1/D329 — 50 fechamentos WS rejeitados pelo mesmo campo secundario (13/11/2026 UTC)

Leitura VPS as 13:03:49Z: WS D328 teve uma sessao 12:59:31–13:01:58 UTC, ACK1, frames 3107, discarded_closed_trade_clock=50, ignored_open_trade_clock=4, nenhuma outra classe de descarte e zero candles persistidos, status ws_owner_hour_incomplete_no_pit, exit65. Fallback restaurou N2 active/waiting e desabilitou WS/rotation. Rotacao owner executou mas status n50_ws_rotation_not_due_no_get, 0 rede; logo 36h sem prova. O problema nao e falha de conectividade: o codigo descarta todos os 50 candidates por interpretacao estrita do last-trade timestamp. Branch work/issue-585-j1-d329-closed-trade-clock-compat prepara compatibilidade SOMENTE se postclose <= servidor real <= recepcao e dentro de 120s, preservando valor e limites de qualidade, sem aprovar sinais. Testes/docs/recovery D329 ainda aguardam CI/merge, sem VPS alterada. #585/#429/#319 abertas; sem 50x24 real.


## J5/D330 — painel operacional N50 WS no celular (13/11/2026 UTC; candidato sem release)

Issue #603, branch `work/issue-603-j5-d330-n50-ws-ops-mobile`. Implementacao independente da coleta D329: renderer estático mobile PT-BR do auditor owner D323, validação fail-closed de schema/flags 24h, estados de fallback N2 e timers, e CLI owner com tres opt-ins gravando HTML local 0600, sem HTTP/JS/ordens. Testes de 24h sintéticas/0h/fallback/contradição/DAC e documento `docs/J5_N50_WS_OPERATIONS_MOBILE_D330.md`. **Ainda candidato:** PR/CI/revisão/merge pendentes na redação desta nota; não foi executado na VPS, nenhum dado real ou 24h atestado por esta interface. J5 #6, J1 #2, #319, #429 e #585 permanecem abertas. A execução D329 root dos timers ocorreu separadamente com 21 testes offline OK; primeiro fechamento real permanece pendente e não é dependência de implementação D330.


## J1/D331 — diagnóstico após 42 eventos persistidos (13/11/2026 UTC)

Evidência VPS após D329: WS 13:59:31–14:00:01 UTC exit65, ACK1, 673 frames, 42 `accepted_postclose_trade_clock` e 42 `closed_events_appended_to_ws_journal`, mas falha `invalid_or_gapped_market_data` antes de D313. N2 fallback success 14:00:04 e N2 REST success 14:02:04, WS/rotation disabled. Não presumir oito membros específicos ausentes nem causa exata. Issue #605 D331 classifica os literais internos de erro no supervisor para distinguir replay conflitante, gap/backfill, erro SQLite, OHLC e escopo, sem alterar o tratamento de dados. Testes sintéticos 42+falha e 50/50, recovery root in-place a partir da D329, documentação D331; candidatos à CI/revisão/merge. NENHUMA mudança VPS nesta implementação, nenhuma prova real 50/50/24h/36h ou ordem. J1 #2, #585, #429, #319 abertas.


## J4/RUNNER-COST1 — fechamento residual sintético com custo (13/11/2026 UTC)

Enquanto a J1 D331 WS permanece agendada em VPS para 14:59:30 UTC, task independente J4 #607 usa PRE4 e J3/PRE2 existentes para apurar liquidação hipotética do runner residual após três parciais completas, sem duplicar abertura/funding/fees nem inferir fills de trailing. Exemplo 100=50+30+14+6 e saída final líquido de referência LONG 1107.29 com hipóteses documentadas; flags de negociação/resultado real/liquidação continuam false. Código `synthetic_runner_costed_close.py`, testes e contrato `docs/J4_RUNNER_COSTED_CLOSE_RESEARCH.md` candidatos para CI/PR/merge. Nenhum deploy, conta, posição real ou mudança da J1; épica J4 #5 permanece aberta.


## J1/D332 — hipótese de incompatibilidade do símbolo N50 (13/11/2026 UTC)

D331/VPS 14:59:31–15:00:03Z: ACK1, 677 frames, 42 CLOSED confirmados postclose persistidos, falha `ws_scope_member_invalid` exit65 e fallback N2 success, WS disabled e N2 enabled. Código identifica possível quebra entre `j1_auto_usdt_perp` (base de 1 caractere permitida) e `bybit_linear_candle_research` (exigia 2). Issue #609 prepara correção limitada, teste de coorte 50 com base sintética de 1 caráter e recovery D332 a partir do SHA D331 realmente instalado; não inferir identidade do símbolo privado nem afirmar causa provada. Em paralelo J4 #607/PR #608 integrada sem deploy em `main=86fba0fdf38cc88109c8f4fe3bb5d62bd51d8723`, testes 2.821 Linux + Windows/PAPER verdes. A J1 e #319 continuam abertas; 50x24h e 36h não aprovados.


### D332 — preflight anti-recovery repetitivo

Preparado auditor owner-only count-only de gramática da coorte real N50. O recovery só fará cutover se detectar na coorte um caso de base USDT com 1 caractere que o parser D331 rejeitava e o novo aceita, após revalidar 50 membros, ranked scope e cache. Se não detectar, aborta antes de desabilitar REST N2: evita repetir a falha 42/50 por suposição. Testes sintéticos novos e 7 suítes offline no instalador; root release ainda separado.


### D332 — compatibilidade completa de persistência

Primeira CI do D332 encontrou bloqueio adicional no journal imutável: regex de símbolo do payload 2..24 rejeitava base de 1 caractere mesmo quando parser WS já aceitava. Corrigido para 1..28 alinhado ao ranking auto; testes exigem persistência e auditoria 50/50, mais extremo de 28 caracteres. Nenhuma migração ou modificação do banco real.


## J1/D333 — recuperação transacional robusta (13/11/2026 UTC)

VPS conferida read-only: WS/rotação inactive/disabled após D331 exit65 15:00:03 UTC, N2 active/enabled e último serviço N2 success 15:02:04 UTC. D332 entrou na main `de26e3afb43fe4813ca66cc6dbf08c541e19526d`, mas não foi instalada. Novo bloco #611 corrige risco operacional: um preflight owner D332 que abstivesse após checkout deixaria o código em SHA novo apesar de N2 seguro. `recover_j1_n50_ws_d333_once.sh` registra trap antes do checkout e retorna old SHA em falha, junto com N2 se necessário; testes com mocks validam preflight, cutover, falhas de rollback e sucesso. Não há prova de 50/50, 24h, 36h ou identidade marketwide. CI/PR/revisão e root gate são separados, sem ordens.


## J3/PRE29 — composição de risco do runner residual (13/11/2026 UTC)

Frente paralela à J1 D333: issue #613, branch `work/issue-613-j3-pre29-runner-liquidation-gate`, módulo `synthetic_runner_liquidation_gate.py` e teste de trajetórias sintéticas. J4 #607 já calcula a saída residual com custos, mas não verifica se mark path J3 poderia ter indicado liquidação, stop ou target ANTES do encerramento declarado. J3/PRE29 vincula fixtures financeiros e ticks, permite net apenas como referência condicional no caminho discreto sem terminal; omite o net quando terminal de mark/stop/target surge, preservando todas as flags de trading/liquidação real falsas. Proxy mantém notional inicial e não modela redução após parcial. Doc `docs/J3_RUNNER_CONDITIONAL_RISK_GATE.md`; PR/CI/merge ainda candidatos neste registro. J1 D333 timers já armados pelo operador, auditoria futura independente. Sem deploy, dados reais, ordens nem custo extra.


## J2/CONFLUENCE1 — composição de hipóteses BTC/rompimento + pullback (13/11/2026)

Após PR #614 da J3 merge em `main=37a78ef9040944195ccdeecbc532267bc8b2402c`, frente J2 #615 independente das próximas janelas da J1. Novo `synthetic_entry_confluence.py` usa PRE4 BTC/rompimento e J2 trend/pullback com relógio/feature configuração comuns, voto somente do último candle fechado, ranking de pesquisa determinístico e abstinências explícitas contra sinais antigos, BTC lateral/estressado ou direções opostas. Fixtures e documento `docs/J2_SYNTHETIC_CONFLUENCE_RESEARCH.md`; PR/CI/merge pendentes de evidências neste checkpoint. Sem execução real/ordens nem consumo direto de WS. J1 D333 primeiro fechamento real 50/50 verificado às 16:00 UTC; timer next 16:59:30 UTC e rotação next 17:01:15 UTC; 24h/36h ainda não validadas.


## J3/CONFLUENCE-OOS1 — ablação pareada sem dados reais (13/11/2026 UTC)
A J1 D333 teve primeira hora N50 50/50 após recuperação, mas aguardam-se 24h/36h e identidade #319 (ver #585); não interromper timers. Em paralelo, issue #617, branch `work/issue-617-j3-confluence-costed-oos`: composição de confluência J2 #616 com fold purgado J3 e custos do motor AB existente, sem reimplementar indicadores. O braço confluente é subconjunto do screen BTC/rompimento, com denominador de oportunidades idêntico; scores são apenas marks sintéticos ex-post, sem sinal, backtest financeiro aprovado ou ordens. Implementação e testes sujeitos CI/review/merge, sem deploy. Contrato `docs/J3_CONFLUENCE_COSTED_OOS_RESEARCH.md`.


## J1/D335 — segunda janela D333 falhou por abstenção de auditoria (13/11/2026)
Leitura real VPS: hora 16:59:30–17:02:00Z ACK1, 3500 frames, 50 closed WS append, mas `ws_owner_hour_audit_abstain`, `confirmed_contracts=0`, exit65. WS/rotate disabled e N2 REST enabled/active via OnFailure; primeira hora 50/50 válida, continuidade não. Issue #619 investiga margem insuficiente entre budget WS +119s e auditoria D313 +120s; candidato D335 limita lease a +105s e adiciona regressão de 10s de atraso. Hipótese ainda não atestada exclusivamente. Sem mudanças VPS nesta PR, sem reiniciar serviços. #585/#429/#319 abertas.


## J1/D336 — recuperação root a partir de D333 (13/11/2026 UTC)
Após PR #620 D335 merged `main=b20758c91fa94881ddcba9ec130d91bdf508076a`, VPS permaneceu N2 REST `active/enabled`, WS/rotate `inactive/disabled`; broker não acessa checkout privado para leitura do SHA. Frente issue #619 em branch `work/issue-619-j1-d336-transactional-recover` prepara script root pinado no D333 esperado, janela de corte segura, owner regression e rollback transacional. Candidato a CI, revisão, merge **sem deploy**; nenhuma reinicialização ou ordem realizada. Mesmo após D336, J1 exige 24h, rotação 36h e #319. Documento `docs/J1_N50_WS_D336_ROOT_RECOVERY.md`.


## J5/PROGRESS1 — UI de horas observadas independentemente da coleta N50 (13/11/2026 UTC)
Para evitar painel 0/24 opaco durante D323, issue #622 cria projeção offline de cada hora 50/50 no log sanitizado (não evidência oficial), sequência recente, falhas, ausências e duplicatas, com HTML PT-BR responsivo e CLI stdin somente com opt-in. Uma sessão com 50 writes mas auditoria abstida é falha. Mesmo 24 logs favoráveis não fecham D323 nem rotação. Branch `work/issue-622-j5-n50-hourly-progress`; código/testes/docs dependem de gates CI e revisão, merge sem deploy. D336 segue instalado com timers WS/rotate ativos, N2 inativo; coleta nova 18UTC ainda sem relatório confirmado no momento da abertura da tarefa.


## J2/WS-READ1 — ponte para journal N50 WS após D336 (13/11/2026 UTC)
Incidente J1 D335 corrigido, primeira hora pós-D336 18:00 UTC 50/50 com digest e exit0; WS/rotação ativos, N2 standby. O pesquisador J2 D300 antigo depende de REST N50, agora HALT; issue #624, branch `work/issue-624-j2-ws-readonly-24h` implementam leitor descritivo independente e read-only sobre journal WS D313, com duas auditorias e janela 50×24, sem remapear REST/WS. A dependência temporal dos 24h reais permanece: código e fixtures não autorizam sinais nem homologação D323. Tests/CI/revisão/merge sem deploy. Contrato `docs/J2_N50_WS_PRIVATE_24H.md`.


## J5/MVP1 — produto mobile interativo, não mais só relatórios HTML (13/11/2026 UTC)
Issue #626 e branch `work/issue-626-j5-functional-mobile-paper-mvp` partem de `main=df81860a21580c2843d87f2ff509d1efc71aeccc`. Implementados `web/app/index.html`, `style.css`, `engine.js`, `app.js` como console PAPER local com navegação, posições persistidas, partial/runner, importação de snapshots sanitizados N50/J2, status de fontes ausentes e travas exclusivas de simulação. QA de navegador e matemática offline e docs acompanham mudança; aguarda CI/PR/merge seguro sem deploy. A VPS D336 segue coletando autonomamente e nada aqui garante entrada/ordem real. Contrato `docs/J5_PRODUCT_APP_MVP.md`.


## J5/APP-DATA1 — exportador N50 count-only para console (13/11/2026 UTC)
Após J5/MVP1 #626/PR #627 integrada na main `d5c697efe0c617474ca15b798607390355965b4e`, issue #628 e branch `work/issue-628-j5-n50-journald-countonly-exporter` integram `scripts/export_j5_n50_ws_journald_once.py` para converter journalctl JSON da unidade WS no schema importável do app. Não há consumo automático da VPS, API, símbolos, ordens, deploy ou alteração de timers; só execução futura owner-gated. Testes/CI/review pendentes ao criar a branch, contrato `docs/J5_N50_JOURNALD_IMPORT_BRIDGE.md`.


## J5/APP-SYNC1 — atualização N50 de 60s no browser local (13/11/2026 UTC)
Issue #630, branch `work/issue-630-j5-loopback-n50-live-status`, base `main=32c4df74e47c7b08780573b9d59dc70289668545` (J5/MVP1 #626 e APP-DATA1 #628 integradas). Novo servidor `scripts/serve_j5_local_readonly.py` lê journalctl sanitizado em loopback 127.0.0.1:8765 e fornece `GET /api/n50-progress` para auto-refresh local da página existente; importação manual e simulações continuam. Testes e docs acompanham. Não há deploy, publicação HTTP, alteração na VPS nem ordem real. Último checkpoint read-only N50 em 13/11 23:01 UTC: 21/22/23 UTC 50/50, completando seis horas seguidas 18–23 UTC após D336, sem D323 24h. `docs/J5_LOOPBACK_AUTO_STATUS.md`.


## J5/APP-SYNC2 — pesquisa J2 automática no painel local (13/11/2026 UTC)
Após #630/PR #631 integrados à `main=f003784a4f66cee0eeb46827d8009a3ce7b86dea`, issue #632 e branch `work/issue-632-j5-loopback-j2-readonly` adicionam segundo endpoint privado localhost `/api/j2-research`. Reporta apenas 50×24 métricas descritivas agregadas após wrapper owner J2 existente, nenhuma linha de símbolo ou aprovação. UI consulta a cada 5min e recusa data stale. Sem acesso root, nenhuma alteração VPS, deploy ou ordens. A prova real J1 D323 ainda depende da janela 24h, a pesquisa poderá ficar vazia até lá. `docs/J5_LOOPBACK_AUTO_STATUS.md`.


## J5/#636 — coorte do N50 visível separadamente no painel (15/11/2026)

No WS real observamos 24 fechamentos 50/50 em 13–14/11 (22 de uma coorte, 2 da seguinte) e depois 18 fechamentos 50/50 da nova coorte até 15/11 09:00 UTC. O contador geral de logs não demonstra por si mesmo os mesmos 50 ativos por 24h. #636 adiciona contagem independente de horas da **mesma** coorte no painel J5, com indicação de troca de universo, mas sem promover a D323 ou o Top50 #319 a PASS. Código candidato à CI/merge, nenhum deploy, sem ordens. J2/J3/J4/J5 continuam em paralelo enquanto a D323 espera somente a janela já em curso. Ver `docs/J5_N50_COHORT_PROGRESS.md`.

## J2/WS-WATCH1 #638 — integrar watchlist D308 à fonte N50 WS auditada (15/11/2026)

J2 já possui indicadores de rompimento, tendência/pullback, BTC/força relativa, confluência sintética e ablação J3 OOS. O gap concreto era conectar a watchlist **REST D308** ao leitor da epoch ativa **WS D624**. Issue #638 / branch `work/issue-638-j2-ws-n50-watchlist` implementam projeção read-only e classificação de observações LONG/SHORT usando as regras puras D308 compartilhadas, sem duplicar a matemática nem gerar sinais, ordens, preços ou PnL. CLI owner com dois opt-ins e confirmação privada adicional para símbolos; padrão é apenas contagens. Testes adversariais e documentação em `docs/J2_N50_WS_DESCRIPTIVE_WATCHLIST.md`. **Candidato em revisão/CI, sem merge ou release neste checkpoint.** Independente do gate D323/Top50 J1; não precisa reiniciar horas N50.


## J2/J3 #640 — aferição de observações WS em horizontes futuros (15/11/2026)

PR #639 J2 shortlist WS/D308 integrada no GitHub SHA `e7904d65237cd99be4c42f250df53e592c6b53b8`, CI Linux/docs + Windows/offline + PAPER/mobile verdes, sem deploy. Agora issue #640, branch `work/issue-640-j2-j3-ws-forward-outcomes` implementa módulo puro de congelamento e maturação 1/4/8/24h, com custos J3 existentes, BTC de referência e abstenção para falta de candles/coorte divergente. Testes e documentação em `docs/J2_J3_WS_FORWARD_OUTCOMES.md`. **Este incremental é candidato à CI/revisão e não é sinal ou backtest válido; sem deploy.** J1 D323 e #319 seguem gates operacionais separados.

## J5/#642 — candidatos J2 agora representáveis no app PAPER (15/11/2026)

Issue #642, branch `work/issue-642-j5-ws-watchlist-mobile`: interface mobile adiciona painel de observações J2 alta/baixa sobre a watchlist WebSocket já integrada por J2 #638, com cards opcionais de ticker/direção/força BTC/volume sob **importação privada explícita**, e contagens apenas na falta de símbolos. Sem upload, persistência, ordem, novo GET, release ou API. Contrato de segurança JavaScript e QA de Chromium com 320/390/768/1280 documentados em `docs/J5_WS_WATCHLIST_MOBILE.md`. **Código candidato à revisão/CI; sem merge/deploy neste checkpoint.** Gate D323 #585/Top50 #319 mantido.


## J2/J3 #644 — registro de decisões antes de resultados WS (15/11/2026)

Após merge J2 #639 (`e7904d65237cd99be4c42f250df53e592c6b53b8`) e J2/J3 #641 (`d30447f865538161fc80f908aee2f3a32642702c`), a issue #644 / branch `work/issue-644-j2-ws-prospective-ledger` introduz opção de last closes privada no replay J2/D624 e registro local da shortlist uma única vez por UTC sob owner, com avaliação posterior 1/4/8h da mesma coorte e premissas de custos explícitas. Não duplica coletor nem endpoints. Testes e `docs/J2_WS_PROSPECTIVE_DECISIONS.md`. **Candidato à revisão/CI e sem instalação VPS**, sem ordem ou performance comprovada. D323 #585 e marketwide #319 continuam separados.

## J2/J3 #644 — código integrado; operação prospectiva ainda não iniciada (15/11/2026)

PR #645 **MERGED** em `main=f71293d7c9a11898b995e5a53acc4a2d531c5680`; issue #644 fechada. CI final GitHub Actions `43712011578` Linux/docs + Windows/offline e `43712011580` PAPER/mobile concluídas com SUCCESS. Módulo owner de captura imutável/horizontes 1/4/8h integrado **somente em código**, não instalado/rodado na VPS. Não há timestamps prospectivos independentes, ganhos demonstrados ou ordens. D323/J1 e Top50 #319 seguem abertos.

## J5/PAPER-MARK1 #646 — variação bruta por mark manual no aplicativo (15/11/2026)

Issue #646, branch `work/issue-646-j5-paper-mark-reference`: UI de posições abertas com mark digitado e PnL bruto referencial usando exclusivamente BigInt já existente, após parciais. Testes Node/Chromium 390 px e contrato `docs/J5_PAPER_MARK_REFERENCE.md`. **Código candidato** a CI/revisão/merge sem deploy; não mostra mark real de exchange, preço ao vivo, PnL líquido/realizado, custo ou liquidação. N50/SQLite/VPS e watchlist J2 não mudam; nenhuma ordem.

## J5/PAPER-MARK1 #646 — indicador mark integrado no app (15/11/2026 UTC)

PR #647 **MERGED** SHA `94c78554f8531d258626df7f8781f7b82e9f4c82`, head `723e26b1a6e2fb174420963acc8d5722218c1b13`, CI 43713120923 Linux/docs+Windows e 43713120890 PAPER/Chrome SUCCESS. Issue #646 encerrada. Exibe variação bruta hipotética LONG/SHORT e após parciais, entrada mark manual, sem dados reais/custos/liquidação/ordem; nenhum deploy.

## J5/PAPER-BACKUP1 #648 — restaurar JSON PAPER após exportação (15/11/2026 UTC)

Issue #648 e branch `work/issue-648-j5-paper-backup-restore`: leitor local estrito do export existente, E.validateState e chaves exatas, confirmação explícita antes de substituir cenários, cancelamento sem mutação e persistência local. QA Chromium real de reset/cancel/restore/adulteração e documentação `docs/J5_PAPER_LOCAL_BACKUP_RESTORE.md`. **Código candidato à CI/review/merge seguro**, nenhum novo endpoint, alteração do J1/WS, VPS ou ordem real. D323 #585 e Top50 #319 mantidos.

## J4/J5 AUTO-PAPER1 #650 — alvos e stop no mobile, somente fixtures (15/11/2026 UTC)

Base `main=d1afead1dbbab8bf2ab3fc608e110c84320f99f3`, issue #650, branch `work/issue-650-j4-j5-paper-auto-exits`: opt-in de alvos de 1/2 etapas e stop de marca fictícia por posição PAPER nova, automático somente quando o usuário fornece e confirma **um próximo fechamento hipotético**. Reutiliza `partialExit` / `closeRunner` BigInt; guarda passo/idempotência local e proveniência dos eventos, mantém import/export v1, compatibilidade com posições legadas, runner residual e detecção de adulteração. Testes Node/Chromium preparados e contrato `docs/J4_J5_PAPER_AUTOMATIC_EXIT_SIM.md`. **PR/CI/merge pendentes neste checkpoint**, sem publicação, acesso real, ordem, marcação de exchange ou mudança J1. J4 Python persistente continua separado e não homologado para negociação.

## J5/J6 AUTO-BATCH #652 — replay de 24 marks sintéticos no celular (15/11/2026 UTC)

Após integração #651, issue #652 e branch `work/issue-652-j5-paper-batch-marks` acrescentam processamento offline transacional de 1..24 fechamentos hipotéticos digitados no textarea de uma posição PAPER com gatilhos. Reutiliza o mesmo `applyAutoPaperStep` de #650 (sem dupla matemática), valida todo o lote, clona estado para garantir rollback em erro tardio, persiste apenas ao final, conta passos após STOP e mantém import/export v1. Testes Node/Chromium e `docs/J5_PAPER_BATCH_MARK_REPLAY.md` na branch. **PR/CI/merge a confirmar; não declarar operacional na VPS, financeiro ou OOS**, sem qualquer ordem real, rede/GET novo ou release. J1 #585/#319 permanecem independentes.

## J1 / D353–D354 — 24h da mesma coorte comprovadas em serviço; SQLite D323 ainda sem PASS (15/11/2026 15:10 UTC)

**Prova real read-only VPS** documentada na issue #585: os fechamentos de 14/11 16:00 a 15/11 15:00 UTC formam **24 horas consecutivas e distintas**, todas com `confirmed_contracts=expected_contracts=50`, `missing_contracts=0`, `closed_events_appended_to_ws_journal=50`, `failure_category=null`, `orders_sent=false`, hora e digest presentes, mesmo `ranked_scope_sha256=4b81c74306c930561856ebb09db8e195b6b50383df0636ee71d018230717041e` e `ws_metadata_sha256=24ee84514e180a374a1a48940a7f0af9f188f5ba895d28dca2a8c66ba2ff7cfd`. Logs consultados em trechos pequenos, recuperando as seis linhas que a saída agregada do broker havia truncado. **PASS de observação do serviço na mesma coorte, não auditoria do banco**. Rotação real devida com preservação da epoch anterior em 14/11 15:13 UTC; timers N50/rotação ativos/enabled e serviços sem falha.

**Auditoria owner D323 pendente:** gateway/sidecar instalado e ativo, mas operação específica D323 não está exposta nas ferramentas MCP conectadas neste chat; auditor REST legado retorna `sqlite_owner_audit_blocked` e não serve como prova do WS. Automação das 15:05 UTC iniciou 15:06:31, terminou 15:09:10 com `requires_user_action=true` e conteúdo vazio; nenhum relatório `ws_24h_local_evidence_verified`, 1200 linhas revalidadas ou digest SQLite owner obtido. Diagnóstico de exposição registrado na [issue gateway #238](https://github.com/leandrosilveiradepaula/agente-sql-langgraph/issues/238), registro D354 em #585. Não contornar DAC, não repetir coleta/reiniciar coorte, não declarar D323 PASS.

**Gate separado Top50 #319:** universo provisional de pesquisa N50 funciona; `marketwide_top50_verified=false` e `crypto_identity_independently_verified=false`; ranking/elegibilidade marketwide permanecem não homologados. A issue #2 da J1 **permanece aberta** pelos critérios atuais. Próxima ação elegível: obter a invocação read-only owner D323 por conexão autorizada/catálogo atualizado, examinar JSON sanitizado, só então concluir subgate 24h; depois resolver #319 sem nova coleta da mesma coorte. Nenhum trade, release, serviço alterado ou gasto adicional.

## J1/Top50 #319 — classificação D279 já concluída; escopo de aceite corrigido (15/11/2026)

O Product Owner reafirmou que a classificação manual de cada criptomoeda foi **substituída pela triagem automática D279–D282 em 11/11**. A issue #319 foi corrigida para NÃO voltar a Instagram/redes sociais, provas token a token ou duas fontes independentes como exigência para **pesquisa J1**. Filtro atual: futuros USDT lineares ativos na Bybit, excluindo tipos não compatíveis, TradFi/tokenizações e casos ambíguos. Prova histórica: 930 contratos varridos, 370 candidatos técnicos provisórios, 370/370 cruzados com velas históricas D256; D286/D287/D294 fornecem seleção/epoch. D323 de 15/11 validou 24×50 e 1.200 linhas WS privadas, sem ordens. **Pendência concreta:** validar integralidade do ranking sobre o pool elegível em seu PIT, candles fechados e cobertura das exclusões/faltas/rotação; sem reclassificação manual nem reset da coleta. Flags de identidade independente/global/negociação não são alteradas; gate J6 permanece para execução real. #319 e J1 #2 continuam abertas até evidência suficiente de ranking corrente e aceite adequado ao escopo pesquisa.

## J1/Top50 D357 — auditoria real parcial do ranking e correção de observabilidade (15/11/2026 UTC)

Rotação WS real de 14/11 ~15:13 UTC: 372 GETs no rank, 1 no metadado, new epoch ativada, antiga preservada, scope SHA `4b81c74306c930561856ebb09db8e195b6b50383df0636ee71d018230717041e`, igual à coorte D323 PASS 24×50/1.200 linhas SQLite. Auditoria do código detectou falta de contagens de 24h completos/incompletos da pool no recibo D321; logo o Top50 **integral da pool no PIT ainda não está demonstrado** a partir dos logs existentes, embora a seleção e os 50 WS funcionem. Não reabrir classificação D279, não reiniciar N50. Branch `work/issue-319-j1-top50-rank-coverage-witness` acrescenta contador/digest/flag fail-closed no relatório de rotação, preserva regra research-only e manda testes de falsificação. Acesso `runuser` owner via broker recusado (`cannot set groups`), sem contornar DAC; nova prova real requer canal autorizado e release separado. #319 e J1 #2 não fechados apenas pela correção de código. D357 detalhado em `docs/J1_TOP50_RANK_COVERAGE_AUDIT_D357.md`.

## J1/D357 — melhoria da auditabilidade Top50 integrada ao GitHub (15/11/2026 UTC)

PR #654 MERGED no SHA `dd6aab6d02de8452346b236b3c1f3ff4e28d7869`, CI final Linux/docs e Windows `43733496451` SUCCESS, Chrome/PAPER `43733496337` SUCCESS. Recibo D357 passa a evidenciar contagens de candidatos com 24h completas, zeros e incompletos no rank D286 → selagem D287 → telemetria de rotação WS D321; código **não implantado** na VPS. D323 auditou 1.200 registros 50/50 da mesma coorte; rotação real 14/11 preservou epoch anterior, 372 GETs de rank, 1 metadata GET. A instrumentação não recria contagens retroativas e não afirma identidade/trading. **Pendência concreta #319:** provar cobertura integral da pool no PIT com recibo da execução owner autorizada depois de gate de implantação, ou manter ranking provisório se faltarem candles. J1 #2 segue aberta por esse gate, sem voltar à classificação manual D279, sem reiniciar N50, ordens ou custos.

## J1/D359 — prova final PIT Top50 via auditor isolado na VPS (15/11/2026 UTC)

Autorizado pelo Product Owner. Implantação sem cutover para proteger N50/D323: checkout owner 0700 separado do serviço, SHA pinado, testes D286/D287/D321 offline, censo real GET-only uma vez em janela 19:01:30 UTC de 15/11, recibo D357 de contagens/cobertura da pool. Código/CI no GitHub em preparação; **não alegar novo PASS antes do job real**. Restante J1 #319 depende de `rank_incomplete_24h_candidates=0`, catálogos PIT consistentes, hashes e status sucesso. Sem alterar serviço N50, banco, timer, credenciais ou qualquer ordem. D359 documentado.

## J1/D359 — CI verde e auditor proprietário isolado preparado (15/11/2026 ~18:43 UTC)

PR #655 MERGED SHA `b75124c2efbfa1a2a5d1b2c38f0f597c397e2d90`, 3/3 CI SUCCESS. VPS job `484e99fb820b435e8096c471ec2dfc8a` rodando: duas pipelines CI revalidadas, SHA head pinado, regressão offline owner 9+12+11 testes PASS, N50/rotador não alterados. **Captura real D359 ainda não começou** (janela UTC 19:01:30). A automação `6af9fcfb246881919ea498430a0b3496` verificará resultado às 16:20 BRT e poderá concluir #319/#2 somente se recibo real e critérios de pesquisa forem comprovados. Coleta D323 24×50/1200 já PASS, mercado real/trading permanece desabilitado. Não reiniciar ciclo nem pedir "prossiga".

## J1/D360 — aceite técnico da coleta/ranking Top50 para pesquisa (15/11/2026, 20:24 UTC)

**PIT real final comprovado:** na VPS, D359 job `484e99fb820b435e8096c471ec2dfc8a` status `completed`, exit 0, `D359_POOL_COMPLETENESS=PASS_RESEARCH_ONLY`, horário de captura 19:01:30–19:13:54 UTC e 24h fechadas até 19:00 UTC (`1794769200000`). **370/370 candidatos elegíveis técnicos da pool D279 tinham histórico fechado completo**, 0 incompletos, 0 zeros, catálogo pré/pós estável, 372 consultas, seleção selada de 50 com digests (pool `115eb222184de24706f585143d343d9064d52f2d2e0e329de45730e37c231c96`, rank `72141c142897c7fff84c001a1945490d3453ff3b20e5d75c756553d95fa98de8`, scope `3e41cce27e68fa0c9c267fa5adeb240161657fbe04bb1575b48b4e1f75f99258`), `orders_sent=false`, `database_modified=false`. Registros reais anteriores: D286 11/11 370/370 com janela PIT própria; rotação D321 14/11 com nova epoch e antiga preservada; D323 15/11 aprovou 24×50 e 1.200 registros SQLite WS da epoch 14/11. **Não confundir snapshots diferentes** ou promover retrospectivamente a completude da seleção 14/11.

**Código e validação:** PR #654 D357 (`dd6aab6d02de8452346b236b3c1f3ff4e28d7869`) e PR #655 D359 (`b75124c2efbfa1a2a5d1b2c38f0f597c397e2d90`) integradas. PR #655 head revisado `852646205dfa5a7bcedfccbdfcf9dd8eedf2502b`, 3/3 CI Linux/docs, Windows/offline, PAPER/Chrome verdes, 32 regressões owner locais PASS. Auditor foi instalado em checkout privado **isolado**, não houve atualização do código do serviço WS/rotador, SQL write, mudança systemd, ordem ou gasto. Timers WS/rotação permanecem ativos/habilitados na verificação de 20:23 UTC. A automação de 16:20 BRT não publicou o resultado, portanto o próprio executor reconsultou e gravou a evidência no GitHub (issue #319 D360), que foi **CLOSED/completed em 20:24:48 UTC**.

**Decisão de aceite:** J1 é aprovada **no escopo de fundação de dados e seleção dinâmica de Top50 técnico de perpétuos USDT para pesquisa pessoal**, com ingestão/read-only, histórico UTC fechado, qualidade, persistência, integridade WS, rotação e seleção PIT causal auditados. O aceite não implica catálogo crypto-only global independente, fonte autenticada para ordens, garantia de feed ininterrupto futuro, revisão de todos fornecedores Kraken/Binance, homologação operacional 24/7 para produção, rentabilidade ou execução financeira. `marketwide_top50_verified=false`, `crypto_identity_independently_verified=false`, `approved_for_signals=false`, `live_trading_authorized=false` **permanecem obrigatoriamente false**. Issues J1 auxiliares de refinamento (#429 supervisão/health avançado, #525 cenários 48h, #585 reconciliação REST de gaps) podem permanecer abertas para evolução e J6; **não reabrir a coleta/24h já comprovadas**. O produto J2/J3/J4/J5/J6 permanece em desenvolvimento e não está pronto para ordens reais.


## J2/J3 OPS-PROSPECTIVE1 #656 — preflight read-only preparado no código (15/11/2026 UTC)

J1 #2/#319 encerrada no escopo D360 (370/370 pool no PIT e 24×50 WS auditado; não habilita sinais/trading). O ledger J2/J3 #644 já estava integrado mas ainda **não operava na VPS**. A #656 acrescenta verificação sem mutação de owner/DAC/NTP/janela HH:03–HH:59 e reutiliza a auditoria 50×24 de D348/D624; CLI `preflight` sanitizado, testes adversariais e runbook. **Nenhum capture/score real, scheduler, deploy, ordem ou PnL demonstrado nesta entrega.** Issue/PR/SHA e CI devem constar da própria #656/PR; `docs/J2_WS_PROSPECTIVE_PREFLIGHT_656.md`.


## J2/J3 #658 / D362 — executor de piloto prospectivo controlado (15/11/2026)

J1 D360 homologada para pesquisa; PR #657 integrada no SHA `c15231a16b6d97837bb79b4c889da471d33c7035`, CI 3/3. O preflight está **somente no GitHub**, não instalado na VPS. D362 prepara script de one-shot pinado no checkout owner isolado, sem tocar em N50 nem criar agendamento. CI/PR ainda exigem confirmação e merge no SHA exato. Instalação/captura dependem de gate de release e autorização expressa; não declarar operação prospectiva efetiva com base em código. `docs/J2_OWNER_PROSPECTIVE_PILOT_D362.md`.

## J3/J5 #661 — painel PAPER de observações prospectivas (16/11/2026)
Apenas código offline: recepção de decisão J2 em JSON sanitizado e resultados J3 1/4/8h com checagem temporal e estados de abstenção. Não há sincronização com VPS nesta entrega. A captura D364 (0 candidatos) não prova retorno. Ver `docs/J5_PRODUCT_APP_MVP.md` e issue #661. Sem gatilhos de execução real.

## J2/OPS-RECURRENT1 #663 — preparação para observação recorrente (16/11/2026)
Código apenas: um tick de captura J2 owner fail-closed, janela UTC HH:07–HH:13, idempotência por fechamento UTC e renderer de units systemd sem instalação. **A captura recorrente não está ativada.** O único job de score 1h da decisão D364 (#658) foi previamente agendado e deve ser conferido à parte. Gates de release/autorizações pendentes. Ver `docs/J2_OWNER_HOURLY_RESEARCH_D367.md`.

## J4/J5 #665 — risco bruto de margem PAPER (16/11/2026)
Incremento offline de produto: mostrar impacto percentual bruto sobre margem das posições PAPER a partir de mark manual e `leverageAtOpen` (1–100x), alerta sem inferir liquidação ou proteger posição. Testes 1x/20x/50x, SHORT/LONG e partial runner. Nenhum feed/ordem/posição real ou deploy. Issue #665; PR/CI/SHA são registrados no GitHub.

## J3/OPS-FORWARD1 #667 — candidato de score horário de pesquisa (16/11/2026)
J3 somente código: tick read-only owner para avaliar 1/4/8h **de decisões capturadas antes do resultado**, com custos hipotéticos e abstenção sem PnL para horas vazias. Nenhum serviço instalado, nenhuma nova captura ou ordem. Score 1h D364 continua associado ao job único `b8671bba364948c385e129d0009f38d3`; checar seu resultado real à parte. Ver `docs/J3_OWNER_FORWARD_SCORING_D372.md`.

## J4/J5 #669 — estresse adverso PAPER (16/11/2026)
Implementação candidata em branch `work/issue-669-paper-adverse-stress`: perdas hipotéticas 1%/2% em cada posição e soma descritiva do cenário de 2% no painel local. Não tratar cálculo como VaR/liquidação, nem como rollout de app ou autorização de ordens. Aguardam PR, SHA exato e CI antes de aceite.

## J1 #671 — incidente operacional WS após J1 D360 (16/11/2026)
VPS: WS timer/rotation desabilitados após `ws_journal_closed_replay_conflict` de 09:00 UTC; REST fallback ativo mas última execução falhou com `catchup_exceeds_48h_owner_review`, sem GET. A aprovação J1 para pesquisa permanece válida para as janelas auditadas, mas coleta atual não é contínua. Branch `work/issue-671-j1-ws-replay-countonly-audit` desenvolve diagnóstico owner SQLite `mode=ro` e testes offline; ainda não executado contra owner privado. Sem alterar regra de persistência, serviço ou J2. Gate: PR/CI e auditoria real antes de reparo ou reativação. Veja `docs/J1_N50_WS_REPLAY_RECOVERY_D379.md`.

## J1 #671 D380 — código de replay econômico restrito (16/11/2026)
Auditoria real `cia-probe` job `a26605d332994bfdbc542b2f315d5877`, exit 0: epoch válida, PRAGMA integrity OK, fechamentos 08h=50 e 09h=50, total 250 linhas. No frame privado recusado não há prova de campos alterados. Branch `work/issue-671-j1-ws-economic-replay-d380` adapta idempotência apenas para clocks monotônicos com financeiro e identidade invariantes, acrescenta regressões negativas; não altera SQLite no VPS, nem serviço, nem N50 ativo. Reativação depende de release com gate separado.

## J1 #671 / D381 — recuperação WS preparada, sem deploy (16/11/2026)
PR de código #673 D380 integrada main `4f273a6f20193423054d18e8f11b895aa109d12b`, Linux/Windows/Chrome verdes, sem reativar VPS. A execução de retorno J1 está em `deploy/vps/recover_j1_n50_ws_d381_once.sh` na branch `work/issue-671-j1-ws-recovery-d381`, aguardando CI/merge do executor e gate específico de release. `systemd-analyze verify` das units existentes PASS em job isolado real `7ca33e409672436bae39e6a12f8c092d` (a chamada confinada `vps_exec` não tinha DAC e não vale como falha da unit). Nenhum cutover foi executado. Issue #671 permanece aberta.

## Produto D382 — ratificação da automação de trading (16/11/2026)
A decisão D77 de 26/10/2026 **já determinava** execução automática de entradas e saídas. D06 é histórica; explicação anterior de execução manual como destino estava errada. Reforço de contrato: WS N50 de 1h é contexto, não monitoração de posições; entradas, stops e saídas poderão ocorrer intrahora por feed/eventos independentes, com testes PAPER antes de integração live. Próximas tarefas nos escopos já abertos: J2 #3, J4 #5, J5 #6 e J6 #7. Sem ativação de ordens reais, credenciais, serviços novos ou gastos. 

## D383 — venue única escolhida: Bybit V5 (16/11/2026)

O Product Owner determinou Bybit V5 linear para mercado e execução automáticos, sem escolha pendente entre exchanges. Arquitetura documentada em `docs/BYBIT_V5_ARCHITECTURE_D383.md`. REST público já existe na J1; WS atual coleta candles 1h perto do fechamento, mas não substitui feed público contínuo nem WS privado de ordens/fills/posições. Nova frente de desenvolvimento usa Bybit REST+WS com contrato único, sem reiniciar J1. D77/D382 continuam: entradas/saídas intrahorárias automáticas no alvo; `offline_paper` atualmente, `testnet` e `live` bloqueados por gates separados. Próxima unidade: **J2/BYBIT-WS-24X7 #677** (feed público contínuo read-only) em coordenação com **J4 #676** (saídas automáticas PAPER intrabar). Nenhum serviço novo instalado nem ordens reais executadas.

## J1 / D384 — regressão operacional de preflight pós-D381 (16/11/2026)

WS 13:59 UTC rejeitou ativação por `scripts.preflight_j1_n50_ws_systemd` (status `blocked`, exit 65). OnFailure desabilitou WS+rotação e reabilitou REST.timer; REST 14:02 e 15:02 abstiveram por catch-up acima de 48h, sem GET. Auditoria aponta incompatibilidade exata D295 (N2.service deve estar `inactive`) versus D381 (`failed` foi aceito no cutover). Nova correção D384 na issue #671, arquivo `deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh` e runbook D384, com gate de release. **J1 histórica continua aceita para pesquisa, coleta corrente não voltou**. J2/J3 novos timers e ordens reais continuam inativos.

## J2 #677 / D385 — parser intrahorário Bybit (16/11/2026)

Primeira implementação de código: `crypto_intelligence_agent/bybit_public_ticker_state_d385.py` modela snapshot/delta com Decimal exato, valida tempos/sequências e citações obsoletas, planos de subscriptions para N50 e símbolos com posições abertas, sem ordens e sem tocar J1. Testes offline `tests/test_bybit_public_ticker_state_d385.py`, documentação `docs/J2_BYBIT_PUBLIC_TICKER_D385.md`. **Ainda não existe conexão WebSocket persistente na VPS** nem execução de sinais com este módulo; próximo passo #677 é supervisor com ACK/reconnect/backpressure, então #676 PAPER. A issue J1 #671 continua sem cutover D384: PR #679 mergeada `599431c043f863a915178f967af232408029b796`, execução do release pela ferramenta barrada antes do job.

## J2 #677 / D386 — supervisor intrahorário de mercado Bybit (16/11/2026)

Na continuação autônoma sem acesso para cutover J1, o código do supervisor público D386 e testes de fake socket foram propostos para controlar **sessão WebSocket de mercado** com ACK, reconexão, limite de consumo, ping/pong, quote typed D385 e callback PAPER. PR/CI/merge consultar no GitHub e não assumir conclusão sem evidência. O código **não é serviço 24×7 instalado**; próxima integração é conector público real e benchmark em ambiente isolado, depois J4 #676. Sem alterar o N50 J1, ordens, conta ou custo.

## J4 #676 / D388 — stop antes dos alvos (16/11/2026)

Na frente de automação sem VPS, a PR #683 propõe extensão PAPER do journal existente para stop integral `tranche_step=-1`, ativado por mark Bybit, incluindo stop LONG/SHORT, saldo remanescente após parcial, UNKNOWN/pending bloqueante, replays e concorrência. Docs `docs/J4_PAPER_EMERGENCY_STOP_D388.md`. **Checar CI e merge reais antes de classificar entregue**; um stop PAPER é somente intenção, não ordem nativa. Próximo código é coordenar stop primeiro e alvos D387 em um só consumidor de quote, depois integrar runner e feed #677. J1 D384 continua pendente de executor na VPS; não misturar as jornadas.

## J4 #676 / D389 — primeira coordenação de saídas automáticas PAPER (16/11/2026)

Com D387 e D388 integrados, D389 implementa `paper_intrahour_coordinator_d389.py`: um tick pode acionar stop ou alvo, **nunca ambos**; stop vem primeiro. Testes offline cobrem simultaneidade, reservas idempotentes, parcial anterior preenchida/pendente, stale, LONG/SHORT. Evidência de merge/CI depende da PR D389. Nenhum preço simulado equivale a fill e nenhum stop nativo/ordem real está disponível. Próximas camadas: trailing/runner, integração ao WS público D386 e replay intrabar J3/J6. J1 D384 continua pendente da execução na VPS.

## J2 #677 / D390 — primeiro adaptador público de rede Bybit (16/11/2026)

Novo código de integração D390 reutiliza `_real_session_factory` existente de Bybit (importação lazy) para executar uma lease pública de ticker com opt-in, por duração limitada e sem order send, instalada somente como código; não altera J1 nem inicia daemon. Testes unitários offline e documento `docs/J2_BYBIT_PUBLIC_OPTIN_D390.md` na branch `work/issue-677-bybit-public-optin-adapter-d390`. PR/CI/merge conferir no GitHub. Próximo passo: piloto público isolado, supervisor contínuo e integração PAPER, sem produção até gates.

## J4 #676 / D391 — ligação ticker Bybit → stop/target PAPER (16/11/2026)

Implementação `paper_intrahour_quote_router_d391.py` liga as cotações D385/D386 à decisão D389 e ao ledger AUTO4 existente, com testes de parcial/stop/replay, timestamp/latência, símbolo e callback D386 inteiramente offline. A PR #686 tem code review/CI obrigatórios; não confundir com feed Bybit 24×7 implantado ou execução em conta real. D390 PR #685 já integrada `45e291846a4be2e31312b8e8dbf62e777d70e936`, mas sua lease read-only não foi instalada na VPS. J1 D384 continua bloqueada operacionalmente.

## J4 #676 / D392 — evidência executável de fluxo PAPER end-to-end (16/11/2026)

Novo comando `python -m scripts.run_paper_intrahour_proof_d392` e testes integrados exercitam ticker fictício -> router D391 -> stop/targets D389 -> SQLite AUTO4, com entrada 10h05, primeira parcial 10h12, segunda 10h19, stop 10h27, fills *explicitamente simulados* e reinício entre frames, para LONG/SHORT e cenário UNKNOWN bloqueante. O relatório canônico inclui digest e saldo, sem valores de preços nem IDs de posição. **CI, PR e merge devem ser conferidos no GitHub antes de afirmar sucesso**; nenhum feed real ou ordem foi executado por esta tarefa. Documento `docs/J4_PAPER_INTRAHOUR_PROOF_D392.md`.

## J3/J4 D393 — auditar custos somente de fills PAPER explícitos (16/11/2026)

D393 acrescenta `paper_closed_cost_audit_d393.py`, testes e CLI `python -m scripts.run_paper_cost_audit_d393` para conectar o ledger AUTO4 de D392 ao motor de taxas/slippage/funding J3 já existente. Cenário sintético LONG fechado exige preço declarado para três FILLs, calcula custo condicional (-41,385 unidades fictícias com premissas 10/10/5/5 bps e funding 2 bps); cenário UNKNOWN deve retornar campo net null, sem falsa venda. **Não prova liquidação, financiamento real, PnL, preço Bybit ou rentabilidade.** Consultar SHA/CI/merge no GitHub antes de marcar entrega aprovada.

## J3/J4 D394 — hipótese causal de preenchimento PAPER em BBO (17/11/2026)

O módulo `paper_causal_fill_d394.py` usa o journal AUTO4 já existente e ticker D385 posterior à intenção, não o preço disparador. Limita preenchimentos hipotéticos à profundidade bid/ask observada após latência declarada, saldo da intenção, participação configurável e lote PAPER, com replay idempotente. Bloqueia UNKNOWN/ordens encerradas e livros/cotações obsoletos ou rasos. Testes unitários offline e runbook `docs/J3_CAUSAL_PAPER_FILL_D394.md`. **Não é fill real, não comprova lucro, não libera ordens nem liquidação**. PR/CI/merge verificar no GitHub antes de declarar integração.

## J4 #676 / D395 — trailing/runner conectado ao callback de mercado PAPER (17/11/2026)

Implementados `paper_intrahour_runner_bridge_d395.py` e extensão opt-in de `paper_intrahour_quote_router_d391.py` para completar STOP fixo -> parcial -> trailing LONG/SHORT do residual -> reserva reduce-only, sempre pelo AUTO4. Testes sintéticos incluem 30+20 de parciais confirmadas, residual 50, ratchet/trailing, estado persistido, stop prioritário, UNKNOWN, lacunas e execução pelo mesmo callback D391. Evidência de PR/CI/merge consultar no GitHub antes de declarar concluído; não há deployment VPS ou feed contínuo read-only homologado.

## J2 #677 / D396 — prova de cobertura pública por contrato em duas épocas (17/11/2026)

Comando `python -m scripts.demo_public_n50_coverage_d396` demonstra duas leases **sintéticas** usando transporte D386 injetado, 50 contratos por universo e manutenção de posições fora do N50 entre rotações. O motor `bybit_public_ticker_coverage_d396.py` exige 50/50 válidos e todas as posições em cada época, frescor no final, PIT crescente, e falha fechado se qualquer assinante faltar. Testes incluem ACK sem preço, replay, BBO vazio, reconnect com snapshots incompletos, symbol drift e limites; documentados em `docs/J2_PUBLIC_TICKER_COVERAGE_D396.md`. PR/CI no SHA exato ainda devem ser verificadas. **Não há WebSocket 24×7 em produção, nem monitor real na VPS.**

## J3 #4 / D397 — gate de custo financeiro com liquidação proxy (17/11/2026)

Implementado `paper_mark_risk_cost_gate_d397.py` integrando recibo de margem AUTO2/AUTO4, auditoria D393 e mark replay PRE16. Em teste sintético LONG com 2 unidades a 100, parcial 1 a 101 e residual 1 a 103, custo condicional +3,394: **50x e mark adverso 97 vetam o resultado**, ao passo que a mesma marca a 10x permite somente referência condicional (nunca PnL ou segurança real). Tiers PIT, timestamps e fills devem conferir; UNKNOWN, margem ausente, gap e stop anterior suprimem número. Documentado em `docs/J3_PAPER_MARK_RISK_COST_GATE_D397.md`. Conferir PR/CI/merge e SHA no GitHub antes de marcar aprovado; nenhum dado real Bybit, instalação VPS ou ordem.

## J3 #4 / D398 — stress com exposição remanescente após parcial (17/11/2026)

Implementada análise `paper_partial_derisk_risk_gate_d398.py` que reusa D397 + D393 + PRE16 + PRE2 e o mesmo ledger PAPER. Simula marks antes/ao mesmo tempo/depois de FILLs explícitos, reduz quantidade somente depois de preenchimento, mantém custeio de entrada única, fees/slippage/funding e tiers PIT por notional remanescente. Fixture LONG 50x com 2 unidades @100, 1 saída @101 e 1 @103: mark 97 antes da parcial veta, depois dela admite apenas **referência condicional sintética** +3,394, mark 95 veta em ambos. SHORT, 10x, funding assinado, stop/target e UNKNOWN cobertos em testes. **Verificar a PR, CI e SHA no GitHub antes de marcar a entrega como integrada.** Sem feed real, ordens, alteração VPS, margem venue ou promessa de retorno.

## J5 / D399 — risco pós-parciais exibido no aplicativo PAPER (17/11/2026)

Implementado painel responsivo `Risco de liquidação · auditoria PAPER J3` no `web/app/index.html`, importação local de JSON sanitizado D398 com estados de veto/abstenção/resultado condicional, flags estritas em `web/app/engine.js`, atualização acessível por `textContent` e CSS móvel. Testes Node/Python verificam schema incompleto, alegações falsas de lucro/ordens, contagens e layout. **A apresentação é separada dos cenários criados no navegador; não existe vínculo automático a posições reais ou à VPS.** PR/CI/merge verificar no GitHub antes de declarar concluído; sem publicação da UI, ordens, rede ou custo extra.


## J2/J5 D403 — Painel móvel de amostras REST da Bybit (17/11/2026)

O aplicativo recebeu painel para visualizar preço negociado, mark e bid/ask de contratos selecionados, a partir de amostra pontual pública da Bybit produzida por GET do transport J1. Informações voláteis, indicação de amostra vencida após 30 segundos, sem conexões de browser, ordens, vínculo a posições ou autenticação do arquivo. Testes incluídos; CI/merge devem ser confirmados. Necessária conexão WebSocket contínua e homologação PAPER para qualquer monitoramento intrahora de stops reais. Ver docs/BYBIT_PUBLIC_REST_MARKET_PULSE_D403.md.


## Capacidade J5 — atualização de preços públicos por leitura local (D404)

O painel móvel recebe amostras REST da Bybit via o servidor local loopback existente quando este estiver explicitamente habilitado para pesquisa pública e símbolos revisados. Atualização cada 60s, sem mais de uma chamada remota/min pelo backend, indicação de vencimento, sem operações financeiras ou persistência de cotações. Falha de fonte remove preço automático, arquivo manual tem prioridade até reload. Código não representa implantação na VPS ou feed WebSocket contínuo. Testes e plano em docs/J5_PUBLIC_REST_AUTO_D404.md.


## J2 — diagnóstico de rede pública intrahorária (D405)

Preparado diagnóstico read-only da conexão WebSocket Bybit de duração limitada, com relatório somente de ACK, cobertura por contrato/posição, frescor e faixas de latência. Nenhuma ordem e nenhuma nova coleta J1. A VPS confirmou handshake HTTP 101 do WebSocket público Bybit com TLS válido, mas não assinou tópicos nem recebeu tickers; execução do probe Python segue bloqueada pela política do gateway. Ainda não existe monitor WS 24×7 em produção. Consulte docs/J2_PUBLIC_WS_OPERATIONAL_PROBE_D405.md.


## J2 — origem dinâmica do escopo WebSocket reaproveita a J1 (D406)

A ferramenta dispõe de uma ponte read-only que carrega o escopo ativo de 50 contratos da coleta J1, com verificação de integridade, validade e rotação, repassando-o ao observador público WebSocket existente e mantendo posições externas ao ranking quando explicitamente informadas. A fonte é provisória, e não houve instalação nem prova de ACK/frames reais de ticker na VPS; execução Python permanece bloqueada pelo executor administrativo. Testes offline e documentação: `docs/J2_CURRENT_J1_N50_WS_SCOPE_D406.md`. Nenhum ranking paralelo, segundo escritor de J1, transação ou custo.


## J5 — posições do diário PAPER no celular (D407)

Novo painel exclusivo mostra relatórios de posições já persistidas na contabilidade PAPER AUTO4, incluindo parciais, saldo, reservas, necessidade de reconciliação, estado de runner e comprovante de margem solicitado. Fonte é um JSON de leitura somente local com IDs explícitos; não usa dados de corretora nem substitui os cenários salvos neste navegador. Importação não persiste nem executa ordens. Ver `docs/J5_PERSISTED_PAPER_MOBILE_D407.md`; acompanhar CI e merge antes de declarar entrega incorporada.


## J2/J3 — comparar observações prospectivas ao longo de várias decisões (D408)

O aplicativo tem um histórico de pesquisa por horizontes 1/4/8 horas com observações maduras, resultados de marcação favoráveis/contrários e custos hipotéticos, alimentado por resumos offline do score J3 existente. Decisões com zero candidatos são contabilizadas sem imputar perda; repetições da mesma decisão/horizonte são recusadas. Nenhuma taxa de ganho financeiro ou previsão está validada, porque dados podem omitir horas, custo não tem identidade homogênea e registro não foi atestado externamente. Importação na UI não altera posições PAPER. Não instalar/operar VPS como parte desta alteração.


## J4/J5 D409 — demonstração integrada de saídas PAPER no aplicativo (17/11/2026)

O demonstrador offline D402 ganhou uma opção `--mobile-snapshot` que relê o **mesmo diário AUTO4** após um ciclo de três ticks públicos sintéticos, duas parciais e stop, ou um cenário de ordem UNKNOWN que impede novas reduções. A projeção é gerada pelo leitor existente `inspect_paper_positions` e schema J5 `paper_positions_snapshot_v1`, sem inventar saldo nem construir outro journal. O relatório pode ser importado na seção móvel de posições persistidas. Testes ponta a ponta no Node/Python validam o contrato e mantêm o CLI legado estável. É demonstração sintética sem feed Bybit real, posição real, ordens ou VPS. Ver docs/J4_J5_OFFLINE_PAPER_MOBILE_CYCLE_D409.md.


## J2/J4 — Top 50 e posições PAPER em um feed seguro (D410, 17/11/2026)

Preparada ponte de runtime finito entre coorte dinâmica owner J1 D406, tickers públicos D390/D386 e roteador de parciais/stop AUTO4 D391, sem segundo selecionador nem diário financeiro. A posição PAPER fora do N50 é assinada automaticamente; **nenhuma reserva de saída é feita enquanto qualquer ticker do escopo estiver sem cotação fresca na mesma sessão ACK**, e a desconexão reinicia o gate. Verificação de época J1 antes/depois, orçamento máximo de 60 segundos e cinco flags de permissão. Isto é código PAPER de pesquisa, ainda sem WebSocket real comprovado, sem supervisor contínuo, sem contas ou ordens. Documentação e teste em `docs/J2_J4_CURRENT_N50_PAPER_SCOPE_GATE_D410.md`.


## J2/J4 — correção de bloqueio de stop por outro ativo (D411)

Separadas saúde global do Top50 e proteção das posições já abertas. Antes, o silêncio de qualquer altcoin podia travar o stop hipotético de BTC; agora, um preço recente e válido de BTC após ACK pode gerar reserva PAPER pelo coordenador stop-first mesmo se o resto do N50 estiver incompleto. Preço vencido da própria posição continua bloqueando a operação; abertura de posições não foi autorizada. Documento `docs/J2_J4_POSITION_EXIT_VS_N50_HEALTH_D411.md`. Sem deploy/WS real/ordens.


## J5 — saúde WebSocket/PAPER no aplicativo (D412)

Implementado importador visual em português para relatório finito do monitor D411: apresenta cobertura do Top50, preços frescos, posições acompanhadas e o contraste entre **mercado degradado** e **saída PAPER avaliada com preço próprio válido**. Mostra claramente quando o arquivo é sintético, alerta que a sessão não está conectada ao celular e não sugere entradas/ordens. Não persiste dados da exchange nem acessa os journals. Ver `docs/J5_PAPER_WS_HEALTH_D412.md`; validar CI/merge antes de declarar em main.


## J2 — correção orientada pela primeira sessão real de 129 frames (D413)

A VPS comprovou transporte e recebimento de 129 frames para N50 em 3,657s, mas nenhum ACK ou cotação aceito. Identificado bug no supervisor D386: abortava ao ultrapassar 128 frames pré-ACK e ocultava categoria. Correção amplia descarte finito proporcional ao escopo, mantém fail-closed e apresenta contagem pré-ACK. **Ainda não significa ticker ao vivo validado**: faltam novo ACK, snapshots pós-ACK e cobertura com o código atualizado na VPS. Nenhuma ordem/serviço alterado. `docs/J2_N50_REAL_PREACK_BURST_D413.md`.


## J2 — confirmação Bybit real obtida; bootstrap pós-ACK em correção D414 (17/11/2026)

Probes reais BTC e N50 **obtiveram ACK=1**, porém encerraram por `snapshot_required` depois de descartar respectivamente 7 e 263 quadros anteriores ao ACK. Nenhuma cotação aceita: não considerar feed homologado. A correção D414 mantém snapshots/deltas iniciais em memória limitada e só tenta reconstruí-los após validar ACK, sem callback financeiro de pré-ACK. Regressões 7/263, ausência de ACK, reconexão, delta sem snapshot e UI sanitizada adicionadas. Ação restante é CI/merge e nova medição real curta a partir de tarball GitHub SHA exato. Sem operação financeira, custo ou intervenção J1. `docs/J2_REAL_WS_ACK_SNAPSHOT_REHYDRATION_D414.md`.


## J2 — conexão Bybit real validada para BTC; N50 parcial em investigação D415

O primeiro teste público BTCUSDT com ACK, snapshot, 65 cotações pós-ACK e preço fresco terminou com sucesso na VPS. O N50 não terminou: 73 ticks reais, 33 instrumentos distintos e erro `conflicting_replay`. Ajuste D415 corrige comparação excessiva de `cs` como ID único quando o `ts` avança; com mesmo `ts`/conteúdo divergente continua rejeitando. Pendente CI/merge e nova prova real 50/50; não há monitor 24x7 em VPS e nenhuma negociação real. `docs/J2_REAL_N50_CROSS_SEQUENCE_D415.md`.

## J2/J5 — resumo finito de saúde do monitor Bybit (D421, 18/11/2026)

A ponte de dados vivos já fez piloto read-only real na VPS, e a UI local J5 importa relatórios D406/D417, mas ainda não existe serviço público 24×7 nem acesso remoto autenticado do celular. Para eliminar a necessidade de abrir novas amostras individualmente, o novo operador D421 poderá executar 1–24 sessões curtas consecutivas do D418, revalidando o escopo owner J1 por sessão, e produzir um único `JSON` seguro, somente com contagens: cobertura observada, frescor final, expirados e indisponibilidade. Arquivo privado 0600 atômico com lock; uma falha remove qualquer indicação saudável anterior. O mesmo painel móvel aceitará esse contrato por importação local sem WebSocket/ordens/posições PAPER. CI/merge e prova real do novo entrypoint ainda a confirmar; não declarar que a UI atualiza sozinha ou que negocia. A J1 D323 contém 400 registros íntegros na época atual, mas não atingiu o gate 24h. Documento `docs/J2_J5_PUBLIC_N50_HEALTH_CYCLES_D421.md`.

## J5/D422 — saúde N50 automática na sessão local (18/11/2026)

A J5 passa a conter um adaptador somente leitura para o arquivo count-only D421: `GET /api/n50-public-health` apenas em `127.0.0.1:8765`, desabilitado até opt-in com diretório owner `0700`, arquivo `0600` e limite de idade de 180 segundos. O painel local se atualiza a cada 30 segundos e não mantém saúde antiga se o servidor falha; importar JSON manual ainda é possível. Código da branch de trabalho D422, sem implantação ou aprovação de acesso remoto; exigir CI e prova loopback antes do aceite de integração. O ZIP offline permanece desconectado, não é necessário instalá-lo. Próximo valor de produto é acesso autenticado via celular e supervisão PAPER contínua sem ordens reais. Ver `docs/J5_LOCAL_AUTO_HEALTH_D422.md`.

## J5/D423 — preparação da operação recorrente na VPS (18/11/2026)

O sistema já recebeu cotações públicas Bybit N50 em sessões reais e transmitiu o resumo sanitizado D421 por HTTP local (D422). A próxima peça é o agendamento das capturas sem intervenção humana, com templates de timer e serviços systemd que limitam CPU/memória, não escrevem em J1 e mantêm o endpoint J5 restrito ao loopback. **A criação destes templates não é implantação.** O aplicativo ainda não fica disponível no celular por rede, e a J1 não atingiu a prova de 24h; antes de ativar em produção são necessários testes de convivência, segurança, autenticação futura e autorização de release. Consulte `deploy/vps/health-d423/README.md`.

## J5/D423 — monitor N50 instalado localmente na VPS (18/11/2026)

O serviço de leitura do aplicativo está rodando na VPS em **127.0.0.1:8765**, sem exposição pública. O servidor responde HTTP 200 e bloqueia Host não autorizado. O código está protegido em `/opt` sem permissão de escrita do usuário operador. O agendamento da coleta pública N50 está habilitado no `systemd`: repetição a cada 2 minutos nos minutos UTC 03..55, com pausa na janela de fechamento horário da J1. A fonte é o mesmo N50 owner J1, sem segundo ranking, sem ordens ou posições reais. A primeira coleta do novo timer estava agendada para 18/11/2026 **03:03:30 UTC**; o teste do disparo real deve ser registrado em evidência separada antes de afirmar que o serviço recorrente publicou dados. A J1 não foi alterada. **O painel ainda não pode ser aberto remotamente no celular** e a fonte não é 24×7 sem lacunas; falta acesso seguro e integração com posições PAPER. Fonte do release `8e209c01014d69074b1b4ecda4e87b4e03356832`. Documento `docs/OPERATIONAL_STATE.md`.

### Comprovação de funcionamento automático D423 (18/11/2026)

O primeiro disparo real do timer instalando na VPS terminou com sucesso operacional: o processo Bybit público aceitou **11.901 cotações**, observou os **50 contratos** e publicou um resumo seguro que o painel retornou por **HTTP 200**, sem importação manual. Apenas **35/50** cotações estavam frescas no fim, 15 expiraram; o monitor mostrou corretamente estado degradado e bloqueio de sinais. O serviço J1 concluiu o fechamento horário com código 0; hashes/unidades preservados. O monitor N50 está instalado e gera resumos automaticamente nas janelas programadas; não é um feed sem interrupções nem está disponível remotamente pelo celular. Evidência do job watcher `6cb80bc552664d138669f3d3743cd7f8`.

## J4 D425 — sessão finita do WebSocket público aplicada a posições PAPER já persistidas (18/11/2026 UTC)

Implementação de pesquisa em validação: manifesto de regras privado e estrito para positions AUTO4 existentes, CLI opt-in bounded, monitoramento de cada contrato mantido pela Bybit pública via D410, reserva hipotética de stop/target/runner pelo diário já existente e retorno sanitizado. Regra D411 preservada: falta de cotação de outros símbolos N50 não bloqueia avaliação do stop próprio. Não há entrada automática, fill, stop nativo, ordem real, daemon, publicação na VPS ou garantia de continuidade. Testes de rede injetada/journal real PAPER e documentação `docs/J4_PRIVATE_PAPER_WS_OPERATOR_D425.md` adicionados; **não marcar integrado até CI/merge comprovados**. D424 histórico de saúde J5 já integrado na main `25c18875bdb2217e0921171b18a167e7650a2347` sem release na VPS.

## J4 D425 — integração do operador PAPER concluída em código (18/11/2026 UTC)

A composição Bybit WS público → posições PAPER AUTO4 persistidas agora dispõe de CLI opt-in finito e manifesto de stops/parciais/runner, restrições de diretório/lock e testes de stop/target sem FILL, replay e bloqueio de dados inválidos. Integrado em `main` SHA `9a3997e024e84382e617f05ffcc399b3dc5f5176` após **3.315 testes Linux PASS**, Windows SUCCESS e Chrome SUCCESS no HEAD revisado `01839bab999bf46f49794bc59757ad14e9864378`. **Código funcional, não release:** a VPS continua apenas com monitor N50 D423, sem supervisor PAPER, ordens reais ou proteção nativa da Bybit. Um único snapshot real 50/50 frescos não comprova continuidade. Ver `docs/J4_PRIVATE_PAPER_WS_OPERATOR_D425.md` e estado operacional.

## J4 D426 — piloto PAPER sombra sem preparo manual de posição (18/11/2026 UTC)

Implementado em branch de revisão (ainda **não** integrado, testado em rede real ou publicado): `j4_shadow_public_paper_pilot_d426.py` e CLI finita descartável. A primeira cotação válida **pós-ACK** da Bybit pública para símbolo explicitamente escolhido gera **abertura e FILL hipotéticos declarados**, com margem/leverage de cenário, não uma entrada financeira real nem sinal. Ticks seguintes são roteados pelo supervisor D386 e motor existente D391/D389/AUTO4 a stops e parciais apenas fictícias, sem reaproveitar o ticker inicial nem inventar FILL nas saídas. A posição nasce e é eliminada em pasta temporária 0700, sem gravar no J1 ou na VPS D423 e sem exigir criação manual de manifesto PAPER. Retorno restrito a contagens; riscos e limitações em `docs/J4_SHADOW_PUBLIC_PAPER_PILOT_D426.md`. Testes offline validam LONG/SHORT, stop first, pré-ACK, stale, ausência de opt-in e sem ordens. CI e revisão SHA obrigatórios; piloto de dados públicos reais na VPS precisa de gate específico.

## J4 D426 integrado em código, piloto público real ainda não iniciado (18/11/2026 UTC)

Foi entregue caminho de prova sem preparo manual: cotação Bybit pública pós-ACK → referência de abertura PAPER **fictícia** em journal temporário → tick seguinte → avaliação stop-first/parciais no motor AUTO4 existente. Entradas/trades/fills de mercado não são realizados nem inferidos. Main SHA `1d93fcb94066eabbe5dfbf8abdbb9facf86c27d2` após CI Linux/Python/docs, Windows e Chrome **SUCCESS** no head `8bac50a5af6cc8ee5ca137b9c7e39474d200b20c`, sem release. Documentação `docs/J4_SHADOW_PUBLIC_PAPER_PILOT_D426.md`. Próxima ação operacional depende de gate de piloto finito isolado em VPS para dados públicos genuínos, não liberação de ordens nem serviço permanente. Custo R$ 0.

## J4 — preços reais e proteção contra reservas duplicadas comprovados em laboratório (18/11/2026 UTC)

A primeira integração **com dados de mercado reais** foi verificada na VPS, mas **fora do serviço instalado**, em pasta e SQLite temporários: Bybit WebSocket público de um contrato → D385/D386 → cenário PAPER D426 → D391/D389/AUTO4. Na configuração default (alvo 10/20 bps, stop 100 bps), 199 eventos válidos e 197 avaliações HOLD; sem saída porque o preço não atingiu níveis. Num stress funcional com limites extremamente pequenos e **não negociáveis**, 243 eventos válidos produziram uma reserva hipotética de stop e 241 avaliações posteriores exigiram reconciliação, **sem duplicar a intenção e sem FILL**. Não houve ordens, chaves, custos ou modificação de J1/D423. Isso comprova o fluxo em **sessão finita single-symbol**, não estabilidade 24x7, Top50 owner, estratégia lucrativa ou proteção nativa na corretora. A execução do CLI protegido D426 no diretório owner continua bloqueada por isolamento/permissões do conector VPS; release precisa gate e executor não root. Ver `docs/OPERATIONAL_STATE.md` e issue #676 para evidências e jobs.

## J5 D427 — visibilidade da última sessão PAPER em desenvolvimento (18/11/2026 UTC)

Antes, a tela mostrava cobertura do N50, mas não conseguia distinguir **preço observado** de **posição PAPER efetivamente avaliada**. A nova integração (ainda sob CI/revisão) conecta as contagens já emitidas pelo operador D425/D410/D391 a um resumo privado 0600, GET local 127.0.0.1 somente leitura e seção mobile. Mostra quantos ticks chegaram ao motor, quantas reservas **fictícias** surgiram e quantos eventos exigiram reconciliação. Mantém estado explicitamente FINITO, sem dados de posição/preços, com expiração após 180s, 503 fail closed e opt-ins independentes. Isso **não** é monitoramento de conta nem stop real; nenhuma atualização de VPS foi feita. Ver `docs/J5_PAPER_WATCH_D427.md` e `docs/OPERATIONAL_STATE.md` para gates e evidência.

## J5 D427 — acompanhamento PAPER integrado, ainda não publicado na VPS (18/11/2026 UTC)

O painel local agora diferencia saúde do mercado N50 da **última sessão PAPER**. Integração testada: relatório do operador D425 -> contagens sanitizadas sem ID/preço -> arquivo owner 0600 -> GET loopback opt-in -> interface mobile, com estado `sessão encerrada`, falha fechada e expiração 180 s; reservas hipotéticas e eventos de reconciliação são contados, sem inferir FILL/stop real. Todos os gates no SHA `121d35dcaa90c9ce7e8a660163bdd128fe8f1881`: Linux/Python/docs 3.338 testes PASS, Windows PASS, Chrome PASS. Integrado em `main` SHA `75c1a374a5ca3aadc3c655d196ff8d0a608541de`, **sem release da VPS**. Antes do próximo gate operacional, não há monitoramento contínuo de posições, alertas financeiros reais ou decisão automatizada de entrada. Ver `docs/J5_PAPER_WATCH_D427.md` e `docs/OPERATIONAL_STATE.md`.

## J4 D428 — ensaio multissessão PAPER com lacunas explícitas (18/11/2026 UTC)

**Novo código sob revisão, não implantado:** em vez de abrir sessões PAPER isoladas sem garantia entre elas, o ensaio D428 reutiliza um roteador D391 e um lock AUTO4 do começo ao fim de 2–4 leases consecutivas, cada uma WS Bybit público com ACK/snapshot próprios. Mede gaps entre leases, exige que **todos os contratos PAPER configurados** tenham cotações próprias frescas ao final de cada sessão, contabiliza reconexões e impede erro de contadores acumulados por meio de deltas. Falha, feed parado, epoch owner alterada ou gap grande publica alerta D427 fail-closed; reservas UNKNOWN continuam pendentes, sem reenvio/sem FILL inventado. Duração de teste limitada a ≤5 minutos; **não é daemon 24×7, stop de corretora ou segurança financeira**. CLI nonroot 7 opt-ins, sem deploy. Ver `docs/J4_BOUNDED_PAPER_TRIAL_D428.md` para testes/gates. Próximo aceite: CI Linux/Windows/mobile no SHA exato, depois merge sem release.

## J4 D428 integrado em código — ensaio PAPER consecutivo, sem 24×7 (18/11/2026 UTC)

O operador PAPER de sessão única evoluiu para **teste de 2–4 sessões WS públicas consecutivas**, mantendo lock do diário, roteador de stops/targets e watermark causal em memória. Se uma das posições PAPER ficar sem quote fresco ao fim de qualquer sessão, se houver gap de transição excessivo ou report/journal inválido, publica falha fechada em vez de relatar proteção; reservas pendentes ficam pendentes. Contadores por sessão são obtidos por delta, prevenindo impressão de reservas repetidas. CI de PR SHA `4c5e65a1121b96c47dfd57d63992fdcfb88b25bc`: Linux/docs/Python **3.350 PASS**, Windows **SUCCESS**, Chrome **SUCCESS**. Integrado em `main` `e7db6732aa0a665adb7bd5f30c3d239147a7de21`. **Só código e teste offline**: VPS continua D423, nenhum serviço PAPER 24×7 ou ordem real. Doc `docs/J4_BOUNDED_PAPER_TRIAL_D428.md`.

## J4 D429 — detector de cotação parada durante a sessão, em validação (18/11/2026 UTC)

O laboratório real encontrou uma primeira conexão Bybit com ACK mas `lease_abstained` e uma segunda que reservou um stop PAPER sem duplicá-lo. Para não tratar `ACK` e atividade de outras moedas como prova de acompanhamento da posição, D429 adiciona ao receptor público existente um callback opcional pós-ACK; o operador D428 passa a exigir cotação própria recente (idade ≤3s) **durante** a sessão após 5s de aquisição, e não apenas no encerramento. Silêncio de posição interrompe a sessão e publica falha fechada no último estado PAPER; sem reenvio de reservas ou FILL presumido. Código em revisão, sem serviço permanente, ordens ou release. Documentação `docs/J4_HELD_FEED_SILENCE_GUARD_D429.md`. Custo R$0.

## J4 D429 integrado — interromper PAPER por feed próprio silencioso (18/11/2026 UTC)

O monitor PAPER multissessão agora dispõe de watchdog **durante a própria sessão WS**: após ACK, concede 5s para obter o primeiro snapshot; depois, sem tick causal ≤3s de cada contrato mantido, devolve `held_paper_feed_silent` e registra falha fechada, mesmo que outras moedas N50 estejam atualizando. Não cria reserva, FILL ou ordem de compensação; mantém AUTO4 intacto. Integrado no GitHub `main` SHA `9c5d31631bc4a1330c2cf9f621b48b1be64f7b9f` após 3.357 testes Linux PASS, Windows PASS e navegador PASS no head revisado `f7ca365d1f19564011fb5bfa1045bd4a847a9175`. **Código, não release**: D423/J1/VPS preservados; a prova real anterior entre duas conexões foi incompleta, e o guard ainda precisa de ensaio operacional. Documentação `docs/J4_HELD_FEED_SILENCE_GUARD_D429.md`.

## J4 D429 — prova real de falha do ticker próprio aprovada em laboratório (18/11/2026 UTC)

Além dos testes Linux/Windows/navegador verdes, executei o D429 já integrado com websocket público Bybit real em um cenário PAPER **temporário**. O adaptador de teste reteve intencionalmente **47 eventos BTC**, mantendo **50 eventos ETH** entrando. O detector rejeitou corretamente a sessão como `lease_abstained / held_paper_feed_silent`, sem uma única reserva de saída ou ordem. Isso comprova que uma conexão ativa de outra moeda não é tomada por proteção da posição. Foi uma **falha injetada**, não parada real da Bybit nem monitoramento 24×7. VPS owner, serviços e J1 permaneceram intocados; ver `docs/OPERATIONAL_STATE.md` e `docs/J4_HELD_FEED_SILENCE_GUARD_D429.md`. Próximo gate é watchdog independente do processo e piloto supervisionado sob usuário owner, não ordens reais.

## J6/D430 — watchdog externo de processo PAPER FINITO, em revisão (18/11/2026 UTC)

Um processo pai novo observa apenas um ensaio D428 já autorizado: timeout, crash, saída inválida e relatório D427 owner divergente produzem falha fechada, sem repetir intenção, inventar FILL ou tocar J1/VPS. Não há watchdog OS 24×7, execução real, deploy, ordem ou autenticação Bybit. Código e regressões em `crypto_intelligence_agent/j6_paper_child_watchdog_d430.py`, `scripts/run_j6_paper_child_watchdog_d430.py` e `tests/test_j6_paper_child_watchdog_d430.py`; contrato `docs/J6_FINITE_PAPER_CHILD_WATCHDOG_D430.md`. **Ainda sem gates CI/merge na data deste registro**. Próximo marco: revisar execução/rejeições, CI e então merge sem release. VPS mantém D423 inalterado, nenhuma licença ou sinal liberado. Custo adicional R$0.

## J6/D430 — código integrado, sem publicação na VPS (18/11/2026 UTC)

O observador externo de ensaio PAPER finito D430 foi integrado na `main` SHA `a966ff04a491f4877b90c5e2c52852b1853497dc`, após gates do HEAD `c757dcc5bfc377d9a0fe2462c47f24bd1a26ffcb`: Linux/Python/docs SUCCESS, Windows/offline SUCCESS e Chrome/mobile SUCCESS, sem revisão/thread impeditiva e com merge por SHA exato. O processo pai falha fechado em timeout, crash e divergência do resumo terminal privado D427; mantém as reservas AUTO4 sem retentativa, sem FILL ou ordem real. **Não é watchdog de SO ou 24×7** e não pode detectar sua própria morte; isso e reconciliador UNKNOWN continuam trabalho J6/J4. Nenhuma instalação D430, mudança da coleta J1, acesso externo ou ativação de ordens na VPS. CI após merge é gate distinto e não equivale a release. A decisão D430 está em `docs/DECISIONS.md`; custo extra R$0.

## D432 — integração de código concluída, sem release (18/11/2026 UTC)

O Console J5 pode buscar automaticamente **uma projeção OFFLINE determinística** no GET loopback `/api/integrated-paper-cycle`, quando o produtor owner-only é executado e o serviço de leitura está autorizado. Em falha/ausência posterior, o navegador invalida a visualização anterior. O produtor valida PRE9 e cenários Bybit-shaped D392 LONG/SHORT/UNKNOWN antes da publicação atômica em diretório 0700/arquivo 0600; o leitor utiliza `O_NOFOLLOW` e valida o descritor aberto. PR #729 integrado no SHA `f86ae1c939175ea686dadfd9cc20abb77582d04d`, após CI head `05bdbf591a87115f13259919c14025c66dddabf4` Linux/Python/docs **SUCCESS**, Windows/offline **SUCCESS** e Chrome/mobile **SUCCESS**. **Isto NÃO equivale** a feed Bybit real contínuo, operação prospectiva, lucro, FILL real, stop nativo, 24×7 ou release da VPS. Nenhum serviço de produção foi alterado. Próximo marco de produto: operador PAPER prospectivo com feed Bybit público validado, estratégia causal, registros persistentes, observabilidade J5 e testes de interrupção/restart, sob gates J6. Custo adicional R$0.
## D433 — integrada no código, PAPER prospectivo ainda não implantado (18/11/2026 UTC)

A D391→D394 foi integrada na `main` SHA `74008194a4ab07af70e7de3837bbc9b5a2e50d39` via PR #730, com HEAD revisado `72d1e0bffd423849994a214547a0f9d7f339d7e9`. CI da PR nesse HEAD: Linux/Python/docs **SUCCESS**, Windows/offline **SUCCESS**, Chrome/mobile **SUCCESS**. Em revisão, foi preservado o schema D391-v1 consumido pelo J5 D412, evitando quebra do painel; adicionados testes de regressão de `UNKNOWN` e compatibilidade. O código implementa fills **hipotéticos opt-in**, posteriores a reservas e sujeitos a latência e BBO, sem ordens ou fills reais. Continua faltando operador PAPER prospectivo conectado ao WebSocket Bybit e projeção temporal real no J5; nenhum deploy VPS, 24×7 ou PnL confiável foi homologado. Próximo objetivo em #677 e #676: execução PAPER event-driven isolada, sem reutilizar a demo PRE9 como sinal/estado atual.


## J2 D434 — ponte causal read-only integrada (18/11/2026 UTC)

PR #731 incorporada à main SHA `cd54ea7ed8e720d6214f41f83cefe899c774547b` após revisão do head `76856a663c06722343e0e8db358454cc936a9232` e CI Linux/Python/docs, Windows/offline e Chrome/mobile **SUCCESS**. A fronteira lê 24h+ candles Bybit `kline.60` confirmados do journal offline já existente e entrega `ClosedCandle` de qualidade `bybit_public_ws_confirmed_unverified`, sem acesso J1 owner ou autorização para sinais. Revisão corrigiu risco de duas transações: os candles agora saem **do mesmo snapshot SQLite** auditado (digest/PIT/gaps). Regressão verifica alteração concorrente posterior ao snapshot, escopo e atraso. Sem ingestão prospectiva real nem J2 quantitative live, ordens, testnet, VPS ou 24×7. Próximo marco: fluxo público Bybit WS isolado com candles observados + avaliação de pesquisa J2 causal sem autorização AUTO2 e estado temporal observável; depois gates de risco para PAPER. Custo R$0.


## D447 — hipótese observada ligada à reserva de entrada PAPER (20/11/2026)

A PR #734 draft recebeu o módulo D447: pesquisa causal D435 com candles públicos fechados e ticker posterior D385 → filtro J3/PRE2 de alvo líquido e perda hipotética no stop versus margem → PRE11/RiskGate/AUTO8 → intenção OPEN PENDING durável AUTO2. Inclui deduplicação da mesma hora em restart e regressões LONG/SHORT, stale/future, custos, margem, kill-switch e histórico adulterado. Não são sinais autorizados, posições AUTO4, fills, stops reais ou ordens; o worker D444 permanece apenas monitorando posições PAPER que já existem. Código e docs no GitHub, homologação da suíte do SHA exato ainda a verificar; sem alteração VPS/J1 ou release. Ver `docs/J2_J3_PAPER_ENTRY_D447.md`.


## D448 — ciclo observado de entrada PAPER, posição, parcial e leitura J5 (20/11/2026 UTC)

A ponte D447 agora tem continuação funcional D448: uma OPEN PENDING só recebe FILL **hipotético** sob cotação BBO posterior à intenção, custo/slippage explicitamente assumidos, stop otimista sob margem e liquidez aparente suficiente. O AUTO2 mantém evento único e recibo de margem/alavancagem; AUTO4 materializa uma posição com saída parcial, stop e runner residual sem criar segundo ledger. O manifesto D425 é registrado automaticamente para que D444/D445 acompanhem a posição existente no próximo ciclo e J5/D446 a exiba. Testes incluem LONG/SHORT, stops/parciais, falhas entre os writes, retomada sem duplo FILL e kill-switch sob lock. Demonstração reprodutível: `python -m scripts.demo_j2_j4_observed_paper_cycle_d448` (protocolo FAKE, sem rede). Ainda **não** é operação prospectiva N50, serviço implantado, fill de corretora, backtest financeiro ou 24x7; CI do SHA completo deve ser conferida. Documento `docs/J2_J3_J4_OBSERVED_PAPER_LIFECYCLE_D448.md`. Custo R$0.


## D449/D450 — seleção por coorte de 50 e dois supervisores públicos integrados (20/11/2026)

O ciclo já demonstrado D448 agora recebe um coordenador event-driven D449 para 1–50 contratos simultâneos: candles fechados do journal J2, condição de mesma hora e 24h, BTC-relative, custos J3, risco PRE11/AUTO8, OPEN PENDING AUTO2, simulação de FILL posterior e registro AUTO4/rotas D425, respeitando stops de posições atuais antes das entradas. Rejeita grupo parcial/velho sem paralisar saídas; recupera intenções armadas/posições após restart. Testes Linux D449 no SHA e2f4abc3570bcb803b447fd3e3b351b024045c46: 3.474 OK (incluindo jornada fixture de 50). D450 liga dois WebSockets já existentes em paralelo com ACK/snapshot e callback pós-append; o teste inicial recusou ACK fixture incompleto, corrigido em d72126ade971d6185443b207212527fdc8fc3dac, aguardando CI final. Nenhuma sessão real Bybit, N50 dinâmica comprovada, VPS, serviço, ordens, stop nativo ou backtest OOS homologado. Documento docs/J2_J4_PUBLIC_N50_PAPER_D450.md.


## N50 dinâmico e riscos persistidos D451/D452 (20/11/2026 UTC)

Implementação funcional nova: catálogo paginado e ticker Bybit REST público selecionam 50 perpétuos USDT por volume móvel e BTC contextual; snapshot versionado e owner-only conserva 24h de candles confirmados entre atualizações do mesmo conjunto, rotacionando sem misturar históricos quando o conjunto mudar. AUTO2/AUTO4 alimentam risco PAPER real local: contagem de PENDING, kill-switch, exposições a mark fresco e falha fechada quando falta preço/contabilidade de PnL. Um runner finito coordena seleção/rest + epoch + os dois WS públicos paralelos + posição PAPER e J5. Novos testes de seleção, segurança do epoch, risco do diário e runner de duas sessões injetadas. CI final do novo SHA ainda deve ser comprovada, dados REST/WS de TESTE não equivalem a sessão real, nenhum release VPS, J1 ou ordem. Contrato docs/J2_DYNAMIC_PUBLIC_N50_PAPER_D451_D452.md.


### Captura REST pública real, somente leitura, ambiente VPS (20/11/2026 UTC)

Acesso real de API pública confirmado via gateway VPS, comando Python GET sem escrita/serviço: /v5/market/tickers?category=linear respondeu retCode=0, 946 tickers. /v5/market/instruments-info?category=linear&limit=1000 respondeu retCode=0, 939 linhas, cursor terminal e 831 perpétuos LINEAR/USDT em estado Trading. Entre os maiores 50 por turnover indiscriminado havia 22 com categoria/atributos não aptos ao filtro conservador cripto (classificações de ações/ETF/commodity e similares). Com o filtro de identidade estruturada de D451, 370 contratos elegíveis *provisórios* apresentavam ticker com turnover positivo; BTC estava na seleção top50 dessa coorte. Isso NÃO autentica identidade econômica de todos os contratos, nem é sessão WS ou prova de 24h/negociação. Não foram enviados pedidos de ordem nem tocada J1. O primeiro teste Windows identificou import POSIX fcntl no carregamento; corrigido por import tardio em 4b354e0ac6368326119ea4159ff634ccf094acfc. As CI desse HEAD exigem confirmação; captura real REST é evidência de transporte, não de PAPER 24x7.


## D453/D454 — observação PAPER residente e resultado condicionado de fills (20/11/2026 UTC)

O monitor D453 pode repetir leases públicos para N50 e, quando REST ou a pesquisa principal falham, operar uma sessão ticker independente para **posições PAPER já abertas**, mantendo prioridade de stops/parciais e sem criar novas entradas. Lock exclusivo impede dois monitores no mesmo owner; estado local 0600 informa sessão/degradação e falha terminal sem alegar stop nativo. Novo CLI owner-only com arquivo de política de margem, alavancagem, custos e saídas parciais; nenhum serviço VPS instalado. D394/D448 agora colocam preço BBO **hipotético** no próprio evento FILL AUTO2/AUTO4 sem migrar o SQLite; D454 reconstrói em Decimal o resultado condicional das parciais LONG/SHORT antes de funding e o J5 disponibiliza leitura opcional. Nenhum lucro real, funding liquidado, API privada, stop na exchange, trade ou liberação de múltiplas aberturas foi afirmado. Suítes e navegador do SHA final devem ser confirmados. Docs: docs/J2_J4_RESIDENT_PAPER_OPERATOR_D453.md e docs/J3_J4_DURABLE_HYPOTHETICAL_PNL_D454.md.


## D455 — resultado estimado de parciais PAPER no próprio painel J5 (20/11/2026)

Entrega de produto: o endpoint LOOPBACK existente `/api/owner-paper-positions` opta pela projeção D454 dos mesmos FILLs hipotéticos persistidos AUTO2/AUTO4; a interface J5 exibe valor condicional em USDT, taxas e slippage estimados, e aviso explícito de funding e liquidação não verificados. O browser aceita posições legadas sem relatório e recusa PnL falso ou custo alterado com validação Decimal BigInt. Testes: `tests/test_j5_conditional_paper_pnl_d455.py` e regressões D454, D407, servidor local. Essa melhoria não prova lucro real ou liberação de múltiplas posições, não instala serviço e não altera J1. Contrato: `docs/J5_PAPER_CONDITIONAL_PNL_D455.md`. Validar o SHA integralmente antes de aceitar a entrega.


## D456/D457 — avanço da Entrega 1: operador PAPER residente na VPS (21/11/2026)

Código entregue na branch: status D453 owner-only 0600 com leitor D456/endpoint J5 loopback opt-in e visualização em português; graceful shutdown SIGTERM no CLI residente; preflight D457 offline para usuário não-root, diretórios J2 e PAPER separados 0700 e ambiente `websockets.sync.client`; unidade systemd **candidata desativada** com sandbox de recursos. Evidência VPS WSS pública real: 101 Switching Protocols, ACK ticker BTCUSDT e 13 frames; ACK kline.60 BTCUSDT, 1 frame em formação e 0 closes confirmados na amostra curta. Bloqueio de host comprovado: `runuser: cannot set groups: Operation not permitted`, gateway não acessa checkout de `cia-probe`. Logo, **não** houve execução integrada real do operador, coleta N50 J2+PAPER com closes no host, instalação de systemd ou liberação de ordens. CI no HEAD final continua gate de aceite. Contrato detalhado: `docs/J6_PAPER_VPS_DEPLOYMENT_D456_D457.md`. J1 intocada, R$0 extra.


## D458 — primeira execução PAPER integrada com Bybit pública real na VPS (21/11/2026)

Avanço de produto comprovado, sem nova PR: `systemd-run --uid=cia-probe` resolveu bloqueio de `runuser`; stage isolado D458, preflight D457 PASS, 1 lease D453 completo, 1 lease D450 real com 939 instrumentos / 370 elegíveis / N50=50, dois ACKs WSS e **3.390 cotações aceitas**, depois 2 leases D453 consecutivas completas sem rotacionar journal. Nenhum candle horário confirmado nestas janelas curtas; nenhuma posição PAPER criada e nenhum trade real. Job finito de até 58 min para captura do próximo close iniciado e registrado como `093979aec3ad464b9143c3c95d9d7cc4` (`running` no registro inicial), usando SHA `5591506bb9e208f2af1cfabd4b0dc5f30782814c`. Nenhum serviço permanente instalado. O painel J5 antigo ainda ocupa porta 8765, sem novos endpoints; publicação e atualização dependem do gate de release. Fonte de verdade operacional e critérios de acompanhamento: `docs/OPERATIONAL_STATE.md`. Custo adicional R$0, J1 intocada.


## D459 — regressão real do teste horário, sem fechar J6 (21/11/2026)

O trial D458 `093979aec3ad464b9143c3c95d9d7cc4` finalizou com `degraded_no_held_coverage` e **0 closes 1h**, não foi homologado; nenhum trade real e nenhuma mudança J1. Encontrado erro de orçamento em contingência: principal 3480s encaminhado à fallback de máximo 180s. D459 corrige essa incompatibilidade e adiciona diagnóstico seguro, persistente e privado com status kline/ticker para identificar a próxima falha do fluxo principal. Ainda sem prova da causa original do canal kline. Não reivindicar prontidão VPS ou J6.


## D460 — campo temporal real da Bybit corrigido (21/11/2026)

Prova pública read-only de `kline.1.BTCUSDT` na VPS UID999: ACK válido, `confirm:true`, envelope `data/topic/ts/type`, 11 campos esperados, `timestamp=end+202ms`, `server_ts=end+202ms`, recebimento 207ms após servidor. No pipeline D450 a política antiga `allow_server_bounded_trade_clock=False` rejeitava essa vela válida porque exigia timestamp do último negócio <= end. D460 reutiliza o validador J1 existente com os flags de bounded trade clock + temporal discard, sob limites estritos da fonte (trade<=server, server<=receipt, <=120s após close, clock coerente) e registra contagens/diagnósticos da sessão. Teste regressivo com 50 candles confirmados pós-close no próprio journal offline PAPER (sem inventar prova de close horário live). Continuidade longa D458 anterior já terminou degradada e NÃO é considerada homologada; nova prova horária pública é gate separado. Sem ordens reais, J1 intocada.


## D461 — N50 com histórico real imediato e pesquisa J2 operacional (21/11/2026)

**Entrega concreta na VPS:** sessão pública REST como `cia-probe` executou o N50 completo (50), validou **1.200 candles fechados de 1h** (24 por ativo), gravou um arquivo privado **98.136 bytes, modo 0600**, hash validado `9ea87ed1101352e1ac9f221df0e833a136c04bff957fa8c2697edd7fdda5162d`, e executou o motor J2 D435 sobre todos os 50 ativos (**9 hipóteses históricas de pesquisa, não sinais autorizados**). A execução terminou em **104,8 segundos**, status `historical_n50_research_completed`, job `227e8d049ef44006991e6d93c1bde0e3`, código SHA `87479504883f50e25ad7bcaf7db2b72c02a1c66d`. 5 testes D461 PASS na VPS, client pública com 2s entre GETs. Fonte do arquivo `public_rest_observed_unverified` e **0 candles falsamente etiquetados como WS**, sem alterar journal WS existente, ordens, instalação ou J1. A pesquisa histórica já está abastecida sem aguardar 24h de sessões WebSocket; entradas PAPER continuam sob gate causal último close WS e risco. Documento de entrega: `docs/J2_REAL_N50_REST_RESEARCH_D461.md`. CI do SHA integral da branch continua sujeita à verificação exata.


## D462/D463 — histórico REST + fechamento WS causal e metadados novos para PAPER (21/11/2026)

Implementação integrada na mesma frente J2/J4/J6: D462 lê **24 candles REST históricos + uma vela nova WS confirm:true** para cada membro do N50, mantendo separados os hashes e as qualidades; D435/D449 avaliam coorte única, BTC e estratégias, D447/PRE11/RiskGate/AUTO2/AUTO4 são os únicos admitidos para PAPER. Teste integrado offline injetado da ligação de 50 históricos + 50 closes + D435 **PASS na VPS no SHA `ee0c222a`**; os testes negativos e autoaquecer foram acrescentados depois e exigem CI do SHA atual. D463 já implementa renovação assíncrona sob consulta REST pública de contratos candidatos, após comprovação das regras e antes de uma **nova** cotação, sem travar o ticker de saídas. A nova flag `--auto-capture-rest-warmup` está na CLI owner e unidade systemd candidata desativada. **Ainda não** existe prova online dos 50 fechamentos de 1h com esse código, nem serviço implantado; D461 é a prova real disponível (1.200 candles REST, 9 hipóteses históricas). O resultado quantitativo precisa validação OOS, funding e risco antes de conclusões financeiras. J1 intocada, nenhuma ordem real, R$0 extra.


## D464 — primeiro close horário WS real recebido em 13h BRT (21/11/2026)

Trial finito real na VPS, SHA `1e634fbe` CI verde, usuário `cia-probe` UID999, REST N50 histórico selado e 1 candle `XRPUSDT` `confirm:true` persistido pelo WS em 13:00:00,309 BRT. **Estado preliminar:** 1/50 WS closes no journal após cerca de 1m40s; não chamar N50 completo nem abrir posição PAPER. Job `3fe867f9fac54850ac699ad8fb6a7178` permanecia `running`. Aguardar o desfecho finito para classificar causa com diagnóstico D459; nenhum serviço permanente/ordem real/J1 alterado. O orçamento ticker de longa lease no CLI foi corrigido na branch (não muda o job em execução). Ver `docs/OPERATIONAL_STATE.md`.


## D464–D466 — primeiro fechamento real e correção de interoperação WS/PAPER (21/11/2026)

D464 comprovou a primeira vela `confirm:true` de 1h real no journal isolado, XRPUSDT às 13:00:00,309 BRT, com 1.200 candles REST íntegros e **305.877** cotações Bybit públicas processadas; mas a coorte falhou: **1/50 closes, 0 callbacks de PAPER**, kline `ws_fail_closed_abstain`. Não homologada. D466 corrigiu divergência entre o validador de envelopes mistos (1 close + 1 open admitidos) e o callback D450 (antes exigia 1 linha só), preservando validade de todos os rows e sem gerar candle artificial; 9 testes integrados PASS na VPS UID999. D465 acrescentou categorias de falha só para literais do validador, sem vazar payload. **Novo job público finito D466** `f39fd7e3d2184468802d0e2d76bb695d` iniciou com SHA `26bfdb33d2f34fb683e8f98d9626616598f6cb36` para observar o fechamento das 14h BRT; resultado ainda pendente, não duplicar teste. Browser QA da versão PASS; CI Linux/Windows ainda em andamento ao registrar. Nenhuma ordem real/J1 alterada, sem release persistente, R$0 extra.


## D467 — fail-fast do par WebSocket público J2/J4 (21/11/2026)

Foi implementado encerramento cooperativo simétrico da sessão kline/ticker: falha ou abstenção antecipada de um feed não mantém o outro ativo por todo o orçamento. A sessão conjunta permanece degradada e o operador D453 continua responsável pela contingência PAPER, sem inventar candle, sinal, fill ou proteção de corretora. Teste injetado simula ambos os sentidos, sem rede real. Código na branch da entrega #734, sem implantação na VPS; o trial D466 segue fixado no SHA anterior. Gate: CI Linux/Windows/mobile no HEAD exato e resultado real do job D466. Nenhuma ordem real/J1 alterada.


## D468 — sessão PAPER longa visível no Console J5 (21/11/2026)

Defeito funcional corrigido: D453 gerava prazo de estado superior a 115 minutos em uma lease de 3480 segundos, mas o leitor J5/D456 rejeitava prazos acima de 375 segundos. O operador agora usa TTL ativo de 45 segundos e emite um heartbeat privado a cada 15 segundos durante as operações principal e de contingência; finaliza a thread antes de gravar estado terminal, que permanece legível por até 375 segundos. O heartbeat comprova apenas atividade do processo local, **não** conectividade, stops nativos, trades ou cobertura de posições. Regressão integrada abre uma lease simulada de 3480 segundos e verifica leitura pelo leitor real J5 enquanto ela opera, pulso e estado terminal sem sobrescrita. Sem release VPS, ordens, J1 ou custo extra. CI final do SHA e resultado do job público D466 ainda são gates separados.

## D466/D469 — evidência 50/50 WS real, mas J4/J6 ainda degradado (21/11/2026)

Job VPS `f39fd7e3d2184468802d0e2d76bb695d`, SHA `26bfdb33d2f34fb683e8f98d9626616598f6cb36`: **1.200 candles REST** (50×24) íntegros, **50/50 closes reais no SQLite D451, mesmo candle 13h–14h BRT, 50 callbacks pós-append**. Auditoria read-only owner UID999 confirma hash de coorte comum. Pesquisa causal offline J2 combinou 24 REST + 1 WS em 50 séries: **3 hipóteses (2 LONG, 1 SHORT), 2 comparadas favoravelmente ao BTC**, nenhuma entrada autorizada. Zero PAPER intents/posições, zero ordens financeiras, sem alteração J1/instalação. Isso supera D464 (1/50 closes, 0 callbacks).

**Sem homologação 24x7:** principal D466 `finite_public_paper_research_degraded`, ticker ACK 1 / **51.045 cotações**; D459 do SHA antigo descartou o motivo ao registrar `not_reported`, mesmo com 50/50 kline. D469 guarda estado `lease_abstained`, motivo allowlisted, contadores de reconexão e pesquisa PAPER de coorte para próxima execução, sem inventar falha específica D466. D467 fail-fast e D468 heartbeat estão na mesma branch PR draft #734. Prioridade de produto J5: exibir prova histórica REST/WS separada de **feed ativo e proteção PAPER**, sem afirmar lucro/stop na venue. CI do novo HEAD deve ser verificada; gate de release e provas simultâneas de ticker/WS pendentes. Detalhes e limites em `docs/OPERATIONAL_STATE.md`.

## D470 — Console J5 apresenta última sessão pública PAPER com dados verificáveis (21/11/2026)

Implementada leitura local de último resultado D459/D469 com validação 0600/0700 e exposição opt-in 127.0.0.1:8765. Painel em português mostra contadores REST/WS/PAPER, situação kline/ticker, possíveis categorias seguras e pesquisa de coorte quando disponível; indicadores antigos são identificados como históricos, jamais feed atual. D466 legado mantém ticker como "causa não registrada", não falseia sucesso e não calcula PnL. Regressões server/POSIX/Node/UI criadas. Código na entrega integrada #734, ainda sem publicação VPS; aceitar só com CI final verde e release gate separado. Próximo marco funcional: primeira entrada PAPER prospectiva sob RiskGate e saídas parciais acompanhadas no J5, não repetir prova 50/50.


## D471 — reconexão de transporte no par público PAPER (21/11/2026)

A D450 anteriormente exigia `max_sessions=1` embora os supervisores J2 e D386 já suportassem reconexão limitada após `OSError/RuntimeError` do transporte. A CLI D453 agora permite `--public-ws-sessions 1..3`, padrão 3, simétrico para kline e ticker, mantendo o mesmo orçamento total da lease e os mesmos diários privados. Somente queda transportável é recuperada; ACK inválido, clocks impossíveis e dados corrompidos continuam falhando fechado. D467 interrompe o par apenas quando um supervisor termina degradado após esgotar as próprias tentativas; nenhuma vela ou preço é inventado. A regressão integrada simula 50 callbacks WS e desconexão de ticker seguida de novo ACK/BBO causal, com PAPER no diário e zero ordens reais. Essa alteração não diagnostica retroativamente a falha D466 nem prova funcionamento contínuo na VPS; ainda exige teste real pós-CI, sem release/J1/custos adicionais.

## D473 — serviço PAPER com ressincronização segura e Factory preparada (22/11/2026)

D472 provou 50/50 velas WS e 253.263 cotações ticker reais, mas nenhuma posição. O diagnóstico genérico `invalid_market_data` escondia se a falha era do parser ou do motor PAPER. A D473 classifica falhas de callback separadamente e tenta ressincronização **somente de gaps de estado de mercado conhecidos**, sempre invalidando o book e exigindo novo ACK/snapshot; payload falso/numérico inválido permanece bloqueado. Regressão integrada adicional e CI no novo HEAD são obrigatórias antes de repetir prova VPS. A estrutura Factory **agora existe** via Droid `paper-delivery` e missão `paper-end-to-end` para uma entrega funcional completa, sem Factory CLI autenticada/execução afirmada e sem custos. Não reiniciar J1. Próximo resultado exigido: OPEN PAPER + posição AUTO4 + saída parcial ou stop e leitura J5, ou motivo concreto de abstenção.


## D475 — 22/11: pesquisa válida, mas sem oportunidade nesta coorte

O D474 recebeu **50/50 velas e 338.140 callbacks de ticker**, concluiu uma pesquisa da coorte integral, e obteve **zero candidatos de entrada que passaram pelo filtro relativo ao BTC**. Por isso, não registrou nenhuma posição PAPER. Essa ausência de sinal não é falha de coleta nem razão para reduzir os filtros ou fabricar trades. A sessão terminou degradada, ticker `lease_abstained` com motivo antigo `none_or_unknown`; D475 corrige a perda da classificação segura `paper_cycle_callback_failed` do supervisor para o diagnóstico 0600 e leitor J5. O defeito exato de D474 permanece indeterminado até uma nova ocorrência com logging seguro. Prioridade do produto: observar múltiplas coortes, preservar condições de risco, registrar entradas válidas, saídas e UI. Factory configurada, sem runtime autenticado.


## D477 — saída parcial PAPER efetivamente preenchida no simulador (22/11/2026)

O motor LONG e SHORT foi exercitado em VPS não-root com protocolo offline injetado e journals descartáveis: ACK/25 candles confirmados, J2 hipótese, risco J3, OPEN PENDING AUTO2, FILL hipotético de entrada, posição persistida AUTO4, disparo de alvo REDUCE_ONLY, **fill hipotético da saída parcial a partir de um segundo BBO posterior** e cálculo condicional de resultado antes do funding, com leitura pela interface J5 e sem duplicar fills. Regressão do executável D448 passou nos dois lados. Isso é prova de fluxo **simulado**, não resultado de ticker público, não fill de corretora, não lucro validado. O ensaio D476 em múltiplas coortes permanece como próximo teste de mercado, sem modificar J1 ou enviar ordens.


## D476 — pesquisa pública de cinco coortes INICIADA em 22/11/2026

Após CI Linux/Windows/mobile verde no SHA fixado `ed2914aeef5430f496cba8513ae545f467595ad4`, foi iniciada a unidade transitória `cia-d476-paper-20261122T211706Z.service` na VPS sob UID 999, com owner preflight PASS, processo `MainPID=3271771` ativo às 21:17 UTC e `D476_CYCLE_STARTED=1 LEASE=2656`. No máximo cinco tentativas de coortes horárias; mesmo SQLite entre ciclos, sem ordens reais/serviço permanente/alteração J1. Isso é apenas início confirmado, não resultado de cinco ciclos, posição real ou lucratividade. A implantação é de pesquisa isolada, não release. A branch pode evoluir com D477 sem alterar o SHA pinado desta execução.
