"""Build the static GitHub Pages copy of Faixa Oculta from an export of the artifact database.

Usage:
  python3 -I tools/montar_site.py --dump DIR --assets DIR [--pagina faixa-oculta.html] [--saida .]

--dump    folder written by ArtifactData list with out_dir: DIR/<collection>/<doc_id>.json
          (collections: edicoes, itens, guias, semanas, cultura, dias). Never include data/users.
--assets  folder with the artifact's cover assets, one file per asset id (<id> or <id>.<ext>).
--pagina  the page source as published on claude.ai (no doctype; the skeleton is added here).
          Defaults to the existing pagina.html in the site root.
--saida   site root (default: current folder). Writes index.html, data/revista.json, capas/<id>.jpg.
--dias    how many days of daily bulletins (collection dias) the site keeps (default 15).
--meses   how many monthly editions (music, cinema, books) the site keeps (default 12).

The artifact keeps everything; only the public copy is trimmed. Items and guides of an edition that left
the window go with it, and a reading (leituras) stays only while something kept still links to it (url or ref).
Covers in capas/ that nothing references any more are deleted. Before writing, the output is checked
(valid JSON, required collections, every referenced cover on disk); if the check fails nothing is written,
the script exits 3 and the routine must not push.

Prints the asset ids referenced by the data but missing from --assets, so they can be fetched
(Artifact tool, action "read", path=<asset id>) and the script run again.
"""
import argparse, glob, json, os, re, shutil, sys, tempfile

COLECOES = ["edicoes", "itens", "guias", "semanas", "cultura", "dias", "melhores",
            "cine_edicoes", "cine_itens", "cine_guias", "livro_edicoes", "livro_itens", "livro_guias", "agenda", "leituras", "obras", "consumidos"]
