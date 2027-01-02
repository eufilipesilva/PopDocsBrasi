"""Shorts verticais (9:16) de um episódio, sempre no estilo dinâmico: cortes rápidos, fotos em tela cheia e texto palavra por palavra.

    python motor.py videos/<slug> shorts                 # todos os Shorts do episódio
    python motor.py videos/<slug> shorts orelha foto     # só estes
    python motor.py videos/<slug> shorts orelha --teste  # rascunho com voz grátis (edge-tts), sem gastar crédito
    python motor.py videos/<slug> shorts gancho          # cria (se não existir) um Short com a abertura do episódio

Os Shorts ficam em videos/<slug>/shorts.json. Nos dossiês novos ele é gerado pelo roteiro.py (ver dossie.py):
  [{"nome": "orelha", "titulo": "CACIQUE RAONI", "nota": "texto pequeno no cartão final (ex.: CVV)", "capa": {...}, "destaques": [], "gigantes": [],
    "cenas": [{"cena": 4, "n": "narração desta parte", "fotos": [...]}, ...]}]
  cena = cena do episódio, como no Estúdio; só importa quando a parte não tem "fotos" (usa o quadro e a foto dela) ou não tem texto.
  n    = narração desta parte. Vazio = usa a narração original da cena, sem custo. Os campos visuais estão em dinamico.py e capas.py.
O Short do gancho são as cenas antes da cena de título, com a narração original, e a frase CHAMADA no fim (igual em todo episódio:
a voz dela é gerada uma vez só). Se a abertura fala de suicídio, o CVV entra na nota.

Cada Short vira uma pastinha videos/<slug>/shorts/<nome>/ só com textos e narração (fotos, música e narração já gerada vêm do episódio,
"base": "../.."). Saída: videos/<slug>/saidas/shorts/<slug>-<nome>[-TESTE]-vertical.mp4
"""
import os, re, subprocess, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from comum import ENV, jload, jsave, chave_narracao, achar_narracao  # noqa: E402
KICKER = 'POPDOCSBRASIL · DOSSIÊ'


def nome_ok(nome):
    if not re.fullmatch(r'[a-z0-9][a-z0-9\-]{0,40}', nome or ''): raise ValueError(f'nome de Short inválido: {nome!r} (use letras minúsculas, números e hífen)')
    return nome


def lista(E):
    return jload(os.path.join(E, 'shorts.json'), [])


def titulo_padrao(cfg):
    b = cfg.get('brand', ''); return (b.split('DOSSIÊ', 1)[1].strip(' ·') if 'DOSSIÊ' in b else cfg.get('title', '')).upper()


CVV = 'Se você precisa de ajuda, ligue 188 (CVV) ou acesse cvv.org.br'
# frase final do Short do gancho, a mesma em todo episódio (texto autoral): com a mesma voz, a narração é gerada uma vez só
CHAMADA = 'O dossiê completo está no canal. Me conta o que você achou.'


def gancho(E):
    """Short do gancho: as cenas antes da abertura (título), com a narração original."""
    cfg = jload(os.path.join(E, 'video.json')); S = jload(os.path.join(E, 'scenes.json'))
    fim = next((k for k, s in enumerate(S) if s.get('t') == 'title'), None)
    if not fim: raise ValueError('o episódio não tem cenas antes da cena de título: não há gancho para usar')
    texto = ' '.join(s.get('n', '') for s in S[:fim]).lower()
    return {'nome': 'gancho', 'titulo': titulo_padrao(cfg), 'nota': CVV if 'suicíd' in texto or 'suicid' in texto else '',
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
    out = []
    for sh in lista(E):
        try: N = narracoes(E, sh)
        except (ValueError, KeyError) as e: out.append({'nome': sh.get('nome'), 'erro': str(e)}); continue
        D = os.path.join(E, 'shorts', sh['nome']); chars = sum(len(n) for _, n, _ in N); pend = 0
        for _, n, _ in N:
            if not achar_narracao(chave_narracao(n, cfg), (D, E), E): pend += len(n)   # also counts a line already voiced in another Short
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
    for (k, n, _), c in zip(N, sh['cenas']):
        s = dict(S[k - 1]); s['n'] = n; s.update({x: float(c[x]) for x in ('pre', 'post') if c.get(x) is not None}); sc.append(s)   # pre/post: pausa antes e depois da fala, em segundos
    tr = []
    for i in range(len(cenas) - 1):
        a, b = cenas[i] - 1, cenas[i + 1] - 1
        t = dict(orig.get((a, b), {'kind': 'zoom', 'params': {}}))
        t['from'] = i; t['to'] = i + 1; tr.append(t)
    # narração já gerada em outro Short (ex.: a CHAMADA, igual em todo episódio): copia em vez de gerar de novo
    os.makedirs(os.path.join(D, 'audio'), exist_ok=True)
    for _, n, _ in N:
        key = chave_narracao(n, cfg)
        if achar_narracao(key, (D, E)): continue
        achado = achar_narracao(key, (), E)
        if achado: shutil.copy(achado, os.path.join(D, 'audio', key + '.mp3'))   # copied so the Short folder (in Git) has its own voice
    for arq, obj in (('video.json', v), ('scenes.json', sc), ('transitions.json', tr),
                     ('short.json', dict(episodio=slug, kicker=sh.get('kicker') or KICKER, titulo=sh.get('titulo') or titulo_padrao(cfg), nota=sh.get('nota', '')))):
        p = os.path.join(D, arq)
        if jload(p) != obj: jsave(obj, p)   # só reescreve o que mudou (o motor refaz só as cenas alteradas)
    return D


def run(cmd, **kw):
    print('  $', ' '.join(map(str, cmd))[:160], flush=True); subprocess.run(cmd, check=True, env=ENV, stdin=subprocess.DEVNULL, **kw)


def fazer(E, nomes=(), teste=False):
    import dinamico
    E = os.path.abspath(E); todos = lista(E); S = jload(os.path.join(E, 'scenes.json'))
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
        # the Short draws its own picture: the 16:9 scenes are only rendered when a part shows the scene's own frame ("card")
        passos = ['tts', 'plan', 'shots', 'clips', 'trans', 'mix', 'srt'] if dinamico.usa_card(sh, S) else ['tts', 'plan', 'som', 'srt']
        try: run([sys.executable, '-X', 'utf8', os.path.join(HERE, 'motor.py'), D, *(['--teste'] if teste else []), *passos], cwd=HERE)
        except subprocess.CalledProcessError:
            if not teste and x.get('pendentes'):
                sys.exit('  ! Não consegui gerar a narração nova (este computador não tem a chave da ElevenLabs?). '
                         'Faça a versão de teste (voz grátis) ou peça ao Claude para gerar a voz na nuvem e depois atualize a pasta (git pull).')
            raise
        print('== vertical', flush=True)
        dinamico.fazer(D, teste)
