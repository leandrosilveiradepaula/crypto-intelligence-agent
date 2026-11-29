# D552 — resultados anuais no laboratório PAPER

## Entrega
A seção 7 do laboratório existente (owner-local, porta 8766, sem alterar
o Console J5 da porta 8765) consulta relatórios anuais finalizados. Pode
mostrar o estudo 1h já concluído sem esperar a base 5m. O botão é
somente leitura: não inicia replay, coleta, ordem, mudança de perfil
ou simulação PAPER. Filtros de horizonte de observação, estratégia de
entrada e gestão de saída não alteram o perfil salvo.

O servidor existente recebe opt-in `--annual-report-directory` apontando
para o diretório privado original de relatórios. Ausente o opt-in,
retorna indisponível. Somente GET /api/annual-research/1h ou /5m,
com o guard loopback/Host existente; não aceita caminhos do cliente.
O relatório 1h deve ser único e final, no padrão D541 annual-*.json;
o 5m é annual5m-d547.json. Reusa leitor owner-only D550 e D542,
JSON sem chaves repetidas, tamanho limitado, 240 chaves completas,
stop 150bps, 50x e cinco horizontes. Não oferece relatórios reservados.
Não publica arquivos brutos, manifests, caminhos privados, símbolos
ou posição individual. Leitura sob demanda, sem polling desse painel.

A interface em PT-BR apresenta contagens positivas/negativas/mistas/
indisponíveis; seis saídas da estratégia e horizonte escolhidos; PnL
condicional com funding nas duas referências intrabar; cobertura de
trajetórias, meses de entrada, realizado e residual estimado antes de
funding, quantidade de abertos e possíveis violações sob manutenção
hipotética 50/100/150bps, com denominadores. Não tratar valor residual
como realizado, funding ausente como zero ou stress como liquidação.
Sem ordenar automaticamente por lucro nem selecionar vencedor.
A comparação 1h/5m do D550 é separada: os filtros não afirmam efeito
pareado ou igualdade das trajetórias. Não há aprovação financeira,
carteira simulada ou prova fora da amostra.

## Validação e disponibilização
Testes sintéticos backend: D542, grade, ausência de funding, leitura
privada, nomes fixos, ausência de opt-in, rotas e Host. Browser Chromium
offline da interface real com fixtures (320/390/768/1280px), filtros,
detalhes por teclado, indisponibilidade 5m limpando resultados anteriores
e ausência de POST; PNG e JSON de QA somente sintéticos. CI e revisão
do head exato obrigatórias. Não alterar ou reiniciar serviço na VPS.
Disponibilizar em atualização administrativa agrupada futura, conferindo
permissões e opt-in do diretório original. Não expor ao público.

## Estado real 28/11/2026 BRT
D551 integrado d71c9c2d34a0c853d9eabffab1f39c9a67a6870c,
sem instalar. D547 instalado c227a797fa3a44e3762b84c996229fe8a8bcb3ab.
Campanha 28/11 21:58:45 UTC até 29/11 01:00:08 UTC terminou 10006;
coverage offline 2.646.760/5.245.798 (50,45%), +633.720.
Automação de coleta reconfigurada nesta sessão após requires_user_action,
primeira retomada elegível 30/11 01:00:08 UTC. Sem novas requisições
ou replay; veja issue #4 comment 7248693560. Resultados reais ainda
não exibidos nesta UI, instalação/opt-in pendentes.
