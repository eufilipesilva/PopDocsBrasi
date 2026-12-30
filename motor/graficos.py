"""Infográficos animados do canal (preto, creme, dourado). Um pedido é uma linha de texto que começa com @:

LUGAR   @mapa Mossoró|1927                 aproxima da cidade, o alfinete cai, o estado acende (CIDADES)
        @rota Rio de Janeiro>Nova York|1939    o avião (ou |1939|boat) faz o caminho
TEMPO   @ano 1975|RÓTULO                   os algarismos giram e a régua corre até o ano
        @periodo 1946-1980|34 ANOS         o trecho cresce na régua
        @data 8 março 1998                 as folhinhas viram até o dia (o ano é opcional)
        @relogio 3:30        @duracao 2    ponteiros correndo; fatia de horas
        @dias 36                           calendário com os dias marcados um a um
CONTA   @conta 240000|PÁGINAS|files        número que sobe enquanto os desenhos caem na pilha
        @multidao |RÓTULO                  a multidão enche a tela (sem número: a legenda já diz)
        @gente 9/10    @gente 14 coin      gente (ou outro desenho) contada; os destacados em dourado
        @barras Carmen 201|Ginger 292|MIL US$      @fatia 50|RÓTULO      @altura 1,50
        @sobe RÓTULO         @desce RÓTULO     linha que dispara ou despenca
        @ranking A 90|B 40|C 20            barras deitadas, a maior em dourado      @placar A 3|B 1     dois lados e o resultado
        @pontos 37|DE CADA 100             cem pontos, 37 acesos      @medidor 90|RÓTULO    ponteiro de 0 a 100
        @linha 1955 PRISÃO|1956 VITÓRIA    linha do tempo com vários pontos
        @arvore crown>user+user+user       um que se divide em vários      @ciclo a>b>c    volta que se repete
IDEIA   @icone bomb                        o desenho entra com o movimento dele (MOVE): o disco gira, o avião voa, o martelo bate...
        @icone a+b   a>b   a?b   x:a       soma, leva a, um ou outro, não (riscado)
        @cai bomb+house      @quebra vinyl-record    @chuva money      @palco microphone-stage   (holofote)
        @balanca smiley-nervous|money      dois pesos na balança       @som alto   @som baixo   (onda de som)
GENTE   @pessoa mulher canta|homem toca    bonecos lisos e articulados, de um a três: quem e o que faz (gente.py). Um rótulo entra com "|=TEXTO"
TEXTO   @documento lacre                   folha escrita com: lacre, assinatura, carimbo TEXTO, risca (sem nada escrito que pareça documento de verdade)
        @balao “TAÍ”|user                  fala de alguém              @troca MICHAEL>MARTIN     @grades person
        @bandeira ELIS REGINA              a bandeira do Brasil com o texto na faixa

O estilo é um só: desenho chapado, sem rosto e sem cena, em creme e dourado sobre o preto. Só os bonecos levam um ou dois elementos de outra cor, para dizer quem são.
A regra: a legenda já escreve o que a voz diz; o gráfico mostra a coisa. Rótulo só quando acrescenta algo. O semana.py esconde a legenda quando ela só
repetiria o gráfico e acusa rótulo repetido. sugere("texto da voz") propõe o gráfico de uma frase.
Desenhos: Phosphor Icons (MIT), nomes em fontes/desenhos.json. Mapas: Natural Earth (domínio público).

ver:  python motor/graficos.py saida.jpg "@mapa Mossoró|1927" ...     folha com cada gráfico em 4 momentos
      python motor/graficos.py filme saida.mp4 "@icone gavel" ...     os gráficos em movimento, um depois do outro
      python motor/graficos.py sugere "Em 1927, ele foi preso em Mossoró."      python motor/graficos.py desenhos music    procura desenho pelo nome
"""
import json, math, os, re, sys
import cv2, numpy as np
from PIL import Image
import gente as GE
from palco import *
from palco import _ecos, _mem, _raios, _u
CIDADES = {"São Paulo": (-46.63, -23.55), "Rio de Janeiro": (-43.2, -22.91), "Rio": (-43.2, -22.91), "Niterói": (-43.1, -22.88), "Copacabana": (-43.18, -22.97), "Ipanema": (-43.2, -22.98), "Porto Alegre": (-51.23, -30.03), "Mossoró": (-37.34, -5.19), "Juazeiro do Norte": (-39.32, -7.21), "Serra Talhada": (-38.3, -7.99), "Grota do Angico": (-37.68, -9.66),
           "Diamantina": (-43.6, -18.24), "Itaguaí": (-43.78, -22.87), "Arraial do Tejuco": (-43.6, -18.24), "Serro": (-43.38, -18.6), "Ouro Preto": (-43.5, -20.39), "Belo Horizonte": (-43.94, -19.92), "Brasília": (-47.88, -15.79), "Salvador": (-38.5, -12.97), "Recife": (-34.88, -8.05), "Fortaleza": (-38.54, -3.73), "Natal": (-35.2, -5.79), "Belém": (-48.5, -1.46), "Manaus": (-60.02, -3.1), "Curitiba": (-49.27, -25.43),
           "Santos": (-46.33, -23.96), "Nova York": (-74.0, 40.71), "Washington": (-77.04, 38.9), "Los Angeles": (-118.24, 34.05), "Hollywood": (-118.33, 34.1), "Memphis": (-90.05, 35.15), "Montgomery": (-86.3, 32.37), "Atlanta": (-84.39, 33.75), "Chicago": (-87.63, 41.88), "Lisboa": (-9.14, 38.72), "Portugal": (-8.1, 39.7), "Paris": (2.35, 48.86), "Londres": (-.13, 51.5), "Berlim": (13.4, 52.52), "Buenos Aires": (-58.38, -34.6)}


# ------------------------------------------------------------------ o movimento próprio de cada desenho
def mv_surge(P, n, x, y, t, d, c): e = mola(d); P.des(n, x, y, t, c, ent(d, 0, .18), (1 - ent(d, 0, .5)) * -14, .55 + .45 * e, .55 + .45 * e)
def mv_gira(P, n, x, y, t, d, c): u = ent(d, 0, .8); P.des(n, x - (1 - u) * 620, y, t, c, 1., (u - 1) * 620 / (t / 2) * 57.3 + d * 70 * u, sombra=False)
def mv_voa(P, n, x, y, t, d, c):
    u = ent(d, 0, 1.); a = lambda v: (x - (1 - v) * 760, y + (1 - v) ** 1.6 * 520); T = [a(v) for v in np.linspace(max(0, u - .55), u, 26)]
    for i in range(0, 24, 3): P.lin(T[i:i + 2], c, 7, .5 * i / 24 * (1 - _u(d, .8, .5)))
    P.des(n, *a(u), t, c, 1., -26 * (1 - u) + 3 * math.sin(d * 2.1) * u)
def mv_anda(P, n, x, y, t, d, c):
    u = ent(d, 0, .95); v = 1 - u; px = x - v * 900; P.lin([(x - t * .56, y + t * .46), (x + t * .56, y + t * .46)], APAGADO, 7, ent(d, 0, .3))
    for k, h in enumerate((-.22, 0, .2)): P.lin([(px - t * .5 - 260 * v - k * 22, y + h * t), (px - t * .48 - k * 22, y + h * t)], OURO, 9, min(1, v * 2.2))
    pe = n.startswith("person"); b = abs(math.sin(d * 9)) * t * .03 if pe else abs(math.sin(d * 22)) * t * .006; P.des(n, px, y - b, t, c, 1., -7 * min(1, v * 2) + treme(d, .8, 2.5, 3, 5))
def mv_corre(P, n, x, y, t, d, c): mv_anda(P, n, x, y, t, d * 1.25, c)
def mv_balanca(P, n, x, y, t, d, c):
    a = 26 * math.cos(d * 8.5) * math.exp(-1.25 * d); r = math.radians(a); o = t * .44; e = ent(d, 0, .25); P.des(n, x + math.sin(-r) * o, y - o + math.cos(r) * o - (1 - e) * 120, t, c, e, a)
    if d > .12: _ecos(P, x, y + t * .1, t * .5, d, .12, n=2, cor=MEIO) if d < 1.6 else None
def mv_bate(P, n, x, y, t, d, c):
    u = _u(d, .28, .17) ** 2; a = 58 * (ent(d, 0, .25) - u) - treme(d, .45, 7, 5, 9); o = t * .42; r = math.radians(a); px, py = x - o, y + o; vx, vy = o, -o; P.ret(x - t * .1, y + t * .52, x + t * .62, y + t * .58, OURO, ent(d, 0, .2), 8); P.des(n, px + vx * math.cos(r) - vy * math.sin(r), py + vx * math.sin(r) + vy * math.cos(r), t, c, ent(d, 0, .15), a); _raios(P, x + t * .22, y + t * .4, t * .2, d, .45)
def mv_paira(P, n, x, y, t, d, c):
    e = ent(d, 0, .9); yy = y - (1 - e) * 620 - 40 + 16 * math.sin(d * 2.4) * e; xx = x + 26 * math.sin(d * 1.3)
    if n == "flying-saucer":
        u = ent(d, .8, .5); P.pol([(xx - t * .16, yy + t * .2), (xx + t * .16, yy + t * .2), (xx + t * (.16 + .30 * u), yy + t * (.2 + .62 * u)), (xx - t * (.16 + .30 * u), yy + t * (.2 + .62 * u))], OURO, .30 * u)
    P.des(n, xx, yy, t, c, 1., 7 * math.sin(d * 1.7))
def mv_ecoa(P, n, x, y, t, d, c):
    L = {"megaphone": -20, "megaphone-simple": -20, "speaker-high": 0, "speaker-low": 0, "phone": -45, "phone-call": -45, "ear": 0}; g = 80 if n in L else 360; l = L.get(n, 0); _ecos(P, x + (t * .16 if n in L else 0), y, t * (.40 if n in L else .5), d, .3, l, 1 if n == "speaker-low" else 3, giro=g); e = mola(d); P.des(n, x - (t * .1 if n in L else 0), y, t, c, ent(d, 0, .15), treme(d, .3, 4, 7, 3), .6 + .4 * e, .6 + .4 * e)
