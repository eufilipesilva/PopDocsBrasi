"""Bonecos de infográfico: figura lisa, sem rosto, em creme, com um ou dois elementos coloridos que dizem quem é (o chapéu de couro do cangaceiro, o quepe do policial). Articulados: ombro, cotovelo, pulso, quadril, joelho, tornozelo e coluna.

@pessoa mulher canta                 QUEM x ACOES, em qualquer combinação
@pessoa homem toca|homem canta       até três, lado a lado; "|=TEXTO" põe um rótulo embaixo
Os pés e as mãos vão aonde a ação manda e os joelhos e cotovelos se resolvem sozinhos (_ik).
Medidas em centésimos da altura, y para cima, olhando para a direita. Ângulos em graus: 0 = para baixo, positivo = para a frente."""
import math
import numpy as np
from palco import *
from palco import _u
VM, AZ, VD, COURO, GRAF = (186, 56, 42), (78, 116, 162), (104, 134, 82), (160, 104, 58), (104, 96, 92)     # as cores dos acessórios, sempre em pouca área
# quem é: o corpo é liso e creme; um ou dois elementos coloridos dizem o papel. saia e toga mudam o contorno (o valor é a cor; 1 = creme)
QUEM = dict(homem={}, mulher=dict(saia=1), cantora=dict(saia=OURO, cabelo=COURO), cantor=dict(black=COURO), bailarina=dict(saia=VM, coque=COURO), baiana=dict(saia=1, chapeu="turbante", cor=VM, colar=OURO), senhora=dict(saia=GRAF, coque=(196, 190, 178)),
    cangaceiro=dict(chapeu="cangaco", cor=COURO, lenco=VM), vaqueiro=dict(chapeu="palha", cor=COURO, lenco=OURO), agricultor=dict(chapeu="palha", cor=OURO, susp=AZ), trabalhador=dict(chapeu="obra", cor=OURO, susp=AZ), soldado=dict(chapeu="capacete", cor=VD, cinto=VD), policial=dict(chapeu="quepe", cor=AZ, gravata=AZ), marinheiro=dict(chapeu="marujo", cor=AZ, lenco=AZ), rei=dict(chapeu="coroa", cor=OURO, capa=VM), rainha=dict(chapeu="coroa", cor=OURO, saia=1, faixa=VM),
    juiz=dict(toga=GRAF, gravata=CREME), padre=dict(toga=GRAF, cruz=OURO), freira=dict(toga=GRAF, veu=GRAF, cruz=OURO), terno=dict(gravata=VM), medico=dict(cruz=VM), cozinheiro=dict(chapeu="chef", cor=(214, 204, 180), lenco=VM), jogador=dict(faixa=VD), estudante=dict(mochila=VM), detetive=dict(chapeu="palha", cor=GRAF, gravata=GRAF))


def _s(d, f, a=1., q=0.): return a * math.sin(2 * math.pi * f * d + q)
def _mis(a, b, u): return a + (b - a) * u


# ------------------------------------------------------------------ ações
# q = quanto a bacia sai do lugar; inc = inclinação do tronco; cab = da cabeça; pe = (x, altura, ângulo, dobra da ponta) de cada pé; l = pernas por ângulo
# b = (ombro, cotovelo) de cada braço; m = ponto onde a mão segura, no peito parado ("c", x, y) ou na cabeça ("h", x, y); f = forma de cada mão
PARADO = ((-3.4, 0, 0, 0), (3.6, 0, 0, 0))
SENTADO = ((20, 0, 0, 0), (23.5, 0, 0, 0))


def _pisa(p, s, apoio, sobe, g):
    """onde está um pé no momento p (0 a 1) do passo: calcanhar, planta, ponta e o voo até a frente"""
    p %= 1.
    if p < apoio:
        t = p / apoio; x = s * (1 - 2 * t)
        if t < .16: return x, 0, g * .55 * (1 - t / .16), 0
        k = max(0., (t - .58) / .42); return x, 0, -g * 1.25 * k, g * 1.1 * k
    t = (p - apoio) / (1 - apoio); e = t * t * (3 - 2 * t); return -s + 2 * s * e, sobe * math.sin(math.pi * t ** .8), _mis(-g * 1.6, g * .55, e), g * 1.1 * (1 - e)


def _anda(d, f=.95, s=11.5, sobe=5., br=26, cot=16, inc=2, apoio=.6, g=26, pulo=.9, **k):
    p = d * f; w = _s(d, f, 1, .9); return dict(pe=(_pisa(p, s, apoio, sobe, g), _pisa(p + .5, s, apoio, sobe, g)), b=((-w * br - 2, cot + max(0, -w) * cot * .8), (w * br + 2, cot + max(0, w) * cot * .8)), q=(0, -1.6 - pulo * math.cos(4 * math.pi * f * d - .9)), inc=inc, gira=w * 1.1, cab=1) | k


