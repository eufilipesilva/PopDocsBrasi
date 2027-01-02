"""O papel e o lápis dos gráficos do canal: o Palco (desenha direto no quadro, em medidas de 1080 x 960), os tempos de movimento, as cores e o fundo.
Quem usa: graficos.py (os tipos de gráfico) e gente.py (os bonecos)."""
import json, math, os
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import tipografia as TIP
AQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes"); W, H = 1080, 960               # palco: a parte de cima do Short, entre a tarja e a legenda
CX, CY = 520, 470                                                                                       # o centro fica um pouco à esquerda dos botões das redes
PRETO, CREME, OURO = TIP.PRETO, TIP.CREME, TIP.OURO
APAGADO, MEIO, BRASA = (92, 82, 62), (172, 158, 126), (196, 122, 40)
_c = {}


def _mem(k, faz):
    if k not in _c: _c[k] = faz()
    return _c[k]


def nomes(): return _mem("n", lambda: json.load(open(f"{AQ}/desenhos.json", encoding="utf-8")))
def mapa(): return _mem("m", lambda: json.load(open(f"{AQ}/mapa.json", encoding="utf-8")))
def fonte(tam, nome="titulo"): return _mem((nome, int(tam)), lambda: ImageFont.truetype(f"{AQ}/Desenhos.ttf", int(tam)) if nome == "d" else TIP.tipo(nome, int(tam)))


# ------------------------------------------------------------------ como as coisas se movem (d = segundos; todas vão de 0 a 1 e param)
def _u(d, t0, dur): return min(1., max(0., (d - t0) / dur))
def ent(d, t0=0., dur=.45): return 1 - (1 - _u(d, t0, dur)) ** 3                                        # chega depressa e assenta
def suave(d, t0=0., dur=.8): u = _u(d, t0, dur); return u * u * (3 - 2 * u)
def mola(d, t0=0., dur=.55, f=.9): u = _u(d, t0, dur); return 1 - math.exp(-6.2 * u) * math.cos(f * 2 * math.pi * u) * (1 - u) if u > 0 else 0.      # passa um pouco e volta, uma vez só
def quica(d, t0=0., dur=.8):
    u = _u(d, t0, dur)
    if u < .5: return (u / .5) ** 2
    v = (u - .5) / .5; return 1 - .13 * abs(math.sin(math.pi * 2 * v)) * (1 - v)
def treme(d, t0, amp, f=9., cai=6.): t = d - t0; return amp * math.sin(2 * math.pi * f * t) * math.exp(-cai * t) if t > 0 else 0.
def mescla(a, b, u): u = min(1., max(0., u)); return tuple(int(x + (y - x) * u) for x, y in zip(a, b))


def _batata(t):
    """a batata, que não existe na coleção de desenhos: corpo torto e os olhos vazados"""
    L = int(t * 1.12); g = 4; q = np.zeros((L * g, L * g), np.uint8); k = t * g / 100; c = L * g / 2; a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    r = 1 + .05 * np.cos(2 * a + .6) + .05 * np.sin(3 * a + .4) + .028 * np.sin(5 * a + 1.1); x, y = 45 * r * np.cos(a), 31 * r * np.sin(a); w = math.radians(-24); X, Y = x * math.cos(w) - y * math.sin(w), x * math.sin(w) + y * math.cos(w)
    cv2.fillPoly(q, [np.int32(np.c_[c + X * k, c + Y * k])], 255, cv2.LINE_AA)
    for u, v, m, n in ((-25, 2, 5, 1.5), (-3, -14, 5.5, 1.5), (22, -7, 4.5, 1.4), (5, 11, 5, 1.5)): cv2.ellipse(q, (int(c + u * k), int(c + v * k)), (int(m * k), int(n * k)), -24, 0, 360, 0, -1, cv2.LINE_AA)
    return cv2.resize(q, (L, L), interpolation=cv2.INTER_AREA)


