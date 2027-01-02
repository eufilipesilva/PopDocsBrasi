"""Tudo que o Filipe precisa para publicar, de uma vez, a partir do roteiro.py e do que já foi renderizado:

    python motor/motor.py videos/<slug> entrega

1. videos/<slug>/youtube-<slug>.txt e youtube-<slug>-shorts.txt: títulos, descrições, capítulos com os tempos reais, créditos das fotos,
   tags e o comentário com as fontes. Nada disso é copiado à mão, então não fica desatualizado quando o vídeo muda.
2. Claude Pasta/PUBLICAR - <Nome>/: uma pasta numerada para o vídeo longo e uma por Short, na ordem de postar. Os vídeos são hard links:
   não ocupam espaço de novo.
3. Claude Pasta/_rascunhos/_paginas/<slug>/: a página para rever no celular (vídeo em 720p, capas, Shorts e os textos com botão de copiar).
   Quem publica a página é o Claude (publish_files, até 64 MB por vez).
Quando o vídeo longo estiver no ar, ponha o endereço em LINK no roteiro.py e rode de novo: as descrições dos Shorts saem completas.
"""
import glob, html, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import dossie
from comum import ENV, h264, jload
HERE = os.path.dirname(os.path.abspath(__file__)); PASTA = os.path.dirname(os.path.dirname(HERE))   # Claude Pasta
LIMITES = dict(titulo=100, descricao=5000, tags=500, comentario=10000)   # caracteres aceitos pelo YouTube
SEM_LINK = '[cole aqui o link do vídeo completo]'
ts = lambda t: f'{int(t // 60)}:{int(t % 60):02d}'


def autor(f): return re.sub(r'^Foto: | / Wikimedia Commons.*$| · (?:CC|Dom).*$', '', f.get('credit', '')).strip()
def fotos_do_short(sh): return list(dict.fromkeys(k for c in sh['cenas'] for a in c.get('fotos') or [] for k in [a if isinstance(a, str) else a.get('foto') or a.get('fundo')] if k and k != 'card'))


def textos(E, M=None):
    """{'longo': {titulo, descricao, comentario, tags}, 'shorts': [{nome, titulos, descricao, tags}]} prontos para colar."""
    M = M or dossie.ler(E); Y = M.YT; cfg = jload(f'{E}/video.json'); S = jload(f'{E}/scenes.json'); F = {**{k: {**f, 'source': f.get('source') or 'https://commons.wikimedia.org/wiki/File:' + f['file'].replace(' ', '_')} for k, f in jload(f'{E}/img/acervo/acervo.json', {}).items()}, **jload(f'{E}/fotos.json', {})}; P = jload(f'{E}/previas/plan.json', []); ok = len(P) == len(S)
    caps = ['0:00 Abertura'] + [f'{ts(P[i]["start"]) if ok else "?:??"} {s["name"]}' for i, s in enumerate(S) if s['t'] == 'chapter']
    mus = list(dict.fromkeys(m['credit'] for m in cfg.get('musicas') or [cfg['music']])); voz = 'Narração: voz sintética (ElevenLabs).'
    usadas = list(dict.fromkeys(k for s in S for k in [s.get('bg'), *(s.get('bgs') or [])] if k in F)); por = {}      # as imagens de fato usadas entram depois (produz.py); a chave do roteiro sem arquivo fica de fora
    for k in usadas: por.setdefault((autor(F[k]), F[k]['license']), []).append(F[k]['cap'])
    todas = list(dict.fromkeys(usadas + [k for sh in jload(f'{E}/shorts.json', []) for k in fotos_do_short(sh) if k in F]))
    via = ' via Wikimedia Commons' if all('commons.wikimedia' in F[k].get('source', '') for k in todas) else ''
    desc = '\n'.join([Y['descricao'], '', 'Capítulos:', *caps, '', 'Fontes completas no comentário fixado.', voz + ' Imagens de arquivo em domínio público ou licença livre, com créditos abaixo.', 'Música: ' + '; '.join(mus) + '.', '',
                      f'FOTOS{via} (links no comentário fixado):', *[f'• {a} · {l}: {"; ".join(dict.fromkeys(c))}' for (a, l), c in por.items()], '', Y['hashtags']])
    chaves = list(dict.fromkeys(k for _, fr in M.R for x in fr for k in x['fontes'])) ; chaves += [k for sh in M.S for fr, _ in sh['partes'] for x in fr for k in x['fontes'] if k not in chaves]
    com = '\n'.join(['FONTES DESTE DOSSIÊ', '', *[f'- {M.F[k][0]}: {M.F[k][1]}' for k in dict.fromkeys(chaves)], '', 'Fotos:', *[f'- {F[k]["cap"]}: {F[k]["source"]}' for k in todas]])
    junta = lambda *t: ', '.join(dict.fromkeys(x.strip() for y in t for x in (y or '').split(',') if x.strip()))
    J = {s['nome']: s for s in jload(f'{E}/shorts.json', [])}; shorts = []
    for sh in sorted(M.S, key=lambda s: M.ORDEM.index(s['nome'])) if hasattr(M, 'ORDEM') else M.S:
        cr = dict.fromkeys(f'{autor(F[k])} ({F[k]["license"]})' for k in fotos_do_short(J[sh['nome']]) if k in F)
        shorts.append(dict(nome=sh['nome'], pasta=sh.get('pasta') or sh['nome'].capitalize(), titulos=[t + ' #shorts' for t in sh['yt']], tags=junta(Y['tags'], sh.get('tags'), 'shorts'), descricao='\n'.join([sh['desc'], '',
            f'O dossiê completo, "{Y["titulo"].split(":")[0]}", está no canal @PopDocsBrasil: {M.LINK or SEM_LINK}', 'Fontes no comentário fixado do vídeo completo.', f'{voz} Música: {mus[0]}. Fotos{via}: {"; ".join(cr)}.', '', Y['hashtags_shorts']])))
    return dict(longo=dict(titulo=Y['titulo'], descricao=desc, comentario=com, tags=junta(Y['tags'], Y.get('tags_longo'))), shorts=shorts)


