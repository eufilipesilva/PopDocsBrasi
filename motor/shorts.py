"""Shorts verticais (9:16) feitos a partir de um episódio pronto.

    python motor.py videos/<slug> shorts                 # todos os Shorts do episódio
    python motor.py videos/<slug> shorts escrito         # só um
    python motor.py videos/<slug> shorts escrito --teste # rascunho com voz grátis (edge-tts), sem gastar crédito
    python motor.py videos/<slug> shorts gancho          # estilo "gancho": a abertura do episódio, como está no roteiro

Dois estilos:
  escrito  resumo escrito novo (formato aprovado em 26/11/2026). Precisa de narração nova, gerada na nuvem.
  gancho   as cenas de abertura do episódio (tudo antes da cena de título), com a narração original palavra por
           palavra, e fecha na cena de título com uma frase falada chamando para o dossiê completo (CHAMADA).
           Só a chamada precisa de voz nova, e ela é igual em todo episódio. Se não existir no
           shorts.json, o comando "shorts gancho" cria sozinho (e põe o CVV na nota se a abertura fala de suicídio).

Os Shorts de um episódio ficam em videos/<slug>/shorts.json (o Estúdio local edita esse arquivo na aba Shorts):
  [{"nome": "escrito", "titulo": "RUDOLF DIESEL", "nota": "texto pequeno no cartão final (ex.: CVV)",
    "cenas": [{"cena": 4, "n": "narração nova desta parte"}, {"cena": 7, "n": ""}, ...]}]
  cena = número da cena do episódio, como no Estúdio: o Short usa o desenho e a foto dela.
  n    = narração nova (formato aprovado: resumo escrito, ~600 caracteres, só fatos do roteiro checado,
         terminando com chamada para o dossiê completo). Vazio = usa a narração original da cena (sem custo).

Cada Short vira uma pastinha videos/<slug>/shorts/<nome>/ com só textos e narração (fotos, música e a narração
já gerada vêm do episódio, "base": "../.."). O motor desenha as cenas sem legenda pequena; depois este arquivo
monta o vertical com cabeçalho, legenda grande e cartão final do dossiê completo:
  videos/<slug>/saidas/shorts/<slug>-<nome>[-TESTE]-vertical.mp4
Se passar de 60 s, o cartão final entra por cima dos últimos 4 s da narração (FIM=0) em vez de depois dela.
"""
import json, os, re, subprocess, sys, html, hashlib, glob

HERE = os.path.dirname(os.path.abspath(__file__))
KICKER = 'POPDOCSBRASIL · DOSSIÊ'
LIMITE = 60.0   # Shorts do YouTube: até 60 s para entrar no feed com segurança
ENV = dict(os.environ, PYTHONUTF8='1', NODE_PATH=os.path.join(HERE, 'node_modules') + os.pathsep + os.environ.get('NODE_PATH', ''))


def jload(p, default=None):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def jsave(o, p):
    tmp = p + '.tmp'; json.dump(o, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, p)


