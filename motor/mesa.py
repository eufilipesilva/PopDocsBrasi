"""Mesa do arquivo: o vídeo longo contado numa mesa de pesquisa, com uma câmera que anda entre fotos, páginas e fichas.

uso:  python motor/mesa.py videos/<slug>                 monta tudo em saidas/<slug>-mesa.mp4
      python motor/mesa.py videos/<slug> --quadros 3,12.5,40   folha com estes instantes (segundos do vídeo), sem montar
      python motor/mesa.py videos/<slug> --folha 3             folha com o fim de cada plano da mesa 3 (a primeira é a 0)
      python motor/mesa.py videos/<slug> --mesa 3              só a mesa 3, em vídeo (para ver uma parte)
      python motor/mesa.py videos/<slug> --capitulo 3          o cartão do capítulo 3 e a mesa dele, em vídeo
      ... --direcao outra.json                                 usa outro arquivo de direção da pasta do vídeo

Usa a narração, a música e os tempos que o motor.py já fez (saidas/<slug>.mp4 e plan.json): não gasta crédito de voz e não
altera nada do vídeo que existe. Precisa de placa NVIDIA e de torch, opencv, pillow, numpy, ffmpeg.

COMO FUNCIONA. Cada trecho entre dois capítulos é uma mesa. As peças (foto, página, ficha, nota, citação, linha do tempo,
tabela, esquema) ficam em colunas sobre ela, e a direção diz para qual peça a câmera vai e em que palavra da narração.
Texto que é dito na narração se escreve sozinho, letra a letra, na hora em que é dito. O capítulo é um cartão parado, sem efeito.

DIREÇÃO: videos/<slug>/mesa.json (sem ele, o motor dirige sozinho a partir do scenes.json).
  anos    {"machado_1890": "1890"}      ano que aparece junto de cada foto
  mesas   lista, uma por trecho entre capítulos, na ordem:
    pecas   {"id": peça}, com um destes: {"foto": chave} {"pagina": chave, "riscos": [[x0,y0,x1,y1,quando]]} {"cena": n}
            {"nota": texto, "c": cena} {"registro": [[rótulo, texto]], "c": cena} {"esquema": [itens], "tam": [l,a], "c": cena}
    colunas [["id", "id"], ["id"]]      da esquerda para a direita, de cima para baixo
    planos  {"cena": [[quando, alvo, alvo...]]}   alvo: "id" (peça inteira), "id#2" (2ª linha da peça),
            "id@x0,y0,x1,y1" (parte da peça, de 0 a 1), "tudo" (a mesa inteira)
  quando  palavra ou frase da narração daquela cena ("Capitu", "Capitu#2" = 2ª vez) ou segundos desde o começo dela.
"""
import difflib, hashlib, json, math, os, re, subprocess, sys, time, unicodedata
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import tipografia as TIP
W, H, FPS = 1920, 1080, 30
MESA = "mesa.json"
NUNCA, TIQUE = 32767, 200                       # tinta que ainda não apareceu; tempos guardados em 1/200 s
TINTA, OURO, OURO_ESC, CINZA = (34, 29, 22), (206, 158, 62), (150, 106, 28), (110, 98, 78)
CORES = {"tinta": TINTA, "ouro": OURO, "ouro_esc": OURO_ESC, "cinza": CINZA, "vermelho": (150, 42, 32), "verde": (58, 98, 66), "batata": (176, 136, 82), "creme": (238, 228, 204)}
SEG = (110, 96, 1810, 872)                      # área livre da tela para fichas (a legenda fica embaixo)
GRAO = np.random.default_rng(7).normal(0, 1, (1500, 2600)).astype(np.float32)


def norm(w): return "".join(c for c in unicodedata.normalize("NFD", w.lower()) if c.isalnum())
_fontes = {}
def fonte(nome, tam, peso=600):
    k = (nome, int(tam), peso)
    if k not in _fontes:
        f = ImageFont.truetype(f"{AQUI}/fontes/{nome}.ttf", int(tam))
        if nome == "Oswald": f.set_variation_by_axes([peso])
        elif nome.startswith("Source"): f.set_variation_by_axes([peso, min(60, max(8, tam / 2))])
        _fontes[k] = f
    return _fontes[k]
osw = lambda t, p=600: fonte("Oswald", t, p)
mono = lambda t: fonte("Plex", t)
serif = lambda t, p=500, it=False: fonte("SourceSerif-Italic" if it else "SourceSerif", t, p)


def quebra(texto, f, larg):
    """linhas de até `larg` px, equilibradas (a última não fica com uma palavra só)"""
    def corta(l):
        out, cur = [], ""
        for p in texto.split():
            if cur and f.getlength(cur + " " + p) > l: out.append(cur); cur = p
            else: cur = (cur + " " + p).strip()
        return out + [cur]
    base = corta(larg)
    if len(base) > 1:
        a, b = larg * .4, larg
        for _ in range(12):
            m = (a + b) / 2
            if len(corta(m)) > len(base) or max(f.getlength(x) for x in corta(m)) > larg: a = m
            else: b = m
        return corta(b)
    return base


# ------------------------------------------------------------------ tempo das palavras
class Fala:
    """a narração de cada cena, palavra por palavra, em segundos do vídeo"""
    def __init__(self, plano, palavras):
        self.P = plano; self.c = []
        for p in plano: self.c.append([(a, b, norm(w)) for a, b, w in palavras if p["start"] <= (a + b) / 2 < p["start"] + p["dur"] and norm(w)])

    def ini(self, c): return self.P[c]["start"]
    def fim(self, c): return self.P[c]["start"] + self.P[c]["dur"]

    def achar(self, c, q):
        if isinstance(q, (int, float)): return self.ini(c) + q
        txt, _, n = str(q).partition("#"); alvo = [norm(x) for x in txt.split() if norm(x)]; ws = [w[2] for w in self.c[c]]; n = int(n or 1)
        for k in range(len(ws) - len(alvo) + 1):
            if ws[k:k + len(alvo)] == alvo:
                n -= 1
                if n == 0: return self.c[c][k][0]
        raise SystemExit(f'cena {c}: "{q}" não está na narração: {" ".join(ws)}')

    def legendas(self, c):
        """[(início, fim, texto)] das legendas da cena, na hora em que a voz diz cada uma (as do plano dividem o tempo por estimativa e chegam a atrasar 2 s)"""
        S = self.P[c]["subs"]; ws = self.c[c]; a = [(i, norm(w)) for i, x in enumerate(S) for w in x[2].split() if norm(w)]; t = [[] for _ in S]
        for b in difflib.SequenceMatcher(a=[w for _, w in a], b=[w[2] for w in ws], autojunk=False).get_matching_blocks():
            for k in range(b.size): t[a[b.a + k][0]] += ws[b.b + k][:2]
        L = [[min(v) - .08, max(v) + .4, x[2]] if v else [x[0] + self.ini(c), x[1] + self.ini(c), x[2]] for v, x in zip(t, S)]
        for p, q in zip(L, L[1:]): p[1] = q[0] if q[0] - p[1] < .5 else max(p[1], p[0] + 1.)      # sem piscar entre uma e outra, e nunca duas ao mesmo tempo
        return [tuple(x) for x in L if x[1] > x[0]]

    def letras(self, c, texto, q=None, min_ok=.8, vel=30):
        """(tempo de cada letra do texto, palavras faladas com ele). Texto que a narração diz sai junto com a voz; o resto é batido à máquina a partir de q"""
        pos = [(m.start(), m.end(), norm(m.group())) for m in re.finditer(r"\S+", texto)]; pos = [p for p in pos if p[2]]; t = np.full(len(texto), np.nan); ws = self.c[c]; falado = []
        if q is None or not isinstance(q, (int, float)):
            seq = [p[2] for p in pos]; alvo = [w[2] for w in ws]; de = 0 if q is None else next((i for i, w in enumerate(ws) if w[0] >= self.achar(c, q) - .01), 0)
            sm = difflib.SequenceMatcher(a=seq, b=alvo[de:], autojunk=False); bl = [b for b in sm.get_matching_blocks() if b.size]
            if bl and pos:      # só vale um trecho seguido da fala, não palavras soltas espalhadas pela cena
                maior = max(bl, key=lambda b: b.size); bl = [b for b in bl if abs((b.b - b.a) - (maior.b - maior.a)) <= 3]
                if sum(b.size for b in bl) / len(seq) >= min_ok:
                    for b in bl:
                        for k in range(b.size):
                            i0, i1, _ = pos[b.a + k]; a, z, w = ws[de + b.b + k]; falado.append((a, w)); t[i0:i1] = a - .04 + np.arange(i1 - i0) / max(1, i1 - i0) * min(.5, (z - a) * .85)
                    ok = np.flatnonzero(~np.isnan(t)); return np.maximum.accumulate(np.interp(np.arange(len(texto)), ok, t[ok])), falado
        t0 = self.achar(c, q) if q is not None else self.ini(c) + .3
        return t0 + np.arange(len(texto)) / vel, []