def conferir(X):
    """Avisos sobre os textos: o que passa do limite do YouTube."""
    L = X['longo']; out = [f'{n} do vídeo longo com {len(L[n])} caracteres (o YouTube aceita {LIMITES[n]})' for n in LIMITES if len(L[n]) > LIMITES[n]]
    for s in X['shorts']:
        out += [f'título do Short {s["nome"]} com {len(t)} caracteres (máximo 100): "{t[:50]}…"' for t in s['titulos'] if len(t) > 100]
        out += [f'{n} do Short {s["nome"]} acima do limite ({len(s[n])})' for n in ('descricao', 'tags') if len(s[n]) > LIMITES[n]]
    return out


def capas_longo(E, slug):
    """[(arquivo, nome)]: a thumbnail oficial primeiro, depois as outras opções (saidas/<slug>-capa-*.jpg)."""
    of = f'{E}/saidas/{slug}-thumbnail.jpg'; b = open(of, 'rb').read() if os.path.exists(of) else None
    return ([(of, 'capa oficial')] if b else []) + [(p, re.sub(r'^\d+ ', '', os.path.basename(p)[len(slug) + 6:-4].replace('-', ' '))) for p in sorted(glob.glob(f'{E}/saidas/{slug}-capa-*.jpg')) if open(p, 'rb').read() != b]