def mv_abre(P, n, x, y, t, d, c): e = mola(d, 0, .7, .7); P.des(n, x, y + (1 - ent(d, 0, .5)) * 60, t, c, ent(d, 0, .15), 0, max(.02, .05 + .95 * e), .9 + .1 * e); _raios(P, x, y, t * .5, d, .32, 10) if "open" in n else None
def mv_cai(P, n, x, y, t, d, c): b = quica(d, 0, .85); k = max(0, math.sin(_u(d, .40, .16) * math.pi)) * .12; P.lin([(x - t * .5, y + t * .5), (x + t * .5, y + t * .5)], APAGADO, 7, ent(d, .2, .3)); P.des(n, x, y - (1 - b) * 760 + k * t * .4, t, c, 1., 0, 1 + k, 1 - k)
def mv_queima(P, n, x, y, t, d, c):
    e = ent(d, 0, .5)
    for k, (f, q, cor) in enumerate(((1, 0, BRASA), (.72, .13, OURO), (.42, .26, CREME))): w = 1 + .05 * math.sin(d * 11 + k * 2); h = 1 + .07 * math.sin(d * 13 + k * 1.7); P.des(n, x + 5 * math.sin(d * 7 + k), y + q * t + (1 - e) * t * .4 - (h - 1) * t * f * .4, t * f, cor, e, 2 * math.sin(d * 8 + k), w * (.5 + .5 * e), h * (.3 + .7 * e), sombra=not k)
def mv_escreve(P, n, x, y, t, d, c):
    u = suave(d, .05, 1.); q = P.q; X = x - t * .5 + t * u; x1 = int(min(P.W, max(0, X * P.k + P.ox))); g = q[:, x1:].copy(); P.des(n, x, y, t, c, 1.); q[:, x1:] = g
    if n != "pencil-simple": P.des("pencil-simple", X + t * .17, y - t * .06 + 12 * math.sin(d * 26) * (1 - _u(d, 1., .2)), t * .36, OURO, 1 - _u(d, 1.25, .3), 0, sombra=False)
def mv_vira(P, n, x, y, t, d, c): e = ent(d, 0, .25); u = suave(d, .35, .65); P.des(n, x, y, t, c, e, 180 * u + (1 - e) * -30, .8 + .2 * e, .8 + .2 * e)
def mv_coracao(P, n, x, y, t, d, c): b = sum(math.exp(-((d - q) / .07) ** 2) * f for q, f in ((.5, .13), (.72, .08), (1.5, .11), (1.72, .07))); e = mola(d); P.des(n, x, y, t, c, ent(d, 0, .15), 0, (.6 + .4 * e) * (1 + b), (.6 + .4 * e) * (1 + b))
def mv_mira(P, n, x, y, t, d, c): e = ent(d, 0, .6); P.des(n, x + (1 - e) * 150, y - (1 - e) * 110, t, c, e, (1 - e) * 90, 1 + 1.7 * (1 - e), 1 + 1.7 * (1 - e)); _raios(P, x, y, t * .42, d, .58, 4)
def mv_procura(P, n, x, y, t, d, c): e = ent(d, 0, .35); r = 70 * (1 - _u(d, 1.5, .5) * .6); P.des(n, x + r * math.cos(d * 3.2), y + r * .7 * math.sin(d * 3.2), t, c, e, 8 * math.sin(d * 3.2))
def mv_treme(P, n, x, y, t, d, c): e = mola(d); P.des(n, x + treme(d, .25, 16, 8, 2.2), y, t, c, ent(d, 0, .15), treme(d, .25, 4, 7, 2.2), .6 + .4 * e, .6 + .4 * e)
def mv_ergue(P, n, x, y, t, d, c): e = mola(d, 0, .8, .75); _raios(P, x, y - t * .04, t * .52, d, .38, 14); P.des(n, x, y + (1 - e) * 420, t, c, ent(d, 0, .2))
def mv_flutua(P, n, x, y, t, d, c): e = ent(d, 0, .8); P.des(n, x + 14 * math.sin(d * 1.4), y + (1 - e) * 300 + 12 * math.sin(d * 1.9), t, c, e, 5 * math.sin(d * 1.2))
def mv_bandeja(P, n, x, y, t, d, c): e = ent(d, 0, .55); P.des(n, x + (1 - e) * 700, y, t, c, 1., (1 - e) * 16 + treme(d, .45, 3, 3, 5))
def mv_neva(P, n, x, y, t, d, c):
    for k in range(16): f = (d * (.16 + .02 * (k % 5)) + k * .37) % 1; P.des(n, 90 + (k * 173) % 880 + 24 * math.sin(d + k), -40 + 1000 * f, 60 + (k % 4) * 22, CREME, .34 * math.sin(math.pi * f) * ent(d, 0, .5), d * 30 + k * 40, sombra=False)
    e = mola(d, 0, .8); P.des(n, x, y, t, c, ent(d, 0, .3), (1 - e) * 60 + d * 6, .5 + .5 * e, .5 + .5 * e)


MOVE = {f: L.split() for f, L in dict(
    gira="vinyl-record disc film-reel gear soccer-ball basketball lifebuoy", voa="airplane airplane-tilt airplane-takeoff airplane-in-flight paper-plane-tilt rocket-launch bird", anda="bus car car-profile train truck boat sailboat motorcycle bicycle taxi van tractor horse cow police-car ambulance", corre="person-simple-walk person-simple-run person-simple-bike sneaker-move footprints person-simple-hike",
    balanca="bell bell-ringing medal key lamp-pendant coat-hanger identification-card identification-badge", bate="gavel hammer axe", paira="flying-saucer balloon butterfly drone", ecoa="megaphone megaphone-simple speaker-high speaker-low phone phone-call radio microphone microphone-stage ear broadcast television guitar piano-keys music-notes music-note", abre="book-open envelope-open envelope envelope-simple-open newspaper scroll file-text files map-trifold lock-key-open lock-open door-open book-open-text notebook storefront",
    cai="bomb cross coin coins money barbell package treasure-chest stamp suitcase suitcase-rolling lock-key lock vault barricade diamond", queima="fire flame campfire", escreve="signature pencil-simple pen-nib scribble", vira="hourglass hourglass-medium cards", coracao="heart heartbeat", mira="crosshair target", procura="magnifying-glass detective binoculars", treme="smiley-angry smiley-nervous skull warning heart-break siren alarm mask-sad",
    ergue="trophy crown graduation-cap star medal-military flag flag-banner lightbulb", flutua="moon moon-stars planet globe-hemisphere-west globe-hemisphere-east cloud sun brain", neva="snowflake", bandeja="tooth fork-knife wine brandy champagne beer-bottle").items()}
_mv = {n: globals()["mv_" + f] for f, L in MOVE.items() for n in L}


def _guitarra(P, x, y, t, d, cor):
    """a guitarra elétrica, que a coleção de desenhos não tem: chapada, como os outros"""
    e = mola(d); g = math.radians(-38 + (1 - e) * -14 + 2 * math.sin(d * 2)); k = t / 100 * (.55 + .45 * e); z = lambda Q: [(x + (a * math.cos(g) - b * math.sin(g)) * k, y + (a * math.sin(g) + b * math.cos(g)) * k) for a, b in Q]; v = ent(d, 0, .18)
    P.lin(z([(0, 0), (38, 0)]), cor, 5.6 * k, v); P.pol(z([(36, -4), (50, -6), (52, 1), (38, 4)]), cor, v); P.pol(z(GE.curva_([(-40, 0), (-37, -15), (-24, -18), (-12, -12), (4, -21), (14, -20), (6, -8), (6, 7), (16, 18), (4, 20), (-12, 13), (-24, 19), (-37, 16)])), cor, v); [P.lin(z([(q, -6), (q, 6)]), PRETO, 4 * k, v) for q in (-20, -8)]; P.bola(*z([(-30, 9)])[0], 2.6 * k, PRETO, v)


def _diamante(P, x, y, t, d, cor):
    """a pedra lapidada (o "diamond" da coleção é só um losango)"""
    k = t / 100 * (.5 + .5 * mola(d)); z = lambda Q: [(x + a * k, y + b * k) for a, b in Q]; v = ent(d, 0, .18); P.pol(z([(-26, -32), (26, -32), (44, -9), (0, 38), (-44, -9)]), cor, v); L = lambda *Q: P.lin(z(Q), PRETO, 3.4 * k, v); L((-43, -9), (43, -9)); L((-26, -31), (-15, -9), (0, -31), (15, -9), (26, -31)); L((-15, -9), (0, 36), (15, -9)); _raios(P, x, y, t * .46, d, .3, 12)


def desenha(P, nome, x, y, tam, d, cor=CREME):
    """o desenho com o movimento dele; quem não tem movimento próprio surge no lugar"""
    if d < 0: return
    if nome == "guitarra": return _guitarra(P, x, y, tam, d, cor)
    if nome == "diamond": return _diamante(P, x, y, tam, d, cor)
    if nome == "person": e = mola(d); return P.pessoa(x, y + (1 - e) * 60, tam, cor, ent(d, 0, .2))
    (_mv.get(nome) or mv_surge)(P, nome, x, y, tam, d, cor)


# ------------------------------------------------------------------ lugar
def _formas():
    M = mapa(); f = lambda F, casa: [(q := np.array(p, np.float64), (*q.min(0), *q.max(0)), casa) for p in F if len(p) > 3]
    return [x for a, F in M["paises"].items() for x in f(F, a in ("BRA", "USA"))], [x for a in ("BRA", "USA") for E in M[a] for x in f(E, True)]


def _carta(lon, lat, meia, e, acesos=()):
    """o mapa inteiro da região, desenhado uma vez: centro, meia largura em graus, pontos por grau. acesos = pontos cujo estado (ou país) fica mais claro"""
    k = math.cos(math.radians(lat)); wx, hy = int(meia * k * e), int(meia * k * e * .92); q = np.zeros((2 * hy, 2 * wx, 3), np.uint8) + np.array((17, 14, 10), np.uint8); PA, ES = _mem("formas", _formas); px = lambda a: np.round(np.stack([wx + (a[:, 0] - lon) * k * e, hy - (a[:, 1] - lat) * e], 1) * 8).astype(np.int32)
    perto = lambda c: c[2] > lon - meia and c[0] < lon + meia and c[3] > lat - meia and c[1] < lat + meia; tem = lambda a, c: any(c[0] <= x <= c[2] and c[1] <= y <= c[3] and cv2.pointPolygonTest(a.astype(np.float32), (float(x), float(y)), False) >= 0 for x, y in acesos)
    P1 = [(px(a), casa, a, c) for a, c, casa in PA if perto(c)]; cv2.fillPoly(q, [z for z, *_ in P1], (66, 57, 42), cv2.LINE_AA, 3)
    for z, casa, a, c in P1: cv2.fillPoly(q, [z], (78, 68, 50) if casa else (112, 91, 52) if tem(a, c) else (47, 41, 31), cv2.LINE_AA, 3)
    E1 = [(px(a), tem(a, c)) for a, c, _ in ES if perto(c)]
    for z, on in E1:
        if on: cv2.fillPoly(q, [z], (132, 106, 56), cv2.LINE_AA, 3)
    cv2.polylines(q, [z for z, _ in E1], True, (108, 95, 69), 2, cv2.LINE_AA, 3); cv2.polylines(q, [z for z, *_ in P1], True, (150, 133, 97), 3, cv2.LINE_AA, 3); return q, cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), (wx, hy, k * e, e)