class Palco:
    """desenha direto no quadro q (RGB). As medidas são sempre as do palco de 1080 x 960; ox, oy e k dizem onde ele fica e em que tamanho"""
    def __init__(s, q, ox=0., oy=0., k=1.): s.q, s.ox, s.oy, s.k = q, ox, oy, k; s.H, s.W = q.shape[:2]; s.kt = 1.06 ** math.ceil(math.log(max(k, .02)) / math.log(1.06) - 1e-6); s.f = k / s.kt      # letras e desenhos são guardados em degraus de 6% e esticados na hora

    def _p(s, P): return np.round((np.asarray(P, np.float64) * s.k + (s.ox, s.oy)) * 16).astype(np.int32)

    def _poe(s, m, x, y, cor, a):
        """junta uma máscara (0 a 255) na cor dada"""
        h, w = m.shape; x0, y0, x1, y1 = max(0, x), max(0, y), min(s.W, x + w), min(s.H, y + h)
        if a <= .004 or x1 <= x0 or y1 <= y0: return
        w1 = m[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32) * (min(1., a) / 255); r = s.q[y0:y1, x0:x1]; c = np.empty_like(r); c[:] = cor; r[:] = cv2.blendLinear(c, r.copy(), w1, 1 - w1)

    def pol(s, P, cor, a=1.):
        if a <= .004: return
        z = s._p(P)
        if a >= 1: cv2.fillPoly(s.q, [z], cor, cv2.LINE_AA, 4); return
        x, y = z.min(0) // 16 - 2; w, h = z.max(0) // 16 + 3 - (x, y); m = np.zeros((min(4000, h), min(4000, w)), np.uint8); cv2.fillPoly(m, [z - (x * 16, y * 16)], 255, cv2.LINE_AA, 4); s._poe(m, x, y, cor, a)

    def lin(s, P, cor=CREME, l=6., a=1.):
        """linha com pontas redondas"""
        if len(P) < 2 or a <= .004: return
        z = s._p(P); g = max(1, round(l * s.k))
        if a >= 1: cv2.polylines(s.q, [z], False, cor, g, cv2.LINE_AA, 4); return
        x, y = z.min(0) // 16 - g - 2; w, h = z.max(0) // 16 + g + 3 - (x, y); m = np.zeros((min(4000, h), min(4000, w)), np.uint8); cv2.polylines(m, [z - (x * 16, y * 16)], False, 255, g, cv2.LINE_AA, 4); s._poe(m, x, y, cor, a)

    def ret(s, x0, y0, x1, y1, cor, a=1., r=0., rot=0.):
        if x1 <= x0 or y1 <= y0: return
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2); P = [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, t0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for t in np.radians(np.linspace(t0, t0 + 90, 7 if r else 1))]
        if rot: mx, my, c, n = (x0 + x1) / 2, (y0 + y1) / 2, math.cos(math.radians(rot)), math.sin(math.radians(rot)); P = [(mx + (x - mx) * c - (y - my) * n, my + (x - mx) * n + (y - my) * c) for x, y in P]
        s.pol(P, cor, a)

    def bola(s, x, y, r, cor, a=1.): s.pol([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 72)[:-1]], cor, a) if r > 0 else None
    def arco(s, x, y, r, g0, g1, cor, l, a=1.): s.lin([(x + r * math.cos(t), y + r * math.sin(t)) for t in np.radians(np.linspace(g0, g1, max(3, int(abs(g1 - g0) / 4) + 2)))], cor, l, a)
    def setor(s, x, y, r, g0, g1, cor, a=1.): s.pol([(x, y), *[(x + r * math.cos(t), y + r * math.sin(t)) for t in np.radians(np.linspace(g0, g1, max(3, int(abs(g1 - g0) / 3) + 2)))]], cor, a) if g1 - g0 > .3 else None

    def spr(s, m, x, y, cor, a=1., rot=0., sx=1., sy=1.):
        """uma máscara já pronta, girada e esticada em torno do próprio centro"""
        h, w = m.shape; sx, sy = (sx or 1e-3) * s.f, (sy or 1e-3) * s.f; c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot)); R = np.array([[c * sx, -n * sy], [n * sx, c * sy]]); ew, eh = (int(v) + 4 for v in np.abs(R) @ (w, h)); px, py = x * s.k + s.ox, y * s.k + s.oy; x0, y0 = int(px - ew / 2), int(py - eh / 2)
        if ew > 6000 or eh > 6000 or x0 > s.W or y0 > s.H or x0 + ew < 0 or y0 + eh < 0 or a <= .004: return
        t = np.array([px - x0, py - y0]) - R @ (w / 2 - .5, h / 2 - .5); s._poe(cv2.warpAffine(m, np.float32([[*R[0], t[0]], [*R[1], t[1]]]), (ew, eh), flags=cv2.INTER_LINEAR), x0, y0, cor, a)

    def _glifo(s, nome, tam):
        def faz():
            if nome == "batata": return _batata(max(8, int(round(tam * s.kt))))
            t = max(8, int(round(tam * s.kt))); f = fonte(t, "d"); L = int(t * 1.12); im = Image.new("L", (L, L)); ImageDraw.Draw(im).text((L / 2, L / 2), chr(int(nomes()[nome], 16)), font=f, fill=255, anchor="mm"); return np.asarray(im)
        return _mem(("g", nome, round(tam * s.kt)), faz)

    def _sombra(s, nome, tam): return _mem(("s", nome, round(tam * s.kt)), lambda: cv2.GaussianBlur(cv2.copyMakeBorder(s._glifo(nome, tam), *[int(tam * s.kt * .12)] * 4, cv2.BORDER_CONSTANT), (0, 0), max(1., tam * s.kt * .028)))

    def des(s, nome, x, y, tam, cor=CREME, a=1., rot=0., sx=1., sy=1., sombra=True):
        if nome == "person": return s.pessoa(x, y, tam, cor, a, sx)
        if sombra and tam > 150: s.spr(s._sombra(nome, tam), x + tam * .02, y + tam * .035, (0, 0, 0), .55 * a, rot, sx, sy)
        s.spr(s._glifo(nome, tam), x, y, cor, a, rot, sx, sy)

    def pessoa(s, x, y, t, cor=CREME, a=1., sx=1., passo=0.):
        """uma pessoa em pé; passo (-1 a 1) abre as pernas"""
        k = t / 100; r = lambda x0, y0, x1, y1, q, g=0.: s.ret(x + x0 * k * sx, y + y0 * k, x + x1 * k * sx, y + y1 * k, cor, a, q * k, g); s.bola(x, y - 36 * k, 9.5 * k, cor, a); r(-19, -23, 19, -8, 7); r(-19, -18, -12, 14, 3.5, passo * 14); r(12, -18, 19, 14, 3.5, -passo * 14); r(-10, -20, 10, 16, 2)
        for l in (-1, 1): X = x + l * (5.7 + 0) * k * sx; g = passo * l * 9 * k; s.pol([(X - 4.4 * k, y + 8 * k), (X + 4.4 * k, y + 8 * k), (X + 4.4 * k + g, y + 46 * k), (X - 4.4 * k + g, y + 46 * k)], cor, a)

    def _texto(s, t, tam, f):
        def faz():
            ft = fonte(tam * s.kt, f); hh = ft.getbbox("H"); w = int(ft.getlength(t)) + 8; h = int(tam * s.kt * 1.7) | 1; im = Image.new("L", (w, h)); ImageDraw.Draw(im).text((4, h / 2 - (hh[1] + hh[3]) / 2), t, font=ft, fill=255); return np.asarray(im)
        return _mem(("t", t, round(tam * s.kt), f), faz) if len(_c) < 6000 else faz()

    def larg(s, t, tam, f="titulo"): return fonte(tam * 2, f).getlength(t) / 2

    def txt(s, x, y, t, tam, cor=CREME, a=1., anc="m", f="titulo", larg=None, rot=0., sx=1., sy=1.):
        if not t: return
        if larg and (w := s.larg(t, tam, f)) > larg: tam *= larg / w
        m = s._texto(t, tam, f); w = m.shape[1] / s.kt; s.spr(m, x + (w / 2 if anc == "l" else -w / 2 if anc == "r" else 0), y, cor, a, rot, sx, sy)

    def faixa(s, x, y, t, tam=64, u=1., larg=840):
        """rótulo na faixa dourada inclinada do canal; ela se abre para os lados e depois o texto aparece"""
        if u <= 0 or not t: return
        w = s.larg(t, tam)
        if w > larg - 52: tam *= (larg - 52) / w; w = larg - 52
        w = (w / 2 + 26) * min(1., u * 1.15); h = tam * .72; i = w * .022; s.pol([(x - w, y - h + i), (x + w, y - h - i), (x + w, y + h - i), (x - w, y + h + i)], OURO, min(1, u * 3)); s.txt(x, y, t, tam, PRETO, max(0, (u - .55) / .45))


