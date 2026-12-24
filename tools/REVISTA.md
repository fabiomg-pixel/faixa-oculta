# Rotinas de conteúdo da Faixa Oculta

Roteiro das rotinas na nuvem que alimentam o site além do boletim diário (`tools/BOLETIM.md`). A fonte de verdade é o
banco do artefato https://claude.ai/artifact/955jruTrT56VTc12DpqiPS (ferramenta ArtifactData); o site no GitHub Pages
é atualizado no fim por `tools/PUBLICAR.md`. O leitor é o Fabio, professor de biofísica na UFRJ, no Rio. Português do Brasil.

| Rotina | Quando | O que grava |
|---|---|---|
| Revista da semana | quinta, 8h23 | `semanas/<quinta de hoje>` |
| Música do mês (tema + lançamentos) | dia 1, 14h12 | `edicoes/AAAA-MM`, `itens/*`, `guias/*` |
| Cinema do mês | dia 1, 15h12 | `cine_edicoes/AAAA-MM`, `cine_itens/*`, `cine_guias/*` |
| Livros do mês | dia 1, 16h12 | `livro_edicoes/AAAA-MM`, `livro_itens/*`, `livro_guias/*` |
| Complemento quinzenal | dia 15, 14h12 | itens novos nas edições do mês de música e cinema |

## 0. Regras comuns
- **Tema puxa a edição; lançamento tem seção própria (regra do Fabio, em vigor desde a edição de 01/01/2027).** Cada
  edição mensal de música, cinema e livros tem DUAS camadas. (1) Uma única seção de **Lançamentos**, com as novidades do
  mês filtradas pelo gosto dele. (2) Todo o resto (matéria de capa, `aprofundamento`, guias, seções que não são a de
  lançamentos e, em cinema e livros, `anime` e `quadrinhos`) é puxado pelo **tema do mês**, com clássicos, obras
  canônicas e obras bem analisadas pela crítica, sem se prender ao ano. Detalhes no §0b.
- `git -C /home/user/faixa-oculta pull origin main` antes de tudo. Data de hoje com `TZ=America/Sao_Paulo date +%F`.
- **Modelo é a edição anterior.** Antes de escrever, exporte com ArtifactData (action "list", out_dir) a coleção da
  rotina e leia o documento mais recente do mesmo tipo: os campos, as seções e o tamanho dos textos seguem o que está
  lá. Não invente campo novo; a página só desenha os que conhece.
- **Se o documento desta rodada já existir, não reescreva.** Só complete o que faltar e publique se o site estiver atrás.
- **Nada repetido.** Obra (disco, filme, série, livro) que já saiu em qualquer edição anterior não volta, a não ser num
  guia em que ela seja indispensável, e então com texto novo.
- Fatos: os briefs `tools/BRIEF_MUSICA.md`, `BRIEF_CINEMA.md` e `BRIEF_LIVROS.md` mandam. Pesquise tudo que for de
  2025–2026 ou incerto (WebSearch; páginas com WebFetch ou, se ele der erro de DNS, `curl -sL --compressed --max-time 30`
  simples). Não contorne bloqueio de site: 403, captcha ou paywall, use outra fonte. Nada inventado; o que não se
  confirmou fica de fora e vai para o relatório.
- Voz: a dos briefs. Sem travessão para apartes, sem "não é X, é Y", sem dois-pontos de revelação.
- Direitos autorais: paráfrase sempre; no máximo uma citação curta (menos de 15 palavras) por lote, com a fonte.
- Lote grande: divida por seção entre subagentes (ferramenta Agent), cada um com o brief inteiro, o caminho de saída e a
  lista de obras já publicadas; confira os JSON que voltarem antes de gravar.
- Gravação: ArtifactData "batch" em lotes de até 50, `if_version` em documento que já existe. Valide cada JSON com
  `python3 -I -m json.tool` antes.
