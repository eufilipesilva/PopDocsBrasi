"""Semana: os 7 Shorts de um dossiê, um por dia, tirados do que já existe. Não gasta crédito de voz.

uso:  python motor/semana.py videos/<slug> --propor       escreve o rascunho videos/<slug>/semana.json: os Shorts do roteiro.py e, até completar 7, os melhores capítulos do vídeo longo
      python motor/semana.py videos/<slug>                 confere tudo e monta uma folha com os quadros de cada Short (previas/semana-<nome>.jpg)
      python motor/semana.py videos/<slug> --voz           grava as frases novas de abertura (gasta crédito, uma vez cada)
      python motor/semana.py videos/<slug> --final         os vídeos, as capas, os textos para publicar e o calendário (saidas/semana/)
                                                          Short que não mudou desde a última gravação é aproveitado; --tudo grava todos de novo
      python motor/semana.py videos/<slug> --marca         diz que os vídeos que já estão em saidas/semana/ são os da direção de agora, sem gravar
      ... tochas virada                                    só estes            --quadros 0,2.5   estes instantes, em tamanho maior

semana.json: {"assunto", "comeca": "2026-12-27", "chamada": [...], "shorts": [...]}. Cada Short só precisa disto:
  nome      tochas
  voz       lista de trechos já gravados: ["tochas", 0] = parte 0 do Short "tochas" do roteiro;  ["longo", 13] = cena 13 do vídeo longo;
            ["longo", 13, "O número", "inscritos"] = da primeira à última destas palavras
  capa      {"foto", "titulo": "A CORRIDA|DAS TOCHAS", "faixa", "foco"}      yt [títulos]   desc   tags
  reserva   (uma vez, para a semana toda, ou num Short só) imagens que servem para qualquer frase do assunto; sem isto o motor usa as mais repetidas nos Shorts do roteiro
  focos     (para a semana toda) {chave: [x, y]}: onde está o assunto da imagem, de 0 a 1, quando o motor não acerta sozinho
  papel     (para a semana toda) [chaves]: fotos que em tela cheia perdem o assunto (gente deitada, cabeça na tarja) e aparecem inteiras, num cartão
            "#1973|ÚLTIMA NOITE" no lugar da imagem = cartão com o número ou a data, para quando não há foto da época
  epocas    (por Short, só para corrigir) {"Naquele tempo": 1968}: de que ano a voz fala daí em diante; 0 = de nenhum. Sem isto, valem os anos que ela diz
  legenda   (para a semana toda) "acesa" = chapa preta e a palavra dita em dourado; "faixa" = letra solta e a palavra dita na faixa dourada
  ritmo     (para a semana toda) 1.06 = voz 6% mais rápida, sem mudar o tom      corta (por Short) ["frase inteira", ...] que sai do áudio já gravado
  desce     (para a semana toda) {chave: 240}: na abertura, baixa a imagem tantos pixels para a tarja não cobrir o rosto
  fotos     (só para corrigir) {"chegou a correr": "paulista_1920"}: a imagem que entra quando a voz diz estas palavras; duas chaves separadas por + dividem a tela
            "@mapa Mossoró|1927" no lugar da imagem = infográfico animado (tipos e exemplos no começo do graficos.py). A legenda já escreve a fala: o gráfico mostra outra coisa
  ajusta    (escrito pela Ilha de edição) {"chegou a correr": {...}}: o que foi mexido à mão na cena em que a voz diz estas palavras
              cam [[x, y, largura], [x, y, largura]] = começo e fim do enquadramento (cam2: a imagem de baixo da tela dividida); modo "cheia" ou "papel"; x, y, w, giro, recorte = o cartão
              placa {faixa, tx, x, y, alt} ou 0 (sem nome); troca "corte", "empurra", "sobe", "volta", "mergulha" ou "faixa" = como a tela muda. Num soco e na capa: "cam"; num soco: "y" do texto
Quando o Short já está no roteiro.py, capa, títulos, descrição e tags vêm de lá e podem faltar aqui.

O MOTOR FAZ SOZINHO: mede as palavras, corta as pausas, escolhe a imagem de cada frase (as mesmas palavras de chamada do imagens.json), enquadra em pé sem cortar
rosto, grifa documento, põe folhinha de data, legenda, ano, crédito e fonte do fato, longe dos botões do YouTube, do Instagram e do TikTok.
MARCA: preto, creme e dourado, Oswald, selo PD. A faixa dourada inclinada corta a tela: divide duas imagens e abre cada parte nova da história.
"""
import datetime, difflib, hashlib, json, math, os, re, subprocess, sys, types
import cv2, numpy as np
from PIL import Image, ImageDraw
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cores; cores.entra(__file__)                          # vídeo com kit de cores
import filme as FM, graficos as GR, tipografia as TIP
from comum import achar_narracao, chave_narracao, le_voz, work_dir
from diretor import MES, Diretor, norm
W, H, FPS = 1080, 1920, 30
TOPO, LEG, CX, LARG = 176, 1372, 500, 850      # alto da tarja; meio da legenda; centro e largura do texto (os botões ficam à direita e embaixo)
DIV, INC = 815, 62                             # onde a faixa divide a tela e quantos pixels ela sobe da esquerda para a direita
FRACAS = set("a o as os um uma de da do das dos e em no na nos nas ao aos à às por para com que se foi era são é não mais até sem sua seu ele ela dele dela isso esse essa este esta quem como já só mas ou".split())
J = lambda f, p=None: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else p
forte = lambda w: len(norm(w)) > 3 and w.lower().strip('.,:;?!"“”') not in FRACAS
chave = lambda f: f if isinstance(f, str) else f.get("foto")      # nos dossiês mais velhos a foto do Short é só o nome
suave = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1., max(0., u)))


