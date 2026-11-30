# D557 — recuperação e disponibilização em um job administrativo

Em 30/11/2026, as duas automações externas foram encontradas desativadas
(requires_user_action sem causa discriminada) e a campanha histórica não
foi retomada. Última cobertura reconciliada 2.646.760/5.245.798 trade-5m
(50,45%); faltam 2.599.038. Pausa do último 10006 terminou às
01:00:08 UTC, sem prova de normalização do provedor. D555 está instalado,
permit original intacto. D554/D556 integrado c21a5d2c1b79c6ca93bd0f82553a5ae924174ad2,
árvore 2d96eec8b6e0b2474552fbc03ff3e3b45438d51c igual ao head revisado,
CI 46271770637/46271770703 SUCCESS, revisão 6103251352.

## Operação única, sem coletor novo

O PO autorizou instalações administrativas restritas ao Crypto (#4,
7257028278). O job administrativo já existente admite duração de até
4h. D557 apenas coordena os componentes existentes: D556, D384, D554 e
serviço de campanha D547. Não instala scheduler permanente, cron ou
serviço novo; não amplia acesso. Não executa ordens reais, produção,
alteração de perfil/50x/stops/sizing, 730d, reservas ou outros aplicativos.
O job não precisa da automação externa de execução.

A operação deve ser iniciada apenas após integração/revisão/CI de D557,
com SHA/blob conferido, root controlado e parâmetros explícitos:
`--confirm-reviewed-j1-paper-history HOST TARGET_EPOCH_SECONDS LAST_STOP_EPOCH_SECONDS CLAIM_SHA256`.
TARGET pertence à janela HH:01:05–01:25 UTC, até 1h à frente;
LAST_STOP é o terminal confirmado da última campanha de 10006, não um
relógio artificial. Exige pausa mínima de 24h e revisão da ausência de
restrição conhecida ainda vigente. A autorização é uma única tentativa
de recuperação, não um retry automático da Bybit.

1. Verifica código instalado D555, runner/unidade, cobertura e terminal
   originais, permit, claim e estados quiescentes da J1. Preflight PAPER
   é independente; falha local não impede a nova coorte.
2. Adquire o lock existente do histórico. Espera a janela real, para
   temporariamente apenas o timer REST não-persistente (mantém enabled),
   revalida estados e usa D556 como owner. Preserva claim original e
   nova claim exclusiva; qualquer falha interrompe a tentativa, restaura
   fallback, sem novo GET. D384 só após nova coorte completa e relógio
   seguro, com fallback previamente restaurado; D384 possui rollback.
3. Aguarda somente o primeiro fechamento real de 50/50 da nova época,
   com digest, zero faltantes, timers saudáveis e serviço bem-sucedido.
   Não altera o código J1 existente nem reusa época vencida. Sem prova
   do fechamento, termina sem PAPER ou campanha.
4. Reusa D554 PAPER-only e seus checks/rollback. Não considera aprovação
   o sucesso de CI. Com fechamento confirmado e gates históricos ainda
   válidos, uma falha local PAPER não impede iniciar uma campanha
   histórica independente. Libera lock antes do start normal do serviço.
   Não espera nem repete o resultado dessa campanha. Se o provedor
   falhar durante a recuperação, não inicia a aquisição em seguida.

Recibos distintos: D557_SCHEDULED_RECOVERY_UTC, D557_NEW_EPOCH,
D557_J1_TIMERS, D557_J1_REAL_CLOSE, D557_PAPER_EXIT,
D557_HISTORY_START_REQUEST. Aceite final requer recibo real do job,
prova D554 do painel e confirmação de timestamps/estado da campanha.
O start aceito não é prova de coleta concluída. Se o job for interrompido
externamente, reconferir fallback/locks e claim antes de qualquer ação;
não repetir às cegas. Não presumir continuidade após desativação de
automação. Testes offline mockam comandos, relógio e estados; CI não
equivale ao sucesso da recuperação real.
