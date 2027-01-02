"""Dados do Estúdio: em que etapa está cada dossiê, o roteiro com as fontes, as cenas, os textos e a programação do canal.

Só lê as pastas videos/<slug>/ e a pasta de trabalho. O que o Filipe decide no Estúdio fica em dois lugares:
  estudio/programacao.json      data, nome, pasta PUBLICAR, link e situação de cada dossiê (vai para o Git)
  videos/<slug>/estudio.json    aprovação das falas e das cenas, com os pedidos de mudança (vai para o Git; é o que a IA lê para corrigir)
"""
import datetime, glob, hashlib, json, os, re, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); MOTOR = os.path.join(RAIZ, "motor"); PASTA = os.path.dirname(RAIZ); sys.path.insert(0, MOTOR)
import dossie, publicar, regrava
from comum import work_dir
PROG = os.path.join(AQUI, "programacao.json"); ETAPAS = [("roteiro", "Roteiro"), ("voz", "Voz"), ("cenas", "Cenas"), ("longo", "Vídeo longo"), ("shorts", "Shorts"), ("pasta", "Pasta PUBLICAR"), ("ar", "No ar")]
RE_SLUG = re.compile(r"[a-z0-9][a-z0-9_-]{0,40}"); RE_NOME = re.compile(r"[a-z0-9][a-z0-9_-]{0,40}")


def J(f, p=None): return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else p
def grava(f, d):
    with open(f + ".parte", "w", encoding="utf-8", newline="\n") as a: json.dump(d, a, ensure_ascii=False, indent=1)
    os.replace(f + ".parte", f)
def quando(f): return os.path.getmtime(f) if os.path.exists(f) else 0
def hs(t): return hashlib.sha1(t.encode()).hexdigest()[:10]


def dossies(): return sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(f"{RAIZ}/videos/*/roteiro.py"))
def pasta(s):
    if not RE_SLUG.fullmatch(s or "") or not os.path.exists(f"{RAIZ}/videos/{s}/roteiro.py"): raise ValueError("dossiê desconhecido")
    return f"{RAIZ}/videos/{s}"


_ROT = {}
def modulo(s):
    """o roteiro.py lido (guardado enquanto o arquivo não muda)"""
    f = f"{pasta(s)}/roteiro.py"; k = quando(f)
    if _ROT.get(s, (0,))[0] != k: _ROT[s] = (k, dossie.ler(pasta(s)))
    return _ROT[s][1]


def programacao():
    """{slug: {nome, data, pasta, link, situacao}}; o que falta no arquivo sai do roteiro.py e do semana.json"""
    P = J(PROG, {}); R = {}
    for s in dossies():
        M = modulo(s); x = P.get(s, {}); nome = x.get("nome") or M.NOME; R[s] = {"nome": nome, "data": x.get("data") or (J(f"{pasta(s)}/semana.json", {}) or {}).get("comeca", ""), "pasta": x.get("pasta") or nome, "link": x.get("link") or M.LINK, "situacao": x.get("situacao", ""), "shorts": x.get("shorts", {})}
    return R
def muda_programacao(s, **k):
    pasta(s); P = J(PROG, {}); P.setdefault(s, {}).update(k); grava(PROG, P)


def arquivos(s):
    V = pasta(s); W = work_dir(s); P = publicar.destino(programacao()[s]["pasta"])
    return {"longo": f"{W}-mesa/filme.mp4", "leve": f"{W}-mesa/filme-leve.mp4", "capa": f"{V}/saidas/{s}-thumbnail.jpg", "som": f"{V}/saidas/{s}-som.m4a", "semana": f"{V}/saidas/semana", "publicar": P, "cenas": f"{W}-estudio"}


# ------------------------------------------------------------------ etapas
_VOZ = {}
def voz_falta(s):
    """(falas, caracteres) sem gravação; a conta é refeita só quando algo muda"""
    V = pasta(s); k = tuple(quando(f"{V}/{x}") for x in ("scenes.json", "semana.json", "shorts.json", "video.json", "audio"))
    if _VOZ.get(s, (0,))[0] != k:
        try: cfg, R = regrava.falta(V); _VOZ[s] = (k, len(R), sum(len(cfg.get("voice_tag", "") + t) for t in R.values()))
        except Exception: _VOZ[s] = (k, -1, 0)
    return _VOZ[s][1:]


