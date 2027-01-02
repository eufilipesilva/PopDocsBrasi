"""O dossiê inteiro num arquivo só: videos/<slug>/roteiro.py. É o único arquivo que se escreve à mão.

    python motor/motor.py videos/<slug> novo "Nome do personagem" "TÍTULO DO VÍDEO"   # cria a pasta, com o modelo
    python motor/motor.py videos/<slug> roteiro                                       # lê o roteiro.py e gera o resto

Cada frase falada já nasce com a fonte: f('frase', situação, 'CHAVE1 CHAVE2', 'trecho da fonte', 'observação', acha='texto que o link destaca').
Uma frase "Confirmado" ou "Atribuído à fonte" sem fonte e sem trecho para o comando na hora.
Gera scenes.json, shorts.json, checagem.json, <slug>-checagem.xlsx (vai para o Claude Sheet que o Filipe altera), roteiro.md e
narracao-por-capitulo.txt. Não gera voz e não gasta crédito. O "Conferido" do Filipe é mantido enquanto a frase não mudar.
Os textos do YouTube, a página e a pasta de publicação saem do mesmo arquivo, com o comando "entrega" (ver entrega.py).
"""
import json, os, re, shutil, sys, types, urllib.parse
from comum import jload, jsave
HERE = os.path.dirname(os.path.abspath(__file__))
C, A, I, T = 'Confirmado', 'Atribuído à fonte', 'Interpretação', 'Texto autoral'
VOZ_CANAL = 'UNBIyLbtFB9k7FKW8wJv'   # a voz do vídeo do Diesel, em tudo que é novo (Filipe, 22/12/2026)


# ---------------------------------------------------------------- o que o roteiro.py usa (from dossie import *)
def f(frase, sit, fontes='', trecho='', obs='', acha=None):
    """Uma frase falada. fontes: chaves de F separadas por espaço. acha: texto que o link abre destacado (só na 1ª fonte)."""
    return dict(frase=frase, sit=sit, fontes=fontes.split(), trecho=trecho, obs=obs, acha=acha)
def u(frase, *inicios, sit=None):
    """Frase nova de Short que conta, com outras palavras, o que o vídeo longo já diz. inicios: o começo da frase do longo de onde vem a fonte (uma ou mais)."""
    return dict(frase=frase, usa=inicios, sit=sit)
def resolve(M):
    """As frases u(...) herdam fonte, trecho e destaque das frases do longo. O Short com `fala` vira abertura (1ª frase) + texto próprio, sem reaproveitar a voz do longo."""
    L = [x for _, fr in M.R for x in fr]
    def ve(x):
        if 'usa' not in x: return x
        o = []
        for i in x['usa']:
            a = [y for y in L if y['frase'].startswith(i)]
            if len(a) != 1: sys.exit(f'  ! u("{x["frase"][:50]}"): {len(a)} frases do longo começam com "{i}"')
            o += a
        fs = list(dict.fromkeys(k for y in o for k in y['fontes'])); s = [y['sit'] for y in o]
        return dict(frase=x['frase'], sit=x['sit'] or (I if I in s else A if A in s else C), fontes=fs, trecho=' '.join(dict.fromkeys(y['trecho'] for y in o if y['trecho'])), obs='', acha=o[0]['acha'])
    for d in (M.SEMANA or {}).get('shorts', []):
        if 'fala' in d: d['fala'] = [ve(x) for x in d['fala']]; d['abre'] = d['fala'][0]; d['voz'] = []
    return M
def cap(num, nome, bg): return dict(t='chapter', num=num, name=nome, bg=bg), [f(nome if nome.endswith('?') else nome + '.', T)]
def arte(big, kicker, sub, fundo, tipo='fato', src=''): return dict(tipo=tipo, kicker=kicker, big=big, sub=sub, fundo=fundo, src=src)
def cit(q, who, fundo): return dict(tipo='citacao', q=q, who=who, fundo=fundo)
def tela(k, foco=None): return {'foto': k, **({'foco': foco} if foco else {})}   # "FOTO DE <ano>" entra sozinho quando a foto está em ANO
def chamada(quem):
    """As duas frases finais, iguais em todos os Shorts do dossiê: a voz delas é gerada uma vez só."""
    return [f(f'Quer saber o resto da história? O dossiê completo {quem} está no canal PopDocsBrasil.', T), f('Se inscreve e ativa o sininho para não perder os próximos.', T)]
