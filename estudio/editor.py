"""Editor da Ilha de edição: mexe em cada cena à mão (imagem, enquadramento, retratos, GC, datas, citações, desenhos e troca de tela) e desenha o resultado na hora, com o próprio motor.

Quem abre é o servidor.py, um editor por dossiê, e fecha sozinho depois de uns minutos sem uso. A conversa é por linhas JSON: entra {"op": ..., ...}, sai {"ok": ...} ou {"erro": ...}.
  abre       {q, id}                     tudo o que se pode mexer na cena: o plano, as palavras da voz com a hora, as passagens
  quadro     {q, id, rasc, t}            um quadro com o rascunho, e a caixa de cada peça na tela (para arrastar)
  confere    {q, id, rasc}               os defeitos da cena: texto cortado, rosto coberto, foto ampliada demais
  filme      {q, id, rasc}               a cena em movimento, com som
  imagem     {q, id, foto, jeito}        um plano novo com outra imagem, enquadrado pelo diretor
  mapa       {q, id, rasc}               a peça inteira, para escolher o enquadramento
  guarda     {q, id, rasc}               grava e refaz as miniaturas que mudaram
  corta, junta, restaura, desfaz         mudanças que mexem na lista de cenas

ONDE GRAVA: no vídeo longo, ajustes.json (a cena) e imagens.json (a legenda da foto); nos Shorts, semana.json ("fotos", "ajusta", "capa", "abre", "focos"). São os mesmos arquivos
de sempre: o motor lê, a IA lê, o Git guarda. O rascunho não grava nada. Mexer numa cena nunca muda outra: se o diretor quiser rearrumar alguma vizinha, ela é travada como estava.
Antes de cada gravação fica uma cópia em <pasta de trabalho>/<dossiê>-estudio/historico/ (as últimas 40), que é o que o "Desfazer" usa.
"""
import base64, copy, hashlib, json, math, os, re, shutil, subprocess, sys, time, types
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), "motor")]
import cv2, numpy as np
import cores; cores.entra()
import cenas as CE, diretor as DI, filme as FM, tipografia as TIP
from comum import work_dir
from diretor import norm

J = lambda f, p=None: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else p
MEU = ("pq", "mao")                                             # anotações do diretor: não fazem parte da cena
ARQS = ("ajustes.json", "imagens.json", "semana.json")
ITENS = {"txt": "Texto", "mao": "Texto à mão", "linha": "Linha", "seta": "Seta", "circ": "Círculo", "x": "X", "pessoa": "Pessoa", "gente": "Fila de pessoas", "batata": "Batata", "marca": "Marca-texto", "volta": "Círculo"}


def grava(f, d, recuo=1):
    with open(f + ".parte", "w", encoding="utf-8", newline="\n") as a: json.dump(d, a, ensure_ascii=False, indent=recuo)
    os.replace(f + ".parte", f)
def limpo(p): return {k: v for k, v in p.items() if k not in MEU}
def igual(a, b): return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
def jpg(im, larg=None, q=86):
    if larg and im.shape[1] != larg: im = cv2.resize(im, (larg, round(im.shape[0] * larg / im.shape[1])), interpolation=cv2.INTER_AREA)
    return "data:image/jpeg;base64," + base64.b64encode(cv2.imencode(".jpg", im[..., ::-1], [1, q])[1].tobytes()).decode()


class Base:
    """o que o longo e os Shorts têm em comum: o histórico e a lista de cenas da Ilha"""
    def __init__(s, E): s.E = E; s.slug = J(f"{E}/video.json")["slug"]; s.D = work_dir(s.slug) + "-estudio"; s.H = f"{s.D}/historico"

    def marca(s): return {a: hashlib.sha1(open(f"{s.E}/{a}", "rb").read()).hexdigest() if os.path.exists(f"{s.E}/{a}") else "" for a in ARQS}
    def copia(s, q, i):
        """guarda como estava, antes de gravar"""
        n = max([int(x) for x in os.listdir(s.H)] if os.path.isdir(s.H) else [0], default=0) + 1; d = f"{s.H}/{n}"; os.makedirs(d); [shutil.copy2(f"{s.E}/{a}", d) for a in ARQS if os.path.exists(f"{s.E}/{a}")]; grava(f"{d}/nota.json", {"q": q, "id": i, "em": time.time(), "horas": {a: os.path.getmtime(f"{s.E}/{a}") for a in (*ARQS, "filme.json") if os.path.exists(f"{s.E}/{a}")}})
        for x in sorted(map(int, os.listdir(s.H)))[:-40]: shutil.rmtree(f"{s.H}/{x}")
        return d
    def fecha(s, d): N = J(f"{d}/nota.json"); grava(f"{d}/nota.json", {**N, "depois": s.marca()})
    def volta(s, d):
        for a in ARQS:
            if os.path.exists(f"{d}/{a}"): shutil.copyfile(f"{d}/{a}", f"{s.E}/{a}")
            elif os.path.exists(f"{s.E}/{a}"): os.remove(f"{s.E}/{a}")
    def ultimo(s):
        """a última gravação que ainda se pode desfazer (se ninguém mexeu nos arquivos depois dela)"""
        if not os.path.isdir(s.H) or not os.listdir(s.H): return None
        d = f"{s.H}/{max(map(int, os.listdir(s.H)))}"; N = J(f"{d}/nota.json", {}); return (d, N) if N.get("depois") == s.marca() else None

    def ilha(s): return J(f"{s.D}/cenas.json") or {"longo": {}, "shorts": {}}
    def editada(s, q, i):
        """a hora em que a cena mudou: enquanto o vídeo não é montado de novo, a Ilha avisa que ele mostra a versão antiga"""
        f = f"{s.D}/editadas.json"; T = J(f, {}); T[f"{q}/{i}"] = time.time(); grava(f, T)

    # as aprovações do Filipe (estudio.json) e as marcas de "mudou" andam junto com a cena quando ela troca de número
    def cenas_de(s, q): X = s.ilha(); return {f"{q}/{c['id']}": c["t"] for c in (X["longo"] if q == "longo" else X["shorts"].get(q, {})).get("cenas", [])}
    def anotado(s, q): return {"cenas": s.cenas_de(q), "marcas": J(f"{s.D}/editadas.json", {}), "dec": {k: v for k, v in (J(f"{s.E}/estudio.json", {}) or {}).get("cenas", {}).items() if k.startswith(q + "/")}}
    def renumera(s, q, A, nota=None):
        """A = anotado() de antes da mudança. Ao desfazer (nota), voltam também as marcas e as aprovações daquela hora"""
        C = s.cenas_de(q); f = f"{s.E}/estudio.json"; E = J(f, {}) or {}; D = E.get("cenas", {}); novo = {}
        for k, v in A["dec"].items():
            m = min(C, key=lambda x: abs(C[x] - A["cenas"].get(k, -9)), default="")
            if m and abs(C[m] - A["cenas"].get(k, -9)) < .35: novo[m] = v
        if nota: novo = {**{k: v for k, v in nota.get("dec", {}).items() if k in C}, **novo}
        if novo != A["dec"]: E["cenas"] = {**{k: v for k, v in D.items() if not k.startswith(q + "/")}, **novo}; grava(f, E)
        if nota and "marcas" in nota:
            for a, h in nota.get("horas", {}).items():                # o conteúdo voltou: a data do arquivo também, para o Painel não dizer que o vídeo está velho
                if os.path.exists(f"{s.E}/{a}"): os.utime(f"{s.E}/{a}", (h, h))
            import dados
            V = dados.arquivos(s.slug); hora = lambda x: max([os.path.getmtime(a) for a in ([V["longo"], V["leve"]] if x == "longo" else [f"{V['semana']}/{s.slug}-{x}.mp4"]) if os.path.exists(a)], default=0); T = J(f"{s.D}/editadas.json", {}); M = nota["marcas"]; L = {k: (T if hora(k.split("/")[0]) > nota["em"] else M) for k in {**T, **M}}; grava(f"{s.D}/editadas.json", {k: x[k] for k, x in L.items() if k in x})


