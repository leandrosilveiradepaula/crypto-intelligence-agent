# D565 — laboratório de entradas e saídas configuráveis

## Motivação e limites

Em leitura real do recibo D509 (01/12, cerca de 13:20 UTC), o motor reportou 50 fechamentos WS, 1200 velas REST, coorte completa, nenhuma pesquisa de coorte registrada e nenhuma posição aberta. Uma posição encerrada já constava do histórico. Zero candidatos sem avaliação concluída não prova falta de oportunidades. A causa específica ainda não foi observada. A aquisição D564 e a automação pós-coleta D560 permanecem independentes; não reiniciar serviços nem interferir com quotas.

## Entregas candidatas

- D449: eventos de presença para espera, horas misturadas, coorte vencida, junção REST/WS, histórico WS, indicadores e última barra; contagens técnicas e rejeições relativas somente após avaliação completa. Preservar gates e decisões. D453/D509 e leitor D470 reconhecem somente chaves permitidas; recibos anteriores continuam legíveis, ausências não são zero.
- D513/D520/D522: formulário adiciona até 24 combinações locais (EMA, SMA, Pivot, Bollinger, RSI gatilho ou veto e FR contra BTC); dois controles existentes. Remoção/duplicidade e validação no servidor. Lista em memória da página. A bateria não salva perfil nem envia ordens. Escolha 1h ou 5m, horizonte até 12h, stop único ou grade 2–8 valores. O motor horário usa arquivos disponíveis, suplemento D516 opcional, jamais exige/lê D518; o de 5m conserva requisito de suplemento e correspondência de resolução. Ambos mantêm custo assumido, duas ordenações intrabar e cobertura, sem funding, liquidação ou validação fora da amostra. Não comparar amostras diferentes como pareadas, não equiparar ao anual D547/D549. Nenhuma escolha/ativação automática.
- PRE1/D487: cada uma das duas parciais sobre posição inicial ou saldo restante, piso residual sobre inicial e conservação exata. Exemplo 60% inicial + 50% restante = 60% + 20%, residual 20%; mínimo 21% rejeitado. Prévia em porcentagem antes de lote/custos, salvar explícito apenas para próximo PAPER. Sem trailing automático, que permanece pendente; presets de saídas anuais continuam pesquisa.
- J5: atalhos de navegação e distinção entre não avaliado e zero hipóteses. QA funcional com browser local, fixtures claramente sintéticas, sem rede, sem POST de perfil, três larguras, imagens/JSON de evidência.

## Acesso móvel privado

O painel owner permanece em 127.0.0.1:8766 na VPS. Se o PO já dispõe de SSH autorizado em um cliente com encaminhamento local de portas (inclusive celular), pode encaminhar a porta local 8766 para 127.0.0.1:8766 na VPS e abrir http://127.0.0.1:8766 no dispositivo. Não compartilhar chaves, senha ou token no chat; não abrir porta do painel no firewall. Esse procedimento é uma opção com acesso preexistente, não comprovação de conectividade móvel nem publicação. Acesso externo integrado exige desenho de autenticação, TLS, expiração, revogação, CSRF, verificação de identidade e autorização específica. Não instalar proxy/túnel ou ampliar acesso nesta entrega.

## Aceite

CI Linux/Windows e navegador reais no commit exato, revisão e integração segura. Implantação PAPER/painel é outro gate: comprovar identidade dos serviços, nenhuma alteração do perfil ou reservas, execução sem ordens, recibo de diagnóstico real posterior; não instalar durante coleta nem reiniciar J1. Dados históricos, alavancagem, sizing D527 e engine anual D555 preservados. Trailing automático, validação financeira, causa específica das abstenções e acesso externo autenticado não estão resolvidos por D565. Custo adicional zero. Issue #796.
