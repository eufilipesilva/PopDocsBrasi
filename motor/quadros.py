"""Quadros: atalhos para escrever o ajustes.json quando não há foto da época (data, número, gente contada) ou quando a escolha do diretor não serve.

    import quadros as Q
    A = {"11": [Q.quadro(11, 0, data="20/9/1958", faixas=[("NOVA YORK", "sessão de autógrafos", "numa loja")]), Q.foto("videos/king", 11, "Uma mulher", "king_1964")]}
    Q.grava("videos/king", A)
"faixas" = [(faixa dourada, linha miúda, palavra da narração que a traz ou segundos)]; "gente" = (total, quantos em dourado, quando).
"""
import json, os
import cv2, numpy as np
FUNDO = dict(tam=[1920, 1080], janela=False)


def _q(c, q): return [c, q] if isinstance(q, (int, float)) else [c, q, -.12]


def quadro(c, q, kick="", faixas=(), data=None, gente=None, itens=(), trans="corte", topo=None):
    """um quadro do canal: título miúdo, folhinha de data, fila de pessoas e até quatro faixas lado a lado"""
    I = [["txt", 130, 104, kick.upper(), 26, {"f": "mono", "cor": "ouro", "anc": "l"}]] if kick else []
    p = {"q": _q(c, q), "peca": {"quadro": [*I, *itens], "c": c, "semente": 20 + c, **FUNDO}, "cam": [[None, .5, .5, 1.]], "parado": True, "cards": [], "placas": [], "pq": "quadro do canal", "trans": trans}
    if trans == "fusao": p["dur"] = .8
    if gente:
        n, ouro, qd, col = gente; passo = min(150, 1500 / col); h = int(passo * 1.05 if n > 20 else passo * 1.6); x = 960 - (col - 1) * passo / 2; lin = -(-n // col); y = (390 if lin > 1 else 430) - (lin - 1) * passo * .56 + (10 if lin > 1 else 0)
        p["peca"]["quadro"] += [["gente", x, y, passo, col, ouro, n, "pessoa", h, {"c": c, "cor": "apagado"}], ["gente", x, y, passo, col, 0, ouro, "pessoa", h, {"c": c, "q": qd, "dur": 1.0, "cor": "ouro"}]]
    if data: p["sobre"] = [{"data": data, "x": 960 if not faixas else 560, "y": 450, "q": [c, q if isinstance(q, str) else .2]}]
    n = len(faixas); larg = 760 if data and n == 1 else {1: 980, 2: 780, 3: 520, 4: 385}.get(n, 385)
    for i, (fx, tx, qd) in enumerate(faixas):
        x = 1290 if data and n == 1 else 960 if n == 1 else 960 + (i - (n - 1) / 2) * (1920 - 200) / n * (1 if n > 2 else .92)
        p["placas"].append({"faixa": fx, "tx": tx, "x": x, "topo": topo or (360 if not gente else 580 if gente[0] > 20 else 630), "alt": (100 if gente[0] > 20 else 124) if gente else {1: 150 if data else 176, 2: 136, 3: 92, 4: 80}[n], "tam": 44 if n < 3 and not gente else 34, "larg": larg, "q": [c, qd]})
    return p


def _forma(E, k):
    f = next(os.path.join(r, n) for r, _, ns in os.walk(f"{E}/img") for n in ns if os.path.splitext(n)[0] == k); im = cv2.imdecode(np.fromfile(f, np.uint8), 1); return im.shape[1] / im.shape[0]


def foto(E, c, q, k, y=.42, x=.5, zoom=.93, cards=(), faixa=None, trans="corte", grade=False):
    """a imagem k na tela toda, com aproximação lenta; y = altura do assunto (0 a 1)"""
    f = next(os.path.join(r, n) for r, _, ns in os.walk(f"{E}/img") for n in ns if os.path.splitext(n)[0] == k); im = cv2.imdecode(np.fromfile(f, np.uint8), 1); b = json.load(open(f"{E}/imagens.json", encoding="utf-8")).get(k, {}).get("recorte", [0, 0, 1, 1])
    h, w = im.shape[0] * (b[3] - b[1]), im.shape[1] * (b[2] - b[0]); r = 9 / 16 * w / h; L0 = min(.985, .985 / r); L1 = L0 * zoom; m = lambda L: max(L * r / 2 + .005, min(1 - L * r / 2 - .005, y)); cor = float(np.abs(im[::20, ::20].astype(int) - im[::20, ::20].mean(2, keepdims=True)).mean()) > 6
    p = {"q": _q(c, q), "peca": {"doc": k, "w": int(max(1980 / L0, min(2300 / L0, w))), "c": c, "lapis": [], **({"grade": 1} if cor or grade else {"tom": [214, 207, 192]})}, "cam": [[None, .5, m(L0), L0], [None, max(L1 / 2 + .005, min(1 - L1 / 2 - .005, x)), m(L1), L1]], "pq": "escolhida à mão", "trans": trans}
    if trans == "fusao": p["dur"] = .8
    if cards: p["cards"] = [{"foto": n, "x": cx, "y": 530, "w": int(min(540, 670 * _forma(E, n))), "giro": g} for n, cx, g in cards]      # a tarja em cima e a legenda embaixo ficam livres
    if faixa: p["placas"] = [{"faixa": faixa[0], "tx": faixa[1], "x": faixa[3] if len(faixa) > 3 else 1345, "y": 510, "alt": 110, "tam": 34, "larg": 820, "q": [c, faixa[2]]}]
    return p


def retrato(E, c, q, k, faixa=None, outro=None, trans="corte"):
    """retrato em pé: cartão sobre a mesma imagem escurecida, com o nome ao lado (ou um segundo cartão)"""
    return foto(E, c, q, k, cards=[(k, 590 if faixa or outro else 960, 1.), *([(outro, 1230, -.8)] if outro else [])], faixa=faixa, trans=trans)


def grava(E, A):
    json.dump(A, open(f"{E}/ajustes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
