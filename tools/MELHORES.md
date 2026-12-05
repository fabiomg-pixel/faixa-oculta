# Edição especial: Melhores do ano

Uma edição única, com música, cinema e livros, feita a partir das listas de melhores do ano da crítica.
Fica no documento `melhores/<ano>` do artefato https://claude.ai/artifact/955jruTrT56VTc12DpqiPS e aparece na
aba "melhores do ano" do site. É montada aos poucos em dezembro: cada rodada acrescenta as listas que saíram
desde a anterior, recalcula o consenso e reescreve o que mudou. Leitor, voz e regras de fatos: os de
`tools/REVISTA.md` §0 e dos briefs `BRIEF_MUSICA.md`, `BRIEF_CINEMA.md`, `BRIEF_LIVROS.md`.

## Listas escolhidas pelo Fabio (2/12/2026)
- Música: Pitchfork, The Guardian, The Wire; no Brasil, APCA e a votação da crítica do Scream & Yell.
- Cinema: Sight and Sound, Cahiers du Cinéma, The Guardian; no Brasil, Abraccine e Folha.
- Livros: New York Times (10 melhores), The Guardian, The New Yorker; no Brasil, Quatro Cinco Um e Folha.
Se uma lista não sair ou ficar atrás de paywall, use outra de mesmo nível e diga qual no relatório e em `metodo`.
Lista lida por reprodução (Wikipedia, agregador) diz isso. Nada de posição, título ou autor de memória.

## Documento `melhores/<ano>`
```json
{ "titulo": "Melhores de 2026", "manchete": "frase de capa", "atualizado": "AAAA-MM-DD",
  "editorial": "4 a 6 frases: o que as listas dizem do ano até agora",
  "metodo": "como lemos as listas: quais, pontuação, limites",
  "listas": [ { "id", "area": "musica|cinema|livros", "area_rot", "nome", "veiculo", "pais", "url", "data",
                "status": "publicada|aguardando", "criterio", "leitura": "2 ou 3 frases sobre o que a lista revela",
                "top": [ { "pos", "titulo", "autor", "chave" } ] } ],
  "areas": [ { "id": "musica|cinema|livros", "titulo", "sub", "abertura": "3 a 5 frases",
               "obras": [ { "posicao", "chave", "titulo", "autor", "ano", "pais", "capa": "/_blob/<id>",
                            "listas": [ { "lista", "pos" } ], "texto": "1 ou 2 frases", "olho",
                            "resenha": ["3 parágrafos, 150 a 220 palavras: o que é, por que a crítica premiou, o que observar"],
                            "recepcao": "posições e crítica com nomes", "onde": "onde ouvir/ver/ler no Brasil",
                            "fonte", "ouvir", "imdb", "trailer_url",
                            "spotify_id", "spotify_url", "youtube_list",
                            "painel": { "notas": [ { "fonte", "nota", "url", "via" } ],
                                        "resenhas": [ { "fonte", "autor", "titulo", "data", "nota", "url", "resumo", "citacao" } ],
                                        "aprofundar": [ { "tipo", "titulo", "fonte", "autor", "data", "url" } ] } } ],
               "temas": [ { "titulo", "texto": ["2 ou 3 parágrafos"] } ] } ],
  "temas": [ { "titulo", "texto": [] } ],
  "fontes": [ { "fonte", "url" } ] }
```
- `obras`: as 10 primeiras do consenso de cada área (mais, se houver empate no 10º). Obra que só uma lista brasileira
  destacou e que nenhuma internacional citou pode entrar como destaque brasileiro no fim da área, com `posicao` "BR".
- `temas` de área: 2 a 3 análises do que as listas mostram (tendências, países, gêneros, divergência entre a crítica
  brasileira e a estrangeira). `temas` gerais: 1 a 3 que atravessam as áreas.
- Capas: `tools/capas_obras.py` para filmes e livros; iTunes para discos (REVISTA.md §1). Sem capa confirmada, sem campo.
- Links de disco (só `areas[musica]`): os mesmos campos das edições mensais (REVISTA.md §1). `spotify_id` (22 caracteres) e
  `spotify_url` pelo conector Spotify (search, só álbum do mesmo artista e título); `youtube_list` (playlist `OLAK5uy_` do
  álbum, conferida com o oEmbed do YouTube). Só entra o que for conferido. O site mostra "Ouvir aqui" (YouTube Music primeiro,
  Spotify de reserva), os links "YT Music" (busca no YouTube Music quando falta `youtube_list`) e "Spotify", e mantém `ouvir`
  (Bandcamp) como "Bandcamp".
