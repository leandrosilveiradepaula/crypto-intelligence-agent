# D636 — seleção única de D634 e D635

D634 e D635 já integradas, D633 permanece operacional. D636 é o instalador local que coordena os dois componentes. Preserva o lote original (219 posições,75 GETs, digest 0742faa9b6a1be498c799e8b8eb6883d8b7e204c0683aaa0085e635df6fa0388) e o complemento imutável de23 posições/17 solicitações iniciais. Nenhum reset, atualização de perfil ou mudança de estratégia.

- D633 predecessor exato, recibo/backup/configs verificados. Reutilizar apenas as primitivas D627 instaladas e verificadas por SHA256. Gate root/TTY explícito, árvore completa e blob conferidos.
- Ensaio owner confirma primary completo, ambos os planos e o diário, rotas compatíveis e perfil preservado. Inicializar somente estado suplementar privado, exclusivo, antes da autorização root, sob as travas existentes D539/perfil. Em nova tentativa aceitar exclusivamente estado inicial idêntico e ainda não autorizado, sem regravar. A seleção de código e autorização v2 ocorrem juntas.
- Preservar argv, timers, painel, histórico anual, perfil e journals. Trocar guard/manifest, marker v2 e drop-in do motor; rollback apenas antes da fronteira do motor e por identidade exata. Estado suplementar inicial não autorizado pode permanecer após rollback. Depois da fronteira não reverter automaticamente. Não reiniciar motor.
- Após seleção, verificar o novo runtime antes de qualquer aquisição pelo supervisor existente; guard J1 permanece coordenado. Confirmação posterior aceita progresso real do complemento, nunca reinicializa estado aprovado ausente.
- Aceite de operação: observar coorte PAPER completa, tempo de transição, funding complementar concluído e leitura condicional combinada. N50 independente 14:00 UTC teve 50/50; primeira lease PAPER D633 perdeu o fechamento devido a provider rate limit durante REST warmup; novo warmup de1200 candles completou depois. Não declarar problema de feed ou limite da Bybit resolvido pela otimização de recovery.

Publicação depende de CI/revisão, ensaio owner e aprovação local explícita do complemento. Nenhum GET novo por este instalador, nenhuma ordem real ou custo.