def etapas(s):
    V = pasta(s); A = arquivos(s); P = programacao()[s]; E = {}; ok = lambda k, e, n="": E.__setitem__(k, {"e": e, "n": n}); sem = J(f"{V}/semana.json", {}) or {}; nomes = [d["nome"] for d in sem.get("shorts", [])]
    r = resumo_roteiro(s); falta, car = voz_falta(s)
    gravada = falta == 0
    if r["mudar"]: ok("roteiro", "atencao", f"{r['mudar']} falas para mudar")
    elif r["ok"] >= r["total"] or gravada: ok("roteiro", "ok", "aprovado")
    else: ok("roteiro", "falta", f"{r['ok']} de {r['total']} falas aprovadas")
    ok("voz", "ok" if gravada else "falta", "gravada" if gravada else "falta o semana.json" if falta < 0 else f"{falta} falas, {car} caracteres")
    MU = J(f"{A['cenas']}/editadas.json", {}) or {}; mex = lambda q, t: any(k.startswith(q + "/") and h > t for k, h in MU.items())      # mudado no Estúdio depois da montagem (cena, capa ou música)
    f = quando(f"{V}/filme.json"); ped = pedidos(s); n = sum(len(x) for x in ped.values())
    ok("cenas", "falta" if not (f and nomes) else "atencao" if n else "ok", "ainda não dirigidas" if not f else "faltam os Shorts" if not nomes else f"{n} pedidos de mudança" if n else "prontas")
    m = quando(A["longo"]); ok("longo", "falta" if not m else "velho" if f > m + 60 or mex("longo", m) else "ok", "não montado" if not m else "as cenas mudaram depois da montagem" if f > m + 60 else "mudou no Estúdio depois da montagem" if mex("longo", m) else "pronto")
    q = {x: quando(f"{A['semana']}/{s}-{x}.mp4") for x in nomes}; t = quando(f"{V}/semana.json"); feitos = [x for x in nomes if q[x]]; g = f"{work_dir(s)}-semana/gravados.json"; ja = J(g, {}) or {}; velhos = [x for x in feitos if t > max(q[x], quando(g) if x in ja else 0) + 60 or mex(x, q[x])]      # gravados.json: o semana.py anota de que direção saiu cada Short
    ok("shorts", "falta" if len(feitos) < len(nomes) or not nomes else "velho" if velhos else "ok", f"{len(feitos)} de {len(nomes)}" if len(feitos) < len(nomes) or not nomes else "o semana.json mudou depois" if velhos else f"{len(nomes)} prontos")
    vs = glob.glob(glob.escape(A["publicar"]) + "/*/1 video.mp4"); novo = max([m, *q.values()], default=0); guard = min([quando(x) for x in vs], default=0); L = f"{A['publicar']}/0 - VIDEO LONGO/1 video.mp4"
    igual = m and os.path.exists(L) and os.path.getsize(L) == os.path.getsize(A["longo"]); ok("pasta", "ok" if igual and len(vs) == len(nomes) + 1 else "velho" if vs and m else "falta", f"{len(vs)} vídeos" if vs else "não criada")
    ok("ar", "ok" if P["situacao"] in ("agendado", "no ar") else "falta", P["situacao"] or "falta agendar"); return E


FRASE = {"roteiro": "Ler e aprovar o roteiro", "voz": "Gravar a voz", "cenas": "Preparar as cenas", "longo": "Montar o vídeo longo", "shorts": "Montar os Shorts", "pasta": "Atualizar a pasta PUBLICAR", "ar": "Agendar no YouTube"}
def resumo(s):
    E = etapas(s); P = programacao()[s]; prox = next((k for k, _ in ETAPAS if E[k]["e"] != "ok"), None); A = arquivos(s)
    return {"slug": s, **{k: P[k] for k in ("nome", "data", "link", "situacao")}, "etapas": E, "proximo": {"k": prox, "t": "No ar" if P["situacao"] == "no ar" else "Agendado" if not prox else FRASE[prox]}, "capa": int(quando(A["capa"])), "titulo": (modulo(s).YT or {}).get("titulo", "")}


