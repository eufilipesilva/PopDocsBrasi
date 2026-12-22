"""Conferência antes de renderizar ou publicar. Não renderiza nada e não gasta crédito.

    python motor/motor.py videos/<ep> verificar

Olha o episódio e os Shorts dele e lista o que falta, do mais grave para o menos grave:
  - fotos e vídeos usados (cenas, fotos extras, thumbnail, Shorts e artes) que não estão em img/
  - fotos usadas sem crédito ou sem licença no fotos.json
  - frases da narração que não aparecem na planilha de checagem (ex.: texto mudou depois da checagem),
    frases sem "Conferido" e frases marcadas "Precisa corrigir"
  - narração que ainda não tem voz gerada (caracteres = créditos da ElevenLabs)
  - Shorts com narração faltando ou com duração estimada acima de 60 s
  - o número interno do arquivo ("Arquivo Nº ...") no texto do YouTube, no título ou na thumbnail
  - música sem arquivo ou sem crédito
  - nome que nunca pode aparecer sozinho (SEMPRE no roteiro.py, ex.: "cacique Raoni")
  - abertura do vídeo ou de um Short começando com som de "s", que sai com chiado na voz da ElevenLabs
  - textos acima do limite do YouTube e o que precisa ser reconferido no dia de publicar (RECONFERIR no roteiro.py)
Sai com código 1 se houver algum problema grave (marcado com !).
"""
import os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from comum import jload, chave_narracao, achar_narracao  # noqa: E402
from clips import find_bg  # noqa: E402
from align import sents  # noqa: E402
import dossie, entrega  # noqa: E402
TEXTO = ('n', 'big', 'sub', 'kicker', 'cap', 'head', 'q', 'name', 'role')   # campos da cena que aparecem na tela ou são falados


def _nm(s): return re.sub(r'\W+', ' ', unicodedata.normalize('NFC', (s or '').lower())).strip()