def _chuta(d):
    t = d % 2.2; k = _mis(0, 1, suave(t, .15, .5)) - _mis(0, 1, suave(t, .68, .16)) * 2.1 + _mis(0, 1, suave(t, 1.2, .6)) * 1.1; return dict(l=((-34 * k + 4, -max(0., k) * 62 - 6, -10 * k), None), pe=(None, (2.6, 0, 0, 0)), b=((40 * k, 26), (-44 * k, 30)), inc=-5 * k + 2, q=(0, -1.4), bola=t)


ACOES = {
    "parado": lambda d: dict(b=((-6 + _s(d, .25, 1.5), 13), (8 - _s(d, .25, 1.5), 12)), q=(_s(d, .16, .7), 0)),
    "anda": _anda, "corre": lambda d: _anda(d, 1.5, 17, 13, 46, 62, 12, .38, 40, 1.6), "marcha": lambda d: _anda(d, 1., 12, 9, 40, 4, -1, .58, 14, .6) | dict(cab=0), "foge": lambda d: _anda(d, 1.75, 18, 14, 50, 66, 17, .36, 42, 1.8) | dict(cab=-6, suor=1),
    "carrega": lambda d: _anda(d, .8, 9, 3.6, 0, 0, -4, .62, 20, .6) | dict(m=(("c", 15, 57), ("c", 18, 61)), f=("segura", "segura"), caixa=1), "empurra": lambda d: _anda(d, .7, 10, 3.6, 0, 0, 17, .62, 26, .6) | dict(m=(("c", 25, 72), ("c", 27, 74)), f=("aberta", "aberta"), cubo=1, cab=-8), "varre": lambda d: dict(m=(("c", 11 + _s(d, .9, 4), 70), ("c", 17 + _s(d, .9, 7), 57)), f=("segura", "segura"), inc=8 + _s(d, .9, 3), vassoura=1, pe=((-5, 0, 0, 0), (6, 0, 0, 0)), cab=6),
    "canta": lambda d: dict(m=(("h", 10.6, -6.2), None), b=((0, 0), (56 + _s(d, .45, 24), 30 + _s(d, .7, 16))), f=("segura", "aberta"), inc=-1 + _s(d, .55, 3), cab=-5 + _s(d, .55, 4), q=(_s(d, .55, 1.6), -.5 - abs(_s(d, .55, .7))), mic=1, boca=.35 + .65 * abs(math.sin(d * 5.3) * math.sin(d * 2.1 + .6))),
    "toca": lambda d: dict(m=(("c", 3.4 + _s(d, 2.2, .9), 57 + _s(d, 2.2, 3.4)), ("c", 21 + _s(d, .45, 2.2), 67.4 + _s(d, .45, .9))), f=("relax", "segura"), inc=2 + _s(d, .55, 2), cab=9 + _s(d, 1.1, 3), q=(_s(d, .55, .9), -.4), viola=1),
    "pandeiro": lambda d: dict(m=(("c", 15, 68 + _s(d, 2.2, 1.6)), ("c", 20, 70 - _s(d, 2.2, .8))), f=("aberta", "segura"), inc=_s(d, 1.1, 2), cab=_s(d, 1.1, 4), q=(_s(d, .55, 1.5), -.6), pandeiro=1), "sanfona": lambda d: dict(m=(("c", -3 - 4 * (1 + _s(d, .5)), 65), ("c", 14 + 4 * (1 + _s(d, .5)), 65)), f=("segura", "segura"), inc=_s(d, .5, 2), cab=4 + _s(d, .5, 4), q=(_s(d, .5, 1.4), -.5), sanfona=1), "piano": lambda d: dict(m=(("c", 22 + _s(d, .6, 3), 61 + abs(_s(d, 2.3, 1.6))), ("c", 28 + _s(d, .5, 3), 61 + abs(_s(d, 1.9, 1.6)))), f=("relax", "relax"), pe=SENTADO, q=(0, -20.5), inc=6 + _s(d, .5, 3), cab=4 + _s(d, .5, 4), banco=1, piano=1), "rege": lambda d: dict(b=((74 + _s(d, .9, 32), 40 + _s(d, .9, 34, .8)), (70 + _s(d, .9, 28, 2.6), 36 + _s(d, .9, 30, 3.2))), f=("segura", "aberta"), batuta=1, inc=_s(d, .45, 3), cab=_s(d, .45, 5)),
    "danca": lambda d: dict(b=((128 + _s(d, .9, 22), 44 + _s(d, .9, 24)), (-52 + _s(d, .9, 24), -30 + _s(d, .9, 20))), pe=((-5 + _s(d, .9, 1), max(0, _s(d, .9, 5)), -max(0, _s(d, .9, 32)), max(0, _s(d, .9, 26))), (6, max(0, -_s(d, .9, 5)), -max(0, -_s(d, .9, 32)), max(0, -_s(d, .9, 26)))), q=(_s(d, .9, 3), -1.6 - abs(_s(d, .9, 1.2))), bacia=_s(d, .9, 8), inc=-_s(d, .9, 6), cab=_s(d, .9, 9), f=("aberta", "aberta")), "samba": lambda d: dict(b=((58 + _s(d, 1.8, 14), 78 + _s(d, 1.8, 12)), (52 - _s(d, 1.8, 14), 72 - _s(d, 1.8, 12))), pe=((-3 + _s(d, 1.8, 5), max(0, _s(d, 1.8, 3.4)), -18 + _s(d, 1.8, 14), 14), (4 - _s(d, 1.8, 5), max(0, -_s(d, 1.8, 3.4)), -18 - _s(d, 1.8, 14), 14)), q=(_s(d, 1.8, 1.4), -2.4), bacia=_s(d, 1.8, 11), inc=-_s(d, 1.8, 5), cab=_s(d, .9, 5)),
    "acena": lambda d: dict(b=((-6, 13), (134 + _s(d, 1.3, 6), 28 + _s(d, 1.3, 22))), f=("relax", "aberta"), cab=-3, inc=-1), "discursa": lambda d: dict(b=((66 + _s(d, .6, 22), 58 + _s(d, .8, 26)), (34, 46)), f=("aponta" if d % 3.4 > 1.7 else "aberta", "relax"), inc=3 + _s(d, .6, 2.5), cab=_s(d, .8, 4), pulpito=1, boca=.3 + .6 * abs(math.sin(d * 6.1) * math.sin(d * 1.7 + 1))), "aponta": lambda d: dict(b=((-6, 14), (90 * ent(d, .2, .35), 4)), f=("relax", "aponta"), inc=3, cab=-2, pe=((-5, 0, 0, 0), (5, 0, 0, 0))), "comemora": lambda d: dict(b=((150 + _s(d, 1.5, 9), 22 + _s(d, 1.5, 12)), (166 - _s(d, 1.5, 9), -14 - _s(d, 1.5, 12))), f=("punho", "punho"), q=(0, max(0, _s(d, 1.1, 6)) - 1.2), pe=((-4.4, max(0, _s(d, 1.1, 6)), -max(0, _s(d, 1.1, 34)), max(0, _s(d, 1.1, 10))), (4.6, max(0, _s(d, 1.1, 6)), -max(0, _s(d, 1.1, 34)), max(0, _s(d, 1.1, 10)))), cab=-10, inc=-3, boca=.8), "aplaude": lambda d: dict(m=(("c", 13.5 + _s(d, 2.4, 1.2), 70 - _s(d, 2.4, 2.4)), ("c", 15.5 - _s(d, 2.4, 1.2), 71 + _s(d, 2.4, 2.4))), f=("aberta", "aberta"), inc=2, cab=-3),
    "pensa": lambda d: dict(m=(("h", 4.4, -8.6), ("c", 5, 64)), f=("punho", "relax"), inc=3 + _s(d, .2, 1), cab=7, pensa=1), "chora": lambda d: dict(m=(("h", 5.8, -1.4), ("h", 7, -2.4)), f=("aberta", "aberta"), inc=10 + _s(d, 1., 1.6), cab=17 + _s(d, 1., 2), choro=1), "le": lambda d: dict(m=(("c", 14, 67), ("c", 19, 69)), f=("segura", "segura"), livro=1, cab=15 + _s(d, .3, 2), inc=2), "telefona": lambda d: dict(m=(("h", 1.6, -2.6), None), b=((0, 0), (22 + _s(d, .5, 10), 64 + _s(d, .7, 18))), f=("segura", "aberta"), inc=_s(d, .3, 2), cab=4, fone=1, boca=.2 + .4 * abs(math.sin(d * 5.7))), "nega": lambda d: dict(b=((48 + _s(d, 1.3, 8), 74), (62 - _s(d, 1.3, 8), 66)), f=("aberta", "aberta"), inc=-4, cab=_s(d, 1.3, 7)),
    "senta": lambda d: dict(b=((20, 48), (28, 46)), pe=SENTADO, q=(0, -20.5), banco=1, inc=_s(d, .22, 1.2)), "escreve": lambda d: dict(m=(("c", 21 + _s(d, 2., 1.), 62 + _s(d, 3.1, .5)), ("c", 25, 62)), f=("segura", "relax"), pe=SENTADO, q=(0, -20.5), banco=1, mesa=1, inc=11, cab=14, caneta=1), "assina": lambda d: dict(m=(("c", 25 + _s(d, 1.8, 1.6), 49 + _s(d, 2.9, .5)), None), b=((0, 0), (30, 30)), f=("segura", "relax"), inc=18, cab=12, mesa=1, caneta=1, pe=((-5, 0, 0, 0), (5, 0, 0, 0))),
    "preso": lambda d: dict(m=(("c", 9, 54), ("c", 11.6, 54.6)), f=("punho", "punho"), inc=6, cab=16 + _s(d, .2, 2), algema=1), "ajoelha": lambda d: dict(l=((4, -90, -172), (10, -96, -172)), q=(0, -23.6), m=(("c", 13, 73), ("c", 14.4, 74)), f=("junta", "junta"), inc=5, cab=16), "reza": lambda d: dict(m=(("c", 12, 74), ("c", 13.4, 75)), f=("junta", "junta"), inc=5, cab=17 + _s(d, .2, 1)), "abraca": lambda d: dict(b=((62, 34), (76, 24)), f=("relax", "relax"), inc=5, cab=5), "cumprimenta": lambda d: dict(m=(("c", 23, 64 + _s(d, 1.4, 1.6) * (d % 3 < 1.6)), None), b=((0, 0), (6, 14)), f=("segura", "relax"), inc=4, cab=2), "brinda": lambda d: dict(m=(("c", 20, 83 + _s(d, .6, 1.4)), None), b=((0, 0), (8, 16)), f=("segura", "relax"), inc=1, cab=-5, taca=1),
    "luta": lambda d: dict(b=((58 + max(0, _s(d, 1.2, 34)), 104 - max(0, _s(d, 1.2, 96))), (50 + max(0, _s(d, 1.2, 36, 3.1)), 104 - max(0, _s(d, 1.2, 96, 3.1)))), f=("punho", "punho"), pe=((-9, 0, -14, 12), (8, 0, 0, 0)), q=(_s(d, 1.2, 1.4), -4 + abs(_s(d, 1.2, .8))), inc=8 + _s(d, 1.2, 3), cab=2), "atira": lambda d: dict(m=(("c", 9, 76), ("c", 23, 77.6)), f=("segura", "segura"), pe=((-9, 0, 0, 0), (9, 0, 0, 0)), q=(0, -2.6), inc=2 - 6 * math.exp(-7 * (d % 1.6)) * (d > .8), cab=4, rifle=1), "trabalha": lambda d: (lambda k: dict(m=(("c", 13 + 6 * k, 70 + 22 * k), ("c", 19 + 2 * k, 58 + 26 * k)), f=("segura", "segura"), inc=20 - 24 * k, cab=8, pe=((-7, 0, -8 * k, 6 * k), (8, 0, 0, 0)), q=(0, -3 + k), enxada=1))(.5 + .5 * _s(d, .75)),
    "filma": lambda d: dict(m=(("h", 8.4, -6.4), ("h", 13, -5)), f=("segura", "segura"), camera=1, cab=2 + _s(d, .2, 3), inc=1), "fotografa": lambda d: dict(m=(("h", 9, -2.6), ("h", 12.6, -2)), f=("segura", "segura"), foto=1, inc=3, cab=3), "chuta": _chuta}
