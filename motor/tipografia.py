"""Oficina gráfica da mesa (mesa.py): as peças com a identidade do PopDocs.

O QUE É FIXO EM TODO VÍDEO (é por isto que se reconhece o canal): preto, creme e dourado (video.json: "cores"); títulos em Oswald; a faixa
dourada inclinada com letra preta; rótulos em letra de máquina (Plex Mono); o selo PD no canto; e o lápis dourado do investigador.
O QUE MUDA: as fotos, os documentos e o papel, que saem do próprio personagem.

Peças: CARTAZ (folha composta, cada linha justificada na mesma medida), TIRA (recorte que cai por cima da foto), DOCUMENTO (foto ou papel
verdadeiro, com o lápis por cima). O papel dos cartazes sai de uma página antiga do dossiê (mesa.json: "papel": {"pagina": chave,
"recorte": [x0,y0,x1,y1]}, uma área sem texto). Fontes livres (OFL)."""
import math, os, re
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
PRETO, CREME, OURO = (21, 17, 12), (241, 230, 208), (210, 168, 90)
LAPIS = OURO
TIPOS = {"titulo": "Oswald", "mono": "Plex", "serifa": "OldStdB", "mao": "Nothing"}
_f, _gasto, _papel = {}, {}, {}


def tipo(nome, tam):
    k = (nome, int(tam))
    if k not in _f:
        _f[k] = ImageFont.truetype(f"{AQUI}/fontes/{TIPOS[nome]}.ttf", max(6, int(tam)))
        if nome == "titulo": _f[k].set_variation_by_axes([700])
    return _f[k]


def gasto(h, w, x=0, y=0, forte=1.):
    """desgaste da impressão: falhas finas, veio da madeira do tipo e tinta desigual (1 = tinta cheia)"""
    if "t" not in _gasto:
        r = np.random.default_rng(11); n = 2048; sal = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), .9); sal /= sal.std(); veio = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), sigmaX=42, sigmaY=1.1); veio /= veio.std(); man = cv2.GaussianBlur(r.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 46); man /= man.std()
        v = 1 - np.clip((sal * .62 + veio * .55 + man * .62 - 1.42) * 1.5, 0, .85); _gasto["t"] = np.clip(v * (.97 - .05 * np.clip(man, -1, 1)), 0, 1)
    t = _gasto["t"]; yy = (np.arange(h) + int(y)) % t.shape[0]; xx = (np.arange(w) + int(x)) % t.shape[1]; return np.clip(1 - (1 - t[np.ix_(yy, xx)]) * forte, 0, 1)


