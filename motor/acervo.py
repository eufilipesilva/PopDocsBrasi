"""Acervo: acha e baixa imagens livres no Wikimedia Commons, já com legenda, ano, crédito e licença.

uso:  python motor/acervo.py cat "Machado de Assis" "Lei Áurea"         lista o que há em cada categoria (o jeito que mais acha)
      python motor/acervo.py busca "José de Alencar"                    categorias e arquivos com esse nome
      python motor/acervo.py pega videos/<slug> [pedido.json] [pasta]   baixa para img/<pasta>/ o "arquivo" de cada imagem do imagens.json
                                                                        (ou de um pedido {"chave": "Nome do arquivo.jpg", ...})
      python motor/acervo.py folha videos/<slug> [pasta] saida.jpg      folha com as imagens baixadas, para escolher
      python motor/acervo.py capa videos/<slug> <chave> [tamanho]       põe a imagem na miniatura oficial (tamanho da letra: 150; 126 com título longo)

Só entra domínio público, CC0, CC BY, CC BY-SA e a Licence Ouverte francesa (vale como CC BY). O que não for livre é recusado, com o motivo.
Cada imagem baixada ganha uma ficha em img/<pasta>/acervo.json (legenda, ano, crédito, licença, endereço). A legenda sai do título do
arquivo e precisa ser revista: quem escreve o título no Commons nem sempre acerta.
O site limita os pedidos: um por vez, com pausa, e espera o tempo que ele mandar. Rode um só acervo.py de cada vez.
"""
import html, json, os, re, shutil, sys, time, urllib.error, urllib.parse, urllib.request
UA = {"User-Agent": "pesquisa-imagens/1.0"}
API = "https://commons.wikimedia.org/w/api.php?"
PAUSA, MAIOR = 12.0, 3840        # com 5 s o site mandava parar 10 minutos a cada 25 arquivos
LIVRES = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by(-sa)?[ -]\d|cc[ -]by(-sa)?$|no restrictions|no known copyright|licence ouverte|open licence)", re.I)
_ult = [0.0]


def pede(url, tenta=5):
    """um pedido por vez, com pausa; se o site disser "calma" (429), espera e tenta de novo"""
    for n in range(tenta):
        time.sleep(max(0, _ult[0] + PAUSA - time.time())); _ult[0] = time.time()
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or n == tenta - 1: raise
            t = int(e.headers.get("Retry-After") or 0) or 20 * (n + 1)
            if t > 900: raise SystemExit(f"o site pediu uma pausa de {t // 60} minutos; rode de novo depois, o que já baixou fica guardado")
            print(f"   (o site pediu calma: {t} s)", file=sys.stderr, flush=True); time.sleep(t + 1); _ult[0] = time.time()
        except (urllib.error.URLError, TimeoutError):
            if n == tenta - 1: raise
            time.sleep(5)


def api(**k):
    """a busca do Commons às vezes responde "ocupado, tente depois" sem dar erro: espera e pergunta de novo"""
    for n in range(6):
        r = json.loads(pede(API + urllib.parse.urlencode({"format": "json", "action": "query", **k}))); e = r.get("error")
        if not e: return r
        if not re.search("busy|ratelimit|maxlag|readonly", e["code"]) or n == 5: raise SystemExit(f'o Commons respondeu: {e["info"][:160]}')
        time.sleep(6 * (n + 1))
def limpa(s): return re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", s or ""))).strip()


def categoria(nome, n=80):
    """[(título, largura, altura)] dos arquivos e os nomes das subcategorias"""
    P = api(generator="categorymembers", gcmtitle="Category:" + nome, gcmtype="file|subcat", gcmlimit=n, prop="imageinfo", iiprop="size").get("query", {}).get("pages", {}).values(); A, S = [], []
    for p in P:
        t = p["title"]
        if t.startswith("Category:"): S.append(t[9:])
        elif re.search(r"\.(jpe?g|png|tiff?|pdf|djvu)$", t, re.I): i = p.get("imageinfo", [{}])[0]; A.append((t[5:], i.get("width", 0), i.get("height", 0)))
    return sorted(A, key=lambda x: -x[1] * x[2]), S


def busca(termo):
    q = lambda ns: [x["title"].split(":", 1)[1] for x in api(list="search", srsearch=termo, srnamespace=ns, srlimit=15)["query"]["search"]]; return q(14), q(6)