LARGAS = ("piano", "escreve", "assina", "discursa", "empurra", "atira", "varre", "trabalha", "chuta")                      # levam um móvel ou objeto na frente
MOVE = ("anda", "corre", "marcha", "foge", "carrega", "empurra")



# ------------------------------------------------------------------ geometria
def _dir(a): return np.array((math.sin(math.radians(a)), -math.cos(math.radians(a))))
def _rot(p, c, a): t = math.radians(a); p = np.asarray(p, float) - c; return np.stack([p[..., 0] * math.cos(t) - p[..., 1] * math.sin(t), p[..., 0] * math.sin(t) + p[..., 1] * math.cos(t)], -1) + c


def _ik(o, alvo, l1, l2, s):
    """os dois ângulos que levam a ponta até o alvo; s = 1 dobra o joelho para a frente, -1 o cotovelo para trás"""
    v = np.asarray(alvo, float) - o; c = float(np.clip(np.hypot(*v), abs(l1 - l2) + .4, l1 + l2 - .06)); t = math.degrees(math.atan2(v[0], -v[1])); A = math.degrees(math.acos((l1 * l1 + c * c - l2 * l2) / (2 * l1 * c))); a = t + s * A; k = o + l1 * _dir(a); w = o + v / (np.hypot(*v) + 1e-9) * c - k; return a, math.degrees(math.atan2(w[0], -w[1]))