- Nunca escreva em `data/users/`, e nunca crie, altere ou apague idas, notas ou o perfil do Radar por conta própria.
- Commits terminam com `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Gosto do leitor, antes de escolher.** Leia (só leitura) o estado do leitor, juntando `data/users/me/estado` do artefato e o `estado.json` do repositório privado `fabiomg-pixel/faixa-oculta-estado` com `tools/juntar_estado.py` (passo 3b2 do PUBLICAR) (campos `avaliacoes` 👍 `up` / 👎 `down`
  e `marcas` quero/ouvi, com as chaves = ids de itens, `<guia>~<índice>` ou `nota:<dia>:<id da nota>`) e
  `perfil_leitor/interesses` (temas tirados da Agenda, do Gmail, do Drive e do Spotify). 👍 puxa mais do mesmo artista,
  gênero, diretor, autor ou tema; 👎 afasta. Avaliação vale mais que o perfil. Diga no relatório quantas avaliações leu.
- **Perfil de interesses (dia 1).** Uma vez por mês, na rotina de música, refaça `perfil_leitor/interesses`: títulos de
  eventos da Agenda Google dos próximos 45 dias, remetentes de newsletters do Gmail (60 dias, só metadados), títulos de
  arquivos recentes do Drive e, se houver pasta do computador ligada por Remote Control, nomes de pastas e arquivos.
  Grave só temas, com peso e onde usar; nunca copie conteúdo pessoal, nomes de terceiros ou textos.

## 0b. Tema do mês e seção de Lançamentos
**Tema do mês.** Antes de escolher qualquer obra, cada rotina define o tema da edição: um movimento, cineasta,
tradição, gênero, época ou questão (ex.: "distopia e poder", "o ofício da ficção", "o pós-punk inglês"), que não repita
tema de edição anterior e converse com o gosto do leitor. O tema organiza a matéria de capa, o `aprofundamento`, os guias e
as seções temáticas. Escolha por qualidade e relevância, não por data: obras de 1930, 1984 ou 2025 entram pelo mesmo
critério (cânone, prêmios de longo prazo, presença nas listas e ensaios da crítica). O `editorial` e a `manchete` dizem o tema.
- **Fontes críticas de peso, lidas e citadas pelo nome do veículo ou do crítico**, com data: cinema, Sight and Sound,
  Cahiers du Cinéma, ensaios da Criterion, BFI, Roger Ebert e outros críticos (quando o site bloquear, outra fonte; não
  se contorna); livros, resenhas e ensaios de referência (jornais e revistas literárias, Quatro Cinco Um, Folha, LRB, NYRB,
  Guardian, TLS, introduções de edições críticas); música, críticas e livros de referência (Pitchfork, Guardian, Allmusic,
  Rolling Stone Brasil, livros e documentários sobre a cena). Todo clássico traz a crítica lida, não só a fama.
- O que não for confirmado em página aberta fica de fora, como sempre; clássico não dispensa conferir onde ver ou ler
  no Brasil agora (JustWatch Brasil, página da editora ou da loja).

**Qual é a seção de Lançamentos** (o id que a página já usa; não renomeie):
| Revista | Seção de lançamentos | Observação |
|---|---|---|
| Música | `radar` ("no seu radar") | discos novos de quem ele ouve e de quem combina com o gosto, mais `breve` (anunciados) |
| Cinema | `cartaz` ("nos cinemas") | estreias em cartaz ou próximas no Brasil, mais `breve` (estreias anunciadas) |
| Livros | `lancamentos` ("lançamentos") | livros novos no Brasil, escolhidos pela qualidade, não pelo barulho |
As demais seções (`descobertas`, `brasil`, `series`, `achados`, `pop`, `ideias` e as demais) seguem o tema: o que
entra é clássico ou bem analisado, de qualquer ano, e um lançamento só entra ali se conversar com o tema, dito na
resenha. O gosto (avaliações 👍/👎 e perfil) filtra os lançamentos com peso maior do que o tema.

**Anime e quadrinhos são temáticos.** A seção `anime` (cinema) e a `quadrinhos` (livros) têm, a cada mês, um eixo: um
diretor (Satoshi Kon, Isao Takahata, Mamoru Oshii), um estúdio, um gênero, uma época; no quadrinho, um autor (Moebius,
Tezuka, Taniguchi, Crumb, Chris Ware), uma tradição (linha clara, gekiga, quadrinho underground brasileiro) ou um tema.
O eixo vai no `layout` da edição, no próprio bloco da seção: `{ "secao": "anime", "tipo": "secao", "tema": { "titulo": "...", "texto": "abertura de 3 a 5 frases" } }`
(a página mostra "Eixo do mês" com título e texto). Cada seção tem 4 a 6 obras clássicas ou bem analisadas, ordenadas
para ler/ver, mais, no máximo, 1 ou 2 lançamentos do mês que conversem com o eixo, marcados no item com
`"lancamento": true` (a página os separa num bloco "Lançamento do mês"). Os demais itens têm `"lancamento": false`.
Item que sai do layout de um mês não é apagado: fica no banco, com `secao` trocada para `anime_fora` ou
`quadrinhos_fora` e `secao_anterior` com a seção de origem (a página só desenha as seções do `layout`).

## 1. Capas e players
- Chave do TMDB (pôsteres): antes das capas, exporte com ArtifactData get `data/users/me`, doc `segredos` (out_dir na
  pasta temporária) e, se o repositório privado `fabiomg-pixel/faixa-oculta-estado` estiver anexado, o `segredos.json`
  dele; rode `python3 -I tools/chave_tmdb.py <arquivos>`. Ele testa e instala a chave em `~/.tmdb_key` sem imprimi-la.
  Nunca escreva a chave em commit, log, banco ou relatório; apague os arquivos exportados depois.
- Filmes, séries e livros: `python3 -I tools/capas_obras.py <pasta> <lote.json>` (pôster pela Wikipedia ou iTunes, capa
  de livro pelo iTunes). Disco: iTunes Search (`https://itunes.apple.com/search?term=<artista álbum>&entity=album&country=br`),
  aceite só o resultado com mesmo artista e álbum, e troque `100x100bb` por `600x600bb` no `artworkUrl100`.
