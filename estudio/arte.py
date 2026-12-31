"""A tela Arte do Estúdio: a capa, a música e as cores do dossiê.

CAPA: a receita fica em "thumb" do video.json e quem desenha é o motor (motor/templates/thumb.html). A capa também aparece no fim de cada Short:
guardou uma capa nova, os Shorts ficam marcados para montar de novo.
MÚSICA: uma por capítulo, em "musicas" do video.json, e o volume em "music_volume". A lista de músicas livres está em motor/trilhas.json; os arquivos,
em <pasta de trabalho>/estudio/trilhas (não vão para o Git: motor/trilhas.py baixa de novo). A música escolhida é copiada para videos/<dossiê>/musica.
CORES: o kit do vídeo especial, em "kit" e "cores" do video.json. Quem troca as cores no motor é o motor/cores.py; os kits prontos estão em motor/kits.json.
VOLTAR: antes de cada mudança, o que havia fica em <pasta de trabalho>/<dossiê>-estudio/arte.json (as últimas 30).
"""
import hashlib, json, os, re, shutil, subprocess, sys, time
import dados as DD
from comum import work_dir
J, grava, pasta = DD.J, DD.grava, DD.pasta
TRILHAS = f"{DD.MOTOR}/trilhas.json"; SONS = os.path.join(os.path.dirname(work_dir("x")), "estudio", "trilhas"); SJ = getattr(subprocess, "CREATE_NO_WINDOW", 0)
CLIMAS = {"sobria": "Sóbria", "misterio": "Mistério", "emocao": "Emoção", "tensao": "Tensão", "espaco": "Espaço", "leve": "Leve", "brasil": "Brasil antigo", "minha": "Minhas"}
GUARDA = {"capa": ("thumb",), "musica": ("musicas", "music", "music_volume", "endCredits"), "cores": ("kit", "cores", "letra", "categoria", "titleKick")}      # o que cada parte muda no video.json


def _cfg(s): return J(f"{pasta(s)}/video.json")
def _shorts(s): return [d["nome"] for d in (J(f"{pasta(s)}/semana.json", {}) or {}).get("shorts", [])]
def marca(s, chaves):
    """avisa que o vídeo pronto ainda mostra a versão antiga"""
    f = f"{DD.arquivos(s)['cenas']}/editadas.json"; T = J(f, {}) or {}; T.update({k: time.time() for k in chaves}); os.makedirs(os.path.dirname(f), exist_ok=True); grava(f, T)
def _hist(s): return f"{DD.arquivos(s)['cenas']}/arte.json"
def _antes(s, tipo, C):
    """guarda o que havia, para o "Voltar à anterior" """
    H = J(_hist(s), []) or []; os.makedirs(os.path.dirname(_hist(s)), exist_ok=True); grava(_hist(s), [*H, {"tipo": tipo, "em": time.time(), "antes": {k: C[k] for k in GUARDA[tipo] if k in C}, **({"kick": (C.get("thumb") or {}).get("kick", "")} if tipo == "cores" else {})}][-30:])
def tem_anterior(s, tipo): return any(h["tipo"] == tipo for h in J(_hist(s), []) or [])
def volta(s, tipo):
    H = J(_hist(s), []) or []; n = next((i for i in range(len(H) - 1, -1, -1) if H[i]["tipo"] == tipo), None)
    if n is None: raise ValueError("não há versão anterior")
    h = H.pop(n); C = _cfg(s)
    for k in GUARDA[tipo]:
        if k in h["antes"]: C[k] = h["antes"][k]
        else: C.pop(k, None)
    if tipo == "cores" and C.get("thumb"): C["thumb"]["kick"] = h["kick"]
    _troca(s, C, tipo != "musica"); grava(_hist(s), H); A = DD.arquivos(s); f = f"{A['cenas']}/editadas.json"; M = J(f, {}) or {}; resta = max([x["em"] for x in H if x["tipo"] == tipo], default=0)
    for k in [k for k in M if k.endswith("/" + tipo)]:             # vídeo que não foi montado com a versão desfeita volta a estar em dia
        q = k.split("/")[0]; m = max(DD.quando(A["leve"]), DD.quando(A["longo"])) if q == "longo" else DD.quando(f"{A['semana']}/{s}-{q}.mp4")
        if m > h["em"]: M[k] = time.time()
        elif resta > m: M[k] = resta
        else: M.pop(k)
    grava(f, M); _linha(s); return tudo(s)