# ------------------------------------------------------------------ o vídeo longo
class Longo(Base):
    def __init__(s, E): super().__init__(E); s.memo = {}; s.tela = None; s.le()

    def le(s):
        """lê a direção de novo; as peças já desenhadas são aproveitadas"""
        if s.tela: [s.tela.larga(p) for p in s.F._p.values() if p != "cap"]
        s.F = F = FM.Filme(s.E); s.tela = s.tela or F.tela(); pc = F.pecas; s.tela.__class__._sobre = lambda t, r, k, al: FM._sobre(t, r, k, al, pc); s.tela.capas = {}; s.L0 = list(F.L); s.N = CE.numeros(F); s.dir = None; nova = pc.nova
        def guarda(d, t0):
            k = json.dumps([d, round(t0, 3), pc.bases.get(d.get("doc")), pc.credito(d["doc"], d.get("c")) if d.get("doc") else 0], sort_keys=True)
            if k not in s.memo:
                while len(s.memo) > 3: s.memo.pop(next(iter(s.memo)))
                s.memo[k] = nova(d, t0)
            return s.memo[k]
        pc.nova = guarda; s.fotos0 = {k: dict(v) for k, v in pc.F.items()}; s.anos0 = dict(pc.anos); s.pag0 = set(pc.paginas); s.caps0 = copy.deepcopy(pc.D.get("capitulos", {}))

    def diretor(s): s.dir = s.dir or DI.Diretor(s.E); return s.dir
    def i(s, n):
        if n not in s.N: raise ValueError("esta cena não existe mais: abra a ilha de novo")
        return s.N.index(n)

    # ---------- o rascunho entra no lugar da cena
    def poe(s, i, r):
        """(começo, fim) da cena i com o rascunho no lugar; r = {"plano", "tarjas", "capitulo"}"""
        F = s.F; F.L = list(s.L0); F.pecas.F = {k: dict(v) for k, v in s.fotos0.items()}; F.pecas.anos = dict(s.anos0); F.pecas.paginas = set(s.pag0); F.pecas.D = {**F.pecas.D, "capitulos": copy.deepcopy(s.caps0)}
        for j in [j for j in F._p if j in (i, i - 1)]:
            if F._p[j] != "cap": s.tela.larga(F._p[j])
            del F._p[j]
        F.cc = {}; p, a, b = s.L0[i]
        if r:
            r = s.solta(r)
            for k, x in (r.get("tarjas") or {}).items():
                if k in F.pecas.F: F.pecas.F[k].update({y: x[y] for y in ("cap", "date") if y in x}); F.pecas.anos.pop(k, None) if "date" in x else None; (F.pecas.paginas.add if x.get("desenho") else F.pecas.paginas.discard)(k) if "desenho" in x else None
            if r.get("capitulo") and "capitulo" in p: F.pecas.D["capitulos"][F.S[p["capitulo"]]["num"]] = r["capitulo"]
            elif r.get("plano") and "capitulo" not in p:
                p = r["plano"]; a = F.quando(p["q"], p) if i else 0.
                if i and a < s.L0[i - 1][1] + .5: raise ValueError("a cena começaria antes da anterior: escolha uma palavra mais adiante")
                if a > b - .5: raise ValueError("a cena começaria depois da seguinte: escolha uma palavra mais para trás")
                F.L[i] = (p, a, b)
                if i: q, x, _ = F.L[i - 1]; F.L[i - 1] = (q, x, a)
        return a, b

    def palavras(s, i):
        """a fala da cena do roteiro: [{t, w, q}], com o jeito de escrever cada instante"""
        c = s.L0[i][0]["q"][0]; C = DI.Cena(s.F, c); return [{"t": round(x[0], 2), "w": x[3], "q": C.quando(j)} for j, x in enumerate(C.p)]

    def do_roteiro(s, peca):
        """a legenda e o ano que o roteiro.py deu à foto desta cena: valem mais que os da foto"""
        k = peca.get("doc"); c = s.F.S[peca["c"]] if k and peca.get("c") is not None else {}; return {y: str(c[y]) for y in ("cap", "date") if c.get(y)} if c.get("bg") == k and c.get("t") == "photo" else {}
    def solta(s, r):
        """a pessoa mudou a legenda de uma foto que a pegava do roteiro: a cena passa a usar a da foto"""
        peca = (r.get("plano") or {}).get("peca") or {}; x = (r.get("tarjas") or {}).get(peca.get("doc")); d = s.do_roteiro(peca)
        if d and x and any(y in x and x[y] != d.get(y) for y in ("cap", "date")):
            if peca.get("lapis"): raise ValueError("esta cena tem desenho por cima da foto: a legenda dela só muda no roteiro.py")
            r = copy.deepcopy(r); r["tarjas"][peca["doc"]] = {**d, **x}; r["plano"]["peca"].pop("c")
        return r
    def tarjas(s, p):
        R = {}
        for k in dict.fromkeys(x for x in [p.get("peca", {}).get("doc"), *(c["foto"] for c in p.get("cards", []))] if x): f = s.fotos0.get(k, {}); c = s.F.pecas.credito(k); R[k] = {"cap": f.get("cap", ""), "date": str(s.anos0.get(k) or f.get("date") or ""), "desenho": k in s.pag0, "credito": c["credito"], **(s.do_roteiro(p["peca"]) if k == p["peca"].get("doc") else {})}
        return R

    def abre(s, n):
        i = s.i(n); p, a, b = s.L0[i]; a0 = s.L0[i - 1][1] if i else 0; r = {"id": n, "q": "longo", "larg": 1920, "alt": 1080, "t": a, "fim": b, "palavras": s.palavras(i), "primeira": i == 0, "tarjas": s.tarjas(p), "desfaz": bool(s.ultimo()), "anterior": a0, "original": s.antes_tem(n)}
        if "capitulo" in p: c = s.F.S[p["capitulo"]]; r["capitulo"] = s.caps0.get(c["num"]) or {"linhas": TIP.compor(c["name"])}; r["num"] = c["num"]
        else: r["plano"] = copy.deepcopy(limpo(p)); r["plano"].setdefault("trans", "corte"); r["dur0"] = {"fusao": .9, "preto": .9, "folha": 1.1}; r["fonte"] = s.F.S[p["q"][0]].get("src", "")
        return r

    # ---------- desenho
    def quadro(s, n, r, t=None):
        i = s.i(n); a, b = s.poe(i, r); t = a + (b - a) * .72 if t is None else t; t = min(max(t, a + .001), b - .04); im = s.F.quadro(s.tela, t, int(t * 30)).cpu().numpy(); P = s.F._p.get(i); return {"img": jpg(im), "t": round(t, 3), "de": round(a, 3), "ate": round(b, 3), "caixas": s.caixas(P, t) if P not in (None, "cap") else []}

    def caixas(s, P, t):
        """onde cada peça está na tela: [{g: grupo, n, x0, y0, x1, y1, t, ate}]; as medidas de "u" traduzem pixels da tela para as da peça"""
        L = []; d = P.d; T = [(g, k) for g in ("cards", "placas", "sobre") for k in range(len(d.get(g, [])))]
        for (g, k), c in zip(T, P.cards): L.append({"g": g, "n": k, "c": [round(float(v)) for v in c.caixa()], "t": round(max(P.ini, c.t), 2), "ate": round(c.ate, 2) if c.ate else None, "x": round(c.x), "y": round(c.y)})
        cx, cy, l, *_ = P.cam(t); z = 1920 / l; tela = lambda x, y: ((x - cx) * z + 960, (y - cy) * z + 540)
        for nome in ("quadro", "lapis"):
            for k, it in enumerate(d["peca"].get(nome) or []):
                q = caixa_item(it, *((1, 1) if nome == "quadro" else (P.w, P.h)))
                if q: (x0, y0), (x1, y1) = tela(*q[:2]), tela(*q[2:]); L.append({"g": nome, "n": k, "c": [round(x0), round(y0), round(x1), round(y1)], "u": [1 / z, 1 / z] if nome == "quadro" else [1 / z / P.w, 1 / z / P.h], "t": s.hora(it, d, P)})
        return L

    def hora(s, it, d, P):
        o = it[-1] if isinstance(it[-1], dict) else {}; q = o.get("q") if it[0] not in ("marca", "volta", "seta", "linha") or "q" in o else next((x for x in it[1:] if isinstance(x, str)), None)
        try: return round(max(P.ini, s.F.fala.achar(o.get("c", d["peca"].get("c", d["q"][0])), q) + o.get("mais", 0)), 2) if q is not None else round(P.ini, 2)
        except SystemExit: return round(P.ini, 2)

    def confere(s, n, r):
        i = s.i(n); a, b = s.poe(i, r); p = s.F.L[i][0]
        if "capitulo" in p: return []
        import produz
        G = copy.copy(s.F); G.L = [s.F.L[i]]; G._p = {}; return [[g, re.sub(r"^cena \d+: |^[\d.]+: ", "", x)] for g, _, x in G.confere() + produz.epocas(s.E, G)]

    def filme(s, n, r):
        i = s.i(n); a, b = s.poe(i, r); o = f"{s.D}/previa.mp4"; F = s.F; tela, F.tela = s.tela, lambda: tela
        try: F.monta(max(0, a - 1.2), min(b + .7, F.fim), o)
        finally: del F.tela
        return {"url": f"/previa/{s.slug}?v={int(time.time() * 1000)}", "de": round(a, 2)}

    def mapa(s, n, r):
        """a peça inteira, com os desenhos em cima"""
        i = s.i(n); a, _ = s.poe(i, r); p = s.F.L[i][0]; P = s.F.pecas.nova({"seco": 0, "amp": 0, **p["peca"]}, a); im = P.img.astype(np.float32); k = P.ink.astype(np.float32); al = k[..., 3:] / 255; return {"img": jpg(np.clip(im * (1 - al) + k[..., :3], 0, 255).astype(np.uint8)[:P.h, :P.w], 720), "a": P.w / P.h}

    # ---------- outra imagem
    def imagem(s, n, r, foto, jeito="", so=""):
        """um plano com a imagem escolhida, enquadrado como o diretor faria; o resto da cena (GC, data, passagem) fica. so = "recorte": só o pedaço para um cartão"""
        D = s.diretor(); i = s.i(n); a, b = s.poe(i, r); p = copy.deepcopy(r["plano"]); c = p["q"][0]
        if jeito == "painel":
            p.update(peca={"quadro": [], "tam": [1920, 1080], "c": c, "semente": 20 + c, "janela": False}, cam=[[None, .5, .5, 1.]], parado=True); return {"plano": p}
        if foto not in D.B: raise ValueError("esta imagem não pode ser usada no vídeo longo")
        B = D.B[foto]
        if so: return {"recorte": [0, 0, 1, 1] if B["jeito"] == "pagina" else D.recorte(B, float(so), 2.9), "cor": B["cor"], "a": B["a"]}
        o = {**B, "jeito": {"cheia": "cheia", "cartao": "em pe"}.get(jeito, B["jeito"])}; D.B[foto] = o; D.usos = {}
        try: x = D.novo(c, 0, foto, a, b, "escolhida na Ilha")
        finally: D.B[foto] = B
        nova_c = [k for k in x.get("cards", []) if k["foto"] == foto]
        for k in nova_c: k.pop("q", None)
        velha = p.get("peca", {}).get("doc"); p["peca"], p["cam"] = x["peca"], x["cam"]; p.pop("parado", None); p["cards"] = nova_c + [k for k in p.get("cards", []) if k["foto"] not in (velha, foto)]
        if x.get("placas") and not p.get("placas"): p["placas"] = x["placas"]
        if not p["cards"]: p.pop("cards")
        return {"plano": p, "tarjas": s.tarjas(p)}

    # ---------- gravar
    def antes_tem(s, n): return n.split(".")[0] in J(f"{s.D}/antes.json", {})
    def primeira(s, c):
        """como a cena do roteiro estava antes da primeira mexida, para o "Voltar como era" """
        f = f"{s.D}/antes.json"; T = J(f, {}); A = J(f"{s.E}/ajustes.json", {})
        if str(c) not in T: T[str(c)] = {k: v for k, v in A.items() if k == str(c) or k.startswith(f"{c}.")}; grava(f, T)

    def planos(s): return J(f"{s.E}/filme.json")["planos"]
    @staticmethod
    def por_cena(L):
        T = {}
        for p in L: T.setdefault(p["q"][0], []).append(p)
        return T

    def dirige(s, antes, c=None, ate=None):
        """roda o diretor e trava qualquer outra cena que ele tenha mudado; ate = planos que a cena c tem de ter"""
        for volta in range(3):
            D = DI.Diretor(s.E); D.dirige(); s.dir = D; T = s.por_cena(s.planos()); A = J(f"{s.E}/ajustes.json", {}); mexeu = False
            for k, L in antes.items():
                N = T.get(k, []); alvo = ate if k == c and ate is not None else L
                if len(N) == len(alvo) and all(igual(limpo(x), limpo(y)) for x, y in zip(N, alvo)): continue
                mexeu = True; [A.pop(x) for x in list(A) if x.startswith(f"{k}.")]; A[str(k)] = [{**limpo(x), "trans": x.get("trans", "corte")} if "capitulo" not in x else limpo(x) for x in alvo]
            if not mexeu: return
            grava(f"{s.E}/ajustes.json", A)
        raise ValueError("o motor não aceitou a cena do jeito que ela ficou")

    def guarda(s, n, r):
        i = s.i(n); r = s.solta(r); a, b = s.poe(i, r)               # confere a ordem antes de gravar
        p0 = s.L0[i][0]; c = p0["q"][0]; j = int(n.split(".")[1]) - 1; antes = s.por_cena(s.planos()); alvo = [copy.deepcopy(x) for x in antes[c]]; f = f"{s.E}/ajustes.json"; d = s.copia("longo", n); s.primeira(c)
        try:
            A = J(f, {}); I = J(f"{s.E}/imagens.json", {})
            if r.get("tarjas"):
                T0 = s.tarjas({**p0, **(r.get("plano") or {})})
                for k, x in r["tarjas"].items():
                    m = {y: x[y] for y in ("cap", "date", "desenho") if y in x and x[y] != T0.get(k, {}).get(y)}
                    if "desenho" in m: m["desenho"] = 1 if m["desenho"] else 0
                    if m: I.setdefault(k, {}).update(m)
                grava(f"{s.E}/imagens.json", I)
            if r.get("capitulo") and "capitulo" in p0: A.setdefault("capitulos", {})[s.F.S[p0["capitulo"]]["num"]] = r["capitulo"]
            elif r.get("plano"):
                p = limpo(r["plano"]); alvo[j] = p
                if str(c) in A and isinstance(A[str(c)], list) and len(A[str(c)]) > j: A[str(c)][j] = p; A.pop(n, None)
                else:
                    x = {k: v for k, v in p.items() if not igual(v, p0.get(k))}; x.update({k: None for k in limpo(p0) if k not in p})
                    if x.get("trans") == "corte" and "trans" not in p0: x.pop("trans"); alvo[j].pop("trans")
                    if x: A[n] = {**A.get(n, {}), **x}
            grava(f, A); s.dirige(antes, c, alvo)
        except BaseException: s.volta(d); shutil.rmtree(d); s.le(); raise
        s.fecha(d); return s.refaz(c, n)

    def lista(s, c, L, n):
        """troca a lista de planos da cena c"""
        antes = s.por_cena(s.planos()); d = s.copia("longo", n); s.primeira(c)
        try: A = J(f"{s.E}/ajustes.json", {}); [A.pop(k) for k in list(A) if k.startswith(f"{c}.")]; A[str(c)] = L; grava(f"{s.E}/ajustes.json", A); s.dirige(antes, c, L)
        except BaseException: s.volta(d); shutil.rmtree(d); s.le(); raise
        s.fecha(d); return s.refaz(c, n)

    def corta(s, n, r, q, foto=""):
        """divide a cena na palavra q: a segunda metade nasce igual à primeira (ou com outra imagem)"""
        i = s.i(n); s.poe(i, r); p = limpo(r["plano"]); c = p["q"][0]; j = int(n.split(".")[1]); L = [limpo(x) for x in s.por_cena(s.planos())[c]]; m = copy.deepcopy(p); m["q"] = q; m["trans"] = "corte"; m.pop("dur", None); t = s.F.quando(q, m); a, b = s.F.L[i][1:]
        if not a + .8 < t < b - .8: raise ValueError("escolha uma palavra no meio da cena: cada parte precisa de quase um segundo")
        for g in ("cards", "placas", "sobre"):                        # cada peça fica na metade em que ela entra; a que já estava na tela continua nas duas
            M, V = [], []
            for x in p.get(g, []):
                h = s.F.quando(x["q"], p) if "q" in x else a; (V if h >= t else M).append(x)
                if h < t and not x.get("ate"): y = dict(x); y.pop("q", None); V.append(y)
            for o, X in ((p, M), (m, V)): o.pop(g, None); o.update({g: X} if X else {})
        K = m.get("cam") or []
        if len(K) == 2 and not foto: u = (t - a) / (b - a); x = [round(v + (w - v) * u, 4) for v, w in zip(K[0][1:], K[1][1:])]; p["cam"], m["cam"] = [K[0], [None, *x]], [[None, *x], K[1]]
        p.setdefault("trans", "corte"); L[j - 1:j] = [p, m]; R = s.lista(c, L, n); novo = f"{c}.{j + 1}"
        if foto: x = s.abre(novo); y = s.imagem(novo, {"plano": x["plano"]}, foto); d = s.ultimo()[0]; R = s.guarda(novo, {"plano": y["plano"]}); shutil.rmtree(s.ultimo()[0]); s.fecha(d)      # as duas gravações contam como uma só para o "Desfazer"
        return {**R, "abre": novo}

    def junta(s, n):
        """tira a cena: a anterior fica no lugar dela"""
        i = s.i(n); c, j = map(int, n.split(".")); L = [limpo(x) for x in s.por_cena(s.planos())[c]]
        if j < 2: raise ValueError("a primeira cena de cada trecho do roteiro não pode sair")
        del L[j - 1]; R = s.lista(c, L, n); s.editada("longo", f"{c}.{j - 1}"); return {**R, "abre": f"{c}.{j - 1}"}

    def restaura(s, n):
        c = int(n.split(".")[0]); T = J(f"{s.D}/antes.json", {}); d = s.copia("longo", n); antes = s.por_cena(s.planos())
        try: A = J(f"{s.E}/ajustes.json", {}); [A.pop(k) for k in list(A) if k == str(c) or k.startswith(f"{c}.")]; A.update(T.pop(str(c), {})); grava(f"{s.E}/ajustes.json", A); D = DI.Diretor(s.E); D.dirige(); s.dirige({k: v for k, v in antes.items() if k != c})
        except BaseException: s.volta(d); shutil.rmtree(d); s.le(); raise
        s.fecha(d); grava(f"{s.D}/antes.json", T); return {**s.refaz(c, n), "abre": f"{c}.1"}

    def desfaz(s, nota): D = DI.Diretor(s.E); D.dirige(); n = nota["id"]; r = s.refaz(int(n.split(".")[0]), n); return {**r, "abre": n if n in s.N else n.split(".")[0] + ".1"}

    def refaz(s, c, n):
        """depois de gravar: lê a direção, refaz as miniaturas da cena c e a lista da Ilha"""
        velhos = {k: limpo(p) for k, (p, _, _) in zip(s.N, s.L0)}; antes = {json.dumps(p, sort_keys=True) for p in velhos.values()}; f0 = {k: str(v) for k, v in s.fotos0.items()}; cap0 = json.dumps(s.caps0, sort_keys=True); s.le(); X = s.ilha(); Z = X["longo"]; V = {x["id"]: x for x in Z.get("cenas", [])}; L = []; img = {k for k, v in s.fotos0.items() if f0.get(k) != str(v)}; capm = cap0 != json.dumps(s.caps0, sort_keys=True); feitas = []
        for i, (k, (p, a, b)) in enumerate(zip(s.N, s.L0)):
            z = CE.cena_longo(s.F, i, k); mudou = not igual(velhos.get(k), limpo(p)) or bool(img & {x["k"] for x in z["imagens"]}) or capm and k == n
            if mudou or not os.path.exists(f"{s.D}/longo/{k}.jpg"): s.poe(i, None); CE.mini_longo(s.F, s.tela, i, f"{s.D}/longo/{k}.jpg"); feitas.append(k); s.editada("longo", k) if json.dumps(limpo(p), sort_keys=True) not in antes or not mudou or img or capm else None; z["avisos"] = s.confere(k, None)
            else: z["avisos"] = V.get(k, {}).get("avisos", [])
            L.append(z)
        X["longo"] = {**Z, "dur": round(s.F.fim, 2), "cenas": L, "caps": CE.capitulos(s.F)}; grava(f"{s.D}/cenas.json", X, None); return {"feitas": feitas}


