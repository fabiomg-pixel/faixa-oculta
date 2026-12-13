"""Consenso das listas de melhores do ano (edição especial da Faixa Oculta).

uso: python3 -I tools/melhores.py <listas.json> [<listas.json> ...] [--top N] [--saida ranking.json]
                                  [--conjunto principais|ampliado]

Cada arquivo traz {"listas": [{id, area, status, top: [{pos, titulo, autor, chave}]}]}.
Só entram listas com status "publicada" e que não tenham "tipo": "cancoes" (listas de canções, como a da Paste,
são registradas no documento mas ficam fora da pontuação de álbuns). A mesma obra em listas diferentes precisa da mesma "chave"
(slug do título + "--" + slug do autor; o script também junta chaves iguais depois de normalizar).

Pontuação (simples e explícita, para o texto "Como lemos as listas"):
- lista ranqueada: 1º lugar vale 20 pontos, 2º vale 19 ... 20º vale 1; abaixo do 20º vale 1.
- lista sem ranking (ordem alfabética, seleção sem posições): 10 pontos para cada obra. Uma lista com
  posições só dentro de categorias (ex.: Quatro Cinco Um) leva "ranqueada": false e também vale 10.
Ordem: pontos; empate, mais listas; depois a melhor posição.

Duas camadas de listas (campo "camada" de cada lista; sem o campo, vale "principal"):
- --conjunto principais (padrão): só as listas principais, com a pontuação acima, exatamente como sempre foi.
- --conjunto ampliado: principais + complementares, com pontuação normalizada pelo tamanho da lista, para que uma lista de
  100 discos e uma de 10 pesem parecido. Lista ranqueada: pontos = 1 - (pos - 1) / N, onde N = "tamanho" da lista
  (o total publicado; se faltar, o número de obras em "top"); 1º vale 1, o último vale 1/N. Posição maior que N vale 1/N.
  Lista sem ranking (ou com posições só dentro de categorias, "pos_por_categoria": true, ou "ranqueada": false): todas as
  obras valem o mesmo, a média de uma lista ranqueada do mesmo tamanho, (N + 1) / (2N). Ordem: soma de pontos; empate, mais
  listas; depois a melhor posição. Saem "pontos" (soma, 3 casas) e "n_listas".
Imprime o ranking por área e grava {area: [{chave, titulo, autor, pontos, n_listas, listas: [{lista, pos}]}]}.
"""
import json, re, sys, unicodedata


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def pontos(pos):
    if pos in (None, "", 0):
        return 10
    try:
        p = int(pos)
    except (TypeError, ValueError):
        return 10
    return max(1, 21 - p)


def pontos_ampliado(l, pos, n_top):
    """Pontuação normalizada pelo tamanho da lista (ver o texto no início do arquivo)."""
    n = int(l.get("tamanho") or n_top or 1)
    sem_ranking = l.get("ranqueada") is False or l.get("pos_por_categoria") or pos in (None, "", 0)
    if not sem_ranking:
        try:
            p = int(pos)
        except (TypeError, ValueError):
            sem_ranking = True
    if sem_ranking:
        return (n + 1) / (2 * n)
    return max(1.0, n - p + 1) / n if p <= n else 1.0 / n


def main():
    args = sys.argv[1:]
    top, saida, arqs, conjunto = 15, None, [], "principais"
    i = 0
    while i < len(args):
        if args[i] == "--top":
            top = int(args[i + 1]); i += 2
        elif args[i] == "--saida":
            saida = args[i + 1]; i += 2
        elif args[i] == "--conjunto":
            conjunto = args[i + 1]; i += 2
            if conjunto not in ("principais", "ampliado"):
                sys.exit("--conjunto: principais ou ampliado")
        else:
            arqs.append(args[i]); i += 1
    listas = []
    for f in arqs:
        listas += json.load(open(f, encoding="utf-8")).get("listas", [])
    por_area = {}
    for l in listas:
        if l.get("status") != "publicada" or l.get("tipo") == "cancoes":
            continue
        if conjunto == "principais" and l.get("camada", "principal") != "principal":
            continue
        area = por_area.setdefault(l.get("area"), {})
        for t in l.get("top", []):
            k = norm(t.get("chave") or f"{t.get('titulo')}--{t.get('autor')}")
            o = area.setdefault(k, {"chave": k, "titulo": t.get("titulo"), "autor": t.get("autor"), "pontos": 0, "listas": []})
            if conjunto == "ampliado":
                o["pontos"] += pontos_ampliado(l, t.get("pos"), len(l.get("top", [])))
            else:
                o["pontos"] += 10 if l.get("ranqueada") is False else pontos(t.get("pos"))
            o["listas"].append({"lista": l.get("id"), "pos": t.get("pos")})
    out = {}
    for area, obras in por_area.items():
        def melhor(o):
            ps = [int(x["pos"]) for x in o["listas"] if str(x.get("pos") or "").isdigit()]
            return min(ps) if ps else 99
        r = sorted(obras.values(), key=lambda o: (-o["pontos"], -len(o["listas"]), melhor(o)))
        for o in r:
            o["n_listas"] = len(o["listas"])
            if conjunto == "ampliado":
                o["pontos"] = round(o["pontos"], 3)
        out[area] = r
        usadas = sum(1 for l in listas if l.get('area') == area and l.get('status') == 'publicada' and l.get('tipo') != 'cancoes'
                     and (conjunto == "ampliado" or l.get("camada", "principal") == "principal"))
        print(f"== {area}{' (ampliado)' if conjunto == 'ampliado' else ''}: {len(r)} obras em {usadas} listas")
        for n, o in enumerate(r[:top], 1):
            ls = ", ".join(f"{x['lista']}{' ' + str(x['pos']) + 'º' if x.get('pos') else ''}" for x in o["listas"])
            pt = f"{o['pontos']:6.3f}" if conjunto == "ampliado" else f"{o['pontos']:3d}"
            print(f"{n:2d}. {pt} pts  {o['titulo']} ({o['autor']})  [{ls}]")
    if saida:
        json.dump(out, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