def _vista(P, C, lon0, lat0, lon, lat, larg, k, a=1.):
    """põe a carta no palco com o centro em lon, lat e larg graus de um lado a outro; devolve a conta que acha um ponto na tela. Some nas bordas de cima e de baixo"""
    q, meia, (wx, hy, ex, ey) = C; z = W / (larg * k) / ey; m = z < .62; im = meia if m else q; f = z * P.k * (2 if m else 1); u = .5 if m else 1.; ux, uy = (wx + (lon - lon0) * ex) * u, (hy - (lat - lat0) * ey) * u
    x0, y0, w, h = int(P.ox), int(P.oy), int(W * P.k), int(H * P.k); x1, y1 = min(P.W, x0 + w), min(P.H, y0 + h); r = cv2.warpAffine(im, np.float32([[f, 0, CX * P.k - ux * f], [0, f, (CY + 20) * P.k - uy * f]]), (w, h), flags=cv2.INTER_LINEAR, borderValue=(17, 14, 10))
    fd = _mem(("fd", w, h), lambda: (np.clip(np.arange(h) / (h * .16), 0, 1) * np.clip((h - np.arange(h)) / (h * .18), 0, 1)).astype(np.float32)[:, None, None]) * a; s = P.q[max(0, y0):y1, max(0, x0):x1]; r, g = r[max(0, -y0):y1 - y0, max(0, -x0):x1 - x0], fd[max(0, -y0):y1 - y0]; s[:] = (s * (1 - g) + r * g).astype(np.uint8)
    return lambda x, y: (CX + (x - lon) * k * W / (larg * k), CY + 20 - (y - lat) * W / (larg * k))


def _alfinete(P, x, y, d, t0, tam=190):
    b = quica(d, t0, .6); v = _u(d, t0, .1)
    if v <= 0: return
    for k in range(2):
        f = _u(d, t0 + .32 + k * .22, .9)
        if 0 < f < 1: P.lin([(x + (30 + 150 * f) * math.cos(t), y + (30 + 150 * f) * .42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 50)], OURO, 9 * (1 - f) + 1, 1 - f)
    P.lin([(x - 16, y), (x + 16, y)], PRETO, 16, .5 * b); P.des("map-pin", x, y - tam * .42 - (1 - b) * 420, tam, OURO, v)


def g_mapa(P, d, a):
    L = [x.strip() for x in a[0].split(";")]; pts = [CIDADES[x] for x in L]; lon, lat = np.mean(pts, 0); k = math.cos(math.radians(lat)); vao = max([20.] + [abs(x - lon) * 3.1 for x, _ in pts] + [abs(y - lat) * 3.4 / k for _, y in pts]); C = _mem(("carta", a[0]), lambda: _carta(lon, lat, 46, W / (vao * k), pts))
    u = suave(d, 0, 1.); z = (54 if vao < 40 else vao * 1.4) ** (1 - u) * vao ** u / (1 + .012 * d); p = _vista(P, C, lon, lat, lon + (1 - u) * (-8 if lon < -60 and lat > 0 else -6), lat + (1 - u) * (4 if lat < 0 else 0), z, k, ent(d, 0, .2))
    for i, (n, c) in enumerate(zip(L, pts)): x, y = p(*c); _alfinete(P, x, y, d, .45 + i * .3, 190 if len(L) == 1 else 130); P.faixa(x if len(L) > 1 else CX, y + (72 if len(L) == 1 else 50), n.upper(), 78 if len(L) == 1 else 44, ent(d, .85 + i * .3, .35))
    if len(a) > 1: _odometro(P, CX, 158, a[1], 215, d, .35)


def g_rota(P, d, a):
    ns = [x.strip() for x in a[0].split(">")]; de, ate = [CIDADES[x] for x in ns]; lon, lat = (de[0] + ate[0]) / 2, (de[1] + ate[1]) / 2; k = max(.5, math.cos(math.radians(lat))); vao = max(abs(de[0] - ate[0]) * 1.75, abs(de[1] - ate[1]) * 1.75 / k, 24); C = _mem(("carta", a[0]), lambda: _carta(lon, lat, vao * .85, W / (vao * k), [de, ate])); p = _vista(P, C, lon, lat, lon, lat, vao * (1.12 - .12 * suave(d, 0, 1.6)), k, ent(d, 0, .2))
    A, B = p(*de), p(*ate); c = ((A[0] + B[0]) / 2 + (B[1] - A[1]) * .24, (A[1] + B[1]) / 2 - (B[0] - A[0]) * .24); u = suave(d, .3, 1.35); pt = lambda s: ((1 - s) ** 2 * A[0] + 2 * s * (1 - s) * c[0] + s * s * B[0], (1 - s) ** 2 * A[1] + 2 * s * (1 - s) * c[1] + s * s * B[1]); T = [pt(v) for v in np.linspace(0, 1, 47)]
    for i in range(0, 45, 3): P.lin([T[i], T[i + 1]], MEIO, 5, .55 * ent(d, .1 + i * .008, .3))
    if u > .01: P.lin([pt(v) for v in np.linspace(0, u, 40)], OURO, 11)
    P.bola(*A, 17, PRETO); P.bola(*A, 12, CREME); f = _u(d, 1.6, .8)
    if u >= 1: P.bola(*B, 21, PRETO); P.bola(*B, 15, OURO); P.lin([(B[0] + (20 + 90 * f) * math.cos(t), B[1] + (20 + 90 * f) * math.sin(t)) for t in np.linspace(0, 6.29, 40)], OURO, 7 * (1 - f) + 1, 1 - f) if f < 1 else None
    x, y = pt(u); x2, y2 = pt(min(1, u + .02)); g = math.degrees(math.atan2(y2 - y, x2 - x)) if u < .98 else math.degrees(math.atan2(B[1] - pt(.96)[1], B[0] - pt(.96)[0])); ic = a[2] if len(a) > 2 else "airplane"
    if u < 1 or f < .4: P.des(ic, x, y, 130, CREME, 1 - f / .4 if u >= 1 else 1., g + 90 if ic == "airplane" else 0)
    for q, n, t0, cor in ((A, ns[0], .1, CREME), (B, ns[1], 1.5, OURO)): w = P.larg(n.upper(), 64) / 2; P.txt(min(960 - w, max(40 + w, q[0])), q[1] + (68 if q[1] > CY else -72), n.upper(), 64, cor, ent(d, t0))
    if len(a) > 1 and a[1]: _odometro(P, 215 if A[0] > CX or B[0] > CX else 800, 500, a[1], 150, d, .5)


