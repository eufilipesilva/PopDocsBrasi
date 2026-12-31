"""Prepara a Ilha de edição de um dossiê: a linha do tempo do vídeo longo e dos Shorts, com a miniatura de cada cena, a fala, o motivo da imagem e a onda da voz.

uso:  python estudio/cenas.py videos/<slug>
saída: <pasta de trabalho>/<slug>-estudio/cenas.json e as miniaturas (longo/13.2.jpg, <short>/4.jpg)

Não grava vídeo e não muda nada do dossiê: só desenha um quadro de cada cena. Leva cerca de um minuto. O Estúdio roda sozinho quando a direção muda.
"""
import json, os, re, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), "motor")); PARTES = 2
import cores; cores.entra()
import cv2, numpy as np


def grava(q, f, larg, alt):
    os.makedirs(os.path.dirname(f), exist_ok=True); cv2.imencode(".jpg", cv2.resize(q, (larg, alt), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 84])[1].tofile(f)


def onda(x, taxa, por_s=12):
    """o volume da voz, 12 medidas por segundo, de 0 a 1"""
    n = taxa // por_s; x = np.abs(x[:len(x) // n * n].reshape(-1, n)).max(1); return [round(float(v), 2) for v in np.clip(x / (np.percentile(x, 99) + 1e-6), 0, 1)]


def numeros(F):
    """o número de cada plano: 13.2 = segundo plano da cena 13"""
    N, R = {}, []
    for p, _, _ in F.L: c = p["q"][0]; N[c] = N.get(c, 0) + 1; R.append(f"{c}.{N[c]}")
    return R


def cena_longo(F, i, n):
    """o que a Ilha mostra de um plano do vídeo longo"""
    p, a, b = F.L[i]; c = p["q"][0]; ws = F.fala.c[c] if c < len(F.fala.c) else []; tk = [w for w in F.S[c].get("n", "").split() if re.sub(r"\W", "", w)]; im = [x for x in [p.get("peca", {}).get("doc"), *(q["foto"] for q in p.get("cards", []))] if x]
    return {"id": n, "t": round(a, 2), "d": round(b - a, 2), "cap": "capitulo" in p, "fala": " ".join(tk[j] for j in range(min(len(ws), len(tk))) if a - .15 <= ws[j][0] < b - .15), "pq": p.get("pq", ""), "mao": bool(p.get("mao")), "imagens": [ficha(F.pecas, x) for x in im]}


def mini_longo(F, tela, i, f): _, a, b = F.L[i]; t = a + (b - a) * .72; grava(F.quadro(tela, t, int(t * 30)).cpu().numpy(), f, 480, 270)


def longo(E, D, k):
    """a parte k do vídeo longo: as miniaturas; a parte 0 escreve também a lista de cenas"""
    import filme, produz
    F = filme.Filme(E); tela = F.tela(); N = numeros(F)
    for i in range(k, len(F.L), PARTES): mini_longo(F, tela, i, f"{D}/longo/{N[i]}.jpg")
    if k: return
    L = [cena_longo(F, i, n) for i, n in enumerate(N)]; R = F.confere() + produz.epocas(E, F)
    for x in L: x["avisos"] = [[g, s] for g, t, s in R if abs(t - x["t"]) < .02]
    som = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", F.som, "-ac", "1", "-ar", "12000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32); mu = F.cfg.get("musicas") or [dict(F.cfg["music"], cena=0)]
    json.dump({"dur": round(F.fim, 2), "cenas": L, "caps": capitulos(F), "onda": onda(som, 12000), "musica": [{"t": round(F.fala.ini(m.get("cena", 0)), 2) if m.get("cena", 0) > 1 else 0, "nome": m.get("credit", m["file"])} for m in mu]}, open(f"{D}/longo.json", "w", encoding="utf-8"), ensure_ascii=False)


def capitulos(F): return [{"t": round(a, 2), "n": F.S[p["capitulo"]]["num"], "nome": F.S[p["capitulo"]]["name"]} for p, a, _ in F.L if "capitulo" in p]


def ficha(pc, k): c = pc.credito(k); return {"k": k, "cap": c["cap"], "ano": str(c["ano"] or ""), "credito": c["credito"]}