def _troca(s, C, desenha):
    """grava o video.json e refaz a miniatura; se ela não sair, tudo fica como estava"""
    f = f"{pasta(s)}/video.json"; velho = open(f, encoding="utf-8", newline="").read(); grava(f, C)
    try:
        if desenha and C.get("thumb"): _desenha(s)
    except Exception:
        open(f, "w", encoding="utf-8", newline="").write(velho); raise
def tudo(s): return {"capa": capa(s), "musica": musica(s), "cores": cores(s), "shorts": len(_shorts(s)), "voltar": {t: tem_anterior(s, t) for t in GUARDA}, "mudou": {t: [k.split("/")[0] for k in DD.cenas(s)["mudadas"] if k.endswith("/" + t)] for t in GUARDA}}


# ------------------------------------------------------------------ capa
CAMPOS = {"title": 80, "band": 70, "kick": 40, "stamp": 40}
def capa(s):
    T = _cfg(s).get("thumb") or {}; I = {x["k"]: x for x in DD.acervo(s)}
    return {"thumb": T, "legenda": (I.get(T.get("photo")) or {}).get("cap", ""), "cores": _cores(s), "v": int(DD.quando(DD.arquivos(s)["capa"]))}
def _cores(s):
    import motor
    return {**motor.CORES_PADRAO, **{k: v for k, v in (_cfg(s).get("cores") or {}).items() if v}}
_FT = {}
def capa_foto(s, k, x=.5, cheia=False):
    """a foto já com o tratamento da capa, do jeito que o motor corta"""
    import cv2, motor
    f = DD.imagem(s, k)
    if not f: raise ValueError("imagem desconhecida")
    ch = (f, os.path.getmtime(f), round(x, 3), cheia)
    if ch not in _FT:
        im = motor.still(f, 1.); h, w = im.shape[:2]; cw = int(min(w, h * .62 * .95)); x0 = int(max(0, min(w - cw, x * w - cw / 2))); r = im if cheia else im[:int(h * .95), x0:x0 + cw]; m = max(r.shape[:2])
        if m > 1500: r = cv2.resize(r, None, fx=1500 / m, fy=1500 / m, interpolation=cv2.INTER_AREA)
        F = J(f"{pasta(s)}/fotos.json", {}) or {}
        while len(_FT) > 30: _FT.pop(next(iter(_FT)))
        _FT[ch] = cv2.imencode(".jpg", motor.treat(r, _cores(s), clahe=2., modo=(F.get(k) or {}).get("modo")), [1, 90])[1].tobytes()
    return _FT[ch]
def _na_capa(s, k):
    """o motor procura a foto da capa em img/: a que veio do acervo é copiada para lá, com a ficha dela"""
    V = pasta(s)
    if os.path.exists(f"{V}/img/{k}.jpg") or not re.fullmatch(r"[\w-]+", k): return k
    f = DD.imagem(s, k)
    if not f: raise ValueError("imagem desconhecida")
    F = J(f"{V}/fotos.json", {}) or {}; A = {}
    for d in ("acervo", "minhas"): A.update(J(f"{V}/img/{d}/acervo.json", {}) or {})
    ig = next((c for c in F if c.startswith("capa_") and F[c].get("de") == k and os.path.exists(f"{V}/img/{c}.jpg")), None)
    if ig: return ig
    c, n = f"capa_{s}", 2
    while os.path.exists(f"{V}/img/{c}.jpg") or c in F: c = f"capa_{s}_{n}"; n += 1
    I = (J(f"{V}/imagens.json", {}) or {}); e = A.get(k, {}); shutil.copyfile(f, f"{V}/img/{c}.jpg"); F[c] = {**{x: e[x] for x in ("credit", "license", "source", "file", "cap", "date") if x in e}, **{x: I[k][x] for x in ("cap", "date") if x in I.get(k, {})}, "de": k}; grava(f"{V}/fotos.json", F)
    I[c] = {"cap": F[c].get("cap", ""), "usa": False}; grava(f"{V}/imagens.json", I); return c      # só para a capa: o diretor não a escolhe
