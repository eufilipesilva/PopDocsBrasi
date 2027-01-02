"""Fontes: abre cada fonte do roteiro, confirma que o trecho citado está mesmo na página e recusa a Wikipédia.

uso:  python motor/fontes.py videos/<slug>             confere todas as frases (as páginas ficam guardadas: a segunda vez é imediata)
      python motor/fontes.py videos/<slug> --de-novo   baixa as páginas outra vez
      python motor/fontes.py videos/<slug> --tudo      mostra também o que está certo

REGRA DO CANAL (Filipe, 26/12/2026): a Wikipédia não é fonte de texto nem de roteiro. Ela serve só de pista para chegar à fonte original.
Fica de fora da regra o Wikimedia Commons, que é o acervo de onde vêm as fotos livres e continua no crédito delas.

DEFEITO (!!)  frase, texto na tela ou lista de fontes apoiada em site recusado; trecho citado que não está na página
AVISO  ( .)   página que não abre sozinha (abra no navegador e confira); fonte citada sem trecho entre aspas
Sai com código 1 se houver defeito. Não gasta crédito e não muda nenhum arquivo do dossiê.
"""
import concurrent.futures as cf, gzip, hashlib, html, io, json, os, re, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
RECUSADOS = re.compile(r"wikip[ée]dia|wiki2|wikiwand|dbpedia|fandom\.com|brainly|recantodasletras", re.I)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.7"}


def guarda():
    from comum import work_dir
    d = os.path.join(os.path.dirname(work_dir("x")), "fontes"); os.makedirs(d, exist_ok=True); return d


def seco(s): return re.sub(r"[\W_]+", "", "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c)))      # só letras e números: espaço, acento, aspas e hífen de fim de linha não contam


def baixa(url):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60); b = r.read()
        if r.headers.get("Content-Encoding", "") in ("br", "zstd"): raise OSError("compactada")
        return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b, r.headers.get("Content-Type", "")
    except urllib.error.HTTPError: raise
    except Exception:       # alguns sites do governo usam uma conexão antiga, que só o curl do Windows aceita
        r = subprocess.run(["curl", "-sS", "-L", "-f", "--compressed", "-m", "60", "-A", UA["User-Agent"], url], capture_output=True)
        if r.returncode: raise OSError(r.stderr.decode("utf8", "replace").strip()[-90:])
        return r.stdout, ""


def texto(url, de_novo=False):
    """(texto da página ou do PDF, motivo de não ter aberto)"""
    u = url.split("#")[0]; a = os.path.join(guarda(), hashlib.md5(u.encode()).hexdigest()[:16] + ".txt")
    if os.path.exists(a) and not de_novo: return open(a, encoding="utf-8").read(), ""
    try: b, tp = baixa(u)
    except Exception as e: return "", str(e)[:90]
    if b[:5] == b"%PDF-" or "pdf" in tp:
        import logging, pypdf
        logging.getLogger("pypdf").setLevel(logging.ERROR); t = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(b)).pages)
        if len(t) < 200: return "", "PDF só com imagem, sem texto para procurar"
    elif b.lstrip()[:1] in (b"{", b"["):      # página servida como dados
        t = html.unescape(re.sub(r"<[^>]+>", " ", json.dumps(json.loads(b), ensure_ascii=False).replace("\\n", " ").replace('\\"', '"')))
    else:
        m = re.search(rb"charset=[\"']?([\w-]+)", b[:4000]); t = b.decode(m[1].decode() if m else "utf8", "replace")
        t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", t)))
    if t.count("\ufffd") > len(t) * .02: return "", "a página veio ilegível"
    if len(seco(t)) < 300: return "", "a página abriu sem texto (é montada pelo navegador)"
    open(a, "w", encoding="utf-8").write(t); return t, ""


def citacoes(trecho, chaves):
    """'ALMA: "um"; "dois". GEH: "três [...] quatro"' -> [("ALMA", ["um", "dois"]), ("GEH", ["três", "quatro"])]"""
    ps = re.split(r"(?:^|(?<=[\s.\"”]))(" + "|".join(sorted(map(re.escape, chaves), key=len, reverse=True)) + r"):\s*", trecho); L = []
    for k, t in zip(ps[1::2], ps[2::2]):
        q = [x for p in re.split(r"[\"”]\s*;\s*[\"“]", t) for x in re.split(r"\[\s*(?:\.\.\.|…)\s*\]", p)] if re.match(r"\s*[\"“]", t) else re.findall(r"[\"“](.+?)[\"”]", t); L.append((k, [x.strip(" \"“”.;") for x in q if len(seco(x)) > 5]))
    return L


def acha(q, P):
    """o trecho está na página? Se não estiver inteiro, vale o que está entre aspas dentro dele: '"casou com Carolina" (1869)' traz uma nota no meio"""
    return seco(q) in P or (len(ps := re.split(r"[\"“”]", q)) > 1 and all(seco(x) in P for x in ps[::2] if len(seco(x)) > 5))