def verificar(E):
    E = os.path.abspath(E); cfg = jload(os.path.join(E, 'video.json'), {}); S = jload(os.path.join(E, 'scenes.json'), [])
    F = jload(os.path.join(E, 'fotos.json'), {}); C = jload(os.path.join(E, 'checagem.json'), None)
    SH = jload(os.path.join(E, 'shorts.json'), []); img = os.path.join(E, 'img')
    graves, avisos = [], []

    # 1. fotos usadas: existem e têm crédito e licença
    usadas = {}   # id -> onde é usada
    for i, s in enumerate(S):
        for k in ([s['bg']] if s.get('bg') else []) + list(s.get('bgs') or []): usadas.setdefault(k, f'cena {i + 1}')
    if (cfg.get('thumb') or {}).get('photo'): usadas.setdefault(cfg['thumb']['photo'], 'thumbnail')
    for sh in SH:
        for c in sh.get('cenas', []):
            for a in c.get('fotos') or []:
                k = (a.get('foto') or a.get('fundo')) if isinstance(a, dict) else (None if a == 'card' else a)
                if k: usadas.setdefault(k, f'Short {sh.get("nome")}')
    for k, onde in usadas.items():
        if not find_bg(img, k): graves.append(f'foto "{k}" ({onde}) não está em img/')
        elif not F.get(k, {}).get('credit') or not F.get(k, {}).get('license'):
            graves.append(f'foto "{k}" ({onde}) sem {"crédito" if not F.get(k, {}).get("credit") else "licença"} no fotos.json')

    # 2. checagem frase a frase
    if C is None: graves.append('não há checagem.json (a checagem vem antes da voz)')
    else:
        txt = ' || '.join(_nm(c.get('frase')) for c in C); fora = []
        for i, s in enumerate(S):
            for x in sents(s.get('n', '')):
                if _nm(x) not in txt: fora.append(f'cena {i + 1}: "{x[:60]}{"…" if len(x) > 60 else ""}"')
        if fora: graves.append(f'{len(fora)} frase(s) da narração fora da checagem, ex.: ' + '; '.join(fora[:3]))
        corr = [c for c in C if c.get('situacao') == 'Precisa corrigir']
        if corr: graves.append(f'{len(corr)} frase(s) marcadas "Precisa corrigir", ex.: "{corr[0].get("frase", "")[:60]}"')
        sem = sum(1 for c in C if not c.get('conferido'))
        if sem: avisos.append(f'{sem} de {len(C)} frase(s) da checagem ainda sem "Conferido"')

    # 3. narração sem voz
    pend = [(i, len(s['n'])) for i, s in enumerate(S) if s.get('n') and not achar_narracao(chave_narracao(s['n'], cfg), [E])]
    if pend: avisos.append(f'narração sem voz em {len(pend)} cena(s), {sum(n for _, n in pend)} caracteres (créditos), ex.: cena {pend[0][0] + 1}')

    # 4. Shorts
    if SH:
        import shorts
        for x in shorts.estado(E):
            if x.get('erro'): graves.append(f'Short {x["nome"]}: {x["erro"]}'); continue
            dur = x.get('real') or x.get('estimado') or 0
            if x.get('pendentes'): avisos.append(f'Short {x["nome"]}: {x["pendentes"]} caracteres de narração sem voz')
            if dur + 3.5 > 60.5: avisos.append(f'Short {x["nome"]}: cerca de {dur + 3.5:.0f} s com o cartão final ({"medido" if x.get("real") else "estimado"})')

    # 5. número interno do arquivo fora do vídeo
    pub = [(f'youtube-{cfg.get("slug", os.path.basename(E))}.txt', open(p, encoding='utf-8').read().split('\n', 1)[-1])   # a 1a linha é o cabeçalho interno
           for p in [os.path.join(E, f'youtube-{cfg.get("slug", os.path.basename(E))}.txt')] if os.path.exists(p)]
    pub += [('título', cfg.get('title', '')), ('subtítulo', cfg.get('subtitle', '')), ('thumbnail', str(cfg.get('thumb', '')))]
    for onde, t in pub:
        if re.search(r'arquivo\s*n[º°o.]?\s*\d', t or '', re.I): graves.append(f'o número interno do arquivo aparece em {onde}')

    # 6. música
    for m in cfg.get('musicas') or ([cfg['music']] if cfg.get('music') else []):
        f = m.get('file', '')
        if not os.path.exists(f if os.path.isabs(f) else os.path.join(E, f)): graves.append(f'música "{f}" não encontrada')
        elif not m.get('credit'): avisos.append(f'música "{f}" sem crédito no video.json')

    # 7. lições do cacique Raoni
    ini = [('o vídeo', S[0].get('n', '') if S else '')] + [(f'o Short {sh["nome"]}', (sh['cenas'][0].get('n') or '') if sh.get('cenas') else '') for sh in SH]
    for onde, n in ini:
        if re.match(r'\W*(s|c[eéêií])', n, re.I): avisos.append(f'{onde} começa com som de "s" ("{n[:25]}…"): costuma sair com chiado; comece por outra palavra')
    M = dossie.ler(E)
    if M:
        textos = [(f'cena {i + 1}', str(v)) for i, s in enumerate(S) for k, v in s.items() if k in TEXTO] + [(f'Short {sh["nome"]}', c.get('n') or '') for sh in SH for c in sh['cenas']]
        try:
            X = entrega.textos(E, M); avisos += entrega.conferir(X)
            textos += [('descrição do vídeo', M.YT['descricao'])] + [(f'texto do Short {s["nome"]}', ' '.join([*s['titulos'], s['descricao'].split('\n')[0]])) for s in X['shorts']]
        except (KeyError, IndexError, FileNotFoundError) as e: avisos.append(f'textos do YouTube ainda incompletos ({e})')
        for nome, certo in M.SEMPRE.items():
            antes = certo[:certo.lower().index(nome.lower())].lower()
            for onde, t in textos:
                for m in re.finditer(rf'\b{re.escape(nome)}\b(?! [A-ZÀ-Ý])', t):   # the full name (Raoni Metuktire) is fine
                    if not t[:m.start()].lower().endswith(antes): graves.append(f'{onde}: "{nome}" sem "{antes.strip()}" ("…{t[max(0, m.start() - 25):m.end() + 10]}…")')
        for x in M.RECONFERIR: avisos.append(f'reconferir no dia de publicar: {x}')

    nome = cfg.get('title') or os.path.basename(E)
    print(f'== verificar: {nome} ({len(S)} cenas, {len(usadas)} fotos usadas, {len(SH)} Shorts)')
    for g in graves: print('  ! ' + g)
    for a in avisos: print('  - ' + a)
    if not graves and not avisos: print('  tudo certo')
    return not graves


if __name__ == '__main__':
    sys.exit(0 if verificar(sys.argv[1]) else 1)