def caixa_item(it, W, H):
    """a área de um desenho, na medida da peça"""
    k, *a = it; o = it[-1] if isinstance(it[-1], dict) else {}; e = o.get("esp", 15) / 2 + 8
    if k in ("txt", "mao"):
        x, y, t, h = a[:4]
        if k == "txt": f = TIP.tipo(o.get("f", "titulo"), 200); b = f.getbbox("H"); w = f.getlength(t) * h / (b[3] - b[1])
        else: w = TIP.tipo("mao", h).getlength(t); x, y, h = x * W, y * H, h
        x0 = x - w * {"m": .5, "l": 0, "r": 1}[o.get("anc", "m")]; return x0 - 6, y - h * .72, x0 + w + 6, y + h * .72
    if k == "marca" and isinstance(a[0], list): c = np.array(a[0]); return c[:, 0].min() * W, c[:, 1].min() * H, c[:, 2].max() * W, c[:, 3].max() * H
    if k == "volta": return (a[0] - a[2]) * W - e, (a[1] - a[3]) * H - e, (a[0] + a[2]) * W + e, (a[1] + a[3]) * H + e
    if k in ("linha", "seta"): xs, ys = [a[0] * W, a[2] * W], [a[1] * H, a[3] * H]; return min(xs) - e, min(ys) - e, max(xs) + e, max(ys) + e
    if k in ("circ", "x", "batata", "pessoa"): r, ry = a[2], o.get("ry", a[2]); return a[0] - r - e, a[1] - (ry if k != "pessoa" else r * 1.5) - e, a[0] + r + e, a[1] + ry + e
    if k == "gente": x, y, passo, col, de, ate, _, h = a[:8]; n = max(1, ate); return x - h / 2, y - h / 2, x + (min(col, n) - 1) * passo + h / 2, y + ((n - 1) // col) * passo * 1.12 + h / 2


# ------------------------------------------------------------------ os Shorts
class Curtos(Base):
    """rascunho de um Short: {"fotos", "ajusta", "capa", "socos"} dele e {"focos", "papel", "desce"} da semana (valem para a imagem em todos os Shorts)"""
    GERAIS = ("focos", "papel", "desce")
    def __init__(s, E):
        import semana as SM
        super().__init__(E); s.SM = SM; s.vozes = {}; s.le()
        ed = s
        class Rapida(SM.Curta):
            """o corte da voz não muda quando se troca uma imagem: fica guardado"""
            def voz(c):
                k = json.dumps([[c.d.get(x) for x in ("nome", "voz", "corta")], {x: v for x, v in c.d.get("abre", {}).items() if x != "socos"}, ed.X.E.get("chamada")], sort_keys=True)
                if k not in ed.vozes: super().voz(); ed.vozes[k] = {x: copy.copy(getattr(c, x)) for x in ("ws", "partes", "som", "dur", "fontes")}; return
                for x, v in ed.vozes[k].items(): setattr(c, x, copy.copy(v))
        s.Curta = Rapida

    def le(s): s.X = s.SM.Dossie(s.E); s.g = json.dumps({k: s.X.E.get(k) for k in s.GERAIS}, sort_keys=True); s.tx = {}; s.P = None

    def rasc(s, q):
        d = next((x for x in s.X.E["shorts"] if x["nome"] == q), None)
        if d is None: raise ValueError("Short desconhecido")
        if d.get("pergunta_resposta"): raise ValueError("este Short de pergunta tem montagem própria: mude pela IA")
        return {"fotos": d.get("fotos", {}), "ajusta": d.get("ajusta", {}), "capa": d.get("capa", {}), "socos": d.get("abre", {}).get("socos", []), **{k: s.X.E.get(k) or ([] if k == "papel" else {}) for k in s.GERAIS}}

    def junto(s, q, r):
        """(o Short, a semana) com o rascunho dentro"""
        E = s.X.E; d = copy.deepcopy(next(x for x in E["shorts"] if x["nome"] == q))
        for k in ("fotos", "ajusta", "capa"):
            if r.get(k): d[k] = r[k]
            else: d.pop(k, None)
        if d.get("abre") and r.get("socos"): d["abre"]["socos"] = r["socos"]
        return d, {**E, **{k: r[k] for k in s.GERAIS if r.get(k) or k in E}}

    def pinta(s, q, r):
        """o pintor do Short com o rascunho"""
        r = r or s.rasc(q); d, E = s.junto(q, r); k = json.dumps([q, d, {x: E.get(x) for x in s.GERAIS}], sort_keys=True)
        if s.P and s.P[0] == k: return s.P[1]
        g = json.dumps({x: E.get(x) for x in s.GERAIS}, sort_keys=True); X = s.X
        if g != s.g: X.B = X.D.B = X.D.banco(); [X.B[x].update(foco=v, rostos=[]) for x, v in (E.get("focos") or {}).items() if x in X.B]; [X.B[x].update(inteira=1) for x in E.get("papel") or [] if x in X.B]; s.g = g; s.tx = {}
        ve = X.E; X.E = {**E, "shorts": [d if x["nome"] == q else x for x in ve["shorts"]]}
        try: c = s.Curta(X, d); P = s.SM.Pintor(X, c); P.X = types.SimpleNamespace(**{**X.__dict__})
        finally: X.E = ve
        P.tx.update(s.tx); s.P = (k, P); return P

    def lembra(s, P):
        """as fotos já tratadas servem para o próximo quadro"""
        s.tx.update({a: b for a, b in P.tx.items() if isinstance(a, str) or a[0] in ("t", "f")}); [s.tx.pop(a) for a in [a for a in s.tx if isinstance(a, str)][:-8]]

    def planos(s, P):
        c = P.c; L = []; n0 = sum(c.partes[w[3]]["abre"] for w in c.ws)
        for n, p in enumerate(c.planos):
            i = p.get("i"); L.append({"id": str(n + 1), "t": round(p["t0"], 3), "ate": round(p["t1"], 3), "tipo": p["tipo"], "ks": p["ks"], "texto": p.get("texto", ""), "aj": p.get("aj") or {}, "man": bool(p.get("man")), "passa": bool(p.get("passa")), "fala": " ".join(w[2] for w in c.ws[slice(*i)]) if i else "", "quando": CE.gatilho(c, i[0], n0) if i and p["tipo"] not in ("soco", "fim") else ""})
        return L

    def abre(s, q, n):
        r = s.rasc(q); P = s.pinta(q, r); c = P.c; n0 = sum(c.partes[w[3]]["abre"] for w in c.ws); fim = next((i for i, w in enumerate(c.ws) if c.partes[w[3]]["chama"]), len(c.ws)); I = J(f"{s.E}/imagens.json", {})
        return {"id": n, "q": q, "larg": 1080, "alt": 1920, "rasc": r, "planos": s.planos(P), "capa_ate": round(c.t_capa, 2), "dur": c.dur, "desfaz": bool(s.ultimo()), "palavras": [{"t": round(w[0], 2), "w": w[2], "q": CE.gatilho(c, i, n0) if i >= n0 else "", "abre": i < n0} for i, w in enumerate(c.ws[:fim])], "placas": {k: s.X.B[k]["placa"] for k in s.X.B if s.X.B[k].get("placa")}}

    def qual(s, P, n, t=None): L = P.c.planos; return next((i for i, p in enumerate(L) if p["t0"] <= t < p["t1"]), len(L) - 1) if t is not None else min(int(n) - 1, len(L) - 1)

    def quadro(s, q, n, r, t=None):
        P = s.pinta(q, r); c = P.c; i = s.qual(P, n, t); p = c.planos[i]; capa = getattr(c, "t_capa", 0)
        if t is None: t = max(min(p["t1"] - .05, p["t0"] + max(.7, (p["t1"] - p["t0"]) * .62)), min(p["t1"] - .05, capa + .5))
        im = P.quadro(t); s.lembra(P); L = []
        if t < capa: L.append({"g": "capa", "n": 0, "c": [40, round(1545 - P.base_capa + 10), 1000, 1560]})
        elif p["tipo"] == "soco": h = P.tx["so", i][0]; ys = np.flatnonzero((h[..., 3] > 128).any(1)); y = p.get("aj", {}).get("y", 1130) - h.shape[0] / 2; L.append({"g": "soco", "n": 0, "c": [90, round(y + ys[0]), 990, round(y + ys[-1])]})
        elif p["tipo"] in ("cheia", "papel", "dupla"):
            if p["tipo"] == "papel" and i in P.cards: qd, _, w, h, _ = P.cards[i]; aj = p.get("aj", {}); x, y = aj.get("x", 540), aj.get("y", 765); L.append({"g": "papel", "n": 0, "c": [round(x - w / 2), round(y - h / 2), round(x + w / 2), round(y + h / 2)], "w": w, "x": x, "y": y})
            for g, x, y, _ in P.tx.get(("e", i), []):
                ys, xs = np.flatnonzero((g[..., 3] > 200).any(1)), np.flatnonzero((g[..., 3] > 200).any(0)); L.append({"g": "placa", "n": 0, "c": [round(x - g.shape[1] / 2 + xs[0]), round(y - g.shape[0] / 2 + ys[0]), round(x - g.shape[1] / 2 + xs[-1]), round(y - g.shape[0] / 2 + ys[-1])], "x": x, "y": y})
        K = P.tx.get(("k", i)) if p["tipo"] in ("cheia", "dupla") else P.tx["so", i][1] if p["tipo"] == "soco" and ("so", i) in P.tx else None
        return {"img": jpg(im, 720), "t": round(t, 3), "de": round(p["t0"], 3), "ate": round(p["t1"], 3), "caixas": L, "i": i, "planos": s.planos(P), "capa_ate": round(capa, 2), "cam": json.loads(json.dumps(K, default=float)) if K is not None else None}

    def confere(s, q, n, r, t=None): P = s.pinta(q, r); p = P.c.planos[s.qual(P, n, t)]; R = s.SM.confere(s.X, P); s.lembra(P); return [[g, x] for g, h, x in R if abs(h - p["t0"]) < .02]

    def filme(s, q, n, r, t=None):
        P = s.pinta(q, r); c = P.c; p = c.planos[s.qual(P, n, t)]; a, b = max(0, p["t0"] - .8), min(c.dur, p["t1"] + .5); o = f"{s.D}/previa.mp4"; raw = f"{s.D}/previa.pcm"; (np.clip(c.som[int(a * 48000):int(b * 48000)], -1, 1) * 32767).astype(np.int16).tofile(raw); from concurrent.futures import ThreadPoolExecutor
        f = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "540x960", "-r", "30", "-i", "-", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", raw, "-c:v", "h264_nvenc", "-preset", "p3", "-cq", "24", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", o], stdin=subprocess.PIPE); T = [a + k / 30 for k in range(int((b - a) * 30))]; [P.quadro(x) for x in T[::20]]
        with ThreadPoolExecutor(4) as E:
            for im in E.map(lambda x: cv2.resize(P.quadro(x), (540, 960), interpolation=cv2.INTER_AREA), T): f.stdin.write(im.tobytes())
        f.stdin.close()
        if f.wait(): raise ValueError("não deu para gravar a prévia")
        os.remove(raw); s.lembra(P); return {"url": f"/previa/{s.slug}?v={int(time.time() * 1000)}", "de": round(p["t0"], 2)}

    def mapa(s, q, n, r, foto): P = s.pinta(q, r); T = P.textura(foto); return {"img": jpg(T, 720), "a": T.shape[1] / T.shape[0]}

    def guarda(s, q, n, r):
        f = f"{s.E}/semana.json"; velho = s.velhos(q); d, E = s.junto(q, r); s.pinta(q, r); h = s.copia(q, n)
        try:
            A = J(f); A["shorts"] = [d if x["nome"] == q else x for x in A["shorts"]]
            for k in s.GERAIS:
                if r.get(k): A[k] = r[k]
                else: A.pop(k, None)
            grava(f, A); s.le(); s.pinta(q, None)
        except BaseException: s.volta(h); shutil.rmtree(h); s.le(); raise
        s.fecha(h); s.editada(q, n); return s.refaz(q, velho)

    @staticmethod
    def rosto(c, p): return json.dumps([p, c.capa.get("foto") if p["tipo"] in ("grafico", "numero") else 0], sort_keys=True, default=str)      # tudo o que se vê num plano (atrás do infográfico fica a foto da capa)
    def velhos(s, q):
        """o que cada miniatura mostra hoje, e as opções da semana: para refazer só o que mudar"""
        try: c = s.pinta(q, None).c; return {s.rosto(c, p): k for k, p in enumerate(c.planos)}, {x: s.X.E.get(x) or None for x in s.GERAIS}
        except SystemExit: return {}, {}
    def desfaz(s, nota): s.le(); return {**s.refaz(nota["q"], nota["velho"]), "abre": nota["id"], "q": nota["q"]}

    def refaz(s, q, velho):
        """as miniaturas dos planos que mudaram; as outras só trocam de número. Mudança que vale para a semana toda refaz os outros Shorts"""
        velho, g0 = velho; mexidas = {k for x in s.GERAIS for a, b in [(g0.get(x) or {}, s.X.E.get(x) or {})] for k in (set(a) ^ set(b) if isinstance(a, list) or isinstance(b, list) else {k for k in {**a, **b} if a.get(k) != b.get(k)})}; X = s.ilha(); feitas = []
        for d in s.X.E["shorts"]:
            nome = d["nome"]
            if nome != q and not mexidas or d.get("pergunta_resposta"): continue
            P = s.pinta(nome, None); c = P.c
            if nome != q and not mexidas & {k for p in c.planos for k in p["ks"]}: continue
            pasta = f"{s.D}/{nome}"; os.makedirs(pasta, exist_ok=True); novos = {}
            for n, p in enumerate(c.planos):
                k = velho.get(s.rosto(c, p)) if nome == q else n if n < len(X["shorts"].get(nome, {}).get("cenas", [])) else None; k = None if mexidas & set(p["ks"]) else k; o = f"{pasta}/{k + 1}.jpg" if k is not None else ""
                if o and os.path.exists(o): novos[n] = open(o, "rb").read()
                else: CE.mini_short(P, c, p, f"{pasta}/novo.jpg"); novos[n] = open(f"{pasta}/novo.jpg", "rb").read(); s.editada(nome, n + 1); feitas.append(str(n + 1)) if nome == q else None
            for n, b in novos.items(): open(f"{pasta}/{n + 1}.jpg", "wb").write(b)
            if os.path.exists(f"{pasta}/novo.jpg"): os.remove(f"{pasta}/novo.jpg")
            s.lembra(P); X["shorts"][nome] = {"dur": round(c.dur, 2), "cenas": CE.cenas_short(s.X, P, c), "onda": CE.onda(np.asarray(c.som, np.float32), 48000)}
        grava(f"{s.D}/cenas.json", X, None); return {"feitas": feitas}


