# D608 — recuperação do warmup PAPER após limite REST

07/12: sessão anterior do motor abstida em rest_warmup/provider_rate_limit_no_retry.
A seguinte estava observando; não inferir falha permanente nem causa de quota.
D461 já reutiliza um arquivo completo e imutável para mesma hora/escopo.
O caso não coberto é 10006 após alguns símbolos completos. Preservar, apenas
nesse erro e com opt-in do residente, um sidecar 0600 limitado a 2MB e 49
símbolos, SHA256 do payload, original completed_at/contract_observed_at.
Nenhum retry adicional; a chamada termina com o mesmo erro. Próxima lease
normal pode reusar somente a identidade inteira (scope, lista, hora,
horizonte, source), revalidando OHLCV e clocks originais. Se mudar a
identidade, não reutilizar. Corrupção na identidade elegível falha fechada.
Um único sidecar, sem crescimento por hora; arquivo completo D461 continua
exclusivo, 50/50, com captured_at da conclusão efetiva antes de WS. O sidecar
não é arquivo D461, não pode servir de sinal, WS ou ordem. Nenhuma mudança
de pacing, limite, política de risco, timers, perfil, cálculo ou estratégia.
Manter originais das observações no checkpoint até substituição por novo
incidente; não prometer eliminar rate limit nem cobrir outras falhas.
Teste de 10006 na 13a consulta, sem retry, 12 reutilizadas e 38 novas em
lease elegível; adulteração recusada, outro horário exige 50 novas. Regressões
D461/D462/D450/D453 e CI; publicação motor sob gate separado.