# ------------------------------------------------------------------ roteiro
def meu(s): return J(f"{pasta(s)}/estudio.json", {}) or {}
def linhas(s):
    """[(parte, [falas])] do longo e dos Shorts, cada fala com a situação e as fontes"""
    M = modulo(s); L = []; cap = {"nome": "Abertura", "falas": []}; vistos = set()
    fala = lambda x: {"t": x["frase"], "h": hs(x["frase"]), "sit": x["sit"], "obs": x.get("obs", ""), "trecho": x.get("trecho", ""), "fontes": [{"n": M.F[k][0], "u": M.F[k][1] + ("#:~:text=" + dossie.urllib.parse.quote(x["acha"], safe="") if i == 0 and x.get("acha") and ".pdf" not in M.F[k][1] else "")} for i, k in enumerate(x["fontes"])]}
    for c, fr in M.R:
        if c["t"] == "chapter": L.append(cap); cap = {"nome": f"{c['num']} · {c['name']}", "falas": []}
        cap["falas"] += [fala(x) for x in fr if c["t"] != "chapter"]
    L.append(cap); SH = []
    if M.SEMANA:
        for i, d in enumerate(M.SEMANA["shorts"], 1): SH.append({"nome": f"Short {i} · {d['nome']}", "falas": [fala(x) for x in d.get("fala", [d["abre"]])]})
    else: SH = [{"nome": f"Short · {x['nome']}", "falas": [fala(y) for fr, _ in x["partes"] for y in fr]} for x in M.S]
    return [x for x in L if x["falas"]], SH


def roteiro(s):
    L, SH = linhas(s); D = meu(s).get("falas", {}); M = modulo(s)
    for p in L + SH:
        for x in p["falas"]: x["dec"] = D.get(x["h"], {})
    return {"longo": L, "shorts": SH, "resumo": resumo_roteiro(s), "geral": meu(s).get("geral", ""), "reconferir": M.RECONFERIR, "gravada": voz_falta(s)[0] == 0}
def resumo_roteiro(s):
    L, SH = linhas(s); D = meu(s).get("falas", {}); H = {x["h"] for p in L + SH for x in p["falas"]}; c = lambda e: sum(D.get(h, {}).get("e") == e for h in H); return {"total": len(H), "ok": c("ok"), "mudar": c("mudar")}


def decide(s, tipo, chave, e, nota=""):
    """guarda uma decisão. tipo: falas (chave = marca da fala) ou cenas (chave = "longo/13.2" ou "segredo/4")"""
    if tipo not in ("falas", "cenas") or e not in ("", "ok", "mudar"): raise ValueError("decisão inválida")
    D = meu(s); T = D.setdefault(tipo, {})
    if e: T[str(chave)[:80]] = {"e": e, **({"nota": nota.strip()[:2000]} if nota.strip() else {}), "em": datetime.datetime.now().strftime("%d/%m/%Y %H:%M")}
    else: T.pop(str(chave)[:80], None)
    grava(f"{pasta(s)}/estudio.json", D)
def pedidos(s):
    """o que está marcado para mudar: {falas: [...], cenas: [...]}, na forma que a IA lê"""
    D = meu(s); return {"falas": [{"marca": k, **v} for k, v in D.get("falas", {}).items() if v["e"] == "mudar"], "cenas": [{"cena": k, **v} for k, v in D.get("cenas", {}).items() if v["e"] == "mudar"]}


# ------------------------------------------------------------------ cenas
def cenas(s):
    """o que o cenas.py mediu (linha do tempo do longo e dos Shorts), com as decisões do Filipe"""
    A = arquivos(s); C = J(f"{A['cenas']}/cenas.json"); V = pasta(s); D = meu(s).get("cenas", {}); sem = J(f"{V}/semana.json", {}) or {}
    vs = {"longo": int(quando(A["leve"] if os.path.exists(A["leve"]) else A["longo"])), **{d["nome"]: int(quando(f"{A['semana']}/{s}-{d['nome']}.mp4")) for d in sem.get("shorts", [])}}
    ed = J(f"{A['cenas']}/editadas.json", {}) or {}; mud = [k for k, t in ed.items() if t > max(vs.get(k.split("/")[0], 0), 1)]      # mexidas à mão depois da última montagem
    return {"cenas": C, "dec": D, "videos": vs, "mudadas": mud, "velho": bool(C) and max(quando(f"{V}/filme.json"), quando(f"{V}/semana.json")) > quando(f"{A['cenas']}/cenas.json") + 5, "shorts": [{"nome": d["nome"], "titulo": (d.get("yt") or [d.get("capa", {}).get("titulo", d["nome"]).replace("|", " ")])[0]} for d in sem.get("shorts", [])]}


