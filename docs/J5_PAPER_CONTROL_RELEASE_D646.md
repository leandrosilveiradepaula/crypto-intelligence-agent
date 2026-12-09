# D646 — disponibilização única do controle operacional PAPER

## Produto e fronteira

D645 #860 foi integrada em 34a5c3a087ab37660ce96ad49186988a153ad36b/tree b59387bf594a4c959c44ea6a93e6bedd254eac31, mesma árvore do head fa35a5fdb30ed2eddeb8fa642503f39fb772820f. CI 48330313450/48330313707 SUCCESS (browser 148396674169). D646 é apenas o pacote de seleção desse produto já revisado: não reempacotar o motor. D643 é o painel instalado; D644 é o motor efetivo. Aguardar comprovação causal D644 antes de apresentar o comando de publicação ao PO, conforme prioridade de aceite da jornada. Nenhuma publicação por merge.

## Transação

Gate administrativo root/TTY existente e confirmação explícita da habilitação do writer PAPER. Produto exato D645, helper D644 instalado e cadeia anterior pinados. Comparação integral D644→D645 permite somente arquivos do painel, adaptador, testes e docs; qualquer delta compartilhado inesperado bloqueia. Reusar d627 stage/verify, D638 leitura HTTP, D643 receipts e D644 prefixo/interlock. Provar runtime D644 e preservação do funding antes e depois; não adquirir lease de mercado ou lock de histórico para publicar o painel. A autorização root e limites de funding não mudam.

Sob o lock de cutover e do perfil existentes, conferir pesquisa idle, perfil/arquivos de pesquisa, diário, capacidade financeira, switch real somente leitura e configuração integral de todas as unidades não-panel. Gravar intenção durável antes de parar exclusivamente o painel; atualizar o mesmo drop-in com checkout D645 e --enable-owner-paper-entry-control; recarregar configuração e iniciar somente o painel. Conferir runtime/argv, listener loopback, HTML/JS exatos, rotas existentes, leitura da pausa habilitada sem POST, host inválido recusado e continuidade financeira. Comparar contagens monotônicas, não exigir que posições estejam flat ou congelar mercado. Receipt final somente após todos os checks.

Recuperação idempotente: receipt válido confirma seleção e lê estado corrente; pausa/perfil legitimamente modificados após publicação não são desfeitos. Intenção sem receipt recupera apenas override conhecido e baseline preservado; mudança de operador ou conflito exige revisão. Falha anterior ao receipt restaura somente o drop-in do painel quando o controle permaneceu igual. Não desfazer estados, não reiniciar motor, não apagar dados, não sobrescrever receipts incertos. Helper D644 histórico é predecessor, não executar novamente depois da sucessão do painel.

## Autorização e limites

O gate local autoriza a disponibilização do controle no mesmo canal privado SSH/loopback já adotado. Não é autenticação independente, e pressupõe que os usuários locais com acesso ao loopback são confiáveis; não criar conta, token, porta, proxy ou regra de firewall. Não testar POST no journal real durante publicação: teste de mutação somente em cópia/fixture. O PO poderá usar a pausa após confirmação do próprio estado. A prova no dispositivo permanece separada. Sem estratégia nova, custos, mercado GET ou ordem real.

## Aceite e evidências

Fixtures: gate, blob pin, delta exato, switch e capacidade, seleção idempotente, rollback, retomada após interrupção, conflito, mudança concorrente de operador, receipt incerto e preservação das unidades. Testar também D645, D644 e regressões financeiras. Validar no host somente leitura (prefixo, runtime, checkout, switch, assets e perfil); não ativar D646 sem gate. Documentar SHA/árvore, CI e evidências reais antes do comando local.
