# D667 — publicação isolada do laboratório de retorno

## Escopo e estado

D666 integrado código-only em `0f5066271262bb1357a5023aad3070e3c5d098e4` (#881); CI 49124589070 e 49124589065 SUCCESS, revisão 6320527822. D667 seleciona somente laboratório, worker offline e backup compatível; não seleciona novo motor PAPER. Mantém configurações anteriores, acesso privado, perfil, alavancagem e dados. Sem nova coleta, solicitação de replay, ordem real ou custo. A seleção continua sujeita ao aceite visual e ao administrador root em TTY local no host srv1319424. Não confundir staging non-root e CI com instalação.

## Pins verificados na VPS

| Componente | Commit anterior | Candidato | Tree candidata |
|---|---|---|---|
| Motor (preservado) | d25541494c0102064bb119f3be7a71fb2043c454 | mesmo | d0b0a5c614ffa10c8dd67230fcee538c8e819490 |
| Painel | 970f54d2cfe9e4b4449bba15b18ccf77f8d29e8e | 50d6e0166aebc632c1487b68318b8e1e579c27d6 | f828d2793711f1c9cd7f688ad5760e5d1d23dd97 |
| Executor | ac2c1fb5a224e7381a1a2058afe0a711d84322d9 | 79b7aa90770fa54523db95d93a7fdd84a10cf3e8 | 1df33cfe2b0a48e4fb2f407604c1a952bbadfc05 |
| Backup | 889783a97a00f5c17f6ca92fce5bb23d4adf29d8 | 4f62c4da3176b3d90defcfd8f3b14bedf30e06aa | 4175ebe492daf0a47fb7aaf5d83d9c8f4b0d6e27 |

Staging non-root em `/home/cia-probe/agent/d667-stage-p_h_g2gx`, sem alteração de /opt ou systemd. Job c3ecc689331841efa47fcff66be73447 confirmou os três pins/deltas (6 arquivos painel, 4 worker, 1 backup), equivalência do histórico e 7 testes do motor no painel. Falhou ao aplicar quatro testes exclusivos do worker ao painel deliberadamente mínimo. Corrigido o seletor, não o runtime; retomada no mesmo diretório pelo job abce87375f844cd09689ef65e5cab094 exit0: 22 testes dirigidos + quatro fixtures de pares de backup; 84/84 summaries antigos, fila pendente vazia, projeções antigas e candidatas idênticas, digest listagem 620deb4d14b6c44e918bb4718a90eeb5f6c8605d7f9bcd9af749925b0057a3e1; perfil 7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e preservado, selected=false, orders_sent=false. Staging versionado `scripts/stage_return_lab_release_d667.py` 2d9a1b423695a065551cbcc0b74cbad8a0652a27 blob 4dc7a45f8be4acf9b17451f179526e9e390f502e. Não repetir download desses checkouts.

## Instalador candidato

`deploy/vps/publish_d667_return_lab_once.py` blob 95c2b91bc5a60ae018af788cd7a8377c61073d98. Usa helper imutável D663 do merge dd47a192d37647afff124f4d6defed36ff6fed28 blob b9b456afaeeaa9d560bab0e68de786f9edaf9536, os três pins/deltas e anchors reais de D663. Preserva motor, interlock, activation e funding; verifica novamente perfil e projeções/84 resultados da fila, recusa pesquisa autorizada incompleta ou continuação pendente, exige janela ociosa e locks existentes. Temporariamente para apenas timer do worker (sem alterar habilitação) e painel, nunca serviço worker ativo, motor, backup ou coleta. Seleciona backup compatível primeiro, worker, painel; muda exclusivamente WorkingDirectory de três arquivos de unidade, valida sandbox e runtime, ativos e endpoints locais, rejeição de Host externo, perfil e compatibilidade da história. Substitui marker de aceite do worker por recibo explícito de D667 sem solicitar trabalho; restaura timer. Intent/receipt append-only, rollback dos bytes reconhecidos e restauração de painel/timer se falhar antes do recibo; recuperação explícita de interrupção, não sobrescreve configuração inesperada, não apaga dados. Só repetir seleção após recuperação se intent ainda idêntico. O modo `--confirm-reviewed-return-lab` exige revisão e root local/TTY; não fornecer comando operacional antes de CI, revisão e gate visual. Não publicar por conector remoto.

Job 92752075b52d4575b56b00ecd97defc5 exit0, head de teste d531a73461fac3e7e47a4fcd06acda38108ec20c: 7 fixtures de instalador PASS + D667_REAL_UNIT_BYTES_PASS com bytes reais dos três serviços e marker anterior (sha256 7db55e9d721b8abda12d611408021e9f06d3267711bc1affae343d94a4c9f5ca). As novas hashes previstas dos arquivos são backup a24c99306076183e3cb2e27491fabe2276e3abc75cab05d03839d22c44ac2686, worker 455668386d41d22f2224094c62fbb78ef4394d6ce1976471a9512e16c987830f, painel e0f4655f9319391443b3362749308638af1e71447536d4c85eca03f712117e8f. Essas provas não executaram nenhum comando systemd de escrita, não testaram seleção root real. CI integral e revisão do head final são pendências. Artefatos visuais D666: https://github.com/leandrosilveiradepaula/crypto-intelligence-agent/actions/runs/49124589065 (browser PASS, screenshots e preview disponíveis na execução; aceite visual humano não comprovado).

## Pesquisa em paralelo

Job D666 6eaf6d7764d945dbbdb5db37bbabd6af exit0: líquido preparado 49/49, manifesto 4871f9bbf062a88a7962488203ca271a64ae7835c30daf974e93a9cf7ea97c63, prova pareada c9e35315a49cc3bc10b41394f66aa3225769dc0f07ee8d29f3f10c393787d211, primeiro replay líquido 36,637% (cursor1775582700000, checkpoint c4d77c9bf597e092e4d6d923dacbd3d7c2e894b230c5d51a98dc6b5d9bd04bde). Bruto checkpoint 68,554% anterior, 49/49 preparados. 0/12 summaries finais. Coordenador/automação de D666 permanecem ativos para retomar o mesmo runtime 8c3ad959e468cd1538c844aecb9c0a96f5059645, sem nova pesquisa ou duplicação. Durante a publicação D667 nenhuma fatia pode estar ativa. A importação comprovada dos 12 resultados D666 completos na fila oficial ainda é pendência independente; não fingir run receipt nem substituir code_sha original. Não impedir uso do novo laboratório por pesquisa financeira inconclusiva: publicação é gate funcional, não aprovação de rentabilidade. Custo zero.

## Próximos passos

CI final, revisão exata e integração código-only; aceite visual da nova interface e publicação local em janela ociosa, verificar readback real do motor preservado, painel, 84 relatórios e backup/worker; depois importar os novos estudos completos com identidade original, sem refazer replays. Nunca remover histórico ou alterar configuração operacional do PO.