def acervo(s):
    """as imagens do dossiê, para escolher outra"""
    V = pasta(s); I = J(f"{V}/imagens.json", {}) or {}; F = {**(J(f"{V}/fotos.json", {}) or {}), **(J(f"{V}/filme.json", {}) or {}).get("fotos", {})}
    return [{"k": k, "cap": (I.get(k) or {}).get("cap") or F.get(k, {}).get("cap", k), "ano": str((I.get(k) or {}).get("date") or F.get(k, {}).get("date", "")), "credito": F.get(k, {}).get("credit", "")} for k in dict.fromkeys([*I, *F]) if k[0] != "_" and imagem(s, k)]
def imagem(s, k):
    if not re.fullmatch(r"[\w-]+", k): return None
    return next((f for f in (f"{pasta(s)}/img/acervo/{k}.jpg", f"{pasta(s)}/img/{k}.jpg", *glob.glob(f"{pasta(s)}/img/*/{k}.jpg")) if os.path.exists(f)), None)


# foto nova: vai para img/minhas (essa pasta fica no Git) ou para img/acervo (volta sozinha do Commons). "mao": o motor não a escolhe sozinho, para não mexer em cena já aprovada
def _chave(s, nome):
    import unicodedata
    b = re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFKD", nome.lower()).encode("ascii", "ignore").decode()).strip("_")[:28].strip("_") or "foto"; I = J(f"{pasta(s)}/imagens.json", {}) or {}; k, n = b, 2
    while k in I or imagem(s, k): k = f"{b}_{n}"; n += 1
    return k
def _anota(s, k, d): f = f"{pasta(s)}/imagens.json"; I = J(f, {}) or {}; I[k] = {**d, "cenas": [], "chama": [], "mao": 1}; grava(f, I)
LICENCAS = ("domínio público", "CC0", "CC BY 2.0", "CC BY 3.0", "CC BY 4.0", "CC BY-SA 2.0", "CC BY-SA 3.0", "CC BY-SA 4.0", "imagem do canal")
def foto_nova(s, b):
    """uma foto do computador, com legenda, ano, autor, origem e licença"""
    import base64, cv2, numpy as np
    cap, ano, aut, ori, lic = (str(b.get(x) or "").strip()[:n] for x, n in (("cap", 90), ("date", 20), ("autor", 70), ("origem", 200), ("licenca", 30)))
    if not cap: raise ValueError("escreva a legenda da foto")
    if lic not in LICENCAS: raise ValueError("escolha a licença: o canal só usa imagem livre")
    if lic != "imagem do canal" and not (aut and ori): raise ValueError("diga quem fez a foto e de onde ela veio")
    try: im = cv2.imdecode(np.frombuffer(base64.b64decode(str(b["dados"]).split(",")[-1]), np.uint8), 1)
    except (ValueError, cv2.error): im = None
    if im is None: raise ValueError("este arquivo não abriu como imagem: use JPG, PNG ou WEBP")
    h, w = im.shape[:2]; m = max(h, w)
    if m < 500: raise ValueError(f"a foto é pequena demais para a tela ({w} x {h})")
    if m > 3840: im = cv2.resize(im, (round(w * 3840 / m), round(h * 3840 / m)), interpolation=cv2.INTER_AREA)
    d = f"{pasta(s)}/img/minhas"; os.makedirs(d, exist_ok=True); k = _chave(s, cap); cv2.imencode(".jpg", im, [1, 93])[1].tofile(f"{d}/{k}.jpg"); casa = re.sub(r"^www\.", "", re.sub(r"^https?://([^/]+).*$", r"\1", ori))
    F = J(f"{d}/acervo.json", {}) or {}; F[k] = {"cap": cap, "date": ano or "sem data", "credit": "PopDocsBrasil" if lic == "imagem do canal" else f"{aut} / {casa} · {lic}", "license": lic, "source": ori, "larg": im.shape[1], "alt": im.shape[0]}; grava(f"{d}/acervo.json", F)
    _anota(s, k, {"cap": cap, **({"date": ano} if ano else {}), **({"desenho": 1} if b.get("desenho") else {})}); return k