def curva_(P, n=6):
    """contorno macio que passa por todos os pontos"""
    P = np.asarray(P, float); a, b, c, d = np.roll(P, 1, 0), P, np.roll(P, -1, 0), np.roll(P, -2, 0); t = np.linspace(0, 1, n, endpoint=False)[:, None, None]; return (.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)).transpose(1, 0, 2).reshape(-1, 2)


def boneco(P, x, y, alt, d, quem="homem", acao="parado", lado=1, cor=CREME, fundo_=PRETO):
    """um boneco de altura alt com os pés em x, y; lado = 1 olha para a direita, -1 para a esquerda. Um fio da cor do fundo separa as partes que se cruzam"""
    R = QUEM[quem]; A, V = ACOES[acao](d), ACOES[acao](d - .07); u = alt / 100.; X = lambda Q: np.asarray(Q, float) * (u * lado, -u) + (x, y); ln = lambda Q, c, w: P.lin(X(Q), c, w * u); po = lambda Q, c: P.pol(X(Q), c); bo = lambda p, r, c: P.bola(*X(p), r * u, c); sep = lambda Q, w, c=cor: (ln(Q, fundo_, w + 2.2), ln(Q, c, w))
    Q = np.array((0., 50.)) + A.get("q", (0, 0)); inc = A.get("inc", 0); gi = A.get("gira", 0.); cin = Q + _rot((0, 10), (0, 0), -A.get("bacia", 0) - inc * .25); tor = inc * .95 - A.get("bacia", 0) * .5; pc = lambda q: _rot(np.asarray(q, float), (0., 60.), -tor) + cin - (0., 60.); pb = lambda q: _rot(np.asarray(q, float), (0., 50.), -A.get("bacia", 0) - inc * .25) + Q - (0., 50.)
    gc = inc * .35 + A.get("cab", 0) - (inc - V.get("inc", 0)) * 1.5; cc = pc((.4, 82)) + _rot((.6, 9.6), (0, 0), -gc * .8 - tor * .3); hc = lambda q: _rot(np.asarray(q, float), (0, 0), -gc) + cc; omb = (pc((-4.6 - gi, 77.4)), pc((4.8 + gi, 77.4)))
    def braco(i):
        m = (A.get("m") or (None, None))[i]
        if m: a, b = _ik(omb[i], (pc if m[0] == "c" else hc)(m[1:]), 15.6, 17.4, -1)
        else: a, b = A["b"][i]; b += a; a, b = a + tor * .35, b + tor * .35
        c = omb[i] + 15.6 * _dir(a); return [omb[i], c, c + 17.4 * _dir(b)]
    def perna(i):
        o = pb((-2.7 - gi * .6, 49) if i == 0 else (2.7 + gi * .6, 49)); l = (A.get("l") or (None, None))[i]
        if l: a, b, g, dob = l[0], l[0] + l[1], l[2], 0; k = o + 23.4 * _dir(a); t = k + 22.6 * _dir(b)
        else: fx, fy, g, dob = A.get("pe", PARADO)[i]; piv = np.array((-2.6, 0.) if g > 0 else (4.5, 0.)); t = _rot((0, 3.4), piv, g) + (fx, fy); a, b = _ik(o, t, 23.4, 22.6, 1); k = o + 23.4 * _dir(a); t = k + 22.6 * _dir(b)
        z = lambda q: _rot(np.asarray(q, float), (0, 0), g) + t; return [o, k, t], [z((.4, -1.2)), z((4.2, -1.2)), z(_rot((6.6, -1.2), (4.2, -1.2), dob))]
    B, L = (braco(0), braco(1)), (perna(0), perna(1)); esc_ = mescla(cor, fundo_, .34)                    # o braço e a perna de trás ficam um tom abaixo
    if R.get("capa"): b = _s(d, .4, 1.2) + (4 if acao in MOVE else 0); po([pc((-5, 79)), pc((5, 79)), (Q[0] + 2, 12), (Q[0] - 16 - b, 9), pc((-9, 64))], R["capa"])
    if R.get("mochila"): po([pc(q) for q in ((-6, 78), (-13, 76), (-14, 60), (-6, 57))], R["mochila"])
    if R.get("cabelo"): b = _s(d, .5, .6) + (2 if acao in MOVE else 0); po([hc(q) for q in ((-1, 10), (-8, 7), (-9.4, 0), (-10 - b, -13), (-3 - b, -14), (2, -4), (6, 6), (4, 9.6))], R["cabelo"])
    if R.get("black"): bo(hc((-1, 2)), 12, R["black"])
    if R.get("coque"): bo(hc((-7.4, 5)), 4.4, R["coque"])
    if R.get("veu"): b = _s(d, .5, .5); po([hc(q) for q in ((4, 10.6), (-5, 10), (-10, 3), (-12 - b, -15), (3, -13), (6, 4))], R["veu"])
    if A.get("banco"): ln([(-9, 23.6), (12, 23.6)], OURO, 3); [ln([(q, 23), (q * 1.12, 1.4)], OURO, 2.4) for q in (-7.6, 10.6)]
    ln(B[1], esc_, 6.4); [(ln(p, c, 8.4), ln(f, c, 4.6)) if i else (sep(p, 8.4), ln(f, cor, 4.6)) for i, c in ((1, esc_), (0, cor)) for p, f in (L[i],)]
    if R.get("saia") or R.get("toga"):
        ks = [L[0][0][1], L[1][0][1]] + ([L[0][0][2], L[1][0][2]] if R.get("toga") else []); hem = 7 if R.get("toga") else 24; b = _s(d, .5, .7); cs = R.get("saia") or R["toga"]; cs = cor if cs == 1 else cs
        if A.get("banco"): kx = max(k[0] for k in ks[:2]); po([pb((-6, 60)), pb((-7, 46)), (kx - 5, 24 if hem > 20 else 8), (kx + 4, 24 if hem > 20 else 8), (kx + 4, 32), pb((6.4, 56))], cs)
        else: e, r = min(*(k[0] for k in ks), Q[0] - 9) - 3 + b, max(*(k[0] for k in ks), Q[0] + 9) + 3 + b; po([pb((-5, 61)), (e, hem), (r, hem), pb((5, 61))], cs); ln([(e + .6, hem), (r - .6, hem)], cs, 2.4)
    t = [(-6.2, 78), (6.2, 78), (5., 63), (5.6, 50), (-5.6, 50), (-5., 63)] if not (R.get("saia")) else [(-5.2, 77.6), (5.2, 77.6), (3.4, 63), (5.4, 52), (-5.4, 52), (-3.4, 63)]; F = [pc(t[0]), pc(t[1]), pc(t[2]), pb(t[3]), pb(t[4]), pc(t[5])]; ct = R["toga"] if R.get("toga") else OURO if R.get("saia") == OURO else cor; po(F, ct); ln([*F, F[0]], ct, 4.6)
    if R.get("gravata"): po([pc(q) for q in ((1.2, 79.4), (4, 79.4), (4.6, 67), (2.6, 63.6), (.8, 67))], R["gravata"])
    if R.get("cruz"): ln([pc((2, 74)), pc((2, 64))], R["cruz"], 2.2); ln([pc((-1.4, 70.6)), pc((5.4, 70.6))], R["cruz"], 2.2)
    if R.get("faixa"): ln([pc((-6.4, 78)), pb((5.6, 54))], R["faixa"], 3.4)
    if R.get("susp"): po([pc((-3, 70)), pc((6.6, 70)), pb((7, 54)), pb((-7, 54))], R["susp"]); [ln([pc((q, 70)), pc((q + .6, 79.6))], R["susp"], 2) for q in (-1.4, 4.6)]
    if R.get("cinto"): ln([pb((-7, 57)), pb((7, 57))], R["cinto"], 3)
    bo(cc, 8.6, fundo_); bo(cc, 7.4, cor); [bo(pc((-3.4 + k * 2.1, 78.6 - 3 * math.sin(k * math.pi / 4))), 1.3, R["colar"]) for k in range(5)] if R.get("colar") else None; (po([pc(q) for q in ((-6, 82), (6.4, 82), (2.4, 74.4))], R["lenco"]), ln([pc((-5, 81)), pc((-10 - (3 if acao in MOVE else 0), 78 + _s(d, .8, 1)))], R["lenco"], 2.6)) if R.get("lenco") else None
    if R.get("cabelo") or R.get("coque"): po([hc(q) for q in ((-7.6, -1), (-7.8, 5), (-3, 9.4), (3, 9.2), (7, 4.6), (2, 5), (-3, 3))], R.get("cabelo") or R["coque"])
    if R.get("veu"): po([hc(q) for q in ((-8, -6), (-9, 3), (-5, 9.4), (3, 10), (7.4, 5), (1, 5.6), (-3, 2), (-3.4, -8))], R["veu"])
    _chapeu(R.get("chapeu"), R.get("cor", OURO), lambda Q, c: po([hc(q) for q in Q], c), lambda Q, c, w: ln([hc(q) for q in Q], c, w), lambda p, r, c: bo(hc(p), r, c), fundo_)
    frente = lambda: sep(B[0], 6.4, ct); _objeto(P, A, d, X, ln, po, bo, pc, hc, B, frente, u, lado, fundo_)