SKELETON_HEAD = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<link rel="icon" type="image/svg+xml" href="icone.svg">
<link rel="icon" type="image/png" sizes="512x512" href="icone-512.png">
<link rel="apple-touch-icon" href="icone-180.png">
<meta name="theme-color" content="#F3EEE4">
<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px/1.4 system-ui,-apple-system,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>
</head>
<body>
"""
SKELETON_TAIL = "\n</body>\n</html>\n"

# Monthly editions and the collections whose documents belong to one of them (field "edicao").
FAMILIAS = {
    "edicoes": ["itens", "guias", "cultura"],
    "cine_edicoes": ["cine_itens", "cine_guias"],
    "livro_edicoes": ["livro_itens", "livro_guias"],
}
OBRIGATORIAS = ["edicoes", "dias"]
RE_CAPA = re.compile(r"capas/([0-9a-f]{32})\.jpg")


def url_chave(u):
    """Same key as urlChave() in pagina.html."""
    u = re.sub(r"[?#].*$", "", str(u or ""))
    u = re.sub(r"/+$", "", u)
    return re.sub(r"^https?://(www\.)?", "", u).lower()


def recortar(bundle, dias, meses):
    """Keep the last `dias` days of bulletins and the last `meses` monthly editions. Returns {col: removed}."""
    antes = {k: len(v) for k, v in bundle.items()}
    datas = sorted({str(d.get("data") or i)[:10] for i, d in bundle.get("dias", {}).items()}, reverse=True)[:dias]
    bundle["dias"] = {i: d for i, d in bundle.get("dias", {}).items() if str(d.get("data") or i)[:10] in datas}
    for ed, filhas in FAMILIAS.items():
        manter = set(sorted(bundle.get(ed, {}), reverse=True)[:meses])
        bundle[ed] = {i: d for i, d in bundle.get(ed, {}).items() if i in manter}
        for col in filhas:
            bundle[col] = {i: d for i, d in bundle.get(col, {}).items()
                           if not isinstance(d, dict) or not d.get("edicao") or d["edicao"] in manter}
    # Readings: keep a news piece while a kept bulletin, week or edition links to its url; a review while its ref survives.
    resto = json.dumps({k: v for k, v in bundle.items() if k != "leituras"}, ensure_ascii=False)
    urls = {url_chave(u) for u in re.findall(r'"(https?://[^"\s]+)"', resto)}
    def fica(l):
        if not isinstance(l, dict):
            return True
        ref = str(l.get("ref") or "")
        if ref:
            return ref in resto or ref.split("~")[0] in resto
        return url_chave(l.get("url")) in urls
    bundle["leituras"] = {i: l for i, l in bundle.get("leituras", {}).items() if fica(l)}
    return {k: antes[k] - len(v) for k, v in bundle.items() if antes.get(k, 0) != len(v)}


def verificar(txt, html, pasta_capas):
    """Problems that must stop the publication (empty list = ok)."""
    erros = []
    try:
        dados = json.loads(txt)
    except ValueError as e:
        return [f"revista.json invalido: {e}"]
    for col in OBRIGATORIAS:
        if not dados.get(col):
            erros.append(f"colecao vazia ou ausente: {col}")
    faltam = sorted({i for i in RE_CAPA.findall(txt) if not os.path.exists(os.path.join(pasta_capas, i + ".jpg"))})
    if faltam:
        erros.append(f"{len(faltam)} capas referenciadas sem arquivo: {' '.join(faltam[:10])}")
    if "<body>" not in html or len(html) < 10000:
        erros.append("index.html parece incompleto")
    return erros


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", required=True)
    ap.add_argument("--assets", required=True)
    ap.add_argument("--pagina")
    ap.add_argument("--saida", default=".")
    ap.add_argument("--dias", type=int, default=15)
    ap.add_argument("--meses", type=int, default=12)
    a = ap.parse_args()

    saida = os.path.abspath(a.saida)
    pagina = a.pagina or os.path.join(saida, "pagina.html")
    src = open(pagina, encoding="utf-8").read()
    if os.path.abspath(pagina) != os.path.join(saida, "pagina.html"):
        shutil.copy(pagina, os.path.join(saida, "pagina.html"))

    bundle = {}
    for col in COLECOES:
        bundle[col] = {}
        for f in sorted(glob.glob(os.path.join(a.dump, col, "*.json"))):
            doc = json.load(open(f, encoding="utf-8"))
            if isinstance(doc, dict) and "data" in doc and "version" in doc:
                doc = doc["data"]
            bundle[col][os.path.basename(f)[:-5]] = doc

    cortados = recortar(bundle, a.dias, a.meses)
    txt = json.dumps(bundle, ensure_ascii=False)
    ids = sorted(set(re.findall(r"(?:/_blob/|capas/)([0-9a-f]{32})", txt)))
    disponiveis = {}
    for f in os.listdir(a.assets):
        m = re.match(r"([0-9a-f]{32})", f)
        if m:
            disponiveis[m.group(1)] = os.path.join(a.assets, f)
    pasta_capas = os.path.join(saida, "capas")
    os.makedirs(pasta_capas, exist_ok=True)
    faltando = []
    for i in ids:
        if i in disponiveis:
            dst = os.path.join(pasta_capas, i + ".jpg")
            if os.path.abspath(disponiveis[i]) != os.path.abspath(dst):
                shutil.copy(disponiveis[i], dst)
        else:
            faltando.append(i)
    txt = re.sub(r"/_blob/([0-9a-f]{32})", r"capas/\1.jpg", txt)

    print("documentos:", {k: len(v) for k, v in bundle.items()}, "| capas:", len(ids) - len(faltando), "de", len(ids))
    if cortados:
        print(f"fora da janela ({a.dias} dias, {a.meses} meses):", cortados)
    if faltando:
        print("FALTANDO:", " ".join(faltando))
        sys.exit(2)

    html = SKELETON_HEAD + src + SKELETON_TAIL
    erros = verificar(txt, html, pasta_capas)
    if erros:
        print("NAO PUBLIQUE, a verificacao falhou:\n- " + "\n- ".join(erros))
        sys.exit(3)

    os.makedirs(os.path.join(saida, "data"), exist_ok=True)
    for nome, conteudo in ((os.path.join("data", "revista.json"), txt), ("index.html", html)):
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.join(saida, nome)))
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(conteudo)
        os.chmod(tmp, 0o644)
        os.replace(tmp, os.path.join(saida, nome))
    open(os.path.join(saida, ".nojekyll"), "w").close()

    usadas = set(ids)
    orfas = [f for f in os.listdir(pasta_capas) if re.fullmatch(r"[0-9a-f]{32}\.jpg", f) and f[:-4] not in usadas]
    for f in orfas:
        os.remove(os.path.join(pasta_capas, f))
    if orfas:
        print("capas sem uso removidas:", len(orfas))

if __name__ == "__main__":
    main()