# ------------------------------------------------------------------ papel
class Papel:
    """uma peça antes de ir para a mesa: papel, tinta que aparece com o tempo e o tempo de cada ponto dela"""
    def __init__(self, w, h, cor=(236, 228, 207), t0=0., textura=True):
        self.w, self.h, self.t0 = int(w), int(h), t0; g = cv2.resize(GRAO, (self.w, self.h)) if (self.h > GRAO.shape[0] or self.w > GRAO.shape[1]) else GRAO[:self.h, :self.w]
        a = np.empty((self.h, self.w, 3), np.float32); a[:] = cor
        if textura:
            a += g[..., None] * 2.1; m = cv2.resize(cv2.GaussianBlur(GRAO[:60, :90], (0, 0), 6), (self.w, self.h), interpolation=cv2.INTER_CUBIC); a += m[..., None] / (np.abs(m).max() + 1e-6) * 5
            yy = np.minimum(np.arange(self.h), np.arange(self.h)[::-1])[:, None]; xx = np.minimum(np.arange(self.w), np.arange(self.w)[::-1])[None]; a -= (14 * np.exp(-np.minimum(yy, xx) / 26.))[..., None]
        self.img = np.clip(a, 0, 255).astype(np.uint8); self.alfa = np.full((self.h, self.w), 255, np.uint8); self.ink = np.zeros((self.h, self.w, 4), np.uint8); self.tq = np.full((self.h, self.w), NUNCA, np.int16); self.tf = None
        self.fins = []; self.partes, self.falado, self.primeira, self.credito, self.giro, self.tipo = {}, [], None, None, None, ""

    def aplica(self, mask, x, y, cor, t=None, op=1., sai=None):
        """mask uint8 em (x, y). t None = já impresso no papel; número ou matriz = segundo em que cada ponto aparece; sai = matriz com o segundo em que some"""
        x, y = int(x), int(y); x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.w, x + mask.shape[1]), min(self.h, y + mask.shape[0])
        if x1 <= x0 or y1 <= y0: return
        m = mask[y0 - y:y1 - y, x0 - x:x1 - x]; a = (m.astype(np.float32) / 255 * op)[..., None]; r = np.s_[y0:y1, x0:x1]; cor = np.asarray(cor, np.float32); cor = cor[y0 - y:y1 - y, x0 - x:x1 - x] if cor.ndim == 3 else np.broadcast_to(cor, (*m.shape, 3))
        if t is None: self.img[r] = (self.img[r] * (1 - a) + cor * a + .5).astype(np.uint8); return
        if sai is not None: self.tf = np.full((self.h, self.w), NUNCA, np.int16) if self.tf is None else self.tf; self.tf[r] = np.clip((sai[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float64) - self.t0) * TIQUE, 0, NUNCA).astype(np.int16)
        self.ink[r] = np.clip(self.ink[r] * (1 - a) + np.dstack([cor, np.full(m.shape, 255, np.float32)]) * a + .5, 0, 255).astype(np.uint8); d = cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0
        q = np.broadcast_to(np.asarray(t if np.isscalar(t) else t[y0 - y:y1 - y, x0 - x:x1 - x], np.float64), d.shape); self.tq[r][d] = np.clip((q[d] - self.t0) * TIQUE, 0, NUNCA - 1).astype(np.int16); lo = float(q[d].min()) if d.any() else None; self.fins += [float(q[d].max())] if d.any() else []
        if lo is not None: self.primeira = lo if self.primeira is None else min(self.primeira, lo)

    def texto(self, x, y, s, f, cor=TINTA, t=None, anc="l", op=1.):
        """uma linha. t = tempos por letra (vetor do tamanho de s) ou None"""
        w = f.getlength(s); x = x - (w if anc == "r" else w / 2 if anc == "m" else 0); asc, desc = f.getmetrics(); p = 12
        def mascara(z): im = Image.new("L", (int(f.getlength(z)) + 2 * p + 12, asc + desc + 2 * p)); ImageDraw.Draw(im).text((p, p), z, font=f, fill=255); return np.asarray(im)
        if t is None: self.aplica(mascara(s), round(x) - p, y - p, cor, None, op); return w
        for k, ch in enumerate(s):
            if ch != " ": self.aplica(mascara(ch), round(x + f.getlength(s[:k + 1]) - f.getlength(ch)) - p, y - p, cor, float(t[k]), op)
        return w

    def bloco(self, x, y, s, f, larg, entre=1.16, cor=TINTA, t=None, anc="l"):
        """parágrafo; devolve o y logo abaixo"""
        k = 0; asc, desc = f.getmetrics(); passo = f.size * entre
        for ln in quebra(s, f, larg):
            k = s.index(ln.split()[0], k) if ln else k; self.texto(x, y, ln, f, cor, None if t is None else t[k:k + len(ln)], anc); k += len(ln); y += passo
        return y + (asc + desc - f.size) * .4

    def ret(self, x0, y0, x1, y1, cor, t=None, op=1.): self.aplica(np.full((int(y1 - y0), int(x1 - x0)), 255, np.uint8), x0, y0, cor, t, op)

    def traco(self, pts, cor, esp, t0=None, dur=.6, trac=None, treme=1.6):
        """risco à mão que vai sendo desenhado de t0 até t0 + dur, ao longo do caminho"""
        P = np.array(pts, np.float64); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, int(L[-1] / 7)); s = np.linspace(0, L[-1], n); q = np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], 1)
        q[:, 1] += treme * np.sin(s / 47 + P[0, 0]) + treme * .6 * np.sin(s / 19 + 1.3); q[:, 0] += treme * .6 * np.sin(s / 31 + P[0, 1]); o = q.min(0) - esp * 2 - 4; q -= o; wh = np.ceil(q.max(0) + esp * 2 + 4).astype(int); m = np.zeros((wh[1], wh[0]), np.uint8); T = np.zeros((wh[1], wh[0]), np.float32)
        for k in range(n - 1):
            if trac and (s[k] // trac) % 2: continue
            a, b = (np.round(z * 16).astype(int) for z in (q[k], q[k + 1])); cv2.line(m, tuple(map(int, a)), tuple(map(int, b)), 255, int(esp), cv2.LINE_AA, 4)
        if t0 is not None:
            for k in range(n - 1, -1, -1): cv2.circle(T, tuple(int(v) for v in np.round(q[k])), int(esp * 1.2 + 6), float(t0 + dur * k / max(1, n - 1)), -1)
            T[T == 0] = t0 + dur
        self.aplica(m, o[0], o[1], cor, None if t0 is None else T, .93)

    def circulo(self, cx, cy, r, cor, esp, t0=None, dur=.7, trac=None, ry=None, folga=.12):
        a = np.linspace(-2.2, -2.2 + 2 * np.pi + folga, 90); self.traco(np.stack([cx + r * np.cos(a), cy + (ry or r) * np.sin(a) + np.linspace(0, esp * .8, 90)], 1), cor, esp, t0, dur, trac, treme=1.1)

    def disco(self, cx, cy, rx, ry, cor, t=None, op=1., ang=0):
        n = int(max(rx, ry) + 6); m = np.zeros((2 * n, 2 * n), np.uint8); cv2.ellipse(m, (n * 16, n * 16), (int(rx * 16), int(ry * 16)), ang, 0, 360, 255, -1, cv2.LINE_AA, 4); self.aplica(m, cx - n, cy - n, cor, t, op)


# ------------------------------------------------------------------ peças
class Pecas:
    def __init__(self, V, cfg, cenas, fotos, dire, fala):
        self.V, self.cfg, self.S, self.F, self.D, self.fala = V, cfg, cenas, fotos, dire, fala; self.anos = dire.get("anos", {}); self.marca = cfg.get("brand", "").replace("POPDOCSBRASIL · ", "") or "DOSSIÊ"

    def arquivo(self, k):
        for e in ("jpg", "jpeg", "png", "webp"):
            for pasta in ("img", "img/mesa"):
                p = f"{self.V}/{pasta}/{k}.{e}"
                if os.path.exists(p): return p
        raise SystemExit(f'foto "{k}" não está em img/')

    def imagem(self, k):
        im = cv2.cvtColor(cv2.imdecode(np.fromfile(self.arquivo(k), np.uint8), 1), cv2.COLOR_BGR2RGB); return im

    def credito(self, k, cena=None):
        f = self.F.get(k, {}); s = self.S[cena] if cena is not None else {}; do = s.get("bg") == k and s.get("t") == "photo"
        return {"ano": str(self.anos.get(k) or (s.get("date") if do else "") or f.get("date", "")), "cap": (s.get("cap") if do else "") or f.get("cap", ""), "credito": f.get("credit", "")}

    def nova(self, d, t0):
        c = d.get("c"); 
        if "cartaz" in d: p = TIP.cartaz(self, Papel, d, t0)
        elif "quadro" in d: p = TIP.quadro(self, Papel, d, t0)
        elif "tira" in d: p = TIP.tira(self, Papel, d, t0)
        elif "doc" in d: p = TIP.documento(self, Papel, d, t0)
        elif "foto" in d: p = self.foto(d, t0)
        elif "pagina" in d: p = self.pagina(d, t0, c)
        elif "nota" in d: p = self.nota(d, t0, c)
        elif "registro" in d: p = self.tabela(d.get("rot", ""), d["registro"], d.get("fonte", ""), c, t0, d.get("q"), d)
        elif "esquema" in d: p = self.esquema(d, t0, c)
        elif "coluna" in d: p = self.coluna(d, t0)
        else: p = self.da_cena(d, t0)
        p.giro = d.get("giro"); p.entra = d.get("entra", "nota" in d or "registro" in d or "tira" in d); return p

    def papel_base(self):
        """papel antigo sem texto, para os cartazes (mesa.json: "papel")"""
        if not hasattr(self, "_pb"):
            q = self.D.get("papel"); self._pb = None
            if q: im = self.imagem(q["pagina"]); h, w = im.shape[:2]; r = q["recorte"]; self._pb = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]
        return self._pb

    def foto(self, d, t0):
        k = d["foto"]; im = self.imagem(k); h, w = im.shape[:2]; r = d.get("recorte")
        if r: im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]
        L = d.get("w") or (1560 if h > w else 2350); A = int(h * L / w); im = cv2.resize(im, (L, A), interpolation=cv2.INTER_AREA if L < w else cv2.INTER_LANCZOS4); m, pe = 54, 190; p = Papel(L + 2 * m, A + m + pe, (234, 227, 209), t0); p.img[m:m + A, m:m + L] = im
        c = p.credito = self.credito(k, d.get("c")); p.tipo = "foto"; p.miolo = (m / p.w, m / p.h, (m + L) / p.w, (m + A) / p.h); y = m + A + 34
        if c["ano"]: x = L + m; p.texto(x, y - 6, c["ano"], osw(78, 600), OURO_ESC, anc="r")
        lar = L - (osw(78).getlength(c["ano"]) + 60 if c["ano"] else 0); f = osw(64, 500)
        while f.getlength(c["cap"]) > lar and f.size > 34: f = osw(f.size - 3, 500)
        p.texto(m + 2, y + 2, c["cap"], f, TINTA); return p

    def pagina(self, d, t0, c):
        k = d["pagina"]; im = self.imagem(k); r = d.get("recorte"); h, w = im.shape[:2]
        if r: im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]
        L = d.get("w") or 1750; A = int(h * L / w); im = cv2.resize(im, (L, A), interpolation=cv2.INTER_AREA if L < w else cv2.INTER_LANCZOS4); p = Papel(L, A, t0=t0, textura=False); a = im.astype(np.float32)
        if a.reshape(-1, 3).mean(0).min() > 238: a = a * np.array([.93, .895, .81], np.float32) + cv2.resize(GRAO, (L, A))[..., None] * 1.6      # página digitalizada em branco puro: ganha cor de papel
        p.img[:] = np.clip(a, 0, 255); p.credito = self.credito(k, c); p.tipo = "foto"; p.miolo = (0, 0, 1, 1)
        for x0, y0, x1, y1, q in d.get("riscos", []): p.traco([(x0 * L, y0 * A), (x1 * L, y1 * A)], OURO, max(7, L * .0055), self.fala.achar(c, q), .75, treme=2.4)
        return p

    def nota(self, d, t0, c):
        s = d["nota"]; L = d.get("w", 1500); n = len(s); tam = d.get("tam") or (168 if n < 22 else 138 if n < 48 else 112 if n < 90 else 96); f = serif(tam, 560, d.get("it", True)) if d.get("serif") else osw(tam, 560); t, fal = self.fala.letras(c, s, d.get("q")); lin = quebra(s, f, L - 200); topo = 96 + (70 if d.get("rot") else 0)
        A = int(topo + len(lin) * f.size * 1.2 + 96 + (92 if d.get("ass") else 0)); p = Papel(L, A, (240, 234, 217), t0); p.falado = fal; p.ret(0, 0, 16, A, OURO)
        if d.get("rot"): p.texto(96, 74, d["rot"].upper(), mono(44), OURO_ESC)
        y = p.bloco(96, topo, s, f, L - 200, 1.2, TINTA, t)
        if d.get("ass"): p.texto(96, y + 26, d["ass"], mono(44), CINZA)
        borda = np.interp(np.arange(L), np.linspace(0, L, L // 22), np.random.default_rng(n).normal(0, 5, L // 22)) + 12; yy = np.arange(A)[:, None]; p.alfa[yy > A - borda[None]] = 0; p.tipo = "nota"      # embaixo o papel foi rasgado à mão
        return p

    def _cabeca(self, p, dir_="", alt=132):
        p.ret(0, 0, p.w, alt, (40, 35, 26)); p.texto(76, alt / 2 - 32, self.marca, mono(46), OURO)
        if dir_ and mono(46).getlength(self.marca + dir_) < p.w - 260: p.texto(p.w - 76, alt / 2 - 32, dir_, mono(46), (226, 216, 190), anc="r")

    def da_cena(self, d, t0):
        c = d["cena"]; s = self.S[c]; T = s["t"]; q = d.get("q"); kick = s.get("kicker", "")
        if T == "fact": return self.ficha(kick, s["big"], s.get("sub", ""), s.get("src", ""), c, t0, q)
        if T == "name": return self.ficha("", s["name"], s.get("role", ""), s.get("src", ""), c, t0, q)
        if T == "quote": return self.citacao(s["q"], s.get("who", ""), s.get("src", ""), c, t0, q)
        if T == "status": return self.tabela(kick, s["rows"], s.get("src", ""), c, t0, q, d)
        if T == "timeline": return self.linha(kick, s["ev"], s.get("src", ""), c, t0, q)
        if T == "title": return self.pasta(c, t0)
        if T == "end": return self.fim(c, t0, bool(s.get("credits")))
        raise SystemExit(f'cena {c}: não sei desenhar o tipo "{T}" na mesa; use foto, nota ou outra peça na direção')

    def ficha(self, kick, big, sub, src, c, t0, q):
        L = 1900; f = osw(230, 700); lin = quebra(big, f, L - 160)
        while (len(lin) > 2 or max(f.getlength(x) for x in lin) > L - 160) and f.size > 120: f = osw(f.size - 8, 700); lin = quebra(big, f, L - 160)
        fs = mono(58); ls = quebra(sub, fs, L - 170) if sub else []; topo = 132 + (118 if kick else 60); A = int(topo + len(lin) * f.size * 1.16 + 90 + len(ls) * 78 + 150); p = Papel(L, A, t0=t0); self._cabeca(p)
        if kick: p.texto(80, 178, kick, mono(52), OURO_ESC)
        t, p.falado = self.fala.letras(c, big, q); y = p.bloco(74, topo - f.size * .18, big, f, L - 160, 1.16, TINTA, t); y = topo + len(lin) * f.size * 1.16 + 34; fim = float(t[-1]) + .15; p.traco([(82, y), (520, y)], OURO, 9, fim, .4)
        if ls: ts, _ = self.fala.letras(c, sub, fim + .2 - self.fala.ini(c), vel=60); p.bloco(80, y + 40, sub, fs, L - 170, 1.32, (62, 54, 42), ts)
        if src: p.texto(80, A - 84, "Fonte: " + src, mono(38), CINZA)
        p.tipo = "ficha"; return p

    def citacao(self, s, who, src, c, t0, q):
        L = 2000; f = serif(132 if len(s) < 60 else 108, 560); lin = quebra(s, f, L - 330); A = int(300 + len(lin) * f.size * 1.3 + 260); p = Papel(L, A, (242, 236, 219), t0); p.texto(84, 40, "“", serif(430, 700), OURO, op=.75); t, p.falado = self.fala.letras(c, s, q); y = p.bloco(190, 250, s, f, L - 330, 1.3, TINTA, t)
        p.traco([(196, y + 50), (560, y + 50)], OURO, 8, float(t[-1]) + .15, .4); p.texto(192, y + 80, who, mono(50), (62, 54, 42)); p.texto(192, y + 150, src, mono(40), CINZA); p.tipo = "ficha"; return p

    def _q_linha(self, c, itens, q, k):
        """quando a linha k aparece: o que a direção mandou, ou o ano/rótulo dito na narração, ou as pausas da cena"""
        if isinstance(q, list) and k < len(q): return self.fala.achar(*q[k]) if isinstance(q[k], list) else self.fala.achar(c, q[k])
        a = norm(str(itens[k][0]).split()[0]); b = [norm(x) for x in str(itens[k][1]).split()]
        for t, _, w in self.fala.c[c]:
            if w == a or (len(b[0]) > 4 and w == b[0]): return t
        st = self.fala.P[c]["steps"]; return self.fala.ini(c) + (st[min(k, len(st) - 1)] if k < len(st) else st[-1] + 1.2 * (k - len(st) + 1)) + .3

    def tabela(self, kick, rows, src, c, t0, q, d):
        L = d.get("w", 1950); fa, fb = osw(92, 600), mono(60); col = int(min(620, max(fa.getlength(str(r[0])) for r in rows) + 150)); ls = [quebra(r[1], fb, L - col - 90) for r in rows]; alt = [max(178, len(x) * 80 + 84) for x in ls]; topo = 132 + (130 if kick else 50); A = int(topo + sum(alt) + (110 if src else 50)); p = Papel(L, A, t0=t0); self._cabeca(p); y = topo; tt = []
        if kick: p.texto(80, 176, kick, mono(52), OURO_ESC)
        for k, r in enumerate(rows):
            t = self._q_linha(c, rows, q, k); tt.append(t); meio = y + alt[k] / 2; p.texto(80, meio - 66, str(r[0]), fa, OURO_ESC, t + np.arange(len(str(r[0]))) / 24); tb, fal = self.fala.letras(c, r[1], None); p.falado += fal
            if not fal or tb[0] < t - .5 or tb[0] > t + 9: tb = t + .25 + np.arange(len(r[1])) / 34
            p.bloco(col, meio - len(ls[k]) * 40 - 4, r[1], fb, L - col - 90, 1.33, TINTA, tb); p.partes[str(k + 1)] = (0, max(0, (y - 30) / A), 1, min(1, (y + alt[k] + 30) / A)); y += alt[k]; p.ret(80, y - 2, L - 80, y + 1, (196, 184, 154))
        if src: p.texto(80, A - 80, "Fonte: " + src, mono(38), CINZA)
        p.tipo = "ficha"; return p

    def linha(self, kick, ev, src, c, t0, q):
        passo, m = 940, 190; L = m * 2 + passo * (len(ev) - 1) + 620; A = 900; p = Papel(L, A, t0=t0); self._cabeca(p); y = 470; T = [self._q_linha(c, ev, q, k) for k in range(len(ev))]
        for k in range(1, len(ev)): T[k] = max(T[k], T[k - 1] + .5)
        if kick: p.texto(80, 172, kick, mono(52), OURO_ESC)
        p.ret(m, y - 2, L - 90, y + 2, (196, 184, 154))
        for k, (a, s) in enumerate(ev):
            x = m + k * passo; t = T[k]
            if k: p.traco([(x - passo + 26, y), (x - 26, y)], OURO, 13, max(T[k - 1] + .4, t - .8), min(.8, t - T[k - 1]), treme=.6)
            p.disco(x, y, 25, 25, OURO, t); p.disco(x, y, 11, 11, TINTA, t); p.texto(x - 26, y - 232, a, osw(158, 700), TINTA, t + np.arange(len(a)) / 22); tb, fal = self.fala.letras(c, s, None)
            if fal and t - .4 <= tb[0] <= t + 8: p.falado += fal
            else: tb = t + .3 + np.arange(len(s)) / 34
            p.bloco(x - 24, y + 62, s, mono(60), passo - 110, 1.3, (52, 45, 34), tb); p.partes[str(k + 1)] = (max(0, (x - 150) / L), .1, min(1, (x + passo - 60) / L), 1)
        p.tipo = "ficha"; return p

    def coluna(self, d, t0):
        c = d["c"]; s = self.S[c]; tit, tx = s["cols"][d["coluna"] - 1]; L = 1650; f = mono(74); ls = quebra(tx, f, L - 170); A = int(132 + 390 + len(ls) * 98 + 130); p = Papel(L, A, t0=t0); self._cabeca(p); p.texto(80, 176, s.get("kicker", ""), mono(50), OURO_ESC); q = d.get("q"); q = self.fala.achar(c, q) if q is not None else self.fala.ini(c) + .3; p.texto(76, 236, tit, osw(176, 700), TINTA, q + np.arange(len(tit)) / 26)
        p.traco([(82, 482), (430, 482)], OURO, 9, q + .4, .35); t, p.falado = self.fala.letras(c, tx, None)
        if not p.falado or t[0] < q - .5 or t[0] > q + 9: t = q + .6 + np.arange(len(tx)) / 34
        p.bloco(80, 524, tx, f, L - 170, 1.32, (48, 41, 31), t)
        if s.get("src"): p.texto(80, A - 84, "Fonte: " + s["src"], mono(36), CINZA)
        p.tipo = "ficha"; return p

    def pasta(self, c, t0):
        """a capa do dossiê: uma pasta de cartão com o título"""
        L, A = 2700, 1750; p = Papel(L, A, (74, 60, 38), t0); p.alfa[:150, 1000:] = 0; m = np.zeros((A, L), np.uint8); cv2.line(m, (90, 238), (L - 90, 238), 255, 3); p.aplica(m, 0, 0, (150, 118, 62)); t = self.fala.ini(c) + .5
        p.texto(110, 44, self.cfg.get("titleKick", ""), mono(50), (222, 190, 120)); s = self.cfg.get("title", ""); f = osw(330, 700); lin = quebra(s, f, L - 300)
        while len(lin) > 2: f = osw(f.size - 10, 700); lin = quebra(s, f, L - 300)
        y = p.bloco(150, 380, s, f, L - 300, 1.16, (242, 232, 208), t + np.arange(len(s)) / 26); y = 380 + len(lin) * f.size * 1.16 + 90; p.traco([(160, y), (900, y)], OURO, 12, t + len(s) / 26 + .1, .5); st = self.cfg.get("subtitle", ""); p.bloco(156, y + 60, st, serif(96, 460, True), L - 320, 1.2, (228, 212, 176), t + len(s) / 26 + .5 + np.arange(len(st)) / 48); p.tipo = "ficha"; return p

    def fim(self, c, t0, cred):
        if cred: s = self.cfg.get("endCredits", ""); f = mono(46); L = 2000; ls = quebra(s, f, L - 170); A = int(132 + 150 + len(ls) * 66 + 90); p = Papel(L, A, t0=t0); self._cabeca(p); p.texto(80, 172, "CRÉDITOS", mono(52), OURO_ESC); p.bloco(80, 262, s, f, L - 170, 1.42, (48, 41, 31)); p.tipo = "ficha"; return p
        return self.ficha("", self.cfg.get("endTitle", "").upper(), "", "", c, t0, .4)

    def esquema(self, d, t0, c):
        """desenho a lápis no papel. Itens: [tipo, ..., quando] (ver o exemplo do Machado)"""
        L, A = d.get("tam", [2000, 1250]); p = Papel(L, A, (241, 235, 219), t0); g = np.zeros((A, L), np.uint8); g[::70] = 255; g[:, ::70] = 255; p.aplica(g, 0, 0, (150, 170, 176), None, .22); p.ret(0, 0, L, 10, OURO)
        if d.get("rot"): p.texto(80, 52, d["rot"], mono(50), OURO_ESC)
        for it in d["esquema"]:
            k, a, o = it[0], it[1:], {}
            if isinstance(a[-1], dict): o = a[-1]; a = a[:-1]
            cor = CORES[o.get("cor", "tinta")]; esp = o.get("esp", 9); dur = o.get("dur", .7); q = o.get("q"); ce = o.get("c", c); t = None if q is None else self.fala.achar(ce, q) + o.get("mais", 0)
            if k == "circ": p.circulo(a[0], a[1], a[2], cor, esp, t, dur, o.get("trac"), o.get("ry"))
            elif k == "disco": p.disco(a[0], a[1], a[2], o.get("ry", a[2]), cor, t, o.get("op", 1.), o.get("ang", 0))
            elif k == "linha": p.traco([(a[0], a[1]), (a[2], a[3])], cor, esp, t, dur, o.get("trac"))
            elif k == "x": r = a[2]; p.traco([(a[0] - r, a[1] - r), (a[0] + r, a[1] + r)], cor, esp, t, .22); p.traco([(a[0] + r, a[1] - r), (a[0] - r, a[1] + r)], cor, esp, None if t is None else t + .24, .22)
            elif k == "pessoa":
                x, y, r = a; n = np.linspace(np.pi, 2 * np.pi, 40); p.circulo(x, y - r * .95, r * .52, cor, esp, t, .3); p.traco(np.stack([x + r * np.cos(n), y + r * .95 + r * 1.15 * np.sin(n)], 1), cor, esp, None if t is None else t + .2, .3)
            elif k == "txt":
                f = {"osw": osw, "mono": mono, "serif": lambda z: serif(z, 520, True)}[o.get("f", "osw")](a[3]); s = a[2]; tt = None
                if t is not None: tt, fal = self.fala.letras(ce, s, q); tt = tt + o.get("mais", 0) if len(fal) else t + np.arange(len(s)) / 28; p.falado += fal
                p.texto(a[0], a[1], s, f, cor, tt, o.get("anc", "l"))
            else: raise SystemExit(f"esquema: item desconhecido {k}")
        p.tipo = "ficha"; return p


# ------------------------------------------------------------------ a mesa
def par(v, m=32): return int(math.ceil(v / m) * m)

class Mesa:
    def __init__(self, pecas, d, cenas, ini, fim, semente):
        self.ini, self.fim, self.cenas, self.d, self.fala = ini, fim, cenas, d, pecas.fala; r = np.random.default_rng(semente); P = {k: pecas.nova(v, ini) for k, v in d["pecas"].items()}; self.P = P; self.pc = pecas; gap = 230; x = 900.; cols = []
        if "tam" in d: self.w, self.h = par(d["tam"][0]), par(d["tam"][1]); self.pos = {k: (*v["em"], v.get("giro", 0.)) for k, v in d["pecas"].items()}; self._resto(r, pecas); return
        falta = [k for k in P if k not in sum(d["colunas"], []) and "sobre" not in d["pecas"][k]]
        if falta: raise SystemExit(f"peças fora das colunas: {falta}")
        for col in d["colunas"]: cols.append((x, max(P[k].w for k in col), sum(P[k].h for k in col) + gap * (len(col) - 1))); x += cols[-1][1] + gap + r.uniform(0, 60)
        self.w, self.h = par(x - gap + 900), par(max(c[2] for c in cols) + 1500); self.cad = []; meio = self.h / 2; self.pos = {}
        for col, (cx, cw, ch) in zip(d["colunas"], cols):
            y = meio - ch / 2 + r.uniform(-70, 70)
            for k in col:
                p = P[k]; g = p.giro if p.giro is not None else float(r.choice([-1, 1]) * r.uniform(.5, 1.9)) * (.55 if p.w > 2600 else 1); self.pos[k] = (cx + cw / 2 + r.uniform(-30, 30), y + p.h / 2 + d["pecas"][k].get("dy", 0), g); y += p.h + gap
        for k, v in d["pecas"].items():                           # "sobre": [peça, x, y] = centro desta em cima da outra (0 a 1 do tamanho dela)
            if "sobre" in v: b, fx, fy = v["sobre"]; cx, cy, g = self.pos[b]; q = P[b]; a = math.radians(-g); ux, uy = (fx - .5) * q.w, (fy - .5) * q.h; self.pos[k] = (cx + math.cos(a) * ux - math.sin(a) * uy, cy + math.sin(a) * ux + math.cos(a) * uy, v.get("giro", 1.4))
        self._resto(r, pecas)

    def _resto(self, r, pecas):
        self._monta(r); self._camera(); self._textos(pecas)
        for v in self.voos:                                       # a tira pousa junto com a primeira palavra dela, nunca antes de a câmera chegar perto
            v["t"] = max(self.ini + .02, v["t"])

    def _monta(self, r):
        hh, ww = self.h, self.w; veio = cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (520, 260)).astype(np.float32), (0, 0), sigmaX=26, sigmaY=.9), (ww // 2, hh // 2), interpolation=cv2.INTER_CUBIC); veio /= veio.std(); f = r.normal(0, 1, (hh // 2, ww // 2)).astype(np.float32); f = cv2.resize(1 + .13 * veio + .045 * f, (ww, hh))
        self.tex = np.empty((hh, ww, 7), np.uint8); ch = self.pc.D.get("chapa")
        if ch: im = self.pc.imagem(ch["pagina"]); h, w = im.shape[:2]; q = ch["recorte"]; self.tex[..., :3] = TIP.chapa(im[int(q[1] * h):int(q[3] * h), int(q[0] * w):int(q[2] * w)], ww, hh, ch.get("escala", 2.3))
        else:
            for c, v in enumerate((41, 35, 25)): self.tex[..., c] = np.clip(f * v, 0, 255)
        self.tex[..., 3:] = 0; self.tq = np.full((hh, ww), NUNCA, np.int16); self.tf = np.full((hh, ww), NUNCA, np.int16); self.voos = []
        for k, p in self.P.items():
            cx, cy, g = self.pos[k]; a = math.radians(-g); c, s = math.cos(a), math.sin(a); M = np.array([[c, -s, cx - c * p.w / 2 + s * p.h / 2], [s, c, cy - s * p.w / 2 - c * p.h / 2]]); p.M = M; q = np.array([[0, 0, 1], [p.w, 0, 1], [p.w, p.h, 1], [0, p.h, 1]]) @ M.T; x0, y0 = (int(max(0, v // 32 * 32)) for v in q.min(0) - 160); x1, y1 = min(ww, par(q[:, 0].max() + 190)), min(hh, par(q[:, 1].max() + 210)); wh = (x1 - x0, y1 - y0); N = M.copy(); N[:, 2] -= (x0, y0)
            rgb = cv2.warpAffine(p.img, N, wh, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(p.alfa, N, wh, flags=cv2.INTER_LINEAR); so = cv2.resize(al, (wh[0] // 4, wh[1] // 4), interpolation=cv2.INTER_AREA)
            perto = np.roll(cv2.GaussianBlur(so, (0, 0), 2.2), (2, 1), (0, 1)); longe = np.roll(cv2.GaussianBlur(so, (0, 0), 15), (11, 6), (0, 1)); so = cv2.resize(np.maximum(perto * .55, longe * .82).astype(np.uint8), wh, interpolation=cv2.INTER_LINEAR); ink = cv2.warpAffine(p.ink, N, wh, flags=cv2.INTER_LINEAR); tq = cv2.warpAffine(p.tq, N, wh, flags=cv2.INTER_NEAREST, borderValue=NUNCA)
            R = np.s_[y0:y1, x0:x1]; cobre = al > 127; self.tex[R][cobre, 3:] = 0; self.tq[R][cobre] = NUNCA; self.tf[R][cobre] = NUNCA; self.tex[R][..., 3:] = np.maximum(self.tex[R][..., 3:], ink); self.tq[R] = np.minimum(self.tq[R], tq); chega = None
            if p.tf is not None: self.tf[R] = np.where(cobre, cv2.warpAffine(p.tf, N, wh, flags=cv2.INTER_NEAREST, borderValue=NUNCA), self.tf[R])
            if p.entra:
                chega = (p.primeira if p.primeira is not None else self.ini) - .62
                if chega < self.ini + .05: chega = None
            if chega is None: self._cola(self.tex[R], rgb, al, so)
            else: self.voos.append({"id": k, "t": chega, "x": x0, "y": y0, "w": wh[0], "h": wh[1], "rgba": np.dstack([rgb, al]), "so": so, "dx": 380 * (1 if len(self.voos) % 2 else -1), "gi": math.radians(5 * (1 if len(self.voos) % 2 else -1)), "c": (cx - x0, cy - y0)})
            p.img = p.ink = p.tq = p.alfa = p.tf = None

    @staticmethod
    def _cola(dest, rgb, al, so):
        a = al[..., None].astype(np.float32) / 255; s = so[..., None].astype(np.float32) / 255; dest[..., :3] = np.clip((dest[..., :3] * (1 - s)) * (1 - a) + rgb * a + .5, 0, 255).astype(np.uint8)

    # ---------- câmera
    def canto(self, alvo):
        """(cantos do alvo no mundo, giro, é foto em tela cheia?)"""
        nome, _, r = alvo.partition("@"); nome, _, parte = nome.partition("#"); p = self.P.get(nome); r = r or (f"0,0,1,{p.janela}" if p is not None and getattr(p, "janela", None) and not parte else "")
        if p is None: raise SystemExit(f'alvo "{alvo}": peça não existe nesta mesa')
        cheia = bool(r); f = [float(v) for v in r.split(",")] if r else p.partes[parte] if parte else (0, 0, 1, 1)
        if r and p.tipo == "foto": m = p.miolo; f = (m[0] + (m[2] - m[0]) * f[0], m[1] + (m[3] - m[1]) * f[1], m[0] + (m[2] - m[0]) * f[2], m[1] + (m[3] - m[1]) * f[3])
        q = np.array([[f[a] * p.w, f[b] * p.h, 1] for a, b in ((0, 1), (2, 1), (2, 3), (0, 3))]) @ p.M.T; return q, self.pos[nome][2], cheia, p

    def enquadra(self, alvos):
        if alvos == ["tudo"]: q = np.concatenate([self.canto(k)[0] for k in self.P]); L, gi, cheia, fotos, incl = [], 0., False, False, .30
        else: L = [self.canto(a) for a in alvos]; q = np.concatenate([l[0] for l in L]); gi = L[0][1] * .72 if len(L) == 1 else float(np.mean([l[1] for l in L])) * .5; cheia = L[0][2] and len(L) == 1; fotos = any(l[3].tipo == "foto" for l in L); incl = 0. if cheia else .06
        a = math.radians(-gi); c, s = math.cos(a), math.sin(a); R = np.array([[c, -s], [s, c]]); u = q @ R; lo, hi = u.min(0), u.max(0); X0, Y0, X1, Y1 = (0, 0, W, H) if cheia else (50, 90, W - 50, 900) if alvos == ["tudo"] else SEG
        if fotos and not cheia: Y0 = 158 if len(alvos) > 1 or alvos == ["tudo"] else 40; Y1 = 1040 if len(alvos) == 1 and alvos != ["tudo"] else Y1
        z = min((X1 - X0) / (hi[0] - lo[0]), (Y1 - Y0) / (hi[1] - lo[1])); z = min(z, 1.75 if cheia else 1.0 if len(L) == 1 and L[0][3].tipo == "nota" else 1.12); m = (lo + hi) / 2 - (np.array([(X0 + X1) / 2, (Y0 + Y1) / 2]) - (W / 2, H / 2)) / z; m = R @ m; return np.array([m[0], m[1], W / z]), gi, incl

    def _camera(self):
        K = []; self.focos = []
        for c in self.cenas:
            for q, *alvos in self.d["planos"].get(str(c), []): t = self.fala.achar(c, q); K.append([max(self.ini, t + (.2 if q == 0 else -.12)), alvos])
        K.sort(key=lambda k: k[0]); K = [k for i, k in enumerate(K) if i == 0 or k[0] - K[i - 1][0] > .05]; K[0][0] = self.ini; self.K = []
        for i, (t, al) in enumerate(K):
            v, g, inc = self.enquadra(al); prox = K[i + 1][0] if i + 1 < len(K) else self.fim; self.K.append({"t": t, "v": v, "g": g, "inc": inc, "taxa": min(.0075, .055 / max(1, prox - t)), "alvos": al, "sai": prox})
        for a, b in zip(self.K, self.K[1:]):                  # quando a câmera sai de um plano e chega no outro
            _, S = self.voo(a["v"], b["v"], 0.); dur = min(2.0, max(.85, .62 + .40 * S)); b["parte"] = max(b["t"] - dur, a["t"] + min(.6, (b["t"] - a["t"]) * .35)); b["S"] = S
            ink = [f for x in a["alvos"] if x != "tudo" for f in self.P[x.partition("@")[0].partition("#")[0]].fins if a["t"] - 1 < f < b["t"] + .9]      # não sai antes da última letra (nem deixa a próxima peça esperando demais)
            if ink: b["parte"] = max(b["parte"], min(max(ink) + .38, b["t"] + .45)); b["t"] = max(b["t"], b["parte"] + min(dur, .95))
            a["sai"] = b["parte"]

    @staticmethod
    def voo(a, b, u, rho=1.12):
        """caminho de câmera suave entre dois enquadramentos (van Wijk e Nuij): afasta só o necessário e chega sem solavanco"""
        d = b[:2] - a[:2]; d1 = float(np.hypot(*d)); w0, w1 = a[2], b[2]
        if d1 < 1e-3 * min(w0, w1): S = abs(math.log(w1 / w0)) / rho; return np.array([*(a[:2] + d * u), w0 * (w1 / w0) ** u]), S
        r2 = rho * rho; b0 = (w1 * w1 - w0 * w0 + r2 * r2 * d1 * d1) / (2 * w0 * r2 * d1); b1 = (w1 * w1 - w0 * w0 - r2 * r2 * d1 * d1) / (2 * w1 * r2 * d1); r0 = -math.asinh(b0); r1 = -math.asinh(b1); S = (r1 - r0) / rho; s = u * S; k = w0 / (r2 * d1) * (math.cosh(r0) * math.tanh(rho * s + r0) - math.sinh(r0)); return np.array([*(a[:2] + d * k), w0 * math.cosh(r0) / math.cosh(rho * s + r0)]), S

    def cam(self, t):
        """(x, y, largura vista, giro, inclinação)"""
        K = self.K; i = max(0, sum(1 for k in K if k["t"] <= t) - 1)
        def vivo(k): v = k["v"].copy(); v[2] *= math.exp(-k["taxa"] * (t - k["t"])); return v
        a = K[i]
        if i + 1 < len(K) and t > K[i + 1]["parte"]:
            b = K[i + 1]; u = min(1., (t - b["parte"]) / max(.05, b["t"] - b["parte"])); u = u * u * u * (u * (6 * u - 15) + 10); v, S = self.voo(vivo(a), vivo(b), u); return (*v, a["g"] + (b["g"] - a["g"]) * u, a["inc"] + (b["inc"] - a["inc"]) * u + min(.17, .06 * b["S"]) * math.sin(math.pi * u))
        return (*vivo(a), a["g"], a["inc"])

    # ---------- textos de tela
    def _textos(self, pecas):
        """etiqueta com ano e crédito de cada foto em foco, e as legendas (some a que repetiria o texto que está sendo escrito na peça)"""
        self.cred, self.leg = [], []
        for k in self.K:
            for p in ([self.P[a.partition("@")[0].partition("#")[0]] for a in k["alvos"]] if k["alvos"] != ["tudo"] else []):
                if p.credito and p.credito["credito"]:
                    if self.cred and self.cred[-1][2] is p.credito and k["t"] - self.cred[-1][1] < 2.5: self.cred[-1][1] = k["sai"]
                    else: self.cred.append([k["t"] - .1, k["sai"], p.credito])
                    break
        for c in self.cenas:
            for a, b, s in self.fala.legendas(c):
                alv = {x.partition("@")[0].partition("#")[0] for k in self.K if k["t"] - .6 < b and k["sai"] > a + .2 for x in k["alvos"]} - {"tudo"} | {k for k, p in self.P.items() if p.tipo == "tira"}; ws = [norm(w) for w in s.split() if norm(w)]; dito = [w for x in alv for t, w in self.P[x].falado if a - .5 <= t <= b + .5]
                if sum(w in dito for w in ws) / max(1, len(ws)) < .72: self.leg.append((a, b, s))


# ------------------------------------------------------------------ desenho na placa de vídeo
class Tela:
    def __init__(self):
        import torch
        self.T = torch; self.dev = "cuda"; y, x = np.mgrid[:H, :W].astype(np.float32); v = np.clip(1.07 - .60 * (((x - W * .5) / (W * .64)) ** 2 + ((y - H * .46) / (H * .74)) ** 2) ** 1.25 * .55, .30, 1.07); self.vin = torch.from_numpy(np.maximum(v, .36)).cuda()[..., None] * torch.tensor([1.0, .985, .955], device="cuda"); r = np.random.default_rng(3); self.gr = torch.from_numpy(r.normal(0, 2.3, (10, H // 2, W // 2)).astype(np.float32)).cuda(); self.gr = torch.nn.functional.interpolate(self.gr[:, None], (H, W), mode="bilinear")[:, 0]; self.capas = {}

    def abre(self, m):
        torch = self.T; self.m = m; self.niv, self.tqs, self.tfs = [], [], []; t = torch.from_numpy(m.tex).cuda(); q = torch.from_numpy(m.tq).cuda(); g = torch.from_numpy(m.tf).cuda() if (m.tf < NUNCA).any() else None
        for n in range(6):
            self.niv.append(t); self.tqs.append(q); self.tfs.append(g); g = None if g is None else g[0::2, 0::2][:g.shape[0] // 2, :g.shape[1] // 2]; h, w = t.shape[0] // 2 * 2, t.shape[1] // 2 * 2
            t = ((t[0:h:2, 0:w:2].short() + t[1:h:2, 0:w:2] + t[0:h:2, 1:w:2] + t[1:h:2, 1:w:2] + 2) // 4).to(torch.uint8); q = torch.minimum(torch.minimum(q[0:h:2, 0:w:2], q[1:h:2, 0:w:2]), torch.minimum(q[0:h:2, 1:w:2], q[1:h:2, 1:w:2]))
        self.voos = [dict(v) for v in m.voos]

    def pousa(self, v):
        """a peça chegou: vira parte da mesa"""
        torch = self.T; x, y, w, h = v["x"], v["y"], v["w"], v["h"]; b = self.niv[0][y:y + h, x:x + w]; r = v["g"].float(); s = v["gs"].float()[..., None] / 255; a = r[..., 3:] / 255; b[..., :3] = ((b[..., :3] * (1 - s)) * (1 - a) + r[..., :3] * a + .5).clamp(0, 255).to(torch.uint8)
        for n in range(1, 6):
            c = self.niv[n - 1]; k = 2 ** (n - 1); f = c[y // k:(y + h) // k, x // k:(x + w) // k, :3].short(); self.niv[n][y // (2 * k):(y + h) // (2 * k), x // (2 * k):(x + w) // (2 * k), :3] = ((f[0::2, 0::2] + f[1::2, 0::2] + f[0::2, 1::2] + f[1::2, 1::2] + 2) // 4).to(torch.uint8)
        del v["g"], v["gs"]

    def le(self, tex, X, Y, k):
        """leitura bilinear no nível k"""
        torch = self.T; h, w, c = tex.shape; u = (X + .5) / k - .5; v = (Y + .5) / k - .5; x0 = u.floor(); y0 = v.floor(); fx = (u - x0)[..., None]; fy = (v - y0)[..., None]; x0 = x0.long(); y0 = y0.long(); xa, xb, ya, yb = x0.clamp(0, w - 1), (x0 + 1).clamp(0, w - 1), y0.clamp(0, h - 1) * w, (y0 + 1).clamp(0, h - 1) * w; f = tex.view(-1, c)
        return (f[ya + xa].float() * (1 - fx) + f[ya + xb].float() * fx) * (1 - fy) + (f[yb + xa].float() * (1 - fx) + f[yb + xb].float() * fx) * fy

    def fora(self, v, lim, faixa=620):
        """fora da mesa continua a madeira: espelha a margem vazia da borda em vez de esticar o último ponto"""
        torch = self.T; tri = lambda d: faixa - ((d % (2 * faixa)) - faixa).abs(); return torch.where(v < 0, tri(-v), torch.where(v > lim - 1, lim - 1 - tri(v - lim + 1), v))

    def vista(self, cam, t, esc=1):
        """a mesa vista por uma câmera inclinada; esc 2 = metade da resolução (quadros borrados)"""
        torch = self.T; cx, cy, larg, gi, inc = cam; w, h = W // esc, H // esc; z = W / larg; f = 1.7 * W; D = f / z; ct, st = math.cos(inc), math.sin(inc); py = (torch.arange(h, device="cuda", dtype=torch.float32) + .5) * esc - H / 2; px = (torch.arange(w, device="cuda", dtype=torch.float32) + .5) * esc - W / 2; s = D * ct / (py * st + f * ct); yl = D * st + s * (py * ct - f * st); a = math.radians(-gi); c, sn = math.cos(a), math.sin(a)
        xl = px[None] * s[:, None]; yl = yl[:, None].expand(h, w); X = cx + c * xl - sn * yl; Y = cy + sn * xl + c * yl; mh, mw = self.niv[0].shape[:2]; X, Y = self.fora(X, mw), self.fora(Y, mh); lod = torch.log2(s * esc) - .30 + (1.5 * (py.abs() / (H / 2) - .35).clamp(0) * inc / .3); l0 = int(max(0, min(4, math.floor(float(lod.min()))))); wn = (lod - l0).clamp(0, 2)[:, None, None]
        o = self.le(self.niv[l0], X, Y, 2 ** l0)
        if float(wn.max()) > .02: o = o + (self.le(self.niv[l0 + 1], X, Y, 2 ** (l0 + 1)) - o) * wn.clamp(0, 1)
        if float(wn.max()) > 1.02 and l0 + 2 < 6: o = o + (self.le(self.niv[l0 + 2], X, Y, 2 ** (l0 + 2)) - o) * (wn - 1).clamp(0, 1)
        ln = min(5, l0 + (1 if float(wn.mean()) > .5 else 0)); q = self.tqs[ln]; k = 2 ** ln; tq = q[(Y / k).long().clamp(0, q.shape[0] - 1), (X / k).long().clamp(0, q.shape[1] - 1)].float() / TIQUE; vis = ((t - self.m.ini - tq) / getattr(self.m, "surge", .07)).clamp(0, 1)[..., None]; g = self.tfs[ln]
        if g is not None: tf = g[(Y / k).long().clamp(0, g.shape[0] - 1), (X / k).long().clamp(0, g.shape[1] - 1)].float() / TIQUE; vis = vis * (1 - ((t - self.m.ini - tf) / .07).clamp(0, 1)[..., None])
        r = o[..., :3] * (1 - o[..., 6:7] / 255 * vis) + o[..., 3:6] * vis
        for v in self.voos:                                       # peças que estão chegando na mesa
            u = (t - v["t"]) / .55
            if u < 0 or u >= 1.0001: continue
            if "g" not in v: v["g"] = torch.from_numpy(v["rgba"]).cuda(); v["gs"] = torch.from_numpy(v["so"]).cuda()
            e = 1 - (1 - u) ** 3; k = 1 + .16 * (1 - e); an = v["gi"] * (1 - e); dx, dy = v["dx"] * (1 - e), 620 * (1 - e); ca, sa = math.cos(-an) / k, math.sin(-an) / k; op = min(1., u / .22)
            def loc(ex, ey): xx = X - v["x"] - v["c"][0] - dx - ex; yy = Y - v["y"] - v["c"][1] - dy - ey; return xx * ca - yy * sa + v["c"][0], xx * sa + yy * ca + v["c"][1]
            for camada, (ex, ey) in (("gs", (60 * (1 - e), 130 * (1 - e))), ("g", (0, 0))):
                a, b = loc(ex, ey); den = ((a >= 0) & (a < v["w"]) & (b >= 0) & (b < v["h"])).float()[..., None] * op; T_ = v[camada]; T_ = T_[..., None] if camada == "gs" else T_
                if not bool(den.any()): continue
                g = self.le(T_, a, b, 1)
                if camada == "gs": r = r * (1 - g / 255 * den)
                else: al = g[..., 3:] / 255 * den; r = r * (1 - al) + g[..., :3] * al
        return r

    def quadro(self, t, i):
        torch = self.T; m = self.m
        for v in self.voos:
            if t >= v["t"] + .55 and not v.get("ok"):
                if "g" not in v: v["g"] = torch.from_numpy(v["rgba"]).cuda(); v["gs"] = torch.from_numpy(v["so"]).cuda()
                self.pousa(v); v["ok"] = True
        c = m.cam(t); a, b = m.cam(max(m.ini, t - .5 / FPS / 1.6)), m.cam(t + .5 / FPS / 1.6); z = W / c[2]; d = math.hypot(b[0] - a[0], b[1] - a[1]) * z + abs(math.log(b[2] / a[2])) * W * .45
        if d < 2.5: r = self.vista(c, t)
        else:
            n = int(min(13, 3 + d / 6)); e = 2 if d > 30 else 1; dt = 1 / FPS / 1.6; r = sum(self.vista(m.cam(max(m.ini, t + (k / (n - 1) - .5) * dt)), t, e) for k in range(n)) / n
            if e == 2: r = torch.nn.functional.interpolate(r.permute(2, 0, 1)[None], (H, W), mode="bilinear", align_corners=False)[0].permute(1, 2, 0)
        r = r * self.vin + self.gr[i % 10][..., None]
        for x0, x1, k in m.cred: r = self._sobre(r, ("c", k["ano"], k["cap"], k["credito"], k.get("baixo", False)), min(1, (t - x0) / .3, (x1 - t) / .25))
        for x0, x1, s in m.leg:
            if x0 <= t < x1: r = self._sobre(r, ("l", s), min(1, (t - x0) / .1 + .25, (x1 - t) / .08))
        r = self._sobre(r, ("s",), 1.); return r.clamp(0, 255).to(torch.uint8)

    def _sobre(self, r, k, al):
        if al <= 0: return r
        if k not in self.capas: im, y = (TIP.selo(W) if k[0] == "s" else TIP.legenda(k[1], W, H) if k[0] == "l" else TIP.etiqueta(*k[1:], W, H, self.m.pc.papel_base())); self.capas[k] = (self.T.from_numpy(np.array(im)).cuda().float(), y)
        g, y = self.capas[k]; h = g.shape[0]; a = g[..., 3:] / 255 * al; r[y:y + h] = r[y:y + h] * (1 - a) + g[..., :3] * a; return r


def cartao_capitulo(pecas, s):
    p = TIP.capitulo(pecas, Papel, s, pecas.D.get("capitulos", {}).get(str(s["num"])), W, H).img; q, y = TIP.selo(W); q = np.array(q).astype(np.float32); a = q[..., 3:] / 255; h = len(q); p[y:y + h] = p[y:y + h] * (1 - a) + q[..., :3] * a; return p


# ------------------------------------------------------------------ direção automática
def dirigir(cenas, S, fala):
    """sem mesa.json: cada cena vira uma ficha e a foto dela, e a câmera alterna entre as duas nas pausas da narração"""
    pecas, colunas, planos = {}, [], {}
    for c in cenas:
        s = S[c]; T = s["t"]; L = []; bg = s.get("bg"); st = fala.P[c]["steps"][1:]; col = []
        if bg and f"f_{bg}" not in pecas: pecas[f"f_{bg}"] = {"foto": bg, "c": c}; col.append(f"f_{bg}")
        f = f"f_{bg}" if bg else None
        if T in ("fact", "name", "quote", "status", "timeline", "title", "end"): pecas[f"c{c}"] = {"cena": c}; ids = [f"c{c}"]
        elif T == "cols": ids = [f"c{c}_{k + 1}" for k in range(len(s["cols"]))]; pecas.update({i: {"coluna": k + 1, "c": c, **({"q": round(st[min(k, len(st)) - 1], 2)} if k and st else {})} for k, i in enumerate(ids)})
        else: ids = []
        if T == "photo" or not ids: L = [[0, f"{f}@.05,.08,.95,.8"]] + [[round(x, 2), f if k % 2 == 0 else f"{f}@.2,.1,.8,.6"] for k, x in enumerate(st)] if f else []
        elif T == "cols": L = [[0, ids[0]]] + ([[round(st[0], 2), *ids]] if st else [])
        else: L = [[0, ids[0]]] + ([[round(x, 2), f if k % 2 == 0 else ids[0]] for k, x in enumerate(st) if k < 5] if f and T in ("fact", "quote") else [])
        col += ids; colunas += [[x] for x in col] if T == "timeline" else [col] if len(col) < 3 else [col[:1], col[1:]]; planos[str(c)] = L
    return {"pecas": pecas, "colunas": [c for c in colunas if c], "planos": planos}


# ------------------------------------------------------------------ o vídeo
class Video:
    def __init__(self, pasta):
        from comum import work_dir; import dinamico
        self.V = os.path.abspath(pasta); J = lambda f, p=None: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else p; self.cfg = J(f"{self.V}/video.json"); self.slug = self.cfg["slug"]; self.S = J(f"{self.V}/scenes.json"); self.F = J(f"{self.V}/fotos.json", {}); self.D = J(f"{self.V}/{MESA}", {}); self.F = {**self.F, **self.D.get("fotos", {})}; self.WD = work_dir(self.slug) + "-mesa"; os.makedirs(f"{self.WD}/saidas", exist_ok=True); json.dump({"slug": self.slug}, open(f"{self.WD}/meta.json", "w"))
        o = work_dir(self.slug); self.som = next((f for f in (f"{self.V}/saidas/{self.slug}.mp4", f"{self.V}/saidas/{self.slug}-som.m4a") if os.path.exists(f)), ""); self.P = J(f"{o}/plan.json") or J(f"{self.V}/previas/plan.json"); wav = f"{o}/narr.wav"; srt = f"{self.V}/saidas/{self.slug}-legendas.srt"
        if not self.P or len(self.P) != len(self.S) or not os.path.exists(self.som) or not os.path.exists(srt): raise SystemExit("falta o som do vídeo: rode python motor/produz.py videos/<slug>")
        if not os.path.exists(wav): wav = self.som
        import filecmp, shutil; c = f"{self.WD}/saidas/{self.slug}-legendas.srt"
        if not os.path.exists(c) or not filecmp.cmp(srt, c, False): shutil.copy(srt, c)
        self.fala = Fala(self.P, dinamico.palavras(self.WD, self.slug, "", wav, self.P)); self.pecas = Pecas(self.V, self.cfg, self.S, self.F, self.D, self.fala); self.trechos = []; g = []
        for i, s in enumerate(self.S):
            if s["t"] == "chapter":
                if g: self.trechos.append(g)
                self.trechos.append(i); g = []
            else: g.append(i)
        if g: self.trechos.append(g)

    def lim(self, x): a, b = (x, x) if isinstance(x, int) else (x[0], x[-1]); return self.fala.ini(a), self.fala.fim(b)
    def mesa(self, n):
        """a n-ésima mesa (0 = a de antes do capítulo 1)"""
        g = [x for x in self.trechos if not isinstance(x, int)][n]; M = self.D.get("mesas", []); d = M[n] if n < len(M) and M[n] else dirigir(g, self.S, self.fala); return Mesa(self.pecas, d, g, *self.lim(g), 100 + n)

    def quadros(self, ts, saida, col=4):
        tela = Tela(); fs = {}; n = -1
        for x in self.trechos:
            a, b = self.lim(x); meus = [t for t in ts if a <= t < b]
            if not isinstance(x, int): n += 1
            if not meus: continue
            if isinstance(x, int): fs.update({t: cartao_capitulo(self.pecas, self.S[x]) for t in meus}); continue
            m = self.mesa(n); tela.abre(m)
            for t in sorted(meus): fs[t] = tela.quadro(t, int(t * FPS)).cpu().numpy()
        L = [cv2.resize(fs[t], (960, 540), interpolation=cv2.INTER_AREA) for t in ts]
        for f, t in zip(L, ts): cv2.putText(f, f"{t:.1f}", (880, 24), 0, .6, (255, 200, 60), 2, cv2.LINE_AA)
        while len(L) % col: L.append(np.zeros_like(L[0]))
        cv2.imwrite(saida, np.vstack([np.hstack(L[i:i + col]) for i in range(0, len(L), col)])[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])

    def monta(self, so=None, junto=False):
        """so = só a mesa n; junto = com o cartão do capítulo antes dela"""
        lista = [i for i, x in enumerate(self.trechos) if not isinstance(x, int)]; quais = None if so is None else [lista[so] - 1, lista[so]] if junto and so else [lista[so]]
        tela = Tela(); n = -1; partes = []; cod = hashlib.sha1(b"".join(open(f"{AQUI}/{x}.py", "rb").read() for x in ("mesa", "tipografia"))).hexdigest(); gerais = {k: v for k, v in self.D.items() if k != "mesas"}; t00 = time.time(); total = round(self.lim(self.trechos[-1])[1] * FPS); feitos = 0; ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "20", "-b:v", "0", "-maxrate", "40M", "-bufsize", "60M", "-g", "60", "-bf", "2", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]
        for j, x in enumerate(self.trechos):
            a, b = self.lim(x); f0, f1 = round(a * FPS), round(b * FPS); cap = isinstance(x, int); n += not cap
            if quais is not None and j not in quais: continue
            d = (self.D.get("mesas") or [None] * 99)[n] if not cap and n < len(self.D.get("mesas", [])) else None; chave = hashlib.sha1(json.dumps([cod, [self.S[i] for i in ([x] if cap else x)], [self.P[i] for i in ([x] if cap else x)], d, gerais, self.cfg, self.F], sort_keys=True).encode()).hexdigest()[:14]; arq = f"{self.WD}/{j:02d}_{chave}.mp4"; partes.append(arq)
            if os.path.exists(arq): feitos += f1 - f0; continue
            for v in os.listdir(self.WD):
                if v.startswith(f"{j:02d}_") and v.endswith(".mp4"): os.remove(f"{self.WD}/{v}")
            p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", *ENC, arq + ".parte.mp4"], stdin=subprocess.PIPE)
            if cap:
                q = cartao_capitulo(self.pecas, self.S[x]).tobytes()
                for _ in range(f0, f1): p.stdin.write(q)
            else:
                m = self.mesa(n); tela.abre(m)
                for i in range(f0, f1):
                    p.stdin.write(tela.quadro(i / FPS, i).cpu().numpy().tobytes())
                    if i % 150 == 0: print(f"mesa {n}: {feitos + i - f0}/{total} quadros, {time.time() - t00:.0f} s", flush=True)
            p.stdin.close()
            if p.wait(): raise SystemExit("o ffmpeg falhou")
            os.replace(arq + ".parte.mp4", arq); feitos += f1 - f0
        a, b = (0., total / FPS) if so is None else (self.lim(self.trechos[quais[0]])[0], self.lim(self.trechos[quais[-1]])[1]); out = f"{self.V}/saidas/{self.slug}-mesa.mp4" if so is None else f"{self.WD}/mesa{so}.mp4"; lista = f"{self.WD}/lista_{'tudo' if so is None else so}.txt"
        open(lista, "w").write("".join(f"file '{os.path.basename(x)}'\n" for x in partes)); corte = [] if so is None else ["-ss", f"{round(a * FPS) / FPS}", "-t", f"{b - a}"]; p = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, *corte, "-i", self.som, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *(["-c:a", "copy"] if so is None else ["-c:a", "aac", "-b:a", "224k"]), "-movflags", "+faststart", out + ".parte.mp4"])
        if p.returncode: raise SystemExit("o ffmpeg falhou ao juntar")
        os.replace(out + ".parte.mp4", out); print(f"pronto: {out} em {time.time() - t00:.0f} s", flush=True)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    a = sys.argv[1:]
    if "--direcao" in a: MESA = a[a.index("--direcao") + 1]
    v = Video(a[0])
    if "--folha" in a:                                        # o último instante de cada plano da n-ésima mesa, quando tudo já apareceu
        n = int(a[a.index("--folha") + 1]); K = v.mesa(n).K; a += ["--quadros", ",".join(f"{max(k['t'], k['sai'] - .12):.2f}" for k in K)]
    if "--quadros" in a: v.quadros([float(x) for x in a[a.index("--quadros") + 1].split(",")], a[a.index("--saida") + 1] if "--saida" in a else f"{v.WD}/quadros.jpg")
    else: o = next((x for x in ("--mesa", "--capitulo") if x in a), None); v.monta(int(a[a.index(o) + 1]) if o else None, o == "--capitulo")