def _chapeu(h, c, po, ln, bo, F):
    if h == "cangaco": po([(-12, 3), (-10, 9), (-5, 13), (0, 14), (5, 13), (10, 9), (12, 3), (6, 5), (0, 5.6), (-6, 5)], c); [po([(q + r * math.sin(k * math.pi / 5), z + r * math.cos(k * math.pi / 5)) for k in range(10) for r in ((2, .9)[k % 2],)], OURO) for q, z in ((-6, 8.6), (0, 10), (6, 8.6))]
    elif h == "palha": ln([(-11.4, 4.4), (11.4, 4.4)], c, 2.6); po([(-6, 5), (-5, 12), (5, 12), (6, 5)], c); ln([(-5.4, 6.6), (5.4, 6.6)], F, 1.4)
    elif h == "obra": po([(-7.8, 3.4), (-7, 8), (-3, 11), (3, 11), (7, 8), (7.8, 3.4)], c); ln([(-8, 3.4), (11, 3.4)], c, 2)
    elif h == "capacete": po([(-9, 2), (-8.4, 8), (-3, 11.6), (3, 11.6), (8.4, 8), (9, 2)], c)
    elif h == "quepe": po([(-7.4, 4), (-9.4, 10.6), (9.4, 10.6), (7.4, 4)], c); bo((3.4, 7.6), 1.5, OURO); ln([(2, 3.6), (10.6, 2.8)], c, 1.8)
    elif h == "coroa": po([(-7, 5), (-8, 14), (-3.6, 9.4), (0, 15), (3.6, 9.4), (8, 14), (7, 5)], c)
    elif h == "chef": po([(-6, 5), (-6, 11), (6, 11), (6, 5)], c); [bo((q, 12.6), 4.4, c) for q in (-4.6, 0, 4.6)]
    elif h == "marujo": po([(-7, 4), (-8, 9.6), (8, 9.6), (7, 4)], CREME); ln([(-7, 4.4), (7, 4.4)], c, 2.2)
    elif h == "turbante": po([(-8.4, 2), (-9, 8), (-4, 13), (3, 13.4), (8, 8), (7.4, 4), (0, 5)], c); ln([(-7.4, 5), (5, 11)], OURO, 1.6); bo((3.4, 13), 3, c)


