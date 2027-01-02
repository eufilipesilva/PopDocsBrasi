"""Filme: o vídeo longo contado em planos de cinema (foto inteira na tela, mapa, documento, painel), com cortes variados.

uso:  python motor/filme.py videos/<slug>                    monta tudo em <trabalho>/filme.mp4 (refaz só os pedaços que mudaram)
      python motor/filme.py videos/<slug> --de 60 --ate 90   só um trecho
      python motor/filme.py videos/<slug> --quadros 3,12.5   folha com estes instantes (--saida x.jpg)
      python motor/filme.py videos/<slug> --folha            folha com o começo, o meio e o fim de cada plano
      python motor/filme.py videos/<slug> --confere          procura defeitos: plano parado, foto ampliada demais, rosto cortado, texto sobre texto, sem crédito

A FALA FICA SÓ NA LEGENDA: na tela entram imagem, documento com marca-texto, mapa e painel. Usa o som e os tempos do motor.py: não gasta crédito de voz.

DIREÇÃO: videos/<slug>/filme.json, escrito pelo diretor.py (ou à mão)
  fotos, anos   como em fotos.json; as fichas de img/<pasta>/acervo.json entram sozinhas
  bases         {chave: {"recorte": [x0, y0, x1, y1], "niveis": [preto, branco]}} preparo da imagem antes de qualquer uso
  capitulos     {"01": {"linhas": [...]}} cartaz do capítulo; sem isto ele se compõe sozinho
  ate           última cena com direção
  planos  lista: {"q": [cena, quando], "peca": {...}, "trans", "dur", "cam", "cards", "placas", "sobre"}  ou  {"q": [cena, 0], "capitulo": cena}
    peca    {"doc": chave, "w": largura, "tom": [r,g,b] ou "grade": 1, "lapis": [...]}  {"quadro": [...], "tam"}  {"mural": [chaves]}
    trans   "corte" (padrão), "fusao", "preto", "folha" (a página vira)      dur = segundos da passagem
    cam     [[quando, x, y, largura], ...] em fração da peça (0 a 1; largura = quanto da peça cabe na tela). quando null = começo/fim do plano
    parado  true: sem o movimento lento de fundo (painel)
    cards   [{"foto", "recorte", "x", "y", "w", "q", "ate", "giro"}] retrato ou capa por cima da imagem, que escurece; x, y = centro, em px da tela
    placas  [{"faixa", "mi", "tx", "x", "y", "alt", "q"}] nome na faixa do canal, com uma linha miúda (mi) ou um texto curto (tx) embaixo
            "ponto": [x, y] prende a placa a um lugar da peça (de 0 a 1), a "dx", "dy" pixels dele: ela acompanha a câmera (nome de lugar no mapa)
    sobre   [{"data": "31/12/1925"}] folhinha   [{"aspas": texto, "quem"}] citação   [{"titulo": texto, "kick", "mi"}] título do episódio
  Medidas da tela: 1920 x 1080. A tarja da foto fica no alto à esquerda, o selo PD e a fonte do fato no alto à direita, a legenda embaixo.
"""
import datetime, glob, hashlib, json, math, os, re, subprocess, sys, time
import cv2, numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import mesa as MS, tipografia as TIP
from mesa import W, H, FPS, NUNCA
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
SEMANA = "segunda-feira terça-feira quarta-feira quinta-feira sexta-feira sábado domingo".split()


GRAVA = ["-preset", "p5", "-rc", "vbr", "-cq", "25", "-b:v", "0", "-maxrate", "20M", "-bufsize", "40M", "-spatial-aq", "1", "-temporal-aq", "1", "-bf", "3", "-b_ref_mode", "middle", "-rc-lookahead", "20"]   # uns 8 Mb/s, o que o YouTube pede para 1080p: metade do peso de antes, sem diferença que se veja
JUNTOS = int(os.environ.get("POPDOCS_JUNTOS", 3))         # pedaços gravados ao mesmo tempo


class Calma(MS.Fala):
    """texto de esquema aparece inteiro, na hora em que a voz chega nele"""
    def letras(self, c, texto, q=None, min_ok=.8, vel=30): t, _ = super().letras(c, texto, q, min_ok, vel); return np.full(len(texto), float(t[0])), []


class Acervo(MS.Pecas):
    """as imagens do dossiê: procura em todas as pastas de img/ e usa o papel do canal quando o dossiê não tem um próprio"""
    def arquivo(self, k):
        if "_onde" not in self.__dict__: self._onde = {os.path.splitext(os.path.basename(f))[0]: f for f in sorted(glob.glob(f"{self.V}/img/**/*.*", recursive=True), reverse=True) if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))}
        if k not in self._onde: raise SystemExit(f'a imagem "{k}" não está em img/')
        return self._onde[k]

    def imagem(self, k):
        c = self.__dict__.setdefault("_im", {})
        if k not in c:
            while len(c) > 5: c.pop(next(iter(c)))
            c[k] = self.acerta(super().imagem(k), self.__dict__.get("bases", {}).get(k))
        return c[k]

    @staticmethod
    def acerta(im, b):
        """o preparo que o diretor pediu para esta imagem: "recorte" tira a borda (negativo, cartão-postal, régua de cor), "niveis" devolve o contraste de foto apagada"""
        if b and b.get("recorte"): h, w = im.shape[:2]; x0, y0, x1, y1 = b["recorte"]; im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        if b and b.get("niveis"): lo, hi = b["niveis"]; im = cv2.LUT(np.ascontiguousarray(im), np.clip((np.arange(256) - lo) / (hi - lo) * 236 + 9, 0, 255).astype(np.uint8))
        return im

    def papel_base(self):
        if self.D.get("papel"): return super().papel_base()
        if "_pc" not in self.__dict__: self._pc = cv2.cvtColor(cv2.imdecode(np.fromfile(f"{AQUI}/fontes/papel.jpg", np.uint8), 1), cv2.COLOR_BGR2RGB)
        return self._pc

    def credito(self, k, cena=None):
        """na faixa da tarja vai só o ano: "31 de dezembro de 2011" vira 2011, e o ano no fim da legenda passa para a faixa"""
        c = super().credito(k, cena); a, cap = c["ano"], c["cap"]; m = re.search(r"\d{1,2}º? de [\wç]+ de (\d{4})$", a); a = m[1] if m else a
        if not a and (m := re.match(r"(.+), ((?:c\. |anos |cerca de )?\d{4}(?:[-–]\d+)?)$", cap)): cap, a = m[1], m[2]
        elif a and cap.endswith(", " + a): cap = cap[:-len(a) - 2]
        c = {**c, "ano": "" if a == "sem data" else a, "cap": cap}; return {**c, "oque": TIP.oque(c, k in getattr(self, "paginas", ()))}

    def nova(self, d, t0): return self.mural(d, t0) if "mural" in d else super().nova(d, t0)

    def mural(self, d, t0):
        """todas as imagens do dossiê lado a lado, em fileiras da mesma largura"""
        L, alt, v = d.get("w", 3000), d.get("alt", 330), 22; fil, cur, s = [], [], 0; r = np.random.default_rng(4)
        for k in d["mural"]:
            im = self.imagem(k); a = min(2.1, max(.68, im.shape[1] / im.shape[0])); cur.append((k, a)); s += a
            if s * alt + v * (len(cur) + 1) >= L: fil.append(cur); cur, s = [], 0
        if len(cur) > 2 or not fil: fil.append(cur)
        ys = [int((L - v * (len(f) + 1)) / sum(a for _, a in f)) for f in fil]; A = sum(ys) + v * (len(fil) + 1); P = MS.Papel(L, A, t0=t0, textura=False); P.img[:] = TIP.folha(self.papel_base(), L, A, 12, (30, 25, 18)); y = v
        for f, h in zip(fil, ys):
            x = v
            for k, a in f:
                w = int(a * h); im = self.imagem(k); ih, iw = im.shape[:2]; e = max(w / iw, h / ih); im = cv2.resize(im, (max(w, round(iw * e)), max(h, round(ih * e))), interpolation=cv2.INTER_AREA); py, px = int((im.shape[0] - h) * .3), (im.shape[1] - w) // 2; im = im[py:py + h, px:px + w].astype(np.float32); g = im.mean(2, keepdims=True); im = (g + (im - g) * .55) * np.array([1., .965, .90], np.float32) * r.uniform(.86, 1.); w = min(w, L - x); P.img[y:y + h, x:x + w] = np.clip(im[:, :w], 0, 255); x += w + v
            y += h + v
        P.tipo = "cartaz"; P.miolo = (0, 0, 1, 1); return P


