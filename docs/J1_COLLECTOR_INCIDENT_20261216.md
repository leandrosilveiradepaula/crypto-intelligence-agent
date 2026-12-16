# J1 — Incidente dos coletores N50 / REST e contenção de 16/12/2026

**Escopo:** restaurar coleta confiável sem fabricar horas, reprocessar backtests D666/D669, reconfigurar PAPER ou habilitar negociação real. Fonte de verdade: logs e status da VPS, controles versionados; versão observada de `main`: `93756423ce3d5b716470c6fbb1e118db15e2f433`.

## Fatos reproduzidos (horários UTC)

1. `cia-j1-rest-hourly.service`: último fail 16/12 01:02:03, status 65, `catchup_exceeds_48h_owner_review`; o programa recebe `--max-assets 2`, diretório isolado `j1-rest-m3-20261109/canary`. Tentativas de 15/12 e 16/12 não fizeram GET, nem inseriram candles. O limite de 48h é explícito em `crypto_intelligence_agent/j1_rest_incremental_owner.py` e protege o cursor/causalidade. Não desativar esse limite nem tratar o canário como feed N50.
2. `cia-j1-n50-ws.service`: última tentativa registrada em 10/12 08:59:31 retornou 65, `ws_owner_window_epoch_unavailable`. Antes disso, 08:01:45 fechou 50/50 em um único horário, ainda sem certificado de continuidade. `cia-j1-n50-ws-rotate.service` registrou `n50_ws_rotation_already_attempted_no_get` em horário de rotação; há claims irrepetíveis e controle de retomada revisada. O `OnFailure` do WS desabilita os timers WS/rotação, deixando o fallback N2 sob supervisão. A causa-raiz da época inválida não foi afirmada a partir desse único status.
3. Em 16/12, `cia-paper-research-d498.service` e `cia-paper-config-d498.service` estavam ativos. JSON recentes do motor PAPER: warmups `d644_local_warmup_complete` com 50 fontes locais, alguns `held_only_fallbacks`; não equivale a persistência integral N50 nem operação real. A própria API declarava ausência de prova de cobertura ininterrupta. PAPER pode continuar simulando sob suas regras, separadamente do coletor J1 legado.
4. `cia_j1_ws_d323_owner_audit` antes da mudança reportou `n2_failback_observed`, `verified_closed_hours=0`, sem rede ou ordens. Após a contenção: `n2_quiesced=true`, `ws_systemd_isolation_or_service_not_ready`, `ws_closed_24h_local_verified=false`. Essa mudança de status NÃO é recuperação de dados.

## Contenção já executada e conferida

O timer legado M1 estava `active/enabled`, tinha `WantedBy=timers.target` e nenhuma unidade dependente obrigatória; o serviço é oneshot de pesquisa com `--max-assets 2`, chamado hourly às HH:02. Executado uma única vez:

```text
/usr/bin/systemctl disable --now cia-j1-rest-hourly.timer
exit_code=0
Removed /etc/systemd/system/timers.target.wants/cia-j1-rest-hourly.timer
```

Comando SHA256 auditado `d1baf516ae2b6a0cd3b9383ad9bf6af2e5dbffc1b68f7a73d6e8e49802d9b31c`. Readback separado: `cia-j1-rest-hourly.timer inactive/disabled`, `NextElapseUSecRealtime` vazio; o serviço mantém seu registro antigo `failed/65`. PAPER/painel continuam `active/running`. Nenhum `reset-failed`, exclusão, edição de arquivo, GET/ordem real ou mudança de política. **Isto só elimina execuções infrutíferas do canário; não conserta o WS.** Não reabilitar o canário sem resolver sua lacuna de forma auditável.

## Recuperação WS ainda sujeita a prova

O código `scripts/rotate_j1_n50_ws_epoch_once.py` usa uma claim imutável por época; `_reviewed_prior_claim` e `_reviewed_previous_recovery` exigem hashes e resultados terminais reais, além de progresso posterior do provedor. Os programas `scripts/recover_j1_n50_e02_once.py` e `scripts/recover_j1_n50_after_e02_d594_once.py` pinam eventos de 02–03/12 e não podem ser reaproveitados para uma ocorrência de 10/12. Necessário: (a) diagnosticar com acesso local owner o ponteiro atual, a claim e a causa terminal da rotação; (b) comprovar relógio/provedor e que nenhum outro coletor compete; (c) propor um único sucessor revisado com gate root/TTY, anti-retry, rollback e intervalos causais; (d) certificar novo fechamento 50/50 e janela sustentada. Não limpar claims, avançar relógio, inventar candles, fazer replay D666/D669 ou alterar timers WS antes desse gate.

O conector não possui acesso owner privado aos artefatos do ponteiro: `/usr/bin/python3` retorna `PermissionError` para a pasta protegida e `runuser -u cia-probe` retorna `cannot set groups`. Não tentar outro transporte para contornar. Próximo desbloqueio necessário é leitura owner no próprio terminal TTY da VPS, sem modificações, e compartilhamento apenas de status/SHAs não sensíveis para preparar o pacote pinado. Nenhuma continuidade assíncrona foi iniciada.

## Invariantes

Nenhum contrato PAPER, perfil (50x/1 USDT e saídas existentes), posição, endpoint de ordem ou acesso externo alterado. Motor e painel ativos; Telegram adiado. Históricos D666/D669 completos e importados continuam preservados. As verificações de integridade do backup local são separadas de garantia de recuperação fora da VPS. Custo adicional R$0, ordens reais 0. Issues #788 e #796.
