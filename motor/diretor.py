"""Diretor: transforma o roteiro e as imagens do dossiê em planos de filme, sozinho.

uso:  python motor/diretor.py videos/<slug>              escreve videos/<slug>/filme.json
      python motor/diretor.py videos/<slug> --explica    mostra também, plano a plano, a imagem, a palavra em que ela entra e o motivo

ENTRA   scenes.json (sai do roteiro.py), fotos.json e img/<pasta>/acervo.json (imagens com crédito) e o tempo de cada palavra
        imagens.json, opcional: o que só quem conhece a história sabe de cada imagem
          {"chave": {"arquivo": nome no Commons (o acervo.py baixa),  "cap", "date": legenda e ano corrigidos,
                     "chama": ["Júlio Prestes"]   palavras da narração que trazem a imagem. Sem isto, valem os nomes próprios da legenda
                     "cenas": [7, 23]             só nestas cenas ("livre": 1 deixa descansar plano longo de outra cena do mesmo capítulo). Sem palavra que chame, ela descansa um plano longo dessas cenas
                     "jeito": "cheia", "cartao", "pagina" ou "mapa"      sem isto: retrato em pé vira cartão, o resto enche a tela
                     "placa": ["JÚLIO PRESTES", "candidato a presidente"]    nome na faixa dourada
                     "coluna": {"8": 1}           esta imagem vai na 1ª coluna do painel da cena 8
                     "grifa": [["frase impressa na página", "primeira palavra dita", "última"]]     o motor acha a frase na página (letra que ele não lê: no lugar da frase, [[x0, y0, x1, y1], ...])
                     "pontos": [["Avenida Paulista", x, y, "saída"]], "rota": 1      lugares no mapa, de 0 a 1, com um texto curto, e a seta de um para o outro
                     "foco": [x, y], "recorte": [x0, y0, x1, y1]     tira a borda, "niveis": [preto, branco]     clareia imagem escura (de 0 a 255), "cam": [[x, y, largura], ["palavra", x, y, largura], ...]     quando o enquadramento sozinho não serve
                     "cartao": [x0, y0, x1, y1]       pedaço usado quando ela entra como cartão
                     "mao": 1                     foto posta pelo editor do Estúdio: só entra onde alguém a pôs, o diretor não a escolhe},
           "_esquemas": {"23": {"pessoas": [{"foto", "nome", "tx", "q": palavra que a traz}], "liga": [{"de": 2, "para": 1, "diz": "apoiou", "q": "apoiou", "contra": true}]},
                         "43": {"fila": [["jovem", "1864"], ["machado_1904", "1904"]], "ate": "O neto"},      "22": {"quadro": [desenho do mesa.py], "tam": [2600, 1560], "de", "ate"},
                         "13": {"conta": [46, 146], "diz": ["46", "146"], "faixa": "DE 46 A 146 INSCRITOS", "tx", "ate": "E só entrava"}}}      de, ate = palavras em que o esquema começa e acaba
           "_colunas": {"8": ["", "transformou", "E apostou"]}      palavra que traz cada coluna do painel ("" = no começo), quando a voz não diz o rótulo
           "_anos": {"13": 1869}      ano das datas que a voz diz sem o ano
           "_placas": {"14": [{"q": "Heitor Blasi", "faixa": "HEITOR BLASI", "tx": "campeão em 1927 e 1929"}]}      nome de quem não tem foto livre
        ajustes.json, opcional: o que alguém quis diferente. {"13": [planos]} troca a cena; {"13.2": {"trans": "corte"}} muda só o 2º plano dela
SAI     filme.json. Não se edita à mão: mude o roteiro, o imagens.json ou o ajustes.json e rode de novo.

REGRAS DA CASA
  A imagem entra na hora em que a voz fala dela. Um plano dura de 2,5 a 8,5 s e troca na pausa da frase. Retrato vira cartão com o nome na faixa;
  lista, linha do tempo e comparação viram painel com fotos; o que a tela informa e a voz não diz vira uma placa embaixo; data completa vira folhinha; frase que a narração não lê vira citação.
  Movimento de câmera e passagem nunca se repetem três vezes seguidas. Salto grande de época passa pelo preto. Ninguém tem o rosto cortado.
"""
import json, math, os, re, sys
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import filme as FM, olhar as O
from mesa import W, H, norm

CURTO, LONGO, IDEAL = 2.5, 8.5, 6.2
FT, PG = [214, 207, 192], [233, 222, 194]                         # tom das fotos antigas e das páginas
NOME = re.compile(r"[A-ZÀ-Ý][\wÀ-ÿ'-]+(?:\s+(?:d[aeo]s?\s+)?[A-ZÀ-Ý][\wÀ-ÿ'-]+)*")
GERAL = {"saopaulo", "brasil", "riodejaneiro", "corridadesaosilvestre", "saosilvestre", "silvestre", "foto"}      # aparecem demais para chamar uma foto
MES = {norm(m): i + 1 for i, m in enumerate(FM.MESES)}
DIA = {norm(w): i + 1 for i, w in enumerate("primeiro dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove vinte".split())}
J = lambda f, p=None: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else p


class Cena:
    """uma cena do roteiro com o tempo de cada palavra e as frases"""
    ano = None                                                  # ano das datas que a voz diz sem ano ("12 de novembro daquele ano")
    def __init__(self, F, c):
        self.c, self.s, self.ini, self.fim = c, F.S[c], F.fala.ini(c), F.fala.fim(c); self.s_ini = self.ini; ws = F.fala.c[c]; tk = [w for w in self.s.get("n", "").split() if norm(w)]; self.p = [(*ws[i], tk[i]) for i in range(min(len(ws), len(tk)))]; self.frases, self.virgulas = [], []; novo = True
        for i, p in enumerate(self.p):
            if novo: self.frases.append(i)
            novo = bool(re.search(r"[.!?:;…][”\"']?$", p[3]))
            if re.search(r",$", p[3]) and i + 1 < len(self.p): self.virgulas.append(i + 1)

    def t(self, i): return self.p[i][0] if i is not None and i < len(self.p) else self.ini
    def acha(self, frase):
        """índice da palavra em que a frase começa a ser dita, ou None"""
        x, _, n = frase.partition("#"); a = [norm(w) for w in x.split() if norm(w)]; n = int(n or 1); ns = [p[2] for p in self.p]
        for i in range(len(ns) - len(a) + 1):
            if ns[i:i + len(a)] == a:
                n -= 1
                if not n: return i
    def quando(self, i, mais=0.):
        """[cena, "palavras"] do jeito que o filme.json escreve um instante: continua certo se a voz for gravada de novo"""
        if not i: return [self.c, 0]
        ns = [p[2] for p in self.p]; k = 1 if len(ns[i]) > 4 and ns.count(ns[i]) == 1 else 2 if i + 1 < len(ns) else 1; a = ns[i:i + k]; n = sum(ns[j:j + k] == a for j in range(i + 1)); s = " ".join(re.sub(r"[^\w$%ºª-]", "", p[3]) for p in self.p[i:i + k]); return [self.c, s + (f"#{n}" if n > 1 else "")] + ([mais] if mais else [])
    def datas(self):
        """[(índice, "d/m/aaaa")] das datas completas ditas na cena"""
        L = []
        for i in range(len(self.p) - 2):
            a, b, m = (self.p[i + k][2] for k in range(3)); d = int(a) if a.isdigit() and len(a) < 3 else DIA.get(a)
            if d and b == "de" and m in MES: y = self.p[i + 4][2] if i + 4 < len(self.p) and self.p[i + 3][2] == "de" else ""; y = y if re.fullmatch(r"1[5-9]\d\d|20\d\d", y) else str(self.ano or ""); L.append((i, f"{d}/{MES[m]}" + (f"/{y}" if y else "")))
        return L