- Suba as imagens para o artefato: ferramenta Artifact, `url` do artefato, `asset: true`, `file_paths` (até 25 por
  chamada). Cada resultado traz a url do asset; grave no item `"capa": "/_blob/<id>"` e copie o arquivo para
  `$T/assets/<id>.jpg` no passo 5 do PUBLICAR. Sem capa confirmada, deixe o campo de fora (a página desenha um selo).
- Discos: `spotify_id` pelo conector Spotify (search, só álbum do mesmo artista) e `youtube_list` (playlist `OLAK5uy_`
  do álbum, conferida com o oEmbed do YouTube como no passo 3d2 do PUBLICAR). YouTube Music é o player principal, Spotify (barra compacta)
  o de reserva; Apple só como link (`apple_url`) quando não houver os outros.
- Filmes e séries: `imdb` (id `tt…`, conferido na página do IMDb ou da Wikipedia) para o botão do Stremio.

## 2. Revista da semana (quinta)
- doc_id = a data de hoje (quinta); `inicio` = quinta anterior, `fim` = ontem (quarta). Na primeira quinta (5/11/2026),
  `inicio` = 1/11, o dia seguinte ao fim da edição de domingo 1/11.
- Base: os boletins da semana (`dias`, query por `data` entre `inicio` e `fim`, manhã e noite) e as leituras ligadas a
  eles. Apure de novo os temas centrais: o que mudou até ontem, como cada lado cobriu.
- Forma (a de `semanas/2026-10-25`): `titulo`; `panorama` (3 parágrafos sobre o padrão da semana);
  `temas` (8 a 10, cada um com `id`, `editoria`, `titulo`, `linha_fina`, `resumo` [3 a 4 parágrafos], `cobertura`
  [4 a 6 veículos de perfis diferentes com `fonte`, `perfil`, `enfoque`, `url`], `vieses`, `o_que_falta`, `perguntas`
  [3 a 4], `por_que_importa`, `aprofundar` [3 a 5 livros, artigos, podcasts ou documentários reais, com `tipo`,
  `titulo`, `autor`, `ano`, `nota`, `url`]); `fora_do_radar` (4 a 6 assuntos que a cobertura ignorou,
  com `id`, `editoria`, `titulo`, `texto`, `ler` [{`fonte`, `titulo`, `url`}]).
- **Conferência do `aprofundar` (pedido do Fabio, 24/12/2026).** Antes de gravar, abra uma página que confirme cada
  indicação: título, autoria, ano, editora ou órgão, número da lei e o que a `nota` afirma. Nada de memória, e resultado
  de busca sem abrir a página não vale. Prefira fonte primária e grave em `url` a página lida (agora obrigatório). O que
  estiver errado se corrige; o que não se confirmar sai ou é trocado por outra indicação aberta e lida. É automático:
  não pergunte ao Fabio, só conte no relatório o que mudou.
- Cubra Brasil, Mundo, Ciência e universidades, Clima e Tecnologia; Rio quando houver.
- Faça as leituras limpas das URLs de `cobertura` que ainda não estão em `leituras` (`tools/LEITURAS.md`, tipo "noticia").
- Commit "Revista da semana de DD a DD/MM".