def H(*objs):   # same hash as motor.py
    h = hashlib.sha1()
    for o in objs: h.update(json.dumps(o, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()[:16]


def nome_ok(nome):
    if not re.fullmatch(r'[a-z0-9][a-z0-9\-]{0,40}', nome or ''): raise ValueError(f'nome de Short inválido: {nome!r} (use letras minúsculas, números e hífen)')
    return nome


def lista(E):
    return jload(os.path.join(E, 'shorts.json'), [])


def titulo_padrao(cfg):
    b = cfg.get('brand', ''); return (b.split('DOSSIÊ', 1)[1].strip(' ·') if 'DOSSIÊ' in b else cfg.get('title', '')).upper()


CVV = 'Se você precisa de ajuda, ligue 188 (CVV) ou acesse cvv.org.br'
# frase final do estilo gancho, a mesma em todo episódio (texto autoral): com a mesma voz, a narração é gerada uma vez só
CHAMADA = 'O dossiê completo está no canal. Me conta o que você achou.'


def gancho(E):
    """Short no estilo gancho: as cenas antes da abertura (título), com a narração original."""
    cfg = jload(os.path.join(E, 'video.json')); S = jload(os.path.join(E, 'scenes.json'))
    fim = next((k for k, s in enumerate(S) if s.get('t') == 'title'), None)
    if not fim: raise ValueError('o episódio não tem cenas antes da cena de título: não há gancho para usar')
    texto = ' '.join(s.get('n', '') for s in S[:fim]).lower()
    return {'nome': 'gancho', 'estilo': 'gancho', 'titulo': titulo_padrao(cfg), 'nota': CVV if 'suicíd' in texto or 'suicid' in texto else '',
            'cenas': [{'cena': k + 1, 'n': ''} for k in range(fim)] + [{'cena': fim + 1, 'n': CHAMADA}]}   # fecha na cena de título, com a chamada falada


def narracoes(E, sh):
    """[(cena do episódio, texto falado, é_novo)] na ordem do Short."""
    S = jload(os.path.join(E, 'scenes.json'), []); out = []
    for c in sh.get('cenas', []):
        k = int(c['cena'])
        if not 1 <= k <= len(S): raise ValueError(f'Short {sh["nome"]}: a cena {k} não existe (o episódio tem {len(S)})')
        n = (c.get('n') or '').strip(); out.append((k, n or S[k - 1].get('n', ''), bool(n)))
    return out


def estado(E):
    """Resumo de cada Short para o Estúdio: duração estimada, narração que falta gerar, vídeos prontos."""
    cfg = jload(os.path.join(E, 'video.json'), {}); slug = cfg.get('slug', os.path.basename(E))
    voice = cfg.get('voice_id'); model = cfg.get('voice_model', 'eleven_multilingual_v2'); vs = cfg.get('voice_settings', {"stability": 0.5, "similarity_boost": 0.75})
    out = []
    for sh in lista(E):
        try: N = narracoes(E, sh)
        except (ValueError, KeyError) as e: out.append({'nome': sh.get('nome'), 'erro': str(e)}); continue
        D = os.path.join(E, 'shorts', sh['nome']); chars = sum(len(n) for _, n, _ in N); pend = 0
        for _, n, _ in N:
            key = H(n, voice, model, vs)
            if not any(os.path.exists(os.path.join(d, 'audio', key + '.mp3')) for d in (D, E)) and                not glob.glob(os.path.join(os.path.dirname(E), '*', 'shorts', '*', 'audio', key + '.mp3')): pend += len(n)
        sai = {}
        for k, suf in (('video', ''), ('teste', '-TESTE')):
            p = os.path.join(E, 'saidas', 'shorts', f'{slug}-{sh["nome"]}{suf}-vertical.mp4')
            if os.path.exists(p): sai[k] = {'arquivo': f'saidas/shorts/{slug}-{sh["nome"]}{suf}-vertical.mp4', 'mb': round(os.path.getsize(p) / 1e6, 1), 'mtime': int(os.path.getmtime(p))}
        plan = jload(os.path.join(D, 'previas', 'plan.json'))
        real = round(plan[-1]['start'] + plan[-1]['dur'], 1) if plan and len(plan) == len(N) else None
        out.append({'nome': sh['nome'], 'caracteres': chars, 'pendentes': pend, 'estimado': round(chars / 15 + 1.2 * len(N), 1), 'real': real, 'saidas': sai})
    return out


def montar(E, sh):
    """Cria/atualiza a pasta do Short (só arquivos pequenos). Devolve o caminho."""
    nome = nome_ok(sh['nome']); cfg = jload(os.path.join(E, 'video.json')); slug = cfg['slug']
    S = jload(os.path.join(E, 'scenes.json')); T = jload(os.path.join(E, 'transitions.json'), [])
    orig = {(t['from'], t['to']): t for t in T}
    D = os.path.join(E, 'shorts', nome); os.makedirs(D, exist_ok=True)
    N = narracoes(E, sh); cenas = [k for k, _, _ in N]
    v = {k: x for k, x in cfg.items() if k not in ('renderedAt', 'render', 'gancho', 'createdAt')}
    v.update(slug=f'{slug}-{nome}', base='../..', legendas=False)
    mus = (cfg.get('musicas') or [dict(cfg['music'], cena=1)] if cfg.get('musicas') or cfg.get('music') else [])
    if mus: v['musicas'] = [dict(mus[0], cena=1)]   # um Short usa só a primeira música
    sc = []
    for k, n, novo in N:
        s = dict(S[k - 1]); s['n'] = n; sc.append(s)
    tr = []
    for i in range(len(cenas) - 1):
        a, b = cenas[i] - 1, cenas[i + 1] - 1
        t = dict(orig.get((a, b), {'kind': 'zoom', 'params': {}}))
        if t['kind'] in ('decrypt', 'terminal') and t.get('params'): t = {'kind': 'zoom', 'params': {}}   # textos de capítulo não cabem num Short
        t['from'] = i; t['to'] = i + 1; tr.append(t)
    # narração já gerada em outro Short (ex.: a CHAMADA, igual em todo episódio): copia em vez de gerar de novo
    import glob, shutil
    os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
    vs = cfg.get('voice_settings', {"stability": 0.5, "similarity_boost": 0.75})
    for _, n, _ in N:
        key = H(n, cfg.get('voice_id'), cfg.get('voice_model', 'eleven_multilingual_v2'), vs) + '.mp3'
        if any(os.path.exists(os.path.join(d, 'audio', key)) for d in (D, E)): continue
        achado = glob.glob(os.path.join(os.path.dirname(E), '*', 'shorts', '*', 'audio', key))
        if achado: shutil.copy(achado[0], os.path.join(D, 'audio', key))
    for arq, obj in (('video.json', v), ('scenes.json', sc), ('transitions.json', tr),
                     ('short.json', dict(episodio=slug, kicker=sh.get('kicker') or KICKER, titulo=sh.get('titulo') or titulo_padrao(cfg), nota=sh.get('nota', '')))):
        p = os.path.join(D, arq)
        if jload(p) != obj: jsave(obj, p)   # só reescreve o que mudou (o motor refaz só as cenas alteradas)
    return D


def run(cmd, **kw):
    print('  $', ' '.join(map(str, cmd))[:160], flush=True); subprocess.run(cmd, check=True, env=ENV, stdin=subprocess.DEVNULL, **kw)


def vertical(D, teste=False):
    """Vídeo 16:9 do motor -> 1080x1920 com fundo desfocado, cabeçalho, legenda grande e cartão final."""
    cfg = jload(f'{D}/video.json'); ep = jload(f'{D}/short.json'); slug = cfg['slug']; E = os.path.normpath(os.path.join(D, cfg.get('base', '.')))
    base_cfg = jload(os.path.join(E, 'video.json'), cfg)
    SUF = '-TESTE' if teste else ''
    src = f'{D}/saidas/{slug}{SUF}.mp4'; WD = f'{D}/vert'; os.makedirs(WD, exist_ok=True)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    END = float(os.environ['FIM']) if os.environ.get('FIM') else (3.5 if dur + 3.5 <= LIMITE else 0.0)
    def t(s): h, m, rest = s.split(':'); sec, ms = rest.split(','); return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000
    subs = []
    for blk in open(f'{D}/saidas/{slug}-legendas.srt', encoding='utf-8').read().strip().split('\n\n'):
        ln = blk.split('\n'); a, b = ln[1].split(' --> '); subs.append((t(a), t(b), ' '.join(ln[2:])))
    NOTA = ('<div style="font-family:IBM Plex Mono,monospace;font-size:26px;line-height:1.4;margin-top:60px;opacity:.85">' + html.escape(ep['nota']) + '</div>') if ep.get('nota') else ''
    FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=IBM+Plex+Mono:wght@500&display=swap">'
    BASE = FONT + '<style>*{box-sizing:border-box;margin:0}body{background:transparent;color:#F2F2F2;font-family:Oswald,sans-serif}</style>'
    items = [dict(w=1080, h=700, out=f"{WD}/head.png", html=BASE + f'''
<div style="position:absolute;left:0;right:0;top:330px;text-align:center">
 <div style="font-family:'IBM Plex Mono',monospace;font-size:30px;letter-spacing:6px;opacity:.85">{html.escape(ep['kicker'])}</div>
 <div style="font-weight:700;font-size:104px;line-height:1.05;letter-spacing:2px;margin-top:14px">{html.escape(ep['titulo'])}</div>
 <div style="width:120px;height:4px;background:#F2F2F2;margin:22px auto 0"></div></div>'''),
             dict(w=1080, h=1920, out=f'{WD}/fim.png', html=BASE + f'''
<div style="position:absolute;inset:0;background:rgba(11,11,11,.86)"></div>
<div style="position:absolute;left:80px;right:80px;top:640px;text-align:center">
 <div style="font-family:'IBM Plex Mono',monospace;font-size:32px;letter-spacing:6px;opacity:.85">O DOSSIÊ COMPLETO</div>
 <div style="font-weight:700;font-size:130px;line-height:1.18;margin-top:26px">{html.escape(base_cfg.get('title', ''))}</div>
 <div style="font-weight:500;font-size:46px;line-height:1.2;margin-top:24px">{html.escape(base_cfg.get('subtitle', ''))}</div>
 <div style="width:120px;height:4px;background:#F2F2F2;margin:40px auto"></div>
 <div style="font-weight:500;font-size:44px">no canal <b>PopDocsBrasil</b></div>
 {NOTA}</div>''')]
    for k, (a, b, s) in enumerate(subs):
        items.append(dict(w=1080, h=300, out=f'{WD}/sub{k:02d}.png', html=BASE + f'''
<div style="position:absolute;left:70px;right:70px;top:0;height:300px;display:flex;align-items:flex-start;justify-content:center;text-align:center">
<span style="font-weight:500;font-size:60px;line-height:1.22;text-shadow:0 3px 12px #000,0 0 4px #000">{html.escape(s)}</span></div>'''))
    for f in os.listdir(WD):
        if f.startswith('sub') and f.endswith('.png'): os.remove(os.path.join(WD, f))
    jsave(items, f'{WD}/lista.json')
    run(['node', os.path.join(HERE, 'png.js'), f'{WD}/lista.json'])
    VY = 700   # topo do quadro 16:9
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration={END},split[a][b];"
          "[a]scale=-2:1920,crop=1080:1920,boxblur=40:2,eq=brightness=-0.25[bg];"
          f"[b]scale=1080:-2[fg];[bg][fg]overlay=0:{VY}[v0];[v0][1:v]overlay=0:0[v1]")
    ins = ['-i', src, '-loop', '1', '-i', f'{WD}/head.png']; cur = 'v1'; n = 2
    for k, (a, b, s) in enumerate(subs):
        ins += ['-loop', '1', '-i', f'{WD}/sub{k:02d}.png']
        fc += f";[{cur}][{n}:v]overlay=0:{VY + 608 + 60}:enable='between(t,{a:.3f},{min(b, dur):.3f})'[s{k}]"; cur = f's{k}'; n += 1
    ins += ['-loop', '1', '-i', f'{WD}/fim.png']
    fc += f";[{cur}][{n}:v]overlay=0:0:enable='gte(t,{(dur if END >= 3 else dur + END - 4):.3f})',format=yuv420p[v]"
    fc += f";[0:a]apad=pad_dur={END}[au]"
    out = os.path.join(E, 'saidas', 'shorts', f'{slug}{SUF}-vertical.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
    run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-map', '[au]', '-t', f'{dur + END:.2f}',
         '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out])
    total = dur + END
    print(f'  Short vertical: {out} ({total:.1f}s{", passa de 60 s: encurte o texto" if total > LIMITE + 0.05 else ""})', flush=True)
    return out


def fazer(E, nomes=(), teste=False):
    E = os.path.abspath(E); todos = lista(E)
    if 'gancho' in nomes and not any(s['nome'] == 'gancho' for s in todos):
        todos.append(gancho(E)); jsave(todos, os.path.join(E, 'shorts.json')); print('  Short "gancho" criado a partir da abertura do episódio', flush=True)
    if not todos: sys.exit(f'  ! {E} não tem shorts.json. Crie os Shorts na aba Shorts do Estúdio local.')
    escolhidos = [s for s in todos if not nomes or s['nome'] in nomes]
    if nomes and len(escolhidos) != len(set(nomes)): sys.exit(f'  ! Short não encontrado. Existem: {", ".join(s["nome"] for s in todos)}')
    info = {x['nome']: x for x in estado(E)}
    print('== passos: tts plan shots clips trans mix srt vertical', flush=True)   # read by the local Studio's progress bar
    for sh in escolhidos:
        print(f'-- short {sh["nome"]}', flush=True)
        D = montar(E, sh); x = info.get(sh['nome'], {})
        if not teste and x.get('pendentes'):
            print(f'  voz a gerar: {x["pendentes"]} caracteres', flush=True)
        try: run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'motor.py'), D, *(['--teste'] if teste else []), 'tts', 'plan', 'shots', 'clips', 'trans', 'mix', 'srt'], cwd=HERE)
        except subprocess.CalledProcessError:
            if not teste and x.get('pendentes'):
                sys.exit('  ! Não consegui gerar a narração nova (este computador não tem a chave da ElevenLabs?). '
                         'Faça a versão de teste (voz grátis) ou peça ao Claude para gerar a voz na nuvem e depois atualize a pasta (git pull).')
            raise
        print('== vertical', flush=True); vertical(D, teste)
