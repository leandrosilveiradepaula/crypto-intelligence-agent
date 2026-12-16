# J1 — Incidente N50 / REST e rollback verificado em 16/12/2026

**Objetivo:** recuperar o WebSocket N50 com provas causais, sem inventar candles, repetir backtests, operar live ou alterar PAPER. Estado de partida `main 93756423ce3d5b716470c6fbb1e118db15e2f433`. Este documento registra o diagnóstico e o resultado **não resolvido**; não é aceite de coleta.

## Evidências
- O serviço REST M1 `cia-j1-rest-hourly.service` é um **canário de dois ativos** (`--max-assets 2`, diretório isolado `j1-rest-m3-20261109/canary`), não o feed principal do PAPER. Em 16/12 01:02:03 UTC falhou com `catchup_exceeds_48h_owner_review`, 0 GET/candle, exit65. O limite de 48h é intencional em `crypto_intelligence_agent/j1_rest_incremental_owner.py`; não bypass.
- O WebSocket N50 dedicado falhou em 10/12 08:59:31 UTC com `ws_owner_window_epoch_unavailable`; no horário anterior registrara 50/50 (um único fechamento não é cobertura contínua). A rotação registrou `n50_ws_rotation_already_attempted_no_get`; o código `scripts/rotate_j1_n50_ws_epoch_once.py` preserva a claim por época. O mecanismo `OnFailure` desativou WS e rotação, retornando ao fallback REST. Não apagar claim ou habilitar timer WS com época vencida.
- O motor PAPER D663 e painel D667 estavam ativos. Logs do motor registram warmups locais D644 para 50 ativos em algumas sessões, misturados a `held_only_fallbacks`; API e witness não certificam 24h contínuas. Simulação PAPER, histórico J1 e trading real são escopos distintos. Nenhuma ordem real foi registrada.

## Teste reversível e rollback de configuração

1. Com base no status repetidamente falho, executou-se `/usr/bin/systemctl disable --now cia-j1-rest-hourly.timer` (exit0, `command_sha256=d1baf516ae2b6a0cd3b9383ad9bf6af2e5dbffc1b68f7a73d6e8e49802d9b31c`). Readback confirmou timer inactive/disabled, PAPER e painel ativos.
2. **Revisão adicional encontrou uma dependência crítica:** o recuperador original `scripts/recover_j1_n50_after_e02_d594_once.py` exige o timer REST de fallback N2 `active/enabled` em `initial_units` antes do cutover; a rotina temporariamente o desabilita durante a captura e o restaura depois. Mantê-lo desligado impediria o procedimento protegido.
3. Executou-se imediatamente `/usr/bin/systemctl enable --now cia-j1-rest-hourly.timer` (exit0, `command_sha256=519da9c6d8482e2b1010fc6f8399ad4f8c5a32b588927ab6843700558d9b2629`). Conferência final: timer REST active/enabled com próxima janela HH:02; REST service failed/65 mantido como histórico, WS/rotate inactive/disabled, PAPER e painel active/running. Testemunha owner D323 final `status=n2_failback_observed`, `n2_quiesced=false`, `ws_closed_24h_local_verified=false`, rede e ordens 0. **Nenhuma mudança permanente de timers ficou; a recuperação N50 ainda está pendente.**

## Como desbloquear a recuperação genuína

Os controles existentes suportam revisão de claims imutáveis (`_reviewed_prior_claim`, `_reviewed_previous_recovery`) com SHA exato, prova terminal e progresso do provedor. Os scripts históricos `recover_j1_n50_e02_once.py` e `recover_j1_n50_after_e02_d594_once.py` fixam datas/provas de 02–03/12; não apontar esses pins para ocorrência de 10/12 nem reaproveitar uma claim. O próximo passo técnico é (a) inspeção owner **somente leitura** da época ativa e das claims no terminal real da VPS; (b) comparação com logs da rotação e progresso de provedor; (c) pacote único revisado com anti-retry, root/TTY, janela causal e rollback; (d) comprovar nova hora real 50/50 e continuidade posterior. É proibido declarar a coleta sadia pela UI PAPER ou por CI verde.

**Bloqueio de acesso confirmado:** a ferramenta de administração lê `systemctl`/journald mas não lê artefatos owner-only de `/home/cia-probe/agent/j1-n50-ws-epochs` (`PermissionError`); `runuser -u cia-probe` retorna `cannot set groups`. Não usar outro transporte para contornar o broker. Uma leitura local owner via terminal root/TTY é intervenção externa necessária; não requer alterar serviços.

Sem alteração de dados, perfil, estratégia, ordens, backups ou timers em estado final. Retenções D666/D669 seguem preservadas. Custo adicional R$0. Incidente acompanhado em #788 e #796.