"""Publicação dos Shorts no TikTok e no Instagram (Reels).

Por episódio, videos/<slug>/redes.json guarda, para cada Short (pelo nome dele em shorts.json):
  {"posts": {"escrito": {"capa": "texto da capa",
                         "tiktok":    {"legenda": "...", "estado": "rascunho|pronto|postado", "link": "", "postado_em": ""},
                         "instagram": {"legenda": "...", "estado": "...", "link": "", "postado_em": ""},
                         "feito": {"tt_ia": true, ...}}}}      # caixas marcadas da lista de conferência (PASSOS)

O perfil do canal nas duas redes (nome, @, bio, link, foto) fica em canal/redes.json, e o guia em canal/REDES-SOCIAIS.md.
O Estúdio local mostra tudo isso na aba Redes. Nada aqui publica: o Filipe posta pelo app de cada rede.

Rascunho automático (botão "Gerar rascunho"): só reaproveita textos já checados do Short (a narração dele)
e o rodapé padrão do canal. Nenhum fato novo entra sem passar pela checagem.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from comum import jload, jsave  # noqa: E402
import shorts  # noqa: E402

CANAL = os.path.join(os.path.dirname(HERE), 'canal', 'redes.json')
REDES = ('tiktok', 'instagram')
ESTADOS = ('rascunho', 'pronto', 'postado')
LIMITE = {'tiktok': 2200, 'instagram': 2200}   # legenda: o Instagram aceita 2.200 caracteres; no TikTok usamos o mesmo teto por segurança
MAX_TAGS = {'tiktok': 5, 'instagram': 5}       # o Instagram passou a limitar a 5 hashtags por post (dez. 2025); no TikTok 3 a 5 bastam

# lista de conferência na hora de postar: (id, rede, texto). rede '' = vale para as duas
PASSOS = [
    ('yt_no_ar', '', 'O dossiê completo já está no ar no YouTube (o Short chama para ele).'),
    ('tt_video', 'tiktok', 'Vídeo enviado inteiro, sem corte e sem filtro (o arquivo já é 9:16).'),
    ('tt_legenda', 'tiktok', 'Legenda colada (já tem as hashtags no fim).'),
    ('tt_capa', 'tiktok', 'Capa escolhida: um quadro com o nome do personagem, ou o texto da capa sugerido.'),
    ('tt_ia', 'tiktok', 'Em "Mais opções", ligado o rótulo de conteúdo gerado por IA (a narração é voz sintética).'),
    ('tt_link', 'tiktok', 'Depois de postar, colei aqui o link do post e marquei como postado.'),
    ('ig_video', 'instagram', 'Postado como Reel, com o vídeo inteiro e sem filtro.'),
    ('ig_legenda', 'instagram', 'Legenda colada, com no máximo 5 hashtags.'),
    ('ig_capa', 'instagram', 'Capa escolhida (o Instagram corta a capa em quadrado no perfil: o nome precisa caber no meio).'),
    ('ig_ia', 'instagram', 'Rótulo de IA marcado, se o app oferecer a opção (a narração é voz sintética).'),
    ('ig_feed', 'instagram', '"Compartilhar também no feed" ligado, para o Reel aparecer na grade do perfil.'),
    ('ig_link', 'instagram', 'Depois de postar, colei aqui o link do post e marquei como postado.'),
]

RODAPE = 'Narração: voz sintética (ElevenLabs). Imagens de arquivo em domínio público ou licença livre.'
CONVITE = 'Dossiê completo no YouTube, no canal PopDocsBrasil (link no perfil).'


def arquivo(E):
    return os.path.join(E, 'redes.json')


def ler(E):
    d = jload(arquivo(E), {}) or {}
    d.setdefault('posts', {})
    return d


def salvar(E, posts):
    """Guarda só os campos conhecidos, para o arquivo não virar depósito de qualquer coisa."""
    out = {}
    for nome, p in (posts or {}).items():
        shorts.nome_ok(nome)
        q = {'capa': str(p.get('capa') or '')}
        for r in REDES:
            x = p.get(r) or {}
            q[r] = {'legenda': str(x.get('legenda') or ''), 'estado': x.get('estado') if x.get('estado') in ESTADOS else 'rascunho',
                    'link': str(x.get('link') or '').strip(), 'postado_em': str(x.get('postado_em') or '')}
        ids = {i for i, _, _ in PASSOS}
        q['feito'] = {k: True for k, v in (p.get('feito') or {}).items() if v and k in ids}
        out[nome] = q
    jsave({'posts': out}, arquivo(E))
    return out


def hashtags(txt):
    return re.findall(r'(?<![\w#])#[\wÀ-ÿ]+', txt or '')


def tag_nome(cfg):
    """#NomeDoPersonagem a partir de 'POPDOCSBRASIL · DOSSIÊ RUDOLF DIESEL'."""
    nome = shorts.titulo_padrao(cfg).title()
    return '#' + re.sub(r'[^\wÀ-ÿ]', '', nome) if nome else ''


def rascunho(E, nome):
    """Primeira versão das legendas de um Short, feita só com a narração já checada dele e o rodapé padrão."""
    cfg = jload(os.path.join(E, 'video.json'), {})
    sh = next((s for s in shorts.lista(E) if s.get('nome') == nome), None)
    if not sh: raise ValueError(f'o Short {nome!r} não está em shorts.json')
    falas = [n for _, n, _ in shorts.narracoes(E, sh) if n]
    corpo = ' '.join(falas[:2])   # as duas primeiras falas do Short: o gancho, já checado
    if len(falas) > 2 and 'dossiê completo' not in falas[-1].lower():
        corpo += ' ' + falas[-1]   # a fala final, quando não é a chamada (essa já vai no convite padrão)
    linhas = [corpo.strip(), '', CONVITE]
    if sh.get('nota'): linhas.append(sh['nota'])
    linhas += ['', RODAPE, '', '']
    tags = [t for t in (tag_nome(cfg), '#Historia', '#Dossie', '#Documentario', '#PopDocsBrasil') if t]
    base = '\n'.join(linhas)
    capa = (jload(os.path.join(E, 'shorts', nome, 'video.json'), {}) or {}).get('title', '') or sh.get('titulo', '')
    return {'capa': capa, 'tiktok': base + ' '.join(tags[:MAX_TAGS['tiktok']]), 'instagram': base + ' '.join(tags[:MAX_TAGS['instagram']])}


def painel(E):
    """Tudo o que a aba Redes do Estúdio precisa para um episódio."""
    cfg = jload(os.path.join(E, 'video.json'), {})
    est = {x.get('nome'): x for x in shorts.estado(E)}
    lst = [{'nome': s['nome'], 'estilo': s.get('estilo', 'escrito'), 'titulo': s.get('titulo', ''),
            'capa': (jload(os.path.join(E, 'shorts', s['nome'], 'video.json'), {}) or {}).get('title', ''),
            'saidas': (est.get(s['nome']) or {}).get('saidas', {}), 'real': (est.get(s['nome']) or {}).get('real')} for s in shorts.lista(E)]
    return {'slug': cfg.get('slug', os.path.basename(E)), 'shorts': lst, 'posts': ler(E)['posts'],
            'passos': [{'id': i, 'rede': r, 't': t} for i, r, t in PASSOS], 'limite': LIMITE, 'max_tags': MAX_TAGS}


def canal():
    return jload(CANAL, {}) or {}


def salvar_canal(d):
    if not isinstance(d, dict): raise ValueError('dados inválidos')
    jsave(d, CANAL)