def _desenha(s):
    r = subprocess.run([sys.executable, "-X", "utf8", f"{DD.MOTOR}/motor.py", f"videos/{s}", "thumb"], cwd=DD.RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90, creationflags=SJ)
    if r.returncode or "!" in r.stdout: raise ValueError("a capa não foi desenhada: " + (r.stderr or r.stdout).strip()[-300:])
def capa_guarda(s, b):
    a = _cfg(s).get("thumb") or {}; T = {k: v for k, v in a.items() if k not in ("v", "nome")}
    for k, n in CAMPOS.items():
        if k in b: T[k] = re.sub(r"\s+", " ", str(b[k])).strip()[:n]
    if not T.get("title"): raise ValueError("escreva o título da capa")
    if "photo" in b: T["photo"] = _na_capa(s, str(b["photo"]))
    if "cheia" in b: T["cheia"] = bool(b["cheia"])
    lim = lambda v, x, y: round(min(y, max(x, float(v))), 3)
    if "face_x" in b: T["face_x"] = lim(b["face_x"], 0, 1)
    if "size" in b: T["size"] = int(lim(b["size"], 60, 240))
    if "band_size" in b: T["band_size"] = int(lim(b["band_size"], 24, 90))
    if "pos" in b and re.fullmatch(r"(center|\d{1,3}%) \d{1,3}%", str(b["pos"])): T["pos"] = b["pos"]
    T["v"] = hashlib.sha1(json.dumps(T, sort_keys=True).encode()).hexdigest()[:8]; C = _cfg(s); antes = {**C}
    if T["v"] == a.get("v"): return tudo(s)
    C["thumb"] = T; _troca(s, C, True); _antes(s, "capa", antes); marca(s, [f"{n}/capa" for n in _shorts(s)]); return tudo(s)


# ------------------------------------------------------------------ música
def biblioteca(s):
    """as músicas livres da lista, as que o dossiê já usa e as que o Filipe pôs"""
    L = {x["id"]: {**x, "pronta": os.path.exists(f"{SONS}/{x['id']}.mp3")} for x in [*(J(TRILHAS, []) or []), *(J(f"{SONS}/minhas.json", []) or [])]}
    for m in _cfg(s).get("musicas") or []:
        i = os.path.splitext(os.path.basename(m["file"]))[0]
        if i not in L: L[i] = {"id": i, "nome": m["credit"].split(",")[0].strip("“”") or i, "autor": "", "clima": "minha", "para": "", "credit": m["credit"], "dur": 0, "pronta": True}
    return list(L.values())
def som_de(s, i):
    if not re.fullmatch(r"[\w-]+", i): raise ValueError("música desconhecida")
    f = next((f for f in (f"{SONS}/{i}.mp3", f"{pasta(s)}/musica/{i}.mp3") if os.path.exists(f)), None)
    if not f: raise ValueError("esta música ainda não foi baixada: abra Desenvolvedor e rode motor/trilhas.py")
    return f