def confere(E, de_novo=False):
    """[(gravidade 2 defeito / 1 aviso / 0 certo, onde, o que há)] e a contagem de trechos encontrados"""
    import dossie
    M = dossie.ler(E); R = []; vistas = {}; F = M.F; usa = set(); frases = []
    for i, (s, fr) in enumerate(M.R):
        frases += [(f"cena {i + 1}", x) for x in fr]; tela = " ".join(str(s.get(k, "")) for k in ("src", "sub", "cap", "who"))
        if RECUSADOS.search(tela): R.append((2, f"cena {i + 1}", f'a tela mostra "{s.get("src") or tela}"'))
    for sh in M.S:
        for fr, fotos in sh["partes"]:
            frases += [(f'Short {sh["nome"]}', x) for x in fr]; tela = " ".join(str(a.get("src", "")) for a in fotos if isinstance(a, dict))
            if RECUSADOS.search(tela): R.append((2, f'Short {sh["nome"]}', f'a tela mostra "{tela.strip()}"'))
    frases += [(f'Short {d["nome"]}', x) for d in (M.SEMANA or {}).get("shorts", []) for x in d.get("fala", [d["abre"]])]
    ruim = {k for k, (n, u) in F.items() if RECUSADOS.search(n) or RECUSADOS.search(urllib.parse.urlparse(u).netloc)}; usa = {k for _, x in frases for k in x["fontes"]} - ruim
    porsite = {}
    for u in {F[k][1].split("#")[0] for k in usa}: porsite.setdefault(urllib.parse.urlparse(u).netloc, []).append(u)
    def site(us):                    # um pedido por vez em cada site
        r = {}
        for n, u in enumerate(us): r[u] = texto(u, de_novo); time.sleep(.4 if n + 1 < len(us) and de_novo else 0)
        return r
    with cf.ThreadPoolExecutor(8) as ex: pag = {u: v for r in ex.map(site, porsite.values()) for u, v in r.items()}
    P = {k: (seco(pag[F[k][1].split("#")[0]][0]), pag[F[k][1].split("#")[0]][1]) for k in usa}; certos = 0
    for onde, x in frases:
        if x["frase"] in vistas: continue
        vistas[x["frase"]] = 1; curta = x["frase"] if len(x["frase"]) < 78 else x["frase"][:75] + "…"; boas = [k for k in x["fontes"] if k not in ruim]
        if len(boas) < len(x["fontes"]): R.append((2, onde, f'"{curta}" se apoia em {", ".join(F[k][0] for k in x["fontes"] if k in ruim)}' + ("" if boas else " e não tem outra fonte")))
        achou = 0; citadas = set()
        for k, qs in citacoes(x["trecho"], F):
            citadas.add(k)
            if k in ruim: continue
            if k not in P: t = texto(F[k][1], de_novo); P[k] = (seco(t[0]), t[1])
            if P[k][1]: continue
            falta = [q for q in qs if not acha(q, P[k][0])]; achou += len(qs) - len(falta); certos += len(qs) - len(falta); R += [(2, onde, f'{k}: não achei na página o trecho "{q[:110]}"') for q in falta]
            if not qs: R.append((1, onde, f'"{curta}": {k} aparece sem trecho entre aspas'))
        R += [(1, onde, f'"{curta}": {k} é citada sem trecho') for k in boas if k not in citadas and x["trecho"] and not achou]
        if x["acha"] and boas and boas[0] in P and not P[boas[0]][1] and seco(x["acha"]) not in P[boas[0]][0]:
            onde2 = next((k for k in boas[1:] if seco(x["acha"]) in P[k][0]), None); R.append((1 if onde2 else 2, onde, f'o link de "{curta}" abre {boas[0]}, mas o destaque "{x["acha"][:60]}" está ' + (f"em {onde2}: ponha {onde2} primeiro" if onde2 else "fora das páginas citadas")))
    R += [(1, "página", f"{F[k][0]} não abre sozinha ({P[k][1]}): abra no navegador e confira · {F[k][1]}") for k in sorted(P) if P[k][1]]
    R += [(2, "lista", f"{F[k][0]} está na lista de fontes do roteiro e sairia nos textos do YouTube") for k in sorted(ruim)]
    return sorted(R, key=lambda r: -r[0]), certos, len(P), len(vistas)


def mostra(E, de_novo=False):
    """imprime e devolve quantos defeitos há"""
    R, certos, n, fr = confere(E, de_novo); [print(f'   {"!!" if g > 1 else " ."} {o}: {s}') for g, o, s in R]; d = sum(g > 1 for g, _, _ in R)
    print(f"   {fr} frases, {n} fontes, {certos} trechos encontrados na página original · {d} defeitos e {len(R) - d} avisos"); return d


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    sys.exit(1 if mostra(sys.argv[1].rstrip("/\\"), "--de-novo" in sys.argv) else 0)