def gatilho(c, i, n0):
    """as palavras que marcam o começo da cena: é com elas que se troca a imagem no semana.json"""
    from diretor import norm
    ns = [norm(w[2]) for w in c.ws]
    for q in c.d.get("fotos", {}):
        z = [norm(x) for x in q.split()]
        if ns[i:i + len(z)] == z: return q
    for n in range(2, 12):
        if next((j for j in range(n0, len(ns)) if ns[j:j + n] == ns[i:i + n]), None) == i: return " ".join(w[2] for w in c.ws[i:i + n])
    return ""


def planos_short(P, c):
    import semana as SM
    return c.planos if type(P) is SM.Pintor else [dict(tipo="pergunta", t0=0, t1=P.T1, ks=c.usadas), dict(tipo="pausa", t0=P.T1, t1=P.TJ, ks=[]), dict(tipo="resposta", t0=P.TJ, t1=c.dur, ks=[])]


def cenas_short(X, P, c):
    """o que a Ilha mostra de cada plano de um Short"""
    import semana as SM
    R = SM.confere(X, P) if type(P) is SM.Pintor else []; n0 = sum(c.partes[w[3]]["abre"] for w in c.ws) if hasattr(c, "partes") else 0; L = []
    for n, p in enumerate(planos_short(P, c)):
        i = p.get("i"); soco = p["tipo"] in ("soco", "fim", "pergunta", "pausa", "resposta")
        L.append({"id": str(n + 1), "t": round(p["t0"], 2), "d": round(p["t1"] - p["t0"], 2), "tipo": p["tipo"], "texto": p.get("texto", ""), "fala": " ".join(w[2] for w in c.ws[slice(*i)]) if i else "", "quando": gatilho(c, i[0], n0) if i and not soco else "", "mao": bool(p.get("man") or p.get("aj")), "imagens": [ficha(X.pc, k) for k in p["ks"]], "avisos": [[g, s] for g, tt, s in R if abs(tt - p["t0"]) < .02]})
    return L


def mini_short(P, c, p, f): t = min(p["t1"] - .05, p["t0"] + max(.3, (p["t1"] - p["t0"]) * .62)); grava(P.quadro(max(t, min(p["t1"] - .05, getattr(c, "t_capa", 0) + .5))), f, 270, 480)


def shorts(E, D):
    import semana as SM
    X = SM.Dossie(E); S = {}
    for d in (X.E or {}).get("shorts", []):
        try: c = SM.Curta(X, d); P = SM.pintor(X, c)
        except SystemExit as e: S[d["nome"]] = {"erro": str(e)}; continue
        for n, p in enumerate(planos_short(P, c)): mini_short(P, c, p, f"{D}/{d['nome']}/{n + 1}.jpg")
        S[d["nome"]] = {"dur": round(c.dur, 2), "cenas": cenas_short(X, P, c), "onda": onda(np.asarray(c.som, np.float32), 48000)}; print(f"   {d['nome']}", flush=True)
    json.dump(S, open(f"{D}/shorts.json", "w", encoding="utf-8"), ensure_ascii=False)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    from comum import work_dir
    E = sys.argv[1].rstrip("/\\"); D = work_dir(json.load(open(f"{E}/video.json", encoding="utf-8"))["slug"]) + "-estudio"; os.makedirs(D, exist_ok=True); q = sys.argv[2:]
    if q[:1] == ["--shorts"]: shorts(E, D)
    elif q[:1] == ["--longo"]: longo(E, D, int(q[1]))
    else:
        t = time.time(); roda = lambda *a: subprocess.Popen([sys.executable, "-X", "utf8", os.path.abspath(__file__), E, *a]); P = [roda("--longo", str(k)) for k in range(PARTES)] + ([roda("--shorts")] if os.path.exists(f"{E}/semana.json") else [])
        if any([p.wait() for p in P]): raise SystemExit("não deu para preparar as cenas: veja o erro acima")
        le = lambda f: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}; f = f"{D}/cenas.json"; json.dump({"longo": le(f"{D}/longo.json"), "shorts": le(f"{D}/shorts.json")}, open(f + ".parte", "w", encoding="utf-8"), ensure_ascii=False); os.replace(f + ".parte", f); print(f"prontas em {time.time() - t:.0f} s: {f}")
