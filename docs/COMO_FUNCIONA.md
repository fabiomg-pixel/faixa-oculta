# Como a Faixa Oculta funciona

Mapa do código e das rotinas deste repositório: de onde vem o conteúdo, quem escreve o quê, como o site é montado e
publicado, e o que cada arquivo faz. Os roteiros em `tools/*.md` têm o detalhe de cada rotina; aqui fica a visão de
conjunto e o caminho dos dados.

## 1. As três peças

| Peça | Onde mora | Papel |
|---|---|---|
| **Artefato da revista** | claude.ai, https://claude.ai/artifact/955jruTrT56VTc12DpqiPS | Fonte de verdade. Guarda o banco (coleções `dias`, `edicoes`, `itens`…) e a página `pagina.html`. É onde o Fabio lê, marca e faz pedidos com sincronização em tempo real. |
| **Rotinas agendadas do Claude** | Claude Code na nuvem, guiadas por `tools/*.md` | Apuram, escrevem os documentos no banco do artefato e depois publicam o site. Não há servidor próprio: todo o "backend" são essas rotinas. |
| **Este repositório** | GitHub Pages, https://fabiomg-pixel.github.io/faixa-oculta/ | Cópia estática e pública de uma janela do banco (`data/revista.json`), com a mesma página (`index.html`) e as capas (`capas/`). |

Duas peças auxiliares entram na conversa:

- **Radar cultural** (artefato https://claude.ai/artifact/TyWptAvjgeNdjpqoKie5hb): banco de eventos culturais no Rio,
  com rotina própria. A revista mostra a agenda dele e devolve para ele o que o Fabio marca.
- **`fabiomg-pixel/faixa-oculta-estado`** (repositório privado): onde o site do GitHub grava as marcações e avaliações
  feitas fora do claude.ai, já que o site estático não tem banco.

## 2. O caminho dos dados

```mermaid
flowchart LR
  subgraph Fontes
    W[Web: jornais, críticas,<br/>listas, TMDB, iTunes,<br/>Wikipedia, vercapas]
    SP[Conector Spotify]
    RA[(Radar cultural)]
  end
  subgraph Nuvem[Rotinas agendadas do Claude]
    R1[Boletim manhã/noite]
    R2[Revista da semana]
    R3[Edições do mês<br/>música, cinema, livros]
    R4[Pedidos sob demanda<br/>obras, estante, agenda]
    P[PUBLICAR.md<br/>sync_radar + montar_site]
  end
  A[(Artefato<br/>banco + pagina.html)]
  G[Repo faixa-oculta<br/>GitHub Pages]
  E[(Repo privado<br/>faixa-oculta-estado)]
  F((Fabio))

  W --> R1 & R2 & R3 & R4
  SP --> R3
  R1 & R2 & R3 & R4 -->|ArtifactData set/batch| A
  A -->|export das coleções| P
  RA <-->|ponte| P
  E -->|estado.json| P
  P -->|git push| G
  F <-->|lê, marca, pede| A
  F <-->|lê, marca| G
  G -->|token no navegador| E
  A -.->|fire_trigger| R4
```

Em palavras:

1. Uma rotina acorda no horário (ou por um pedido feito na página), lê o que já existe no banco do artefato e apura na web.
2. Ela grava o resultado como documentos JSON no banco do artefato. O Fabio já vê o novo conteúdo no claude.ai.
3. No fim, toda rotina segue `tools/PUBLICAR.md`: faz a ponte com o Radar, exporta o banco, roda
   `tools/montar_site.py` e dá `git push` em `main`. O GitHub Pages publica o site estático.

## 3. Calendário das rotinas

| Rotina | Quando (hora do Rio) | Roteiro | O que grava no artefato |
|---|---|---|---|
| Boletim da manhã | todo dia, 5h47 | `tools/BOLETIM.md` | `dias/AAAA-MM-DD` (7 a 10 notas, primeiras páginas, imprensa internacional) |
| Boletim da noite | todo dia, 17h47 | `tools/BOLETIM.md` | `dias/AAAA-MM-DD-noite` (4 a 7 notas) |
| Revista da semana | quinta, 8h23 | `tools/REVISTA.md` §2 | `semanas/<quinta>` (8 a 10 temas, como cada veículo cobriu) |
| Música do mês | dia 1, 14h12 | `tools/REVISTA.md` §3, `BRIEF_MUSICA.md` | `edicoes/AAAA-MM`, `itens/*`, `guias/*`, playlists no Spotify |
| Cinema do mês | dia 1, 15h12 | `tools/REVISTA.md` §4, `BRIEF_CINEMA.md` | `cine_edicoes`, `cine_itens`, `cine_guias` |
| Livros do mês | dia 1, 16h12 | `tools/REVISTA.md` §4, `BRIEF_LIVROS.md` | `livro_edicoes`, `livro_itens`, `livro_guias` |
| Complemento quinzenal | dia 15, 14h12 | `tools/REVISTA.md` §5 | lançamentos novos nas edições do mês |
| Melhores do ano | rodadas em dezembro | `tools/MELHORES.md` | `melhores/<ano>` (consenso das listas da crítica) |
| Pedidos sob demanda | ao clicar na página, e todo dia às 13h07 | `OBRA.md`, `CONSUMIDOS.md`, `AGENDA_LINK.md` | `obras/*`, `consumidos/*`, eventos no Radar |

As rotinas sob demanda são uma só (gatilho `trig_01TYuckSR2iLrUusQXDmsdEV`). A página dispara esse gatilho pelo conector
"Claude Code Remote" com um texto como `chave: <id>`, `consumido: <id>` ou `agenda: <id>`; se o disparo falhar, a rodada
diária das 13h07 atende. Teto de 5 pedidos por rodada.

## 4. O banco (coleções do artefato)

| Coleção | Conteúdo | Vai para o site? |
|---|---|---|
| `dias` | boletins diários (manhã e noite) | sim, últimos 15 dias |
| `semanas` | revista da semana | sim |
| `edicoes`, `itens`, `guias`, `cultura` | revista de música (edição, discos, guias) | sim, últimas 12 edições |
| `cine_edicoes`, `cine_itens`, `cine_guias` | revista de cinema | sim, últimas 12 edições |
| `livro_edicoes`, `livro_itens`, `livro_guias` | revista de livros | sim, últimas 12 edições |
| `leituras` | resumos próprios ("leituras limpas") de notícias e críticas, id = sha1 da URL | só as que algo publicado ainda aponta |
| `melhores` | edição especial de fim de ano | sim |
| `obras` | páginas de obra pedidas nos Melhores | sim |
| `consumidos` | a Estante (já vi / já li / já ouvi) | sim |
| `agenda` | `atual` (agenda vinda do Radar), `artistas` (ids Spotify/YouTube), `locais` (coordenadas) | sim |
| `agenda_pedidos` | links de eventos mandados pelo Fabio | **não** (só no artefato) |
| `perfil_leitor` | interesses tirados da Agenda, Gmail, Drive e Spotify | **não** |
| `data/users/<uid>/…` | estado pessoal (marcas, avaliações, comentários, segredos) | **nunca** |

Os itens se ligam à edição pelo campo `edicao`; a edição organiza a página pelo campo `layout` (seções e guias em
ordem). Capas são assets do artefato, referenciadas como `/_blob/<id de 32 hex>`.

## 5. A página (`pagina.html` e `index.html`)

Um único arquivo HTML com CSS e JavaScript embutidos (~390 KB), sem build. Ela roda em dois modos:

- **No claude.ai** (`window.claude.use("db")` existe): assina as coleções em tempo real (`onSnapshot`), grava as marcações
  do Fabio em `data/users/<uid>/estado`, aceita pedidos (página da obra, Estante, evento por link) e dispara a rotina
  sob demanda pelo conector MCP.
- **No GitHub Pages** (`iniciarEstatico`): baixa `data/revista.json` uma vez e guarda marcações no `localStorage` do
  navegador. Se o Fabio ligar o GitHub na página (repositório + token pessoal, guardados só no navegador em `fo-gh`),
  ela também lê e grava `estado.json` no repositório privado `faixa-oculta-estado`, pela API de conteúdo do GitHub.

Abas: hoje, semana, música, filmes, livros, melhores do ano, estante, agenda, diário, arquivo. Players: YouTube Music
(principal, pelo `youtube_list` de cada disco), Spotify (reserva), Apple Music só como link; filmes e séries ganham
botões para Stremio e Trakt.

`index.html` é `pagina.html` com o esqueleto `<!doctype html>…<head>…</head><body>` em volta, colocado por
`montar_site.py`. Mudança de visual se faz em `pagina.html` (e no artefato), nunca só em `index.html`.

## 6. Publicação passo a passo (`tools/PUBLICAR.md`)

1. Pasta temporária `$T`; clona este repositório em `$T/site`.
2. **Ponte com o Radar.** Exporta as coleções do Radar e o estado do Fabio (artefato + `estado.json` do repo privado,
   juntados por `juntar_estado.py`), roda `sync_radar.py` e grava de volta:
   `agenda/atual` na revista; `retorno`, `idas`, `notas` no Radar (só o que o Fabio digitou, nunca por conta própria);
   ids de artistas no Spotify e YouTube em `agenda/artistas`; coordenadas novas em `agenda/locais`.
3. **Exporta o banco** da revista para `$T/dump/<coleção>/<id>.json` (os `dias` só os 60 mais recentes).
4. **Capas**: copia `capas/` atual para `$T/assets` e acrescenta as novas da rodada.
5. **Monta**: `python3 -I tools/montar_site.py --dump "$T/dump" --assets "$T/assets"`.
6. Se faltarem capas (saída 2, lista `FALTANDO`), baixa os assets do artefato e repete. Se a verificação falhar (saída 3,
   "NAO PUBLIQUE"), não faz commit.
7. `git add -A`, commit ("Boletim da noite de 18/12"), `git push`, e confere o `revista.json` publicado.

### O que `montar_site.py` faz

1. Lê o dump inteiro num só objeto `{coleção: {id: documento}}`.
2. **Recorta** (`recortar`): fica só com os boletins dos últimos `--dias` (15) e as últimas `--meses` (12) edições de
   cada revista, com os itens e guias delas. Uma leitura fica enquanto algo publicado aponta para a URL dela (notícia)
   ou para o `ref` dela (crítica).
3. Acha todos os ids de capa citados, copia de `--assets` para `capas/<id>.jpg` e troca `/_blob/<id>` por `capas/<id>.jpg`.
4. **Verifica** (`verificar`): JSON válido, `edicoes` e `dias` não vazios, toda capa citada existe no disco, `index.html`
   com `<body>` e mais de 10 KB. Falhou: sai com código 3 sem escrever nada.
5. Grava `data/revista.json` e `index.html` de forma atômica (arquivo temporário + `os.replace`) e `.nojekyll`.
6. Apaga de `capas/` as imagens que nada mais cita.

O artefato continua com tudo; o recorte vale só para a cópia pública.

## 7. Scripts em `tools/`

Todos rodam com `python3 -I` (modo isolado), só com a biblioteca padrão e `curl`; nenhum guarda chave no código.

| Script | Usado por | O que faz |
|---|---|---|
| `montar_site.py` | PUBLICAR | monta o site estático a partir do dump (seção 6) |
| `sync_radar.py` | PUBLICAR 3c | ponte de duas mãos com o Radar: gera `agenda_atual.json` (menos de 230 KB) e os arquivos de retorno, idas, notas e artistas sem id |
| `juntar_estado.py` | PUBLICAR 3b2 | junta o estado do artefato e o do repo privado, chave a chave; o carimbo mais novo vence |
| `leituras.py` | LEITURAS | gera um JSON por leitura limpa (id = 16 hex do sha1 da URL normalizada) e avisa resumo longo ou citação de 15+ palavras |
| `capas_dia.py` | BOLETIM 3b | acha as primeiras páginas do dia de sete jornais no vercapas.com.br (só para transcrever a manchete; não publica a imagem) |
| `imprensa_mundo.py` | BOLETIM 3c | lê a página inicial de 30 jornais estrangeiros e lista as chamadas; página bloqueada vai para `sem_acesso.json` |
| `capas_obras.py` | REVISTA §1 | pôsteres e capas de livros: TMDB → Wikipedia → iTunes → trailer (filmes); iTunes → Open Library → Google Books (livros) |
| `chave_tmdb.py` | REVISTA §1 | testa a chave do TMDB que o Fabio colou na página e a instala em `~/.tmdb_key` (permissão 600), sem imprimi-la |
| `trakt_links.py` | REVISTA §4 | monta o link do Trakt de cada filme e série via TMDB e lista só o que mudou |
| `melhores.py` | MELHORES | consenso das listas de melhores do ano (1º lugar = 20 pontos … 20º = 1; lista sem ranking = 10) |

## 8. Roteiros em `tools/` (as instruções das rotinas)

| Roteiro | Para quê |
|---|---|
| `BOLETIM.md` | boletim da manhã e da noite: apuração, formato das notas, primeiras páginas, imprensa internacional |
| `REVISTA.md` | revista da semana, edições mensais, tema do mês, capas e players, aprofundamento |
| `BRIEF_MUSICA.md`, `BRIEF_CINEMA.md`, `BRIEF_LIVROS.md` | gosto do leitor, voz e campos de cada item |
| `LEITURAS.md` | formato e regras das leituras limpas (paráfrase, sem reproduzir texto) |
| `MELHORES.md`, `OBRA.md` | edição de melhores do ano e a página de cada obra |
| `CONSUMIDOS.md` | painel da Estante para o que foi visto, lido e ouvido |
| `AGENDA_LINK.md` | link de evento mandado pelo Fabio vira cartão na agenda |
| `PUBLICAR.md` | passo final comum a todas as rotinas |

Regras que valem para todas: a fonte de verdade é o artefato; nada inventado (o que não se confirmou em página aberta
fica de fora); site bloqueado não se contorna; paráfrase sempre; gravar com `if_version` em documento que já existe;
nunca escrever em `data/users/` nem criar idas, notas ou perfil do Radar por conta própria.

## 9. Pontos de atenção

- **Tamanho do histórico.** `data/revista.json` é regravado inteiro a cada publicação (hoje ~5 MB; `leituras` é cerca de um terço e `dias` quase um quinto), e cada versão fica no `.git`. O recorte de 15 dias e 12 edições segura o crescimento do arquivo, mas não
  o do histórico.
- **Site público.** O repositório e o Pages são públicos. Por isso fotos pessoais do diário, `agenda_pedidos`,
  `perfil_leitor` e `data/users` ficam de fora. `consumidos` vai para o site e pode levar comentários e notas pessoais
  da Estante: vale decidir se deve continuar assim.
- **Contato no User-Agent.** `tools/capas_obras.py` envia um e-mail de contato no User-Agent (pedido de etiqueta da API da
  Wikipedia); como o repositório é público, esse e-mail fica visível.
- **Sem testes nem CI.** O único workflow é o deploy padrão do Pages; a única proteção é a verificação do
  `montar_site.py` (saída 3).