def folha(im, w, h, semente, alvo=(231, 220, 194)):
    """papel antigo do tamanho pedido, tirado de uma área sem texto de uma página real (espelhada para cobrir), com bordas gastas"""
    r = np.random.default_rng(semente)
    if im is None: a = np.full((h, w, 3), alvo, np.float32) + r.normal(0, 3, (h, w, 1)).astype(np.float32)
    else:
        k = "p"
        if k not in _papel: q = im.astype(np.float32); f = cv2.GaussianBlur(q, (0, 0), 120); _papel[k] = (q - f) * .95 + q[::5, ::5].mean((0, 1)) + (f - f[::5, ::5].mean((0, 1))) * .45
        q = _papel[k]; H, W = q.shape[:2]; ph, pw = int(H * .98), int(min(W * .62, H * 1.25)); S_ = np.zeros((h, w, 3), np.float32); P_ = np.full((h, w, 1), 1e-6, np.float32); jan = (np.hanning(ph + 2)[1:-1, None] * np.hanning(pw + 2)[None, 1:-1]).astype(np.float32)[..., None] ** 3 + 1e-5
        for y in range(-ph // 2, h, int(ph * .46)):
            for x in range(-pw // 2, w, int(pw * .46)):
                yy, xx = y + int(r.integers(-60, 60)), x + int(r.integers(-60, 60)); a0, b0 = int(r.integers(0, H - ph + 1)), int(r.integers(0, W - pw + 1)); z = q[a0:a0 + ph, b0:b0 + pw]; z = z[::-1] if r.random() < .5 else z; z = z[:, ::-1] if r.random() < .5 else z; y0, x0, y1, x1 = max(0, yy), max(0, xx), min(h, yy + ph), min(w, xx + pw)
                if y1 > y0 and x1 > x0: c = np.s_[y0 - yy:y1 - yy, x0 - xx:x1 - xx]; S_[y0:y1, x0:x1] += z[c] * jan[c]; P_[y0:y1, x0:x1] += jan[c]
        a = S_ / P_; g = a.mean(2, keepdims=True); a = g + (a - g) * .62; a = a / np.array([cv2.mean(a[..., c])[0] for c in range(3)], np.float32) * np.array(alvo, np.float32)
    yy = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]; xx = np.minimum(np.arange(w), np.arange(w)[::-1])[None]; d = np.minimum(yy, xx).astype(np.float32); return np.clip(a - (26 * np.exp(-d / 34) + 14 * np.exp(-d / 6))[..., None] * (sum(alvo) / 690) * np.array([.8, 1., 1.2]), 0, 255).astype(np.uint8)


def chapa(im, w, h, escala=2.3):
    """a superfície: a página de jornal virada em chapa de impressão (metal escuro, letras em relevo e espelhadas, como nos tipos de verdade)"""
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32); g = cv2.resize(g, None, fx=escala, fy=escala, interpolation=cv2.INTER_CUBIC)[:, ::-1]; fundo = cv2.GaussianBlur(g, (0, 0), 40); t = np.clip((fundo - g - 14) / 90, 0, 1); t = cv2.GaussianBlur(t, (0, 0), 1.5); dx = cv2.Sobel(t, cv2.CV_32F, 1, 0, ksize=3); dy = cv2.Sobel(t, cv2.CV_32F, 0, 1, ksize=3); H, W = g.shape
    v = 27 + 22 * t - 20 * (dx * .55 + dy * .83); r = np.random.default_rng(2); v += cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (90, 90)).astype(np.float32), (0, 0), 5), (W, H), interpolation=cv2.INTER_CUBIC) * 26 + r.normal(0, 1.1, (H, W)).astype(np.float32); v = np.clip(v, 6, 120); m = 40; v = v[m:H - m, m:W - m]; H, W = v.shape
    v = np.clip(v[..., None] * np.array([1.06, .97, .82], np.float32), 0, 255).astype(np.uint8); tri = lambda n, z: np.abs((np.arange(n) + z // 3) % (2 * z - 2) - (z - 1)); return v[np.ix_(tri(h, H), tri(w, W))]


def caixa(s, f):
    """(esquerda, topo, direita, base) da tinta de uma linha"""
    return f.getbbox(s)


def cabe(s, nome, larg, alt_max):
    """fonte do tamanho que faz a linha ocupar a medida inteira, sem passar da altura"""
    b = caixa(s, tipo(nome, 200)); k = min(larg / (b[2] - b[0]), alt_max / (b[3] - b[1])); f = tipo(nome, 200 * k); b = caixa(s, f); return f, b


def compor(texto):
    """divide um título em linhas de cartaz: a palavra mais forte vai para a faixa dourada"""
    ps = texto.upper().split(); f = max(range(len(ps)), key=lambda k: (len(ps[k].strip("?:,.")), k)); junta = lambda x: [" ".join(x)] if len(" ".join(x)) < 19 else [" ".join(x[:(len(x) + 1) // 2]), " ".join(x[(len(x) + 1) // 2:])]
    return [{"l": x} for x in junta(ps[:f]) if x] + [{"faixa": ps[f]}] + [{"l": x} for x in junta(ps[f + 1:]) if x]


# ------------------------------------------------------------------ tinta, lápis e pincel sobre uma peça (Papel, de mesa.py)
CORES = {"preto": PRETO, "creme": CREME, "ouro": OURO, "lapis": OURO, "ambar": (196, 122, 12), "vivo": (242, 172, 34), "apagado": (150, 138, 112), "branco": (246, 243, 234)}
def _mascara(s, f, p=10):
    """máscara de uma linha; p precisa dar conta do acento das maiúsculas"""
    b = f.getbbox(s); im = Image.new("L", (int(max(b[2], f.getlength(s))) + 2 * p + 4, b[3] + 2 * p + 4)); ImageDraw.Draw(im).text((p, p), s, font=f, fill=255); return np.asarray(im)

def imprime(P, x, y, s, f, cor=PRETO, t=None, forte=1., trilho=0.):
    """linha em tipo gasto; (x, y) é o canto da caixa da fonte. t = tempo de cada letra ou None. P.frente (0 a 1) é o que fica na frente das letras"""
    p, frente = max(10, int(f.size * .26)), getattr(P, "frente", None)
    for k, ch in enumerate(s):
        if ch == " ": continue
        m = _mascara(ch, f, p).astype(np.float32); X = round(x + f.getlength(s[:k + 1]) - f.getlength(ch) + trilho * k) - p; Y = round(y) - p; m *= gasto(*m.shape, X + 13 * len(s), Y, forte)
        if frente is not None:
            x0, y0, x1, y1 = max(0, X), max(0, Y), min(P.w, X + m.shape[1]), min(P.h, Y + m.shape[0])
            if x1 > x0 and y1 > y0: m[y0 - Y:y1 - Y, x0 - X:x1 - X] *= 1 - frente[y0:y1, x0:x1]
        if t is not None and getattr(P, "seco", 0): P.aplica(m.astype(np.uint8), X, Y, cor, None, P.seco)      # relevo sem tinta: a letra já está prensada no papel, à espera da voz
        P.aplica(m.astype(np.uint8), X, Y, cor, None if t is None else float(t[k]))

def lapis(P, pts, esp=15, t0=None, dur=.6, cor=LAPIS, semente=0):
    """risco de lápis de cera: grão do papel, pressão que varia e o traço crescendo de t0 a t0 + dur"""
    Q = np.array(pts, np.float64); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; n = max(3, int(L[-1] / 5)); s = np.linspace(0, L[-1], n); q = np.stack([np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])], 1); r = np.random.default_rng(semente + n)
    tr = lambda a, c: a * np.interp(s, np.arange(0, L[-1] + 2 * c, c), r.normal(0, 1, len(np.arange(0, L[-1] + 2 * c, c)))); q[:, 0] += tr(esp * .13, 60); q[:, 1] += tr(esp * .13, 60); lar = esp * (1 + .16 * np.clip(tr(1, 110), -1.6, 1.6)) * np.minimum(1, .45 + np.minimum(s, L[-1] - s) / (esp * 2.5)); o = np.floor(q.min(0) - esp * 2); q -= o; W, H = np.ceil(q.max(0) + esp * 2).astype(int); m = np.zeros((H, W), np.uint8); T = np.zeros((H, W), np.float32)
    for k in range(n - 1): cv2.line(m, tuple(int(v) for v in np.round(q[k] * 16)), tuple(int(v) for v in np.round(q[k + 1] * 16)), 255, max(1, int(round(lar[k]))), cv2.LINE_AA, 4)
    if t0 is not None:
        for k in range(n - 1, -1, -1): cv2.circle(T, tuple(int(v) for v in np.round(q[k])), int(esp + 6), float(t0 + dur * k / (n - 1)), -1)
        T[T == 0] = t0 + dur
    P.aplica((m * _cera(H, W, semente)).astype(np.uint8), o[0], o[1], cor, None if t0 is None else T, .94)

def _cera(h, w, semente=0):
    if "c" not in _gasto: r = np.random.default_rng(5); a = cv2.GaussianBlur(r.normal(0, 1, (1400, 1400)).astype(np.float32), (0, 0), 1.7); a /= a.std(); _gasto["c"] = np.clip(.98 - np.clip(a - .55, 0, 1.4) * .85, .12, 1)
    a = _gasto["c"]; return a[np.ix_((np.arange(h) + 97 * semente) % 1400, (np.arange(w) + 53 * semente) % 1400)]

def rodeia(P, cx, cy, rx, ry, esp=15, t0=None, dur=.75, cor=LAPIS, voltas=1.22, semente=1):
    """volta de lápis em torno de alguma coisa, que passa do começo como à mão"""
    a = np.linspace(-2.5, -2.5 + 2 * np.pi * voltas, 150); k = 1 + .07 * np.linspace(-1, 1, 150); lapis(P, np.stack([cx + rx * k * np.cos(a), cy + ry * k * np.sin(a)], 1), esp, t0, dur, cor, semente)

def escreve(P, x, y, s, tam, t, cor=LAPIS, vel=17):
    """letra de mão a lápis, aparecendo da esquerda para a direita. t = começo, ou o tempo de cada letra"""
    f = tipo("mao", tam); m = _mascara(s, f, 14); m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(1, int(tam / 38)),) * 2)); T = None
    if t is not None: t = t + np.arange(len(s)) / vel if np.isscalar(t) else np.asarray(t); xs = [14 + f.getlength(s[:k]) for k in range(len(s))] + [m.shape[1]]; T = np.broadcast_to(np.interp(np.arange(m.shape[1]), xs, np.r_[t, t[-1] + .1]).astype(np.float32)[None], m.shape)
    P.aplica((m * _cera(*m.shape, 3)).astype(np.uint8), x - 14, y - 14, cor, T, .95)