## 3. Música do mês (dia 1)
- doc_id `AAAA-MM`; `numero` = anterior + 1; `mes` "Novembro de 2026"; `data` = hoje.
- Perfil do Fabio: pelo conector Spotify (mais ouvidos recentes, playlists do mês) atualize `perfil` e `habitos` só com
  o que a ferramenta mostrar; se o conector falhar, repita o perfil anterior e diga isso no `fontes_perfil`.
- **Tema do mês primeiro (§0b).** Escolha o tema (cena, gênero, artista, época, questão) e escreva-o no `editorial`.
- Seções (as da edição anterior): `radar` é a seção de **Lançamentos** (discos do mês anterior e do começo deste, 8 a
  10, filtrados pelo gosto e pelas avaliações); `breve` (anunciados, 3 a 5) é o complemento dela. `descobertas` (8 a 10)
  e `brasil` (4 a 6) seguem o tema: discos clássicos ou bem analisados de qualquer ano que ele talvez não conheça, com
  crítica lida (Pitchfork, Guardian, Rolling Stone Brasil, livros de referência) citada pelo nome do veículo ou do
  crítico; disco novo só entra se conversar com o tema. A matéria de capa e o `aprofundamento` vêm do tema (o artista,
  o disco ou a cena central), não do lançamento mais quente. Dois ou três `guias` novos (7 discos cada, `tipo` "Seleção
  temática", "Gênero", "Cena" ou "Artista"), com o tema do mês entre eles e os outros em temas que conversam com o
  perfil e ainda não foram feitos.
- `itens/<artista-album>` (slug minúsculo com hífens) com `edicao`, `secao`, `ordem` e os campos do item anterior.
- `layout` alterna seções e guias, como na edição anterior. `manchete` e `editorial` escritos por último, a partir do
  que entrou.
- Playlist do mês: conector Spotify, generate_playlist "Faixa Oculta nº N · <Mês> AAAA" com as faixas recomendadas dos
  itens, na ordem da revista; grave `playlist` {nome, url}. Se falhar, deixe de fora e registre.
- **Playlist com os discos inteiros.** Além da playlist de faixas, crie no conector Spotify (generate_playlist) "Faixa
  Oculta nº N · <Mês> AAAA · Álbuns Completos", pedindo todas as faixas de todos os discos com player, na ordem da revista
  (capa, seções, guias). O conector não deixa conferir o conteúdo: grave `playlist` {nome, url} com ela e guarde a de faixas
  em `playlist_anterior`. No site, o botão "Ouvir a edição inteira" toca os discos em sequência pelo YouTube Music e é o
  caminho garantido; ele usa os `youtube_list`, então confira que todo disco com player tem um.
- **Em profundidade.** Faça o campo `aprofundamento` da edição sobre o artista por trás da matéria de capa (ver §7).
- Commit "Música: edição de <mês>".

## 4. Cinema do mês e Livros do mês (dia 1, depois da música)
- doc_id da edição `AAAA-MM`, itens `AAAA-MM--<slug do título>`, guias `guia-cine-<slug>` / `guia-livro-<slug>`.
- **Tema do mês primeiro (§0b)**; a matéria de capa, o `aprofundamento` e os guias saem dele (o cineasta, o movimento,
  o gênero), com críticas lidas (Sight and Sound, Cahiers du Cinéma, Criterion, BFI, críticos) e `onde` conferido hoje.
- Cinema, seções da edição anterior: `cartaz` é a seção de **Lançamentos** (em cartaz ou estreando no Brasil, filtrada
  pelo gosto; `breve` é o complemento, estreias anunciadas). `series` (minisséries fechadas), `achados`, `brasil` e
  `pop` seguem o tema: clássicos e obras bem analisadas de qualquer ano, e lançamento só se conversar com o tema. `anime` é temático (eixo
  do mês, 4 a 6 obras clássicas ou bem analisadas, no máximo 1 ou 2 lançamentos marcados; §0b e brief); 20 a 25 itens, fora o
  anime, e 2 guias. `onde` conferido no JustWatch Brasil ou equivalente na semana da rodada.
- **Tema do mês primeiro (§0b)**; capa, `aprofundamento` e guias saem dele, com resenhas e ensaios de referência lidos.
- Livros, seções: `lancamentos` é a seção de **Lançamentos** (livros novos no Brasil, filtrados pelo gosto). `brasil`,
  `ideias` (não ficção), `achados` e `pop` (3 ou 4: ficção científica, fantasia, thriller político e os livros do momento,
  com leitura crítica) seguem o tema: clássicos e obras bem analisadas de qualquer ano, e lançamento só se conversar
  com o tema. `quadrinhos` é temática (eixo do mês, 4 a 6 obras clássicas ou bem analisadas, fora do super-herói, com
  edição brasileira e páginas conferidas, e no máximo 1 ou 2 lançamentos marcados; §0b e brief); 18 a 22 itens, fora os
  quadrinhos, e 2 guias. Edição brasileira,
  editora e páginas conferidas. Campo `downloads` só com cópias gratuitas autorizadas (regra no brief); nunca acervo pirata.
- Filmes e séries: `imdb` sempre que existir; a página põe "Assistir no Stremio" (abre a ficha, onde se adiciona à
  biblioteca), a versão web e "+ lista Trakt" (o Trakt sincroniza com Stremio e Nuvio). O link do Trakt vem do campo
  `trakt` (trakt.tv/movies/<slug>-<ano> ou trakt.tv/shows/<slug>; a busca por IMDb dá 404 no app novo): depois de gravar
  a edição, exporte cine_itens e cine_guias e rode `python3 -I tools/trakt_links.py <dump> <saida.json>`, que consulta o
  TMDB e lista só o que mudou; grave com batch e `if_version`.
- **Em profundidade.** `aprofundamento` da edição sobre o diretor (cinema) ou autor (livros) da matéria de capa (§7).
- Commit "Cinema: edição de <mês>" ou "Livros: edição de <mês>".

## 5. Complemento quinzenal (dia 15)
- Não cria edição. Acrescenta só **lançamentos**: à edição de música do mês 5 a 8 discos lançados desde o dia 1 (seção
  `radar`) e à de cinema 3 a 5 estreias da quinzena no Brasil (seção `cartaz`; `series` só se a minissérie conversar com o
  tema), com `ordem` seguindo a última do mês. Anime e quadrinhos só recebem lançamento novo se o total de itens com
  `lancamento: true` na seção ficar em 2 ou menos; o eixo e as obras clássicas não mudam.
- Se as edições do mês ainda não existirem (alguma rotina do dia 1 falhou), faça primeiro a que faltar, pelos passos 3 e 4.
- Commit "Complemento da quinzena de <mês>".

## 6. Publicar e relatar
Siga `tools/PUBLICAR.md` inteiro (inclui a ponte com o Radar e as capas novas em `$T/assets`). Depois do push, confira
o `data/revista.json` do site. Relatório curto: o que entrou (quantos itens e guias, títulos dos guias), o que ficou sem
confirmação e por quê, e o hash do commit.

## 7. Em profundidade (música, cinema e livros, todo mês)
Um texto longo sobre o artista por trás da matéria de capa do mês, que vem do tema da edição (§0b): o músico ou banda, o diretor, o autor. Fica no
documento da edição (`edicoes`, `cine_edicoes` ou `livro_edicoes`), campo `aprofundamento`:
```json
{ "titulo": "...", "sobre": "nome do artista", "linha_fina": "1 ou 2 frases",
  "texto": ["4 a 6 parágrafos, 300 a 500 palavras: origem, formação, como o estilo se formou, fases da obra, onde a obra do mês entra"],
  "mais_da_obra": [ { "titulo": "obra (com o grupo, se for o caso)", "ano": "AAAA", "nota": "1 ou 2 frases" } ],
  "influenciados": [ { "artista": "...", "obra": "...", "ano": "AAAA", "como": "a ligação concreta: produziu, tocou, gravou no mesmo lugar, citou como influência numa entrevista..." } ],
  "fontes": [ { "fonte": "...", "url": "..." } ] }
```
- 5 a 7 obras em `mais_da_obra` (fora a do mês) e 4 a 6 em `influenciados`. A influência precisa de ligação documentada
  (colaboração, produção, declaração do próprio artista, crítica que a aponte); nada de "soa parecido" sem fonte.
- Pesquise: Wikipedia (`curl -sL "https://en.wikipedia.org/w/index.php?title=<Página>&action=raw"`, ou pt.), entrevistas e
  críticas. Todo fato com fonte listada; o que não se confirmou sai. Paráfrase; no máximo uma citação curta.
- Grave com ArtifactData "update" no documento da edição (com `if_version`). A página desenha o bloco depois da capa e
  põe "Em profundidade" no sumário.