__all__ = ['C', 'A', 'I', 'T', 'f', 'u', 'cap', 'arte', 'cit', 'tela', 'chamada']


def ler(E):
    """Executa videos/<slug>/roteiro.py e devolve o que ele define (F, R, S, ANO, YT...). None se o episódio é antigo e não tem."""
    p = os.path.join(E, 'roteiro.py')
    if not os.path.exists(p): return None
    sys.modules.setdefault('dossie', sys.modules[__name__]); M = types.SimpleNamespace(R=[], S=[], SEMANA=None, ANO={}, YT={}, SEMPRE={}, RECONFERIR=[], LINK=''); g = {'__file__': p, '__name__': 'roteiro'}
    exec(compile(open(p, encoding='utf-8').read(), p, 'exec'), g); M.__dict__.update({k: v for k, v in g.items() if not k.startswith('__')}); return resolve(M)


def planilha(chec, dest):
    """Planilha que o Filipe altera: colunas de decisão primeiro, "Sua correção" em branco para ele escrever."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook(); w = wb.active; w.title = 'Frases'
    w.append(['Frase falada', 'Conferido', 'Sua correção', 'Situação', 'Fonte (abre no trecho)', 'Trecho da fonte', 'Observação', 'Onde aparece', 'Outras fontes', 'Nº'])
    cor = {C: 'DDEFD9', A: 'FFF2CC', I: 'FCE4D6', T: 'EDEDED'}
    for i, c in enumerate(chec, 2):
        on = re.search(r'\(((?:cena|Short) [^)]+)\)', c['obs']); tb = re.search(r'Também em: ([^.]+)\.', c['obs'])
        obs = re.sub(r' ?Também em: [^.]+\.', '', c['obs'].replace(on.group(0), '')).strip(); nomes = c['fonte'].split('; ')
        w.append([c['frase'], c['conferido'], None, c['situacao'], nomes[0], c['trecho'] or None, obs or None, on.group(1) + (', ' + tb.group(1) if tb else ''),
                  '\n'.join(f'{n}: {l}' for n, l in list(zip(nomes, c['links']))[1:]) or None, i - 1])
        for x in w[i]: x.alignment = Alignment(wrap_text=True, vertical='top')
        w.cell(i, 4).fill = PatternFill('solid', fgColor=cor.get(c['situacao'], 'FFFFFF'))
        if c['links']: x = w.cell(i, 5); x.hyperlink = c['links'][0]; x.font = Font(color='1155CC', underline='single')
    for x in w[1]: x.font = Font(bold=True); x.alignment = Alignment(wrap_text=True, vertical='center')
    for k, l in zip('ABCDEFGHIJ', (46, 11, 34, 17, 26, 56, 36, 18, 44, 6)): w.column_dimensions[k].width = l
    w.freeze_panes = 'B2'; w.auto_filter.ref = w.dimensions
    d = DataValidation(type='list', formula1='"Confirmado,Atribuído à fonte,Hipótese,Interpretação,Texto autoral,Precisa corrigir"'); w.add_data_validation(d); d.add(f'D2:D{len(chec) + 1}'); wb.save(dest)


def semana(M, cenas, V):
    """SEMANA do roteiro.py -> semana.json: a abertura é voz nova e o resto do Short sai da voz do longo. Guarda o que já foi ajustado à mão (fotos, socos, reserva...)."""
    n, c, onde = '00', 0, {}
    for i, s in enumerate(cenas):
        if s['t'] == 'chapter': n, c = s['num'], 0
        elif s['n']: c += 1; onde[n, c] = i
    velho = jload(p := os.path.join(V, 'semana.json'), {'ritmo': 1.0, 'legenda': 'faixa'}); ja = {x['nome']: x for x in velho.get('shorts', [])}; L = []; ch = velho.get('chamada') or ['diz', 'O dossiê completo está no canal PopDocsBrasil. Te vejo lá!']
    for d in M.SEMANA['shorts']:
        a = d['abre']['frase']; voz = []; tx = a
        for num, de, ate, *q in d['voz']:   # ('03', 1, 4) = cenas faladas 1 a 4 do capítulo 03; com 'início' e 'fim', só o pedaço da cena
            for k in range(de, ate + 1):
                if (num, k) not in onde: sys.exit(f'  ! SEMANA {d["nome"]}: o capítulo {num} não tem a cena falada {k}')
                t = cenas[onde[num, k]]['n']; i = t.find(q[0]) if q else 0; f_ = t.find(q[1], max(i, 0)) if len(q) > 1 else len(t)
                if i < 0 or f_ < 0: sys.exit(f'  ! SEMANA {d["nome"]}: não achei {q} em "{t}"')
                voz.append(['longo', onde[num, k], *q]); tx += ' ' + t[i:f_ + len(q[1]) if len(q) > 1 else f_]
        if 'fala' in d: b = ' '.join(x['frase'] for x in d['fala'][1:]); voz = [['diz', b]]; tx += ' ' + b
        seg = len(tx + ch[1]) / 15 + .3 * len(voz); print(f'    Short {d["nome"]:<14} ~{seg:.0f} s' + ('  ! passa de 58 s' if seg > 58 else '  ! curto' if seg < 24 else ''))
        o = ja.get(d['nome'], {}); L.append({**o, **{k: v for k, v in d.items() if k not in ('abre', 'voz', 'capa', 'fala')}, **({'fontes_fala': list(dict.fromkeys(k for x in d['fala'] for k in x['fontes']))} if 'fala' in d else {}), 'voz': voz, 'abre': {**o.get('abre', {}), 'diz': a}, 'capa': {**d.get('capa', {}), **o.get('capa', {})}})
    N = {**velho, 'assunto': M.NOME, 'comeca': M.SEMANA['comeca'], 'chamada': ch, 'shorts': L}
    if N != velho: jsave(N, p)


def roteiro(E):
    E = os.path.abspath(E); M = ler(E); p = lambda a: os.path.join(E, a)
    if not M: sys.exit(f'  ! {p("roteiro.py")} não existe. Crie a pasta com: motor.py {E} novo "Nome" "TÍTULO"')
    cfg = jload(p('video.json')); slug = cfg['slug']; velho = {c['frase']: c for c in jload(p('checagem.json'), [])}; cenas, chec, vistos = [], [], {}

    def link(x): return [u + '#:~:text=' + urllib.parse.quote(x['acha'], safe='') if k == 0 and x['acha'] and '.pdf' not in u else u for k, u in enumerate(M.F[c][1] for c in x['fontes'])]
    def linha(x, onde):
        if x['frase'] in vistos: vistos[x['frase']]['obs'] += f' Também em: {onde}.'; return
        if x['sit'] in (C, A) and not (x['fontes'] and x['trecho']): sys.exit(f'  ! frase sem fonte ou sem trecho: {x["frase"]}')
        o = velho.get(x['frase'], {})
        c = dict(frase=x['frase'], situacao=x['sit'], fonte='; '.join(M.F[k][0] for k in x['fontes']) or 'Texto do canal', links=link(x), trecho=x['trecho'],
                 obs=x['obs'] + (' ' if x['obs'] else '') + f'({onde})', conferido=bool(o.get('conferido')), **({'em': o['em']} if o.get('em') else {}))
        chec.append(c); vistos[x['frase']] = c
    def data(a): return {**a, 'leg': f'FOTO DE {M.ANO[a["foto"]]}'} if isinstance(a, dict) and a.get('foto') in M.ANO and 'leg' not in a else a   # a foto quase nunca é da época narrada

    for i, (s, fr) in enumerate(M.R): cenas.append({**s, 'n': ' '.join(x['frase'] for x in fr)}); [linha(x, f'cena {i + 1}') for x in fr]
    shorts = []
    for sh in M.S:
        for fr, _ in sh['partes']: [linha(x, f'Short {sh["nome"]}') for x in fr]
        shorts.append(dict(nome=sh['nome'], capa=sh['capa'], titulo=sh.get('titulo') or M.NOME.upper(), nota=sh.get('nota', ''), destaques=sh.get('destaques', []), gigantes=sh.get('gigantes', []),
                           cenas=[dict(cena=1, n=' '.join(x['frase'] for x in fr), pre=.05 if k == 0 else .1, post=.2, fotos=[data(a) for a in ft]) for k, (fr, ft) in enumerate(sh['partes'])]))
    if M.SEMANA: [linha(x, f'Short {d["nome"]}') for d in M.SEMANA['shorts'] for x in d.get('fala', [d['abre']])]; semana(M, cenas, E)
    for a, o in (('scenes.json', cenas), ('checagem.json', chec), ('shorts.json', shorts)):
        if jload(p(a)) != o: jsave(o, p(a))
    if cfg.get('trilhas') and not cfg.get('musicas'):   # as trilhas se alternam a cada dois capítulos
        ini = [1] + [i + 1 for i, s in enumerate(cenas) if s['t'] == 'chapter'][1::2]; cfg['musicas'] = [dict(cfg['trilhas'][k % len(cfg['trilhas'])], cena=c) for k, c in enumerate(ini)]; jsave(cfg, p('video.json'))

    cl = sum(len(s['n']) for s in cenas); cs = sum(map(len, {c['n'] for sh in shorts for c in sh['cenas']})); minutos = (cl / 15 + 1.2 * len(cenas)) / 60
    md = [f'# Roteiro: {M.YT.get("titulo") or cfg["title"]}', '', f'Longo: {len(cenas)} cenas, {cl} caracteres, cerca de {minutos:.0f} minutos. Shorts: {len(shorts)}, {cs} caracteres de voz nova.', '']; txt = []
    for i, s in enumerate(cenas):
        if s['t'] == 'chapter': md += ['', f'## {s["num"]}. {s["name"]}', '']; txt.append(f'\n--- {s["name"]} ---')
        else: md.append(f'**{i + 1}.** {s["n"] or "(abertura: título, sem voz)"}  '); txt.append(s['n'])
    md += ['', '# Shorts', '']
    for sh, o in zip(M.S, shorts): md += [f'## {sh["nome"]}', '', 'Títulos: ' + ' / '.join(sh['yt']), '', *[c['n'] + '  ' for c in o['cenas']], '']
    if M.SEMANA: md += [f'- **{d["nome"]}**: {" ".join(x["frase"] for x in d.get("fala", [d["abre"]]))}' for d in M.SEMANA['shorts']]
    open(p('roteiro.md'), 'w', encoding='utf-8').write('\n'.join(md)); open(p('narracao-por-capitulo.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
    planilha(chec, p(f'{slug}-checagem.xlsx'))
    print(f'  longo: {len(cenas)} cenas, {cl} caracteres (~{minutos:.1f} min) · {len(shorts) + len((M.SEMANA or {}).get("shorts", []))} Shorts, {cs + sum(len(x["frase"]) + 1 for d in (M.SEMANA or {}).get("shorts", []) for x in d.get("fala", [d["abre"]]))} caracteres · {len(chec)} frases na checagem')


# ---------------------------------------------------------------- pasta nova
MODELO = '''"""{nome}: {titulo}. Tudo que se escreve à mão fica aqui (ver motor/dossie.py). Depois de mudar: motor.py videos/{slug} roteiro"""
from dossie import *

NOME = '{nome}'
LINK = ''                          # link do vídeo longo, quando estiver no ar: entra sozinho na descrição dos Shorts
SEMPRE = {{}}                        # nome que nunca pode aparecer sozinho, ex.: {{'Raoni': 'cacique Raoni'}}
RECONFERIR = []                    # o que pode mudar entre a pesquisa e a publicação, ex.: 'a terra já foi homologada?'
F = {{                               # fontes: chave -> (nome que aparece, link)
 'X': ('Nome da fonte (data)', 'https://'),
}}
ANO = {{}}                           # foto -> ano dela: vira a legenda "FOTO DE <ano>" nos Shorts

# ---- vídeo longo: (cena, [frases]). O fato mais forte primeiro; o nome vem depois.
R = [
 (dict(t='photo', bg='foto1', cap='', date=''), [f('Fato mais forte.', C, 'X', 'trecho da fonte')]),
 (dict(t='title', dur=6, bg='foto1'), []),
 cap('01', 'Uma pergunta?', 'foto1'),
 (dict(t='end', credits=True, bg='foto1'), [f('Se essa história te fez pensar, inscreva-se no canal e compartilhe com os amigos.', T), f('Toda semana, um novo vídeo. Até mais!', T)]),
]

# ---- Shorts, na ordem de postar: gancho na primeira frase (nunca começar com "s": chia), até cerca de 55 s
CTA = chamada('de {nome}'); FIM = [tela('foto1')]
S = [
 dict(nome='gancho1', yt=['Título 1', 'Título 2'], capa=dict(foto='foto1', foco=[.5, .4], titulo='LINHA 1|LINHA 2', faixa='faixa', tam=170),
      desc='Duas frases para a descrição.', tags='', destaques=[], gigantes=[], partes=[
  ([f('Fato mais forte.', C, 'X', 'trecho da fonte')], [tela('foto1')]),
  (CTA, FIM)]),
]

# ---- textos do YouTube. Capítulos, créditos das fotos e fontes entram sozinhos.
YT = dict(titulo='{titulo_yt}', descricao='', hashtags='#PopDocsBrasil #Documentário', hashtags_shorts='#shorts #historia',
          tags='{nome}, PopDocsBrasil, dossiê',   # valem para o longo e para todos os Shorts
          tags_longo='documentário, biografia')
'''


def novo(E, nome, titulo):
    E = os.path.abspath(E); slug = os.path.basename(E); p = lambda a: os.path.join(E, a)
    if os.path.exists(p('video.json')): sys.exit(f'  ! {E} já existe')
    for d in ('img', 'audio', 'musica'): os.makedirs(p(d), exist_ok=True)
    trilhas = [dict(file='musica/gnossienne1.mp3', credit='“Gnossienne nº 1”, Erik Satie (1890), gravação La Pianista · Wikimedia Commons · domínio público'),
               dict(file='musica/gymnopedie1.mp3', credit='“Gymnopédie nº 1”, Erik Satie (1888), gravação Robin Alciatore (Musopen) · Wikimedia Commons · domínio público')]
    for t in trilhas: shutil.copy(os.path.join(os.path.dirname(HERE), 'videos', 'raoni', t['file']), p(t['file']))
    jsave(dict(slug=slug, archive='', brand=f'POPDOCSBRASIL · DOSSIÊ {nome.upper()}', titleKick='POPDOCSBRASIL · DOSSIÊ', title=titulo.upper(), subtitle='', endTitle='Fontes no comentário fixado',
               endNote='Todas as fontes estão no comentário fixado.', endCredits='Música: “Gnossienne nº 1” e “Gymnopédie nº 1”, Erik Satie, gravações de La Pianista e Robin Alciatore (Musopen), domínio público, via Wikimedia Commons. Fotos: créditos na tela e na descrição.',
               photoTag='IMAGEM DE ARQUIVO', voice_id=VOZ_CANAL, voice_model='eleven_v4', voice_settings=dict(stability=.35, similarity_boost=.75), voice_tag='[Brazilian Portuguese accent, serious documentary narration] ', voice_lang='pt', respiro=.2, music=trilhas[0], trilhas=trilhas, music_volume=.2,
               thumb=dict(photo='foto1', face_x=.5, title=titulo.upper(), band=nome, size=150, kick='O DOSSIÊ COMPLETO', stamp=''),
               cores=dict(fundo='#15110C', texto='#F1E6D0', destaque='#D2A85A', papel='#E9DFC8', fotos='cor')), p('video.json'))
    jsave({}, p('fotos.json')); open(p('roteiro.py'), 'w', encoding='utf-8').write(MODELO.format(nome=nome, titulo=titulo, slug=slug, titulo_yt=f'{titulo}: {nome}'))
    print(f'  pasta criada: {E}\n  escreva {p("roteiro.py")} e rode: motor.py videos/{slug} roteiro')