def entrega(E, destino=None):
    E = os.path.abspath(E); M = dossie.ler(E); cfg = jload(f'{E}/video.json'); slug = cfg['slug']
    if not M: sys.exit('  ! este episódio não tem roteiro.py (é de antes de 22/12/2026)')
    X = textos(E, M); L = X['longo']; video = f'{E}/saidas/{slug}.mp4'; capas = capas_longo(E, slug); sho = lambda n, f: f'{E}/saidas/shorts/{slug}-{n}-{f}'
    falta = [p for p in [video, f'{E}/saidas/{slug}-legendas.srt', *[sho(s['nome'], f) for s in X['shorts'] for f in ('vertical.mp4', 'capa.jpg')]] if not os.path.exists(p)]
    if falta or not capas: sys.exit('  ! falta renderizar: ' + ', '.join(os.path.basename(p) for p in falta or ['thumbnail']))
    for a in conferir(X): print('  - ' + a)
    esc = lambda p, t, **k: open(p, 'w', encoding='utf-8', **k).write(t.strip() + '\n')
    esc(f'{E}/youtube-{slug}.txt', '\n\n'.join([f'YOUTUBE · {M.NOME} (gerado por motor.py ... entrega; mude no roteiro.py)', '=== TÍTULO ===', L['titulo'], '=== DESCRIÇÃO ===', L['descricao'], '=== TAGS ===', L['tags'], '=== COMENTÁRIO FIXADO ===', L['comentario']]))
    esc(f'{E}/youtube-{slug}-shorts.txt', '\n\n'.join(f'=== SHORT {s["nome"].upper()} ===\n\nTÍTULO (escolha um):\n' + '\n'.join(s['titulos']) + f'\n\nDESCRIÇÃO:\n{s["descricao"]}\n\nTAGS:\n{s["tags"]}' for s in X['shorts']))

    # pasta de publicação: refeita inteira (só apaga o que este comando cria: links, capas e textos)
    D = os.path.join(destino or PASTA, f'PUBLICAR - {M.NOME}'); novo = D + '.novo'; shutil.rmtree(novo, ignore_errors=True)
    def liga(a, b):
        b = os.path.join(novo, b); os.makedirs(os.path.dirname(b), exist_ok=True)
        try: os.link(a, b)
        except OSError: shutil.copy(a, b)   # outro disco
    def txt(n, t): p = os.path.join(novo, n); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8-sig', newline='\r\n').write(t.strip() + '\n')   # com BOM e CRLF: abre certo no Bloco de Notas
    A = '1 - VIDEO LONGO/'; liga(video, A + '1 video.mp4'); liga(capas[0][0], A + '2 capa.jpg'); liga(f'{E}/saidas/{slug}-legendas.srt', A + '3 legendas.srt')
    for p, n in capas[1:]: liga(p, f'{A}outras capas (teste AB)/capa {n}.jpg')
    for k, (n, t) in enumerate((('titulo', L['titulo']), ('descricao', L['descricao']), ('comentario fixado', L['comentario']), ('tags', L['tags'])), 4): txt(f'{A}{k} {n}.txt', t)
    for i, s in enumerate(X['shorts'], 2):
        B = f'{i} - SHORT {s["pasta"]}/'; liga(sho(s['nome'], 'vertical.mp4'), B + '1 video.mp4'); liga(sho(s['nome'], 'capa.jpg'), B + '2 capa.jpg')
        txt(B + '3 titulo (escolha um).txt', '\n'.join(s['titulos'])); txt(B + '4 descricao.txt', s['descricao']); txt(B + '5 tags.txt', s['tags'])
    txt('LEIA PRIMEIRO.txt', '\n'.join(['COMO PUBLICAR', '', *(['ANTES DE TUDO, CONFIRA DE NOVO:', *[f'- {x}' for x in M.RECONFERIR], ''] if M.RECONFERIR else []),
        '1. Suba o vídeo longo (pasta 1). Em "Uso de IA", marque SIM (por causa da trilha).', '2. Depois de publicado, cole o texto "6 comentario fixado" num comentário e fixe.',
        *([] if M.LINK else [f'3. Copie o link do vídeo longo e cole na descrição de cada Short, no lugar de {SEM_LINK}.']),
        '4. Poste um Short por dia, na ordem das pastas. Se o canal já tiver o campo "Vídeo relacionado", escolha o vídeo longo.', '5. Capa do Short: no YouTube Studio pelo computador, em Conteúdo > Shorts > Miniatura. O vídeo já abre com ela.']))
    velha = D + '.velha'; shutil.rmtree(velha, ignore_errors=True)
    try:   # troca de uma vez: se um arquivo está aberto (um envio para o YouTube, por exemplo), a pasta atual fica intacta
        if os.path.isdir(D): os.rename(D, velha)
        os.rename(novo, D); shutil.rmtree(velha, ignore_errors=True); print('  pasta de publicação:', D)
    except OSError: print(f'  ! a pasta "{D}" está em uso; a versão nova ficou em "{novo}"')
    pagina(E, M, cfg, X, capas, sho, destino)