def _objeto(P, A, d, X, ln, po, bo, pc, hc, B, frente, u, lado, F):
    """o que a ação leva na mão, sempre em dourado e liso"""
    a, b = np.asarray(B[0][2]), np.asarray(B[1][2]); tem = A.get
    if tem("viola"): c = pc((4.4, 57.4)); e, n = _dir(112 - tem("inc", 0)), _dir(202 - tem("inc", 0)); z = lambda l, w: c + e * l + n * w; ln([z(6, 0), z(27, 0)], OURO, 2.2); ln([z(26, 0), z(31, 0)], OURO, 4); bo(z(-4, 0), 9.4, F); bo(z(5, 0), 7.6, F); bo(z(-4, 0), 8, OURO); bo(z(5, 0), 6.2, OURO); bo(z(2.4, 0), 2.6, F)
    if tem("sanfona"): l, r = pc((-3 - 4 * (1 + _s(d, .5)), 65)), pc((14 + 4 * (1 + _s(d, .5)), 65)); [ln([(l[0] + (r[0] - l[0]) * k / 6, l[1] + 8), (l[0] + (r[0] - l[0]) * k / 6, l[1] - 8)], OURO, 3.4 if k in (0, 6) else 1.6) for k in range(7)]
    if tem("pandeiro"): c = pc((19, 69)); bo(c, 7.4, OURO); bo(c, 5.2, F)
    if tem("piano"): po([(29, 0), (45, 0), (45, 60), (29, 60)], OURO); po([(14, 36), (30, 36), (30, 41), (14, 41)], OURO)
    if tem("mesa"): ln([(12, 38), (46, 38)], OURO, 3); [ln([(q, 37), (q, 1.4)], OURO, 2.4) for q in (15, 43)]; po([(20, 40), (32, 40), (32, 41.6), (20, 41.6)], CREME)
    if tem("pulpito"): po([(14, 0), (32, 0), (35, 47), (11, 47)], OURO); ln([(27, 47), (22, 66)], OURO, 1.4); bo((21.6, 67), 2.2, OURO)
    if tem("cubo"): po([(31, 0), (63, 0), (63, 62), (31, 62)], OURO); ln([(35, 5), (59, 57)], F, 2)
    if tem("caixa"): c = pc((19, 60)); po([c + q for q in ((-8, -8), (8, -8), (8, 8), (-8, 8))], OURO); ln([c + (0, -8), c + (0, 8)], F, 1.6)
    if tem("livro"): c = pc((19, 70)); po([c + q for q in ((-8, 1), (0, -2.6), (8, 2), (8.6, 10), (.4, 6), (-7.6, 9))], OURO); ln([c + (0, -2.4), c + (.4, 6)], F, 1.4)
    if tem("camera"): c = hc((14, 0)); po([c + q for q in ((-6, -4), (6, -4), (6, 4), (-6, 4))], OURO); po([c + q for q in ((6, -1.6), (11, -4), (11, 4), (6, 1.6))], OURO); [(bo(c + (q, 7.6), 3.8, OURO), bo(c + (q, 7.6), 1.2, F)) for q in (-3.8, 3.8)]
    if tem("foto"): c = hc((12, .4)); po([c + q for q in ((-4, -3.4), (4, -3.4), (4, 3.4), (-4, 3.4))], OURO); bo(c + (3.6, 0), 2.8, OURO); bo(c + (3.6, 0), 1.3, F); f = (d - .6) % 1.6; bo(c + (8, 0), 5 + 60 * f, CREME) if 0 < f < .07 else None
    if tem("rifle"): o = pc((9, 77)); e = _dir(92 - tem("inc", 0)); n = np.array((-e[1], e[0])); ln([o - e * 9 - n * 1.6, o + e * 4], OURO, 3.6); ln([o, o + e * 32], OURO, 1.8)
    if tem("enxada") or tem("vassoura"):
        t = (b - a) / (np.hypot(*(b - a)) + 1e-6)
        if tem("vassoura"): f = a + t * 44; f = a + (f - a) * min(1., (a[1] - 5) / max(1e-3, a[1] - f[1])); ln([a - t * 8, f], OURO, 1.8); po([f + (-2, 2), f + (2, 2), f + (5, -4.6), f + (-5, -4.6)], OURO)
        else: f = b + t * 24; n = np.array((t[1], -t[0])); ln([a - t * 10, f], OURO, 2); po([f - t * 1.6, f + t * 1.6, f + n * 9 - t * .6, f + n * 9 - t * 2.6], OURO)
    frente()
    if tem("mic"): t = hc((9.4, -4)); ln([t, a + (a - t) * .7], OURO, 2.4); bo(t, 2.8, OURO); [P.arco(*X(hc((13, -3))), r * u, -36 if lado > 0 else 144, 36 if lado > 0 else 216, OURO, 1.3 * u, max(0, math.sin(d * 5 - k))) for k, r in enumerate((6, 11, 16))]
    if tem("fone"): ln([hc((1, 2.4)), hc((5, -5.4))], OURO, 3)
    if tem("batuta"): ln([a, a + _dir(150 + _s(d, .9, 24)) * 13], OURO, 1.3)
    if tem("caneta"): ln([a + (-1.4, -3), a + (2.4, 5)], OURO, 1.5)
    if tem("algema"): [P.lin(X([c + (3.2 * math.cos(w), 3.2 * math.sin(w)) for w in np.linspace(0, 6.283, 20)]), OURO, 1.5 * u) for c in (a, b)]
    if tem("taca"): ln([a, a + (0, 6)], OURO, 1.3); po([a + q for q in ((-3, 12), (3, 12), (1.6, 6), (-1.6, 6))], OURO)
    if tem("choro"): [ln([hc((6, -5 - 20 * f)), hc((6, -8 - 20 * f))], OURO, 1.6) for k in range(3) for f in ((d * .8 + k / 3) % 1.,)]
    if tem("suor"): [P.lin(X([hc((-13 - 9 * f, 6 - k * 6)), hc((-19 - 11 * f, 6 - k * 6))]), OURO, 1.4 * u, 1 - f) for k in range(3) for f in ((d * 2.2 + k * .3) % 1.,)]
    if tem("pensa"): [bo(hc(q), r * ent(d, .3 + .2 * k, .2), OURO) for k, (q, r) in enumerate((((10, 10), 1.4), ((14, 15), 2.3), ((22, 24), 8)))]; P.txt(*X(hc((22, 24))), "?", 12 * u, F, ent(d, 1., .2))
    if tem("bola") is not None: v = max(0., tem("bola") - .8); bo((15 + 62 * v, 4.6 + 58 * v - 46 * v * v), 4.4, OURO) if v < 1.1 else None