def fundo(q, d):
    """o ar atrás dos gráficos: uma luz quente no centro e uma trama de pontos que desliza devagar"""
    h, w = q.shape[:2]
    def luz(): f = np.exp(-(((np.arange(w) - w * .48) / (w * .52)) ** 2)[None] - (((np.arange(h) - h * .39) / (h * .26)) ** 2)[:, None])[..., None] * np.array((34, 27, 14)); return (f + np.random.default_rng(1).random((h, w, 1))).astype(np.uint8)      # o grão evita degraus no degradê
    def trama():
        m = np.zeros((h + 60, w + 60), np.float32)
        for a in (0, 1):
            for b in (0, 1): m[a::60, b::60] = 1
        y = np.arange(h + 60)[:, None]; m = cv2.GaussianBlur(m, (0, 0), 1.) * 3.6 * np.exp(-((y - h * .42) / (h * .33)) ** 4); return (m[..., None] * np.array((46, 38, 24))).astype(np.uint8)
    L, P = _mem(("luz", w, h), luz), _mem(("trama", w, h), trama); x, y = int(d * 9) % 60, int(d * 14) % 60; return cv2.add(cv2.add(q, L), P[y:y + h, x:x + w].copy())


def _ecos(P, x, y, r0, d, t0, lado=0, n=3, cor=OURO, giro=360.):
    """ondas que saem do desenho, sem parar"""
    for k in range(n):
        f = ((d - t0) * .75 + k / n) % 1. if d > t0 + k / n / .75 else None
        if f is not None: P.arco(x, y, r0 + 190 * f, lado - giro / 2, lado + giro / 2, cor, 12 * (1 - f) + 2, (1 - f) * .85)


def _raios(P, x, y, r, d, t0, n=12, cor=OURO):
    """clarão de traços, uma vez"""
    u = _u(d, t0, .5)
    if 0 < u < 1:
        for k in range(n): t = 2 * math.pi * k / n; a, b = r * (1 + .30 * u), r * (1 + .30 * u + .26 * math.sin(math.pi * u)); P.lin([(x + a * math.cos(t), y + a * math.sin(t)), (x + b * math.cos(t), y + b * math.sin(t))], cor, 10 * (1 - u) + 2, 1 - u)