# ------------------------------------------------------------------ o que entra por cima da cena
def solto(q, giro=0, m=90):
    """um papel (RGB) com sombra, girado de leve: devolve RGBA"""
    h, w = q.shape[:2]; al = np.zeros((h + 2 * m, w + 2 * m), np.float32); al[m:m + h, m:m + w] = 1; rgb = cv2.copyMakeBorder(np.clip(q, 0, 255), m, m, m, m, cv2.BORDER_REPLICATE); M = cv2.getRotationMatrix2D((w / 2 + m, h / 2 + m), giro, 1); wh = al.shape[::-1]; rgb = cv2.warpAffine(rgb, M, wh, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(al, M, wh); so = np.roll(cv2.GaussianBlur(al, (0, 0), 24), (18, 8), (0, 1)) * .72
    a = al + so * (1 - al); return np.dstack([rgb * (al / np.maximum(a, 1e-4))[..., None], a * 255]).astype(np.float32)


class Sobre:
    """chega devagar na hora em que a voz fala dele ("q") e pode sair antes do fim do plano ("ate")"""
    cred, vivo, apaga = None, False, False
    def __init__(self, F, P, d, antes=.15): self.d, self.x, self.y = d, d.get("x", W / 2), d.get("y", H * .46); self.t = F.quando(d["q"], P.d) if "q" in d else P.ini - 9 if d.get("fixo") else P.ini + antes; self.ate = F.quando(d["ate"], P.d) if "ate" in d else None; self.ponto = d.get("ponto")
    def segue(self, P, t):
        """placa presa a um ponto da peça: anda junto com a câmera"""
        c = P.cam(t); s = W / c[2]; self.x = (self.ponto[0] * P.w - c[0]) * s + W / 2 + self.d.get("dx", 0); self.y = (self.ponto[1] * P.h - c[1]) * s + H / 2 + self.d.get("dy", 0)
    def caixa(self):
        """área ocupada na tela, sem a sombra"""
        a = self.rgba[..., 3] > 205; ys, xs = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); h, w = a.shape; return (self.x - w / 2 + xs[0], self.y - h / 2 + ys[0], self.x - w / 2 + xs[-1], self.y - h / 2 + ys[-1])


class Card(Sobre):
    """retrato, capa ou página por cima da cena: papel com sombra, que surge devagar"""
    vivo = True
    def __init__(self, F, P, d):
        super().__init__(F, P, d, -9); self.apaga = d.get("apaga", True); k = d["foto"]; im = F.pecas.imagem(k); h, w = im.shape[:2]; r = d.get("recorte", [0, 0, 1, 1]); im = im[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)]; h, w = im.shape[:2]; L = int(d["w"]); A = int(h * L / w); self.amplia = L / w; im = cv2.resize(im, (L, A), interpolation=cv2.INTER_AREA if L < w else cv2.INTER_LANCZOS4).astype(np.float32)
        if d.get("cor"): im = TIP.grade(im)
        else: g = im.mean(2, keepdims=True); lo, hi = np.percentile(g, (1, 98)); g = np.clip((g - lo) / max(30, hi - lo), 0, 1.03); im = np.array((26, 21, 17), np.float32) * (1 - g) + np.array(d.get("tom", (226, 217, 196)), np.float32) * g + (im - im.mean(2, keepdims=True)) * .25 + np.random.default_rng(L).normal(0, 3 if L > w else 0, (A, L, 1))
        b = d.get("borda", 10); q = np.full((A + 2 * b, L + 2 * b, 3), (236, 226, 204), np.float32); q[b:b + A, b:b + L] = im; self.rgba = solto(q, d.get("giro", 0)); self.cred = F.pecas.credito(k)