def commons(termo):
    """fotos livres do Wikimedia Commons com este assunto"""
    import acervo as AC
    P = AC.api(generator="search", gsrsearch=termo.strip()[:120], gsrnamespace=6, gsrlimit=40, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=330).get("query", {}).get("pages", {}).values(); L = []
    for p in sorted(P, key=lambda p: p.get("index", 0)):
        i = p.get("imageinfo", [{}])[0]
        if not re.search(r"\.(jpe?g|png|tiff?)$", p["title"], re.I) or max(i.get("width", 0), i.get("height", 0)) < 700: continue
        f, livre = AC.ficha(p)
        if livre: L.append({"arquivo": p["title"][5:], "cap": f["cap"], "ano": f["date"], "credito": f["credit"], "mini": i.get("thumburl"), "larg": i["width"], "alt": i["height"]})
    return L
def commons_pega(s, arquivo, cap, ano=""):
    import acervo as AC
    k = _chave(s, cap or arquivo); F = AC.pega(pasta(s), {k: arquivo})
    if k not in F: raise ValueError("o site não entregou esta foto: escolha outra")
    _anota(s, k, {"arquivo": arquivo, "cap": cap.strip()[:90] or F[k]["cap"], **({"date": ano.strip()[:20]} if ano.strip() else {})}); return k


def troca_imagem(s, short, quando_diz, chave):
    """nos Shorts, a imagem que entra quando a voz diz estas palavras (o "fotos" do semana.json); vazio volta para a escolha do motor"""
    f = f"{pasta(s)}/semana.json"; E = J(f); d = next((x for x in E["shorts"] if x["nome"] == short), None)
    if not d or not quando_diz: raise ValueError("cena desconhecida")
    if chave and chave[0] != "@" and not imagem(s, chave): raise ValueError("imagem desconhecida")
    T = d.setdefault("fotos", {})
    if chave: T[quando_diz] = chave[:200]
    else: T.pop(quando_diz, None)
    grava(f, E)


# ------------------------------------------------------------------ publicação
ROT = {"titulo": "Título", "descricao": "Descrição", "tags": "Tags", "comentario fixado": "Comentário fixado", "resposta ao comentario (fotos)": "Resposta ao comentário (fotos)"}
def publicacao(s):
    P = arquivos(s)["publicar"]; R = []; prog = programacao()[s]; sem = J(f"{pasta(s)}/semana.json", {}) or {}; nomes = [d["nome"] for d in sem.get("shorts", [])]
    for d in sorted(glob.glob(glob.escape(P) + "/*/"), key=lambda x: int(re.match(r"\d+", os.path.basename(os.path.dirname(x)))[0]) if re.match(r"\d+", os.path.basename(os.path.dirname(x))) else 99):
        b = os.path.basename(os.path.dirname(d)); n = re.match(r"(\d+) - (.+)", b)
        if not n: continue
        T = []
        for f in sorted(glob.glob(glob.escape(d) + "*.txt")):
            r = re.sub(r"^\d+ |\.txt$| \(escolha um\)", "", os.path.basename(f)); x = open(f, encoding="utf-8-sig").read().strip(); T.append({"n": ROT.get(r, r), "t": x, "varios": "escolha um" in f})
        k = int(n[1]); dia = ""
        if prog["data"]:
            try: dia = str(datetime.date.fromisoformat(prog["data"]) + datetime.timedelta(max(0, k - 1)))
            except ValueError: pass
        nome = "longo" if not k else nomes[k - 1] if k <= len(nomes) else ""; v = d + "1 video.mp4"; R.append({"k": k, "id": nome, "nome": "Vídeo longo" if not k else n[2].replace("SHORT ", ""), "dia": dia, "textos": T, "mb": round(os.path.getsize(v) / 1e6) if os.path.exists(v) else 0, "v": int(quando(v)), "situacao": prog["situacao"] if not k else prog["shorts"].get(nome, "")})
    return {"pasta": P.replace("/", os.sep), "itens": R, "link": prog["link"], "situacao": prog["situacao"], "reconferir": modulo(s).RECONFERIR}


def pedido_voz(s):
    """a mensagem para colar no projeto da nuvem, onde está a chave da ElevenLabs"""
    n, c = voz_falta(s); return {"falas": n, "caracteres": c, "texto": "" if n < 1 else f"Grave a voz que falta do dossiê {programacao()[s]['nome']}.\n\n1. git pull\n2. python3 motor/regrava.py videos/{s}   (mostra o que falta: devem ser {n} falas, {c} caracteres)\n3. python3 motor/regrava.py videos/{s} --gravar\n4. commit e git push\n\nNão mude nenhum texto."}
