# Operação PAPER — recuperação, acesso privado e continuidade

## Escopo e estado aceito

D650 motor e D651 painel publicados e ativos; D652 gerador de alertas integrado, sem serviço adicional. Este guia não autoriza nova publicação, ativação de negociação real, alteração de parâmetros ou abertura de portas. A interface atual e a documentação histórica permanecem a fonte dos contratos; este guia consolida o procedimento de operação e recuperação. Consultar primeiro a seção mais recente de OPERATIONAL_STATE.md e #796, pois contagens e pins podem mudar.

## Uso diário

| Necessidade | Procedimento |
|---|---|
| Resultado e operações | Abrir Operação; Histórico contém filtros, paginação e detalhes; Financeiro distingue bruto, custos, pré-funding e líquido condicional. Não inventar banca. |
| Nova entrada ou saída | Motor PAPER automático. Não transformar ausência de entrada em falha sem examinar Decisões, coorte causal e filtros. |
| Suspender novas entradas | Controle existente, confirmação explícita e revisão atual. A pausa não encerra posições existentes nem suspende proteção/saídas. Não testar no diário produtivo sem necessidade operacional. |
| Atualizar configuração | Usar Estratégia e conferir persistência; preservar os parâmetros congelados das posições já abertas. |
| Verificar funding | Cobertura das encerradas deve ser explícita. Lacuna não é zero. Dados públicos e valores condicionais não são settlement da corretora. |
| Verificar alertas | D652 lê o diário e a última lease pelo loopback. A execução pontual foi demonstrada; entrega externa é gate separado. |

## Desktop e celular sem exposição pública

O painel fica no loopback da VPS, porta 8766. O túnel SSH existente no desktop já comprovou acesso real. Para o celular, usar cliente SSH com encaminhamento local, com o mesmo destino e autenticação já autorizados: escutar apenas 127.0.0.1:8766 no dispositivo, encaminhar para 127.0.0.1:8766 na VPS, manter túnel conectado e abrir http://127.0.0.1:8766 no navegador do próprio celular. Em cliente com opção equivalente a OpenSSH, a sintaxe genérica é ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8766:127.0.0.1:8766 USUARIO@HOST_JA_AUTORIZADO. Não inserir segredos no chat/repositório, desabilitar validação de host, compartilhar credenciais, vincular a 0.0.0.0 ou abrir firewall. Se o cliente não suportar encaminhamento em segundo plano, escolher uma solução autenticada somente sob autorização apropriada. Não confundir OpenVPN agregado ativo com uma instância operacional. Aceite no celular real: abrir Operação, Histórico e Financeiro, conferir os valores e controles visíveis, sem POST de teste. O teste de layout automatizado não substitui esse aceite.

## Incidentes e reconciliação

1. Conferir as projeções /api/paper-operator, /api/paper-decision-funnel, /api/paper-session?limit=10, /api/paper-trades e /api/paper-finance no canal local já autorizado. Respeitar os argumentos da rota; usar referência hipotética somente quando necessária à leitura do relatório financeiro, sem salvar perfil.
2. Separar heartbeat recente, último terminal e ciclo causal completo. Uma lease abstida não prova erro financeiro nem nova entrada. O último terminal sozinho não cobre todas as falhas intermediárias.
3. Se funding ficar pendente, conferir capacidade, timer, status terminal e gate_reason do supervisor. Nunca substituir a taxa desconhecida por zero, apagar claims, alterar guard ou forçar uma consulta.
4. A unidade de administração de um job de leitura pode bloquear a coleta por competing_service. Usar leituras curtas e pontuais, fora das janelas de coleta. Se a observação própria causar disputa, encerrar exclusivamente esse job, preservar log e confirmar ausência da unidade concorrente. Não reiniciar motor/supervisor.
5. Nunca repetir instaladores por conveniência. Conferir receipts, versão realmente executada, perfil, prefixo funding e locks antes de qualquer intervenção. Gate administrativo permanece obrigatório.

## Backup e recuperação

O ponto de recuperação privado criado em 09/12 contém os dois bancos SQLite PAPER, planos de entrada, evidências de funding, estados base/rolling, cópia de evidência da autorização e strategy.json. O manifest fixa os hashes dos arquivos, pins e contagens. O diretório é 0700, arquivos 0600, sem links, sem sobrescrever snapshots anteriores. Não publicar localização privada, dados de posição, manifest completo ou arquivos no GitHub. O backup local não protege contra perda do servidor e não há retenção/backup automático ou cópia externa comprovados.