class Placa(Sobre):
    """nome na faixa dourada do canal, com uma linha miúda ou um texto curto embaixo"""
    def __init__(self, F, P, d):
        super().__init__(F, P, d); g = 2; f = TIP.tipo("titulo", d.get("alt", 96) * g); s = d["faixa"]; b = f.getbbox(s); w = b[2] - b[0] + 60 * g
        while d.get("larg") and w > d["larg"] * g: f = TIP.tipo("titulo", f.size * .95); b = f.getbbox(s); w = b[2] - b[0] + 60 * g
        h = int((b[3] - b[1]) * 1.42); mi, tx = d.get("mi"), d.get("tx"); fm = TIP.tipo("mono", d.get("tam", 34) * g); L = [mi] if mi else self.iguais(tx, fm, (d.get("larg") or 760) * g - 48 * g) if tx else []; e = int(fm.size * 1.36); wm = max([fm.getlength(x) for x in L], default=0) + 48 * g if L else 0; hm = 62 * g if mi else len(L) * e + 26 * g if L else 0; R = int(max(w, wm)) + 80 * g; A = h + hm + 80 * g; im = Image.new("RGBA", (R, A), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
        if L:
            x = (R - wm) / 2; y = 30 * g + h; D.rectangle([x, y, x + wm, y + hm], fill=(*TIP.PRETO, 232))
            for i, l in enumerate(L): D.text((R / 2, y + (hm * .56 if mi else 17 * g + e * (i + .5))), l, font=fm, fill=(*TIP.CREME, 255), anchor="mm")
        z = Image.new("RGBA", (R, A), (*TIP.OURO, 0)); D = ImageDraw.Draw(z); x = (R - w) / 2; y = 24 * g; D.rectangle([x, y, x + w, y + h], fill=(*TIP.OURO, 255)); D.text((x + 30 * g - b[0], y + (h - (b[3] - b[1])) / 2 - b[1]), s, font=f, fill=(*TIP.PRETO, 255)); im.alpha_composite(z.rotate(1.2, center=(R / 2, y + h / 2), resample=Image.BICUBIC)); im = im.resize((R // g, A // g), Image.LANCZOS); self.rgba = np.asarray(im).astype(np.float32)
        if "esq" in d: self.x = d["esq"] + max(w, wm) / 2 / g
        if "base" in d: self.y = d["base"] - (h + hm) / 2 / g
        if d.get("topo") is not None: self.y = d["topo"] + self.rgba.shape[0] / 2 - 24      # topo = y do alto da faixa: alinha placas com textos de tamanhos diferentes

    @staticmethod
    def iguais(tx, f, larg):
        """quebra em linhas de tamanho parecido: nunca sobra uma palavra sozinha embaixo"""
        L = TIP._linhas(tx, f, larg); n = len(L)
        if n < 2: return L
        a, b = larg / n, larg
        for _ in range(12):
            m = (a + b) / 2; a, b = (a, m) if len(TIP._linhas(tx, f, m)) <= n else (m, b)
        return TIP._linhas(tx, f, b)


class Folhinha(Sobre):
    """uma data importante numa folha de calendário; o dia da semana é calculado"""
    def __init__(self, F, P, d):
        super().__init__(F, P, d); g = 2; dia, mes, *ano = [int(x) for x in d["data"].split("/")]; w, h = 330 * g, (436 if ano else 366) * g; im = Image.fromarray(TIP.folha(F.pecas.papel_base(), w, h, dia + mes, (238, 229, 207))); D = ImageDraw.Draw(im); D.rectangle([0, 0, w, 100 * g], fill=TIP.OURO); m = MESES[mes - 1].upper(); f = TIP.tipo("titulo", 50 * g)
        while f.getlength(m) > w - 40 * g: f = TIP.tipo("titulo", f.size - 4)
        D.text((w / 2, 64 * g), m, font=f, fill=TIP.PRETO, anchor="mm"); f = TIP.tipo("titulo", 210 * g); b = f.getbbox(str(dia)); D.text(((w - b[2] - b[0]) / 2, 126 * g - b[1]), str(dia), font=f, fill=TIP.PRETO); y = 126 * g + b[3] - b[1] + 40 * g
        if ano: D.text((w / 2, y), SEMANA[datetime.date(ano[0], mes, dia).weekday()], font=TIP.tipo("mono", 25 * g), fill=(92, 78, 54), anchor="mm"); D.text((w / 2, y + 50 * g), str(ano[0]), font=TIP.tipo("titulo", 56 * g), fill=TIP.PRETO, anchor="mm")
        for x in (.25, .75): D.ellipse([w * x - 8 * g, 9 * g, w * x + 8 * g, 25 * g], fill=(40, 33, 24))
        q = cv2.resize(np.asarray(im).astype(np.float32), (w // g, h // g), interpolation=cv2.INTER_AREA); self.rgba = solto(q, d.get("giro", -2.2))


class Aspas(Sobre):
    """uma frase de alguém que a narração não lê: inteira, parada, com quem disse"""
    def __init__(self, F, P, d):
        super().__init__(F, P, d); g = 2; L = d.get("larg", 980) * g; f = TIP.tipo("titulo", d.get("alt", 56) * g); fm = TIP.tipo("mono", 27 * g); ls = TIP._linhas(d["aspas"], f, L - 190 * g); lq = TIP._linhas(d["quem"], fm, L - 190 * g); e = int(f.size * 1.32); A = 50 * g + len(ls) * e + 22 * g + len(lq) * 38 * g + 34 * g; im = Image.new("RGBA", (L, A), (*TIP.PRETO, 236)); D = ImageDraw.Draw(im); D.rectangle([0, 0, 12 * g, A], fill=(*TIP.OURO, 255)); D.text((44 * g, 20 * g), "“", font=TIP.tipo("titulo", 170 * g), fill=(*TIP.OURO, 255))
        for i, l in enumerate(ls): D.text((140 * g, 44 * g + i * e), l, font=f, fill=(*TIP.CREME, 255))
        for i, l in enumerate(lq): D.text((142 * g, 50 * g + len(ls) * e + 26 * g + i * 38 * g), l, font=fm, fill=(*TIP.OURO, 255))
        self.rgba = np.asarray(im.resize((L // g, A // g), Image.LANCZOS)).astype(np.float32)
        if "esq" in d: self.x = d["esq"] + L / g / 2
        if "base" in d: self.y = d["base"] - A / g / 2


class Letreiro(Sobre):
    """o título do episódio, composto como os cartazes dos capítulos: a palavra mais forte vai na faixa dourada"""
    apaga = "leve"
    def __init__(self, F, P, d):
        super().__init__(F, P, d); g = 2; L = d.get("larg", 1180) * g; K = Image.new("RGBA", (L + 200 * g, 1000 * g), (0, 0, 0, 0)); D = ImageDraw.Draw(K); cx, y = K.width / 2, 40 * g; f = TIP.tipo("mono", 32 * g); k = d.get("kick", ""); tr = 6 * g; w = f.getlength(k) + tr * (len(k) - 1); x = cx - w / 2
        for ch in k: D.text((x, y), ch, font=f, fill=(*TIP.OURO, 255)); x += f.getlength(ch) + tr
        y += 82 * g; som = Image.new("L", K.size, 0); S = ImageDraw.Draw(som)
        for l in d.get("linhas") or TIP.compor(d["titulo"]):
            s = l.get("l") or l["faixa"]; fx = "faixa" in l; f, b = TIP.cabe(s, "titulo", L * (.90 if fx else 1), d.get("alt", 215) * g); w, h = b[2] - b[0], b[3] - b[1]
            if fx:
                z = Image.new("RGBA", K.size, (*TIP.OURO, 0)); Z = ImageDraw.Draw(z); hf = h * 1.42; Z.rectangle([cx - w / 2 - 34 * g, y, cx + w / 2 + 34 * g, y + hf], fill=(*TIP.OURO, 255)); Z.text((cx - w / 2 - b[0], y + (hf - h) / 2 - b[1]), s, font=f, fill=(*TIP.PRETO, 255)); K.alpha_composite(z.rotate(1.4, center=(cx, y + hf / 2), resample=Image.BICUBIC)); D = ImageDraw.Draw(K); y += hf + 42 * g
            else: S.text((cx - w / 2 - b[0], y - b[1]), s, font=f, fill=255); D.text((cx - w / 2 - b[0], y - b[1]), s, font=f, fill=(*TIP.CREME, 255)); y += h + 34 * g
        if d.get("mi"):
            f = TIP.tipo("mono", 34 * g)
            for l in TIP._linhas(d["mi"], f, L * 1.02): S.text((cx, y + 34 * g), l, font=f, fill=255, anchor="mm"); D.text((cx, y + 34 * g), l, font=f, fill=(*TIP.CREME, 255), anchor="mm"); y += 48 * g
        y = int(y + 60 * g); im = np.asarray(K.crop((0, 0, K.width, y)).resize((K.width // g, y // g), Image.LANCZOS)).astype(np.float32); so = cv2.GaussianBlur(cv2.resize(np.asarray(som)[:y].astype(np.float32), (K.width // g, y // g), interpolation=cv2.INTER_AREA), (0, 0), 14) * .9; a = im[..., 3]; t = np.maximum(a, so); self.rgba = np.dstack([im[..., :3] * (a / np.maximum(t, 1))[..., None], t])


SOBRE = {"data": Folhinha, "aspas": Aspas, "titulo": Letreiro}


# ------------------------------------------------------------------ um plano
class Plano:
    surge = .30
    def __init__(self, F, d, ini, fim, medidas=False):
        self.d, self.ini, self.fim, self.pc = d, ini, fim, F.pecas; self.voos = []; m = self.mede(F, d["peca"]) if medidas else None; p = None if m else F.pecas.nova({"seco": 0, "amp": 0, **d["peca"]}, ini); self.w, self.h = m[:2] if m else (p.w, p.h); self.cr = m[2] if m else p.credito
        if p is not None: self.pinta(p)
        K = []
        for i, (q, x, y, l) in enumerate(d.get("cam") or [[None, .5, .5, 1.]]): K.append((F.quando(q, d) if q is not None else ini if i == 0 else fim + 1.2, np.array([x * self.w, y * self.h, l * self.w])))
        self.K = K; self.giro = d.get("giro", 0.); self.cards = [Card(F, self, k) for k in d.get("cards", [])] + [Placa(F, self, k) for k in d.get("placas", [])] + [next(c for n, c in SOBRE.items() if n in k)(F, self, k) for k in d.get("sobre", [])]
        for k in self.cards:
            if k.ponto: k.segue(self, min(fim - .2, max(ini, k.t) + 1.2))
        self.escuros = [(k.t, k.ate, .42 if k.apaga is True else .50, k.apaga is True) for k in self.cards if k.apaga]

    def mede(self, F, d):
        """(largura, altura, crédito) da peça sem desenhá-la; None quando só desenhando se sabe"""
        if "quadro" in d: return *d["tam"], None
        if "doc" not in d or d.get("lapis"): return None
        im = F.pecas.imagem(d["doc"]); r = d.get("recorte", [0, 0, 1, 1]); h, w = int(r[3] * im.shape[0]) - int(r[1] * im.shape[0]), int(r[2] * im.shape[1]) - int(r[0] * im.shape[1]); return d["w"], round(d["w"] * h / w), F.pecas.credito(d["doc"], d.get("c"))

    def pinta(self, p):
        ww, hh = MS.par(p.w), MS.par(p.h); self.tex = np.zeros((hh, ww, 7), np.uint8); self.tq = np.full((hh, ww), NUNCA, np.int16); self.tf = self.tq.copy(); r = np.s_[:p.h, :p.w]; self.tex[r][..., :3] = p.img; self.tex[r][..., 3:] = p.ink; self.tq[r] = p.tq; self.tex[p.h:] = self.tex[p.h - 1:p.h]; self.tex[:, p.w:] = self.tex[:, p.w - 1:p.w]

    def cam(self, t):
        K = self.K; i = max(0, min(len(K) - 2, sum(k[0] <= t for k in K) - 1))
        if len(K) == 1: v = K[0][1]
        else:
            u = min(1., max(0., (t - K[i][0]) / max(.05, K[i + 1][0] - K[i][0])))
            if len(K) > 2: u = u * u * (3 - 2 * u)
            v = MS.Mesa.voo(K[i][1], K[i + 1][1], u)[0]
        return (v[0], v[1], v[2] * (1 if self.d.get("parado") else math.exp(-.004 * (t - self.ini))), self.giro, 0.)


class Tela(MS.Tela):
    def pega(self, P):
        if not hasattr(P, "est"):
            self.abre(P); T, q = self.niv[0][..., 6] > 0, self.tqs[0]; escrita = q[q < NUNCA]; P.pronta = 1e9 if bool((T & (q == NUNCA)).any()) or self.tfs[0] is not None else P.ini + (float(escrita.max()) / MS.TIQUE if escrita.numel() else 0) + P.surge + .02
            P.est = ([n.permute(2, 0, 1).contiguous() for n in self.niv], self.tqs, self.tfs); P.dim = tuple(self.niv[0].shape[:2]); P.guarda = None; [setattr(k, "g", self.T.from_numpy(k.rgba.copy()).cuda()) for k in P.cards]
        self.m = P; self.niv, self.tqs, self.tfs = P.est; self.voos = []

    def vista(self, cam, t, esc=1):
        """a câmera do filme olha de cima, sem inclinar: a escala é uma só na tela inteira. Só vai para a conta o pedaço da peça que aparece, e a imagem que não mudou é aproveitada"""
        torch, P = self.T, self.m; cx, cy, larg, gi, _ = cam; pronta = t >= P.pronta; ch = (cam, pronta)
        if pronta and P.guarda and P.guarda[0] == ch: return P.guarda[1]
        s = larg / W; g = math.radians(-gi); c, sn = math.cos(g) * s, math.sin(g) * s; mh, mw = P.dim; ex, ey = abs(c) * W / 2 + abs(sn) * H / 2, abs(sn) * W / 2 + abs(c) * H / 2; lod = math.log2(s) - .30; l0 = int(max(0, min(4, math.floor(lod)))); wn = min(2., max(0., lod - l0))
        if not hasattr(self, "_px"): self._px, self._py = torch.arange(W, device="cuda", dtype=torch.float32) + .5 - W / 2, torch.arange(H, device="cuda", dtype=torch.float32) + .5 - H / 2
        X = (cx + c * self._px)[None] - (sn * self._py)[:, None]; Y = (cy + sn * self._px)[None] + (c * self._py)[:, None]; caixa = [cx - ex, cx + ex, cy - ey, cy + ey]
        if caixa[0] < 0 or caixa[1] > mw - 1: X = self.fora(X, mw); caixa[:2] = [float(v) for v in torch.aminmax(X)]
        if caixa[2] < 0 or caixa[3] > mh - 1: Y = self.fora(Y, mh); caixa[2:] = [float(v) for v in torch.aminmax(Y)]
        def nivel(n):
            q = self.niv[n]; k = 2 ** n; h, w = q.shape[1:]; x0, x1, y0, y1 = [int(math.floor((v + .5) / k - .5)) for v in caixa]; x0, y0, x1, y1 = max(0, min(w - 1, x0)), max(0, min(h - 1, y0)), min(w, x1 + 2), min(h, y1 + 2); q = q[:, y0:y1, x0:x1]; hh, ww = q.shape[1:]
            return torch.nn.functional.grid_sample(q[None].float(), torch.stack([((X + .5) / k - x0) * (2 / ww) - 1, ((Y + .5) / k - y0) * (2 / hh) - 1], -1)[None], mode="bilinear", padding_mode="border", align_corners=False)[0]
        o = nivel(l0)
        if wn > .02: o = torch.lerp(o, nivel(l0 + 1), min(1., wn))
        if wn > 1.02 and l0 + 2 < 6: o = torch.lerp(o, nivel(l0 + 2), wn - 1)
        if pronta: r = o[:3] * (1 - o[6:7] / 255) + o[3:6]
        else:
            ln = min(5, l0 + (1 if wn > .5 else 0)); q = self.tqs[ln]; k = 2 ** ln; ix = (Y / k).long().clamp(0, q.shape[0] - 1) * q.shape[1] + (X / k).long().clamp(0, q.shape[1] - 1); vis = ((t - P.ini - q.view(-1)[ix].float() / MS.TIQUE) / P.surge).clamp(0, 1)
            if self.tfs[ln] is not None: vis = vis * (1 - ((t - P.ini - self.tfs[ln].reshape(-1)[ix].float() / MS.TIQUE) / .07).clamp(0, 1))
            r = o[:3] * (1 - o[6:7] / 255 * vis) + o[3:6] * vis
        r = r.permute(1, 2, 0).contiguous(); P.guarda = (ch, r) if pronta else None; return r

    def larga(self, P):
        if hasattr(P, "est"): del P.est; P.guarda = None; [delattr(k, "g") for k in P.cards]; self.niv = self.tqs = self.tfs = self.m = None; self.T.cuda.empty_cache()

    def cena(self, P, t):
        torch = self.T; self.pega(P); dt = 1 / FPS / 1.8; a, b, c = P.cam(t - dt / 2), P.cam(t + dt / 2), P.cam(t); z = W / c[2]; d = math.hypot(b[0] - a[0], b[1] - a[1]) * z + abs(math.log(b[2] / a[2])) * W * .45; n = 1 if d < 2.5 else int(min(11, 3 + d / 5)); r = sum(self.vista(P.cam(t + (k / max(1, n - 1) - .5) * dt) if n > 1 else c, t) for k in range(n)) / n
        for q0, q1, luz, turva in P.escuros:                      # atrás do retrato e do título a cena escurece (e desfoca, no retrato)
            s = lambda v: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., v))); u = s((t - q0 + .1) / .8) * (1 - s((t - q1) / .6) if q1 else 1)
            if u <= 0: continue
            q = r
            if turva: I = torch.nn.functional.interpolate; q = r.permute(2, 0, 1)[None]; q = I(I(q, (H // 12, W // 12), mode="area"), (H, W), mode="bicubic", align_corners=False)[0].permute(1, 2, 0)
            r = r + (q * luz - r) * u
            if turva: break
        r = r * self.vin
        for k in P.cards: r = self.poe(r, k, t)
        return r

    def poe(self, r, k, t):
        torch = self.T; u = (t - k.t) / .55
        if u <= 0 or (k.ate and t >= k.ate + .45): return r
        if k.ponto: k.segue(self.m, t)
        u = min(1., u); e = 1 - (1 - u) ** 3; so = 1 - min(1., max(0., (t - k.ate) / .45)) if k.ate else 1.; g = k.g; h, w = g.shape[:2]; z = 1 + (.0035 * min(12, max(0, t - max(k.t, self.m.ini))) if k.vivo else 0); x0, y0 = k.x - w * z / 2, k.y - h * z / 2 + 16 * (1 - e); xa, xb, ya, yb = max(0, int(x0)), min(W, int(x0 + w * z) + 1), max(0, int(y0)), min(H, int(y0 + h * z) + 1)
        if xb <= xa or yb <= ya: return r
        X = (((torch.arange(xa, xb, device="cuda") + .5 - x0) / z + .5) * (2 / w) - 1)[None].expand(yb - ya, -1); Y = (((torch.arange(ya, yb, device="cuda") + .5 - y0) / z + .5) * (2 / h) - 1)[:, None].expand(-1, xb - xa)
        q = torch.nn.functional.grid_sample(g.permute(2, 0, 1)[None].float(), torch.stack([X, Y], -1)[None], mode="bilinear", padding_mode="border", align_corners=False)[0].permute(1, 2, 0); a = q[..., 3:] / 255 * e * so; r = r.clone(); r[ya:yb, xa:xb] = r[ya:yb, xa:xb] * (1 - a) + q[..., :3] * a; return r

    def nv12(self, r):
        """o quadro já no formato do gravador (brilho inteiro, cor pela metade), feito na placa de vídeo: metade do peso para copiar"""
        torch = self.T
        if not hasattr(self, "_yuv"): self._yuv = torch.tensor([[.2126 * 219 / 255, .7152 * 219 / 255, .0722 * 219 / 255], [-.2126 / 1.8556 * 224 / 255, -.7152 / 1.8556 * 224 / 255, .5 * 224 / 255], [.5 * 224 / 255, -.7152 / 1.5748 * 224 / 255, -.0722 / 1.5748 * 224 / 255]], device="cuda").T
        q = r.float() @ self._yuv; c = (q[0::2, :, 1:] + q[1::2, :, 1:]) / 2; e = torch.cat([c[:, :1], c[:, 1:-1:2]], 1); c = (e + 2 * c[:, 0::2] + c[:, 1::2]) / 4 + 128.5
        return torch.cat([(q[..., 0] + 16.5).to(torch.uint8).view(-1), c.to(torch.uint8).reshape(-1)])

    def passa(self, a, b, u, como):
        """do quadro a para o quadro b; u de 0 a 1"""
        if como == "preto": return a * max(0., 1 - u * 2.2) if u < .5 else b * min(1., (u - .5) * 2.2)
        if como == "folha": return self.vira(a, b, u)
        u = u * u * (3 - 2 * u); return a + (b - a) * u

    def vira(self, a, b, u):
        """a página da frente enrola da direita para a esquerda e mostra a de baixo"""
        torch = self.T; u = u * u * (3 - 2 * u); R = 210.; y = torch.arange(H, device="cuda").float()[:, None]; x = torch.arange(W, device="cuda").float()[None].expand(H, W); f = (W + 160) * (1 - u) - (R + 260) * u + (H / 2 - y) * .16
        d = x - f; r = b * (1 - .62 * torch.exp(-((d - R).clamp(0) / 120)))[..., None]; lin = torch.arange(H, device="cuda")[:, None].expand(H, W); pega = lambda s: a[lin, s.long().clamp(0, W - 1)]
        r = torch.where((d < 0)[..., None], a, r); th = torch.asin((d / R).clamp(0, 1)); s1 = f + R * th; na = (d >= 0) & (d < R); r = torch.where((na & (s1 < W))[..., None], pega(s1) * (.55 + .45 * torch.cos(th))[..., None], r)
        s2 = torch.where(d >= 0, f + R * (math.pi - th), f + R * math.pi - d); v = (d < R) & (s2 < W); luz = torch.where(d >= 0, .62 + .42 * torch.cos(th - .5), .989 - .10 * (1 - torch.exp(d / 160))); verso = torch.tensor([222., 210., 182.], device="cuda") * .9 + pega(s2) * .1; so = torch.exp(-((s2 - W).clamp(0) / 70)) * (d < 0); r = r * (1 - .45 * so * (~v))[..., None]; return torch.where(v[..., None], verso * luz[..., None], r)


# ------------------------------------------------------------------ o filme
class Filme(MS.Video):
    def __init__(self, pasta, direcao="filme.json"):
        MS.MESA = "mesa_cartaz.json"; super().__init__(pasta); E = direcao if isinstance(direcao, dict) else json.load(open(f"{self.V}/{direcao}", encoding="utf-8")); self.E = E; self.tempos(); self.fala.__class__ = Calma; self.pecas.__class__ = Acervo
        for f in sorted(glob.glob(f"{self.V}/img/*/acervo.json")): self.pecas.F = {**json.load(open(f, encoding="utf-8")), **self.pecas.F}
        im = f"{self.V}/imagens.json"; self.pecas.paginas = {k for k, e in json.load(open(im, encoding="utf-8")).items() if isinstance(e, dict) and (e.get("jeito") == "pagina" or e.get("desenho"))} if os.path.exists(im) else set()
        self.pecas.F.update(E.get("fotos", {})); self.pecas.bases = E.get("bases", {}); self.pecas.anos.update(E.get("anos", {})); self.pecas.D = {**self.pecas.D, **{k: E[k] for k in ("capitulos", "papel") if k in E}}; self.ate_cena = E.get("ate", len(self.S) - 1); L = E["planos"]; ts = [self.quando(p["q"], p) for p in L]; self.fim = self.fala.fim(self.ate_cena); self.L = [(p, a, b) for p, a, b in zip(L, ts, ts[1:] + [self.fim])]
        ruim = [f'{L[i]["q"]} ({ts[i]:.1f} s) vem depois de {L[i + 1]["q"]} ({ts[i + 1]:.1f} s)' for i in range(len(ts) - 1) if ts[i] > ts[i + 1]]
        if ruim: raise SystemExit("planos fora de ordem: " + "; ".join(ruim))
        self.caps = [i for i, s in enumerate(self.S) if s["t"] == "chapter"]; self.cc = {}; self.leg = [x for c in range(self.ate_cena + 1) if c not in self.caps for x in self.fala.legendas(c)]; self._p = {}
        self.fontes = [(a, b, s["src"], self.desce(a, b, s["src"])) for c, s in enumerate(self.S[:self.ate_cena + 1]) if s.get("src") for a, b in [(self.fala.ini(c) + .5, self.fala.fim(c) - .15)]] if E.get("fontes", True) else []

    def desce(self, x0, x1, s):
        """quantos pixels a linha da fonte desce para não encostar na tarja, quando a tarja de alguma imagem da cena é comprida"""
        ks = {k for p, a, b in self.L if a < x1 and b > x0 for k in [p.get("peca", {}).get("doc"), *(c["foto"] for c in p.get("cards", []))] if k}; return 14 if any(c["credito"] and 64 + TIP.etiqueta_larg(c["ano"], c["cap"], c["credito"], c["oque"]) > W - 48 - TIP.fonte_larg(s) for c in map(self.pecas.credito, ks)) else 0

    def tempos(self):
        """os tempos das palavras, com as cenas em que o reconhecimento tropeçou medidas de novo (tempos.py)"""
        import dinamico, tempos
        from comum import work_dir
        wav = f"{work_dir(self.slug)}/narr.wav"; wav = wav if os.path.exists(wav) else self.som; self.fala = MS.Fala(self.P, tempos.corrige(self.WD, wav, self.P, dinamico.palavras(self.WD, self.slug, "", wav, self.P)))

    def quando(self, q, p):
        if isinstance(q, list): return self.fala.achar(q[0], q[1]) + (q[2] if len(q) > 2 else 0)
        return self.fala.achar(p["q"][0], q)

    def plano(self, i):
        if i not in self._p: p, a, b = self.L[i]; self._p[i] = "cap" if "capitulo" in p else Plano(self, p, a, b)
        return self._p[i]

    def cru(self, tela, i, t):
        P = self.plano(i)
        if P == "cap":
            if i not in self.cc: s = self.S[self.L[i][0]["capitulo"]]; self.cc[i] = tela.T.from_numpy(TIP.capitulo(self.pecas, MS.Papel, s, self.pecas.D.get("capitulos", {}).get(s["num"]), W, H).img.copy()).cuda().float()
            return self.cc[i]
        return tela.cena(P, t)

    def tarja(self, P, a, b, dur):
        """[(de, até, crédito)] da imagem que está em evidência"""
        C = [(a, P.cr)] + sorted([(k.t, k.cred) for k in P.cards if k.cred] + [(k.ate, P.cr) for k in P.cards if k.cred and k.ate], key=lambda x: x[0]); at = max(a + dur * .5, 0); C = [(max(x, at), self.cabe(P, c)) for x, c in C if c and c["credito"]]; return [(x, C[j + 1][0] if j + 1 < len(C) else b + 9, c) for j, (x, c) in enumerate(C)]

    @staticmethod
    def rotulo(P):
        """onde começa, na tela, o rótulo do canto direito do quadro ("OS PRIMEIROS ROMANCES"); sem rótulo, a tela inteira"""
        T = [y for v in P.d.get("peca", {}).values() if isinstance(v, list) for y in v if isinstance(y, list) and len(y) > 3 and y[0] == "txt" and y[1] == 1736]; f = TIP.tipo("mono", 200); b = f.getbbox("H"); return min([1736 - f.getlength(y[3]) * y[4] / (b[3] - b[1]) for y in T], default=W)

    def cabe(self, P, c):
        """a tarja que encostaria no rótulo do quadro perde o "/ Wikimedia Commons" (o endereço completo vai no comentário fixado); a licença fica"""
        return {**c, "credito": c["credito"].replace(" / Wikimedia Commons", "")} if 60 + TIP.etiqueta_larg(c["ano"], c["cap"], c["credito"], c["oque"]) > self.rotulo(P) else c

    def quadro(self, tela, t, n):
        i = max(0, sum(a <= t + 1e-6 for _, a, _ in self.L) - 1); p, a, b = self.L[i]
        for k in [k for k in self._p if k < i - 1]:
            if self._p[k] != "cap": tela.larga(self._p[k])
            del self._p[k]
        r = self.cru(tela, i, t); tr = p.get("trans", "corte"); dur = p.get("dur", {"fusao": .9, "preto": .9, "folha": 1.1}.get(tr, 0)); u = (t - a) / dur if dur else 1
        if i and u < 1: r = tela.passa(self.cru(tela, i - 1, t), r, max(0, u), tr)
        elif i - 1 in self._p:
            if self._p[i - 1] != "cap": tela.larga(self._p[i - 1])
            del self._p[i - 1]
        P = self.plano(i)
        if P != "cap":
            r = r + tela.gr[n % 10][..., None]
            for x0, x1, k in reversed(self.tarja(P, a, b, dur)):
                if x0 <= t: r = tela._sobre(r, ("c", k["ano"], k["cap"], k["credito"], False, k["oque"]), min(1, (t - x0) / .35, (x1 - t) / .2)); break
        for x0, x1, s, dy in self.fontes:
            if x0 <= t < x1: r = tela._sobre(r, ("f", s, dy), min(1, (t - x0) / .35, (x1 - t) / .2))
        for x0, x1, s in self.leg:
            if x0 <= t < x1: r = tela._sobre(r, ("l", s), min(1, (t - x0) / .1 + .25, (x1 - t) / .08))
        return tela._sobre(r, ("s",), 1.).clamp(0, 255).to(tela.T.uint8)

    def tela(self): t = Tela(); t.m = None; p = self.pecas; t.__class__._sobre = lambda s, r, k, al: _sobre(s, r, k, al, p); return t

    def folha(self, ts, saida, col=5):
        tela = self.tela(); fs = []
        for t in sorted(ts): f = cv2.resize(self.quadro(tela, t, int(t * FPS)).cpu().numpy(), (768, 432), interpolation=cv2.INTER_AREA); cv2.putText(f, f"{t:.1f}", (700, 424), 0, .5, (255, 200, 60), 1, cv2.LINE_AA); fs.append(f)
        while len(fs) % col: fs.append(np.zeros_like(fs[0]))
        cv2.imwrite(saida, np.vstack([np.hstack(fs[i:i + col]) for i in range(0, len(fs), col)])[..., ::-1], [1, 88])

    def monta(self, de=0., ate=None, out=None, mudo=False):
        tela = self.tela(); out = out or f"{self.WD}/filme.mp4"; f0, f1 = round(de * FPS), round((ate or self.fim) * FPS); t0 = time.time(); som = [] if mudo else ["-ss", f"{f0 / FPS}", "-t", f"{(f1 - f0) / FPS}", "-i", self.som, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "224k"]; p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "nv12", "-color_range", "tv", "-colorspace", "bt709", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *som, "-c:v", "h264_nvenc", *GRAVA, "-g", "60", "-pix_fmt", "nv12", "-color_range", "tv", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", out + ".parte.mp4"], stdin=subprocess.PIPE)
        for n in range(f0, f1):
            p.stdin.write(memoryview(tela.nv12(self.quadro(tela, n / FPS, n)).cpu().numpy()))
            if n % 300 == 0: print(f"{os.path.basename(out)[:8]} {n - f0}/{f1 - f0} quadros, {time.time() - t0:.0f} s", flush=True)
        p.stdin.close()
        if p.wait(): raise SystemExit("o ffmpeg falhou")
        os.replace(out + ".parte.mp4", out); print("pronto:", out, f"{time.time() - t0:.0f} s", flush=True)

    def pedacos(self, alvo=60.):
        """[(de, até, assinatura)]: o filme em pedaços de uns 60 s, cortados em cortes secos. A assinatura muda se mudar qualquer coisa que aparece no pedaço"""
        import cores
        le = lambda x: open(f"{AQUI}/{x}.py", encoding="utf-8").read(); eu = le("filme"); cod = hashlib.sha1("".join([eu.split("    def pedacos(")[0], eu.split("\ndef _sobre(")[-1].split("\nif __name__")[0], le("mesa"), le("tipografia")]).encode()).hexdigest(); secos = [round(a * FPS) / FPS for p, a, _ in self.L[1:] if p.get("trans", "corte") == "corte"]; C = [0.]
        while self.fim - C[-1] > alvo * 1.5 and (v := [x for x in secos if x - C[-1] >= alvo * .5 and self.fim - x >= alvo * .4]): C.append(min(v, key=lambda x: abs(x - C[-1] - alvo)))
        C.append(self.fim); P = []
        for a, b in zip(C, C[1:]):
            L = [(p, x, y) for p, x, y in self.L if x < b - 1e-6 and y > a + 1e-6]; tx = json.dumps([p for p, _, _ in L], ensure_ascii=False); im = sorted({k for k in _palavras([p for p, _, _ in L]) if k in self.pecas.F}); caps = [self.S[p["capitulo"]] for p, _, _ in L if "capitulo" in p]
            fichas = [(k, self.pecas.credito(k), self.pecas.bases.get(k), os.path.getsize(self.pecas.arquivo(k))) for k in im]; quando = [[round(self.quando(k["q"], p), 3) if "q" in k else 0 for x in ("cards", "placas", "sobre") for k in p.get(x, [])] + [round(t, 3) for t in (x, y)] for p, x, y in L]
            P.append((a, b, hashlib.sha1(json.dumps([cod + cores.marca(), tx, quando, fichas, caps, self.pecas.D.get("capitulos"), [x for x in self.leg if x[0] < b and x[1] > a], [x for x in self.fontes if x[0] < b and x[1] > a], a, b], ensure_ascii=False, default=str).encode()).hexdigest()[:16]))
        return P

    def tudo(self, pasta, direcao, out=None):
        """o filme inteiro: três pedaços por vez, colados sem recomprimir, com o som do vídeo longo. Pedaço que não mudou é aproveitado"""
        out = out or f"{self.WD}/filme.mp4"; t0 = time.time(); d = f"{self.WD}/pedacos"; os.makedirs(d, exist_ok=True); P = [(a, b, f"{d}/{h}.mp4") for a, b, h in self.pedacos()]; falta = [x for x in P if not os.path.exists(x[2])]; fila = [[] for _ in range(JUNTOS)]; print(f"{len(P)} pedaços, {len(P) - len(falta)} já prontos, {round(sum(b - a for a, b, _ in falta) * FPS)} quadros para desenhar", flush=True)
        for x in sorted(falta, key=lambda x: x[0] - x[1]): min(fila, key=lambda f: sum(b - a for a, b, _ in f)).append(x)
        proc = []
        for k, f in enumerate(fila):
            if f: json.dump(sorted(f), open(f"{d}/fila{k}.json", "w")); proc.append(subprocess.Popen([sys.executable, "-X", "utf8", os.path.abspath(__file__), pasta, "--direcao", direcao, "--fila", f"{d}/fila{k}.json"]))
        if any([p.wait() for p in proc]): raise SystemExit("um dos pedaços falhou")
        open(out + ".txt", "w", encoding="utf-8").write("".join(f"file '{d}/{os.path.basename(x)}'\n" for _, _, x in P)); todo = self.ate_cena == len(self.S) - 1; som = ["-c:a", "copy"] if todo else ["-t", str(self.fim), "-c:a", "aac", "-b:a", "224k"]
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-i", self.som, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *som, "-movflags", "+faststart", out + ".parte.mp4"], check=True); os.replace(out + ".parte.mp4", out); os.remove(out + ".txt"); usa = {os.path.basename(x) for _, _, x in P}; [os.remove(f"{d}/{x}") for x in os.listdir(d) if x not in usa]; print(f"pronto: {out}, {self.fim:.1f} s de vídeo em {time.time() - t0:.0f} s", flush=True)

    # ---------- conferência
    def confere(self):
        """[(gravidade, segundo, defeito)] do que daria errado na tela; gravidade 2 = tem de mudar, 1 = olhar"""
        import olhar
        vi = json.load(open(f"{self.V}/img/olhar.json", encoding="utf-8")) if os.path.exists(f"{self.V}/img/olhar.json") else {}; vistos = {}; rostos = lambda k, im: vistos.setdefault(k, vi[k]["rostos"] if k in vi and vi[k].get("tam") == os.path.getsize(self.pecas.arquivo(k)) and vi[k].get("rec") == (self.pecas.bases.get(k) or {}).get("recorte") else olhar.rostos(im)) if k not in vistos else vistos[k]
        R = []; usos = {}; T_ = {}
        for i, (p, a, b) in enumerate(self.L):
            if "capitulo" in p: continue
            P = Plano(self, p, a, b, True); d = p["peca"]; dur = p.get("dur", .9) if p.get("trans", "corte") != "corte" else 0; diz = lambda g, s: R.append((g, a, f"cena {p['q'][0]}: {s}"))
            ev = sorted([a, b] + [k.t for k in P.cards if a < k.t < b] + [k[0] for k in P.K[1:-1] if a < k[0] < b]); v = max(y - x for x, y in zip(ev, ev[1:]))
            if v > 9.6: diz(1, f"{v:.1f} s sem nada novo na tela")
            if b - a < 1.7: diz(1, f"plano de só {b - a:.1f} s")
            if d.get("doc"):
                k = d["doc"]; im = self.pecas.imagem(k); r = d.get("recorte", [0, 0, 1, 1]); sw = im.shape[1] * (r[2] - r[0]); z = W / (min(q[1][2] for q in P.K) / P.w * sw); turvo = P.escuros and P.escuros[0][0] <= a and P.escuros[0][3]
                if z > 2.3 and not turvo: diz(2 if z > 3.2 else 1, f'"{k}" ampliada {z:.1f}x (fica borrada)')
                elif not turvo and (nt := vi.get(k, {}).get("nit", 1)) <= .35 and z / nt > 3.4: diz(2 if z / nt > 4.5 else 1, f'"{k}" é uma foto pequena que alguém esticou: aparece {z / nt:.1f}x maior (fica borrada)')
                if not turvo: usos.setdefault(k, []).append((a, b))
                for t in np.linspace(a + min(1, dur), max(a + min(1, dur), b - .1), 3):
                    c = P.cam(t); s = W / c[2]
                    for x, y, w, h, ok in rostos(k, im):
                        x0, y0, x1, y1 = ((v - o) * s + e for v, o, e in (((x - r[0]) / (r[2] - r[0]) * P.w, c[0], W / 2), ((y - r[1]) / (r[3] - r[1]) * P.h, c[1], H / 2), ((x + w - r[0]) / (r[2] - r[0]) * P.w, c[0], W / 2), ((y + h - r[1]) / (r[3] - r[1]) * P.h, c[1], H / 2)))
                        if y1 - y0 < 95 or turvo: continue
                        den = max(0, min(W, x1) - max(0, x0)) * max(0, min(H, y1) - max(0, y0)) / ((x1 - x0) * (y1 - y0))
                        if .12 < den < .86: T_[(i, "corta")] = (1, a, f'cena {p["q"][0]}: "{k}" corta um rosto na borda')
                        elif den > .5 and y0 < 150 and x0 < 700 and y1 < 260: T_[(i, "tarja")] = (1, a, f'cena {p["q"][0]}: a tarja cobre um rosto em "{k}"')
            for c in [P.cr] + [k.cred for k in P.cards if isinstance(k, Card)]:
                if c is not None and not c["credito"]: diz(2, f'imagem sem crédito ({c["cap"] or "?"})')
            for k in P.cards:
                if isinstance(k, Card) and k.amplia > 2.2: diz(1, f'retrato "{k.d["foto"]}" ampliado {k.amplia:.1f}x')
            cx = [(k, *k.caixa()) for k in P.cards]; tj = [(x0, x1, 44, 34, 60 + TIP.etiqueta_larg(c["ano"], c["cap"], c["credito"], c["oque"]), 152) for x0, x1, c in self.tarja(P, a, b, dur)]
            if any(u1 > self.rotulo(P) for *_, u1, _ in tj): diz(2, "a tarja encosta no rótulo do quadro")
            if any(u1 > 1750 for *_, u1, _ in tj): diz(2, "tarja comprida demais: chega no selo PD (encurte a legenda da imagem)")
            for n, (k, x0, y0, x1, y1) in enumerate(cx):
                t0, t1 = max(a, k.t), min(b, k.ate or b); toca = lambda u0, v0, u1, v1, f=6: min(x1, u1) - max(x0, u0) > f and min(y1, v1) - max(y0, v0) > f; nome = k.d.get("foto") or k.d.get("faixa") or k.d.get("data") or (k.d.get("aspas") or k.d.get("titulo"))[:24]
                if x0 < 20 or y0 < 20 or x1 > W - 20 or y1 > H - 20: diz(2, f'"{nome}" sai da tela')
                if toca(1764, 40, 1872, 124): diz(2, f'"{nome}" cobre o selo PD')
                if any(toca(u0, v0, u1, v1) and s0 < t1 and s1 > t0 for s0, s1, u0, v0, u1, v1 in tj): diz(2, f'"{nome}" encosta na tarja da foto')
                if any(toca(1872 - TIP.fonte_larg(s), 136 + dy, 1872, 170 + dy) and s0 < t1 and s1 > t0 for s0, s1, s, dy in self.fontes): diz(2, f'"{nome}" encosta na fonte do fato')
                for s0, s1, s in self.leg:
                    ls = s.split("\n"); lw = max(TIP.tipo("mono", 40).getlength(x) for x in ls) / 2 + 26
                    if s0 < t1 - .1 and s1 > t0 + .1 and toca(W / 2 - lw, H - 46 - len(ls) * 54 - 22, W / 2 + lw, H - 46): diz(2, f'"{nome}" encosta na legenda "{ls[0][:28]}"'); break
                for m, u0, v0, u1, v1 in cx[n + 1:]:
                    if isinstance(k, Card) and isinstance(m, Placa) and (min(x1, u1) - max(x0, u0)) * (min(y1, v1) - max(y0, v0)) < .30 * (x1 - x0) * (y1 - y0): continue      # a placa sobre a beirada do retrato é de propósito
                    if toca(u0, v0, u1, v1, 10) and max(k.t, m.t) < min(k.ate or b, m.ate or b): diz(2, f'"{nome}" e "{m.d.get("foto") or m.d.get("faixa") or m.d.get("data") or "texto"}" se cobrem')
            legs = [(s0, s1, W / 2 - lw, H - 46 - len(ls) * 54 - 22, W / 2 + lw, H - 46) for s0, s1, s in self.leg if s0 < b and s1 > a for ls in [s.split("\n")] for lw in [max(TIP.tipo("mono", 40).getlength(x) for x in ls) / 2 + 26]]; tapa = [*tj, *legs, (a, b, 1764, 40, 1872, 124), *[(s0, s1, 1872 - TIP.fonte_larg(s), 136 + dy, 1872, 170 + dy) for s0, s1, s, dy in self.fontes], *[(max(a, k.t), min(b, k.ate or b), x0, y0, x1, y1) for k, x0, y0, x1, y1 in cx]]
            for m in [m for m in d.get("lapis", []) if m[0] == "marca" and isinstance(m[1], list)]:      # o trecho grifado tem de estar à vista, sem nada por cima, na hora em que a voz fala dele
                o = m[4] if len(m) > 4 else {}; c_ = o.get("c", d.get("c", p["q"][0])); q0 = self.fala.achar(c_, m[2]) - .1; q1 = max(q0 + .5, self.fala.achar(c_, m[3]) + o.get("mais", .3)); ac, tot = 0, sum(r[2] - r[0] for r in m[1])
                if q0 > b - .3: diz(1, f'"{d["doc"]}": o trecho grifado em "{m[2]}" só é dito depois do plano'); continue
                for r in m[1]:
                    ac += r[2] - r[0]; t = min(max(q0 + (q1 - q0) * ac / tot, a + dur + .05), b - .08); v = P.cam(t); s = W / v[2]; X, Y = np.meshgrid(((np.linspace(r[0], r[2], 60)) * P.w - v[0]) * s + W / 2, (np.linspace(r[1] * .85 + r[3] * .15, r[1] * .15 + r[3] * .85, 6) * P.h - v[1]) * s + H / 2); ve = (X > 0) & (X < W) & (Y > 0) & (Y < H); fora = 1 - ve.mean()
                    for s0, s1, u0, v0, u1, v1 in tapa: ve &= ~((X > u0) & (X < u1) & (Y > v0) & (Y < v1)) if s0 <= t <= s1 else True
                    if ve.mean() < .82: diz(2, f'"{d["doc"]}": o trecho grifado em "{m[2]}" fica {"fora da tela" if fora > .18 else "coberto"} quando a voz fala dele ({ve.mean():.0%} à vista)'); break
        for k, v in usos.items():
            j = [v[0]]                                            # planos seguidos da mesma foto contam como um uso
            for x in v[1:]: j = j[:-1] + [(j[-1][0], x[1])] if x[0] - j[-1][1] < .5 else j + [x]
            for x, y in zip(j, j[1:]):
                if y[0] - x[1] < 40: R.append((1, y[0], f'"{k}" volta só {y[0] - x[1]:.0f} s depois'))
            if len(j) > 3: R.append((1, j[3][0], f'"{k}" aparece {len(j)} vezes'))
            s = max(y - x for x, y in j)
            if s > 13: R.append((1, j[0][0], f'"{k}" fica {s:.0f} s seguidos na tela'))
        return sorted(R + list(T_.values()), key=lambda x: (-x[0], x[1]))


def _palavras(x):
    """todos os textos dentro de um plano (para achar as imagens que ele usa)"""
    if isinstance(x, str): yield x
    elif isinstance(x, (list, dict)):
        for y in (x.values() if isinstance(x, dict) else x): yield from _palavras(y)


def _sobre(s, r, k, al, pc):
    if al <= 0: return r
    if k not in s.capas: im, y = (TIP.selo(W) if k[0] == "s" else TIP.fonte(k[1], W) if k[0] == "f" else TIP.legenda(k[1], W, H) if k[0] == "l" else TIP.etiqueta(*k[1:5], W, H, pc.papel_base(), *k[5:])); s.capas[k] = (s.T.from_numpy(np.array(im)).cuda().float(), y + (k[2] if k[0] == "f" else 0))
    g, y = s.capas[k]; h = g.shape[0]; a = g[..., 3:] / 255 * al; r = r.clone(); r[y:y + h] = r[y:y + h] * (1 - a) + g[..., :3] * a; return r


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    import cores; cores.entra(__file__)                       # vídeo com kit de cores
    a = sys.argv[1:]; op = lambda k, v=None: a[a.index(k) + 1] if k in a else v; dire = op("--direcao", "filme.json"); F = Filme(a[0], dire)
    if "--folha" in a: F.folha([x for p, i, f in F.L for x in ([i + .3] if "capitulo" in p else [i + min(1.2, (f - i) * .3), (i + f) / 2, f - .15])], op("--saida", "folha.jpg"), 6)
    elif "--quadros" in a: F.folha([float(x) for x in op("--quadros").split(",")], op("--saida", "folha.jpg"), 4)
    elif "--confere" in a: R = F.confere(); print(*[f'{"!!" if g > 1 else " ."} {int(t // 60)}:{t % 60:04.1f}  {s}' for g, t, s in R], f"{len(F.L)} planos, {sum(g > 1 for g, _, _ in R)} defeitos e {sum(g == 1 for g, _, _ in R)} avisos", sep="\n"); sys.exit(any(g > 1 for g, _, _ in R))
    elif "--fila" in a: [F.monta(x, y, o, True) for x, y, o in json.load(open(op("--fila")))]
    elif "--de" in a or "--ate" in a: F.monta(float(op("--de", 0)), float(op("--ate")) if "--ate" in a else None, op("--saida"), "--mudo" in a)
    else: F.tudo(a[0], dire, op("--saida"))