# ------------------------------------------------------------------ os infográficos dos Shorts
TIPOS = [("icone", "Desenho", "hourglass", "um desenho. Dois: disco+raio (soma), a>b (leva a), a?b (um ou outro), x:a (não)"), ("mapa", "Mapa", "Rio de Janeiro|1927", "cidade | texto"), ("rota", "Viagem", "Rio de Janeiro>Nova York|1939", "de > para | texto"), ("ano", "Ano", "1975|RÓTULO", "ano | texto"), ("periodo", "Período", "1946-1980|34 ANOS", "de-até | texto"), ("data", "Data", "8 março 1998", "dia mês ano"), ("dias", "Dias", "36", "quantos dias"), ("relogio", "Relógio", "3:30", "minutos:segundos ou hora"),
         ("conta", "Número que sobe", "240000|PÁGINAS|files", "número | texto | desenho"), ("gente", "Pessoas contadas", "9/10", "9/10 ou 14"), ("multidao", "Multidão", "|", "| texto"), ("fatia", "Porcentagem", "50|RÓTULO", "número | texto"), ("barras", "Barras", "Carmen 201|Ginger 292|MIL US$", "nome valor | nome valor | unidade"), ("ranking", "Ranking", "A 90|B 40|C 20", "nome valor | nome valor"), ("placar", "Placar", "A 3|B 1", "nome valor | nome valor"), ("pontos", "De cada cem", "37|DE CADA 100", "número | texto"), ("medidor", "Medidor", "90|RÓTULO", "0 a 100 | texto"),
         ("linha", "Linha do tempo", "1955 PRISÃO|1956 VITÓRIA", "ano texto | ano texto"), ("sobe", "Sobe", "RÓTULO", "texto"), ("desce", "Desce", "RÓTULO", "texto"), ("arvore", "Um em vários", "crown>user+user+user", "desenho>desenho+desenho"), ("ciclo", "Ciclo", "radio>vinyl-record>money", "desenho>desenho>desenho"), ("balanca", "Balança", "smiley-nervous|money", "desenho | desenho"), ("pessoa", "Bonecos", "mulher canta|homem toca", "quem faz | quem faz"), ("grades", "Atrás das grades", "person", "desenho"), ("palco", "Palco", "microphone-stage", "desenho"),
         ("documento", "Documento", "assinatura", "lacre, assinatura, carimbo TEXTO ou risca"), ("balao", "Fala", "“TAÍ”|user", "“fala” | desenho"), ("troca", "Troca de nome", "MICHAEL>MARTIN", "antes > depois"), ("som", "Som", "alto", "alto ou baixo"), ("cai", "Cai sobre", "bomb+house", "desenho+desenho"), ("quebra", "Quebra", "vinyl-record", "desenho"), ("chuva", "Chuva", "money", "desenho"), ("altura", "Altura", "1,50", "metros"), ("duracao", "Horas", "2", "quantas horas"), ("bandeira", "Bandeira", "ELIS REGINA", "texto na faixa")]