def musica(s):
    C = _cfg(s); S = J(f"{pasta(s)}/scenes.json", []) or []; cap = [(i + 1, x["num"], x["name"]) for i, x in enumerate(S) if x["t"] == "chapter"]; X = (J(f"{DD.arquivos(s)['cenas']}/cenas.json", {}) or {}).get("longo", {}); T = {c["n"]: c["t"] for c in X.get("caps", [])}
    M = C.get("musicas") or [{**(C.get("music") or {}), "cena": 1}]; de = lambda c: next((os.path.splitext(os.path.basename(m["file"]))[0] for m in reversed(M) if m.get("cena", 1) <= c), ""); B = [{"cena": 1, "n": "", "nome": "Abertura", "t": 0}, *({"cena": c, "n": n, "nome": x, "t": T.get(n, 0)} for c, n, x in cap)]
    for b in B: b["id"] = de(b["cena"])
    return {"blocos": B, "volume": C.get("music_volume", .2), "biblioteca": biblioteca(s), "climas": CLIMAS, "dur": X.get("dur", 0), "ouvir": os.path.exists(f"{work_dir(s)}/narr48.wav")}
def _ganho(s):
    """quanto a narração sobe no vídeo pronto (medido uma vez)"""
    w = f"{work_dir(s)}/narr48.wav"; f = f"{DD.arquivos(s)['cenas']}/ganho.json"; G = J(f, {}) or {}
    if G.get("em") != os.path.getmtime(w):
        t = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", w, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=SJ).stderr
        G = {"em": os.path.getmtime(w), "g": round(float(_cfg(s).get("lufs", -14)) - float(json.loads(t[t.rindex("{"):t.rindex("}") + 1])["input_i"]), 2)}; grava(f, G)
    return G["g"]
def ouve(s, i, t, vol):
    """um trecho da narração com a música por baixo, misturado do mesmo jeito que o motor faz"""
    w = f"{work_dir(s)}/narr48.wav"; o = f"{DD.arquivos(s)['cenas']}/ouve.m4a"; m = som_de(s, i)
    if not os.path.exists(w): raise ValueError("a narração deste dossiê não está neste computador: monte o vídeo uma vez")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{max(0, float(t)):.2f}", "-t", "24", "-i", w, "-ss", "6", "-i", m, "-filter_complex",
        f"[0:a]aresample=48000,volume={_ganho(s)}dB,alimiter=limit=0.89:attack=5:release=250:asc=1:level=false,aformat=channel_layouts=stereo,asplit=2[n][sc];[1:a]aresample=48000,volume={min(1., max(0., float(vol)))}[mu];[mu][sc]sidechaincompress=threshold=0.02:ratio=5:attack=40:release=700:makeup=1[duck];[n][duck]amix=inputs=2:normalize=0:duration=shortest,alimiter=limit=0.89:attack=5:release=250:asc=1:level=false,afade=t=in:d=0.4,afade=t=out:st=22.5:d=1.5[a]",
        "-map", "[a]", "-t", "24", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", o], capture_output=True, text=True, creationflags=SJ)
    if r.returncode: raise ValueError("não deu para misturar: " + r.stderr[-200:])
    return o