# ------------------------------------------------------------------ tempo
def _odometro(P, x, y, s, tam, d, t0=0., cor=CREME, dur=.95):
    """algarismos que giram até o número, cada coluna parando um pouco depois da outra"""
    w = max(P.larg(c, tam) for c in "0123456789") * 1.02; X = x - w * (len(s) - 1) / 2; h = tam * 1.16
    if d < t0: return
    if not s.isdigit(): return P.txt(x, y, s, tam, cor, ent(d, t0, .3))
    for i, c in enumerate(s):
        u = ent(d, t0 + i * .07, dur); v = int(c) - (1 - u) * (6 + 4 * i); b = math.floor(v); f = v - b
        def faz(m0=b % 10, m1=(b + 1) % 10, fr=round(f, 2)):
            alt = int(h * P.kt); A, B = (cv2.copyMakeBorder(P._texto(str(z), tam, "titulo"), 0, 0, 0, 0, cv2.BORDER_CONSTANT) for z in (m0, m1)); L = max(A.shape[1], B.shape[1]) + 2; m = np.zeros((3 * alt, L), np.uint8)
            for M, o in ((A, alt), (B, 0)): hh, ww = M.shape; y0 = o + alt // 2 - hh // 2; s0 = max(0, -y0); m[max(0, y0):y0 + hh, (L - ww) // 2:(L - ww) // 2 + ww] = np.maximum(m[max(0, y0):y0 + hh, (L - ww) // 2:(L - ww) // 2 + ww], M[s0:])
            j = int(alt - fr * alt); r = m[j:j + alt].copy(); e = max(2, alt // 9); g = np.clip(np.arange(alt) / e, 0, 1) * np.clip((alt - np.arange(alt)) / e, 0, 1); return (r * (g[:, None] if fr > .01 else 1)).astype(np.uint8)
        P.spr(faz(), X + i * w, y, cor, ent(d, t0 + i * .05, .2))


def _regua(P, x0, x1, a0, a1, y, passo=10):
    X = lambda a: x0 + (a - a0) / (a1 - a0) * (x1 - x0); P.lin([(-20, y), (W + 20, y)], APAGADO, 5); mi = 1 if a1 - a0 < 70 else max(1, passo // 10); n0, n1 = (int(a0 + (x - x0) / (x1 - x0) * (a1 - a0)) for x in (-60, W + 60))
    for a in range(n0 - n0 % mi, n1 + mi, mi): x = X(a); g = a % passo == 0; P.lin([(x, y - (32 if g else 14)), (x, y)], CREME if g else APAGADO, 5 if g else 3); P.txt(x, y + 48, str(a), 42, MEIO) if g else None
    return X


def g_ano(P, d, a):
    ano = int(a[0]); u = suave(d, 0, 1.05); mo = ano - (1 - u) * 26; y = 640; _regua(P, CX - 400, CX + 400, mo - 14, mo + 14, y); w = mola(d, .75, .5); P.pol([(CX - 34, y - 100), (CX + 34, y - 100), (CX, y - 100 + 62 * w)], OURO) if w > 0 else None
    P.lin([(CX, y - 38), (CX, y)], OURO, 9, w); _odometro(P, CX, 370, a[0], 340, d); P.faixa(CX, 830, a[1], 78, ent(d, .85, .35)) if len(a) > 1 else None


def g_periodo(P, d, a):
    i, f = map(int, a[0].split("-")); s = f - i; X = _regua(P, 150, 890, i, f, 560, 10 if s <= 60 else 50 if s <= 300 else 100) if s > 3 else (lambda q: 150 + (q - i) / s * 740)
    if s <= 3:
        P.lin([(-20, 560), (W + 20, 560)], APAGADO, 5)
        for k in range(-2, 12 * s + 3): x = X(i + k / 12); P.lin([(x, 560), (x, 540)], APAGADO, 4)
    u = suave(d, .3, 1.2); x0, x1 = X(i), X(i + s * u); P.ret(x0, 474, x1, 522, OURO, 1, 5); P.lin([(x0, 436), (x0, 560)], OURO, 9); P.lin([(x1, 436), (x1, 560)], OURO, 9, ent(d, .3, .2)); P.bola(x1, 436, 15, CREME, ent(d, .3, .2))
    e = ent(d, 0, .35); P.txt(x0, 382, str(i), 92, CREME, e); P.txt(max(x1, x0 + 10), 382 - (0 if x1 - x0 > 210 else (210 - x1 + x0) * .48), str(f if s <= 3 else int(i + s * u + .001)), 92, OURO, ent(d, .35, .25)); P.faixa(CX, 780, a[1], 120, ent(d, 1.35, .35)) if len(a) > 1 else None


def g_data(P, d, a):
    q = a[0].split(); dia, mes, ano = int(q[0]), q[1].upper(), q[2] if len(q) > 2 else ""; e = mola(d, 0, .6, .7); y0 = 120 + (1 - e) * 260; x0, x1, y1 = CX - 280, CX + 280, y0 + 660; v = ent(d, 0, .2)
    for k in (2, 1): P.ret(x0 + k * 9, y0 + k * 12, x1 + k * 9, y1 + k * 12, mescla(CREME, PRETO, .35 * k), v, 16)
    P.ret(x0, y0, x1, y1, CREME, v, 16); P.ret(x0, y0, x1, y0 + 150, OURO, v, 16); P.ret(x0, y0 + 100, x1, y0 + 152, OURO, v); P.txt(CX, y0 + 80, mes, 98, PRETO, v, larg=500)
    for x in (CX - 160, CX + 160): P.bola(x, y0 + 14, 15, PRETO, v * .8); P.ret(x - 10, y0 - 44, x + 10, y0 + 18, (206, 196, 170), v, 10)
    n = 5; T = .22; dur = .15; cy = y0 + (362 if ano else 408); tam = 370 if ano else 440; j = min(n, max(0, (d - T) / dur)); k = int(j); fr = j - k; val = lambda m: str((dia - n + m - 1) % 31 + 1 if dia - n + m < 1 else dia - n + m); P.txt(CX, cy, val(min(n, k + (1 if fr > 0 else 0))), tam, PRETO, v)
    if ano: P.txt(CX, y0 + 590, ano, 96, (128, 88, 22), v)
    if 0 < fr < 1:                                                                                      # a folha de cima levanta e some
        t = fr ** 1.4; h = (y1 - y0 - 156) * (1 - t); yb = y0 + 156 + h; ab = 60 * math.sin(math.pi * t); P.pol([(x0, y0 + 156), (x1, y0 + 156), (x1 + ab, yb - ab * .4), (x0 - ab, yb - ab * .4)], mescla(CREME, (196, 184, 156), t)); P.txt(CX, y0 + 156 + h * .40, val(k), tam, PRETO, 1 - t, sy=max(.05, 1 - t)) if t < .7 else None
    if len(a) > 1: P.faixa(CX, y1 + 84, a[1], 66, ent(d, 1.05, .35))


def _mostrador(P, y, R, v, e):
    P.bola(CX + 8, y + 16, R + 24, (0, 0, 0), .45 * v); P.bola(CX, y, (R + 24) * e, OURO, v); P.bola(CX, y, R * e, CREME, v)
    for k in range(60): s, c = math.sin(k * math.pi / 30), -math.cos(k * math.pi / 30); r0 = R - (76 if k % 5 == 0 else 44); P.lin([(CX + s * r0 * e, y + c * r0 * e), (CX + s * (R - 26) * e, y + c * (R - 26) * e)], PRETO, 10 if k % 5 == 0 else 3, v)


def _ponteiros(P, y, R, m, v):
    for t, l, g in ((m / 720, .50, 24), (m / 60, .76, 14)): s, c = math.sin(t * 2 * math.pi), -math.cos(t * 2 * math.pi); P.lin([(CX - s * 40, y - c * 40), (CX + s * R * l, y + c * R * l)], PRETO, g, v)
    P.bola(CX, y, 24, OURO, v)


def g_relogio(P, d, a):
    h, m = map(int, a[0].split(":")); rot = len(a) > 1; y, R = (395, 310) if rot else (CY, 370); e = mola(d, 0, .5); v = ent(d, 0, .2); _mostrador(P, y, R, v, .7 + .3 * e); _ponteiros(P, y, R, ((h % 12) * 60 + m) * (1 - (1 - _u(d, .1, 1.25)) ** 3), v); P.faixa(CX, 830, a[1], 88, ent(d, 1., .35)) if rot else None


def g_duracao(P, d, a):
    h = float(a[0].replace(",", ".")); rot = len(a) > 1; y, R = (395, 310) if rot else (CY, 370); e = mola(d, 0, .5); v = ent(d, 0, .2); u = suave(d, .25, 1.2); _mostrador(P, y, R, v, .7 + .3 * e); P.setor(CX, y, R * .66, -90, -90 + 30 * h * u, OURO, .9); _ponteiros(P, y, R, h * 60 * u, v); P.faixa(CX, 830, a[1], 88, ent(d, 1., .35)) if rot else None


def g_dias(P, d, a):
    n = int(a[0]); col = 7; lin = -(-n // col); rot = len(a) > 1; alt = 700 if rot else 800; t = min(118, (alt - 130) / lin); x0 = CX - col * t / 2; y0 = (70 + alt / 2 if rot else CY) - (lin * t + 110) / 2; e = mola(d, 0, .5); P.ret(x0 - 26, y0 - 18 + (1 - e) * 80, x0 + col * t + 26, y0 + lin * t + 132 + (1 - e) * 80, CREME, ent(d, 0, .2), 18); P.ret(x0 - 26, y0 - 18 + (1 - e) * 80, x0 + col * t + 26, y0 + 74 + (1 - e) * 80, OURO, ent(d, 0, .2), 18); u = suave(d, .3, 1.5) * n; [P.bola(CX + x, y0 + 28 + (1 - e) * 80, 14, PRETO, .8 * e) for x in (-200, 200)]
    for k in range(n):
        l, c = divmod(k, col); x, y = x0 + (c + .5) * t, y0 + 106 + (l + .5) * t + (1 - e) * 80; P.ret(x - t * .4, y - t * .4, x + t * .4, y + t * .4, (216, 203, 172), ent(d, .05, .2), 6); v = min(1, max(0, u - k))
        if v > 0: q = t * .24; P.lin([(x - q, y - q), (x - q + 2 * q * v, y - q + 2 * q * v)], (150, 60, 30), 11); P.lin([(x + q, y - q), (x + q - 2 * q * v, y - q + 2 * q * v)], (150, 60, 30), 11)
    if rot: P.faixa(CX, 880, a[1], 74, ent(d, 1.3, .35))


# ------------------------------------------------------------------ quantidades
def g_gente(P, d, a):
    q = a[0].split(); n, tot = (list(map(int, q[0].split("/"))) + [0])[:2]; tot = tot or n; ic = q[1] if len(q) > 1 else "person"; pe = ic == "person"; rot = len(a) > 1; alt = 660 if rot else 850; f = 1.55 if pe else 1.
    col = max(range(1, min(tot, 10) + 1), key=lambda c: min(880 / c, alt / (-(-tot // c)) / f, 300) * (1.12 if tot % c == 0 else 1)); lin = -(-tot // col); t = min(880 / col, alt / lin / f, 300); h = t * f; y0 = (80 + alt / 2 if rot else CY) - (lin - 1) * h / 2; r = min(1, 14 / tot)
    for k in range(tot):
        l, c = divmod(k, col); m = min(col, tot - l * col); x, y = CX + (c - (m - 1) / 2) * t, y0 + l * h; t0 = .05 * k * r; e = mola(d, t0, .5); v = ent(d, .75 + .08 * k * r, .22) if k < n else 0.; j = math.sin(math.pi * _u(d, .75 + .08 * k * r, .3)) if k < n else 0
        if d > t0: P.des(ic, x, y + (1 - e) * 70 - j * h * .10, h * 1.04 if pe else t * .98, mescla(MEIO if n == tot else APAGADO, OURO, v), ent(d, t0, .15), 0, 1. if pe else .5 + .5 * e, .5 + .5 * e, sombra=False)
    if rot: P.faixa(CX, 850, a[1], 80, ent(d, 1., .35))


def g_multidao(P, d, a):
    """gente que enche a tela, menor quanto mais longe, e o número por cima"""
    G = _mem("mult", lambda: sorted([(r, (c + (r % 2) * .5 + np.random.default_rng(r * 99 + c + 5).uniform(-.18, .18))) for r in range(17) for c in range(-1, 26)], key=lambda z: z[0])); n = 0
    for r, c in G:
        f = r / 16; t = 34 + 128 * f ** 1.25; x = CX + (c - 12.5) * t * .62; y = 120 + 760 * f ** 1.12; ordem = abs(x - CX) / 700 + (1 - f) * .55; v = ent(d, ordem * 1.05, .3); n += 1
        if v > 0 and -60 < x < W + 60: P.pessoa(x, y + (1 - v) * 40 + 3 * math.sin(d * 5 + n), t, OURO if (n * 7919) % 101 < 9 else mescla((58, 51, 38), (206, 193, 162), f), v)
    P.faixa(CX, 885, a[1], 78, ent(d, 1.1, .35)) if len(a) > 1 and a[1] else None


def g_barras(P, d, a):
    B = [(m[1], float(m[2].replace(".", "").replace(",", "."))) for x in a[:-1] if (m := re.match(r"(.+) ([\d.,]+)$", x))]; un = a[-1]; mx = max(v for _, v in B); n = len(B); passo = 800 / n; base = 740; P.lin([(90, base + 5), (950, base + 5)], CREME, 7, ent(d, 0, .3))
    for i, (nm, v) in enumerate(B):
        t0 = .15 + i * .5; u = 1 - (1 - _u(d, t0, .85)) ** 3; x = CX + (i - (n - 1) / 2) * passo; l = min(130, passo * .34); hh = 530 * v / mx * u; top = v == mx; c = OURO if top else (178, 163, 129)
        if u <= 0: continue
        P.ret(x - l + 12, base - hh + 14, x + l + 12, base, (0, 0, 0), .4); P.ret(x - l, base - hh, x + l, base, c); P.ret(x - l, base - hh, x - l + 18, base, mescla(c, CREME, .35)); e = ent(d, t0, .3); P.txt(x, base + 60, nm.upper(), 56, CREME, e, larg=passo * .94); P.txt(x, base - hh - 68, f"{v * u:,.0f}".replace(",", "."), 124, OURO if top else CREME, e)
    P.txt(CX, base + 136, un, 46, MEIO, ent(d, .3))


def g_conta(P, d, a):
    alvo = float(a[0].replace(".", "").replace(",", ".")); u = 1 - (1 - _u(d, .05, 1.35)) ** 3; s = f"{int(round(alvo * u)):,}".replace(",", "."); ic = len(a) > 2 and a[2]; rot = len(a) > 1 and a[1]; y = (650 if rot else 740) if ic else (400 if rot else CY); w = P.larg(f"{int(alvo):,}".replace(",", "."), 280); tam = 280 * min(1, 880 / w)
    if ic:
        n = 9; t = 230
        for k in range(n):
            t0 = .06 + k * .11; b = quica(d, t0, .55); l, c = (0, k) if k < 4 else (1, k - 4) if k < 7 else (2, k - 7); m = (4, 3, 2)[l]; x = CX + (c - (m - 1) / 2) * 205 + 8 * math.sin(k * 5); yy = (y - 250) - l * 118
            if d > t0: P.des(ic, x, yy - (1 - b) * (700 - l * 60), t, OURO if k == n - 1 else mescla((120, 108, 82), CREME, .35 + .65 * k / n), 1., 9 * math.sin(k * 2.7) + (1 - b) * 60)
    P.txt(CX, y, s, tam, CREME, ent(d, 0, .2)); P.faixa(CX, y + 195, a[1], 86, ent(d, .7, .35)) if rot else None


def g_fatia(P, d, a):
    pc = float(a[0].replace(",", ".")); rot = len(a) > 1; y = 390 if rot else CY; R = 300 if rot else 360; e = mola(d, 0, .5); v = ent(d, 0, .2); u = 1 - (1 - _u(d, .25, 1.1)) ** 3; P.bola(CX + 8, y + 16, R * e, (0, 0, 0), .4 * v); P.bola(CX, y, R * e, (140, 126, 97), v); g = -90 + 360 * pc / 100 * u; m = math.radians(-90 + 180 * pc / 100 * u); o = 16 * suave(d, 1.2, .4); P.setor(CX + o * math.cos(m), y + o * math.sin(m), R + 16, -90, g, OURO, 1.)
    P.bola(CX, y, R * .56, PRETO, v); P.txt(CX, y, f"{pc * u:.0f}%", R * .42, CREME, v); P.faixa(CX, 830, a[1], 76, ent(d, .9, .35)) if rot else None


def g_altura(P, d, a):
    m = float(a[0].replace(",", ".")); base = 860; e = 395.; P.lin([(210, base), (900, base)], CREME, 8); u = suave(d, .25, 1.); v = ent(d, 0, .2); X = 700; P.ret(X - 6, base - 2.02 * e, X + 74, base, (214, 200, 166), v, 4)
    for k in range(0, 21): P.lin([(X - 6, base - k * e / 10), (X + (46 if k % 5 == 0 else 24), base - k * e / 10)], PRETO, 5 if k % 5 == 0 else 3, v)
    for k in (1, 2): P.txt(X + 130, base - k * e + (18 if k == 2 else 0), f"{k} m", 50, MEIO, v)
    h = m * e; g = mola(d, 0, .55); t = h / .915 * g; P.pessoa(400, base - .46 * t, t, CREME, v); y = base - h * u; P.lin([(220, y), (X + 74, y)], OURO, 11); w = ent(d, .85, .35); P.pol([(X + 74, y - 46), (X + 74 + 220 * w, y - 46), (X + 74 + 220 * w, y + 46), (X + 74, y + 46)], OURO, 1 if w > 0 else 0); P.txt(X + 184, y, a[0], 82, PRETO, max(0, (w - .5) * 2))


def _linha(P, d, a, sobe):
    Y = [.06, .10, .08, .17, .15, .27, .32, .30, .48, .66, 1.] if sobe else [.94, .97, .90, .92, .80, .83, .62, .55, .40, .18, .02]; rot = a and a[0]; y0, y1 = 760 if rot else 830, 150; X = np.linspace(130, 890, len(Y)); Q = [(x, y0 - (y0 - y1) * v) for x, v in zip(X, Y)]; u = suave(d, .1, 1.35) * (len(Q) - 1); n = int(u); f = u - n; L = Q[:n + 1] + ([(Q[n][0] + (Q[n + 1][0] - Q[n][0]) * f, Q[n][1] + (Q[n + 1][1] - Q[n][1]) * f)] if n + 1 < len(Q) else [])
    for k in range(5): y = y0 - (y0 - y1) * k / 4; P.lin([(110, y), (110 + 810 * ent(d, .05 * k, .4), y)], APAGADO, 3, .8)
    P.lin([(110, y1 - 30), (110, y0), (930, y0)], CREME, 7, ent(d, 0, .3))
    if len(L) > 1:
        P.pol([(L[0][0], y0), *L, (L[-1][0], y0)], OURO, .20); P.lin(L, OURO, 17); (x0, a0), (x1, a1) = L[-2], L[-1]; t = math.atan2(a1 - a0, x1 - x0); s = 46; P.pol([(x1 + s * math.cos(t + g), a1 + s * math.sin(t + g)) for g in (0, 2.4, -2.4)], OURO)
    P.faixa(CX, 885, a[0], 78, ent(d, 1.1, .35)) if rot else None


def g_sobe(P, d, a): _linha(P, d, a, True)
def g_desce(P, d, a): _linha(P, d, a, False)


# ------------------------------------------------------------------ ideias
def _risco(P, x, y, r, d, t0):
    u = ent(d, t0, .3)
    if u > 0: L = [(x - r, y + r), (x - r + 2 * r * u, y + r - 2 * r * u)]; P.lin(L, PRETO, 60); P.lin(L, OURO, 32)


def g_icone(P, d, a):
    s = a[0]; op = next((o for o in "+>?" if o in s), None); L = [x.strip() for x in s.split(op)] if op else [s.strip()]; n = len(L); rot = len(a) > 1 and a[1]; cy = 400 if rot else CY; tam = {1: 600 if not rot else 560, 2: 360, 3: 270}[n]; passo = {1: 0, 2: 470, 3: 325}[n]
    for i, x in enumerate(L):
        nao = x.startswith("x:"); x = x[2:] if nao else x; t0 = i * (.5 if n == 2 else .4); px = CX + (i - (n - 1) / 2) * passo; cor = OURO if n > 1 and i == n - 1 and op != "?" and not nao else CREME; w = _u(d, t0 + .5, .3) if nao else 0
        desenha(P, x, px + (treme(d, t0 + .5, 9, 8, 7) if nao else 0), cy, tam, d - t0, mescla(cor, MEIO, w * .8))
        if nao: _risco(P, px, cy, tam * .43, d, t0 + .45)
        if op and i:
            e = mola(d, t0 - .15, .4); mx = px - passo / 2
            if d <= t0 - .15: continue
            if op == "?": P.bola(mx, cy, 58 * e, OURO); P.txt(mx, cy, "OU", 58, PRETO, min(1, e))
            elif op == ">": P.lin([(mx - 40, cy), (mx + 34 * e, cy)], OURO, 13); P.pol([(mx + 46 * e, cy), (mx + 6, cy - 34 * e), (mx + 6, cy + 34 * e)], OURO)
            else: P.lin([(mx - 28 * e, cy), (mx + 28 * e, cy)], MEIO, 13); P.lin([(mx, cy - 28 * e), (mx, cy + 28 * e)], MEIO, 13)
    if rot: P.faixa(CX, 830, a[1], 100, ent(d, .5 + (n - 1) * .4, .35))


def g_cai(P, d, a):
    """o primeiro desenho cai em cima do segundo, que treme com a batida"""
    A, B = [x.strip() for x in a[0].split("+")]; q = .62; u = _u(d, .1, q - .1) ** 2.1; k = d - q; s = max(0., math.exp(-k * 9)) * .16 if k > 0 else 0; e = ent(d, 0, .2); P.lin([(120, 868), (920, 868)], APAGADO, 8, e)
    P.des(B, CX + treme(d, q, 22, 9, 5), 640 + s * 160, 520, CREME, e, treme(d, q, 3, 8, 5), 1 + s, 1 - s); P.des(A, CX + 26, -260 + 520 * u - (abs(math.sin(k * 8)) * 46 * math.exp(-k * 5) if k > 0 else 0), 350, OURO, 1., -20 + 20 * u + treme(d, q, 12, 4, 4)); _raios(P, CX, 420, 210, d, q, 16, CREME)
    if len(a) > 1: P.faixa(CX, 890, a[1], 66, ent(d, .9, .35))


def g_quebra(P, d, a):
    """o desenho racha ao meio e as metades caem para os lados"""
    n = a[0]; t = 620; T = .75; m = P._glifo(n, t); h, w = m.shape; Z = _mem(("racha", w, h), lambda: (lambda x: np.arange(w)[None] < x[:, None])((w / 2 + np.interp(np.arange(h), np.linspace(0, h, 9), np.array([0, .07, -.05, .06, -.07, .05, -.06, .07, 0]) * w)))); u = max(0., d - T)
    if u <= 0: e = mola(d); P.des(n, CX + (treme(d, .4, 10, 12, 1) if d > .4 else 0), CY, t, CREME, ent(d, 0, .15), 0, .6 + .4 * e, .6 + .4 * e); return
    for s, M in ((-1, m * Z), (1, m * ~Z)): f = min(1.4, u); P.spr(M.astype(np.uint8), CX + s * (24 + 150 * ent(u, 0, .9)), CY + 34 * ent(u, 0, .9), mescla(CREME, MEIO, u), 1., s * 15 * ent(u, 0, .9))
    _raios(P, CX, CY, 230, d, T, 14)


def g_chuva(P, d, a):
    for k in range(26): f = d * (.42 + .05 * (k % 6)) - (k * .117) % 1.1; y = -120 + f * 1300; P.des(a[0], 90 + (k * 211) % 880, min(y, 1100), 110 + (k % 4) * 34, OURO if k % 3 == 0 else mescla(MEIO, CREME, (k % 5) / 4), 1., 40 * math.sin(k * 3 + d * 2.2), sombra=False) if y > -100 else None
    if len(a) > 1: P.faixa(CX, CY, a[1], 110, ent(d, .5, .35))


def g_palco(P, d, a):
    """holofotes acendem sobre o desenho"""
    nao = a[0].startswith("x:"); n = a[0][2:] if nao else a[0]
    for i, (x, g) in enumerate(((130, 1), (910, -1))):
        v = ent(d, .12 + i * .22, .18) * (.75 if d > .5 + i * .2 or int(d * 24) % 3 else .3); s = 34 * math.sin(d * 1.3 + i * 2); X = CX + s; P.pol([(x - 26, -20), (x + 26, -20), (X + 330, 850), (X - 330, 850)], (232, 214, 160), .15 * v); P.pol([(x - 14, -20), (x + 14, -20), (X + 210, 850), (X - 210, 850)], (246, 234, 196), .13 * v)
    P.pol([(CX + 380 * math.cos(t), 850 + 62 * math.sin(t)) for t in np.linspace(0, 6.29, 50)], (190, 166, 104), .42 * ent(d, .3, .4)); desenha(P, n, CX, 540, 560, d - .3, CREME); _risco(P, CX, 540, 240, d, 1.) if nao else None
    if len(a) > 1: P.faixa(CX, 905, a[1], 76, ent(d, .9, .35))


def g_balanca(P, d, a):
    """dois pesos: a balança oscila e não se decide (o público é quem decide)"""
    e = ent(d, 0, .35); g = 13 * math.sin(d * 2.3 + .4) * math.exp(-.35 * d) + 2.2 * math.sin(d * 1.5); r = math.radians(g); y = 250; P.lin([(CX, y), (CX, 850)], CREME, 20, e); P.ret(CX - 170, 836, CX + 170, 872, CREME, e, 10); L = 330
    A, B = (CX - L * math.cos(r), y - L * math.sin(r)), (CX + L * math.cos(r), y + L * math.sin(r)); P.lin([A, B], OURO, 20, e); P.bola(CX, y, 32, OURO, e)
    for i, ((x, yy), n) in enumerate(zip((A, B), a[:2])):
        q = yy + 330; P.lin([(x, yy), (x - 130, q)], MEIO, 5, e); P.lin([(x, yy), (x + 130, q)], MEIO, 5, e); P.pol([(x + 150 * math.cos(t), q + 58 * math.sin(t)) for t in np.linspace(0, math.pi, 24)], CREME, e); w = quica(d, .25 + i * .3, .6)
        if d > .25 + i * .3: P.des(n, x, q - 104 - (1 - w) * 500, 215, OURO if i else CREME)


def g_som(P, d, a):
    """a onda da voz: alta ou baixinha"""
    alto = a[0] != "baixo"; n = 27
    for k in range(n):
        x = CX + (k - (n - 1) / 2) * 33; f = math.exp(-((k - (n - 1) / 2) / (n * .34)) ** 2); z = abs(math.sin(d * (7.5 if alto else 3.2) + k * .9) * .6 + math.sin(d * (11 if alto else 4.4) - k * 1.7) * .4); h = (40 + 640 * z if alto else 16 + 74 * z) * f * ent(d, abs(k - n / 2) * .02, .4); P.lin([(x, CY - h / 2), (x, CY + h / 2)], OURO if abs(k - n // 2) < 4 else CREME, 19)
    if len(a) > 1: P.faixa(CX, 880, a[1], 78, ent(d, .7, .35))


# ------------------------------------------------------------------ papel, nomes, falas
def g_documento(P, d, a):
    """uma folha escrita (só riscos no lugar das palavras) e o que acontece com ela"""
    q, _, tx = a[0].partition(" "); e = ent(d, 0, .55); x0, x1, y0, y1 = CX - 300, CX + 300, 60 + (1 - e) * 900, 880 + (1 - e) * 900; g = -2.5 * e; P.ret(x0 + 16, y0 + 22, x1 + 16, y1 + 22, (0, 0, 0), .45, 6, g); P.ret(x0, y0, x1, y1, (228, 214, 180), 1., 6, g); c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); my = (y0 + y1) / 2; R = lambda x, y: (CX + (x - CX) * c - (y - my) * s, my + (x - CX) * s + (y - my) * c)
    P.lin([R(CX - 130, y0 + 90), R(CX + 130, y0 + 90)], (92, 74, 44), 24); T = [.94, .86, .97, .62, .92, .95, .80, .90, .50]
    for k, t in enumerate(T): y = y0 + 170 + k * 52; u = ent(d, .30 + k * .055, .3); P.lin([R(x0 + 60, y), R(x0 + 60 + 480 * t * u, y)], (150, 130, 92), 11) if u > 0 else None
    if q == "risca":
        for k in (1, 2, 4, 5): u = ent(d, .95 + k * .08, .25); y = y0 + 170 + k * 52; P.lin([R(x0 + 52, y), R(x0 + 52 + 496 * u, y)], PRETO, 38) if u > 0 else None
    elif q == "grifo":
        u = suave(d, .9, .5); y = y0 + 170 + 4 * 52; P.pol([R(x0 + 46, y - 28), R(x0 + 46 + 508 * u, y - 28), R(x0 + 46 + 508 * u, y + 28), R(x0 + 46, y + 28)], OURO, .62)
    elif q == "assinatura": y = y1 - 120; P.lin([R(CX - 60, y + 40), R(x1 - 60, y + 40)], (92, 74, 44), 5); u = suave(d, .85, .8); L = [R(CX - 40 + 270 * v, y + 14 - 44 * math.sin(v * 19) * (1 - v * .6) - 22 * math.sin(v * 6)) for v in np.linspace(0, max(.02, u), 80)]; P.lin(L, (38, 42, 74), 9); P.des("pen-nib", L[-1][0] + 62, L[-1][1] - 62, 150, OURO, 1 - _u(d, 1.9, .3), 90)
    elif q == "lacre":
        x, y = R(CX, y1 - 130); P.lin([R(x0, y1 - 130), R(x1, y1 - 130)], (156, 40, 32), 9, ent(d, .7, .25)); b = _u(d, .85, .14) ** 2; z = 2.4 - 1.4 * b
        if b > 0: P.pol([(x + z * (84 + 7 * math.sin(7 * t)) * math.cos(t), y + z * (84 + 7 * math.sin(7 * t)) * math.sin(t)) for t in np.linspace(0, 6.283, 60)], (150, 34, 28), min(1, b * 2)); P.arco(x, y, 56 * z, 0, 360, (196, 78, 62), 7, b); P.des("star-four", x, y, 74 * z, (196, 78, 62), b, sombra=False); _raios(P, x, y, 100, d, .99, 12)
    elif q == "carimbo":
        b = _u(d, .85, .14) ** 2; z = 2.2 - 1.2 * b; m = P._texto(tx, 150, "titulo"); f = min(1, 500 * P.kt / m.shape[1])
        if b > 0: P.spr(m, CX, my + 70, (156, 44, 30), b, -12, f * z, f * z); w = (m.shape[1] / P.kt * f / 2 + 30) * z; h = 96 * f * z + 12; t = math.radians(-12); P.lin([(CX + x * math.cos(t) - y * math.sin(t), my + 70 + x * math.sin(t) + y * math.cos(t)) for x, y in ((-w, -h), (w, -h), (w, h), (-w, h), (-w, -h))], (156, 44, 30), 13, b)
    if len(a) > 1: P.faixa(CX, 900, a[1], 70, ent(d, 1.1, .35))


def g_balao(P, d, a):
    """a fala de alguém num balão: as palavras aparecem por linha"""
    T = a[0].upper().split(); ic = len(a) > 1 and a[1]; tam = 150
    def quebra(t):
        L = [[]]
        for w in T: L.append([w]) if L[-1] and P.larg(" ".join(L[-1] + [w]), t) > 690 else L[-1].append(w)
        return [" ".join(l) for l in L]
    while (len(L := quebra(tam)) * tam * 1.3 > 430 or max(P.larg(l, tam) for l in L) > 700) and tam > 40: tam -= 4
    hh = len(L) * tam * 1.3; w = max(P.larg(l, tam) for l in L) / 2 + 62; e = mola(d, .1 if ic else 0, .5); y1 = 640 if ic else 760; y0 = y1 - hh - 76
    if d > .1:
        z = .35 + .65 * e; my = y1; B = lambda x, y: (CX + (x - CX) * z, my + (y - my) * z); r = 44; X0, Y0 = B(CX - w, y0); X1, Y1 = B(CX + w, y1); P.ret(X0 + 12, Y0 + 16, X1 + 12, Y1 + 16, (0, 0, 0), .4, r); P.ret(X0, Y0, X1, Y1, CREME, 1, r); P.pol([B(CX - 90, y1 - 8), B(CX - 6, y1 - 8), B(CX - 110, y1 + 82)], CREME)
        for k, l in enumerate(L): v = ent(d, .28 + k * .14, .25); P.txt(CX, y0 + 38 + (k + .5) * tam * 1.3 + (1 - v) * 20, l, tam, PRETO, v)
    if ic: desenha(P, ic, CX - 150, 830, 230, d, OURO)


def g_troca(P, d, a):
    A, B = a[0].split(">"); u = ent(d, .6, .3); v = mola(d, .95, .5, .7); e = ent(d, 0, .3); w = min(880, P.larg(A, 230)); P.txt(CX, 320 + (1 - e) * 40, A, 230, mescla(CREME, APAGADO, u), e, larg=880); P.lin([(CX - w / 2 - 24, 334), (CX - w / 2 - 24 + (w + 48) * u, 312)], OURO, 24) if u > 0 else None
    if d > .95: P.faixa(CX, 640 + (1 - v) * 90, B, 220, min(1, ent(d, .95, .3)), 920)


def g_grades(P, d, a):
    desenha(P, a[0], CX, 480, 640, d); u = quica(d, .3, .6); y = -900 * (1 - u); k = treme(d, .62, 6, 11, 7)
    for q in range(6): x = CX - 300 + q * 120 + k; P.ret(x - 15, 100 + y, x + 15, 860 + y, OURO, 1, 7); P.ret(x - 9, 110 + y, x - 3, 850 + y, mescla(OURO, CREME, .5))
    for z in (100, 826): P.ret(CX - 344 + k, z + y, CX + 344 + k, z + 42 + y, OURO, 1, 6)


def g_bandeira(P, d, a):
    """a bandeira do Brasil tremulando de leve; o texto vai na faixa branca do meio"""
    e = ent(d, 0, .35); q = np.zeros((640, 920, 3), np.uint8); B = Palco(q); y, cx = 320, 460; B.ret(0, 0, 920, 640, (120, 108, 80)); B.pol([(60, y), (cx, 44), (860, y), (cx, 596)], OURO); B.bola(cx, y, 178, PRETO)
    for x, z, r in ((-90, 60, 7), (-40, 105, 5), (20, 70, 8), (70, 115, 6), (105, 62, 5), (0, 142, 6), (-118, 20, 5), (40, -105, 6)): B.bola(cx + x, y + z, r, CREME)
    v = ent(d, .4, .45); m = np.zeros((640, 920), np.uint8); cv2.circle(m, (cx, y), 178, 255, -1, cv2.LINE_AA); f = q.copy(); F = Palco(f); c, s = math.cos(math.radians(-7)), math.sin(math.radians(-7)); w = 200 * v; F.pol([(cx + x * c - z * s, y + x * s + z * c) for x, z in ((-w, -36), (w, -36), (w, 36), (-w, 36))], CREME)
    F.txt(cx, y, a[0], 58, PRETO, ent(d, .75, .3), larg=320, rot=-7); al = m[..., None] / 255; q = (q * (1 - al) + f * al).astype(np.uint8); X, Y = np.meshgrid(np.arange(920, dtype=np.float32), np.arange(640, dtype=np.float32)); o = 11 * np.sin(X / 118 - d * 3.4) * (.25 + .75 * X / 920); q = cv2.remap(q, X, Y + o, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); mk = cv2.remap(np.full((640, 920), 255, np.uint8), X, Y + o, cv2.INTER_LINEAR); lz = (1 + .11 * np.cos(X / 118 - d * 3.4))[..., None]; q = np.clip(q * lz, 0, 255)
    k = P.k; x0, y0 = int((CX - 460) * k + P.ox), int((CY - 320 + (1 - e) * 50) * k + P.oy); q, mk = (cv2.resize(z.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for z in (q, mk)); h, w = mk.shape; xa, ya = max(0, x0), max(0, y0); r = P.q[ya:y0 + h, xa:x0 + w]; u = mk[ya - y0:ya - y0 + r.shape[0], xa - x0:xa - x0 + r.shape[1], None] / 255 * e; r[:] = (r * (1 - u) + q[ya - y0:ya - y0 + r.shape[0], xa - x0:xa - x0 + r.shape[1]] * u).astype(np.uint8)


def _numero(s): return float(s.replace(".", "").replace(",", "."))
def _pares(L): return [(m[1], m[2]) for x in L if (m := re.match(r"(.+) ([\d.,]+)$", x))]


def g_linha(P, d, a):
    """linha do tempo de cima para baixo: um ponto por data, com poucas palavras"""
    L = [x.partition(" ") for x in a]; n = len(L); y0, y1 = 130, 840; u = suave(d, .1, .35 + .35 * n); P.lin([(300, y0), (300, y1)], APAGADO, 10, ent(d, 0, .2)); P.lin([(300, y0), (300, y0 + (y1 - y0) * u)], OURO, 14) if u > 0 else None
    for i, (ano, _, r) in enumerate(L):
        f = i / max(1, n - 1); t0 = .1 + (.35 + .35 * n) * (f * .86 + .04); y = y0 + (y1 - y0) * f; e = mola(d, t0, .45); v = ent(d, t0, .25)
        if v > 0: P.bola(300, y, 40 * e, PRETO); P.bola(300, y, 28 * e, OURO if i == n - 1 else CREME); P.txt(230 - 30 * (1 - v), y, ano, 84, OURO if i == n - 1 else CREME, v, "r"); P.txt(380 + 40 * (1 - v), y, r.upper(), 68, CREME, v, "l", larg=560)


def g_ranking(P, d, a):
    """barras deitadas, da maior para a menor"""
    B = sorted(_pares(a), key=lambda x: -_numero(x[1])); n = len(B); mx = _numero(B[0][1]); h = min(190, 800 / n)
    for i, (nm, v) in enumerate(B):
        t0 = .1 + .22 * (n - 1 - i); u = ent(d, t0, .7); y = CY + (i - (n - 1) / 2) * h; e = ent(d, t0, .25); w = 640 * _numero(v) / mx * u
        if e > 0: P.txt(90, y - h * .24, nm.upper(), h * .30, CREME, e, "l", larg=760); P.ret(90, y - h * .02, 90 + w, y + h * .30, OURO if i == 0 else MEIO, e, 6); P.txt(112 + w, y + h * .14, f"{_numero(v) * u:,.0f}".replace(",", "."), h * .36, OURO if i == 0 else CREME, e, "l")


def g_placar(P, d, a):
    """dois lados e o resultado: @placar SÓ ELA 1|OS OUTROS 0"""
    for i, (nm, v) in enumerate(_pares(a)[:2]): u = quica(d, .1 + .4 * i, .6); x = CX + (-225, 225)[i]; c = OURO if _numero(v) == max(_numero(q[1]) for q in _pares(a)[:2]) else CREME; e = ent(d, .1 + .4 * i, .2); P.ret(x - 195, 180, x + 195, 660, (44, 37, 26), e, 26); P.txt(x, 420 - (1 - u) * 260, v, 330, c, e, larg=350); P.txt(x, 735, nm.upper(), 66, CREME, e, larg=400)
    P.txt(CX, 420, "×", 90, MEIO, ent(d, .9, .3))


def g_medidor(P, d, a):
    """ponteiro de 0 a 100: @medidor 90|RÓTULO"""
    v = min(100., _numero(a[0])); R = 380; y = 640; e = ent(d, 0, .3); u = mola(d, .25, 1.1, .8); g = 180 + 180 * v / 100 * u; n = 24
    for k in range(n): z = 180 + 180 * (k + .5) / n; t = math.radians(z); P.lin([(CX + R * .80 * math.cos(t), y + R * .80 * math.sin(t)), (CX + R * math.cos(t), y + R * math.sin(t))], OURO if z <= g else APAGADO, 26, e * ent(d, .015 * k, .2))
    t = math.radians(g); o = (-math.sin(t) * 17, math.cos(t) * 17); P.pol([(CX + o[0], y + o[1]), (CX + R * .72 * math.cos(t), y + R * .72 * math.sin(t)), (CX - o[0], y - o[1])], CREME, e); P.bola(CX, y, 34, CREME, e); P.bola(CX, y, 13, PRETO, e); P.faixa(CX, 800, a[1], 90, ent(d, .8, .35)) if len(a) > 1 else None


def g_pontos(P, d, a):
    """cem pontos; os que contam ficam dourados: @pontos 37|DE CADA 100"""
    v = int(round(_numero(a[0]))); rot = len(a) > 1; p = 70 if rot else 80; y0 = (400 if rot else CY) - 4.5 * p
    for k in range(100): l, c = divmod(k, 10); f = ent(d, .004 * k, .2); w = ent(d, .55 + .8 * k / max(1, v), .15) if k < v else 0; P.bola(CX + (c - 4.5) * p, y0 + l * p, p * .36 * f * (1 + .18 * math.sin(math.pi * w)), mescla(APAGADO, OURO, w))
    P.faixa(CX, 850, a[1], 84, ent(d, 1., .35)) if rot else None


def g_arvore(P, d, a):
    """um que se divide em vários: @arvore crown>user+user+user"""
    A, B = a[0].split(">"); B = B.split("+"); n = len(B); passo = min(300, 840 / n); t = min(270, passo * .92); u = ent(d, .35, .3); w = ent(d, .55, .35); X = [CX + (i - (n - 1) / 2) * passo for i in range(n)]; P.lin([(CX, 380), (CX, 380 + 90 * u)], OURO, 11) if u > 0 else None; P.lin([(CX + (X[0] - CX) * w, 470), (CX + (X[-1] - CX) * w, 470)], OURO, 11) if w > 0 and n > 1 else None
    for i, x in enumerate(X): v = ent(d, .8, .2); P.lin([(x, 470), (x, 470 + 70 * v)], OURO, 11) if v > 0 else None; desenha(P, B[i].strip(), x, 560 + t / 2, t, d - .95 - .12 * i)
    desenha(P, A.strip(), CX, 210, 320, d, OURO)


def g_ciclo(P, d, a):
    """uma volta que se repete: @ciclo book>money>factory"""
    L = a[0].split(">"); n = len(L); R = 285; g0 = -90; q = suave(d, .2, 1.1) * 360; m = 38 if n < 5 else 30
    for i in range(n):
        b = 360 * i / n; f = min(360 / n - 2 * m, max(0, q - b - m)); s = g0 + b + m
        if f > 0: P.arco(CX, CY, R, s, s + f, OURO, 13); t = math.radians(s + f); x, y = CX + R * math.cos(t), CY + R * math.sin(t); P.pol([(x - 40 * math.sin(t), y + 40 * math.cos(t)), (x + 34 * math.cos(t), y + 34 * math.sin(t)), (x - 34 * math.cos(t), y - 34 * math.sin(t))], OURO)
        t = math.radians(g0 + b); desenha(P, L[i].strip(), CX + R * math.cos(t), CY + R * math.sin(t), 235 if n < 5 else 180, d - .1 - 1.1 * i / n)


def _rotulado(a): return ([x for x in a if not x.startswith("=")], next((x[1:].strip() for x in a if x.startswith("=")), ""))


def g_pessoa(P, d, a): a, r = _rotulado(a); GE.grupo(P, a, d, 780 if r else 900, 680 if r else 780); P.faixa(CX, 880, r, 74, ent(d, .7, .35)) if r else None


def g_passa(P, d, a): desenha(P, a[0], CX, CY, 600, d); P.faixa(CX, 850, a[1], 84, ent(d, .7, .35)) if len(a) > 1 else None


# ------------------------------------------------------------------ para quem usa
TIPOS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("g_")}
ASSENTA = 2.3                                                                                            # em quanto tempo qualquer gráfico já disse tudo


def parte(s): tipo, _, r = s.lstrip("@").partition(" "); return tipo, [x.strip() for x in r.split("|")]


class Grafico:
    """pinta(q, d): desenha o gráfico no quadro q, no segundo d. dur = quanto o plano dura: em plano curto o gráfico anda mais depressa, para dar tempo de ler"""
    def __init__(s, pedido, dur=4.): s.t, s.a = parte(pedido); s.f = 1. if s.t in ("pessoa",) else min(2., max(1., ASSENTA / max(.6, dur * .78)))
    def pinta(s, q, d, ox=0., oy=0., k=1.): TIPOS[s.t](Palco(q, ox, oy, k), max(0., d) * s.f, s.a); return q


def confere(s):
    """None, ou o que está errado no pedido (tipo, cidade ou desenho que não existe; coisa para fora da tela)"""
    t, a = parte(s)
    if t not in TIPOS: return f'não existe o gráfico "{t}" (há {", ".join(sorted(TIPOS))})'
    if t in ("pessoa",):
        if (e := GE.confere(_rotulado(a)[0])): return e
    try:
        for d in (.05, .5, 2.6): q = np.zeros((H + 200, W + 400, 3), np.uint8); TIPOS[t](Palco(q, 200, 100), d, a)
    except KeyError as e: return f"não conheço {e} (cidade em graficos.CIDADES ou desenho em fontes/desenhos.json)"
    except Exception as e: return f"{type(e).__name__}: {e}"
    if t not in ("mapa", "rota", "ano", "periodo", "chuva", "multidao", "palco", "pessoa") and not re.search("snowflake|music-note|moon|flying-saucer|cross|planet|guitarra", s):
        x = np.where(q.max((0, 2)) > 90)[0]
        if len(x) and (x[0] < 205 or x[-1] > 200 + W - 25): return "passa da borda da tela"


def palavras(s):
    """o que está escrito no gráfico, para a legenda não repetir"""
    t, a = parte(s)
    if t in ("icone", "grades", "cai", "passa", "quebra", "chuva", "palco", "som"): a = a[1:]
    elif t == "gente": a = [a[0].split()[0].replace("/", " "), *a[1:]]
    elif t in ("conta", "rota"): a = a[:2]
    elif t in ("relogio", "duracao", "multidao", "dias", "medidor"): a = a[1:]
    elif t == "balao": a = a[:1]
    elif t in ("balanca", "arvore", "ciclo"): a = []
    elif t in ("pessoa",): a = [_rotulado(a)[1]]
    elif t == "documento": a = [a[0].partition(" ")[2], *a[1:]]
    return re.sub(r"[>|/:;]", " ", " ".join(a))


# ------------------------------------------------------------------ sugestões
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
IDEIAS = [(r"\b(preso|presa|prisão|cadeia|detid[oa])\b", "@grades person"), (r"\b(carta|bilhete)\b", "@icone envelope-open"), (r"\btestamento\b", "@documento lacre"), (r"\b(contrato|assinou|assinatura)\b", "@documento assinatura"), (r"\b(certidão|registro|documento|batismo)\b", "@documento grifo"), (r"\b(proibi\w+|censura\w*)\b", "@documento carimbo PROIBIDO"), (r"\b(vaia\w*)\b", "@icone megaphone"), (r"\b(aplau\w+|ovaci\w+)\b", "@icone hands-clapping"),
          (r"\b(disco|LP|álbum|compacto)\b", "@icone vinyl-record"), (r"\b(rádio)\b", "@icone radio"), (r"\b(televisão|TV|novela)\b", "@icone television"), (r"\b(cinema|filme)\b", "@icone film-reel"), (r"\b(show|palco)\b", "@palco microphone-stage"), (r"\b(microfone\w*)\b", "@icone microphone-stage"), (r"\b(violão|guitarra)\b", "@icone guitar"), (r"\b(piano)\b", "@icone piano-keys"), (r"\b(música|canção|samba|melodia)\b", "@icone music-notes"),
          (r"\b(bomba)\b", "@icone bomb"), (r"\b(tiro\w*|atirou|alvo)\b", "@icone crosshair"), (r"\b(incêndio|incendi\w+|queim\w+|fogo)\b", "@icone fire"), (r"\b(justiça|tribunal|suprema corte|juiz\w*|julgamento|condenad\w+)\b", "@icone gavel"), (r"\b(polícia|policiai?s)\b", "@icone police-car"), (r"\b(hospital|cirurgia)\b", "@icone first-aid"), (r"\b(coração)\b", "@icone heartbeat"), (r"\b(enterr\w+|túmulo|cemitério|sepult\w+)\b", "@icone cross"),
          (r"\b(viaj\w+|viagem|embarc\w+|voou|avião)\b", "@icone airplane"), (r"\b(navio|barco)\b", "@icone boat"), (r"\b(trem|estação)\b", "@icone train"), (r"\b(ônibus)\b", "@icone bus"), (r"\b(carro|fusca|automóvel)\b", "@icone car-profile"), (r"\b(a pé|caminh\w+)\b", "@icone person-simple-walk"), (r"\b(corr(eu|ida|er)|fugiu|fuga)\b", "@icone person-simple-run"), (r"\b(igreja|padre|missa)\b", "@icone church"), (r"\b(sino\w*)\b", "@icone bell"), (r"\b(livro|romance)\b", "@icone book-open"),
          (r"\b(jornal|jornais|notícia\w*)\b", "@icone newspaper"), (r"\b(dinheiro|cachê|salário|pag(ou|ar))\b", "@icone money"), (r"\b(ouro|joias?|diamantes?)\b", "@icone diamond"), (r"\b(prêmio|campe(ã|ão|ões)|venceu|ganhou)\b", "@icone trophy"), (r"\b(rei|rainha|coroa|imperador|imperatriz)\b", "@icone crown"), (r"\b(segredo|escondid\w+|secret\w+)\b", "@icone lock-key"), (r"\b(casa)\b", "@icone house"), (r"\b(escola|colégio|estud\w+)\b", "@icone graduation-cap"), (r"\b(telefon\w+)\b", "@icone phone"),
          (r"\b(gravação|gravações)\b", "@icone microphone"), (r"\b(foto\w*|câmera)\b", "@icone camera"), (r"\b(medo)\b", "@icone smiley-nervous"), (r"\b(furios\w+|raiva)\b", "@icone smiley-angry"), (r"\b(ideia)\b", "@icone lightbulb"), (r"\b(satélite|planeta)\b", "@icone planet"), (r"\b(disco voador)\b", "@icone flying-saucer"), (r"\b(madrugada|noite)\b", "@icone moon-stars"), (r"\b(anos depois|décadas?|demorou)\b", "@icone hourglass"), (r"\b(procur\w+|investig\w+|pesquis\w+)\b", "@icone magnifying-glass")]
NUM = dict(um=1, uma=1, dois=2, duas=2, três=3, quatro=4, cinco=5, seis=6, sete=7, oito=8, nove=9, dez=10, onze=11, doze=12, treze=13, catorze=14, quatorze=14, quinze=15, vinte=20, trinta=30, quarenta=40, cinquenta=50, cem=100)


def sugere(t):
    """[(gráfico, trecho que o pediu)] para uma frase da voz, do mais específico ao mais geral. É palpite: quem escreve o semana.json decide"""
    R = []; n = lambda x: int(x.replace(".", "")) if x[0].isdigit() else NUM.get(x.lower(), 0); N = r"(\d[\d.]*|" + "|".join(NUM) + r")"
    for m in re.finditer(rf"\b{N} em cada {N}\b", t, re.I): R.append((f"@gente {n(m[1])}/{n(m[2])}", m[0]))
    for m in re.finditer(rf"\b(\d{{1,2}}) de ({'|'.join(MESES)})(?: de (\d{{4}}))?", t, re.I): R.append((f"@data {m[1]} {m[2].lower()}{' ' + m[3] if m[3] else ''}", m[0]))
    for m in re.finditer(rf"\b{N} (milhões|mil)\b(?: de)?(?: (pessoas|discos|dólares|páginas|cópias))?", t, re.I): v = n(m[1]) * (1000 if m[2] == "mil" else 10 ** 6); R.append(("@multidao" if m[3] == "pessoas" else f"@conta {v}|{'US$' if m[3] == 'dólares' else ''}|{dict(discos='vinyl-record', cópias='vinyl-record', dólares='money', páginas='files').get(m[3], 'stack')}", m[0]))
    for m in re.finditer(r"\b(\d+(?:,\d+)?) ?(?:%|por cento)", t): R.append((f"@fatia {m[1]}", m[0]))
    for m in re.finditer(rf"\b{N} (dias)\b", t, re.I): R.append((f"@dias {n(m[1])}", m[0])) if 3 < n(m[1]) < 71 else None
    anos = re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", t); cid = [c for c in sorted(CIDADES, key=len, reverse=True) if re.search(rf"\b{c}\b", t)]; cid = [c for c in cid if not any(c != o and c in o for o in cid)]
    if len(anos) > 1 and anos[0] != anos[-1]: R.append((f"@periodo {min(anos)}-{max(anos)}", " e ".join(anos)))
    for c in cid: R.append((f"@mapa {c}" + (f"|{anos[0]}" if anos else ""), c))
    if anos and not cid: R.append((f"@ano {anos[0]}", anos[0]))
    for m in re.finditer(rf"\b{N} (pessoas|mortos|filhos|homens|mulheres|trabalhadores|meninos|meninas|filhas)\b", t, re.I): R.append((f"@gente {n(m[1])}", m[0])) if 1 < n(m[1]) <= 60 else None
    for ex, g in IDEIAS:
        if (m := re.search(ex, t, re.I)): R.append((re.sub(r"@icone ", "@icone x:", g) if re.search(r"\b(não|nunca|sem|nem)\b[^,.;]{0,14}$", t[:m.start()], re.I) and g.startswith("@icone") else g, m[0]))
    return list(dict.fromkeys(R))


def _base(d, w=W, h=H): q = np.zeros((h, w, 3), np.uint8); q[:] = PRETO; return fundo(q, d)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); a = sys.argv[1:]
    if a[0] == "sugere": [print(g, " ←", w) for g, w in sugere(" ".join(a[1:]))]
    elif a[0] == "desenhos": print(" ".join(n for n in nomes() if a[1] in n))
    elif a[0] == "filme":
        import subprocess
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", a[1]], stdin=subprocess.PIPE)
        for s in a[2:]: G = Grafico(s); [p.stdin.write(G.pinta(_base(f / 30), f / 30).tobytes()) for f in range(84)]
        p.stdin.close(); p.wait()
    else:
        L = []
        for s in a[1:]:
            if (e := confere(s)): print(s, "→", e)
            try: L.append(np.hstack([cv2.resize(Grafico(s).pinta(_base(d), d), (243, 216), interpolation=cv2.INTER_AREA) for d in (.25, .6, 1.1, 2.6)]))
            except Exception as e: print("  não desenhou:", s, e)
        L += [np.zeros_like(L[0])] * (-len(L) % 2); Image.fromarray(np.vstack([np.hstack(L[i:i + 2]) for i in range(0, len(L), 2)])).save(a[0], quality=90)