Procedimento de recuperação **isolada**, reproduzindo o job de homologação:
- Selecionar snapshot pelo digest auditado, verificar manifest e inventário de arquivos exato; rejeitar paths fora da lista permitida, links, ownership/modos inadequados, hashes e tamanhos divergentes. Não confiar apenas no nome do diretório.
- Copiar arquivos verificados para diretório novo, privado e descartável; usar leitores da versão pinada. Não abrir o diário operacional para escrita e não executar unidade do motor apontada à cópia.
- Verificar integrity_check dos dois SQLite. Ler o perfil com read_owner_paper_policy, o estado com decode_activation/base_states/read_states, reconstruir a cadeia com plan_chain. A cópia de activation-evidence é evidência para validação, jamais uma autorização para instalar o marker no servidor.
- Reconstruir o financeiro com read_portfolio, include_trade_dashboard=True, plano primário e suplementares da cadeia copiada, usando a mesma banca de referência hipotética para ambos os relatórios. Conferir equivalência e cobertura explícita de funding. Comparar intent_inventory e read_entry_control.
- Na cópia somente, testar duas transições de controle com revisão CAS, rejeitar sequência antiga e retornar ao estado lógico inicial; confirmar que inventário, relatório financeiro, perfil e funding não mudaram. Verificar novamente hashes originais. Descartar apenas a cópia criada para este ensaio.
- Uma restauração produtiva exige gate humano próprio, parada coordenada dos escritores, pré-backup do estado atual, verificação de ausência de rollback de claims/contadores e posições mais recentes, reconciliação de proteção e rollback revisado. Não copiar a autorização antiga ou reduzir contadores de funding para reativar o sistema. Não executar restore automaticamente.

### Evidências

Job b1e5556627674956b59f421876093a43 exit0: backup persistente, 414 arquivos catalogados, 2.587.919 bytes incluindo manifest, 262 posições encerradas, 280 intenções, 13 planos, funding 261/262; SHA256 manifest 073bcb21d68d3901fad80c83ab68fdbc1806ae35e46e9e52c8b4eae4ee0eab61. Job dab07d76bd2546febc3d5810b8c0c5e9: o CAS antigo foi recusado como esperado, mas o harness capturava ValueError em vez de DataValidationError; teste corrigido sem alterar o produto. Job 22e1ef0f437d46018e851f15b992169f exit0: reabertura independente do backup, todos os 414 hashes verificados, dois integrity_check, perfil/estado funding/cadeia/financeiro iguais, 262 posições/280 intenções, pausa-retomada isolada e CAS antigo recusado, bytes do backup intactos. Nenhuma alteração na pausa real, ordem, GET de mercado ou restore produtivo.

## Fechamento funcional

Concluídos: publicação, duas preparações D650 de 50 ativos com zero REST de aquecimento, ciclo causal completo com 50 callbacks/appends e uma nova posição PAPER, gestão e encerramento dessa posição, reconciliação financeira incremental automática, interface desktop, geração D652, backup local e recuperação independente incluindo controles. Evidência #796 comentário7570516219 (10/12 UTC, 09/12 BRT), readbacks 2e53bcdb5b9c7149c7453eda008647a13d7fdf8cea963f3bbe7adcbd27b91717 e 59ab3a5a43f3aea729fc370069cd95cf3ac5249b519493ed4f68feada46fc14b, job c9e783eedab04219ab54e97f6f20661b exit0. A cobertura de funding pode ter lacunas transitórias até o próximo ciclo; a nova posição encerrou depois do tick bem-sucedido, não representa falha permanente. Não confundir ciclo completo com feed contínuo sem lacunas, nem zero REST de aquecimento com zero GET total.

Aguardam evidência externa: entrega privada dos alertas (teste agendado anteriormente, consulta de status indisponível/404; não duplicar) e uso autenticado no dispositivo móvel pelo PO. Confirmar a reconciliação incremental subsequente sem exigir ausência de toda lacuna transitória. Não acrescentar outra versão, estratégia ou job residente apenas para aguardar esses eventos. Nenhum critério de lucro ou testnet deve ser confundido com aceite funcional PAPER. Custo adicional zero e nenhuma ordem real.