def graficos(pasta):
    """os tipos de infográfico, cada um com um exemplo desenhado (feitos uma vez e guardados)"""
    import graficos as GR
    os.makedirs(pasta, exist_ok=True); R = []
    for k, n, ex, dica in TIPOS:
        f = f"{pasta}/{k}.jpg"
        if not os.path.exists(f):
            try: cv2.imencode(".jpg", cv2.resize(GR.Grafico(f"@{k} {ex}".strip(), 3).pinta(GR._base(2.6), 2.6), (270, 240), interpolation=cv2.INTER_AREA)[..., ::-1], [1, 86])[1].tofile(f)
            except Exception as e: print("exemplo de gráfico", k, e, flush=True); continue
        R.append({"k": k, "n": n, "ex": ex, "dica": dica, "img": jpg(cv2.imdecode(np.fromfile(f, np.uint8), 1)[..., ::-1])})
    return R


def desenhos(q):
    """os desenhos que combinam com a palavra, em português (pelas ideias do graficos.py) ou em inglês (pelo nome)"""
    import graficos as GR
    q = q.strip().lower(); L = []
    for ex, g in GR.IDEIAS:
        if q and (re.search(ex, q, re.I) or q in ex.lower()): L += re.findall(r"[a-z][a-z-]{2,}", g.split(" ", 1)[-1])
    L += [n for n in GR.nomes() if q and re.sub(r"\s+", "-", q) in n]; R = []
    for n in list(dict.fromkeys(x for x in L if x in set(GR.nomes())))[:24]:
        m = np.zeros((GR.H, GR.W, 3), np.uint8); m[:] = GR.PRETO; m = GR.Grafico(f"@icone {n}", 3).pinta(m, 2.6); h = GR.H // 2; w = GR.W // 2; R.append({"n": n, "img": jpg(m[h - 330:h + 330, w - 330:w + 330], 110)})
    return R