def ano(m):
    """ano da imagem a partir do campo de data do Commons, do jeito que vai para a tela"""
    s = limpa(m.get("DateTimeOriginal", {}).get("value", "")); s = re.split(r"\bdate QS\b", s)[0].strip(); y = re.findall(r"\b(1[4-9]\d\d|20\d\d)\b", s)
    if re.search(r"\b(between|entre)\b", s, re.I) and len(y) >= 2: return f"c. {y[0]}-{y[1][2:]}" if y[0][:2] == y[1][:2] else f"c. {y[0]}-{y[1]}"
    if re.search(r"\b(before|antes)\b", s, re.I) and y: return f"antes de {y[0]}"
    if y: return ("c. " if re.search(r"\b(circa|c\.|about|cerca)\b|\d0s\b", s, re.I) else "") + y[0]
    k = re.search(r"(\d\d)(?:st|nd|rd|th) century", s); return f"século {dict(zip(range(15, 22), 'XV XVI XVII XVIII XIX XX XXI'.split())).get(int(k[1]), k[1])}" if k else "sem data"


def autor(a):
    """o nome de quem fez a imagem, limpo para caber na tarja: sem site, sem datas de vida, sem "Photograph by" """
    a = re.sub(r"\b(Unknown author|Unknown|Unstated|Not stated|Anonymous|Anonyme)( \1)?\b", "autor desconhecido", limpa(a) or "autor desconhecido", flags=re.I); a = re.sub(r"^autor desconhecido\s*(?:or not provided|\(?or\)? unknown).*", "autor desconhecido", a, flags=re.I); a = re.sub(r"^(?:photograph(?:ed)? by|photo by|foto:|photo:)\s*", "", a, flags=re.I)
    if "IMS" in a: return "acervo Instituto Moreira Salles"
    a = re.sub(r"\(\s*(?:www\.|https?://)[^)]*\)|\((?:c\. )?\d{4}\s*[-–]\s*\d{4}\)|\((?:ayant droit|agence de presse)[^)]*\)|\.?\s*Agence photographique \(comm.*$", "", a, flags=re.I); a = re.sub(r"\s+from [A-ZÀ-Ý].*$", "", re.sub(r"^various$", "vários autores", a.strip(" .,;"), flags=re.I)); a = re.sub(r"\s+", " ", a).strip(" .,;")
    a = re.sub(r"\s+at (?:the )?(?:[\w-]+ )?wikipedia\b.*$", "", a, flags=re.I)      # "Fulano at Serbian Wikipedia": o nome da pessoa é "Fulano"
    if a.isupper() and len(a) > 8: a = a.title()
    return a if len(a) <= 70 else a[:70].rsplit(" ", 1)[0]


def ficha(p):
    """legenda, ano, crédito e licença de um arquivo, prontos para a tarja; None se não for livre"""
    i = p["imageinfo"][0]; m = i["extmetadata"]; g = lambda k: limpa(m.get(k, {}).get("value", "")); lic = g("LicenseShortName"); a = autor(g("Artist"))
    return {"cap": re.sub(r"\s*\((?:[^)]*\d{3}[^)]*)\)", "", re.sub(r"\.\w+$", "", p["title"][5:])).replace("_", " ")[:90], "date": ano(m), "credit": f"{a} / Wikimedia Commons · " + ("domínio público" if re.match(r"public|pd|no ", lic, re.I) else lic), "license": lic, "source": i["descriptionurl"], "pagina": p.get("pageid"), "obs": g("ImageDescription")[:300]}, bool(LIVRES.match(lic))


