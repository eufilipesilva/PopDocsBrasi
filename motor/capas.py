"""Capas verticais dos Shorts (1080x1920), no estilo da thumbnail do vídeo longo.

    python motor/motor.py videos/<ep> capas            # todos os Shorts que têm "capa" no shorts.json
    python motor/motor.py videos/<ep> capas <nome>

No shorts.json, cada Short pode ter:
  "capa": {"foto": id, "foco": [x, y], "zoom": 1.0, "inteira": false, "titulo": "ELE PUXOU|A ORELHA", "faixa": "de um ministro", "tam": 190}
  | separa as linhas do título. Saída: saidas/shorts/<slug>-<nome>-capa.jpg
A foto ocupa a parte de cima e o texto fica embaixo dela, para nunca cobrir o rosto. Nada importante fica nos 240 px do topo
nem do rodapé, porque a grade do perfil corta essas pontas.
"""
import base64, html, io, os, subprocess
from comum import ENV, jload, jsave, limpo, work_dir
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;700&family=IBM+Plex+Mono:wght@500&display=swap">'


def fazer(E, nomes=()):
    import dinamico
    from PIL import Image, ImageFilter
    E = os.path.abspath(E); cfg = jload(os.path.join(E, 'video.json')); slug = cfg['slug']; C = cfg.get('cores') or {}
    bg, fg, ac = C.get('fundo') or '#0B0B0B', C.get('texto') or '#F2F2F2', C.get('destaque') or '#F2F2F2'
    WD = work_dir(slug) + '-capas'; os.makedirs(WD, exist_ok=True); lista = []; feitas = []
    e = html.escape
    for sh in jload(os.path.join(E, 'shorts.json'), []):
        c = sh.get('capa')
        if not c or (nomes and sh['nome'] not in nomes): continue
        ph = dinamico.foto(E, c['foto']); AW, AH = 1080, 1280; fx, fy = c.get('foco') or (0.5, 0.3)
        k = max(AW / ph.width, AH / ph.height) * float(c.get('zoom', 1)); g = ph.resize((round(ph.width * k), round(ph.height * k)), Image.LANCZOS)
        x, y = int((g.width - AW) * fx), int((g.height - AH) * fy); im = g.crop((x, y, x + AW, y + AH))
        if c.get('inteira'):   # the whole photo over a blurred copy (two people side by side, for example)
            im = Image.eval(im.filter(ImageFilter.GaussianBlur(40)), lambda v: int(v * .5)); h = round(ph.height * AW / ph.width); im.paste(ph.resize((AW, h), Image.LANCZOS), (0, 330))
        b = io.BytesIO(); im.save(b, 'JPEG', quality=94); out = os.path.join(WD, sh['nome'] + '.png')
        lista.append(dict(w=1080, h=1920, out=out, html=FONT + f'''<style>*{{box-sizing:border-box;margin:0}}body{{background:{bg};color:{fg};font-family:Oswald,sans-serif}}</style>
<img src="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}" style="position:absolute;left:0;top:0;width:1080px;height:1280px">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.6) 0,rgba(0,0,0,.25) 16%,rgba(0,0,0,0) 26%,rgba(0,0,0,0) 44%,color-mix(in srgb,{bg} 70%,transparent) 58%,{bg} 66%)"></div>
<div style="position:absolute;right:64px;top:250px;font-weight:700;font-size:58px;border:5px solid {fg};padding:0 14px;line-height:1.3;background:rgba(0,0,0,.35)">PD</div>
<div style="position:absolute;left:64px;right:64px;bottom:330px">
 <div style="font-family:'IBM Plex Mono',monospace;font-size:42px;letter-spacing:5px;color:{ac};text-shadow:0 2px 6px #000,0 0 18px #000">{e(sh.get('titulo') or '')}</div>
 <div style="font-weight:700;font-size:{int(c.get('tam', 190))}px;line-height:1.08;letter-spacing:1px;margin:10px 0 26px;text-shadow:0 6px 30px rgba(0,0,0,.8)">{'<br>'.join(e(x) for x in c['titulo'].split('|'))}</div>
 {f'<span style="display:inline-block;background:{ac};color:{bg};font-weight:700;font-size:74px;line-height:1;padding:16px 28px 20px;text-transform:uppercase;transform:rotate(-1.5deg)">{e(c["faixa"])}</span>' if c.get('faixa') else ''}
</div>''')); feitas.append((sh['nome'], out))
    if not lista: print('  nenhum Short com "capa" no shorts.json'); return []
    jsave(lista, os.path.join(WD, 'lista.json')); subprocess.run(['node', os.path.join(HERE, 'png.js'), os.path.join(WD, 'lista.json')], check=True, env=ENV, cwd=HERE, stdin=subprocess.DEVNULL)
    os.makedirs(os.path.join(E, 'saidas', 'shorts'), exist_ok=True); saida = []
    for n, p in feitas:
        d = os.path.join(E, 'saidas', 'shorts', f'{slug}-{n}-capa.jpg'); Image.open(p).convert('RGB').save(limpo(d), quality=93); saida.append(d); print('  capa:', d)
    return saida