def pincel(P, x0, y0, x1, y1, demaos, raspa=None, semente=4, cor=(246, 242, 232)):
    """tinta branca passada a pincel sobre a área, em demãos [(começo, duração, passadas, cobertura)]; raspa = (começo, duração): a tinta sai, sobram restos.
    Sem tempos (começo None) a primeira demão fica pintada no papel"""
    r = np.random.default_rng(semente); w, h = int(x1 - x0), int(y1 - y0); A = np.zeros((h, w), np.float32); T = np.full((h, w), 1e9, np.float32); B = np.zeros((h, w), np.float32); X = np.arange(w, dtype=np.float32); Y = np.arange(h, dtype=np.float32)
    for d, (t0, dur, n, cob) in enumerate(demaos):
        passo = h / n
        for k in range(n):
            lar = passo * r.uniform(1.12, 1.34); cy = passo * (k + .5) + r.uniform(-.07, .07) * passo; ida = (k + d) % 2 == 0; a, b = r.uniform(0, .055) * w, w - r.uniform(0, .055) * w; curva = cy + passo * .10 * np.sin(X / w * r.uniform(2, 4) + r.uniform(0, 6)); v = (Y[:, None] - curva[None]) / (lar / 2)
            nb = max(30, int(lar / 4)); cer = cv2.GaussianBlur(r.normal(0, 1, (nb, 90)).astype(np.float32), (0, 0), sigmaX=11, sigmaY=.8); cer /= cer.std(); gro = cv2.GaussianBlur(r.normal(0, 1, (nb, 90)).astype(np.float32), (0, 0), sigmaX=16, sigmaY=nb / 13); gro /= gro.std(); u = np.clip((X - a) / (b - a), 0, 1); u = u if ida else 1 - u; mx, my = np.broadcast_to(u[None] * 89, v.shape).astype(np.float32), ((v + 1) / 2 * (nb - 1)).astype(np.float32)
            fio = cv2.remap(cer * .75 + gro * .65, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); x_ = u[None] * (b - a); meia = np.sqrt(np.clip(1 - (1 - np.minimum(x_, lar * .55) / (lar * .55)) ** 2, 0, 1))      # começo redondo do pincel
            seco = cob * 1.5 - 2.6 * np.clip(u - .55, 0, 1)[None] ** 1.3 * (1.35 - min(1.2, cob)) * 2; al = np.clip((fio + seco) * 2.4 + .5, 0, 1); al *= np.clip((meia - np.abs(v) + .05 * fio) * lar / 5, 0, 1); al *= (X[None] >= a - 2) & (X[None] <= b + 40 * fio - 40)
            tt = 0 if t0 is None else t0 + dur * (k + u) / n; novo = al > .5; T = np.where(novo & (T > 1e8), tt, T); B = np.where(al > A, fio - 1.5 * np.clip(v, -.3, 1) ** 3, B); A = np.maximum(A, al)
    luz = np.clip(.985 + .032 * B + .05 * cv2.Sobel(cv2.GaussianBlur(B, (0, 0), 1.2), cv2.CV_32F, 0, 1, ksize=3), .80, 1.04)[..., None]; C = np.clip(np.array(cor, np.float32) * luz, 0, 255); T = np.where(T > 1e8, demaos[-1][0] or 0, T); F = None
    if raspa:
        t0, dur = raspa; n = 7; F = np.full((h, w), 1e9, np.float32); inc = h * .22
        for k in range(n):
            ida = k % 2 == 0; lar = w / n * 1.3; cx = w * (k + .5) / n; eixo = cx + (h / 2 - Y[:, None]) * .28; v = (X[None] - eixo) / (lar / 2); u = np.clip(Y / h, 0, 1)[:, None]; u = 1 - u if ida else u; nb = 70; cer = cv2.GaussianBlur(r.normal(0, 1, (40, nb)).astype(np.float32), (0, 0), sigmaX=.8, sigmaY=7); cer /= cer.std(); fio = cv2.remap(cer, np.clip((v + 1) / 2 * (nb - 1), 0, nb - 1).astype(np.float32), np.broadcast_to(u * 39, v.shape).astype(np.float32), cv2.INTER_LINEAR); sai = (np.abs(v) < 1) & (fio < 1.75); F = np.where(sai & (F > 1e8), t0 + dur * (k + u) / n, F)
    P.aplica((np.clip(A, 0, 1) * 250).astype(np.uint8), x0, y0, C, None if demaos[0][0] is None else T, 1., F)