FOLGA = 12                                     # quantos anos a foto pode estar longe da época de que a voz fala
def anos_de(t):
    """os anos ditos num trecho: em 1973, anos 20, hoje"""
    L = [int(x) for x in re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", t)] + [1900 + int(x) + 5 for x in re.findall(r"\banos (\d0)\b", t)]
    return L or ([datetime.date.today().year] if re.search(r"\b(hoje|atualmente|agora em dia)\b", t.lower()) else [])


def desce(q, n):
    """baixa a imagem n pixels para a tarja não cobrir um rosto; o alto se funde no preto"""
    if not n: return q
    r = np.empty_like(q); r[:] = TIP.PRETO; f = np.clip(np.arange(H - n) / 190, 0, 1)[:, None, None] ** 1.4; r[n:] = (q[:H - n] * f + r[n:] * (1 - f)).astype(np.uint8); return r


def ouvinte(nome):
    """reconhecimento de fala na placa de vídeo quando há memória livre (muito mais rápido); senão, no processador"""
    from faster_whisper import WhisperModel
    try:
        import torch
        if torch.cuda.is_available() and torch.cuda.mem_get_info()[0] > (1.2e9 if nome == "small" else 2.6e9): return WhisperModel(nome, device="cuda", compute_type="int8_float16")
    except Exception as e: print(f"   voz no processador: {str(e)[:80]}", flush=True)
    return WhisperModel(nome, device="cpu", compute_type="int8", cpu_threads=6)


# ------------------------------------------------------------------ o dossiê: voz, imagens e textos
class Dossie:
    def __init__(self, pasta):
        import dossie
        Diretor.dos_shorts = {x for s in (J(f"{pasta}/semana.json", {}) or {}).get("shorts", []) for v in [*s.get("fotos", {}).values(), s.get("capa", {}).get("foto"), *[q.get("foto") for q in s.get("abre", {}).get("socos", [])]] if v and v[0] not in "#@" for x in v.split("+")}
        self.D = Diretor(pasta); self.V = self.D.V; self.slug = self.D.F.slug; self.cfg = self.D.F.cfg; self.B = self.D.B; self.pc = self.D.pc; L = J(f"{self.D.V}/filme.json", {}); self.pc.F = {**self.pc.F, **{k: {**self.pc.F.get(k, {}), **v} for k, v in L.get("fotos", {}).items()}}; self.pc.anos.update(L.get("anos", {})); self.S = self.D.S
        self.M = dossie.ler(self.V); self.cur = {s["nome"]: s for s in J(f"{self.V}/shorts.json", [])}; self.rot = {s["nome"]: s for s in self.M.S}; self.WD = work_dir(self.slug) + "-semana"; os.makedirs(self.WD, exist_ok=True)
        self.E = J(f"{self.V}/semana.json"); self.tempo = J(f"{self.WD}/palavras.json", {}); self.som = {}; [self.B[k].update(foco=v, rostos=[]) for k, v in (self.E or {}).get("focos", {}).items()]; [self.B[k].update(inteira=1) for k in (self.E or {}).get("papel", [])]; self.reserva = self.gerais(); self.P = self.plano(); self.frase = self.chamadas()

    def gerais(self):
        """as imagens que servem para qualquer frase do assunto: "reserva" do semana.json ou, sem ela, as capas dos Shorts e as fotos que eles mais usam"""
        if self.E and self.E.get("reserva"): return self.E["reserva"]
        n = {}
        for s in self.cur.values():
            n[(s.get("capa") or {}).get("foto")] = n.get((s.get("capa") or {}).get("foto"), 0) + 2
            for f in [chave(f) for c in s["cenas"] for f in c.get("fotos") or []]: n[f] = n.get(f, 0) + 1
        return [k for k in sorted(n, key=lambda k: -n[k]) if k in self.B][:8]

    def plano(self):
        """{chave: [(cena, frase do vídeo longo em que ela aparece)]}: o diretor já ligou cada imagem ao assunto; aqui isso é reaproveitado"""
        R = {}
        for p in J(f"{self.V}/filme.json", {"planos": []})["planos"]:
            c = p["q"][0]; C = self.D.C[c]
            if "capitulo" in p or not C.p or not p.get("pq", "fala em").startswith("fala em"): continue      # as que só preenchem a cena não dizem nada sobre o assunto
            i = C.acha(p["q"][1]) if isinstance(p["q"][1], str) else 0; ini = max([f for f in C.frases if f <= (i or 0)], default=0); fim = min([f for f in C.frases if f > (i or 0)], default=len(C.p)); t = " ".join(x[3] for x in C.p[ini:fim])
            for k in [p["peca"].get("doc")] + [x["foto"] for x in p.get("cards", [])]:
                if k in self.B and (c, i or 0, t) not in R.setdefault(k, []): R[k].append((c, i or 0, t))
        return R

    def chamadas(self):
        """peso de cada palavra: a que aparece em poucas frases do dossiê diz mais sobre o assunto"""
        n = {}
        for C in self.D.C:
            for w in {x[2] for x in C.p if forte(x[3])}: n[w] = n.get(w, 0) + 1
        return lambda w: 1 / n.get(w, 1) ** .7

    # ---------- voz
    def texto(self, v):
        """(texto gravado, fonte do fato, chaves das fontes, cena do longo ou None)"""
        if v[0] == "diz": return v[1], "", next((d.get("fontes_fala", []) for d in self.E["shorts"] if ["diz", v[1]] in d["voz"]), []), None                 # frase escrita só para o Short (gravada com --voz)
        if v[0] == "longo": s = self.S[v[1]]; L = list(self.M.R)[v[1]][1] if v[1] < len(self.M.R) else []; return s.get("n", ""), s.get("src", ""), [k for x in L for k in x["fontes"]], v[1]
        if v[0] not in self.cur: raise SystemExit(f'semana.json: não há Short "{v[0]}" no roteiro.py (existem {", ".join(self.cur)} e "longo")')
        return self.cur[v[0]]["cenas"][v[1]]["n"], "", [k for x in self.rot[v[0]]["partes"][v[1]][0] for k in x["fontes"]], None

    def ouve(self, n):
        """(som, [(início, fim, palavra)]) de um texto já gravado"""
        import tempos
        k = chave_narracao(n, self.cfg); f = achar_narracao(k, (self.V, *[f"{self.V}/shorts/{s}" for s in self.cur]), self.V)
        if not f and "--teste" in sys.argv:                          # voz gratuita, só para ver a montagem; fica em audio-teste/ e o vídeo leva TESTE no nome
            from comum import voz_gratis, VOZ_TESTE
            f = f"{self.V}/audio-teste/semana-{k}.mp3"; k = "teste-" + k
            if not os.path.exists(f): voz_gratis(n, VOZ_TESTE, f)
        if not f: raise SystemExit(f'esta frase ainda não tem voz gravada (rode com --voz): "{n[:70]}"')
        if k not in self.som: self.som[k] = le_voz(f, self.cfg)
        s = self.som[k]
        if k not in self.tempo:
            from faster_whisper import WhisperModel
            som = cv2.resize(s[None], (len(s) // 3, 1), interpolation=cv2.INTER_AREA)[0]; tk = [w for w in n.split() if norm(w)]; d = len(s) / 48000; M = self.__dict__.setdefault("wh", {}); pq = "x"
            for nome, dica in (("small", n[:700]), ("small", None), (tempos.MODELO, None)):      # o pequeno resolve quase tudo; quando ele tropeça, ouve de novo com o grande
                if nome not in M: M[nome] = ouvinte(nome)
                S, _ = M[nome].transcribe(som, language="pt", word_timestamps=True, initial_prompt=dica, condition_on_previous_text=False); ws, ok = tempos.casa(tk, [(w.start, w.end, w.word.strip()) for x in S for w in x.words], 0, d); pq = tempos.suspeita(ws, d + 1) or (f"{ok} de {len(tk)} palavras ouvidas" if ok < .7 * len(tk) else None)
                if not pq: break
            else: print(f'   olhar os tempos de "{n[:46]}": {pq}', flush=True)
            self.tempo = {**J(f"{self.WD}/palavras.json", {}), **self.tempo, k: ws}; json.dump(self.tempo, open(f"{self.WD}/palavras.json", "w", encoding="utf-8"), ensure_ascii=False)
        r = (self.E or {}).get("ritmo", 1)
        if r == 1: return s, self.tempo[k]
        if (k, r) not in self.som: self.som[k, r] = le_voz(f, self.cfg, r)
        return self.som[k, r], [(a / r, b / r, w) for a, b, w in self.tempo[k]]


def inteira(s, x0, x1, antes, depois, p=480):
    """onde cortar sem comer voz. A hora das palavras é aproximada (o fim de "1973" costuma vir cedo demais) e dentro de uma palavra há silêncios
    curtos (o "t" de "setenta"), então não vale parar no primeiro: antes e depois = (fim da palavra vizinha, começo da outra), e o corte cai no
    MAIOR silêncio entre as duas; tudo o que soa fica com a palavra da esquerda ou com a da direita"""
    nv = lambda i: float(np.sqrt(np.mean(s[max(0, i):max(0, i) + p] ** 2))) if 0 <= i < len(s) - p else 0.
    piso = float(np.percentile([nv(i) for i in range(0, len(s) - p, p)] or [0], 90)) * .025                                                          # 32 dB abaixo da voz

    def vao(q):
        """(começo, fim) do maior silêncio entre as duas palavras. Respiro baixo no meio conta como silêncio; nas pontas, só o que cala de verdade"""
        a, b = int(q[0] * 48000), int(q[1] * 48000); I = list(range(a, max(b, a + 1), p)); N = [nv(i) for i in I]; R = []; k = None
        for n in range(len(I) + 1):
            if n < len(I) and N[n] <= piso * 2.2: k = n if k is None else k                                                                          # 25 dB abaixo da voz
            elif k is not None: R.append((k, n)); k = None
        if not R: m = I[min(range(len(I)), key=lambda n: N[n])]; return m, m
        k, n = max(R, key=lambda r: r[1] - r[0]); c = k + (n - k) // 2; z = min(k + 25, c); y = max(n - 25, c)
        k = max([x + 1 for x in range(k, z) if N[x] > piso], default=k); n = min([x for x in range(y, n) if N[x] > piso], default=n); return I[k], I[n - 1] + p
    if antes: r = vao(antes); x0 = max(r[0], r[1] - 3360) / 48000                      # 70 ms de respiro antes da voz
    else: x0 = max(0, next((i for i in range(0, max(1, int((x0 + .1) * 48000)), p) if nv(i) > piso), int(x0 * 48000)) - 3360) / 48000
    if depois: r = vao(depois); x1 = min(r[1], r[0] + 4800) / 48000                    # 100 ms depois
    else: x1 = min(len(s), next((i + p for i in range(len(s) - 2 * p, int(x1 * 48000), -p) if nv(i) > piso), int(x1 * 48000)) + 4800) / 48000
    return x0, x1


# ------------------------------------------------------------------ um Short: voz cortada, frases, imagens
class Curta:
    def __init__(self, X, d):
        self.X, self.d, self.nome = X, d, d["nome"]; c = X.cur.get(self.nome, {}); r = X.rot.get(self.nome, {}); self.capa = {**(c.get("capa") or {}), **d.get("capa", {})}; self.yt = d.get("yt") or r.get("yt") or [self.capa.get("titulo", "").replace("|", " ").capitalize()]; self.desc = d.get("desc") or r.get("desc", ""); self.tags = d.get("tags") or r.get("tags", "")
        self.gold = {norm(w) for x in (c.get("destaques") or []) + d.get("destaques", []) for w in x.split()}; self.fontes = []; self.res = d.get("reserva") or X.reserva; self.voz(); self.imagens()

    def voz(self):
        """junta os trechos, encurta as pausas e guarda a hora nova de cada palavra"""
        pcs, self.ws, self.partes, t = [], [], [], .0; ab = self.d.get("abre"); V = [*([ab.get("voz") or ["diz", ab["diz"]]] if ab else []), *self.d["voz"], *([self.X.E["chamada"]] if self.X.E.get("chamada") else [])]
        for n, v in enumerate(V):
            tx, src, fs, cena = self.X.texto(v); s, ws = self.X.ouve(tx); a = 0; b = len(ws)
            acha = lambda q, de=0: next((i for i in range(de, len(ws)) if [norm(w[2]) for w in ws[i:i + len(q.split())]] == [norm(x) for x in q.split()]), None)
            if len(v) > 2 and v[2]: a = acha(v[2])
            if a is not None and len(v) > 3 and v[3]: b = acha(v[3], a); b = None if b is None else b + len(v[3].split())
            if a is None or b is None: raise SystemExit(f'{self.nome}: não achei "{v[2:]}" em "{tx[:80]}..."')
            chama = n == len(V) - 1 and bool(self.X.E.get("chamada")); t0 = t; fora = set()
            for q in self.d.get("corta", []):                         # frase que sai do Short sem gravar de novo
                i = acha(q)
                if i is not None: fora |= set(range(i, i + len(q.split()))); self.cortou = getattr(self, "cortou", set()) | {q}
            I = [i for i in range(a, b) if i not in fora]; gr = [[I[0]]]
            for i, j in zip(I[1:], I): gr.append([i]) if i != j + 1 or ws[i][0] - ws[j][1] > .42 else gr[-1].append(i)
            for g in gr:                                              # cada bloco sem pausa longa é um pedaço de som; entre eles fica só um respiro
                x0 = max(0, ws[g[0]][0] - .07, ws[g[0] - 1][1] + .02 if g[0] else 0); x1 = min(len(s) / 48000, ws[g[-1]][1] + .16, ws[g[-1] + 1][0] - .02 if g[-1] + 1 < len(ws) else 9e9); x0, x1 = inteira(s, x0, x1, (ws[g[0] - 1][1], ws[g[0]][0]) if g[0] else None, (ws[g[-1]][1], ws[g[-1] + 1][0]) if g[-1] + 1 < len(ws) else None); som = s[int(x0 * 48000):int(x1 * 48000)].copy(); f = min(480, len(som) // 3); som[:f] *= np.linspace(0, 1, f); som[-f:] *= np.linspace(1, 0, f); pcs.append(som); self.ws += [(t + ws[i][0] - x0, t + ws[i][1] - x0, ws[i][2], len(self.partes)) for i in g]; t += len(som) / 48000; p = .24 if re.search(r"[.!?:…]$", ws[g[-1]][2]) else .10; p += .34 if ab and not n and g is gr[-1] else 0; pcs.append(np.zeros(int(p * 48000), np.float32)); t += len(pcs[-1]) / 48000      # depois do soco, um respiro
            self.partes.append(dict(v=v, t0=t0, t1=t, src=src, cena=cena, chama=chama, abre=bool(ab) and not n, a=a, tx=" ".join(ws[i][2] for i in I))); self.fontes += [k for k in [*fs, *(ab.get("fontes", []) if ab and not n else [])] if k not in self.fontes]
        falta = set(self.d.get("corta", [])) - getattr(self, "cortou", set())
        if falta: raise SystemExit(f'{self.nome}: a voz não diz {sorted(falta)} (corta do semana.json)')
        self.som = np.concatenate([*pcs, np.zeros(int(.5 * 48000), np.float32)]); self.dur = len(self.som) / 48000

    def frases(self):
        """[(i0, i1)] de palavras: cada uma vira um plano de 2 a 4,6 segundos"""
        L = []
        for n, p in enumerate(self.partes):
            I = [i for i, w in enumerate(self.ws) if w[3] == n]; cur = [I[0]]
            for i in I[1:]:
                d = self.ws[i - 1][1] - self.ws[cur[0]][0]; an = self.ws[i - 1][2]
                if re.search(r"[.!?:…][”\"]?$", an) and d > 1.7 or an.endswith(",") and d > 2.5 or d > 4.6: L.append(cur); cur = [i]
                else: cur.append(i)
            if L and self.ws[L[-1][0]][3] == n and self.ws[cur[-1]][1] - self.ws[cur[0]][0] < 1.3: L[-1] += cur
            else: L.append(cur)
        return [(g[0], g[-1] + 1) for g in L]

    def nota(self, k, i0, i1, p):
        """quanto a imagem combina com o que a voz diz neste trecho"""
        X, b = self.X, self.X.B[k]; tx = {norm(w[2]) for w in self.ws[i0:i1] if forte(w[2])}; n = 0.; peso = X.frase
        for c, i, f in X.P.get(k, []):
            if p["cena"] == c: n = max(n, 6 if i <= p["a"] + (i1 - next(j for j, w in enumerate(self.ws) if w[3] == self.ws[i0][3])) else 3)
            g = {norm(w) for w in f.split() if forte(w)}; n = max(n, min(9 if len(tx & g) > 1 else 1.2, 9 * sum(map(peso, tx & g)) / (sum(map(peso, g)) + .4 * sum(map(peso, tx)) + .3)))      # uma palavra só em comum ("noite") quer dizer pouco
        if self.alheia(k, b, p) or b.get("mao"): return -9.          # "mao": foto posta pelo editor, só entra onde foi pedida
        falado = f' {" ".join(norm(w[2]) for w in self.ws[i0:i1])} '
        n += max([min(7, 9 * sum(peso(norm(w)) for w in x.split() if forte(w))) for x, _ in b["chama"] if f' {" ".join(map(norm, x.split()))} ' in falado], default=0); n += 4 * sum(peso(w) for w in tx & {norm(w) for w in X.pc.credito(k)["cap"].split() if forte(w)})
        if n < 2.2 and k in self.res: n = 2.2 - .05 * self.res.index(k)
        if p["v"][0] in X.cur and any(k == chave(f) for f in X.cur[p["v"][0]]["cenas"][p["v"][1]].get("fotos") or []): n += 1.5
        if n < 1.4 and k not in self.res: n -= 9                      # sem ligação com a frase, só entra o que está na reserva
        if self.fora(k, i0, i1): n -= 8
        return n - (9 if b.get("pontos") or b["jeito"] == "mapa" else 0) - (1. if b["util"] < 700 else 0)

    def epoca(self, i0, i1):
        """os anos de que a voz fala neste trecho; sem ano dito, vale o último"""
        if not hasattr(self, "eps"):
            ns = [norm(w[2]) for w in self.ws]; self.eps = {}
            for q, a in self.d.get("epocas", {}).items():
                q = [norm(x) for x in q.split()]; i = next((i for i in range(len(ns)) if ns[i:i + len(q)] == q), None)
                if i is None: raise SystemExit(f'{self.nome}: a voz não diz "{" ".join(q)}" (epocas do semana.json)')
                self.eps[i] = [a] if a else []
        m = [i for i in self.eps if i < i1]; ult = max(m, default=-1)
        if ult >= i0: return self.eps[ult]
        for j in range(i0, -1, -1):
            if j == ult: return self.eps[ult]
            a = anos_de(" ".join(w[2] for w in self.ws[j:i1 if j == i0 else i0]))
            if a: return a
        return []

    def fora(self, k, i0, i1):
        """quantos anos a foto está longe da época narrada (0 = serve). Desenho, pintura, documento e livro não contam: contam as fotos"""
        b = self.X.B[k]; m = re.search(r"1[89]\d\d|20\d\d", str(self.X.pc.credito(k)["ano"])); E = self.epoca(i0, i1)
        if not m or not E or b["jeito"] == "pagina" or int(m[0]) < 1895 or int(m[0]) < 1950 and max(E) < 1950: return 0
        d = min(abs(int(m[0]) - e) for e in E); return d if d > FOLGA else 0

    def alheia(self, k, b, p):
        """retrato de alguém de quem esta parte não fala: entraria como se fosse a pessoa citada"""
        cap = self.X.pc.credito(k)["cap"]; nomes = {norm(w) for w in re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕ][\wÀ-ÿ]{2,}", cap)}; grande = max((x[3] for x in b["rostos"]), default=0) > .05
        return k not in self.res and (b.get("placa") or b["jeito"] == "cartao" or grande) and not nomes & {norm(w) for w in p["tx"].split()}

    def imagens(self):
        X, F = self.X, self.frases(); usos, self.planos = {}, []; man = [([norm(x) for x in q.split()], [v] if v[0] in "#@" else v.split("+")) for q, v in self.d.get("fotos", {}).items()]; ns = [norm(w[2]) for w in self.ws]; fx = {}; duplas = 0; ult = None; n0 = sum(self.partes[w[3]]["abre"] for w in self.ws); F = [f for f in F if f[0] >= n0]; corte = self.socos(n0, usos) if n0 else None
        for q, v in man:
            i = next((i for i in range(n0, len(ns)) if ns[i:i + len(q)] == q), None)
            if i is None: raise SystemExit(f'{self.nome}: a voz não diz "{" ".join(q)}" (fotos do semana.json)')
            fx[i] = v
            if not any(a == i for a, _ in F): j = next(j for j, (a, b) in enumerate(F) if a < i < b); F[j:j + 1] = [(F[j][0], i), (i, F[j][1])]
        self.vazio = []
        for j, (i0, i1) in enumerate(F):
            p = self.partes[self.ws[i0][3]]; t0 = 0 if not i0 else self.ws[i0][0] - .06; t1 = self.ws[F[j + 1][0]][0] - .06 if j + 1 < len(F) else self.dur
            if p["chama"]:
                if self.planos and self.planos[-1]["tipo"] == "fim": self.planos[-1]["t1"] = t1
                else: self.planos.append(dict(tipo="fim", t0=t0, t1=t1, ks=[]))
                continue
            R = sorted(((self.nota(k, i0, i1, p) - (2.4 if k in self.res else 7) * usos.get(k, 0) - (12 if k == ult else 0) - (5 if j < 2 and k == self.capa["foto"] else 0), k) for k in X.B), reverse=True); man_ = fx.get(i0); ks = list(man_ or [R[0][1]])
            if ks[0][0] in "#@": nova = i0 > n0 and self.ws[i0][3] != self.ws[i0 - 1][3]; self.planos.append(dict(tipo="grafico" if ks[0][0] == "@" else "numero", t0=t0, t1=t1, ks=[], i=(i0, i1), passa=nova, man=True, texto=ks[0] if ks[0][0] == "@" else ks[0][1:])); ult = None; continue
            if not man_ and R[0][0] < 1.4: self.vazio.append(" ".join(w[2] for w in self.ws[i0:i1]))
            if not man_ and duplas < 2 and t1 - t0 > 3.5 and R[1][0] > 2.8 and all(X.B[k]["a"] > .8 and X.B[k]["jeito"] != "pagina" for k in (R[0][1], R[1][1])): ks.append(R[1][1])
            duplas += len(ks) > 1; b = X.B[ks[0]]; nova = i0 > n0 and self.ws[i0][3] != self.ws[i0 - 1][3]; self.planos.append(dict(tipo="dupla" if len(ks) > 1 else self.tipo(b), t0=t0, t1=t1, ks=ks, i=(i0, i1), passa=nova, man=bool(man_))); ult = ks[-1]
            for k in ks: usos[k] = usos.get(k, 0) + 1
        L = self.planos; j = 1                                      # resto de frase curto demais para uma imagem: fica com o plano de antes (ou com o seguinte)
        while j < len(L):
            p, a = L[j], L[j - 1]
            if p["t1"] - p["t0"] < 1.15 and p.get("man") is False:
                if a["tipo"] != "soco" and a["t1"] - a["t0"] < 5: a["t1"] = p["t1"]; a["i"] = (a["i"][0], p["i"][1]); del L[j]; continue
                if j + 1 < len(L) and L[j + 1]["tipo"] != "fim": L[j + 1]["t0"] = p["t0"]; L[j + 1]["i"] = (p["i"][0], L[j + 1]["i"][1]); del L[j]; continue
            j += 1
        for j, p in enumerate(L):                                    # imagem escolhida à mão que ficou piscando (a voz passou rápido): ganha tempo da seguinte ou da anterior
            a = L[j - 1] if j else None; b = L[j + 1] if j + 1 < len(L) else None; f = 1.5 - (p["t1"] - p["t0"])
            if f <= .4 or p["tipo"] in ("soco", "fim"): continue
            if b and b["tipo"] != "fim" and b["t1"] - b["t0"] - f >= 1.5: p["t1"] = b["t0"] = b["t0"] + f
            elif a and a["tipo"] != "soco" and a["t1"] - a["t0"] - f >= 1.5: p["t0"] = a["t1"] = a["t1"] - f
            elif b and b["tipo"] != "fim" and b["t1"] - b["t0"] > 1.6: x = b["t1"] - b["t0"] - 1.2; p["t1"] = b["t0"] = b["t0"] + min(x, f)
        for q, v in self.d.get("ajusta", {}).items():
            q = [norm(x) for x in q.split()]; i = next((i for i in range(n0, len(ns)) if ns[i:i + len(q)] == q), None); p = next((p for p in L if i is not None and p["tipo"] not in ("soco", "fim") and p["i"][0] <= i < p["i"][1]), None)
            if p is None: raise SystemExit(f'{self.nome}: a voz não diz "{" ".join(q)}" (ajusta do semana.json)')
            p["aj"] = v; p["tipo"] = v["modo"] if v.get("modo") in ("cheia", "papel") and p["tipo"] in ("cheia", "papel") else p["tipo"]
        c = next((w[1] for w in self.ws if w[1] > 1.5 and re.search(r"[,.!?:]$", w[2]) or w[1] > 2.4), 2.); self.t_capa = corte or min(c + .12, self.planos[0]["t1"]); self.usadas = list(dict.fromkeys([self.capa["foto"]] + [k for p in self.planos for k in p["ks"]]))

    def socos(self, n0, usos):
        """a abertura: a capa segura a primeira batida e, na palavra marcada, a tela corta seco para outra imagem com letras enormes"""
        ns = [norm(w[2]) for w in self.ws[:n0]]; L = []; fim = next(w[0] for w in self.ws[n0:]) - .06
        for s in self.d["abre"]["socos"]:
            q = [norm(x) for x in s["em"].split()]; i = next((i for i in range(len(ns)) if ns[i:i + len(q)] == q), None)
            if not i: raise SystemExit(f'{self.nome}: a abertura não diz "{s["em"]}" depois da primeira palavra')
            L.append((i, s))
        for j, (i, s) in enumerate(L):
            i1 = L[j + 1][0] if j + 1 < len(L) else n0; self.planos.append(dict(tipo="soco", t0=self.ws[i][0] - .05 if j else 0, t1=self.ws[i1][0] - .05 if i1 < n0 else fim, ks=[s["foto"]], i=(i, i1), passa=False, texto=s["texto"], bate=self.ws[i][0] - .05, **({"aj": s["ajusta"]} if s.get("ajusta") else {}))); usos[s["foto"]] = 1
        for t, v in [(0, .30), *[(p["bate"], .42) for p in self.planos]]:      # uma batida grave e seca em cada corte
            x = np.arange(int(.34 * 48000)) / 48000; b = np.sin(2 * np.pi * (48 * x + 3.2 * (1 - np.exp(-x * 28)))) * np.exp(-x * 13) * np.minimum(1, x / .003); a = int(max(0, t) * 48000); z = self.som[a:a + len(b)]; z += (b[:len(z)] * v * .55).astype(np.float32)
        return self.planos[0]["bate"]

    @staticmethod
    def tipo(b):
        if b.get("inteira"): return "papel"
        if b["a"] < .72 and b["jeito"] != "pagina" and b["h"] >= 1000 and b["util"] >= 480: return "cheia"
        if b["jeito"] in ("pagina", "cartao") or b["util"] < 900 or b["w"] < 900: return "papel"
        l = min(1, 1 / (b["a"] * H / W)); R = [r for r in b["rostos"] if r[3] > .07]; larg = max((r[0] + r[2] for r in R), default=0) - min((r[0] for r in R), default=0)
        return "papel" if R and R[0][3] > .52 or len(R) > 1 and larg > l * .92 or H / (b["util"] / b["a"]) > 2.9 else "cheia"

    def legendas(self):
        """[(t0, t1, [linhas de palavras])]: até umas 34 letras por vez, quebrando onde a frase respira"""
        G, g = [], []
        for i, w in enumerate(self.ws):
            if self.partes[w[3]]["chama"]: break
            if self.partes[w[3]]["abre"]: continue                      # na abertura quem fala na tela é a letra grande
            if g and self.ws[g[-1]][3] != w[3]: G.append(g); g = []
            g.append(i); n = len(" ".join(self.ws[k][2] for k in g)); px = len(self.ws[i + 1][2]) if i + 1 < len(self.ws) else 99
            if re.search(r"[.!?:;…][”\"]?$", w[2]) or w[2].endswith(",") and n > 11 or n + px > 35 or n > 21 and len(norm(w[2])) > 3 and not re.search(r"\d$", w[2]): G.append(g); g = []
        if g: G.append(g)
        for k in range(len(G) - 1, 0, -1):                          # palavra sozinha volta para o grupo de antes
            if len(" ".join(self.ws[i][2] for i in G[k])) < 7 and self.ws[G[k][0]][3] == self.ws[G[k - 1][0]][3] and not re.search(r"[.!?:]$", self.ws[G[k - 1][-1]][2]): G[k - 1] += G.pop(k)
        L = []; self.horas = []
        for k, g in enumerate(G):
            t0 = self.ws[g[0]][0] - .05; t1 = self.ws[G[k + 1][0]][0] - .05 if k + 1 < len(G) else self.ws[g[-1]][1] + .25; t1 = min(t1, self.ws[g[-1]][1] + .6); ps = [self.ws[i][2] for i in g]; s = " ".join(ps)
            if len(s) > 19: c = min(range(1, len(ps)), key=lambda j: abs(len(" ".join(ps[:j])) - len(" ".join(ps[j:]))) + 5 * (len(norm(ps[j - 1])) < 4)) if len(ps) > 1 else 1; ls = [ps[:c], ps[c:]]
            else: ls = [ps]
            if t1 - max(t0, self.t_capa) > .5: L.append((max(t0, self.t_capa), t1, [x for x in ls if x])); self.horas.append([self.ws[i][0] - .04 for i in g])
        return L


# ------------------------------------------------------------------ desenho
def texto_img(L, tam=78, gold=(), larg=LARG):
    """a legenda: cada linha numa chapa preta, com a palavra importante em dourado"""
    f = TIP.tipo("titulo", tam)
    while max(f.getlength(" ".join(l)) for l in L) > larg - 56: f = TIP.tipo("titulo", f.size - 2)
    e = int(f.size * 1.36); im = Image.new("RGBA", (W, e * len(L) + 8), (0, 0, 0, 0)); D = ImageDraw.Draw(im)
    for n, l in enumerate(L): w = f.getlength(" ".join(l)); D.rectangle([CX - w / 2 - 26, n * e, CX + w / 2 + 26, n * e + e], fill=(*TIP.PRETO, 226))
    for n, l in enumerate(L):
        x = CX - f.getlength(" ".join(l)) / 2
        for p in l: D.text((x, n * e + e * .5), p, font=f, fill=(*(TIP.OURO if norm(p) in gold or re.search(r"\d", p) else TIP.CREME), 255), anchor="lm"); x += f.getlength(p + " ")
    return np.asarray(im).astype(np.float32)


def viva_img(L, n, modo):
    """legenda grande, em maiúsculas, com a frase toda na tela. "acesa": chapa preta e a palavra n, que está sendo dita, em dourado;
    "faixa": letra solta com contorno preto e a palavra n na faixa dourada do canal"""
    g = 2; tam = 104 * g; L = [[p.upper() for p in l] for l in L]; f = TIP.tipo("titulo", tam); esp = lambda: f.getlength(" ") * (1.35 if modo == "faixa" else 1); larg = lambda l: sum(f.getlength(p) for p in l) + esp() * (len(l) - 1)
    while max(map(larg, L)) > (LARG - 50) * g: tam -= 4; f = TIP.tipo("titulo", tam)
    e = int(tam * (1.34 if modo == "acesa" else 1.30)); im = Image.new("RGBA", (W * g, e * len(L) + 60 * g), (0, 0, 0, 0)); D = ImageDraw.Draw(im); k = 0; bb = f.getbbox("HÁÇ"); meio = (f.getbbox("H")[1] + f.getbbox("H")[3]) / 2
    if modo == "acesa":
        for j, l in enumerate(L): w = larg(l) / 2 + 26 * g; D.rectangle([CX * g - w, 30 * g + j * e, CX * g + w, 30 * g + j * e + e], fill=(*TIP.PRETO, 235))
    for j, l in enumerate(L):
        x = CX * g - larg(l) / 2; y = 30 * g + j * e + e / 2
        for p in l:
            w = f.getlength(p); sim = k == n
            if modo == "faixa" and sim: a = tam * .57; i = w * .012; m = 13 * g; D.polygon([(x - m, y - a + i), (x + w + m, y - a - i), (x + w + m, y + a - i), (x - m, y + a + i)], fill=(*TIP.OURO, 255)); D.text((x, y - meio), p, font=f, fill=(*TIP.PRETO, 255))
            elif modo == "faixa": D.text((x, y - meio), p, font=f, fill=(*TIP.CREME, 255), stroke_width=9 * g, stroke_fill=(*TIP.PRETO, 255))
            else: D.text((x, y - meio), p, font=f, fill=(*(TIP.OURO if sim else TIP.CREME), 255))
            x += w + esp(); k += 1
    return np.asarray(im.resize((W, im.height // g), Image.LANCZOS)).astype(np.float32)


def tarja_img(c, larg=W - 44 - 48 - 108 - 22, oque="FOTO DE"):
    """na faixa dourada, "FOTO DE" e o ano (só o ano parecia ser a data do fato narrado); depois, o que é a imagem e de quem é; a legenda comprida ocupa duas linhas"""
    g = 2; fa, fp, fm = TIP.tipo("titulo", 42 * g), TIP.tipo("titulo", 26 * g), TIP.tipo("mono", 19 * g); ano, cap, cr = c["ano"], c["cap"], c["credito"]; wa = max(fa.getlength(ano), fp.getlength(oque)) + 30 * g if ano else 0; lw = larg * g - wa - 34 * g; t = 34; L = [cap]
    while TIP.tipo("titulo", t * g).getlength(cap) > lw and t > 29: t -= 1
    f = TIP.tipo("titulo", t * g)
    if f.getlength(cap) > lw: L = FM.Placa.iguais(cap, f, lw)
    if fm.getlength(cr) > lw: cr = cr.replace(" / Wikimedia Commons", "").replace(" / Flickr", "")      # o endereço completo vai no comentário; a licença nunca é cortada
    if fm.getlength(cr) > lw and " · " in cr:
        a, li = cr.rsplit(" · ", 1)
        while fm.getlength(f"{a}… · {li}") > lw and len(a) > 8: a = a[:-1].rstrip(" ,·(")
        cr = f"{a}… · {li}"
    h = (len(L) * 42 + 46) * g; w = max([f.getlength(x) for x in L] + [fm.getlength(cr)]) + 34 * g; im = Image.new("RGBA", (int(wa + w) + 8 * g, h + 20 * g), (0, 0, 0, 0)); D = ImageDraw.Draw(im); D.rectangle([max(0, wa - 8 * g), 10 * g, wa + w, h + 10 * g], fill=(*TIP.PRETO, 232))
    for i, l in enumerate(L): D.text((wa + 17 * g, (32 + 42 * i) * g), l, font=f, fill=(*TIP.CREME, 255), anchor="lm")
    D.text((wa + 17 * g, h - 8 * g), cr, font=fm, fill=(196, 184, 156, 255), anchor="lm")
    if ano: k = wa * .016; m = h / 2 + 10 * g; q = min(h / 2, 44 * g) + 2 * g; D.polygon([(0, m - q + k), (wa, m - q - k), (wa, m + q - k), (0, m + q + k)], fill=(*TIP.OURO, 255)); D.text((wa / 2, m - 23 * g), oque, font=fp, fill=(*TIP.PRETO, 255), anchor="mm"); D.text((wa / 2, m + 14 * g), ano, font=fa, fill=(*TIP.PRETO, 255), anchor="mm")
    return np.asarray(im.resize((im.width // g, im.height // g), Image.LANCZOS)).astype(np.float32)


def fonte_img(s):
    g = 2; f = TIP.tipo("mono", 24 * g)
    while f.getlength("FONTE  " + s) > (LARG - 30) * g: f = TIP.tipo("mono", f.size - 2)
    w = int(f.getlength("FONTE  " + s)) + 28 * g; im = Image.new("RGBA", (w, 42 * g), (*TIP.PRETO, 226)); D = ImageDraw.Draw(im); D.text((14 * g, 21 * g), "FONTE", font=f, fill=(*TIP.OURO, 255), anchor="lm"); D.text((14 * g + f.getlength("FONTE  "), 21 * g), s, font=f, fill=(*TIP.CREME, 255), anchor="lm"); return np.asarray(im.resize((w // g, 42), Image.LANCZOS)).astype(np.float32)


def cola(q, rgba, x, y, al=1.):
    """põe uma peça transparente sobre o quadro (uint8), com o canto em x, y"""
    x, y = int(round(x)), int(round(y)); h, w = rgba.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    al = min(1., al)
    if al <= 0 or x1 <= x0 or y1 <= y0: return
    p = rgba[y0 - y:y1 - y, x0 - x:x1 - x]; a = p[..., 3:] * (al / 255); r = q[y0:y1, x0:x1]; r[:] = (r * (1 - a) + p[..., :3] * a).astype(np.uint8)


class Pintor:
    """desenha qualquer instante de um Short"""
    def __init__(self, X, c):
        self.X, self.c, self.tx, self.cards = X, c, {}, {}; LS = c.legendas(); self.ls = [l for *_, l in LS]; self.leg = [(a, b, texto_img(l, gold=c.gold)) for a, b, l in LS]; self.fim_ = self.capa_ = None; s = Image.new("RGBA", (108, 84), (*TIP.PRETO, 205)); D = ImageDraw.Draw(s); D.rectangle([0, 0, 107, 83], outline=(*TIP.CREME, 255), width=5); D.text((54, 41), "PD", font=TIP.tipo("titulo", 50), fill=(*TIP.CREME, 255), anchor="mm"); self.selo = np.asarray(s).astype(np.float32)
        y = np.arange(H, dtype=np.float32); g = 1 - .42 * np.clip((330 - y) / 330, 0, 1) - .50 * np.clip((y - 1130) / 420, 0, 1); self.luz = np.repeat((g * 255).astype(np.uint8)[:, None, None], W, 1).repeat(3, 2); self.F = types.SimpleNamespace(pecas=X.pc, quando=lambda q, d: q)

    def textura(self, k):
        """a imagem inteira, tratada como no vídeo longo e no tamanho em que vai ser usada"""
        if k not in self.tx:
            b = self.X.B[k]; im = self.X.pc.imagem(k); e = min(1.6, 2600 / max(im.shape[:2])) if max(im.shape[:2]) > 2600 else min(1.5, max(1., 2100 / min(im.shape[:2]))) if min(im.shape[:2]) < 1400 else 1.; a = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA if e < 1 else cv2.INTER_CUBIC).astype(np.float32)
            tom = (226, 217, 196) if b["jeito"] == "pagina" else b["tom"]
            if tom: g = a.mean(2, keepdims=True); hi = np.percentile(g, 97); g = np.clip((g - 6) / (hi - 6), 0, 1.03); a = np.array((26, 21, 17), np.float32) * (1 - g) + np.array(tom, np.float32) * g + (a - a.mean(2, keepdims=True)) * .25
            elif b["cor"] or b["noite"]: a = TIP.grade(a)
            self.tx[k] = np.clip(a, 0, 255).astype(np.uint8)
        return self.tx[k]

    def centro(self, b, l, w, h, alvo=.40, ocupa=(.16, .66)):
        """o melhor lugar da imagem para uma janela em pé: rosto inteiro, fora da tarja e da legenda"""
        v = l * b["a"] * h / w; xs = np.linspace(l / 2, 1 - l / 2, 25) if l < .999 else [.5]; ys = np.linspace(v / 2, 1 - v / 2, 9) if v < .999 else [.5]; R = [r for r in b["rostos"] if r[3] / v > .05]; fx, fy = (R[0][0] + R[0][2] / 2, R[0][1] + R[0][3] / 2) if R and R[0][3] > .22 else b["foco"]
        def n(p):
            x0, y0 = p[0] - l / 2, p[1] - v / 2; s = 2.2 * abs((fx - x0) / l - .47) + 1.6 * abs((fy - y0) / v - alvo)
            for x, y, a, z, _ in R:
                q = min(1., a * z / (R[0][2] * R[0][3])) ** .5; u = max(0, min(x + a, x0 + l) - max(x, x0)) * max(0, min(y + z, y0 + v) - max(y, y0)) / (a * z); s += 7 * q * (.08 < u < .92); s += 3 * q * (u >= .92 and ((y - y0) / v < ocupa[0] or (y + z - y0) / v > ocupa[1])); s -= 1.2 * q * (u >= .92)
            return s
        return min(((x, y) for x in xs for y in ys), key=n)

    def camera(self, b, w, h, n, dur, foco=None, **m):
        """[(x, y, l), (x, y, l)]: começo e fim do movimento"""
        b = {**b, "foco": foco} if foco else b; a = b["a"] * h / w; mx = min(1, 1 / a) * .985; x, y = self.centro(b, mx, w, h, **m); g = lambda v, o: float(np.clip(v, o / 2, 1 - o / 2)); d = min(dur, 5.); anda = b["a"] > w / h * 1.35 and n % 3 != 1
        if anda and not [r for r in b["rostos"] if r[3] > .16]: s = min((1 - mx) * .5, mx * .055 * d) * (1 if n % 2 else -1); return (g(x - s, mx), y, mx), (g(x + s, mx), y, mx)
        z = mx * (1 - .022 * d); K = (x, y, mx), (g(x, z), g(y, z * a), z); return K if n % 2 else K[::-1]

    def janela(self, k, K, u, w, h):
        """o pedaço da imagem que aparece numa janela w x h"""
        T = self.textura(k); th, tw = T.shape[:2]; x, y, l = [p + (q - p) * u for p, q in zip(*K)]; s = w / (l * tw); return cv2.warpAffine(T, np.float32([[s, 0, w / 2 - x * tw * s], [0, s, h / 2 - y * th * s]]), (w, h), flags=cv2.INTER_LINEAR if s > .6 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)

    def credito(self, k):
        if ("t", k) not in self.tx: self.tx["t", k] = tarja_img(self.X.pc.credito(k), oque=TIP.oque(self.X.pc.credito(k), self.X.B[k]["jeito"] == "pagina" or (self.X.D.E.get(k) or {}).get("desenho")))
        return self.tx["t", k]

    def fundo(self, k):
        if ("f", k) not in self.tx: b = self.X.B[k]; q = self.janela(k, [(*self.centro(b, min(1, 1 / (b["a"] * H / W)) * .985, W, H), min(1, 1 / (b["a"] * H / W)) * .985)] * 2, 0, W, H); q = cv2.resize(cv2.GaussianBlur(cv2.resize(q, (90, 160), interpolation=cv2.INTER_AREA), (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC); self.tx["f", k] = (q * .40).astype(np.uint8)
        return self.tx["f", k]

    def papel(self, n, p, t):
        """retrato, foto pequena ou documento: um papel sobre a própria imagem desfocada; o trecho do documento ganha o marca-texto"""
        k = p["ks"][0]; b = self.X.B[k]; aj = p.get("aj", {})
        if n not in self.cards:
            a = b["a"]; r = [0, 0, 1, 1]; cx = []
            if b["jeito"] == "pagina":
                al = [m for m in b.get("grifa", []) if isinstance(m[0], list)]; fal = " ".join(norm(w[2]) for w in self.c.ws[slice(*p["i"])]); m = next((m for m in al if norm(str(m[1]).split()[0]) in fal), al[0] if al else None)
                if m: cx = m[0]; y = (min(c[1] for c in cx) + max(c[3] for c in cx)) / 2; x0 = max(0, min(c[0] for c in cx) - .05); x1 = min(1, max(c[2] for c in cx) + .05); x0, x1 = (0, 1) if x1 - x0 > .8 else (max(0, x0 - max(0, .5 - x1 + x0) / 2), min(1, x1 + max(0, .5 - x1 + x0) / 2)); v = min(1, (x1 - x0) * a * .86); y0 = float(np.clip(y - v / 2, 0, 1 - v)); r = [x0, y0, x1, y0 + v]
                elif a < .9: r = [0, 0, 1, min(1, a * 1.05)]
            elif [x for x in b["rostos"] if x[3] > .09] and a < 1.1: r = self.X.D.recorte(b, .86, 3.3)
            r = aj.get("recorte") or r; a2 = a * (r[2] - r[0]) / (r[3] - r[1]); w = int(min(940, 860 * a2, max(520, b["util"] * (r[2] - r[0]) * 2.1))); w = int(aj.get("w") or w); gi = aj.get("giro", [-1., .8][n % 2]); C = FM.Card(self.F, types.SimpleNamespace(ini=p["t0"], d={}, cam=None), {"foto": k, "recorte": r, "w": w, "giro": gi, **({"cor": 1} if b["cor"] else {})}); q = C.rgba.copy()
            self.cards[n] = (q, [[(c[0] - r[0]) / (r[2] - r[0]), (c[1] - r[1]) / (r[3] - r[1]), (c[2] - r[0]) / (r[2] - r[0]), (c[3] - r[1]) / (r[3] - r[1])] for c in cx], w, w / a2, gi)
        q, cx, w, h, giro = self.cards[n]; f = self.fundo(k).copy(); d = t - p["t0"]; e = 1 - (1 - min(1, d / .34)) ** 3
        if cx:                                                     # marca-texto que anda com a voz
            q = q.copy(); u = min(1, max(0, (d - .45) / 1.5)) * len(cx); g = np.zeros(q.shape[:2], np.float32)
            for j, c in enumerate(cx): v = min(1, max(0, u - j)); M = cv2.getRotationMatrix2D((w / 2 + 100, h / 2 + 100), giro, 1); P = np.array([[c[0] * w + 100, c[1] * h + 100], [(c[0] + (c[2] - c[0]) * v) * w + 100, c[1] * h + 100], [(c[0] + (c[2] - c[0]) * v) * w + 100, c[3] * h + 100], [c[0] * w + 100, c[3] * h + 100]]); cv2.fillPoly(g, [np.int32(np.c_[P, np.ones(4)] @ M.T)], 1, cv2.LINE_AA) if v > 0 else None
            q[..., :3] *= 1 - g[..., None] * (1 - np.array([.97, .80, .40], np.float32))
        z = 1 + .010 * d; q = cv2.resize(q, None, fx=z, fy=z, interpolation=cv2.INTER_LINEAR); cola(f, q, aj.get("x", W / 2) - q.shape[1] / 2, aj.get("y", 765) - q.shape[0] / 2 + 70 * (1 - e), 1.); return f

    def dupla(self, n, p, t):
        """duas imagens, cortadas pela faixa dourada; a de baixo entra quando a voz chega na metade da frase"""
        a, b = p["ks"][:2]; d = p["t1"] - p["t0"]; u = (t - p["t0"]) / d; h1 = DIV + INC // 2 + 6; h2 = H - DIV + INC // 2 + 6; k = ("k", n)
        if k not in self.tx: aj = p.get("aj", {}); self.tx[k] = aj.get("cam") or self.camera(self.X.B[a], W, h1, n, d, alvo=.62, ocupa=(.36, .97)), aj.get("cam2") or self.camera(self.X.B[b], W, h2, n + 1, d, alvo=.24, ocupa=(.03, .40))
        q = np.empty((H, W, 3), np.uint8); q[:h1] = self.janela(a, self.tx[k][0], u, W, h1); q[h1:] = self.fundo(a)[h1:]; e = 1 - (1 - min(1, max(0, (t - p["t0"] - .30) / .42))) ** 3; y = int(DIV + (H - DIV) * (1 - e) + 40 * (1 - e)); baixo = self.janela(b, self.tx[k][1], u, W, h2); return self.faixa(q, baixo, y)

    def faixa(self, q, baixo, y, esp=16):
        """junta duas imagens com a faixa dourada inclinada entre elas"""
        c = y - INC // 2
        if c - esp >= H: return q
        de = max(0, c); n = min(H - de, len(baixo) - (de - c))
        if n > 0: m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32([[0, y + INC // 2], [W, c], [W, H], [0, H]])], 255, cv2.LINE_AA); z = np.zeros_like(q); z[de:de + n] = baixo[de - c:de - c + n]; cv2.copyTo(z, m, q)
        cv2.fillPoly(q, [np.int32([[0, y + INC // 2 - esp], [W, c - esp], [W, c + esp], [0, y + INC // 2 + esp]])], TIP.OURO, cv2.LINE_AA)
        return q

    def cena(self, n, t):
        p = self.c.planos[n]; b = self.X.B[p["ks"][0]] if p["ks"] else None
        if p["tipo"] == "fim": return self.fecho(p, t)
        if p["tipo"] == "papel": q = self.papel(n, p, t)
        elif p["tipo"] == "dupla": q = self.dupla(n, p, t)
        elif p["tipo"] == "soco": return self.soco(n, p, t)
        elif p["tipo"] == "numero": return self.numero(n, p, t)
        elif p["tipo"] == "grafico": return self.grafico(n, p, t)
        else:
            if ("k", n) not in self.tx: self.tx["k", n] = p.get("aj", {}).get("cam") or self.camera(b, W, H, n, p["t1"] - p["t0"])
            q = self.janela(p["ks"][0], self.tx["k", n], (t - p["t0"]) / (p["t1"] - p["t0"]), W, H); q = desce(q, self.X.E.get("desce", {}).get(p["ks"][0], 0))
        q = cv2.multiply(q, self.luz, scale=1 / 255); self.enfeites(q, n, p, t); return q

    def letras(self, texto):
        """as linhas em letra enorme, a última na faixa dourada"""
        L = texto.upper().split("|"); g = 2; tam = 330 * g; ft = TIP.tipo("titulo", tam)
        while max(ft.getlength(l) for l in L) > 850 * g: tam *= .97; ft = TIP.tipo("titulo", tam)
        th = ft.getbbox("H"); a = th[3] - th[1]; e = int(a * 1.46); im = Image.new("RGBA", (W * g, e * len(L) + 160 * g), (0, 0, 0, 0)); y = 80 * g
        for j, l in enumerate(L):
            w = ft.getlength(l); z = Image.new("RGBA", im.size, (0, 0, 0, 0)); D = ImageDraw.Draw(z); fx = j == len(L) - 1
            if fx: D.rectangle([W * g / 2 - w / 2 - 34 * g, y, W * g / 2 + w / 2 + 34 * g, y + a * 1.42], fill=(*TIP.OURO, 255))
            D.text((W * g / 2 - w / 2, y + a * .21 - th[1]), l, font=ft, fill=(*(TIP.PRETO if fx else TIP.CREME), 255)); im.alpha_composite(z.rotate(1.6, center=(W * g / 2, y + a * .7), resample=Image.BICUBIC) if fx else z); y += e
        return np.asarray(im.resize((W, im.height // g), Image.LANCZOS)).astype(np.float32)

    TROCA = {"empurra": 0, "sobe": 1, "volta": 2, "mergulha": 3}      # "faixa" e "corte" são resolvidas no quadro()
    def passagem(self, a, b, u, n):
        """passagens curtas e fluidas (0,3 s), uma diferente a cada troca: a imagem nova empurra a antiga com rastro, ou a câmera mergulha nela"""
        e = 1 - (1 - u) ** 3; jeito = n % 4; v = (1 - u) ** 2
        if jeito in (0, 2):                                         # empurra para o lado
            x = int(W * e); s = np.empty_like(b)
            if jeito == 0: s[:, :W - x] = a[:, x:]; s[:, W - x:] = b[:, :x]
            else: s[:, x:] = a[:, :W - x]; s[:, :x] = b[:, W - x:]
            k = int(120 * v) | 1; return cv2.blur(s, (k, 1)) if k > 2 else s
        if jeito == 1:                                              # empurra para cima
            y = int(H * e); s = np.empty_like(b); s[:H - y] = a[y:]; s[H - y:] = b[:y]; k = int(150 * v) | 1; return cv2.blur(s, (1, k)) if k > 2 else s
        z = lambda im, f: cv2.warpAffine(im, np.float32([[f, 0, W / 2 * (1 - f)], [0, f, H * .42 * (1 - f)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        return cv2.addWeighted(z(a, 1 + .55 * e), 1 - e, z(b, .82 + .18 * e), e, 0)                                                                # mergulha

    def grafico(self, n, p, t):
        """infográfico animado (graficos.py) sobre a capa desfocada; em plano curto ele anda mais depressa, para dar tempo de ler"""
        if ("g", n) not in self.tx: self.tx["g", n] = GR.Grafico(p["texto"], p["t1"] - p["t0"])
        d = max(0, t - p["t0"]); q = GR.fundo((self.fundo(self.c.capa["foto"]) * .30).astype(np.uint8), d); z = 1 + .014 * d; return self.tx["g", n].pinta(q, d, W / 2 * (1 - z), 262 + GR.H / 2 * (1 - z), z)

    def repete(self, k):
        """a legenda k só repetiria o que já está escrito no cartão ou no gráfico daquela hora?"""
        a, b, _ = self.leg[k]; m = (a + b) / 2; p = next((p for p in self.c.planos if p["t0"] <= m < p["t1"]), None)
        if not p or p["tipo"] not in ("numero", "grafico"): return False
        tem = {norm(x) for x in (GR.palavras(p["texto"]) if p["tipo"] == "grafico" else p["texto"].replace("|", " ")).split()}; L = [norm(x) for l in self.ls[k] for x in l]; F = [x for x in L if len(x) > 3 or x.isdigit()] or L; return all(x in tem for x in F)

    def numero(self, n, p, t):
        """um número ou uma data no lugar da foto que não existe: letras grandes sobre a capa desfocada"""
        if ("nu", n) not in self.tx: self.tx["nu", n] = self.letras(p["texto"])
        c = self.tx["nu", n]; d = t - p["t0"]; u = 1 - (1 - min(1, max(0, d / .22))) ** 3; q = (self.fundo(self.c.capa["foto"]) * .62).astype(np.uint8); z = (1.10 - .10 * u) * (1 + .008 * d); h = c.shape[0]; cola(q, cv2.warpAffine(c, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]]), (W, h)), 0, 800 - h / 2); return q

    def soco(self, n, p, t):
        """imagem escurecida e o texto enorme, a última linha na faixa dourada; tudo assenta em 0,14 s"""
        k = p["ks"][0]; d = t - p["bate"]; u = 1 - (1 - min(1, max(0, d / .14))) ** 3
        if ("so", n) not in self.tx:
            c = self.letras(p["texto"]); self.tx["so", n] = c, p.get("aj", {}).get("cam") or self.camera(self.X.B[k], W, H, n, p["t1"] - p["bate"], self.X.E.get("focos", {}).get(k), alvo=.30)
        c, K = self.tx["so", n]; q = self.janela(k, K, min(1, max(0, d) / (p["t1"] - p["bate"])), W, H); z = 1.10 - .10 * u; q = cv2.warpAffine(q, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .4 * (1 - z)]]), (W, H)); q = desce(q, self.X.E.get("desce", {}).get(k, 0)); y = np.arange(H, dtype=np.float32); q = (q * (.80 - .42 * np.clip((y - 560) / 420, 0, 1))[:, None, None]).astype(np.uint8)
        z = 1.26 - .26 * u; h = c.shape[0]; m = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]]); cola(q, cv2.warpAffine(c, m, (W, h)) if u < 1 else c, 0, p.get("aj", {}).get("y", 1130) - h / 2); cola(q, self.credito(k), 40, TOPO); return q

    def enfeites(self, q, n, p, t):
        """tarja de cada imagem, folhinha de data e nome de quem aparece"""
        d = t - p["t0"]; cola(q, self.credito(p["ks"][0]), 40, TOPO, d / .25)
        if len(p["ks"]) > 1: cola(q, self.credito(p["ks"][1]), 40, DIV + 50, (d - .7) / .25)
        if ("e", n) not in self.tx:
            L = []; ws = self.c.ws[slice(*p["i"])]; P = types.SimpleNamespace(ini=p["t0"], d={})
            for i in range(len(ws) - 4):
                m = [norm(w[2]) for w in ws[i:i + 5]]
                if m[0].isdigit() and m[1] == "de" and m[2] in MES and m[3] == "de" and re.fullmatch(r"1[5-9]\d\d|20\d\d", m[4]) and p["tipo"] != "papel": L.append((FM.Folhinha(self.F, P, {"data": f"{int(m[0])}/{MES[m[2]]}/{m[4]}"}).rgba, 700, 760, ws[i][0])); break
            b = self.X.B[p["ks"][0]]; pl = p.get("aj", {}).get("placa")
            if pl: L.append((FM.Placa(self.F, P, {"faixa": pl["faixa"], "tx": pl.get("tx", ""), "alt": pl.get("alt", 74), "larg": 800, "tam": 28}).rgba, pl.get("x", CX), pl.get("y", 1130), p["t0"] + .25))
            elif pl is None and b.get("placa") and p["tipo"] != "dupla" and not L: nm, tx = (b["placa"] + [""])[:2] if isinstance(b["placa"], list) else (b["placa"], ""); L.append((FM.Placa(self.F, P, {"faixa": nm, "tx": tx, "alt": 74, "larg": 800, "tam": 28}).rgba, CX, 1130, p["t0"] + .25))
            self.tx["e", n] = L
        for r, x, y, t0 in self.tx["e", n]: u = 1 - (1 - min(1, max(0, (t - t0) / .35))) ** 3; cola(q, r, x - r.shape[1] / 2, y - r.shape[0] / 2 + 24 * (1 - u), u)

    # ---------- capa e fecho
    def capa(self):
        """foto forte em cima, título composto embaixo, longe das pontas que a grade do perfil corta"""
        if self.capa_ is None:
            c = self.c.capa; k = c["foto"]; b = self.X.B[k]; h = 1290; K = c.get("cam") or self.camera(b, W, h, 1, 0, c.get("foco"), alvo=.42, ocupa=(.12, .80)); f = self.janela(k, K, 0, W, h); q = np.full((H, W, 3), TIP.PRETO, np.uint8); y = np.arange(h, dtype=np.float32); a = (1 - .55 * np.clip((230 - y) / 230, 0, 1)) * (1 - np.clip((y - 830) / 440, 0, 1) ** 1.5); q[:h] = (f * a[:, None, None] + np.array(TIP.PRETO, np.float32) * (1 - np.clip((y - 830) / 440, 0, 1) ** 1.5 * -1 - 1 if False else np.clip((y - 830) / 440, 0, 1) ** 1.5)[:, None, None]).astype(np.uint8)
            g = 2; im = Image.new("RGBA", (W * g, 900 * g), (0, 0, 0, 0)); D = ImageDraw.Draw(im); L = [x for x in c["titulo"].upper().split("|") if x]; y = 20 * g; x0 = 60 * g; lar = 900 * g; f0 = TIP.tipo("mono", 34 * g); s = (c.get("rotulo") or self.X.E.get("assunto") or "").upper(); x = x0; D.rectangle([x0 - 12 * g, y - 4 * g, x0 + sum(f0.getlength(ch) + 5 * g for ch in s) + 8 * g, y + 46 * g], fill=(*TIP.PRETO, 215))
            for ch in s: D.text((x, y), ch, font=f0, fill=(*TIP.OURO, 255)); x += f0.getlength(ch) + 5 * g
            y += 66 * g; tam = 230 * g; ft = TIP.tipo("titulo", tam)
            while max(ft.getlength(l) for l in L) > lar: tam *= .97; ft = TIP.tipo("titulo", tam)
            th = ft.getbbox("H"); y += 16 * g if re.search("[ÁÉÍÓÚÂÊÔÃÕ]", L[0]) else 0
            for l in L: D.text((x0 - ft.getbbox(l)[0], y - th[1]), l, font=ft, fill=(*TIP.CREME, 255)); y += th[3] - th[1] + int(ft.size * .24)
            fx = (c.get("faixa") or "").upper()
            if fx:
                y += 6 * g; ff = TIP.tipo("titulo", 66 * g)
                while ff.getlength(fx) > lar - 60 * g: ff = TIP.tipo("titulo", ff.size - 2)
                bb = ff.getbbox(fx); w, al = bb[2] - bb[0] + 56 * g, int((bb[3] - bb[1]) * 1.6); z = Image.new("RGBA", im.size, (*TIP.OURO, 0)); Z = ImageDraw.Draw(z); Z.rectangle([x0, y, x0 + w, y + al], fill=(*TIP.OURO, 255)); Z.text((x0 + 28 * g - bb[0], y + (al - bb[3] + bb[1]) / 2 - bb[1]), fx, font=ff, fill=(*TIP.PRETO, 255)); im.alpha_composite(z.rotate(1.4, center=(x0 + w / 2, y + al / 2), resample=Image.BICUBIC)); y += al
            r = np.asarray(im.resize((W, 900), Image.LANCZOS)).astype(np.float32); self.base_capa = y / g; cola(q, r, 0, 1545 - y / g); self.capa_ = q
        return self.capa_

    def fecho(self, p, t):
        """a miniatura do dossiê, para a pessoa reconhecer o vídeo no canal"""
        if self.fim_ is None:
            fs = [f"{self.X.V}/saidas/{self.X.slug}-thumbnail.jpg", *[os.path.join(self.X.V, "saidas", f) for f in sorted(os.listdir(f"{self.X.V}/saidas")) if "thumb" in f or "capa" in f]]; f = next((f for f in fs if os.path.isfile(f) and f.endswith((".jpg", ".png"))), None)
            if not f: raise SystemExit("falta a miniatura do vídeo longo em saidas/")
            m = cv2.cvtColor(cv2.imdecode(np.fromfile(f, np.uint8), 1), cv2.COLOR_BGR2RGB); q = cv2.resize(cv2.GaussianBlur(cv2.resize(m[:, m.shape[1] // 2 - m.shape[0] // 4:m.shape[1] // 2 + m.shape[0] // 4], (60, 106), interpolation=cv2.INTER_AREA), (0, 0), 4), (W, H), interpolation=cv2.INTER_CUBIC); q = (q * .30).astype(np.uint8); m = cv2.resize(m, (940, 529), interpolation=cv2.INTER_AREA).astype(np.float32); self.mini = FM.solto(cv2.copyMakeBorder(m, 8, 8, 8, 8, cv2.BORDER_CONSTANT, value=TIP.CREME), -1.)
            pl = FM.Placa(self.F, types.SimpleNamespace(ini=0, d={}), {"faixa": "DOSSIÊ COMPLETO", "tx": "no canal PopDocsBrasil", "alt": 104, "tam": 40, "larg": 860}); self.fx = pl.rgba; self.fim_ = q
        d = t - p["t0"]; q = self.fim_.copy(); e = 1 - (1 - min(1, d / .4)) ** 3; cola(q, self.mini, W / 2 - self.mini.shape[1] / 2, 660 - self.mini.shape[0] / 2 + 60 * (1 - e)); u = 1 - (1 - min(1, max(0, d - .35) / .35)) ** 3; cola(q, self.fx, W / 2 - self.fx.shape[1] / 2, 1130 - self.fx.shape[0] / 2 + 24 * (1 - u), u); return q

    def quadro(self, t):
        c = self.c; tc = c.t_capa; n = max(0, sum(p["t0"] <= t + 1e-6 for p in c.planos) - 1); p = c.planos[n]
        if t < tc: z = 1 + .012 * t; q = cv2.warpAffine(self.capa(), np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .42 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR); cola(q, self.selo, W - 48 - 108, TOPO + 10); return q
        q = self.cena(n, t); tr = p.get("aj", {}).get("troca") if p["tipo"] != "soco" else None; x0 = tc if t - tc < .5 and p["tipo"] != "soco" else p["t0"] if (tr == "faixa" if tr else p.get("passa")) or p["tipo"] == "fim" else -9; u = (t - x0) / .42
        if u < 1:                                                  # a faixa dourada sobe e descobre a parte nova
            a = self.capa().copy() if x0 == tc else self.cena(n - 1, p["t0"] - 1e-3); y = int(H + 60 - (H + 140) * suave(u)); q = self.faixa(a, q[max(0, y - INC // 2):] if y - INC // 2 > 0 else q, y) if y - INC // 2 > 0 else q
        elif n and x0 == -9 and p["tipo"] != "soco" and tr != "corte" and c.planos[n - 1]["tipo"] != "soco" and (v := (t - p["t0"]) / .30) < 1: q = self.passagem(self.cena(n - 1, p["t0"] - 1e-3), q, v, self.TROCA.get(tr, n))
        if p["tipo"] != "fim":
            s = c.partes[c.ws[p["i"][0]][3]]["src"]
            if s:
                if ("s", s) not in self.tx: self.tx["s", s] = fonte_img(s)
                r = self.tx["s", s]; cola(q, r, CX - r.shape[1] / 2, LEG + (150 if self.X.E.get("legenda") else 128))
        modo = self.X.E.get("legenda")
        for k, (a, b, r) in enumerate(self.leg):
            if a <= t < b and self.tx.setdefault(("rp", k), self.repete(k)): continue
            if modo and a <= t < b:
                n_ = max(0, sum(h <= t for h in c.horas[k]) - 1)
                if ("lg", k, n_) not in self.tx: self.tx["lg", k, n_] = viva_img(self.ls[k], n_, modo)
                r = self.tx["lg", k, n_]; cola(q, r, 0, LEG - 14 - r.shape[0] / 2, min(1, (t - a) / .07 + .4))
            elif a <= t < b: cola(q, r, 0, LEG - r.shape[0] / 2, min(1, (t - a) / .07 + .4))
        cola(q, self.selo, W - 48 - 108, TOPO + 10); return q


# ------------------------------------------------------------------ conferência
def confere(X, P):
    """[(gravidade, segundo, o quê)]; gravidade 2 = tem de mudar"""
    c = P.c; R = []; diz = lambda g, t, s: R.append((g, t, s))
    if c.dur > 60: diz(2, 0, f"{c.dur:.0f} s: passa de um minuto")
    elif c.dur > 55 or c.dur < 20: diz(1, 0, f"{c.dur:.0f} s de duração")
    if norm(c.ws[0][2])[:1] == "s" or norm(c.ws[0][2])[:2] in ("ce", "ci"): diz(2, 0, f'começa com som de "s" ("{c.ws[0][2]}"): a voz sai com chiado')
    P.capa()
    if 1545 - P.base_capa < 640: diz(2, 0, "título da capa alto demais: sobe em cima da foto")
    if len(c.vazio) > 2: diz(1, 0, f'{len(c.vazio)} frases com imagem da reserva: "' + '", "'.join(x[:34] for x in c.vazio) + '"')
    for n, p in enumerate(c.planos):
        if p["tipo"] in ("grafico", "numero"):                     # o que está escrito no gráfico não pode ser o mesmo que a legenda diz embaixo
            tem = {norm(x) for x in (GR.palavras(p["texto"]) if p["tipo"] == "grafico" else p["texto"].replace("|", " ")).split()}
            for k, (a_, b_, _) in enumerate(P.leg):
                if p["t0"] <= (a_ + b_) / 2 < p["t1"] and not P.repete(k) and (rp := [x for l in P.ls[k] for x in l if len(norm(x)) > 3 and norm(x) in tem]): diz(1 if p["texto"].startswith(("@mapa", "@rota", "@ano", "@data", "@periodo")) else 2, p["t0"], f'"{p["texto"]}" repete a legenda ({" ".join(rp)})')
        if p["tipo"] == "grafico" and (e := GR.confere(p["texto"])): diz(2, p["t0"], f'gráfico "{p["texto"]}": {e}')
        if p["tipo"] == "fim": continue
        d = p["t1"] - p["t0"]
        if d > 6: diz(1, p["t0"], f"{d:.1f} s na mesma imagem")
        if d < 1.0: diz(1, p["t0"], f"plano de só {d:.1f} s")
        for k in p["ks"]:
            if (f := c.fora(k, *p["i"])): diz(2 if f > 25 and not {norm(w) for w in re.findall(r"[A-ZÁÉÍÓÚ][\wÀ-ÿ]{3,}", X.pc.credito(k)["cap"])} & {norm(w[2]) for w in c.ws[slice(*p["i"])]} else 1, p["t0"], f'"{k}" é de {X.pc.credito(k)["ano"]} e a voz fala de {", ".join(map(str, c.epoca(*p["i"])))}')
            if not X.pc.credito(k)["credito"]: diz(2, p["t0"], f'"{k}" sem crédito')
        if p["tipo"] in ("cheia", "dupla"):
            q = P.cena(n, p["t0"] + d / 2)
            for j, k in enumerate(p["ks"]):
                b = X.B[k]; w, h = (W, H) if p["tipo"] == "cheia" else (W, DIV + INC // 2 + 6) if j == 0 else (W, H - DIV + INC // 2 + 6); K = P.tx["k", n] if p["tipo"] == "cheia" else P.tx["k", n][j]; e = w / (min(z[2] for z in K) * b["w"]); v0 = 0 if j == 0 else DIV - INC // 2
                if e * b["w"] / b["util"] > 3.0: diz(2 if e * b["w"] / b["util"] > 3.6 else 1, p["t0"], f'"{k}" ampliada {e * b["w"] / b["util"]:.1f}x (borrada)')
                for z in K:
                    l, v = z[2], z[2] * b["a"] * h / w; F = [r for r in b["rostos"] if r[3] / v * h > 120]
                    for x, y, a, al, _ in F:
                        u = max(0, min(x + a, z[0] + l / 2) - max(x, z[0] - l / 2)) / a; yy = v0 + (y - z[1] + v / 2) / v * h; y2 = yy + al / v * h
                        if .15 < u < .85 and a * al > .4 * F[0][2] * F[0][3]: diz(1, p["t0"], f'"{k}" corta um rosto na borda'); break
                        if u >= .85 and y2 > LEG - 110 and yy < LEG + 110: diz(1, p["t0"], f'"{k}": a legenda cobre um rosto'); break
    for a, b, _ in P.leg:
        if b - a < .45: diz(1, a, f"legenda de só {b - a:.2f} s")
    return sorted(set(R), key=lambda x: (-x[0], x[1]))


# ------------------------------------------------------------------ saídas
def grava(X, P, out):
    c = P.c; tmp = f"{X.WD}/{c.nome}"; (np.clip(c.som, -1, 1) * 32767).astype(np.int16).tofile(tmp + ".pcm"); T = X.cfg.get("musicas") or [X.cfg["music"]]; mus = os.path.join(X.V, T[c.d.get("musica", 0) % len(T)]["file"]); e = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", tmp + ".pcm", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr; g = -14.5 - float(re.search(r'"input_i" : "([-\d.]+)"', e)[1]); vol = float(X.cfg.get("music_volume", .2)); lim = "alimiter=limit=0.86:attack=5:release=250:asc=1:level=false"
    af = f"[1:a]volume={g}dB,{lim},aformat=channel_layouts=stereo,asplit=2[n][sc];[2:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol * 1.25}[mu];[mu][sc]sidechaincompress=threshold=0.02:ratio=5:attack=40:release=700{getattr(c, "sobe", "")}[d];[n][d]amix=inputs=2:normalize=0:duration=first,{lim},afade=t=out:st={c.dur - .45:.3f}:d=0.45[a]"
    # AJUSTE PONTUAL: o corpo e o fim (a miniatura do longo) são desenhados em separado e guardados; o som entra por cima, sem redesenhar nada
    n = int(c.dur * FPS); fim = c.planos[-1]; corte = min(n, math.ceil(fim["t0"] * FPS - 1e-6)) if fim.get("tipo") == "fim" else n; d = f"{X.WD}/pedacos"; os.makedirs(d, exist_ok=True); h = assina(X, c, P, True); hf = hashlib.sha1((h + mini_do_fim(X)).encode()).hexdigest()[:16]
    L = [(f"{d}/{c.nome}-corpo-{h}.mp4", 0, corte)] + ([(f"{d}/{c.nome}-fim-{hf}.mp4", corte, n)] if corte < n else [])
    for f, a, b in L:
        if os.path.exists(f): print(f"{c.nome}: {'corpo' if a == 0 else 'fim'} aproveitado", flush=True); continue
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709", "-video_track_timescale", "90000", f + ".parte.mp4"], stdin=subprocess.PIPE)
        for i in range(a, b):
            p.stdin.write(P.quadro(i / FPS).tobytes())
            if i % 150 == 0: print(f"{c.nome} {i}/{n} quadros", flush=True)
        p.stdin.close()
        if p.wait(): raise SystemExit("o ffmpeg falhou")
        os.replace(f + ".parte.mp4", f)
    usa = {os.path.basename(f) for f, _, _ in L}; [os.remove(f"{d}/{x}") for x in os.listdir(d) if re.match(re.escape(c.nome) + r"-(corpo|fim)-[0-9a-f]{16}\.mp4$", x) and x not in usa]
    open(tmp + ".txt", "w", encoding="utf-8").write("".join("file '" + os.path.abspath(f).replace(os.sep, "/") + "'\n" for f, _, _ in L))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", tmp + ".txt", "-f", "s16le", "-ar", "48000", "-ac", "1", "-i", tmp + ".pcm", "-stream_loop", "-1", "-i", mus, "-filter_complex", af, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{c.dur:.3f}", "-movflags", "+faststart", out + ".parte.mp4"], check=True); os.remove(tmp + ".txt")
    os.replace(out + ".parte.mp4", out); os.remove(tmp + ".pcm"); salva(P.quadro(0), out[:-4] + "-capa.jpg", 93)


def salva(im, f, q=88): cv2.imencode(".jpg", im[..., ::-1], [1, q])[1].tofile(f)


def folha(P, ts, col, larg):
    A = []
    for t in ts: f = cv2.resize(P.quadro(t), (larg, larg * 16 // 9), interpolation=cv2.INTER_AREA).copy(); cv2.putText(f, f"{t:.1f}", (6, larg * 16 // 9 - 8), 0, .5, (255, 200, 60), 1, cv2.LINE_AA); A.append(f)
    while len(A) % col: A.append(np.zeros_like(A[0]))
    return np.vstack([np.hstack(A[i:i + col]) for i in range(0, len(A), col)])


def textos(X, C):
    """publicar.txt: um bloco por dia, pronto para colar, com fontes e créditos do que aparece de verdade"""
    M, Y = X.M, X.M.YT; dia = datetime.date.fromisoformat(X.E.get("comeca") or str(datetime.date.today())); link = M.LINK or "[cole aqui o link do vídeo completo]"; mus = (X.cfg.get("musicas") or [X.cfg["music"]]); L = [f'OS 7 SHORTS DO DOSSIÊ: {Y["titulo"]}', "Um por dia. Envie o mp4 sem mudar nada, escolha a capa pelo primeiro quadro e ligue o Short ao vídeo completo em \"Vídeo relacionado\".", ""]
    for n, c in enumerate(C):
        d = dia + datetime.timedelta(n); F = [(k, X.pc.F[k]) for k in c.usadas]; tg = ", ".join(dict.fromkeys(x.strip() for y in (Y["tags"], c.tags, "shorts") for x in (y or "").split(",") if x.strip())); L += ["=" * 70, f'DIA {n + 1} · {FM.SEMANA[d.weekday()]}, {d.day} de {FM.MESES[d.month - 1]} · {X.slug}-{c.nome}.mp4 ({c.dur:.0f} s)', "=" * 70, "", "TÍTULO (escolha um)", *[t + " #shorts" for t in c.yt], "", "DESCRIÇÃO", c.desc, "", f"O dossiê completo está no canal @PopDocsBrasil: {link}", "Fontes no comentário fixado.", f'Narração: voz sintética (ElevenLabs). Música: {mus[c.d.get("musica", 0) % len(mus)]["credit"]}.', "", Y["hashtags_shorts"], "",
              "TAGS", tg, "", "COMENTÁRIO FIXADO", *([c.d["pergunta"], ""] if c.d.get("pergunta") else []), f"O dossiê completo: {link}", "", "Fontes:", *[f"- {M.F[k][0]}: {M.F[k][1]}" for k in c.fontes], "", "Imagens:", *[f'- {f["cap"]}: {f.get("credit", "")} · {f.get("source", "")}' for _, f in F], ""]
        if any(len(t) + 8 > 100 for t in c.yt): print(f"   {c.nome}: título com mais de 100 caracteres")
    s = "\n".join(L); ruim = [x for x in ("wikipedia.org", "wikipédia") if x in s.lower()]
    if ruim: raise SystemExit("a Wikipédia aparece nos textos: troque a fonte no roteiro.py")
    return s


def propor(X):
    """rascunho da semana: primeiro os Shorts que o roteiro.py já tem; depois, capítulos do longo (a pergunta do capítulo, falada, é o gancho), do mais forte ao mais fraco"""
    L = [{"nome": n, "voz": [[n, i] for i, c in enumerate(s["cenas"]) if "no canal" not in c["n"]]} for n, s in X.cur.items()]; ult = next(iter(X.cur.values()))["cenas"] if X.cur else []; cta = next(([n, i, "O dossiê", "PopDocsBrasil"] for n, s in X.cur.items() for i, c in enumerate(s["cenas"]) if "O dossiê completo" in c["n"] and "PopDocsBrasil" in c["n"]), None); caps = [i for i, s in enumerate(X.S) if s["t"] == "chapter"] + [len(X.S)]; ja = {w for s in X.cur.values() for c in s["cenas"] for w in map(norm, c["n"].split()) if len(w) > 4}; K = []
    for a, b in zip(caps, caps[1:]):
        t = X.D.F.P[a]["dur"]; v = [["longo", a]]; tx = X.S[a].get("n", "")
        for c in range(a + 1, b):
            if not X.S[c].get("n") or t + X.D.F.P[c]["dur"] > 50 or X.S[c]["t"] in ("chapter", "end"): break
            v.append(["longo", c]); t += X.D.F.P[c]["dur"]; tx += " " + X.S[c]["n"]
        ws = {norm(w) for w in tx.split() if forte(w)}; novo = 1 - len(ws & ja) / max(1, len(ws)); forca = 3 * novo + .25 * len(re.findall(r"\d+", tx)) + .5 * tx.count("?") + .3 * len(re.findall(r"primeir|nunca|só |único|mas |último", tx)) - (3 if t < 22 else 0); im = max(X.B, key=lambda k: max([0] + [1 + X.B[k]["util"] / 9000 for c, *_ in X.P.get(k, []) if a < c < b])); tit = X.S[a].get("name") or X.S[a].get("n", ""); K.append((forca, {"nome": f"cap{X.S[a].get('num', a)}", "voz": v, "capa": {"foto": im, "titulo": "|".join(FM.Placa.iguais(tit.upper(), TIP.tipo("titulo", 100), 700)), "faixa": ""}, "yt": [tit], "desc": tx[:220]}))
    L += [d for _, d in sorted(K, key=lambda x: -x[0])[:max(0, 7 - len(L))]]; return {"assunto": X.cfg.get("brand", "").split("DOSSIÊ")[-1].strip() or X.slug.upper(), "comeca": str(datetime.date.today() + datetime.timedelta(1)), "chamada": cta, "legenda": "faixa", "ritmo": 1.0, "shorts": L[:7]}


def pintor(X, c):
    if not c.d.get("pergunta_resposta"): return Pintor(X, c)
    import pergunta; return pergunta.Pergunta(X, c)          # pergunta, tempo para pensar e resposta


def mini_do_fim(X):
    """a impressão digital da miniatura do longo, que fecha todos os Shorts"""
    f = f"{X.V}/saidas/{X.slug}-thumbnail.jpg"; return hashlib.sha1(open(f, "rb").read()).hexdigest()[:16] if os.path.exists(f) else ""


def CODIGO(): return hashlib.sha1("".join(open(f"{AQUI}/{x}.py", encoding="utf-8").read() for x in ("semana", "filme", "graficos", "tipografia", "mesa")).encode()).hexdigest()


def assina(X, c, P, so_imagem=False):
    """muda quando muda qualquer coisa que se vê ou se ouve no Short: a direção dele, os tempos, a voz, a música, as imagens e os créditos. so_imagem: sem a voz e a música, para saber se o desenho guardado ainda serve"""
    ims = sorted({k for p in c.planos for k in p["ks"]} | set(getattr(c, "usadas", [])) | {k for k in (c.d.get("capa", {}).get("foto"),) if k in X.pc.F}); T = X.cfg.get("musicas") or [X.cfg["music"]]; tira = ("shorts", "comeca", "assunto")
    x = json.dumps([{k: v for k, v in c.d.items() if k not in ("yt", "desc", "tags")}, {k: v for k, v in X.E.items() if k not in tira and not isinstance(v, dict)}, {k: {i: j for i, j in v.items() if i in ims} for k, v in X.E.items() if k not in tira and isinstance(v, dict)}, c.planos, c.ws, P.ls if hasattr(P, "ls") else 0, [(k, X.pc.credito(k), X.B.get(k), os.path.getsize(X.pc.arquivo(k))) for k in ims], *([] if so_imagem else [T[c.d.get("musica", 0) % len(T)]["file"], X.cfg.get("music_volume", .2), mini_do_fim(X)]), *([X.cfg["thumb"]["v"]] if (X.cfg.get("thumb") or {}).get("v") else []), *([cores.marca()] if cores.KIT else [])], ensure_ascii=False, sort_keys=True, default=str)
    if so_imagem: return hashlib.sha1((x + CODIGO()).encode()).hexdigest()[:16]
    return hashlib.sha1(x.encode() + (np.clip(c.som, -1, 1) * 32767).astype(np.int16).tobytes()).hexdigest()[:16]


def um(pasta, nome):
    """grava um Short (roda num processo só dele)"""
    X = Dossie(pasta); c = Curta(X, next(d for d in X.E["shorts"] if d["nome"] == nome)); os.makedirs(f"{X.V}/saidas/semana", exist_ok=True); grava(X, pintor(X, c), f"{X.V}/saidas/semana/{X.slug}-{nome}{'-TESTE' if '--teste' in sys.argv else ''}.mp4"); print(f"   {nome}: {c.dur:.0f} s", flush=True)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    a = sys.argv[1:]; pasta = a[0]
    if "--um" in a: um(pasta, a[2]); sys.exit()
    X = Dossie(pasta); arq = f"{X.V}/semana.json"
    if "--voz" in a: import voz_semana; voz_semana.grava(X.V); sys.exit()
    if "--propor" in a:
        if os.path.exists(arq): raise SystemExit("semana.json já existe: apague ou edite")
        json.dump(propor(X), open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("rascunho em", arq); sys.exit()
    if not X.E: raise SystemExit("falta o semana.json: rode com --propor")
    q = a[a.index("--quadros") + 1] if "--quadros" in a else None; so = [x for x in a[1:] if not x.startswith("--") and x != q]; D = [d for d in X.E["shorts"] if not so or d["nome"] in so]; C, mal = [], 0; AS = {}; gv = f"{X.WD}/gravados.json"; ja = J(gv, {}); os.makedirs(f"{X.V}/previas", exist_ok=True)
    if len(X.E["shorts"]) != 7: print(f'   são {len(X.E["shorts"])} Shorts; a semana tem 7')
    for d in D:
        c = Curta(X, d); P = pintor(X, c); R = confere(X, P) if type(P) is Pintor else []; C.append(c); AS[c.nome] = assina(X, c, P); mal += sum(g > 1 for g, *_ in R); print(f"{c.nome}: {c.dur:.1f} s, {len(c.planos)} planos", *[f'   {"!!" if g > 1 else " ."} {t:.1f}  {s}' for g, t, s in R], sep="\n", flush=True)
        if q: salva(folha(P, [float(x) for x in q.split(",")], 4, 540), f"{X.V}/previas/semana-{c.nome}.jpg")
        elif "--final" not in a and type(P) is not Pintor: salva(folha(P, [.3, P.T1 + 1.5, P.TJ - .1, P.TJ + .4, c.dur - .3], 5, 300), f"{X.V}/previas/semana-{c.nome}.jpg")
        elif "--final" not in a: salva(folha(P, [.3] + [min(p["t1"] - .1, max(p["t0"] + (p["t1"] - p["t0"]) * .62, c.t_capa + .6)) for p in c.planos], 7, 300), f"{X.V}/previas/semana-{c.nome}.jpg")
    mp4 = lambda n: f"{X.V}/saidas/semana/{X.slug}-{n}.mp4"
    if "--marca" in a: json.dump({**ja, **{n: h for n, h in AS.items() if os.path.exists(mp4(n))}}, open(gv, "w", encoding="utf-8"), indent=1); print("marcados:", *[n for n in AS if os.path.exists(mp4(n))]); sys.exit()
    if "--final" in a:
        if mal and "--assim" not in a: raise SystemExit("há defeito para corrigir antes de gravar")
        teste = "--teste" in a; fila = [d["nome"] for d in D if teste or "--tudo" in a or ja.get(d["nome"]) != AS[d["nome"]] or not os.path.exists(mp4(d["nome"]))]; rod = []; print(f"{len(fila)} para gravar, {len(D) - len(fila)} já prontos", flush=True)
        while fila or rod:
            while fila and len(rod) < 3: n = fila.pop(0); rod.append((n, subprocess.Popen([sys.executable, "-X", "utf8", os.path.abspath(__file__), pasta, "--um", n, *(["--teste"] if "--teste" in a else [])])))
            n, p = rod.pop(0)
            if p.wait(): raise SystemExit(f"{n} falhou")
            if not teste: ja[n] = AS[n]; json.dump(ja, open(gv, "w", encoding="utf-8"), indent=1)
        if "--teste" not in a: open(f"{X.V}/saidas/semana/publicar.txt", "w", encoding="utf-8").write(textos(X, C if not so else [pintor(X, Curta(X, d)).c for d in X.E["shorts"]]))
        print("prontos em", f"{X.V}/saidas/semana")
