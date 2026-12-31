"""O desenho dos Shorts: cortes rápidos, fotos em tela cheia e texto animado palavra por palavra.

Usa o som que o motor já fez para o Short e as fotos do episódio. Os quadros 16:9 das cenas só entram quando uma parte
pede "card". Não gera voz nova.

Campos visuais de cada Short no shorts.json, todos opcionais:
  cenas[].fotos   imagens desta parte, na ordem em que entram: ids do fotos.json do episódio, ou "card" para o
                  quadro da própria cena (o desenho com texto), ou {"foto": id, "recorte": [x0,y0,x1,y1], "foco": [x,y]}:
                  a foto preenche a tela toda mesmo deitada; recorte tira bordas e foco (0 a 1) escolhe o ponto central.
                  "leg": "FOTO DE 2013" mostra uma legenda pequena sob a etiqueta (use quando a foto não é da época narrada).
                  "negativo": true inverte um desenho de fundo branco, para a legenda aparecer. Sem fotos: ["card", foto de fundo da cena].
  destaques       palavras que ficam em amarelo (anos com 4 dígitos já ficam)
  gigantes        palavras que entram sozinhas, enormes, com tremor e clarão, na hora em que são ditas
  capa            capa vertical (ver capas.py). Ela também é a primeira imagem do vídeo, por "seg" segundos (padrão 0.5; 0 desliga):
                  é o que aparece logo de cara no feed e o quadro que se escolhe como capa no celular. A voz não muda de tempo.
  corte           duração alvo de cada corte, em segundos (padrão 1.8)

O tempo de cada palavra vem do reconhecimento de fala (faster-whisper, roda no PC, grátis) casado com o texto
conhecido da narração. Sem faster-whisper, o tempo é estimado pelo tamanho das palavras dentro de cada legenda.
Saída: videos/<slug>/saidas/shorts/<slug>-<nome>[-TESTE]-vertical.mp4
"""
import bisect, difflib, hashlib, html, json, os, re, subprocess, unicodedata
from collections import deque
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter, ImageOps

from comum import jload, jsave, limpo, work_dir, h264, ENV, H as hsh
from clips import find_bg, still

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
AMARELO, BRANCO = '#FFD400', '#FFFFFF'
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=IBM+Plex+Mono:wght@500&display=swap">'
BASE = FONT + '<style>*{box-sizing:border-box;margin:0}body{background:transparent;color:#F2F2F2;font-family:Oswald,sans-serif}</style>'
Y_TEXTO = 1250          # centro vertical do bloco de legenda
LARG_MAX = 960


def arq_hash(p): return hashlib.sha1(open(p, 'rb').read()).hexdigest()[:16] if p and os.path.exists(p) else None
def norm(w): return unicodedata.normalize('NFC', re.sub(r'[^\w]', '', w.lower()))
def ease(x): x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3
def tsec(s): h, m, r = s.split(':'); sec, ms = r.split(','); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


