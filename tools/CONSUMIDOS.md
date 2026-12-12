# Estante: painel sob demanda para o que foi visto, lido e ouvido

A aba "Estante" da revista (artefato https://claude.ai/artifact/955jruTrT56VTc12DpqiPS) mostra a coleção `consumidos`.
Cada documento nasce de um botão "Já vi / Já li / Já ouvi" num item da revista (origem "revista", com `ref`) ou do
formulário "Adicionar algo de fora" (origem "externo"). Quando o item não tem painel, a página grava `estado` = "pedido"
e tenta disparar a rotina `trig_01TYuckSR2iLrUusQXDmsdEV` com o texto "consumido: <id>". A mesma rotina roda uma vez por
dia (13h07) e também cuida das páginas de obra (tools/OBRA.md). Este é o roteiro para os consumidos.

## Documento `consumidos/<id>`
```json
{ "tipo": "filme|serie|livro|quadrinhos|album|anime|outro", "titulo", "autor", "ano",
  "origem": "revista|externo", "ref": "(só origem revista)", "consumido_em": "AAAA-MM-DD",
  "comentario": "(opcional)", "nota": 1,
  "capa": "/_blob/<id> (opcional)",
  "estado": "pedido|pronto|sem-painel", "pedido_em": "ISO 8601", "atualizado": "AAAA-MM-DD",
  "painel": { "notas": [], "resenhas": [], "aprofundar": [] } }
```
Os campos `titulo`, `tipo`, `autor`, `ano`, `consumido_em`, `comentario` e `nota` são do Fabio: a rotina nunca os
altera, nem para corrigir grafia (uma dúvida sobre a obra vai no relatório). A rotina só escreve `painel`, `capa`,
`estado` e `atualizado`, com ArtifactData "update" e `if_version` da versão lida. Nunca apague um documento.

## Cada rodada
1. `git pull`. Liste `consumidos` (ArtifactData list, out_dir). Trabalhe só nos de `estado` = "pedido" (comece pelo id
   que veio em "consumido: <id>", se houver). Sem pedidos aqui e em `obras`: responda "Nenhum pedido." e encerre.
2. No máximo 5 pedidos por rodada, somando `obras` e `consumidos`; os demais ficam "pedido" para a próxima.
3. Identifique a obra pelos campos dele (título, autor, ano, tipo). Se houver mais de uma obra possível e os campos não
   bastarem para escolher sem dúvida, não escreva painel: mantenha "pedido" e diga no relatório qual dúvida ficou.
4. Monte o painel no mesmo formato do painel dos Melhores (tools/MELHORES.md):
   - `notas`: 3 a 6 (veículo ou agregador, nota como publicada, link da página que você abriu; nota vinda de Wikipédia ou
     outro agregador leva `via`);
   - `resenhas`: 3 a 5 de veículos diferentes (veículo, crítico, uma frase de paráfrase do argumento, no máximo uma
     citação de menos de 15 palavras, link), com veículos brasileiros quando houver;
   - `aprofundar`: 2 a 4 matérias (entrevista, ensaio, reportagem: título, veículo, tipo, link).
   Tudo de página lida nesta rodada; nada de memória. Link só se a página abriu. Não contorne bloqueios (403, captcha,
   "Client Challenge", paywall): use outra fonte. Nada de User-Agent falso. O que não se confirmar fica de fora.
5. Capa (opcional): discos pela busca do iTunes; filmes e séries pelo pôster oficial em página aberta (TMDB, distribuidora,
   Wikipédia); livros e quadrinhos pela página da editora brasileira. Nunca use tools/capas_obras.py e nunca ponha e-mail
   ou contato de ninguém em requisições. Suba com a ferramenta Artifact (publish com url, asset: true) e grave `capa`.
6. Grave: "update" com `painel`, `capa` (se houver), `estado` = "pronto", `atualizado` = hoje, com `if_version`.
7. Publique pelo tools/PUBLICAR.md partindo do data/revista.json do HEAD e trocando só a coleção `consumidos` (e `obras`,
   se a rodada também escreveu páginas de obra). Confira o diff por coleção e `grep -c '/tmp/claude' data/revista.json` = 0.
   Commit "Estante: painéis de <títulos>".
8. Relatório de uma linha: painéis feitos, pedidos que ficaram e por quê, hash do commit.
