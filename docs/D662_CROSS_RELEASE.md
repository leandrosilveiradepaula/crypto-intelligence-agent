# D662 — publicação única Cross PAPER, laboratório 3X e executor offline

## Publicação e rollover comprovados — 10/12/2026

D662 #879 integrada código-only 9ec4256ace7424be0acd6dd90d8bd4781a4f154b (CI 48632101502/48632101758 SUCCESS, 4413 testes Linux, revisão 6287186943). PO selecionou a publicação local ~17:07 BRT. Rollover real 18:03:22 BRT, job 6f19a02558124c25b97e62081b0580de exit0: runtime_verified=true, prefixo 24/35/36 e perfil preservados, BACKUP_PAIR exato 2012424537a586dc45cf95ee3615574c7a7e4319 / 557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c, backup timer ativo; worker desativado até aceite funcional local. Nenhum benchmark ou ordem real. Não repetir seleção. #875.

O texto abaixo descreve a fase de preparação, preservada como histórico.


## Estado

D661 integrada no main em c3726397192bdf6daf7e13fcc9e78db4f4a1bcb7, #878. CI 48626734998 (Linux 4407 testes, Windows) e 48626735059 (browser) verdes no head 17c304fd1278a2aa3fc41b954ff3aff7767d5375. Revisão 6286866086. D660/D659 integradas mas não publicadas separadamente. D662 NÃO instalada. Nenhum benchmark de mercado, alteração de perfil/ledger/funding, ordem real ou custo adicional autorizado.

## Seleções imutáveis

| Componente | Commit | Árvore |
|---|---|---|
| Motor (somente orçamento D629) | 2012424537a586dc45cf95ee3615574c7a7e4319 | f3822dbef6fa7186e07062a04b698965b87be046 |
| Painel (14 blobs D659+D660+D661) | 557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c | c5dc710e6e555693a01d327e4ccb596619cc5a2c |
| Backup e preflight (4 blobs) | ce0227af696193415ecb631d7f1f61a50f173518 | 365ce4de87f6e9bad60186a3a78a3085c4c19394 |
| Worker (isolado, sem rede) | c57c85c2689152dc01b864fd7910597079c5cc8e | 3331e32009a8c5e25ce743432d0e67f1def6ab05 |

## Evidência

Job a2b6e02106ba49fca80702017b9aa192: motor 34 PASS; falha de montagem do ensaio por testar módulo worker no checkout do painel onde não existe. Job 150759cfe69847d1b93b0948f6a5c464: 25 testes painel PASS e import CLI PASS; preflight inicial falhou por digest D655 transcrito incorretamente. Conferidos hashes reais dos três recibos D655 e D650, corrigido INTENT_SHA. Job ef9e32f0de9847ccb36b21ee3a67801f exit0: 17 worker PASS, backup reconhece par real D655; preflight readonly runtime_verified=true/state_file_unchanged=true, prefixo completo 24/35/36, zero GETs. Job 29e6ffecad244468970ae6d810a445fd exit0: 30 testes PASS e check_docs PASS no head 78083efcf8d4677546b3820d6ebb0f0e5b8d5a14/tree 925cd299bbbd6495f7fc76fa3308c09797c80365. Não são testes de publicação real.

N2 legado de 2 ativos: exit65 catchup_exceeds_48h_owner_review, sem GET, supervisor confirma rest_n2_stale_local_no_get_proven e scheduled_rest_fallback_quiescent. PAPER D655 ativo, histórico móvel 50 ativos. Worker offline reconhece só esse terminal com PID0, exit-code 65 e prova existente; não libera nenhuma consulta de mercado, não corrige nem reseta N2. VPS observada 3915 MiB RAM, 2185 MiB disponíveis, 15 GiB livres; worker separado do painel 192MiB, MemoryHigh 768MiB/Max 1GiB, CPU/IO baixa prioridade, fonte leitura, lock e rede privada. Git safe.directory estritamente no checkout.

## Publicação

Instalador `deploy/vps/publish_d662_cross_once.py` exige TTY root no host srv1319424, confirmação explícita de revisão visual, pinos exatos, lock administrativo/owner existentes e ausência de competição nas janelas reais. Reusa helpers pinados D659/D655; não executa seleção intermediária D659. Fases monotônicas: backup compatível primeiro, painel, marker, drop do motor; rollback de painel antes do limite do motor, não forçar restart ou rollback depois. Preflight e readback preservam perfil, controle, arquivo/diários, funding e prefixo. Motor confirmado só após rollover natural e interlock; backup aceita D655/D655, D655/Cross durante transição e Cross/Cross, nunca par incompatível. Mantém timer de backup original. O serviço/ timer de benchmark é instalado desativado, marcador de ativação ausente, painel sem flag de requests. Nenhum teste histórico iniciado.

O argumento `--confirm-reviewed-cross-paper` é somente a seleção coordenada. Após homologação funcional explícita e runtime Cross verificado, `--confirm-functional-acceptance` habilita timer e opção de solicitar backtest (configuração congelada e confirmação do usuário). Salvar configuração nunca executa. Nenhuma aprovação de rentabilidade. Não utilizar flag de aceite para antecipar pesquisa. Resultados e checkpoints anuais privados não integram o backup PAPER D655; planejar backup separado antes de retenção produtiva de estudos. Não publicar capturas de referência privadas.

Próximo: CI e revisão do PR D662, aceite visual do PO e gate TTY. Não declarar pronto ou publicado sem os recibos e leitura de runtime.