def musica_guarda(s, escolha, vol):
    """escolha: [{cena, id}]. Capítulos seguidos com a mesma música viram um trecho só, sem recomeçar"""
    V = pasta(s); f = f"{V}/video.json"; C = J(f); B = {x["id"]: x for x in biblioteca(s)}; velhas = {os.path.splitext(os.path.basename(m["file"]))[0]: m for m in [C.get("music") or {"file": ""}, *(C.get("musicas") or [])]}; M = []; certas = {b["cena"] for b in musica(s)["blocos"]}
    for e in sorted(escolha, key=lambda e: int(e["cena"])):
        i = str(e["id"])
        if int(e["cena"]) not in certas: raise ValueError("capítulo desconhecido")
        if M and M[-1][0] == i: continue
        a = som_de(s, i); d = f"{V}/musica/{i}.mp3"; os.makedirs(os.path.dirname(d), exist_ok=True)
        if not os.path.exists(d): shutil.copyfile(a, d)
        M.append((i, {"file": f"musica/{i}.mp3", "credit": (velhas.get(i) or B[i])["credit"], "cena": int(e["cena"])}))
    if not M or M[0][1]["cena"] != 1: raise ValueError("escolha a música da abertura")
    a0 = [os.path.basename(m["file"]) for m in C.get("musicas") or []]; v0 = C.get("music_volume", .2); N = [m for _, m in M]; vol = round(min(.6, max(0., float(vol))), 3)
    if N == C.get("musicas") and vol == v0: return tudo(s)
    _antes(s, "musica", C); mesmas = {m["credit"] for m in N} == {m["credit"] for m in C.get("musicas") or [C.get("music") or {"credit": ""}]}
    C["musicas"] = N; C["music"] = {k: N[0][k] for k in ("file", "credit")}; C["music_volume"] = vol
    if not mesmas: C["endCredits"] = _creditos(N) + " " + (re.search(r"Fotos:.*", C.get("endCredits", "")) or ["Fotos: créditos na tela e na descrição."])[0]      # a licença CC BY pede o nome do autor
    grava(f, C); a1 = [os.path.basename(m["file"]) for m in N]; W = (J(f"{V}/semana.json", {}) or {}).get("shorts", []); marca(s, ["longo/musica", *(f"{d['nome']}/musica" for d in W if vol != v0 or not a0 or a0[d.get("musica", 0) % len(a0)] != a1[d.get("musica", 0) % len(a1)])]); _linha(s); return tudo(s)
def _creditos(N):
    """a linha de créditos do fim do vídeo: as músicas do mesmo autor e da mesma licença juntas"""
    G = {}
    for c in dict.fromkeys(m["credit"] for m in N):
        m = re.match(r"“(.+?)”,? ?(.*)", c); p = (m[2] if m else c).split(" · "); G.setdefault((p[0], p[-1] if len(p) > 1 else ""), []).append(f"“{m[1]}”" if m else "")
    return "Música: " + "; ".join(", ".join(x for x in (" e ".join([", ".join(n[:-1]), n[-1]] if len(n) > 1 else n), a, l) if x) for (a, l), n in G.items()) + "."
def _linha(s):
    """a faixa de música na linha do tempo da Ilha"""
    g = f"{DD.arquivos(s)['cenas']}/cenas.json"; X = J(g)
    if X and X.get("longo"): T = {b["cena"]: b["t"] for b in musica(s)["blocos"]}; X["longo"]["musica"] = [{"t": T.get(m["cena"], 0), "nome": m["credit"]} for m in _cfg(s).get("musicas") or []]; h = os.path.getmtime(g); json.dump(X, open(g, "w", encoding="utf-8"), ensure_ascii=False); os.utime(g, (h, h))
LIVRES = ("domínio público", "CC0", "CC BY 3.0", "CC BY 4.0", "Biblioteca de Áudio do YouTube", "música do canal")      # CC BY-SA fica de fora: obrigaria o vídeo inteiro a ter a mesma licença
def musica_nova(s, b):
    import base64, dados
    nome, autor, lic, ori = (re.sub(r"\s+", " ", str(b.get(k) or "")).strip()[:90] for k in ("nome", "autor", "licenca", "origem"))
    if not nome: raise ValueError("escreva o nome da música")
    if lic not in LIVRES: raise ValueError("escolha a licença: o canal só usa música livre")
    if lic != "música do canal" and not autor: raise ValueError("diga de quem é a música")
    import trilhas as TR
    os.makedirs(SONS, exist_ok=True); L = J(f"{SONS}/minhas.json", []) or []; i = TR.chave(nome); usados = {x["id"] for x in biblioteca(s)}; n = 2; k = i
    while k in usados: k = f"{i}_{n}"; n += 1
    t = f"{SONS}/{k}.entrada"; open(t, "wb").write(base64.b64decode(str(b["dados"]).split(",")[-1])); e = TR.prepara(t, f"{SONS}/{k}.mp3"); L.append({"id": k, "nome": nome, "autor": autor, "clima": "minha", "para": "", "credit": f"“{nome}”" + (f", {autor}" if autor else "") + (f" · {ori}" if ori else "") + f" · {lic}", "licenca": lic, "dur": e}); grava(f"{SONS}/minhas.json", L); return k