def pega(E, pedido, pasta="acervo"):
    """baixa as imagens pedidas; pula as que já estão lá"""
    import cv2, numpy as np
    d = f"{E}/img/{pasta}"; os.makedirs(d, exist_ok=True); arq = f"{d}/acervo.json"; F = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}; L = {k: v for k, v in pedido.items() if not (k in F and os.path.exists(f"{d}/{k}.jpg"))}
    for k in list(L):                                             # o mesmo arquivo com outra chave (um recorte diferente): copia, não baixa de novo
        o = next((x for x, f in F.items() if f.get("file") == L[k] and os.path.exists(f"{d}/{x}.jpg")), None)
        if o: shutil.copyfile(f"{d}/{o}.jpg", f"{d}/{k}.jpg"); F[k] = dict(F[o]); L.pop(k); json.dump(F, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"  {k}: mesma imagem de {o}", flush=True)
    ks = list(L)
    for b in range(0, len(ks), 20):
        q = api(titles="|".join("File:" + re.sub(r"#\d+$", "", L[k]) for k in ks[b:b + 20]), prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=MAIOR)["query"]; de = {x["to"]: x["from"] for x in q.get("normalized", [])}; P = {}
        for p in q["pages"].values(): P[p["title"][5:]] = P[de.get(p["title"], p["title"])[5:]] = p
        for k in ks[b:b + 20]:
            t, _, pag = L[k].partition("#"); p = P.get(t)
            if not p or "imageinfo" not in p: print(f"  ! {k}: não existe no Commons: {t}", flush=True); continue
            f, livre = ficha(p)
            if not livre: print(f"  ! {k}: licença não aceita ({f['license']})", flush=True); continue
            i = p["imageinfo"][0]; u = i.get("thumburl") or i["url"]
            if pag: u = re.sub(r"/page\d+-", f"/page{pag}-", u)      # "Livro.pdf#12" = página 12
            try: im = cv2.imdecode(np.frombuffer(pede(u), np.uint8), 1)
            except urllib.error.HTTPError as e: print(f"  ! {k}: {e}", flush=True); continue
            if im is None: print(f"  ! {k}: não abriu", flush=True); continue
            cv2.imencode(".jpg", im, [1, 93])[1].tofile(f"{d}/{k}.jpg"); F[k] = {**f, "file": L[k], "larg": im.shape[1], "alt": im.shape[0]}; json.dump(F, open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"  {k}: {im.shape[1]}x{im.shape[0]} · {f['date']} · {f['license']} · {f['cap'][:60]}", flush=True)
    return F


def capa(E, k, tam=None, nome=None):
    """põe a imagem k do acervo na miniatura oficial: copia para img/capa_<slug>.jpg, dá a ficha dela e troca o video.json"""
    v = json.load(open(f"{E}/video.json", encoding="utf-8")); c = nome or "capa_" + v["slug"]; F = json.load(open(f"{E}/img/acervo/acervo.json", encoding="utf-8")); q = f"{E}/fotos.json"; A = json.load(open(q, encoding="utf-8")) if os.path.exists(q) else {}
    shutil.copyfile(f"{E}/img/acervo/{k}.jpg", f"{E}/img/{c}.jpg"); f = F[k]; A[c] = {**{x: f[x] for x in ("credit", "license", "source", "file", "cap", "date") if x in f}}; v["thumb"]["photo"] = c
    if tam: v["thumb"]["size"] = int(tam)
    json.dump(A, open(q, "w", encoding="utf-8"), ensure_ascii=False, indent=1); json.dump(v, open(f"{E}/video.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"  miniatura: {k} (letra {v['thumb']['size']})")


def folha(E, pasta, saida, col=5):
    import cv2, glob, numpy as np
    L = []
    for f in sorted(glob.glob(f"{E}/img/{pasta}/*.jpg")):
        a = cv2.imdecode(np.fromfile(f, np.uint8), 1); h, w = a.shape[:2]; k = min(480 / w, 330 / h); b = np.zeros((360, 480, 3), np.uint8); r = cv2.resize(a, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA); b[:r.shape[0], :r.shape[1]] = r; cv2.putText(b, f"{os.path.basename(f)[:-4]} {w}x{h}", (4, 352), 0, .5, (80, 220, 255), 1, cv2.LINE_AA); L.append(b)
    while len(L) % col: L.append(np.zeros_like(L[0]))
    cv2.imencode(".jpg", np.vstack([np.hstack(L[i:i + col]) for i in range(0, len(L), col)]), [1, 86])[1].tofile(saida); print("folha:", saida)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: import subprocess; sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    a = sys.argv[1:]
    if a[0] == "cat":
        for c in a[1:]:
            try: A, S = categoria(c)
            except urllib.error.HTTPError as e: print(f"## {c}: {e}", flush=True); continue
            print(f"## {c}: {len(A)} imagens" + (f" · dentro dela: {' | '.join(S)}" if S else ""), *[f"   {t[:118]}  {w}x{h}" for t, w, h in A], sep="\n", flush=True)
    elif a[0] == "busca":
        for t in a[1:]:
            try: C, F = busca(t)
            except SystemExit as e: print(f"## {t}: {e}", flush=True); continue
            print(f"## {t}\n  categorias: {' | '.join(C)}\n  arquivos: " + "\n            ".join(F), flush=True)
    elif a[0] == "pega": P = json.load(open(a[2] if len(a) > 2 else f"{a[1]}/imagens.json", encoding="utf-8")); pega(a[1], {k: v if isinstance(v, str) else v["arquivo"] for k, v in P.items() if isinstance(v, str) or v.get("arquivo") and v.get("usa") is not False}, *a[3:4])
    elif a[0] == "folha": folha(a[1], a[2] if len(a) > 3 else "acervo", a[-1])
    elif a[0] == "capa": capa(a[1], *a[2:4])
