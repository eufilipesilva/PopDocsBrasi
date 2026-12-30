"""Short de pergunta: a pergunta, alguns segundos para pensar e a resposta. Usado pelo semana.py quando o Short tem "pergunta_resposta" no semana.json:

  "pergunta_resposta": {"pensa": 3, "titulo": ["TIM MAIA ESCONDEU", "O PRÓPRIO NOME AQUI"], "palavra": "SEROMA", "soma": "SE + RO + MA",
                        "partes": [["SE", "BASTIÃO", "Sebastião"], ...]      começo em dourado, resto em creme, palavra da voz em que a linha entra
                        "soma_em": "Junte", "fotos": [["tim_1972", x, y, largura, desce], [...]], "fonte": "BBC News Brasil, 2025"}

A voz é a do canal: "abre" é a pergunta e a primeira fala de "voz" é a resposta. A chamada para o canal fica escrita, sem voz."""
import cv2, numpy as np
from PIL import Image, ImageDraw
import tipografia as TIP


class Pergunta:
    def __init__(self, X, c):
        import semana as S
        self.S, self.X, self.c = S, X, c; d = c.d["pergunta_resposta"]; R = 48000; limpa = lambda w: S.norm(w)
        def fala(v):
            s, ws = X.ouve(X.texto(v)[0]); a = max(0, ws[0][0] - .05); b = min(len(s) / R, ws[-1][1] + .22); s = s[int(a * R):int(b * R)].copy(); s[-2400:] *= np.linspace(1, 0, 2400); return s, [(x - a, y - a, w) for x, y, w in ws]
        s1, w1 = fala(["diz", c.d["abre"]["diz"]]); s2, w2 = fala(c.d["voz"][0]); self.T1 = len(s1) / R + .15; self.pensa = d.get("pensa", 3.); self.T2 = self.T1 + self.pensa; self.TF = self.T2 + len(s2) / R; c.dur = self.TF + 2.6
        c.som = np.zeros(int(c.dur * R), np.float32); c.som[:len(s1)] = s1; a = int(self.T2 * R); c.som[a:a + len(s2)] = s2
        hora = lambda q: self.T2 + next(x for x, _, w in w2 if limpa(w) == limpa(q)) - .06
        self.TS = [hora(p[2]) for p in d["partes"]]; self.TJ = hora(d["soma_em"]); ks = [f[0] for f in d["fotos"]]; c.usadas = list(dict.fromkeys(ks))
        c.sobe = f",volume='1+4*min(1,max(0,min((t-{self.T1:.2f})/0.6,({self.T2:.2f}-t)/0.4)))':eval=frame"          # a música cresce enquanto a pessoa pensa
        self.F = [self.foto(*f) for f in d["fotos"]]; self.P1 = self.titulo(d["titulo"], 84); self.FX = self.faixa(d["palavra"], 230, 850); self.NUM = [self.titulo([str(n)], 120, TIP.OURO) for n in range(int(self.pensa) + 2)]
        self.NS = [self.nome(p[0], p[1]) for p in d["partes"]]; self.FP = self.faixa(d["soma"], 120, 780); self.FIM = self.titulo(["O dossiê completo está no canal PopDocsBrasil"], 40)
        self.TAR = [S.tarja_img(X.pc.credito(k)) for k in ks]; self.FO = S.fonte_img(d["fonte"])
        s = Image.new("RGBA", (108, 84), (*TIP.PRETO, 205)); D = ImageDraw.Draw(s); D.rectangle([0, 0, 107, 83], outline=(*TIP.CREME, 255), width=5); D.text((54, 41), "PD", font=TIP.tipo("titulo", 50), fill=(*TIP.CREME, 255), anchor="mm"); self.selo = np.asarray(s).astype(np.float32)

    def foto(self, k, x, y, larg, desce):
        """recorte com esta largura de origem, 1080 x 1300, que some no preto"""
        import os; W, H = self.S.W, self.S.H; f = next(f"{self.X.V}/img/acervo/{k}{e}" for e in (".jpg", ".png", ".jpeg") if os.path.exists(f"{self.X.V}/img/acervo/{k}{e}"))
        m = cv2.cvtColor(cv2.imdecode(np.fromfile(f, np.uint8), 1), cv2.COLOR_BGR2RGB); h = int(larg * 1300 / W); m = cv2.resize(m[y:y + h, x:x + larg], (W, 1300), interpolation=cv2.INTER_AREA if larg > W else cv2.INTER_CUBIC)
        m = TIP.grade(m.astype(np.float32)); v = np.arange(1300, dtype=np.float32); u = (np.clip((v - 620) / 480, 0, 1) ** 1.2)[:, None, None]; c = (1 - .5 * np.clip((330 - v) / 330, 0, 1))[:, None, None]
        m = np.concatenate([np.repeat(m[:1], desce, 0), m[:1300 - desce]]); c = c * (np.clip((v - 60) / (desce + 40), 0, 1)[:, None, None] if desce > 150 else 1.)
        q = np.zeros((H, W, 3), np.float32) + np.array(TIP.PRETO, np.float32); q[:1300] = m * c * (1 - u) + q[:1300] * u; return np.clip(q, 0, 255).astype(np.uint8)

    def folha(self, h, faz, g=2):
        W = self.S.W; im = Image.new("RGBA", (W * g, h * g), (0, 0, 0, 0)); faz(im, ImageDraw.Draw(im), g); return np.asarray(im.resize((W, h), Image.LANCZOS)).astype(np.float32)

    def titulo(self, ls, tam, cor=TIP.CREME):
        def f(im, D, g):
            t = TIP.tipo("titulo", tam * g)
            for i, l in enumerate(ls): D.text((self.S.CX * g, (tam * .75 + i * tam * 1.22) * g), l, font=t, fill=(*cor, 255), anchor="mm")
        return self.folha(int(tam * 1.25 * len(ls)) + 20, f)

    def faixa(self, s, tam, larg):
        CX = self.S.CX
        def f(im, D, g):
            t = TIP.tipo("titulo", tam * g); D.rectangle([(CX - larg / 2) * g, 40 * g, (CX + larg / 2) * g, (40 + tam * 1.12) * g], fill=(*TIP.OURO, 255)); D.text((CX * g, (40 + tam * .56) * g), s, font=t, fill=(*TIP.PRETO, 255), anchor="mm"); im.paste(im.rotate(1.4, center=(CX * g, (40 + tam * .56) * g), resample=Image.BICUBIC))
        return self.folha(int(tam * 1.12) + 80, f)

    def nome(self, p, q):
        def f(im, D, g): t = TIP.tipo("titulo", 122 * g); D.text((150 * g, 80 * g), p, font=t, fill=(*TIP.OURO, 255), anchor="lm"); D.text((150 * g + t.getlength(p), 80 * g), q, font=t, fill=(*TIP.CREME, 255), anchor="lm")
        return self.folha(160, f)

    def quadro(self, t):
        S, W, H = self.S, self.S.W, self.S.H; b = t >= self.T2; q = self.F[int(b)]; z = 1 + .0035 * (t - self.T2 if b else t); q = cv2.warpAffine(q, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 500 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        def entra(r, y, t0): u = 1 - (1 - min(1, max(0, (t - t0) / .22))) ** 3; S.cola(q, r, 0, y + 18 * (1 - u), u)
        if not b:
            S.cola(q, self.P1, 0, 870); S.cola(q, self.FX, 0, 1060)
            if t >= self.T1:
                r = self.T2 - t; x0, x1, y = 75, 780, 1475; cv2.rectangle(q, (x0, y - 9), (x1, y + 9), (62, 54, 42), -1); cv2.rectangle(q, (x0, y - 9), (int(x0 + (x1 - x0) * r / self.pensa), y + 9), TIP.OURO, -1); S.cola(q, self.NUM[int(np.ceil(r - 1e-6))], 860 - S.CX, y - 90)
        else:
            for n, r in enumerate(self.NS): entra(r, 830 + 142 * n, self.TS[n])
            entra(self.FP, 1262, self.TJ)
            if t > self.TF: entra(self.FIM, 1560, self.TF)
            else: S.cola(q, self.FO, S.CX - self.FO.shape[1] / 2, 1520)
        S.cola(q, self.TAR[int(b)], 40, S.TOPO); S.cola(q, self.selo, W - 156, S.TOPO + 10); return q