# ---------- tempo de cada palavra ----------
def palavras(D, slug, SUF, wav, P):
    """[(início, fim, palavra do texto)] para toda a narração do Short. Fica em cache em dinamico/palavras.json."""
    srt = f'{D}/saidas/{slug}{SUF}-legendas.srt'
    cues = []
    for blk in open(srt, encoding='utf-8').read().strip().split('\n\n'):
        ln = blk.split('\n'); a, b = ln[1].split(' --> '); cues.append((tsec(a), tsec(b), ' '.join(ln[2:]).split()))
    texto = [w for _, _, ws in cues for w in ws]
    cache = os.path.join(D, 'dinamico', 'palavras.json'); c = jload(cache)
    chave = [arq_hash(srt), arq_hash(wav), 3]   # pelo conteúdo: só ouve de novo quando a narração muda. 3 = versão do alinhamento
    if c and c.get('chave') == chave: return [tuple(x) for x in c['palavras']]
    # estimativa pelo tamanho (também serve de reserva para palavras que o reconhecimento não achar)
    est = []
    for a, b, ws in cues:
        pes = [len(w) + 2 + (3 if w[-1] in ',.:;?!' else 0) for w in ws]; t = a
        for w, p in zip(ws, pes):
            d = (b - a) * p / sum(pes); est.append([t, t + d, w]); t += d
    try:
        from faster_whisper import WhisperModel
        from semana import ouvinte; m = ouvinte('small')   # na placa de vídeo quando há memória livre: 10 vezes mais rápido
        som = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', wav, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                                           capture_output=True, check=True).stdout, np.float32)
        casadas = 0; k0 = 0
        for p in P:   # uma parte do Short por vez: num trecho longo o reconhecimento às vezes pula frases inteiras
            n = sum(len(x[2].split()) for x in p['subs']); W1 = est[k0:k0 + n]; k0 += n
            if not W1: continue
            a0 = p['start']; b0 = a0 + p['dur']
            segs, _ = m.transcribe(som[int(a0 * 16000):int(b0 * 16000)], language='pt', word_timestamps=True, initial_prompt=' '.join(w[2] for w in W1)[:800])
            rec = [(a0 + x.start, a0 + x.end, norm(x.word)) for s in segs for x in s.words]
            sm = difflib.SequenceMatcher(a=[norm(w[2]) for w in W1], b=[r[2] for r in rec], autojunk=False); ok = set()
            for bl in sm.get_matching_blocks():
                if bl.size == 1 and abs(rec[bl.b][0] - W1[bl.a][0]) > 1.5: continue   # palavra solta longe do lugar esperado ("em", "de"): par falso
                for k in range(bl.size): W1[bl.a + k][0], W1[bl.a + k][1] = rec[bl.b + k][0], rec[bl.b + k][1]; ok.add(bl.a + k)
            casadas += len(ok); i = 0
            while i < len(W1):   # palavras sem par (números, nomes): repartem o tempo entre as vizinhas que acharam par
                if i in ok: i += 1; continue
                j = i
                while j < len(W1) and j not in ok: j += 1
                if ok:
                    t = W1[i - 1][1] if i else W1[0][0]; fim = W1[j][0] if j < len(W1) else max(W1[-1][1], t + 0.12 * (j - i))
                    t = min(t, fim); tam = sum(len(w[2]) + 2 for w in W1[i:j])
                    for w in W1[i:j]: d = (fim - t) * (len(w[2]) + 2) / tam; w[0], w[1] = t, t + d; t += d
                i = j
        for i, w in enumerate(est):
            ant = est[i - 1][1] if i else 0
            if w[0] < ant: w[0] = ant
            if w[1] <= w[0]: w[1] = w[0] + 0.12
        print(f'  tempos das palavras: reconhecimento de fala ({casadas}/{len(texto)} casadas)', flush=True)
    except ImportError:
        print('  tempos das palavras: estimados (instale faster-whisper para sincronizar com a fala)', flush=True)
    os.makedirs(os.path.dirname(cache), exist_ok=True); jsave({'chave': chave, 'palavras': est}, cache)
    return [tuple(x) for x in est]


def grupos(pal, gigantes):
    """Junta as palavras em blocos de até 3 (ou 18 letras), quebrando na pontuação. Palavra gigante fica sozinha."""
    out, g = [], []
    for p in pal:
        if norm(p[2]) in gigantes:
            if g: out.append(g); g = []
            out.append([p]); continue
        g.append(p)
        if len(g) >= 3 or len(' '.join(x[2] for x in g)) >= 18 or p[2][-1] in ',.:;?!': out.append(g); g = []
    if g: out.append(g)
    return out


# ---------- imagens ----------
def e_arte(i): return isinstance(i, dict) and not i.get('foto')


