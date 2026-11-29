# D555 — leitura anual sem alocar o limite máximo de memória

Evidência real na VPS (29/11/2026): relatório anual 1h de 17.638.818 bytes,
SHA256 1ccb050707cf76c680cdf94ca747dcef5f61c5c8224990ad3b695e84f8c0942d,
falhou em `stream.read(MAX_REPORT_BYTES + 1)` sob RLIMIT_AS 144 MiB
(job 25801edf81ce4738a601d609a5b54384). Repetição focal, somente leitura
owner, usando fstat validado e read(st_size+1), PASS job
8ebfd360fbc64db481ef44a0db973ed5: 240 cenários, 7 positivos, 208 negativos,
25 mistos/zero; pico RSS 83.836 KiB. Sem replay ou download de mercado.
O fix preserva limite 128 MiB, owner-only, identidade antes/depois e
detecção de crescimento. D549 usa a mesma correção de alocação. Handler
retorna 503 se memória insuficiente, sem resultado fictício. Não elevar
MemoryMax do painel. Comparação 1h/5m real ainda não comprovada.

PO autorizou acesso administrativo permanente restrito ao Crypto. Executor
administrativo já existente vps_start_job comprovado UID0; não alterar
permissões do host ou do agente financeiro. D551/D553 instalado com
cd30de2e1727f743e82712c72e4116c2ec396e66 (job b9caa6e79d8e4be2a4287f882fd47f6d
exit0), runner/unidade intactos, permit D551 emitido com digest
fef140c374a72686668323a40168c28dfa1d6f654fdeba14a99863d41daf0954, até
2027-11-25T00:01:09.869Z, plano original preservado. Automação atualizada
para o SHA instalado; não antecipar pausa. PAPER ainda D515; gate J1
não satisfeito. D554 instalador pinado D553 deve ser revisto após fix,
sem cutover enquanto J1 e preflight reais não passarem. Registros
#4 comment 7257028278 e #783 comment 7257029407. Sem novas ordens,
credenciais, perfil, sizing/stops/50x, custo ou mudanças em outros apps.
