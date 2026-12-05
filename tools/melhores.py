"""Consenso das listas de melhores do ano (edição especial da Faixa Oculta).

uso: python3 -I tools/melhores.py <listas.json> [<listas.json> ...] [--top N] [--saida ranking.json]

Cada arquivo traz {"listas": [{id, area, status, top: [{pos, titulo, autor, chave}]}]}.
Só entram listas com status "publicada" e que não tenham "tipo": "cancoes" (listas de canções, como a da Paste,
são registradas no documento mas ficam fora da pontuação de álbuns). A mesma obra em listas diferentes precisa da mesma "chave"
(slug do título + "--" + slug do autor; o script também junta chaves iguais depois de normalizar).

Pontuação (simples e explícita, para o texto "Como lemos as listas"):
- lista ranqueada: 1º lugar vale 20 pontos, 2º vale 19 ... 20º vale 1; abaixo do 20º vale 1.
- lista sem ranking (ordem alfabética, seleção sem posições): 10 pontos para cada obra. Uma lista com
  posições só dentro de categorias (ex.: Quatro Cinco Um) leva "ranqueada": false e também vale 10.
Ordem: pontos; empate, mais listas; depois a melhor posição.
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


def main():
    args = sys.argv[1:]
    top, saida, arqs = 15, None, []
    i = 0
    while i < len(args):
        if args[i] == "--top":
            top = int(args[i + 1]); i += 2
        elif args[i] == "--saida":
            saida = args[i + 1]; i += 2
        else:
            arqs.append(args[i]); i += 1
    listas = []
    for f in arqs:
        listas += json.load(open(f, encoding="utf-8")).get("listas", [])
    por_area = {}
    for l in listas:
        if l.get("status") != "publicada" or l.get("tipo") == "cancoes":
            continue
        area = por_area.setdefault(l.get("area"), {})
        for t in l.get("top", []):
            k = norm(t.get("chave") or f"{t.get('titulo')}--{t.get('autor')}")
            o = area.setdefault(k, {"chave": k, "titulo": t.get("titulo"), "autor": t.get("autor"), "pontos": 0, "listas": []})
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
        out[area] = r
        print(f"== {area}: {len(r)} obras em {sum(1 for l in listas if l.get('area') == area and l.get('status') == 'publicada' and l.get('tipo') != 'cancoes')} listas")
        for n, o in enumerate(r[:top], 1):
            ls = ", ".join(f"{x['lista']}{' ' + str(x['pos']) + 'º' if x.get('pos') else ''}" for x in o["listas"])
            print(f"{n:2d}. {o['pontos']:3d} pts  {o['titulo']} ({o['autor']})  [{ls}]")
    if saida:
        json.dump(out, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