# ------------------------------------------------------------------ cores
def kits(): return J(f"{DD.MOTOR}/kits.json", []) or []
def cores(s): C = _cfg(s); return {"kit": C.get("kit", ""), "especial": C.get("categoria") == "especial", "cores": _cores(s), "kits": kits(), "letra": C.get("letra", ""), "letras": J(f"{DD.MOTOR}/letras.json", []) or []}
def _letra(b):
    import cores as CO
    l = str(b.get("letra") or "")
    if l and l not in {x["id"] for x in CO.letras()}: raise ValueError("letra desconhecida")
    return l
def _meu_kit(b):
    """as três cores escolhidas no Estúdio viram um kit, se der para ler"""
    import cores as CO
    K = {"id": "meu", "papel": "", "luz": b.get("luz") if b.get("luz") in CO.LUZ else "neutra", "letra": _letra(b), **{x: str(b[x]).upper() for x in ("fundo", "texto", "destaque")}}
    if not all(re.fullmatch(r"#[0-9A-F]{6}", K[x]) for x in ("fundo", "texto", "destaque")): raise ValueError("cor inválida")
    e = CO.confere(K)
    if e: raise ValueError(e[0])
    return {**K, "papel": CO.hexa([round(v * .94) for v in CO.rgb(K["texto"])])}
def kit_novo(b):
    """guarda um kit do Filipe na lista, para usar em qualquer vídeo. O mesmo nome troca as cores do que já existe"""
    import trilhas as TR
    nome = re.sub(r"\s+", " ", str(b.get("nome") or "")).strip()[:30]; L = kits()
    if not nome: raise ValueError("dê um nome para o kit")
    i = "m_" + TR.chave(nome)
    if any(k["nome"].lower() == nome.lower() and k["id"] != i for k in L): raise ValueError("já existe um kit do canal com este nome: escolha outro")
    K = {**_meu_kit(b), "id": i, "nome": nome, "para": "criado por você"}; K = {k: K[k] for k in ("id", "nome", "para", "fundo", "texto", "destaque", "papel", "luz", "letra") if K[k] or k != "letra"}
    grava(f"{DD.MOTOR}/kits.json", [K if k["id"] == i else k for k in L] if any(k["id"] == i for k in L) else [*L, K]); return i
def kit_tira(i):
    """tira da lista um kit do Filipe. Os vídeos que o usam não mudam: as cores ficam guardadas neles"""
    if not i.startswith("m_"): raise ValueError("os kits do canal não saem da lista")
    grava(f"{DD.MOTOR}/kits.json", [k for k in kits() if k["id"] != i])
def cores_guarda(s, b):
    C = _cfg(s); antes = json.loads(json.dumps(C)); i = str(b.get("kit") or ""); K = _meu_kit(b) if i == "meu" else next((k for k in kits() if k["id"] == i), None)
    if not K: raise ValueError("kit desconhecido")
    esp = bool(b.get("especial")); C["cores"] = {x: K[x] for x in ("fundo", "texto", "destaque", "papel")} | {"fotos": "cor"} | ({"luz": K.get("luz", "neutra")} if K["id"] else {})
    [C.pop(k, None) for k in ("kit", "categoria", "letra")]
    if _letra(b): C["letra"] = _letra(b)
    if K["id"]: C["kit"] = K["id"]
    if esp: C["categoria"] = "especial"
    de, para = ("DOSSIÊ", "ESPECIAL") if esp else ("ESPECIAL", "DOSSIÊ"); C["titleKick"] = C.get("titleKick", "").replace(de, para)
    if C.get("thumb"): C["thumb"]["kick"] = C["thumb"].get("kick", "").replace(de, para)
    if C == antes: return tudo(s)
    _troca(s, C, True); _antes(s, "cores", antes); marca(s, ["longo/cores", *(f"{n}/cores" for n in _shorts(s))]); return tudo(s)