# ------------------------------------------------------------------ pedido escrito
def separa(s): w = s.split(); return (w[0] if w else ""), (w[1] if len(w) > 1 else "parado")


def confere(itens):
    if not 1 <= len(itens) <= 3: return "de uma a três pessoas"
    for s in itens:
        q, a = separa(s)
        if q not in QUEM: return f'não existe "{q}" (há {", ".join(QUEM)})'
        if a not in ACOES: return f'não existe a ação "{a}" (há {", ".join(ACOES)})'


def grupo(P, itens, d, y=880, alt=700, cx=CX):
    """itens = ["mulher canta", "homem toca"]: até três bonecos lado a lado, entrando um depois do outro"""
    n = len(itens); alt = min(alt, {1: 780, 2: 700, 3: 600}[n]); passo = {1: 0, 2: 440, 3: 300}[n]
    for i, s in enumerate(itens):
        quem, acao = separa(s); t = d - i * .22; px = cx + (i - (n - 1) / 2) * passo - (110 if n == 1 and acao in LARGAS else 0); mov = acao in MOVE; lado = -1 if n > 1 and i == n - 1 and not mov else 1; e = ent(t, 0, .6 if mov else .35)
        if t > 0: P.lin([(px - 130, y + 14), (px - 130 + 260 * ent(t, .1, .4), y + 14)], APAGADO, 6) if n == 1 and acao not in LARGAS else None; boneco(P, px - lado * (1 - e) * (620 if mov else 70), y, alt * (1 if mov else .85 + .15 * mola(t, 0, .5)), t, quem, acao, lado)