- `painel` (toda obra de `obras`, nas três áreas; a página mostra como "Crítica e aprofundamento", recolhível). Os campos são os
  dos mensais: `resenhas` = as leituras de `tools/LEITURAS.md` (`fonte`, `autor`, `titulo`, `data`, `nota`, `url`, `resumo`
  [uma frase de paráfrase do argumento], `citacao` [menos de 15 palavras]); `aprofundar` = o de `semanas` (`tipo`, `titulo`, `url`,
  mais `fonte`, `autor`, `data`). Metas por obra: 3 a 6 `notas` (veículo, nota como publicada, link; agregadores como Metacritic e
  Rotten Tomatoes quando houver), 3 a 5 `resenhas` de veículos diferentes (inclua os brasileiros quando houver) e 2 a 4 matérias
  de `aprofundar` (entrevista, ensaio, reportagem, podcast).
  - Todo fato, nota e link vêm de página aberta na rodada. Bloqueio (403, captcha, "Client Challenge", paywall, redirecionamento
    para tollbit) = outra fonte; sem User-Agent falso. Nota que só se leu num agregador ou na Wikipédia entra com `via`
    ("Wikipédia", "Book Marks") e o `url` da página que abriu, nunca o link da fonte original que não abriu.
  - Livro e disco sem nota numérica: use a classificação do Book Marks (Rave/Positive/Mixed/Pan) com `via`, ou deixe `notas` vazio.
  - Obra que já tem leitura nos mensais (`leituras` com `ref` = id do item) pode reaproveitar o resumo, depois de reabrir o link.
- Obra que já saiu numa edição mensal pode voltar aqui (é a lista do ano), com texto novo.

## Listas de canções
Lista de canções (ex.: Paste, The 50 Best Songs of 2026) não é de álbuns e não soma pontos no consenso. Registre em `listas`
com `"tipo": "cancoes"` (mais `ranqueada`, `top` com `chave` = slug do título + "--" + slug do artista); `tools/melhores.py`
ignora essas listas, e o ranking de discos tem de ficar idêntico (rode antes e depois). As canções de destaque ficam em
`areas[musica].cancoes` = { titulo, lista (id), nota, url, itens: [ { pos, titulo, autor, chave, texto, spotify_id, spotify_url
(faixa conferida no conector Spotify; sem faixa confirmada, sem campo), disco_na_edicao: { obra, posicao } quando a canção é de
disco que está no top da edição ] }. A página mostra a subseção depois dos temas da área, com busca no YouTube Music. Cite
`metodo` e `fontes`: a lista de canções está fora da pontuação.

## Cada rodada
1. `git pull`; exporte `melhores` (ArtifactData list, out_dir) e leia a versão atual.
2. Para cada lista "aguardando", veja se saiu (e se a "publicada" ganhou atualização). Levante os 20 primeiros com
   `chave` = slug do título + "--" + slug do autor (a mesma obra precisa da mesma chave em todas as listas).
3. `python3 -I tools/melhores.py listas_*.json --top 15 --saida ranking.json` dá o consenso por área.
4. Escreva ou atualize as obras do top 10 de cada área (só as novas ou as que mudaram de posição precisam de texto novo),
   os temas e o editorial. Pontuação e listas usadas vão em `metodo`.
   Toda obra nova no top (ou que entrou depois do painel) ganha `painel` (veja acima); obra que já tem painel só precisa de
   nova checagem dos links quando a rodada for a última de dezembro.
5. Grave com ArtifactData "set" (if_version da versão lida), suba capas novas e publique pelo `tools/PUBLICAR.md`,
   exportando também a coleção `melhores`. Commit "Melhores de 2026: <o que entrou>".
6. Relatório curto: listas novas, mudanças no topo, o que ficou sem confirmação, hash do commit.

Páginas por obra (botão "Página da obra", criadas sob demanda): roteiro em `tools/OBRA.md`.