class Diretor:
    def __init__(self, pasta):
        self.F = FM.Filme(pasta, {"planos": []}); self.V = self.F.V; self.S = self.F.S; self.pc = self.F.pecas; self.C = [Cena(self.F, c) for c in range(len(self.S))]; self.usos, self.movs, self.porque, self.falta, self.nplaca, self.ult_data, self.lado = {}, [], [], [], set(), -99, 0; self.E = J(f"{self.V}/imagens.json", {}); self.B = self.banco()
        for x in self.S:                                          # o roteiro pode citar imagem que não foi achada: a cena usa as que existem
            if x.get("bg") and x["bg"] not in self.B: x.pop("bg")
        for c, a in self.E.get("_anos", {}).items(): self.C[int(c)].ano = a

    # ---------- as imagens
    dos_shorts = set()

    def banco(self):
        arq = f"{self.V}/img/olhar.json"; vi = J(arq, {}); B = {}; mudou = False; self.pc.bases = {k: {"recorte": e["recorte"]} for k, e in self.E.items() if e.get("recorte")}
        for k, f in self.pc.F.items():
            try: a = self.pc.arquivo(k)
            except SystemExit: continue
            e = self.E.get(k, {}); tam = os.path.getsize(a); rec = e.get("recorte")
            if e.get("usa") is False and k not in self.dos_shorts: continue      # fora do vídeo longo; um Short ainda pode pedir a foto pelo nome
            if k.startswith("capa_") and any(o != k and g.get("file") and g.get("file") == f.get("file") for o, g in self.pc.F.items()): continue      # cópia feita para a miniatura
            if vi.get(k, {}).get("tam") != tam or vi[k].get("rec") != rec or "media" not in vi[k]: im = self.pc.imagem(k); vi[k] = {"tam": tam, "rec": rec, "w": im.shape[1], "h": im.shape[0], "cor": O.colorida(im), "luz": [round(float(v)) for v in np.percentile(im[::8, ::8].mean(2), (1.5, 98.5))], "media": round(float(im[::8, ::8].mean())), "rostos": [[round(v, 4) for v in r] for r in O.rostos(im)[:40]], "foco": [round(v, 3) for v in O.assunto(im)], "nit": O.nitidez(im)}; mudou = True
            elif "nit" not in vi[k]: vi[k]["nit"] = O.nitidez(self.pc.imagem(k)); mudou = True
            lo, hi = vi[k]["luz"]
            if not vi[k]["cor"] and hi - lo < 165 and lo > 24 and e.get("jeito") not in ("pagina", "mapa") and e.get("niveis") is not False or e.get("niveis"): self.pc.bases.setdefault(k, {})["niveis"] = e.get("niveis") or [round(lo * .92), round(hi + (255 - hi) * .12)]; self.pc.__dict__.get("_im", {}).pop(k, None)      # foto apagada: devolve o preto e o branco
            b = {**vi[k], **{x: e[x] for x in ("foco", "cenas", "jeito", "placa", "coluna", "grifa", "pontos", "rota", "cartao", "cam", "lapis", "mao") if x in e}, "k": k, "cap": e.get("cap") or f.get("cap", ""), "ano": int(m[1]) if (m := re.search(r"\b(1[4-9]\d\d|20\d\d)\b", str(e.get("date") or self.pc.anos.get(k) or f.get("date") or "") + " " + (e.get("cap") or f.get("cap", "")))) else None}
            if b.get("foco") == f.get("foco") or "foco" not in e and f.get("foco"): b["foco"] = f["foco"]
            b["a"] = b["w"] / b["h"]; b["util"] = b["w"] * (b["nit"] if b["nit"] <= .35 else 1); b["noite"] = not vi[k]["cor"] and lo < 25 and float(np.mean(vi[k].get("media", 128))) < 78; b["tom"] = e.get("tom") or (None if b["noite"] or b["cor"] or (b["ano"] or 0) > 1970 else FT); g = [r for r in b["rostos"] if r[3] > .16]; b.setdefault("jeito", "cartao" if b["a"] < .95 and g and len(g) < 3 and g[0][3] > .16 else "em pe" if b["a"] < .95 else "pequena" if b["util"] < 1050 else "cheia")
            if "chama" in e: b["chama"] = [(x, 10) for x in e["chama"]]
            elif "cenas" in e or "coluna" in e: b["chama"] = []
            else: b["chama"] = [(n, 6 if " " in n else 3) for m in NOME.finditer(b["cap"]) for n in [m[0]] if (" " in n or (m.start() and len(n) > 4)) and norm(n.replace(" ", "")) not in GERAL]
            B[k] = b
        if mudou: json.dump(vi, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
        return B

    def chamadas(self, c):
        """[(índice da palavra, peso, chave)] das imagens de que esta cena fala"""
        L = []
        for k, b in self.B.items():
            if "cenas" in b and c not in b["cenas"] or "coluna" in b and str(c) in b["coluna"]: continue
            m = [(i, p) for x, p in b["chama"] if (i := self.C[c].acha(x)) is not None]
            if m: i, p = min(m, key=lambda x: (-x[1], x[0])); L.append((i, p, k))
        return sorted(L)

    def gasta(self, k, t0, t1): self.usos.setdefault(k, []).append((t0, t1))
    def folga(self, k, t):
        """quanto tempo faz que a imagem apareceu"""
        return min([t - x[1] for x in self.usos.get(k, [])], default=999)

    # ---------- enquadramento
    def vista(self, b, l, cx, cy, tarja=True):
        """nota de um enquadramento (menor é melhor): rosto cortado, rosto sob a tarja ou a legenda, assunto fora do lugar"""
        v = l * b["a"] * .5625; x0, y0 = cx - l / 2, cy - v / 2; n = 0; R = [r for r in b["rostos"] if r[3] / v > .085]
        for x, y, w, h, _ in R:
            peso = min(1., (w * h) / (R[0][2] * R[0][3])) ** .5; u = max(0, min(x + w, x0 + l) - max(x, x0)) * max(0, min(y + h, y0 + v) - max(y, y0)) / (w * h); sx, sy = (x + w / 2 - x0) / l, (y - y0) / v
            if .10 < u < .90: n += 7 * peso
            if u >= .9 and tarja and sx < .55 and sy < .13: n += 4 * peso
            if u >= .9 and (y + h - y0) / v > .86: n += 2.5 * peso
        fx, fy = b["foco"]; return n + 2.2 * abs((fx - x0) / l - .5) + 2.6 * abs((fy - y0) / v - .44)

    def melhor(self, b, l):
        """o centro (x, y) que melhor mostra o assunto com esta abertura"""
        v = l * b["a"] * .5625; xs = np.linspace(l / 2, 1 - l / 2, 9) if l < .999 else [.5]; ys = np.linspace(v / 2, 1 - v / 2, 11) if v < .999 else [.5]; return min(((x, y) for x in xs for y in ys), key=lambda p: self.vista(b, l, *p))

    def limites(self, b): m = min(1., 1 / (b["a"] * .5625)) * .985; return m, min(m * .93, max(.46, W / (1.9 * b["util"])))

    def camera(self, b, dur, detalhe=False):
        """[[None, x, y, l], [None, x, y, l]]: o movimento do plano, diferente dos dois anteriores"""
        mx, mn = self.limites(b); V = b["a"] * .5625; pano = V * mx >= .97 and b["a"] > 2.0; op = ["anda", "volta"] if pano else ["aproxima", "afasta", "anda", "volta"] if b["a"] >= 1.15 else ["sobe", "desce", "aproxima"]; q = [x for x in op if x not in self.movs[-2:]] or op; m = q[(len(self.movs) + len(b["k"])) % len(q)]; self.movs.append(m); g = lambda v, o: float(np.clip(v, o / 2, 1 - o / 2)); d = min(dur, 9.)
        if m in ("aproxima", "afasta"):
            a = mx if not detalhe else max(mn, min(mx, .62)); z = max(mn, a * (1 - .030 - .0125 * d)); R = [r for r in b["rostos"] if b["rostos"] and r[2] * r[3] > .4 * b["rostos"][0][2] * b["rostos"][0][3]] if b["rostos"] and b["rostos"][0][3] > .1 else []
            if R and not detalhe: z = min(a, max(z, (max(r[0] + r[2] for r in R) - min(r[0] for r in R)) * 1.25, (max(r[1] + r[3] for r in R) - min(r[1] for r in R)) * 1.7 / V))
            p0, p1 = self.melhor(b, a), self.melhor(b, z); K = [[*p0, a], [*p1, z]]; K = K if m == "aproxima" else K[::-1]
        elif m in ("anda", "volta"):
            l = max(mn, min(mx, .80 if not pano else mx)) if not detalhe else max(mn, min(mx, .58)); x, y = self.melhor(b, l); dx = min(1 - l, (.030 if pano else .020) * d); x0 = g(x - dx * .62, l); x1 = g(x0 + dx, l); x0 = g(x1 - dx, l); K = [[x0, y, l], [x1, y, l]]; K = K if m == "anda" else K[::-1]
        else: l = mx; x, y = self.melhor(b, l); v = l * V; dy = min(1 - v, .034 * d * V); y0 = g(y - dy * .6, v); y1 = g(y0 + dy, v); y0 = g(y1 - dy, v); K = [[x, y0, l], [x, y1, l]]; K = K if m == "desce" else K[::-1]
        return [[None, *(round(float(v), 4) for v in k)] for k in K]

    def peca(self, b, c, l_min=.6):
        w = int(min(3600, max(2000, min(b["w"] * 1.6, W / max(.3, l_min) * 1.02)))); d = {"doc": b["k"], "w": w // 2 * 2, "c": c, "lapis": []}
        if b["jeito"] == "pagina": d["tom"] = PG
        elif b["tom"]: d["tom"] = b["tom"]
        elif b["noite"] or (b["ano"] or 2000) > 1965: d["grade"] = 1
        return d

    def recorte(self, b, aspecto, folga=2.7):
        """pedaço da imagem com esta proporção (largura / altura), em volta do rosto ou do assunto"""
        a = b["a"]; R = [r for r in b["rostos"] if r[3] > .09][:1]; fw = 1. if a <= aspecto else aspecto / a; w = fw
        if R and len([r for r in b["rostos"] if r[3] > .09]) < 3: w = min(fw, max(R[0][2] * folga, 420 / b["w"]))
        h = w * a / aspecto; cx, cy = (R[0][0] + R[0][2] / 2, R[0][1] + R[0][3] * .62) if R else b["foco"]; x0 = float(np.clip(cx - w / 2, 0, 1 - w)); y0 = float(np.clip(cy - h * .46, 0, max(0, 1 - h))); return [round(v, 4) for v in (x0, y0, x0 + w, min(1, y0 + h))]

    # ---------- planos
    def novo(self, c, i, k, t0, t1, porque, detalhe=False, fundo=False, **mais):
        """um plano de tela cheia com a imagem k, da palavra i da cena c em diante"""
        b = self.B[k]; C = self.C[c]; q = C.quando(i, -.12) if i else [c, 0]; self.gasta(k, t0, t1); self.porque.append((t0, t1, c, k, porque))
        if fundo: return {"q": q, "peca": self.peca(b, c), "cam": [[None, .5, .42, .96], [None, .5, .5, .9]], **mais}
        if b["jeito"] in ("em pe", "pequena") and not detalhe:     # foto em pé ou pequena: inteira num cartão, sobre ela mesma desfocada; as irmãs (mesmo ano, mesmo formato) entram ao lado
            pq = b["jeito"] == "pequena"; irm = [k] + [x for x, o in self.B.items() if x != k and not o.get("mao") and o["jeito"] == b["jeito"] and o["ano"] == b["ano"] and abs(o["a"] - b["a"]) < (.3 if pq else .08) and o["cor"] == b["cor"] and self.folga(x, t0) > 30 and (not pq or c in o.get("cenas", []))][:1 if pq else 2]; n_ = len(irm)
            if pq: L = min(840 if n_ > 1 else 1240, *(self.B[x]["util"] * 1.8 for x in irm), *(664 * self.B[x]["a"] for x in irm)); ws = [int(L)] * n_
            else: ws = [int(668 * self.B[x]["a"]) for x in irm]
            tot = sum(ws) + 60 * (n_ - 1); x = W / 2 - tot / 2; cs = []
            for n, (o, w) in enumerate(zip(irm, ws)):
                d = {"foto": o, "x": round(x + w / 2), "y": 538, "w": w, "giro": [-.8, .6, 1.][n % 3], **({"cor": 1} if self.B[o]["cor"] else {})}; x += w + 60
                if n: self.gasta(o, t0, t1); self.porque.append((t0, t1, c, o, "entra ao lado, da mesma série")); d.update({"q": [c, round(t0 - C.s_ini + (t1 - t0) * .42 * n / (n_ - 1), 2)]} if pq and t1 - t0 > 3.4 else {})
                cs.append(d)
            return {"q": q, "peca": self.peca(b, c), "cam": [[None, .5, .4, .96], [None, .5, .5, .9]], "cards": cs, **mais}
        cam = self.camera(b, t1 - t0, detalhe); p = {"q": q, "peca": self.peca(b, c, min(x[3] for x in cam)), "cam": cam, **mais}
        if b.get("pontos"): self.mapa(p, b, c)
        if b.get("grifa"): self.pagina(p, b, c, t0, t1)
        if b.get("lapis"): p["peca"]["lapis"] += b["lapis"]; p["peca"]["w"] = max(p["peca"]["w"], 2300)
        if b.get("cam") and not detalhe: p["cam"] = [[None, *k] if len(k) == 3 else [[c, *k[0]] if isinstance(k[0], list) else [c, k[0]] if k[0] else None, *k[1:]] for k in b["cam"]]
        return p

    def mapa(self, p, b, c):
        """círculo e nome em cada lugar, na hora em que ele é dito, e a seta de um para o outro; se os dois não cabem na tela, a câmera segue o caminho"""
        C = self.C[c]; P = b["pontos"]; L = []; ts = [C.acha(x[0]) for x in P]; V = b["a"] * .5625; o = {"cor": "preto" if not b.get("negativo") else "ouro", "esp": 20, "dur": .9}; r = .030; g = lambda v, o_: round(float(np.clip(v, o_ / 2, 1 - o_ / 2)) if o_ < 1 else .5, 4); a = self.limites(b)[0]; xs, ys = [x[1] for x in P], [x[2] for x in P]; longe = len(P) == 2 and (max(ys) - min(ys)) * 1.3 > a * V
        for n, ((nm, x, y, *tx), i) in enumerate(zip(P, ts)):
            q = C.quando(i)[1] if i is not None else 0; L.append(["volta", x, y, r, r * b["a"], q, o]) if not (longe and n) else None
            if tx: p.setdefault("placas", []).append({"faixa": nm.upper(), "tx": tx[0], "ponto": [x, y], "dx": (tx[1] if len(tx) > 1 else 420), "dy": (tx[2] if len(tx) > 2 else 0), "alt": 70, "tam": 28, "larg": 640, **({"q": C.quando(i, .7 if longe and n else .2)} if i is not None else {})})
        if (b.get("rota") or longe) and len(P) == 2 and None not in ts: (_, x0, y0, *_), (_, x1, y1, *_) = P; q = C.quando(max(ts))[1]; d = math.hypot(x1 - x0, (y1 - y0) / b["a"]); u, v = (x1 - x0) / d * r * 1.2, (y1 - y0) / d * r * 1.2; L.append(["seta", x0 + u, y0 + v, x1 - u * (not longe), y1 - v * (not longe), q, {**o, "mais": -.9 if longe else .7, "dur": 1.7 if longe else .9, "curva": .06 if longe else .10, "ponta": 60}])
        p["peca"]["lapis"] = L; p["peca"]["w"] = max(p["peca"]["w"], 3400)
        if longe:
            l = .52; v = l * V; (x0, y0), (x1, y1) = zip(xs, ys); q = lambda m: C.quando(max(ts), m); p["cam"] = [[None, g(x0 + .16, l), g(y0 + .10 * v, v), l], [q(-1.0), g(x0 + .17, l), g(y0 + .06 * v, v), l * .97], [q(.9), g(x1, l), g(y1 + .10 * v, v), l], [None, g(x1 + .01, l), g(y1 + .08 * v, v), l * .97]]; return
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; l = min(a, max((max(xs) - min(xs)) * 1.7, (max(ys) - min(ys)) * 1.75 / V, .34)); p["cam"] = [[None, g(cx, a), g(cy, a * V), a], [None, g(cx, l), g(cy + .03 * l * V, l * V), l]]

    def dito(self, k, c, t0, t1):
        """os trechos grifados desta página que a voz diz entre t0 e t1"""
        C = self.C[c]; return [g for g in self.B[k].get("grifa") or [] if (i := C.acha(g[1])) is not None and t0 - .4 <= C.t(i) < t1 - .3]

    @staticmethod
    def margens(im):
        """quanto da página é papel em branco em cima e embaixo, de 0 a 1"""
        g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (600, 900), interpolation=cv2.INTER_AREA)[:, 30:570]; ys = np.flatnonzero((g < np.median(g) * .62).sum(1) > 4); return (float(ys[0]) / 900, 1 - float(ys[-1]) / 900) if len(ys) else (.4, .4)

    LIVRE = 196 / H, 880 / H                                        # faixa da tela entre a tarja e a legenda, onde fica o texto grifado

    def pagina(self, p, b, c, t0, t1):
        """página impressa: a câmera vai a cada trecho antes de a voz chegar nele, e o marca-texto passa enquanto ela fala. O trecho fica sempre abaixo da tarja e acima da legenda;
        perto da borda, a câmera avança sobre o papel em branco. Sem trecho dito neste plano, mostra o começo do texto"""
        C = self.C[c]; im = self.pc.imagem(b["k"]); V = im.shape[1] / im.shape[0] * .5625; mx = min(1., 1 / V) * .985; za, zb = self.LIVRE; ma, mb = self.margens(im); G = []; p["peca"]["w"] = 2600
        for frase, q0, q1 in self.dito(b["k"], c, t0, t1):
            cx, certeza = (frase, 1.) if isinstance(frase, list) else O.grifo(im, frase)
            if certeza < .6: print(f'  ! "{b["k"]}": não achei na página a frase "{frase[:50]}" (certeza {certeza:.2f})', flush=True); continue
            i, j = C.acha(q0), C.acha(q1); p["peca"]["lapis"].append(["marca", cx, q0, q1, {"c": c, "mais": .4}]); G.append((i, j if j is not None and j >= i else i, cx))
        G.sort(key=lambda g: g[0]); preso = lambda y, v: float(np.clip(y, v / 2 - .8 * ma, 1 - v / 2 + .8 * mb)) if v < 1 else .5
        if not G: v = mx * V; y = preso(max(ma, .02) + (.5 - za - .03) * v, v); p["cam"] = [[None, .5, round(y, 4), round(mx, 4)], [None, .5, round(preso(y + .05 * v, v), 4), round(mx, 4)]]; return
        lados = lambda L: [f(r[i] for *_, cx in L for r in cx) for i, f in enumerate((min, min, max, max))]; x0, _, x1, _ = lados(G); l = float(np.clip((x1 - x0) * 1.35, .62, mx)); gr = []
        for g in G:
            if gr and (z := lados(gr[-1] + [g]))[3] - z[1] <= (zb - za) * l * V * .96: gr[-1].append(g)
            else: gr.append([g])
        def alvo(L, l, desce=0.):
            """centro da câmera que deixa o trecho no meio da faixa livre; desce = quanto o trecho fica abaixo do meio (em alturas de tela)"""
            x0, y0, x1, y1 = lados(L); v = l * V; a, z = y1 + (.5 - zb) * v, y0 + (.5 - za) * v; y = (y0 + y1) / 2 + (.03 - desce) * v; y = float(np.clip(y, a, z)) if a <= z else y0 + (.5 - za) * v; return round(float(np.clip((x0 + x1) / 2, l / 2, 1 - l / 2)), 4), round(preso(y, v), 4), round(l, 4)
        K = [[None, .5, *alvo(gr[0], mx, .10)[1:]]]
        for n, L in enumerate(gr):
            if n: K.append([C.quando(L[0][0], -.3), *alvo(L, l, .05)])
            if n + 1 < len(gr): j, k = L[-1][1], gr[n + 1][0][0]; sai = max(C.t(L[0][0]) + .6, min(C.p[j][1] + .15, C.t(k) - 1.3)); K.append([[c, round(sai - C.s_ini, 2)], *alvo(L, l)])
        p["cam"] = [*K, [None, *alvo(gr[-1], l)]]

    def corta(self, C, t0, t1, n):
        """n - 1 pontos de corte entre t0 e t1, nas pausas da fala (fim de frase vale mais que vírgula)"""
        B = [(C.t(i), i, 0.) for i in C.frases] + [(C.t(i), i, 1.1) for i in C.virgulas]; L = []; ant = t0
        for k in range(1, n):
            alvo = t0 + (t1 - t0) * k / n; v = [(abs(t - alvo) + pena, t, i) for t, i, pena in B if t - ant >= CURTO and t1 - t >= CURTO * (n - k)]
            if v: _, t, i = min(v); L.append((t, i)); ant = t
        return L

    def foto(self, c):
        """cena contada com imagens: cada uma entra na palavra que fala dela"""
        C = self.C[c]; s = C.s; Q = [q for q in self.chamadas(c) if C.ini - .3 <= C.t(q[0]) < C.fim - .8]; cheias = [(C.t(i), i, p, k) for i, p, k in Q if self.B[k]["jeito"] != "cartao"]; cartoes = [(C.t(i), i, p, k) for i, p, k in Q if self.B[k]["jeito"] == "cartao"]; usa, sobra = [], []
        for e in sorted(cheias, key=lambda e: (-e[2], self.folga(e[3], e[0]) < 40, -min(self.B[e[3]]["w"], 2400), e[0])):      # as mais certas primeiro; quem ficar perto demais de outra vira reserva
            (usa if all(abs(e[0] - u[0]) >= (1.9 if e[2] == u[2] == 10 else CURTO) for u in usa) and C.fim - e[0] >= 1.6 else sobra).append(e)
        res = [k for k, b in self.B.items() if c in b.get("cenas", []) and not any(k == q[2] for q in Q) and b["jeito"] != "cartao"] + [e[3] for e in sobra]; bg = s.get("bg")
        if bg in self.B and self.B[bg]["jeito"] != "cartao" and bg not in res and bg not in [e[3] for e in usa]: res.append(bg)
        if s["t"] == "photo" and bg in self.B and self.B[bg]["jeito"] == "cartao" and c in self.B[bg].get("cenas", [c]) and not any(k == bg for *_, k in cartoes): cartoes.insert(0, (C.ini, 0, 5, bg))
        pega = lambda t, evita=(): next((k for k in sorted(res, key=lambda k: self.folga(k, t) < 45) if k not in evita and self.folga(k, t) > 20), None); cortes = []
        for t, i, p, k in sorted(usa):
            f = max([j for j in C.frases if j <= i], default=0); ini = C.t(f) if f else C.ini
            if t - ini < 2.1 and not any(ini <= u[0] < t for u in cortes): cortes.append((ini, f, k, f'fala em "{" ".join(x[3] for x in C.p[i:i + 2]).strip(",.:;")}"'))
            else: cortes.append((t, i, k, f'fala em "{" ".join(x[3] for x in C.p[i:i + 2]).strip(",.:;")}"'))
        if not cortes or cortes[0][0] - C.ini > .4:
            k = pega(C.ini, [x[2] for x in cortes])
            if k is None and cortes: cortes[0] = (C.ini, 0, *cortes[0][2:])
            else: k = k or self.reserva(C.ini, c); cortes.insert(0, (C.ini, 0, k or (bg if bg in self.B and self.B[bg]["jeito"] != "cartao" else self.reserva(C.ini, c, (), True)), "abre a cena")); self.falta += [] if k else [(C.ini, c, C.ini)]
        planos = []; lim = [x[0] for x in cortes[1:]] + [C.fim]
        for (t0, i0, k, pq), t1 in zip(cortes, lim):
            partes = [(t0, i0, k, pq, False)]; meus = [e for e in cartoes if t0 - .01 <= e[0] < t1]
            gr = bool(self.dito(k, c, t0, t1))
            if t1 - t0 > (13 if gr else LONGO):                         # a página fica enquanto o marca-texto anda
                for t, i in self.corta(C, t0, t1, math.ceil((t1 - t0) / IDEAL - .25)):
                    if any(0 <= t - e[0] < 5 or 0 <= e[0] - t < .3 for e in meus): continue
                    o = pega(t, [x[2] for x in partes]); mx, mn = self.limites(self.B[k])
                    if o: partes.append((t, i, o, "descansa o plano longo", False))
                    elif mn < .72 and not partes[-1][4] and not self.B[k].get("pontos") and not self.B[k].get("grifa") and (self.B[k]["a"] >= .95 or self.B[k]["rostos"]): partes.append((t, i, k, "detalhe da mesma imagem", True))
                    elif (r := self.reserva(t, c, [x[2] for x in partes])): partes.append((t, i, r, "do mesmo capítulo", False))
                    elif not any(abs(C.t(j) - t) < 1.5 for j, _ in C.datas()) and not (gr and t1 - t0 < 13): self.falta.append((t, c, t))      # a folhinha e o marca-texto já trazem novidade nessa hora
            for n, (a, i, o, por, det) in enumerate(partes):
                z = partes[n + 1][0] if n + 1 < len(partes) else t1; mm = [e for e in meus if a - .01 <= e[0] < z][:3]; inset = self.B[o]["jeito"] in ("em pe", "pequena") and not det
                if mm and inset:
                    if mm[0][0] - a >= 1.9: planos.append(self.novo(c, i, o, a, mm[0][0], por)); a, i = mm[0][0], mm[0][1]
                    p = self.novo(c, i, o, a, z, por, fundo=True)
                else: p = self.novo(c, i, o, a, z, por, det)
                planos.append(p)
                if mm: self.cartoes(p, c, mm, a)
        self.extras(c, planos); return planos

    def capitulo(self, c): return sum(x["t"] == "chapter" for x in self.S[:c + 1])

    def reserva(self, t, c, evita=(), qualquer=False):
        """imagem do mesmo capítulo e da mesma época que ainda não cansou; None se não houver (o motor não tapa buraco com foto de outro assunto)"""
        cp = self.capitulo(c); dele = {s.get("bg") for i, s in enumerate(self.S) if self.capitulo(i) == cp} | {k for k, b in self.B.items() if any(self.capitulo(x) == cp for x in b.get("cenas", []))}; an = [self.B[x[3]]["ano"] for x in self.porque[-4:] if x[3] in self.B and self.B[x[3]]["ano"]]; a0 = an[-1] if an else None
        L = [k for k, b in self.B.items() if not b.get("mao") and b["jeito"] in ("cheia", "em pe", "pequena") and k not in evita and (qualquer or c in b.get("cenas", [c]) or self.E.get(k, {}).get("livre")) and not b.get("pontos") and not b.get("grifa") and (qualquer or k in dele and self.folga(k, t) > 35 and (not a0 or not b["ano"] or abs(b["ano"] - a0) <= 12))]
        return min(L, key=lambda k: (k not in dele, len(self.usos.get(k, [])) * 14 + max(0, 60 - self.folga(k, t)) + min(40, abs((self.B[k]["ano"] or a0 or 0) - (a0 or self.B[k]["ano"] or 0))), k), default=None)

    def cartoes(self, p, c, mm, t0):
        """retratos por cima da imagem, na hora em que cada pessoa é citada; o nome vai na faixa, uma vez por vídeo"""
        C = self.C[c]; n = len(mm); xs = {1: [960], 2: [620, 1300], 3: [430, 960, 1490]}[n]; cs = p.setdefault("cards", [])
        for (t, i, _, k), x in zip(mm, xs):
            b = self.B[k]; r = b.get("cartao") or (self.recorte(b, .78, 2.9) if b["rostos"] else [0, 0, 1, 1]); a = (r[2] - r[0]) / (r[3] - r[1]) * b["a"]; h = 640 if n < 3 else 560; w = int(min(h * a, 640, (r[2] - r[0]) * b["w"] * 1.9)); d = {"foto": k, "recorte": r, "x": x, "y": 520, "w": w, "giro": [-1., 1.1, -.8][cs.__len__() % 3], **({"cor": 1} if b["cor"] else {})}; self.gasta(k, t, t + 4); self.porque.append((t, t, c, k, "retrato"))
            if t - t0 > 1.3: d["q"] = C.quando(i)
            if b.get("placa") and n == 1 and k not in self.nplaca: self.lado ^= 1; d["x"] = 600 if self.lado else 1320; self.nplaca.add(k); tx = b["placa"][1:]; p.setdefault("placas", []).append({"faixa": b["placa"][0], **({"tx": tx[0]} if tx else {}), "x": 1270 if self.lado else 650, "y": 510, "alt": 92, "tam": 32, "larg": 860, **({"q": C.quando(i, .35)} if "q" in d else {})})
            cs.append(d)

    def extras(self, c, planos):
        """folhinha para data completa e citação para a frase que a narração não lê"""
        C = self.C[c]; s = C.s; ts = [self.F.quando(p["q"], p) for p in planos] + [C.fim]
        for i, d in C.datas()[:1]:
            t = C.t(i)
            if not C.ini - .3 <= t < C.fim: continue
            n = max(k for k in range(len(planos)) if ts[k] <= t + .2); p = planos[n]
            cd = p.get("cards", []); lado = len(cd) == 1 and p["peca"].get("doc") == cd[0]["foto"] and cd[0]["w"] / max(.3, self.B[cd[0]["foto"]]["a"]) > 300 and "recorte" not in cd[0]
            if t - self.ult_data < 50 or cd and not lado or ts[n + 1] - t < 2.2 or p["peca"].get("doc") and (self.B[p["peca"]["doc"]].get("pontos") or self.B[p["peca"]["doc"]].get("grifa")): continue
            fx = self.B[p["peca"]["doc"]]["foco"][0]
            if lado: cd[0].update({"x": 1160, "w": min(cd[0]["w"], 1120)}); fx = 1.
            p.setdefault("sobre", []).append({"data": d, "x": 1590 if fx < .56 else 330, "y": 470, "q": C.quando(i) if i else [c, .2]}); self.ult_data = t
        if s["t"] == "fact" and s.get("sub") and planos:
            dito = {x[2] for x in C.p}; ws = [norm(w) for w in s["sub"].split() if len(norm(w)) > 3 or norm(w).isdigit()]; tapa = lambda p: p.get("cards") or p.get("sobre") or p["peca"].get("lapis"); n = next((k for k in range(len(planos)) if ts[k + 1] - ts[k] >= 3.6 and not tapa(planos[k])), None); i_ = C.acha(" ".join(s["big"].split()[:2])) or 0; t_ = C.t(i_) if i_ else 0; m_ = next((k for k in range(len(planos)) if ts[k] - .1 <= t_ < ts[k + 1] - 2.2 and not tapa(planos[k])), None) if i_ else None; n = m_ if m_ is not None else n
            if ws and sum(w in dito for w in ws) / len(ws) < .6 and n is not None: planos[n].setdefault("placas", []).append({"faixa": s["big"], "tx": s["sub"], "esq": 90, "base": 872, "alt": 66, "tam": 29, "larg": 820, "lado": 1, "q": C.quando(i_, .1) if m_ is not None and t_ - ts[n] > .9 else [c, round(ts[n] - C.s_ini + .9, 2)]}); self.porque.append((ts[n], ts[n], c, "", f'placa "{s["big"]}": a voz não diz'))
        if s["t"] == "quote":
            dito = {x[2] for x in C.p}; ws = [norm(w) for w in s["q"].split() if norm(w)]; lido = sum(w in dito for w in ws) / len(ws)
            if lido < .7:
                nome = [norm(w) for w in s["who"].split(",")[0].split() if norm(w)][:2]; dz = next((i for i in range(len(C.p) - 1) if [C.p[i][2], C.p[i + 1][2]] == nome), None); k = [i for i in C.frases if C.fim - C.t(i) >= 4.6 and C.t(i) - C.ini > 1.5 and (dz is None or i > dz)] or [i for i in C.frases if C.fim - C.t(i) >= 4.6 and C.t(i) - C.ini > 1.5]
                pag = lambda t: bool(planos[max(k for k in range(len(planos)) if ts[k] <= t + .3)]["peca"].get("lapis")); k = [i for i in k if not pag(C.t(i))]      # texto por cima de texto, nunca: a página grifada já é a citação
                if not k and pag(C.ini): return
                i = (k[0] if dz is not None else k[-1]) if k else 0; t = C.t(i) if i else C.ini; ate = next((x for x in C.frases if C.t(x) - t >= 5.5 and C.fim - C.t(x) >= 2.5), None)       # entra logo depois de a voz dizer quem falou e sai quando o assunto muda
                fim = C.t(ate) - .5 if ate else C.fim; n = max(k for k in range(len(planos)) if ts[k] <= t + .3); asp = {"aspas": s["q"], "quem": s["who"], "esq": 90, "base": 872, **({"ate": C.quando(ate, -.5)} if ate else {})}
                for m in range(n, len(planos)):
                    if m > n and (ts[m] >= fim or planos[m]["peca"].get("lapis")): break
                    p = planos[m]; p.setdefault("sobre", []).append({**asp, **({"fixo": 1} if m > n else {"q": C.quando(i, .2)} if i else {"q": [c, .6]})})
                    if p.get("cards"): k_ = p["cards"][0]; p["cards"] = [{**{x: v for x, v in k_.items() if x != "q"}, "x": 1486, "w": int(min(k_["w"], 700, 620 * self.B[k_["foto"]]["a"]))}]; p["sobre"][-1]["larg"] = 1000      # citação ao lado da foto em cartão, nunca por cima dela
            elif planos and not planos[-1].get("cards") and not planos[-1]["peca"].get("lapis") and C.t(max(C.frases, default=0)) < C.fim: i = max((j for j in C.frases), default=0); planos[-1].setdefault("placas", []).append({"faixa": s["who"].split(",")[0].upper(), "mi": s["who"].split(",", 1)[1].strip() if "," in s["who"] else "", "x": 480, "y": 760, "alt": 64, "tam": 28, "q": C.quando(i)} if i and self.F.quando(planos[-1]["q"], planos[-1]) <= C.t(i) else {"faixa": s["who"].split(",")[0].upper(), "mi": s["who"].split(",", 1)[1].strip() if "," in s["who"] else "", "x": 480, "y": 760, "alt": 64, "tam": 28})

    def painel(self, c, itens, kick="", seta=False):
        """colunas com foto, faixa e texto: cada uma entra quando a voz chega nela"""
        C = self.C[c]; n = len(itens); area = 1660 if n > 2 else 1420; vao = 64 if n < 4 else 40; w = min(600, (area - vao * (n - 1)) / n); tot = w * n + vao * (n - 1); ns = [p[2] for p in C.p]; T = []
        pede = self.E.get("_colunas", {}).get(str(c)) or [None] * n
        for (rot, tx), w_ in zip(itens, pede):                     # a palavra que traz a coluna
            if w_ is not None: T.append(C.t(C.acha(w_)) if w_ else None); continue
            i = C.acha(rot) if rot else None; ws = [norm(x) for x in (rot + " " + tx).split() if len(norm(x)) > 4]
            if i is None: i = next((j for j, x in enumerate(ns) if any(x[:6] == y[:6] for y in ws)), None)
            T.append(C.t(i) if i is not None else None)
        T[0] = C.ini + .3 if T[0] is None or T[0] - C.ini < 2.5 else T[0]
        for j in range(1, n):
            if T[j] is not None and T[j] < max(x for x in T[:j] if x is not None) + 1.: T[j] = None
        for j in range(1, n):
            if T[j] is None: z = next(((T[m], m) for m in range(j + 1, n) if T[m] is not None), (max(T[j - 1] + 1.5, C.fim - 2.2), n)); T[j] = T[j - 1] + (z[0] - T[j - 1]) / (z[1] - j + 1)
        col = {j: k for k, b in self.B.items() for x, j in b.get("coluna", {}).items() if x == str(c)}; tem = bool(col); ap = .74 if tem and all(self.B[k]["a"] < .92 for k in col.values()) else 1.5 if n < 4 else 1.2; hf = min(430, w / ap); topo = round(min(270, 176 + max(0, 714 - hf - 225) / 2)) if tem else 400; yp = topo + (hf - 6 if tem else 0); cards, placas, q = [], [], [[c, round(t - C.ini, 2)] for t in T]; desenho = []; x0 = W / 2 - tot / 2; big = (74 if n < 4 else 60) if tem else (112 if n < 4 else 80)
        for j, (rot, tx) in enumerate(itens):
            x = x0 + w / 2 + j * (w + vao); k = col.get(j + 1)
            if k: b = self.B[k]; r = b.get("cartao") or (self.recorte(b, ap, 3.4) if ap > 1 or b["rostos"] else [0, 0, 1, 1]); cards.append({"foto": k, "recorte": r, "x": round(x), "y": round(topo + hf / 2), "w": int(min(w - 20, hf * (r[2] - r[0]) / (r[3] - r[1]) * b["a"])), "giro": [-.9, .7, -.5, .9][j % 4], "q": q[j], "apaga": False, **({"cor": 1} if b["cor"] else {})}); self.gasta(k, T[j], C.fim); self.porque.append((T[j], C.fim, c, k, f"coluna {j + 1} do painel"))
            elif tem: self.falta.append((T[j], c, T[j], f"coluna {j + 1} do painel"))
            placas.append({"faixa": rot.upper(), "tx": tx, "x": round(x), "topo": round(yp), "alt": big, "tam": (31 if n > 2 else 34) if tem else 40 if n < 4 else 34, "larg": int(w), "q": [c, round(q[j][1] + .25, 2)]})
            if j and (seta or C.s["t"] == "timeline"): desenho.append(["linha", x - w - vao, yp + 52, x, yp + 52, {"q": q[j][1], "cor": "ouro", "esp": 9, "dur": .6, "c": c}])      # passa por trás das faixas
        if kick: desenho.append(self.rotulo(kick, cards))
        return {"q": [c, 0], "peca": {"quadro": desenho, "tam": [W, H], "c": c, "semente": 20 + c, "janela": False}, "cam": [[None, .5, .5, 1.]], "parado": True, "cards": cards, "placas": placas}

    def cena(self, c):
        """os planos da cena, com as placas de nome pedidas no imagens.json"""
        P = self.monta(c); C = self.C[c]
        for x in self.E.get("_placas", {}).get(str(c), []):
            i = C.acha(x["q"])
            if i is None: raise SystemExit(f'placa da cena {c}: a narração não diz "{x["q"]}"')
            p = [p for p in P if self.F.quando(p["q"], p) <= C.t(i) + .1][-1]; p.setdefault("placas", []).append({"faixa": x["faixa"], "tx": x.get("tx", ""), "esq": 90, "base": 872, "alt": 66, "tam": 29, "larg": 820, "q": C.quando(i)}); y = p["placas"][-1]; asp = next((o for o in p.get("sobre", []) if "aspas" in o and not ("ate" in o and self.F.quando(o["ate"], p) <= C.t(i) + .5)), None)
            if asp and (asp.get("fixo") or self.F.quando(asp["q"], p) < C.t(i) + 2): y.pop("base"); y["topo"] = 206      # a citação já está embaixo: o nome sobe
            elif asp: y["ate"] = [asp["q"][0], asp["q"][1], (asp["q"][2] if len(asp["q"]) > 2 else 0) - .5]
        return P

    def monta(self, c):
        C = self.C[c]; s = C.s; T = s["t"]; cfg = self.F.cfg
        if T == "chapter": return [{"q": [c, 0], "capitulo": c}]
        if (e := self.E.get("_esquemas", {}).get(str(c))): return self.esquema(c, e)
        if T == "title": k = s.get("bg") or self.reserva(C.ini, c, (), True); return [self.novo(c, 0, k, C.ini, C.fim, "fundo do título", sobre=[{"titulo": cfg["title"], "kick": cfg.get("titleKick", ""), "mi": cfg.get("subtitle", ""), "y": 520, "q": [c, .5]}])]
        if T == "name":
            k = s.get("bg") or next((x for x, o in self.B.items() if c in o.get("cenas", [])), None) or self.reserva(C.ini, c, (), True); b = self.B[k]; res = [x for x, o in self.B.items() if c in o.get("cenas", []) and x != k]; f = res[0] if res else self.reserva(C.ini, c, (k,), True); r = b.get("cartao") or self.recorte(b, .80, 2.9); a = (r[2] - r[0]) / (r[3] - r[1]) * b["a"]; w = int(min(680 * a, (r[2] - r[0]) * b["w"] * 2.1)); i = next((i for p in s["name"].split() if (i := C.acha(p)) is not None), 0); p = self.novo(c, 0, f, C.ini, C.fim, "fundo do retrato", cards=[{"foto": k, "recorte": r, "x": 590, "y": 520, "w": w, "giro": 1., **({"cor": 1} if b["cor"] else {})}], placas=[{"faixa": s["name"], "tx": s.get("role", ""), "x": 1345, "y": 510, "alt": 118, "tam": 34, "larg": 880, "q": C.quando(i) if i else [c, .5]}]); self.gasta(k, C.ini, C.fim); self.nplaca.add(k); self.porque.append((C.ini, C.fim, c, k, "retrato de quem o dossiê conta")); return [p]
        if T in ("status", "timeline", "cols") and not any(c in b.get("cenas", []) and b.get("pontos") for b in self.B.values()):
            it = s["rows"] if T == "status" else s["ev"] if T == "timeline" else s["cols"]; col = {j: k for k, b in self.B.items() for x, j in b.get("coluna", {}).items() if x == str(c)}; p = self.painel(c, it, s.get("kicker", ""), T == "cols"); ts = [self.F.quando(x["q"], p) - .25 for x in p["placas"]]; t0, antes = ts[0] - C.ini, []; k = col.get(1); depois = next((i for i in C.frases if C.t(i) - ts[-1] >= 3.2 and C.fim - C.t(i) >= 5), None)
            if t0 > 2.6: antes = self.trecho(c, 0, C.ini + t0 - .4)
            elif len(ts) > 1 and ts[1] - ts[0] > 5 and k and self.B[k]["w"] >= 1500 and self.B[k]["a"] > 1.2: f = next((C.t(i) for i in C.frases + C.virgulas if 2.6 <= C.t(i) - C.ini <= ts[1] - C.ini - 1.5), C.ini + 3.4); antes = [self.novo(c, 0, k, C.ini, f, "a foto da 1ª coluna, inteira")]; t0 = f - C.ini + .4; [x.pop("q", None) for x in (p["cards"][0], p["placas"][0])]
            self.porque.append((C.ini + max(0, t0 - .4) if antes else C.ini, C.t(depois) if depois else C.fim, c, "", "painel")); p["q"] = [c, round(t0 - .4, 2)] if antes else [c, 0]; return [*antes, p, *(self.trecho(c, depois) if depois else [])]
        if T == "end":
            ms = [k for k in dict.fromkeys(x[3] for x in self.porque if x[3])][:44]; cr = bool(s.get("credits")); L = {"peca": {"mural": ms}, "c": c}
            mi = s.get("sub") or cfg.get("endNote", ""); T_ = {norm(w) for w in cfg.get("endTitle", "").split()}; mi = "" if sum(norm(w) in T_ for w in mi.split()) >= 3 else mi
            if not cr: return [{"q": [c, 0], "peca": {"mural": ms}, "cam": [[None, .44, .30, .60], [None, .56, .46, .60]], "placas": [{"faixa": cfg.get("endTitle", "").upper(), "mi": mi, "x": 960, "y": 500, "alt": 92, "tam": 34, "q": [c, .8]}]}]
            return [{"q": [c, 0], "peca": {"mural": ms}, "cam": [[None, .56, .46, .60], [None, .44, .62, .60]], "placas": [{"faixa": "TODA SEMANA, UM NOVO DOSSIÊ", "tx": cfg.get("endCredits", ""), "x": 960, "topo": 330, "alt": 84, "tam": 25, "larg": 1180, "q": [c, .6]}]}]
        return self.foto(c)

    def trecho(self, c, i0=0, t1=None):
        """as imagens de um pedaço da cena: da palavra i0 até o segundo t1"""
        C = self.C[c]; g = C.ini, C.fim, C.frases, C.virgulas; C.ini, C.fim = C.t(i0) - .12 if i0 else C.ini, t1 or C.fim; C.frases, C.virgulas = [i for i in C.frases if i >= i0], [i for i in C.virgulas if i > i0]
        try: P = self.foto(c) if C.fim - C.ini > 1. else []
        finally: C.ini, C.fim, C.frases, C.virgulas = g
        if i0 and P: P[0]["q"] = C.quando(i0, -.12)
        return P

    # ---------- esquemas pedidos no imagens.json
    def esquema(self, c, e):
        """a cena com um esquema no meio: imagens antes, o esquema, imagens depois"""
        C = self.C[c]; i0 = C.acha(e.get("de") or e.get("diz", [str(e["conta"][0])])[0]) if e.get("de") or "conta" in e else 0; i1 = C.acha(e["ate"]) if e.get("ate") else None
        if i0 is None or e.get("ate") and i1 is None: raise SystemExit(f'esquema da cena {c}: a narração não diz "{e.get("de")}" ou "{e.get("ate")}"')
        P = self.trecho(c, 0, C.t(i0) - .3) if i0 else []; t0, t1 = C.t(i0) - .3 if i0 else C.ini, C.t(i1) - .12 if i1 else C.fim; p = self.relacao(c, e) if "pessoas" in e else self.fila(c, e, t0) if "fila" in e else self.papelao(c, e["quadro"], [], [], e.get("tam")) if "quadro" in e else self.conta(c, e); p["q"] = C.quando(i0, -.3) if i0 else [c, 0]; self.porque.append((t0, t1, c, "", "esquema")); return P + [p] + (self.trecho(c, i1) if i1 else [])

    def rotulo(self, k, cards): return ["txt", *((1736, 82) if cards else (130, 104)), k, 26, {"f": "mono", "cor": "ouro", "anc": "r" if cards else "l"}]      # com foto a tarja ocupa a esquerda: o rótulo vai para junto do selo

    def papelao(self, c, desenho, cards, placas, tam=None):
        if (k := self.C[c].s.get("kicker")) and not tam: desenho.insert(0, self.rotulo(k, cards))
        return {"peca": {"quadro": desenho, "tam": tam or [W, H], "c": c, "semente": 20 + c, "janela": False}, "cam": [[None, .5, .5, 1.]], "parado": True, "cards": cards, "placas": placas}

    def relacao(self, c, e):
        """quem é quem: retratos lado a lado e, entre eles, o que um fez com o outro; tudo entra quando a voz fala"""
        C = self.C[c]; P = e["pessoas"]; n = len(P); w, h, y = 370, 462, 422; vao = 250 if n > 2 else 420; tot = n * w + (n - 1) * vao; xs = [round(W / 2 - tot / 2 + w / 2 + j * (w + vao)) for j in range(n)]; q = lambda x, mais=0.: {} if not x.get("q") else {"q": C.quando(C.acha(x["q"]), mais)}; cards, placas, D = [], [], []
        for x, p in zip(xs, P):
            b = self.B.get(p.get("foto"))
            if b is None: D.append(["gente", x, y, 0, 1, 0, 1, "pessoa", 330, {"c": c, "cor": "apagado", "dur": .1, **({"q": C.quando(C.acha(p["q"]))[1]} if p.get("q") else {})}]); placas.append({"faixa": p["nome"], "tx": p.get("tx", ""), "x": x, "topo": y + h // 2 - 4, "alt": 60, "tam": 28, "larg": w + vao - 40, **q(p, .25)}); continue      # sem foto livre: silhueta
            cards.append({"foto": p["foto"], "recorte": b.get("cartao") or self.recorte(b, w / h, 2.7), "x": x, "y": y, "w": w, "giro": [-.9, .7, -.6][len(cards) % 3], "apaga": False, **({"cor": 1} if b["cor"] else {}), **q(p)}); placas.append({"faixa": p["nome"], "tx": p.get("tx", ""), "x": x, "topo": y + h // 2 - 4, "alt": 60, "tam": 28, "larg": w + vao - 40, **q(p, .25)}); self.gasta(p["foto"], C.ini, C.fim); self.porque.append((C.ini, C.ini, c, p["foto"], "no esquema"))
        for l in e.get("liga", []):
            a, z = xs[l["de"] - 1], xs[l["para"] - 1]; s = 1 if z > a else -1; x0, x1 = a + s * (w / 2 + 26), z - s * (w / 2 + 26); m = (x0 + x1) / 2; o = {"c": c, "cor": "ouro", "esp": 13, "dur": .6, **({"q": C.quando(C.acha(l["q"]))[1]} if l.get("q") else {})}; D.append(["seta", x0, y, x1, y, {**o, "ponta": 38, "curva": 0}] if not l.get("contra") else ["linha", x0, y, x1, y, o]); D += [["x", m, y, 27, {**o, "cor": "vivo", "mais": .5}]] if l.get("contra") else []; D.append(["txt", m, y - 66, l["diz"].upper(), 27, {**o, "f": "titulo", "cor": "creme"}])
        return self.papelao(c, D, cards, placas)

    def fila(self, c, e, t0):
        """as fotos de uma pessoa ao longo do tempo, lado a lado, cada uma com o ano: {"fila": [["jovem", "1864"], ["machado_1874", "1874"]]}"""
        L = [x for x in e["fila"] if x[0] in self.B]; n = len(L); vao = 36; w = min(340, (1720 - vao * (n - 1)) / n); h = w * 1.3; y = 520 - h * .06; x0 = W / 2 - (n * w + (n - 1) * vao) / 2 + w / 2; cards, placas = [], []
        for j, (k, ano) in enumerate(L):
            b = self.B[k]; q = [c, round(max(0, t0 - self.C[c].s_ini) + .3 + j * .55, 2)]; x = round(x0 + j * (w + vao)); self.gasta(k, t0, t0 + 6); self.porque.append((t0, t0, c, k, "na fila")); cards.append({"foto": k, "recorte": b.get("cartao") or self.recorte(b, w / h, 2.5), "x": x, "y": round(y), "w": int(w), "giro": [-.8, .6, -.5, .9, -.7][j % 5], "apaga": False, "q": q, **({"cor": 1} if b["cor"] else {})}); placas.append({"faixa": ano, "x": x, "topo": round(y + h / 2 - 14), "alt": 56, "tam": 26, "larg": int(w), "q": [c, round(q[1] + .2, 2)]})
        return self.papelao(c, [], cards, placas)

    def conta(self, c, e):
        """uma figura para cada pessoa: {"conta": [46, 146], "diz": ["46", "146"], "faixa", "tx"}"""
        C = self.C[c]; N = e["conta"]; fig = e.get("figura", "corredor"); n = max(N); col = next(k for k in (12, 16, 21, 26, 32, 40, 52) if math.ceil(n / k) * (1240 / k) * 1.12 <= 500 or k == 52); passo = 1240 / (col - 1); x0, y0 = W / 2 - 620, 205; D = []; ant = 0
        for j, (v, d) in enumerate(zip(N, e.get("diz", [str(v) for v in N]))): D.append(["gente", x0, y0, passo, col, ant, v, fig, int(passo * .84), {"c": c, "q": C.quando(C.acha(d))[1], "dur": .8 + .5 * j, "cor": ["ouro", "creme", "apagado"][j]}]); ant = v
        return self.papelao(c, D, [], [{"faixa": e["faixa"], "tx": e.get("tx", ""), "x": 960, "topo": round(y0 + math.ceil(n / col) * passo * 1.12 + 6), "alt": 80, "tam": 31, "larg": 1240, "q": C.quando(C.acha(e.get("diz", [str(N[0])])[0]), .3)}])

    def passagens(self, L):
        """a passagem de cada plano para o seguinte"""
        ult = []; an = lambda p: self.B[p["peca"]["doc"]]["ano"] if p.get("peca", {}).get("doc") in self.B else None
        for a, b in zip(L, L[1:]):
            if "capitulo" in a or "capitulo" in b or "trans" in b: ult.append(b.get("trans", "corte")); continue
            ya, yb, mesma = an(a), an(b), a["q"][0] == b["q"][0]; frase = b["q"][1] == 0 or any(self.F.quando(b["q"], b) + .12 - self.C[b["q"][0]].t(i) < .02 and self.F.quando(b["q"], b) + .12 - self.C[b["q"][0]].t(i) > -.02 for i in self.C[b["q"][0]].frases); t = "corte"
            if self.S[b["q"][0]]["t"] in ("title", "end") and not mesma: t = "fusao"; b["dur"] = 1.2
            elif ya and yb and abs(ya - yb) >= 30 and frase and "preto" not in ult[-3:]: t = "preto"; b["dur"] = .8
            elif a.get("peca", {}).get("doc") and a["peca"]["doc"] == b["peca"].get("doc"): t = "corte"
            elif frase and ult[-2:] != ["fusao", "fusao"] and (mesma or "quadro" in b["peca"] or ult[-2:] == ["corte", "corte"]): t = "fusao"; b["dur"] = .8
            if t != "corte": b["trans"] = t
            ult.append(t)

    def avisa(self):
        """o que ficou de fora, o que ainda não foi baixado e onde falta imagem"""
        us = {x[3] for x in self.porque if x[3]}; fora = [k for k in self.E if k not in us and k in self.B]; nao = [k for k in self.E if k[0] != "_" and k not in self.B and self.E[k].get("usa") is not False]
        if fora: print("imagens que ficaram de fora:", ", ".join(fora))
        if nao: print("ainda não baixadas (motor/acervo.py pega):", ", ".join(nao))
        for t, c, _, *o in sorted(self.falta): C = self.C[c]; i = max([j for j in range(len(C.p)) if C.t(j) <= t + .05], default=0); print(f'falta imagem em {int(t // 60)}:{t % 60:04.1f}, cena {c}{", " + o[0] if o else ""}: "{" ".join(x[3] for x in C.p[i:i + 14])}..."')

    def adianta(self, L, espera=1.2):
        """painel que só tem o rótulo não fica vazio esperando a palavra: o primeiro item entra no máximo `espera` segundos depois do corte"""
        for p in L:
            I = [k for x in ("cards", "placas", "sobre") for k in p.get(x, [])]
            if "quadro" not in p.get("peca", {}) or len(p["peca"]["quadro"]) > 1 or not I or any("q" not in k for k in I): continue
            t = self.F.quando(p["q"], p); k = min(I, key=lambda k: self.F.quando(k["q"], p)); d = self.F.quando(k["q"], p) - t
            if d > espera + .4: self.adiantou = getattr(self, "adiantou", []) + [(p["q"][0], round(d, 1))]; k["q"] = [p["q"][0], p["q"][1], round((p["q"][2] if len(p["q"]) > 2 else 0) + espera, 2)]

    def dirige(self):
        aj = J(f"{self.V}/ajustes.json", {}); L = []; mao = 0
        for c in range(len(self.S)):
            P = self.cena(c)
            if str(c) in aj: P = aj[str(c)]; mao += len(P); [p.setdefault("mao", 1) for p in P]
            for n, p in enumerate(P):
                x = aj.get(f"{c}.{n + 1}")
                if x: p.update({k: v for k, v in x.items() if v is not None}); [p.pop(k, None) for k, v in x.items() if v is None]; p["mao"] = 1; mao += 1
            L += P
        self.falta = [x for x in self.falta if str(x[1]) not in aj]; self.passagens(L); self.adianta(L)
        for p in L: t = self.F.quando(p["q"], p); p["pq"] = next((x[4] for x in self.porque if x[2] == p["q"][0] and abs(x[0] - t) < .3 and x[4] != "retrato"), "")      # o motivo, para a prancha
        f = {k: {**self.pc.F[k], **{x: self.E[k][x] for x in ("cap", "date") if x in self.E[k]}} for k in self.E if k in self.pc.F and ("cap" in self.E[k] or "date" in self.E[k])}; D = {"feito_por": "diretor.py", "ate": len(self.S) - 1, "fotos": f, "bases": self.pc.bases, **({"capitulos": aj["capitulos"]} if "capitulos" in aj else {}), "planos": L}; arq = f"{self.V}/filme.json"; json.dump(D, open(arq + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(arq + ".tmp", arq); return L, mao


if __name__ == "__main__":
    if not sys.flags.utf8_mode: import subprocess; sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    D = Diretor(sys.argv[1]); L, mao = D.dirige(); us = {x[3] for x in D.porque if x[3]}
    if "--explica" in sys.argv: print(*[f"{int(a // 60)}:{a % 60:04.1f}  {b - a:4.1f} s  cena {c:2d}  {k or '(painel)':18s} {p}" for a, b, c, k, p in sorted(D.porque)], sep="\n")
    print(f"{len(L)} planos, {len(us)} imagens diferentes, {mao} planos ajustados à mão"); D.avisa()