def foto(E, key):
    """Foto do episódio como imagem RGB: qualquer extensão de img/ (jpg, png, webp) ou um quadro de um vídeo (mp4, webm)."""
    p = find_bg(os.path.join(E, 'img'), key)
    if not p: raise FileNotFoundError(f'foto "{key}" não está em img/ do episódio')
    im = still(p)
    if im is None: raise ValueError(f'não consegui ler "{os.path.basename(p)}"')
    return Image.fromarray(im[:, :, ::-1].copy())


class Imagens:
    def __init__(self, E, D, src, WD):
        self.E, self.D, self.src, self.WD, self.cache = E, D, src, WD, {}

    def arte(self, a): return os.path.join(self.WD, 'arte_' + hsh(a) + '.png')

    def card(self, t):
        out = os.path.join(self.WD, f'card_{t:.2f}.png')
        if not os.path.exists(out):
            subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', self.src, '-frames:v', '1', out], check=True)
        return out

    def base(self, c):
        arte = e_arte(c['img']); tela = isinstance(c['img'], dict) and not arte   # tela: foto que preenche a tela, com recorte e foco
        k = hsh(c['img']) if arte or tela else (c['img'], c.get('t_card'))
        if k in self.cache: return self.cache[k]
        card = c['img'] == 'card'
        BW, BH = int(W * 1.25), int(H * 1.25)
        if arte:   # arte vertical própria (1080x1920): no zoom 1 aparece inteira
            self.cache[k] = Image.open(self.arte(c['img'])).convert('RGB'); return self.cache[k]
        im = Image.open(self.card(c['t_card'])).convert('RGB') if card else foto(self.E, c['img']['foto'] if tela else c['img'])
        if tela and c['img'].get('recorte'):
            x0, y0, x1, y1 = c['img']['recorte']; im = im.crop((int(im.width * x0), int(im.height * y0), int(im.width * x1), int(im.height * y1)))
        if tela and c['img'].get('negativo'): im = ImageOps.invert(im)   # desenho técnico em fundo branco vira traço branco no preto
        cobre = lambda x: x.resize((max(BW, round(x.width * max(BW / x.width, BH / x.height))), max(BH, round(x.height * max(BW / x.width, BH / x.height)))), Image.LANCZOS)
        # foto em pé e grande o bastante: tela cheia. Deitada, pequena ou quadro de texto: inteira sobre fundo desfocado
        cheia = tela or not card and im.height >= im.width * 1.15 and im.height >= 1200
        if cheia:
            cv = cobre(im); fx, fy = (c['img'].get('foco') if tela else None) or (0.5, 0.3)
            x = int((cv.width - BW) * fx); y = int((cv.height - BH) * fy); out = cv.crop((x, y, x + BW, y + BH))
        else:
            bg = cobre(im); bg = bg.crop(((bg.width - BW) // 2, (bg.height - BH) // 2, (bg.width - BW) // 2 + BW, (bg.height - BH) // 2 + BH))
            bg = Image.eval(bg.filter(ImageFilter.GaussianBlur(40)), lambda v: int(v * 0.5))
            s = min(W * (0.98 if card else 0.92) / im.width, H * 0.5 / im.height); fg = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
            bg.paste(fg, ((BW - fg.width) // 2, int(BH * 0.40 - fg.height / 2))); out = bg
        self.cache[k] = out; return out

    def quadro(self, c, t, tremor=(0, 0)):
        im = self.base(c); u = min(1, max(0, (t - c['t0']) / max(0.01, c['t1'] - c['t0'])))
        z0, z1 = c['z']; z = (z0 + (z1 - z0) * ease(u * 0.9 + 0.1 * u)) * (1 + 0.07 * (1 - ease((t - c['t0']) / 0.22)))   # zoom contínuo + "soco" de entrada
        f = im.width / W; cw, ch = im.width / z / f, im.height / z / f; px = c.get('pan', 0)   # fotos têm 25% de margem; artes, nenhuma
        cx = im.width / 2 + px * (im.width - cw) / 2 * (u * 2 - 1) + tremor[0]; cy = im.height / 2 + tremor[1]
        return im.resize((W, H), Image.BILINEAR, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))


def fotos_da_parte(c, s):
    """Imagens de uma parte: as do shorts.json ou, sem elas, o quadro da cena e a foto de fundo dela."""
    if c.get('fotos'): return c['fotos']
    if s.get('t') == 'photo': return [s['bg']]
    return ['card', s['bg']] if s.get('bg') and s.get('t') != 'title' else ['card']


def usa_card(sh, S):
    """True se alguma parte mostra o quadro 16:9 da cena. Se não, o motor só precisa fazer o som (bem mais rápido)."""
    return any('card' in [x for x in fotos_da_parte(c, S[c['cena'] - 1]) if isinstance(x, str)] for c in sh['cenas'])


def plano_cortes(sh, P, S, pal, alvo):
    """Lista de cortes {t0, t1, img, t_card, z, pan}: cada parte do Short é dividida em cortes de ~alvo s,
    com a troca encostada no início da palavra mais próxima."""
    inicios = [p[0] for p in pal]; cortes = []
    for i, (c, p) in enumerate(zip(sh['cenas'], P)):
        s = S[c['cena'] - 1]; a, d = p['start'], p['dur']
        fotos = fotos_da_parte(c, s)
        k = len(c['fotos']) if c.get('fotos') else max(1, round(d / alvo)); ts = [a + d * j / k for j in range(k)]
        ts = [ts[0]] + [min(inicios, key=lambda x: abs(x - t)) if inicios and abs(min(inicios, key=lambda x: abs(x - t)) - t) < 0.5 else t for t in ts[1:]]
        for j, t in enumerate(ts):
            img = fotos[j % len(fotos)]
            arte = e_arte(img)
            z = (1.0, 1.06) if arte else [(1.0, 1.14), (1.16, 1.0), (1.0, 1.22), (1.1, 1.0)][(len(cortes)) % 4]
            cortes.append(dict(t0=t, img=img, t_card=a + min(d - 0.1, max(1.5, d * 0.75)), z=z, pan=0 if arte or img == 'card' else [0, 0.5, 0, -0.5][len(cortes) % 4],
                               flash=(j == 0 and i > 0)))
    cortes.sort(key=lambda c: c['t0'])
    return cortes


# ---------- texto ----------
def render_textos(lista):
    WD = os.path.dirname(lista[0]['out']); jsave(lista, os.path.join(WD, 'lista.json'))
    subprocess.run(['node', os.path.join(HERE, 'png.js'), os.path.join(WD, 'lista.json')], check=True, env=ENV, cwd=HERE, stdin=subprocess.DEVNULL)


def html_palavra(w, cor, px):
    return BASE + (f'<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;white-space:nowrap;'
                   f'font-weight:700;font-size:{px}px;line-height:1;color:{cor};-webkit-text-stroke:{max(8, px // 11)}px #000;paint-order:stroke fill;'
                   f'text-shadow:0 8px 26px rgba(0,0,0,.85)">{html.escape(w)}</div>')


def html_arte(a, E):
    """Arte vertical própria (1080x1920), sem reaproveitar quadros do vídeo longo. Campos:
    tipo "fato" (padrão) ou "data": kicker, big, sub, src.  tipo "citacao": q, who, src.
    fundo: id de uma foto do episódio, que entra escura e desfocada atrás do texto (opcional).
    O texto fica entre 340 e 1080 px de altura, para não bater na legenda."""
    import base64, io
    bg = ''
    if a.get('fundo'):
        im = foto(E, a['fundo']); im.thumbnail((1400, 1400))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=85)
        bg = (f'<img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}" style="position:absolute;inset:-60px;width:calc(100% + 120px);'
              'height:calc(100% + 120px);object-fit:cover;filter:blur(22px) brightness(.32) saturate(.7)">')
    e = lambda k: html.escape(a.get(k, ''))
    mono = "font-family:'IBM Plex Mono',monospace"
    if a.get('tipo') == 'citacao':
        corpo = (f'<div style="font-weight:700;font-size:220px;line-height:.8;color:{AMARELO}">&ldquo;</div>'
                 f'<div style="font-weight:500;font-size:68px;line-height:1.16;margin-top:10px">{e("q")}</div>'
                 f'<div style="{mono};font-size:30px;letter-spacing:3px;margin-top:46px;opacity:.9">{e("who")}</div>')
    else:
        tam = 230 if a.get('tipo') == 'data' else 170
        tam = min(tam, int(888 / (.53 * max(map(len, a.get('big', '').split()), default=1))))   # a palavra mais longa cabe na largura (31/12/1925 saía cortado)
        corpo = (f'<div style="{mono};font-size:34px;letter-spacing:6px;opacity:.9">{e("kicker")}</div>'
                 f'<div style="font-weight:700;font-size:{tam}px;line-height:1;color:{AMARELO};margin-top:22px">{e("big")}</div>'
                 f'<div style="width:140px;height:8px;background:{AMARELO};margin:38px 0"></div>'
                 f'<div style="font-weight:500;font-size:60px;line-height:1.15">{e("sub")}</div>')
    src = f'<div style="{mono};font-size:24px;letter-spacing:1px;opacity:.7;margin-top:44px">{e("src")}</div>' if a.get('src') else ''
    return (BASE + '<div style="position:absolute;inset:0;background:#0d0c0a;overflow:hidden">' + bg + '</div>'
            '<div style="position:absolute;left:96px;right:96px;top:340px;height:740px;display:flex;flex-direction:column;justify-content:center;color:#F2F2F2">'
            + corpo + src + '</div>')


def recorta(p):
    im = Image.open(p).convert('RGBA'); bb = im.getchannel('A').getbbox()
    return im.crop((max(0, bb[0] - 4), 0, min(im.width, bb[2] + 4), im.height)) if bb else im


def fazer(D, teste=False):
    cfg = jload(f'{D}/video.json'); ep = jload(f'{D}/short.json'); slug = cfg['slug']; E = os.path.normpath(os.path.join(D, cfg.get('base', '.')))
    base_cfg = jload(os.path.join(E, 'video.json'), cfg); nome = os.path.basename(os.path.normpath(D))   # pasta shorts/<nome>/
    sh = next(s for s in jload(os.path.join(E, 'shorts.json'), []) if s['nome'] == nome)
    SUF = '-TESTE' if teste else ''; src = f'{D}/saidas/{slug}{SUF}.mp4'; WK = work_dir(slug) + ('-teste' if teste else '')
    # tempos desta renderização (teste ou final): a cópia em previas/ guarda os da voz final depois que ela existe
    S = jload(os.path.join(E, 'scenes.json')); P = jload(os.path.join(WK, 'plan.json')) or jload(os.path.join(D, 'previas', 'plan.json'))
    som = f'{D}/saidas/{slug}{SUF}-som.wav'
    if not usa_card(sh, S) and os.path.exists(som): src = som
    WD = os.path.join(D, 'dinamico'); os.makedirs(WD, exist_ok=True)
    out = os.path.join(E, 'saidas', 'shorts', f'{slug}{SUF}-vertical.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
    usadas = sorted({x for c in sh['cenas'] for a in fotos_da_parte(c, S[c['cena'] - 1]) for x in [a if isinstance(a, str) else a.get('foto') or a.get('fundo')] if x and x != 'card'} | {(sh.get('capa') or {}).get('foto') or ''} - {''})
    chave = hsh(sh, ep, base_cfg.get('title'), base_cfg.get('subtitle'), base_cfg.get('cores'), P, arq_hash(src), arq_hash(f'{D}/saidas/{slug}{SUF}-legendas.srt'), os.environ.get('FIM'),
                [arq_hash(find_bg(os.path.join(E, 'img'), k)) for k in usadas], [arq_hash(os.path.join(HERE, f)) for f in ('dinamico.py', 'capas.py', 'png.js')])
    if os.path.exists(out) and jload(os.path.join(WD, f'feito{SUF}.json')) == chave: print('  nada mudou:', out); return
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    FIM = float(os.environ.get('FIM', 3.5));   # cartão final depois da narração (o Filipe aceita passar um pouco de 60 s, 20/12/2026)
    TOTAL = dur + FIM; NF = int(round(TOTAL * FPS))
    T_FIM = dur if FIM else dur - 4   # passou de 60 s: o cartão final entra sobre os últimos 4 s

    pal = palavras(D, slug, SUF, os.path.join(WK, 'narr.wav'), P)
    destaques = {norm(w) for w in sh.get('destaques', [])}; gigantes = {norm(w) for w in sh.get('gigantes', [])}
    G = grupos(pal, gigantes)

    # imagens de texto: cada palavra em branco e em amarelo, as gigantes enormes, a etiqueta do topo e o cartão final
    lista, idx = [], {}
    for g in G:
        for (_, _, w) in g:
            gig = norm(w) in gigantes; up = w.upper().strip(',.;:') if gig else w.upper()
            for cor in ((AMARELO,) if gig else (BRANCO, AMARELO)):
                k = (up, cor, gig)
                if k not in idx:
                    idx[k] = os.path.join(WD, f'w{len(idx):03d}.png')
                    lista.append(dict(w=1080, h=440 if gig else 170, out=idx[k], html=html_palavra(up, cor, min(260, 1900 // max(1, len(up))) if gig else 112)))
    NOTA = (f'<div style="font-family:IBM Plex Mono,monospace;font-size:26px;line-height:1.4;margin-top:60px;opacity:.85">{html.escape(ep["nota"])}</div>') if ep.get('nota') else ''
    lista += [dict(w=1080, h=110, out=os.path.join(WD, 'tag.png'), html=BASE + '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;'
                   f'font-weight:700;font-size:42px;letter-spacing:4px;text-shadow:0 2px 10px #000">{html.escape(ep["titulo"])}</div>'),
              dict(w=1080, h=1920, out=os.path.join(WD, 'fim.png'), html=BASE + f'''
<div style="position:absolute;inset:0;background:rgba(11,11,11,.86)"></div>
<div style="position:absolute;left:80px;right:80px;top:640px;text-align:center">
 <div style="font-family:'IBM Plex Mono',monospace;font-size:32px;letter-spacing:6px;opacity:.85">O DOSSIÊ COMPLETO</div>
 <div style="font-weight:700;font-size:130px;line-height:1.18;margin-top:26px">{html.escape(base_cfg.get('title', ''))}</div>
 <div style="font-weight:500;font-size:46px;line-height:1.2;margin-top:24px">{html.escape(base_cfg.get('subtitle', ''))}</div>
 <div style="width:120px;height:4px;background:#F2F2F2;margin:40px auto"></div>
 <div style="font-weight:500;font-size:44px">no canal <b>PopDocsBrasil</b></div>
 <div style="font-weight:700;font-size:40px;letter-spacing:2px;margin-top:46px;color:#FFD400">CURTA · COMENTE · COMPARTILHE · INSCREVA-SE</div>
 {NOTA}</div>''')]
    vistos = set()
    for c in sh['cenas']:
        for a in c.get('fotos', []):
            if e_arte(a) and hsh(a) not in vistos:
                vistos.add(hsh(a)); lista.append(dict(w=W, h=H, out=os.path.join(WD, 'arte_' + hsh(a) + '.png'), html=html_arte(a, E)))
    LEG = {}
    for c in sh['cenas']:
        for a in c.get('fotos') or []:
            if isinstance(a, dict) and a.get('leg') and a['leg'] not in LEG:
                LEG[a['leg']] = os.path.join(WD, f'leg{len(LEG)}.png')
                lista.append(dict(w=1080, h=60, out=LEG[a['leg']], html=BASE + '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:\'IBM Plex Mono\',monospace;'
                                  f'font-size:26px;letter-spacing:3px;text-shadow:0 2px 8px #000,0 0 3px #000">{html.escape(a["leg"])}</div>'))
    for f in os.listdir(WD):
        if re.fullmatch(r'w\d+\.png', f): os.remove(os.path.join(WD, f))
    render_textos(lista)
    PNG = {k: recorta(p) for k, p in idx.items()}
    for k, im in PNG.items():
        if k[2] and im.width > 1000: PNG[k] = im.resize((1000, round(im.height * 1000 / im.width)), Image.LANCZOS)
    TAG = Image.open(os.path.join(WD, 'tag.png')).convert('RGBA')
    TOPO = Image.new('RGBA', (W, 340)); TOPO.putalpha(Image.fromarray(np.repeat((np.linspace(1, 0, 340) ** 1.5 * 170).astype(np.uint8)[:, None], W, 1)))   # sombra no topo: a etiqueta aparece em foto clara
    FIMPNG = Image.open(os.path.join(WD, 'fim.png')).convert('RGBA')

    # posição de cada palavra no seu bloco (até 2 linhas, centralizado)
    blocos = []
    for gi, g in enumerate(G):
        fim_g = G[gi + 1][0][0] if gi + 1 < len(G) and G[gi + 1][0][0] - g[-1][1] < 0.45 else g[-1][1] + 0.25
        gig = len(g) == 1 and norm(g[0][2]) in gigantes
        if gig:
            im = PNG[(g[0][2].upper().strip(',.;:'), AMARELO, True)]
            blocos.append(dict(a=g[0][0], b=fim_g, gig=True, itens=[(g[0], im, im, (W - im.width) // 2, Y_TEXTO - 60 - im.height // 2)])); continue
        linhas, lin, larg = [], [], 0
        for p in g:
            iw = PNG[(p[2].upper(), BRANCO, False)].width
            if lin and larg + 16 + iw > LARG_MAX: linhas.append(lin); lin, larg = [], 0
            lin.append(p); larg += (16 if larg else 0) + iw
        linhas.append(lin); itens = []; LH = 128
        y0 = Y_TEXTO - LH * len(linhas) / 2
        for li, lin in enumerate(linhas):
            ims = [(p, PNG[(p[2].upper(), BRANCO, False)], PNG[(p[2].upper(), AMARELO, False)]) for p in lin]
            tw = sum(i[1].width for i in ims) + 16 * (len(ims) - 1); x = (W - tw) // 2
            for p, wb, wa in ims:
                itens.append((p, wb, wa, x, int(y0 + li * LH + LH / 2 - wb.height / 2))); x += wb.width + 16
        blocos.append(dict(a=g[0][0], b=fim_g, gig=False, itens=itens))

    LEG = {k: Image.open(v).convert('RGBA') for k, v in LEG.items()}
    cortes = plano_cortes(sh, P, S, pal, float(sh.get('corte', 1.8)))
    for i, c in enumerate(cortes): c['t1'] = cortes[i + 1]['t0'] if i + 1 < len(cortes) else TOTAL
    imgs = Imagens(E, D, src, WD)
    tempos_gig = [b['a'] for b in blocos if b['gig']]

    CAPA, SEG = None, 0.0
    if sh.get('capa'):
        import capas
        SEG = float(sh['capa'].get('seg', 0.5)); feita = capas.fazer(E, [nome])
        if SEG > 0 and feita: CAPA = Image.open(feita[0]).convert('RGB').resize((W, H), Image.LANCZOS)
    ff = subprocess.Popen(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', src, '-filter_complex', f'[1:a]apad=pad_dur={FIM}[au]', '-map', '0:v', '-map', '[au]', '-t', f'{TOTAL:.2f}',
                           *h264(18, 'medium', 22), '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', limpo(out)],
                          stdin=subprocess.PIPE)
    for c in cortes: imgs.base(c)   # carrega tudo antes: os quadros são desenhados em paralelo
    t0s = [c['t0'] for c in cortes]

    def desenha(f):
        t = f / FPS; c = cortes[max(0, bisect.bisect_right(t0s, t) - 1)]
        if CAPA is not None and t < SEG: return CAPA.tobytes()   # the cover is the very first thing people see
        tg = max((x for x in tempos_gig if x <= t), default=-9); tr = max(0.0, 1 - (t - tg) / 0.35)   # tremor depois de cada gigante
        tremor = (np.sin(t * 90) * 22 * tr, np.cos(t * 77) * 16 * tr)
        fr = imgs.quadro(c, t, tremor).convert('RGBA')
        fr.alpha_composite(TOPO, (0, 0)); fr.alpha_composite(TAG, (0, 150))
        if isinstance(c['img'], dict) and c['img'].get('leg') and t < T_FIM: fr.alpha_composite(LEG[c['img']['leg']], (0, 250))
        if t < T_FIM:   # legenda some quando o cartão final entra
            for b in blocos:
                if not (b['a'] <= t < b['b']): continue
                for (p, wb, wa, x, y) in b['itens']:
                    e = t - p[0]
                    if e < 0: continue                                   # a palavra só aparece quando é dita
                    if b['gig']: s = 1.9 - 0.9 * ease(e / 0.16)           # gigante: entra grande e "bate" no lugar
                    else: s = 0.55 + 0.55 * ease(e / 0.12) if e < 0.12 else 1.1 - 0.1 * ease((e - 0.12) / 0.1)
                    falando = p[0] <= t < p[1] + 0.05
                    im = wa if (b['gig'] or norm(p[2]) in destaques or re.fullmatch(r'\d{4}', norm(p[2]))) else wb
                    if falando and not b['gig']: s *= 1.08                 # a palavra dita agora fica um pouco maior
                    dy = int(26 * (1 - ease(e / 0.14))) if not b['gig'] else 0
                    if abs(s - 1) > 0.01:
                        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                    fr.alpha_composite(im, (int(x + wb.width / 2 - im.width / 2), int(y + wb.height / 2 - im.height / 2 + dy)))
                break
        arr = np.asarray(fr.convert('RGB')).copy()
        arr[H - 14:H, :int(W * min(1, t / dur))] = (255, 212, 0)                       # barra de progresso
        fl = max(1 - (t - c['t0']) / 0.09 if c['flash'] else 0, 1 - (t - tg) / 0.07 if t - tg < 0.07 else 0)
        if fl > 0: arr = (arr * (1 - 0.6 * fl) + 255 * 0.6 * fl).astype(np.uint8)
        if t >= T_FIM:
            al = min(1, (t - T_FIM) / 0.3); m = FIMPNG.copy(); m.putalpha(m.getchannel('A').point(lambda v: int(v * al)))
            fim = Image.fromarray(arr).convert('RGBA'); fim.alpha_composite(m); arr = np.asarray(fim.convert('RGB'))
        return arr.tobytes()

    with ThreadPoolExecutor(min(6, os.cpu_count() or 2)) as ex:   # a fila curta segura a memória; a gravação segue a ordem
        fila = deque()
        for f in range(NF):
            fila.append(ex.submit(desenha, f))
            if len(fila) >= 24: ff.stdin.write(fila.popleft().result())
            if f % 300 == 0: print(f'  quadro {f}/{NF}', flush=True)
        while fila: ff.stdin.write(fila.popleft().result())
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise RuntimeError('ffmpeg falhou ao gravar o Short dinâmico')
    jsave(chave, os.path.join(WD, f'feito{SUF}.json'))
    print(f'  Short pronto: {out} ({TOTAL:.1f}s, {len(cortes)} cortes, {len(pal)} palavras)', flush=True)
    return out