# ------------------------------------------------------------------ a conversa com o servidor
class Editor:
    def __init__(s, E): s.E = E; s._l = s._c = None
    def de(s, q):
        if q == "longo": s._l = s._l or Longo(s.E); return s._l
        s._c = s._c or Curtos(s.E); return s._c
    def faz(s, b):
        op = b["op"]; q = b.get("q", "longo"); n = str(b.get("id", "")); r = b.get("rasc"); t = b.get("t"); X = s.de(q) if op not in ("graficos", "desenhos", "sugere", "fotos") else None; L = q == "longo"
        if op == "fotos":
            s._c = None
            if s._l: s._l.le()
            return True
        if op == "graficos": return graficos(b["pasta"])
        if op == "desenhos": return desenhos(str(b.get("busca", "")))
        if op == "sugere": import graficos as GR; return [{"g": g, "por": w} for g, w in GR.sugere(str(b.get("fala", "")))][:8]
        if op == "abre": return X.abre(n) if L else X.abre(q, n)
        if op == "quadro": return X.quadro(n, r, t) if L else X.quadro(q, n, r, t)
        if op == "confere": return X.confere(n, r) if L else X.confere(q, n, r, t)
        if op == "filme": return X.filme(n, r) if L else X.filme(q, n, r, t)
        if op == "mapa": return X.mapa(n, r) if L else X.mapa(q, n, r, b["foto"])
        if op == "imagem" and L: return X.imagem(n, r, str(b.get("foto", "")), str(b.get("jeito", "")), str(b.get("so", "")))
        if op in ("guarda", "corta", "junta", "restaura") and (L or op == "guarda"):
            A = X.anotado(q); R = X.guarda(q, n, r) if not L else X.guarda(n, r) if op == "guarda" else X.corta(n, r, b["quando"], str(b.get("foto", ""))) if op == "corta" else getattr(X, op)(n)
            X.renumera(q, A); u = X.ultimo(); grava(f"{u[0]}/nota.json", {**u[1], "marcas": A["marcas"], "dec": A["dec"]}) if u else None; s.outro(L); return R
        if op == "desfaz":
            u = X.ultimo()
            if not u: raise ValueError("não há o que desfazer: os arquivos mudaram por outro caminho")
            d, N = u; Y = s.de(N["q"]); N["velho"] = Y.velhos(N["q"]) if N["q"] != "longo" else None; A = Y.anotado(N["q"]); X.volta(d); shutil.rmtree(d); R = Y.desfaz(N); Y.renumera(N["q"], A, N); s.outro(N["q"] == "longo"); return {"q": N["q"], **R}
        raise ValueError("pedido desconhecido")
    def outro(s, longo):
        """o longo e os Shorts leem os mesmos arquivos: gravou num, o outro é lido de novo quando for usado"""
        if longo: s._c = None


def main():
    canal = os.fdopen(os.dup(1), "w", encoding="utf-8", buffering=1); os.dup2(2, 1); sys.stdout = sys.stderr; E = Editor(sys.argv[1].rstrip("/\\"))      # o que o motor escreve na tela não se mistura com as respostas
    for l in sys.stdin:
        try: R = {"ok": E.faz(json.loads(l))}
        except (ValueError, SystemExit) as e: R = {"erro": str(e) or "não deu certo"}
        except Exception as e:
            import traceback
            traceback.print_exc(); R = {"erro": f"{type(e).__name__}: {e}"}
        canal.write(json.dumps(R, ensure_ascii=False, default=float) + "\n"); canal.flush()


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    main()