# ------------------------------------------------------------------ peças
def _recorte(P, r, amp=5, lados="tblr"):
    """borda cortada à tesoura: quase reta, com pequenos desvios"""
    for lado in lados:
        n = P.w if lado in "tb" else P.h; m = P.h if lado in "tb" else P.w; b = np.interp(np.arange(n), np.linspace(0, n, max(4, n // 170)), r.uniform(0, amp * 2, max(4, n // 170))) + np.interp(np.arange(n), np.linspace(0, n, max(4, n // 9)), r.uniform(0, 1.6, max(4, n // 9))); d = np.arange(m)
        if lado in "br": d = d[::-1]
        c = d[:, None] < b[None] if lado in "tb" else d[None] < b[:, None]; P.alfa[c] = 0

def _tempos(pc, c, s, q):
    """(tempo por letra, palavras ditas). q False = já impresso"""
    if q is False or c is None: return None, []
    return pc.fala.letras(c, s, q, vel=26)

def _miudo(l, larg):
    """fonte do texto miúdo, encolhida se a linha não couber"""
    f = tipo(l.get("f", "mono"), l.get("tam", 58)); s = l["mi"]; k = .13 if s.isupper() and l.get("f", "mono") == "mono" else 0
    while f.getlength(s) + f.size * k * len(s) > larg and f.size > 20: f = tipo(l.get("f", "mono"), f.size - 2)
    return f

def _tinta(l, larg): f, b = cabe(l.get("l") or l["faixa"], "titulo", larg * l.get("larg", 1) * (.945 if "faixa" in l else 1), l.get("alt", 900)); return b[3] - b[1]
def _altura(l, larg):
    """altura que uma linha do cartaz vai ocupar"""
    q = l.get("depois", {"l": 58, "faixa": 50, "mi": 44, "opcoes": 50, "par": 40}.get(next(k for k in l if k in ("l", "faixa", "mi", "opcoes", "par", "vao", "fio")), 34))
    if "vao" in l: return l["vao"]
    if "l" in l: return _tinta(l, larg) + q
    if "faixa" in l: return _tinta(l, larg) * 1.40 + larg * l.get("larg", 1) * .0245 + q
    if "mi" in l: b = _miudo(l, larg).getbbox(l["mi"]); return b[3] - b[1] + q
    if "opcoes" in l: b = tipo("titulo", l.get("tam", 170)).getbbox("H"); return (b[3] - b[1]) * 1.12 + q
    if "par" in l: f = tipo(l.get("f", "mono"), l.get("tam", 40)); return len(_linhas(l["par"], f, larg * l.get("larg", .8))) * f.size * 1.3 + q
    return 31 + q

def faixa(pc, P, x, y, larg, s, alt, t, fundo=OURO, cor=PRETO, ang=-1.4, forte=.8):
    """a faixa inclinada do canal. Com tempo, ela se desenrola da esquerda para a direita junto com a voz"""
    f, b = cabe(s, "titulo", larg * .945, alt); th = b[3] - b[1]; H_ = int(th * 1.40); im = folha(pc.papel_base(), larg, H_, len(s) + 21, fundo).astype(np.float32); p = int(f.size * .26); m = np.zeros((H_ + 4 * p, larg + 4 * p), np.float32); g = _mascara(s, f, p); X, Y = int((larg - (b[2] - b[0])) / 2 - b[0]) + 2 * p, int((H_ - th) / 2 - b[1]) + 2 * p; m[Y - p:Y - p + g.shape[0], X - p:X - p + g.shape[1]] = g; m = m[2 * p:2 * p + H_, 2 * p:2 * p + larg]; m = (m / 255 * gasto(H_, larg, larg, H_, forte))[..., None]; im = im * (1 - m) + np.array(cor, np.float32) * m
    r = np.random.default_rng(len(s)); al = np.full((H_, larg), 255, np.float32); c = lambda n, a: np.interp(np.arange(n), np.linspace(0, n, max(4, n // 120)), r.uniform(0, a, max(4, n // 120))); xx, yy = np.arange(larg), np.arange(H_); al[yy[:, None] < c(larg, 5)[None]] = 0; al[H_ - 1 - yy[:, None] < c(larg, 5)[None]] = 0; al[xx[None] < c(H_, 7)[:, None]] = 0; al[larg - 1 - xx[None] < c(H_, 7)[:, None]] = 0
    an = math.radians(ang); ca, sa = math.cos(an), math.sin(an); W2, H2 = int(larg * ca + H_ * abs(sa)) + 4, int(larg * abs(sa) + H_ * ca) + 4; M = np.array([[ca, -sa, W2 / 2 - ca * larg / 2 + sa * H_ / 2], [sa, ca, H2 / 2 - sa * larg / 2 - ca * H_ / 2]]); w = lambda z, i=cv2.INTER_LINEAR, b_=cv2.BORDER_CONSTANT: cv2.warpAffine(z, M, (W2, H2), flags=i, borderMode=b_); T = None
    if t is not None: xs = [X - 2 * p + b[0] + f.getlength(s[:k]) for k in range(len(s))]; T = w(np.broadcast_to(np.interp(xx, [0] + xs + [larg], np.r_[t[0] - .16, t, t[-1] + .16]).astype(np.float32)[None], (H_, larg)).copy(), cv2.INTER_LINEAR, cv2.BORDER_REPLICATE)
    if t is not None and getattr(P, "seco", 0): P.aplica((w(m[..., 0].astype(np.float32)) * 255).astype(np.uint8), x - (W2 - larg) / 2, y, CREME if P.img[::40, ::40].mean() < 90 else PRETO, None, P.seco)
    P.aplica(w(al).astype(np.uint8), x - (W2 - larg) / 2, y, w(im.astype(np.float32), cv2.INTER_LINEAR, cv2.BORDER_REPLICATE), T); return H2

def cartaz(pc, Papel, d, t0):
    """folha composta à moda antiga. d["cartaz"]: linhas de cima para baixo
       {"faixa": texto, "alt", "q"} a faixa dourada inclinada ("fundo": "branco" para a clara)
       {"l": texto, "cor", "alt": altura máxima, "larg": fração da medida, "q": quando (sem q = junto com a voz; false = já impresso), "c": cena}
       {"mi": texto miúdo entre fios, "tam", "f"}   {"fio": 1 fino, 2 grosso e fino, 3 duplo}   {"vao": px}
       d["altura"]: [de, até] fração da tela onde o texto cabe; as letras grandes encolhem até caber e o bloco fica no meio
       d["fundo"]: {"foto", "recorte", "luz": .5} fotografia escurecida por trás do texto
       d["figura"]: {"foto", "x", "y", "w", "recorte"} retrato impresso no papel, na frente das letras
       d["tinta"]: {"linha": n, "demaos": [[quando, dur, passadas, cobertura]], "raspa": [quando, dur]}
       d["lapis"]: riscos (ver riscos())"""
    L, A = d["tam"]; tinta = d.get("cor", "creme"); r = np.random.default_rng(d.get("semente", L + A)); P = Papel(L, A, t0=t0, textura=False); P.img[:] = folha(pc.papel_base(), L, A, d.get("semente", 3), d.get("tom", (30, 25, 18))); P.tipo = "cartaz"; P.miolo = (0, 0, 1, 1); P.seco = d.get("seco", .06); c0 = d.get("c"); ml, mt = d.get("margem", [150, 130]); col = d.get("medida") or [ml, L - ml]; y = mt; P.linhas = []
    if d.get("fundo"): _fundo(pc, P, d["fundo"], d.get("c"))
    if d.get("figura"): figura(pc, P, d["figura"], d.get("c"))
    larg = col[1] - col[0]; linhas = [dict(l) for l in d["cartaz"]]; P.janela = None
    if "altura" in d:                                              # cabe na parte livre da tela: acima da legenda, abaixo da etiqueta
        z = L * 9 / 16; y0, y1 = (v * z for v in d["altura"]); P.janela = min(1., z / A)
        for _ in range(24):
            tot = sum(_altura(l, larg) for l in linhas) - linhas[-1].get("depois", 0)
            if tot <= y1 - y0: break
            for l in linhas:
                if "l" in l or "faixa" in l: l["alt"] = _tinta(l, larg) * .95
        y = y0 + max(0, (y1 - y0 - tot) / 2)
    for l in linhas:
        c = l.get("c", c0); X0, X1 = col; larg = X1 - X0
        if "vao" in l: y += l["vao"]; continue
        if "fio" in l:
            for dy, e in {1: [(0, 5)], 2: [(0, 16), (26, 5)], 3: [(0, 5), (14, 5)]}[l["fio"]]: m = np.full((e, larg), 255, np.float32) * gasto(e, larg, y, 7); P.aplica(m.astype(np.uint8), X0, y + dy, CORES[l.get("cor", "ouro")])
            y += {1: 5, 2: 31, 3: 19}[l["fio"]] + l.get("depois", 34); continue
        if "mi" in l:
            s = l["mi"]; f = _miudo(l, larg); tr = l.get("trilho", f.size * (.13 if s.isupper() and l.get("f", "mono") == "mono" else 0)); w = f.getlength(s) + tr * (len(s) - 1); b = f.getbbox(s); x = X0 if l.get("anc") == "l" else X0 + (larg - w) / 2; t, fal = _tempos(pc, c, s, l.get("q", False)); P.falado += fal; imprime(P, x, y - b[1], s, f, CORES[l.get("cor", tinta)], t, .35, tr); my = y + (b[3] - b[1]) / 2
            if l.get("fios") and l.get("anc") != "l" and larg - w > 220:
                for a, z in ((X0, x - 46), (x + w + 46, X1)): P.aplica(np.full((5, int(z - a)), 235, np.uint8), a, my - 8, CORES["ouro"]); P.aplica(np.full((5, int(z - a)), 235, np.uint8), a, my + 5, CORES["ouro"])
            P.linhas.append((X0, y, X1, y + b[3] - b[1])); y += b[3] - b[1] + l.get("depois", 44); continue
        if "opcoes" in l:                                          # quadradinhos de voto
            f = tipo("titulo", l.get("tam", 170)); b = f.getbbox("H"); hc = b[3] - b[1]; q = int(hc * 1.12); vs = l["opcoes"]; ws = [q + hc * .55 + f.getlength(v) for v in vs]; vao = (larg - sum(ws)) / (len(vs) + 1); x = X0 + vao; t = None if l.get("q") is None else pc.fala.achar(c, l["q"])
            for v, w in zip(vs, ws): m = np.full((q, q), 255, np.float32); m[13:-13, 13:-13] = 0; P.aplica((m * gasto(q, q, int(x), 9)).astype(np.uint8), x, y - (q - hc) / 2, CORES[l.get("cor", tinta)], t); imprime(P, x + q + hc * .55, y - b[1], v, f, CORES[l.get("cor", tinta)], None if t is None else t + np.arange(len(v)) / 40, .6); x += w + vao
            y += q + l.get("depois", 50); continue
        if "par" in l:
            f = tipo(l.get("f", "mono"), l.get("tam", 40))
            for ln in _linhas(l["par"], f, larg * l.get("larg", .8)): b = f.getbbox(ln); imprime(P, X0 + (larg - f.getlength(ln)) / 2, y, ln, f, CORES[l.get("cor", "apagado")], None, .2); y += f.size * 1.3
            y += l.get("depois", 40); continue
        if "faixa" in l:
            s = l["faixa"]; W_ = larg * l.get("larg", 1); f, b = cabe(s, "titulo", W_ * .945, l.get("alt", 900)); W_ = int(min(W_, (b[2] - b[0]) / .90)); t, fal = _tempos(pc, c, s, l.get("q")); P.falado += fal; h = faixa(pc, P, X0 + ((larg - W_) / 2 if l.get("anc") != "l" else 0), y, W_, s, l.get("alt", 900), t, CORES[l.get("fundo", "ouro")]); P.linhas.append((X0, y, X0 + W_, y + h)); y += h + l.get("depois", 50); continue
        s = l["l"]; W_ = larg * l.get("larg", 1); f, b = cabe(s, l.get("f", "titulo"), W_, l.get("alt", 900)); w = b[2] - b[0]; x = X0 + ((larg - w) / 2 if l.get("anc") != "l" else 0) - b[0]; t, fal = _tempos(pc, c, s, l.get("q")); P.falado += fal; imprime(P, x, y - b[1], s, f, CORES[l.get("cor", tinta)], t, l.get("gasto", .85)); P.linhas.append((x + b[0], y, x + b[2], y + b[3] - b[1])); y += b[3] - b[1] + l.get("depois", 58)
    P.sobra = A - y
    for k, (a, b, z, e) in enumerate(P.linhas): P.partes[str(k + 1)] = (a / L, b / A, z / L, e / A)
    if d.get("tinta"):
        u = d["tinta"]; a, b, z, e = P.linhas[u["linha"]]; ac = lambda q, c=c0: None if q is None else pc.fala.achar(*q) if isinstance(q, list) else pc.fala.achar(c, q); fx, fy = u.get("folga", [60, 30]); pincel(P, a - fx, b - fy, z + fx, e + fy, [(ac(q), dd, n, cob) for q, dd, n, cob in u["demaos"]], (ac(u["raspa"][0]), u["raspa"][1]) if u.get("raspa") else None)
    riscos(pc, P, d.get("lapis", []), c0); _recorte(P, r, d.get("amp", 6)); return P

def _fundo(pc, P, g, c):
    """fotografia impressa no papel preto, bem escura, para o texto ler por cima"""
    im = pc.imagem(g["foto"]); h, w = im.shape[:2]; r = g.get("recorte", [0, 0, 1, 1]); im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]; k = max(P.w / w, P.h / h); a, b = int(P.w / k), int(P.h / k); im = im[(h - b) // 2:(h - b) // 2 + b, (w - a) // 2:(w - a) // 2 + a]; v = cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2GRAY), (P.w, P.h), interpolation=cv2.INTER_CUBIC).astype(np.float32); lo, hi = np.percentile(v[::9, ::9], (2, 98)); v = np.clip((v - lo) / (hi - lo), 0, 1.05) ** 1.15 * g.get("luz", .42)
    P.img[:] = np.clip(P.img * (1 - v[..., None]) + np.array((214, 190, 146), np.float32) * v[..., None], 0, 255); P.credito = {**pc.credito(g["foto"], c), "baixo": g.get("etiqueta") == "baixo"}

def pictograma(nome, h):
    """silhueta simples (corredor ou pessoa) com h px de altura, para contar gente num esquema"""
    k = ("pic", nome, h)
    if k not in _f:
        g = 6; T = h * g; im = Image.new("L", (T, T), 0); D = ImageDraw.Draw(im); e = int(T * .115)
        def risco(*p, e=e):
            q = [(x * T, y * T) for x, y in p]; D.line(q, fill=255, width=e, joint="curve"); [D.ellipse([x - e / 2, y - e / 2, x + e / 2, y + e / 2], fill=255) for x, y in q]
        if nome == "corredor": D.ellipse([.56 * T, .02 * T, .74 * T, .20 * T], fill=255); risco((.56, .27), (.45, .53), e=int(T * .16)); risco((.56, .27), (.72, .42), (.87, .33), e=int(T * .085)); risco((.54, .27), (.33, .30), (.23, .45), e=int(T * .085)); risco((.45, .54), (.65, .64), (.60, .87), (.70, .90)); risco((.44, .54), (.36, .75), (.13, .77), (.09, .69))
        else: D.ellipse([.40 * T, .02 * T, .60 * T, .22 * T], fill=255); risco((.5, .34), (.5, .58), e=int(T * .24)); risco((.36, .32), (.33, .58), e=int(T * .08)); risco((.64, .32), (.67, .58), e=int(T * .08)); risco((.44, .60), (.43, .94)); risco((.56, .60), (.57, .94))
        _f[k] = np.asarray(im.resize((h, h), Image.LANCZOS))
    return _f[k]


def quadro(pc, Papel, d, t0):
    """esquema a lápis no papel preto. d["quadro"]: ["circ", x, y, r] ["linha", x0, y0, x1, y1] ["seta", x0, y0, x1, y1] ["x", x, y, r] ["pessoa", x, y, r] ["batata", x, y, r, ângulo] ["txt", x, y, texto, altura] ["mao", x, y, texto, tamanho] ["gente", x, y, passo, colunas, de, até, figura, altura],
       cada um com {"q": quando, "mais", "c": cena, "cor", "esp", "dur", "anc"}; sem q = já está no papel. Medidas em px da peça"""
    L, A = d["tam"]; P = Papel(L, A, t0=t0, textura=False); P.img[:] = folha(pc.papel_base(), L, A, d.get("semente", 8), (30, 25, 18)); P.tipo = "cartaz"; P.miolo = (0, 0, 1, 1); P.seco = d.get("seco", .06); P.janela = min(1., L * 9 / 16 / A) if d.get("janela", True) else None; P.linhas = []
    for n, it in enumerate(d["quadro"]):
        o = it[-1] if isinstance(it[-1], dict) else {}; k, *a = it[:-1] if isinstance(it[-1], dict) else it; c = o.get("c", d.get("c")); cor = CORES[o.get("cor", "creme")]; e = o.get("esp", 15); q = o.get("q"); t = None if q is None else pc.fala.achar(c, q) + o.get("mais", 0); dur = o.get("dur", .55)
        if k == "circ": rodeia(P, a[0], a[1], a[2], o.get("ry", a[2]), e, t, dur, cor, o.get("voltas", 1.12), n + 1)
        elif k == "linha":
            if o.get("trac"):
                p, z = np.array(a[:2], float), np.array(a[2:4], float); T_ = max(2, int(np.hypot(*(z - p)) / o["trac"]))
                for j in range(T_): u = j / T_; lapis(P, [p + (z - p) * u, p + (z - p) * (u + .58 / T_)], e, None if t is None else t + dur * u, dur / T_, cor, n + j)
            else: lapis(P, [a[:2], a[2:4]], e, t, dur, cor, n)
        elif k == "x": r = a[2]; lapis(P, [(a[0] - r, a[1] - r), (a[0] + r, a[1] + r)], e, t, .22, cor, n); lapis(P, [(a[0] + r, a[1] - r), (a[0] - r, a[1] + r)], e, None if t is None else t + .24, .22, cor, n + 1)
        elif k == "pessoa":
            x, y, r = a; s = np.linspace(np.pi, 2 * np.pi, 40); rodeia(P, x, y - r * .95, r * .5, r * .52, e, t, .3, cor, 1.1, n + 1); lapis(P, np.stack([x + r * np.cos(s), y + r * .95 + r * 1.15 * np.sin(s)], 1), e, None if t is None else t + .2, .3, cor, n)
        elif k == "batata":
            x, y, r, an = a; s = np.linspace(0, 2 * np.pi * 1.06, 60); an = math.radians(an); f = 1 + .07 * np.sin(2 * s + n) + .05 * np.sin(3 * s + 2 * n); u, v = r * f * np.cos(s), r * .70 * f * np.sin(s); lapis(P, np.stack([x + u * math.cos(an) - v * math.sin(an), y + u * math.sin(an) + v * math.cos(an)], 1), e, t, .35, cor, n)
            for j in range(3): b = n * 1.7 + j * 2.1; p = np.array([x + r * .45 * math.cos(b), y + r * .3 * math.sin(b)]); lapis(P, [p, p + (r * .13, r * .05)], max(7, e * .6), None if t is None else t + .35, .05, cor, j)
        elif k in ("txt", "mao"):
            x, y, s, h = a; T, fal = (None, []) if t is None else pc.fala.letras(c, s, q, vel=20)
            if T is not None: T = T + o.get("mais", 0); P.falado += fal
            if k == "txt": f = tipo(o.get("f", "titulo"), 200); f = tipo(o.get("f", "titulo"), 200 * h / (f.getbbox("H")[3] - f.getbbox("H")[1])); b = f.getbbox("H"); w = f.getlength(s); imprime(P, x - w * {"m": .5, "l": 0, "r": 1}[o.get("anc", "m")], y - b[1] - h / 2, s, f, cor, T, .6)
            else: f = tipo("mao", h); escreve(P, x - (f.getlength(s) / 2 if o.get("anc", "m") == "m" else 0), y - h * .5, s, h, T, cor)
        elif k == "seta": riscos(pc, P, [["seta", a[0] / L, a[1] / A, a[2] / L, a[3] / A, q if q is not None else False, {**o}]], c)
        elif k == "gente":                                         # ["gente", x, y, passo, colunas, de, até, "corredor" ou "pessoa", altura]: uma figura para cada um, contadas em "dur" segundos
            x, y, passo, col, de, ate, nome, h = a; m = pictograma(nome, h)
            for j in range(de, ate): P.aplica((m * gasto(*m.shape, 31 * j, 17 * j, .5)).astype(np.uint8), x + (j % col) * passo - h / 2, y + (j // col) * passo * 1.12 - h / 2, cor, None if t is None else t + dur * (j - de) / max(1, ate - de))
        else: raise SystemExit(f"quadro: não conheço {k}")
    _recorte(P, np.random.default_rng(L), 6); return P

def _linhas(s, f, larg):
    out, cur = [], ""
    for p in s.split():
        if cur and f.getlength(cur + " " + p) > larg: out.append(cur); cur = p
        else: cur = (cur + " " + p).strip()
    return out + [cur]

def riscos(pc, P, L, c0):
    """lápis sobre a peça; medidas de 0 a 1. ["marca", [[x0, y0, x1, y1]...], de, até] ["volta", x, y, rx, ry, quando] ["linha", x0, y0, x1, y1, quando] ["seta", x0, y0, x1, y1, quando] ["mao", x, y, texto, tamanho px, quando] ["caixa", x, y, lado, quando]"""
    for it in L:
        o = it[-1] if isinstance(it[-1], dict) else {}; k, *a = it[:-1] if isinstance(it[-1], dict) else it; c = o.get("c", c0); W, H = P.w, P.h; e = o.get("esp", 15); cor = CORES[o.get("cor", "lapis")]
        if k == "marca":                                           # ["marca", [[x0, y0, x1, y1], ...], de, até]: o dourado passa pelas linhas enquanto a frase é dita
            cx, q0, q1 = a; t = pc.fala.achar(c, q0) - .1; z = max(t + .5, pc.fala.achar(c, q1) + o.get("mais", .3)); ls = [b[2] - b[0] for b in cx]; ac = 0; P.marcas = getattr(P, "marcas", []) + [(t, z, cx)]; tom = np.array(CORES["ouro"], np.float32) / 226 * np.array([1.08, 1.0, .78], np.float32); r = np.random.default_rng(len(cx) + 3)
            for b, lw in zip(cx, ls): x0, y0, x1, y1 = (int(v) for v in (b[0] * W, b[1] * H, b[2] * W, b[3] * H)); h_, w_ = y1 - y0, x1 - x0; m = np.zeros((h_, w_), np.float32); on = lambda n, a_: np.interp(np.arange(n), np.linspace(0, n, max(3, n // 90)), r.uniform(0, a_, max(3, n // 90))); yy = np.arange(h_)[:, None]; m[(yy >= on(w_, h_ * .10)[None]) & (yy < h_ - on(w_, h_ * .10)[None])] = 1; m[:, :2] = 0; m = cv2.GaussianBlur(m, (0, 0), 1.2) * (.93 + .07 * _cera(h_, w_, 1)); base = P.img[y0:y1, x0:x1].astype(np.float32); T = np.broadcast_to((t + (z - t) * (ac + lw * np.linspace(0, 1, w_)) / sum(ls)).astype(np.float32)[None], (h_, w_)); P.aplica((m * 255).astype(np.uint8), x0, y0, np.clip(base * tom, 0, 255), T); ac += lw
            continue
        if k in ("corta", "sob", "cerca"):                        # ["corta", n, quando] risca a n-ésima linha do cartaz; "sob" sublinha; "cerca" faz a volta nela
            x0, y0, x1, y1 = P.linhas[a[0] - 1]; t = pc.fala.achar(c, a[1]) + o.get("mais", 0); h = y1 - y0; e = o.get("esp", 30); dur = o.get("dur", .5)
            if k == "corta": lapis(P, [(x0 - 50, y0 + h * .60), (x1 + 50, y0 + h * .44)], e, t, dur, cor, 3); lapis(P, [(x1 + 20, y0 + h * .66), (x0 - 20, y0 + h * .74)], e * .8, t + dur + .06, dur * .8, cor, 5)
            elif k == "sob": lapis(P, [(x0, y1 + h * .22), (x1, y1 + h * .17)], e, t, dur, cor, 3)
            else: rodeia(P, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 90, h / 2 + 60, e, t, o.get("dur", .8), cor)
            continue
        q = a[-1]; t = None if q is False else pc.fala.achar(c, q) + o.get("mais", 0)
        if k == "volta": rodeia(P, a[0] * W, a[1] * H, a[2] * W, a[3] * H, e, t, o.get("dur", .75), cor, o.get("voltas", 1.22))
        elif k == "linha": lapis(P, [(a[0] * W, a[1] * H), (a[2] * W, a[3] * H)], e, t, o.get("dur", .45), cor, int(a[0] * 99))
        elif k == "seta":
            p, z = np.array([a[0] * W, a[1] * H]), np.array([a[2] * W, a[3] * H]); v = z - p; n = np.array([-v[1], v[0]]) * o.get("curva", .14); s = np.linspace(0, 1, 30)[:, None]; cam = p + v * s + n * 4 * s * (1 - s); lapis(P, cam, e, t, .45, cor, 2); d = cam[-1] - cam[-4]; an = math.atan2(d[1], d[0]); R = o.get("ponta", 70)
            for g in (2.6, -2.6): lapis(P, [z, z + R * np.array([math.cos(an + g), math.sin(an + g)])], e, None if t is None else t + .45, .1, cor, 3)
        elif k == "mao":
            tt, fal = (None, []) if t is None else pc.fala.letras(c, a[2], q, vel=17); escreve(P, a[0] * W, a[1] * H, a[2], a[3], None if t is None else tt + o.get("mais", 0), cor); P.falado += fal
        elif k == "quadro":
            x, y, l = int(a[0] * W), int(a[1] * H), a[2]; m = np.zeros((l, l), np.float32); m[:] = 255; m[11:-11, 11:-11] = 0; P.aplica((m * gasto(l, l, x, y)).astype(np.uint8), x, y, CORES[o.get("cor", "preto")], t)
        elif k == "assina": assina(P, pc.imagem(a[3]), a[0] * W, a[1] * H, a[2], t, o.get("dur", 2.2), CORES[o.get("cor", "preto")])
        elif k == "caixa": x, y, l = a[0] * W, a[1] * H, a[2]; lapis(P, [(x, y), (x + l, y + 4), (x + l - 3, y + l), (x + 2, y + l - 2), (x, y - 6)], e, t, .5, cor, 4)
        else: raise SystemExit(f"lápis: não conheço {k}")

def tira(pc, Papel, d, t0):
    """frase recortada para cair por cima de uma foto. "modo": ouro, preto, branco, bege; "alt" = altura da tira"""
    s, h = d["tira"], d.get("alt", 190); modo = d.get("modo", "ouro"); n = d.get("f", "titulo"); f = tipo(n, 200); H_ = h * d.get("enche", .62); f = tipo(n, 200 * H_ / (f.getbbox("H")[3] - f.getbbox("H")[1])); b = f.getbbox(s); tr = f.size * .13 if n == "mono" else 0; pad = h * .27; L = int(b[2] - b[0] + tr * (len(s) - 1) + 2 * pad); P = Papel(L, h, t0=t0, textura=False); P.img[:] = folha(pc.papel_base(), L, h, len(s) + 5, {"ouro": OURO, "preto": (30, 25, 18), "branco": (243, 238, 226), "bege": (186, 170, 134)}[modo]); P.seco = d.get("seco", .07)
    cor = CORES[d.get("cor", "creme" if modo == "preto" else "preto")]; t, P.falado = _tempos(pc, d.get("c"), s, d.get("q")); base = f.getbbox("H"); imprime(P, pad - b[0], (h - (base[3] - base[1])) / 2 - base[1], s, f, cor, t, d.get("gasto", .7), tr); _recorte(P, np.random.default_rng(len(s)), 4); P.tipo = "tira"; P.miolo = (0, 0, 1, 1); return P

def documento(pc, Papel, d, t0):
    """fotografia ou documento verdadeiro, do jeito que é, cortado à tesoura, com o lápis por cima"""
    k = d["doc"]; im = pc.imagem(k); h, w = im.shape[:2]; r = d.get("recorte")
    if r: im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]
    L = d.get("w", 2300); A = int(h * L / w); P = Papel(L, A, t0=t0, textura=False); a = cv2.resize(im, (L, A), interpolation=cv2.INTER_AREA if L < w else cv2.INTER_CUBIC).astype(np.float32)
    if d.get("tom"): g = a.mean(2, keepdims=True); hi = np.percentile(g, 97); g = np.clip((g - 6) / (hi - 6), 0, 1.03); a = np.array((26, 21, 17), np.float32) * (1 - g) + np.array(d["tom"], np.float32) * g + (a - a.mean(2, keepdims=True)) * .25
    elif d.get("grade"): a = grade(a)
    P.img[:] = np.clip(a, 0, 255); P.credito = pc.credito(k, d.get("c")); P.tipo = "foto"; P.miolo = (0, 0, 1, 1); riscos(pc, P, d.get("lapis", []), d.get("c")); _recorte(P, np.random.default_rng(L), d.get("amp", 6)); return P

def figura(pc, P, g, c):
    """retrato impresso direto no papel do cartaz: o fundo claro do estúdio vira papel e a pessoa fica na frente das letras"""
    im = pc.imagem(g["foto"]); h, w = im.shape[:2]; r = g.get("recorte", [0, 0, 1, 1]); im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]; L = g["w"]; A = int(h * L / w); im = cv2.resize(im, (L, A), interpolation=cv2.INTER_AREA if L < w else cv2.INTER_CUBIC); lum = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)
    k = 900 / L; p = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pl = cv2.cvtColor(p, cv2.COLOR_RGB2GRAY); m = np.full(pl.shape, cv2.GC_PR_BGD, np.uint8); esc = (pl < 105).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(esc, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))); g_ = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); corpo = (lab == g_).astype(np.uint8); cheio = cv2.morphologyEx(corpo, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g.get("fecha", 55),) * 2)); cn, _ = cv2.findContours(cheio, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cheio = cv2.drawContours(np.zeros_like(cheio), cn, -1, 1, -1); m[cheio > 0] = cv2.GC_PR_FGD; m[cv2.erode(corpo, np.ones((3, 3), np.uint8)) > 0] = cv2.GC_FGD; m[cv2.dilate(cheio, np.ones((7, 7), np.uint8)) == 0] = cv2.GC_BGD
    fora = np.zeros(pl.shape, np.uint8)      # onde se sabe que é fundo (contornos de 0 a 1)
    for z in g.get("fora", []): cv2.fillPoly(fora, [np.round(np.array(z) * (p.shape[1], p.shape[0])).astype(np.int32)], 1)
    m[fora > 0] = cv2.GC_BGD
    cv2.grabCut(p[..., ::-1].copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); a = (((m == 1) | (m == 3)) & (fora == 0)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8); cn, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a = cv2.drawContours(np.zeros_like(a), cn, -1, 1, -1); a = cv2.GaussianBlur(cv2.resize(a.astype(np.float32), (L, A), interpolation=cv2.INTER_LINEAR), (0, 0), 1 / k * 2.2); a = np.clip((a - .30) / .40, 0, 1); I = lum / 255; cx = lambda z, n=2 * int(L * .006) + 1: cv2.blur(z, (n, n)); mi, ma = cx(I), cx(a); va = cx(I * I) - mi * mi; ka = (cx(I * a) - mi * ma) / (va + 2e-4); kb = ma - ka * mi; fino = np.clip(cx(ka) * I + cx(kb), 0, 1); a = np.where((a > .02) & (a < .999), np.clip((fino - .12) / .76, 0, 1), a)
    fundo = cv2.inpaint(p, cv2.dilate((cv2.resize(a, (p.shape[1], p.shape[0])) > .02).astype(np.uint8), np.ones((9, 9), np.uint8)), 9, cv2.INPAINT_TELEA); fundo = cv2.GaussianBlur(cv2.resize(cv2.cvtColor(fundo, cv2.COLOR_RGB2GRAY).astype(np.float32), (L, A), interpolation=cv2.INTER_CUBIC), (0, 0), 30); rel = np.clip(lum / np.maximum(fundo, 1) * 1.02, 0, 1); x, y = int(g["x"]), int(g["y"]); x0, y0, x1, y1 = max(0, x), max(0, y), min(P.w, x + L), min(P.h, y + A); S = np.s_[y0 - y:y1 - y, x0 - x:x1 - x]; D = np.s_[y0:y1, x0:x1]
    papel = P.img[D].astype(np.float32); v = np.clip((lum - 8) / (np.percentile(lum[a > .9], 99) - 8), 0, 1)[..., None]; pessoa = np.array((27, 21, 17), np.float32) * (1 - v) + np.array(g.get("luz", (244, 232, 204)), np.float32) * v; al = a[..., None]; P.img[D] = np.clip(papel * (1 - (1 - rel[S][..., None]) * (1 - al[S]) * .0) * (1 - al[S]) + pessoa[S] * al[S] * (.96 + .04 * papel / max(1., float(papel.mean()))), 0, 255).astype(np.uint8); P.frente = np.zeros((P.h, P.w), np.float32); P.frente[D] = a[S]; P.credito = {**pc.credito(g["foto"], c), "baixo": g.get("etiqueta") == "baixo"}

def assina(P, im, x, y, w, t, dur, cor):
    """assinatura verdadeira escrita de novo: a tinta anda pelo próprio traço, a partir da esquerda"""
    import heapq
    g = 255 - cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); ys, xs = np.nonzero(g > 90); g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h = int(g.shape[0] * w / g.shape[1]); m = cv2.resize(g, (w, h), interpolation=cv2.INTER_AREA); k = 520 / w; b = cv2.resize(m, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) > 60; n, lab = cv2.connectedComponents(cv2.dilate(b.astype(np.uint8), np.ones((2, 2), np.uint8)), connectivity=8); T = np.full(b.shape, np.nan); base = 0.
    for c in sorted(range(1, n), key=lambda c: np.nonzero(lab == c)[1].min()):
        ys, xs = np.nonzero(lab == c); i = np.argmin(xs); ini = (int(ys[i]), int(xs[i])); D = {ini: base}; fila = [(base, ini)]
        while fila:
            d, (yy, xx) = heapq.heappop(fila)
            if d > D[(yy, xx)]: continue
            for dy, dx, e in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.41), (1, -1, 1.41), (-1, 1, 1.41), (-1, -1, 1.41)):
                q = (yy + dy, xx + dx)
                if 0 <= q[0] < b.shape[0] and 0 <= q[1] < b.shape[1] and lab[q] == c and d + e < D.get(q, 1e9): D[q] = d + e; heapq.heappush(fila, (d + e, q))
        for (yy, xx), d in D.items(): T[yy, xx] = d
        if len(ys) > 40: base = max(D.values())
    ruim = np.isnan(T); T[ruim] = 0; F = cv2.dilate(T.astype(np.float32), np.ones((9, 9), np.uint8)); T = np.where(ruim, F, T); T = cv2.resize((T / T.max()).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST); P.aplica(np.clip(m.astype(np.float32) * 1.15, 0, 255).astype(np.uint8), x, y, cor, None if t is None else t + dur * T)


# ------------------------------------------------------------------ textos de tela e cartão de capítulo
def legenda(s, W, H):
    f = tipo("mono", 40); L = s.split("\n"); h = len(L) * 54 + 22; im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = max(f.getlength(x) for x in L); d.rectangle([W / 2 - w / 2 - 26, 0, W / 2 + w / 2 + 26, h - 1], fill=(*PRETO, 226)); [d.text((W / 2, 38 + i * 54), x, font=f, fill=(*CREME, 255), anchor="mm") for i, x in enumerate(L)]; return im, H - 46 - h

def selo(W, H=1080):
    """PD na caixinha, no mesmo canto das miniaturas"""
    im = Image.new("RGBA", (W, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = W - 48 - 108; d.rectangle([x, 0, x + 107, 83], fill=(*PRETO, 205), outline=(*CREME, 255), width=5); d.text((x + 54, 41), "PD", font=tipo("titulo", 50), fill=(*CREME, 255), anchor="mm"); return im, 40

SEM_FOTO = re.compile(r"\b(desenho|gravura|pintura|quadro|óleo|aquarela|litografia|ilustração|charge|caricatura|mapa|planta|cartaz|panfleto|(?<!lê )jornal|revista|periódico|livro|página|manuscrito|carta|documento|selo|partitura|soneto|capa|atlas|cédula|edição|tomo)\b", re.I)

def oque(c, pagina=False):
    """o que vai antes do ano na tarja. Só o ano parecia ser a data do fato narrado: "FOTO DE 1964"; quadro, livro, mapa e o que é de antes da fotografia levam "IMAGEM DE" """
    ano = str(c["ano"]); foto = re.search(r"\bfoto", c["cap"], re.I)
    n = "IMAGEM" if pagina or not foto and (SEM_FOTO.search(c["cap"]) or re.search(r"\bpor [A-ZÉ]", c["cap"]) and "foto" not in c["credito"].lower()) or re.match(r"1[5-7]|18[0-4]", re.sub(r"\D", "", ano)) else "FOTO"
    return n + (" DOS" if ano.startswith("anos") else " DO" if ano.startswith("séc") else "" if ano.startswith("antes") else " DE")

def etiqueta(ano, cap, cred, baixo, W, H, base=None, oque=""):
    """ano na faixa dourada inclinada (com "FOTO DE" em cima, quando "oque" vem), o que é a imagem e de quem é"""
    fa, fc, fm = tipo("titulo", 58), tipo("titulo", 38), tipo("mono", 21); g = 3; h = 118; im = Image.new("RGBA", (W * g, h * g), (0, 0, 0, 0)); d = ImageDraw.Draw(im); G = lambda f: tipo({id(fa): "titulo", id(fc): "titulo", id(fm): "mono"}[id(f)], f.size * g); x = 44; wa = _faixa_larg(ano, oque); w = max(fc.getlength(cap), fm.getlength(cred)) + 44; d.rectangle([(x + wa - 14) * g, 10 * g, (x + wa + w) * g, 104 * g], fill=(*PRETO, 232)); d.text(((x + wa + 18) * g, 40 * g), cap, font=G(fc), fill=(*CREME, 255), anchor="lm"); d.text(((x + wa + 18) * g, 82 * g), cred, font=G(fm), fill=(196, 184, 156, 255), anchor="lm")
    if ano: k = math.tan(math.radians(1.6)) * wa / 2; d.polygon([(x * g, (6 + k) * g), ((x + wa) * g, (6 - k) * g), ((x + wa) * g, (106 - k) * g), (x * g, (106 + k) * g)], fill=(*OURO, 255)); z = Image.new("RGBA", im.size, (0, 0, 0, 0)); [ImageDraw.Draw(z).text(((x + wa / 2) * g, y * g), s, font=tipo("titulo", t * g), fill=(*PRETO, 255), anchor="mm") for s, y, t in ([(oque, 28, 27), (ano, 71, 47)] if oque else [(ano, 56, 58)])]; im.alpha_composite(z.rotate(1.6, center=((x + wa / 2) * g, 56 * g), resample=Image.BICUBIC))
    return im.resize((W, h), Image.LANCZOS), H - 30 - h if baixo else 34

def _faixa_larg(ano, oque=""): return 0 if not ano else max(tipo("titulo", 47).getlength(ano), tipo("titulo", 27).getlength(oque)) + 40 if oque else tipo("titulo", 58).getlength(ano) + 40
def etiqueta_larg(ano, cap, cred, oque=""): return int(_faixa_larg(ano, oque) + max(tipo("titulo", 38).getlength(cap), tipo("mono", 21).getlength(cred)) + 44)
def fonte_larg(s): return int(tipo("mono", 21).getlength("FONTE  " + s) + 28)
def fonte(s, W):
    """de onde veio o fato que está sendo contado: uma linha miúda embaixo do selo PD"""
    g = 3; f = tipo("mono", 21 * g); w = fonte_larg(s); im = Image.new("RGBA", (W * g, 34 * g), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = (W - 48 - w) * g; d.rectangle([x, 0, (W - 48) * g, 34 * g], fill=(*PRETO, 226)); d.text((x + 14 * g, 17 * g), "FONTE", font=f, fill=(*OURO, 255), anchor="lm"); d.text((x + 14 * g + f.getlength("FONTE  "), 17 * g), s, font=f, fill=(*CREME, 255), anchor="lm"); return im.resize((W, 34), Image.LANCZOS), 136

def grade(a):
    """foto atual, em cores: um pouco menos saturada e mais quente, para conversar com o preto, creme e dourado do canal"""
    a = a.astype(np.float32); g = a @ np.array([.30, .59, .11], np.float32); a = g[..., None] + (a - g[..., None]) * .84; a = a * np.array([1.015, .985, .925], np.float32); u = np.clip(a / 255, 0, 1); return np.clip((u + .10 * (u - .5) * 4 * u * (1 - u)) * 255, 0, 255)

def capitulo(pc, Papel, s, d, W, H):
    """cartão do capítulo: um cartaz parado, sem nenhum efeito"""
    d = d or {"linhas": compor(s["name"])}; L = [{"mi": f'CAPÍTULO {s["num"]}', "tam": 44, "cor": "ouro", "depois": 46}] + [dict(x) for x in d["linhas"]]; n = sum("mi" not in x for x in L)
    for x in L[1:]: x["q"] = False; x.setdefault("alt", 640 / n); x.setdefault("depois", 40)
    P = cartaz(pc, Papel, {"cartaz": L, "tam": [W, H], "altura": [.10, .92], "margem": d.get("margem", [150, 96]), "semente": 40 + int(s["num"]), "tinta": d.get("tinta"), "lapis": d.get("lapis", []), "amp": 0}, 0.); P.alfa[:] = 255
    return P