def pagina(E, M, cfg, X, capas, sho, destino=None):
    slug = cfg['slug']; W = os.path.join(destino or os.path.join(PASTA, '_rascunhos', '_paginas'), slug); os.makedirs(W, exist_ok=True); video = f'{E}/saidas/{slug}.mp4'
    P = jload(f'{E}/previas/plan.json'); S = jload(f'{E}/scenes.json'); total = P[-1]['start'] + P[-1]['dur']; e = html.escape
    cap = [(0.0, 'Abertura')] + [(P[i]['start'], s['name']) for i, s in enumerate(S) if s['t'] == 'chapter']
    corte = [0.0] + [min((c[0] for c in cap[1:]), key=lambda t: abs(t - total * k / 3)) for k in (1, 2)] + [total]   # três partes, cortadas onde começa um capítulo
    velho = lambda o, src: not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(src)
    def ff(args, out): subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *args, '-movflags', '+faststart', out], check=True, env=ENV)
    def leve(kb): return [*h264(24, 'medium', 26), '-maxrate', f'{kb}k', '-bufsize', f'{kb * 2}k', '-g', '60', '-c:a', 'aac', '-b:a', '128k']
    def parte(k):
        a, b = corte[k], corte[k + 1]; kb = int(min(1500, 27e6 * 8 / (b - a) / 1000 - 140)); ff(['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', video, '-vf', 'scale=-2:720', *leve(kb)], f'{W}/parte{k + 1}.mp4')
    tarefas = [lambda k=k: parte(k) for k in range(3) if velho(f'{W}/parte{k + 1}.mp4', video)]
    for s in X['shorts']:
        o, src = f'{W}/short-{s["nome"]}.mp4', sho(s['nome'], 'vertical.mp4')
        if velho(o, src): tarefas.append(lambda o=o, src=src: ff(['-i', src, '-vf', 'scale=720:-2', *leve(1900)], o))
        shutil.copy(sho(s['nome'], 'capa.jpg'), f'{W}/capa-short-{s["nome"]}.jpg')
    for f in glob.glob(f'{W}/capa-[0-9].jpg'): os.remove(f)
    for i, (p, _) in enumerate(capas, 1): shutil.copy(p, f'{W}/capa-{i}.jpg')
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda t: t(), tarefas))   # a placa de vídeo grava três de cada vez
    def pos(t): k = max(i for i in range(3) if corte[i] <= t + .01); return k, round(t - corte[k], 2)
    C = {**dict(fundo='#15110C', texto='#F1E6D0', destaque='#D2A85A'), **{k: v for k, v in (cfg.get('cores') or {}).items() if v}}
    CAP = ''.join(f'<li><button type="button" data-p="{pos(t)[0]}" data-t="{pos(t)[1]}"><b>{ts(t)}</b> {e(n)}</button></li>' for t, n in cap)
    CP = ''.join(f'<figure><img src="capa-{i}.jpg" alt="Capa: {e(n)}" width="1280" height="720"><figcaption>{e(n.capitalize())}</figcaption></figure>' for i, (_, n) in enumerate(capas, 1))
    bloco = lambda n, t: f'<div class="x"><p><b>{n}</b><button type="button" class="cp">Copiar</button></p><pre>{e(t)}</pre></div>'
    L = X['longo']; TX = f'<details open><summary>Vídeo longo</summary>{bloco("Título", L["titulo"])}{bloco("Descrição", L["descricao"])}{bloco("Tags", L["tags"])}{bloco("Comentário para fixar", L["comentario"])}</details>'
    SHO = ''
    for i, s in enumerate(X['shorts'], 1):
        n = s['nome']; SHO += f'<figure><video controls playsinline preload="none" poster="capa-short-{n}.jpg" src="short-{n}.mp4"></video><figcaption>{i}. {e(s["titulos"][0].replace(" #shorts", ""))}</figcaption></figure>'
        TX += f'<details><summary>Short {i}: {e(n)}</summary>{"".join(bloco(f"Título {k}", t) for k, t in enumerate(s["titulos"], 1))}{bloco("Descrição", s["descricao"])}{bloco("Tags", s["tags"])}</details>'
    open(f'{W}/index.html', 'w', encoding='utf-8').write(open(f'{HERE}/templates/entrega.html', encoding='utf-8').read().replace('%FUNDO%', C['fundo']).replace('%TEXTO%', C['texto']).replace('%DESTAQUE%', C['destaque'])
        .replace('%NOME%', e(M.NOME)).replace('%TITULO%', e(cfg['title'].capitalize() if cfg['title'].isupper() else cfg['title'])).replace('%SUB%', e(cfg.get('subtitle', ''))).replace('%DUR%', f'{int(total // 60)} min {int(total % 60)} s')
        .replace('%CAPITULOS%', CAP).replace('%CAPAS%', CP).replace('%SHORTS%', SHO).replace('%TEXTOS%', TX))
    print(f'  página: {W} ({sum(os.path.getsize(f) for f in glob.glob(W + "/*.*")) / 1e6:.0f} MB, {len(tarefas)} vídeo(s) convertidos)')
