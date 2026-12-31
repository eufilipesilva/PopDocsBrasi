"""Pecas comuns do motor: usadas por motor.py, shorts.py, studio.py e estudio_local/servidor.py.

Antes cada arquivo tinha a sua copia destas funcoes (o hash da narracao estava escrito em quatro lugares).
Mudar H() ou voz() muda o nome dos arquivos de narracao em cache: so mexa sabendo que isso gera a voz de novo.
"""
import glob, hashlib, json, os, subprocess, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ENV = dict(os.environ, PYTHONUTF8='1', NODE_PATH=os.path.join(HERE, 'node_modules') + os.pathsep + os.environ.get('NODE_PATH', ''))
VOZ_PADRAO = {"stability": 0.5, "similarity_boost": 0.75}
MODELO_PADRAO = 'eleven_multilingual_v2'
VOZ_TESTE = 'pt-BR-AntonioNeural'


def H(*objs):
    """Hash curto e estavel de objetos JSON (nome da narracao em cache e chaves de cache das cenas)."""
    h = hashlib.sha1()
    for o in objs: h.update(json.dumps(o, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()[:16]


def jload(p, default=None):
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else default


def jsave(obj, p):
    """Grava JSON em UTF-8 de forma atomica (um arquivo .tmp e depois troca), para nao deixar arquivo pela metade."""
    tmp = p + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f: json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def run(cmd, **kw):
    print('  $', ' '.join(map(str, cmd))[:160], flush=True)
    subprocess.run(cmd, check=True, env=ENV, **kw)


def limpo(p):
    """Apaga a versão antiga de uma saída antes de gravar a nova. A pasta PUBLICAR usa hard links: gravar por cima mudaria também o arquivo
    que o Filipe pode estar enviando ao YouTube. Assim a pasta só muda quando a entrega roda de novo."""
    if os.path.exists(p): os.remove(p)
    return p


def work_dir(slug):
    """Pasta dos arquivos pesados intermediarios ($POPDOCS_WORK ou a pasta temporaria do sistema).
    Com POPDOCS_WORK=F:/popdocs-work/<ep> (como no LEIA-ME), o episodio usa essa pasta e cada Short dele a pasta
    vizinha F:/popdocs-work/<ep>-<nome>: antes os Shorts usavam a mesma pasta do episodio e estragavam o cache dele.
    Com POPDOCS_WORK=F:/popdocs-work (sem o episodio), cada video ganha a sua subpasta."""
    w = os.environ.get('POPDOCS_WORK'); f = os.path.expanduser('~/.popdocs/pasta-de-trabalho.txt')   # sem a variavel, vale a pasta escrita nesse arquivo (o disco C: do PC enche)
    if not w and os.path.exists(f):
        w = open(f, encoding='utf-8').read().strip()
        if not os.path.isdir(os.path.dirname(w)): w = None   # disco externo ausente
    if not w: return os.path.join(tempfile.gettempdir(), 'popdocs-work', slug)
    w = os.path.normpath(w); b = os.path.basename(w)
    if b == slug: return w
    return os.path.join(os.path.dirname(w), slug) if slug.startswith(b + '-') else os.path.join(w, slug)


def nvenc():
    """True se a placa de video grava H.264 (NVIDIA NVENC). Testa uma vez por processo. POPDOCS_GPU=0 desliga."""
    global _NV
    if _NV is None:
        _NV = os.environ.get('POPDOCS_GPU') != '0' and subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-f', 'lavfi', '-i', 'color=black:s=256x256:d=0.2', '-c:v', 'h264_nvenc', '-f', 'null', '-'],
                                                                     capture_output=True).returncode == 0
    return _NV
_NV = None


def h264(crf, preset, cq):
    """Opcoes de gravacao: placa de video quando tem (cq), senao processador (crf e preset)."""
    if nvenc(): return ['-c:v', 'h264_nvenc', '-preset', 'p7', '-tune', 'hq', '-rc', 'vbr', '-cq', str(cq), '-b:v', '0', '-spatial-aq', '1', '-temporal-aq', '1', '-bf', '3', '-profile:v', 'high']
    return ['-c:v', 'libx264', '-preset', preset, '-crf', str(crf)]


def voz(cfg):
    """(voice_id, modelo, ajustes) da ElevenLabs definidos no video.json."""
    return cfg.get('voice_id'), cfg.get('voice_model', MODELO_PADRAO), cfg.get('voice_settings', VOZ_PADRAO)


def voz_da_fala(texto, cfg):
    """Os ajustes de voz de UMA fala. "voz_refaz" do video.json ({texto: {voice_tag, voice_settings, voice_lang, tomada}}) troca so os dela, para
    regravar uma fala que saiu com sotaque sem mexer na chave (e no custo) das outras. Quem escreve ali e motor/sotaque.py."""
    return {**cfg, **(cfg.get("voz_refaz") or {}).get(texto, {})}


def chave_narracao(texto, cfg):
    """Nome (sem .mp3) da narracao final de um texto: muda quando o texto ou a voz mudam."""
    c = voz_da_fala(texto, cfg)
    return H(texto, *voz(c), *([c["voice_tag"]] if c.get("voice_tag") else []), *([c["voice_lang"]] if c.get("voice_lang") else []), *([c["tomada"]] if c.get("tomada") else []))


# o acabamento que o Filipe escolheu em 30/12/2026 (amostra B): menos ronco, um pouco de presença, compressão leve e freio no "s"
ACABAMENTO = ("highpass=f=70,equalizer=f=260:t=q:w=1.1:g=-1.2,equalizer=f=3200:t=q:w=1.0:g=1,"
              "acompressor=threshold=-20dB:ratio=1.8:attack=15:release=180,equalizer=f=7000:t=q:w=1.1:g=-4")
# o Eleven v4 fala o "s" mais forte: o freio extra só age quando ele passa do ponto, e o resto da fala continua com brilho
FREIO_S = "acrossover=split=4800:order=4th[lo][hi];[hi]acompressor=threshold=-37dB:ratio=4:attack=1:release=45:knee=4:detection=rms[h2];[lo][h2]amix=inputs=2:normalize=0"
NIVEL = -19.5                                                   # volume da fala (dB) em que toda gravação entra na montagem


def le_voz(mp3, cfg, ritmo=1):
    """Uma narração gravada, pronta para a montagem (float32, mono, 48 kHz): no mesmo volume das outras e com o acabamento. Vale para o longo e para os Shorts."""
    import numpy as np
    le = lambda *a, **k: np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', *a, '-f', 'f32le', '-ac', '1', '-ar', '48000', '-'], capture_output=True, check=True, **k).stdout, np.float32)
    x = le('-i', mp3); r = x[:len(x) // 2400 * 2400].reshape(-1, 2400); r = np.sqrt((r ** 2).mean(1)); v = r[r > r.max() * .06]
    g = max(-3., min(3., NIVEL - 10 * float(np.log10((v ** 2).mean() + 1e-12)))) if len(v) else 0.
    af = f"volume={g:.2f}dB," + ACABAMENTO + ("," + FREIO_S if voz(cfg)[1] == 'eleven_v4' else "") + (f",atempo={ritmo}" if ritmo != 1 else "")
    return le('-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', '-', '-af', af, input=x.tobytes()).copy()


def chave_teste(texto, voz_teste):
    return H(texto, voz_teste, 'edge-tts')


def achar_narracao(chave, pastas, episodio=None):
    """Caminho de audio/<chave>.mp3 na primeira pasta que tiver, ou None.
    Com `episodio`, procura tambem nos Shorts de todos os episodios (a frase final do gancho e igual em todos)."""
    for d in pastas:
        p = os.path.join(d, 'audio', chave + '.mp3')
        if os.path.exists(p): return p
    if episodio:
        achados = glob.glob(os.path.join(os.path.dirname(os.path.abspath(episodio)), '*', 'shorts', '*', 'audio', chave + '.mp3'))
        if achados: return achados[0]
    return None


def eleven_key():
    """Chave da ElevenLabs: variavel ELEVENLABS_API_KEY ou ~/.popdocs/elevenlabs.txt. None no ambiente do Claude na nuvem,
    onde o proxy de rede acrescenta a chave."""
    k = os.environ.get('ELEVENLABS_API_KEY')
    p = os.path.join(os.path.expanduser('~'), '.popdocs', 'elevenlabs.txt')
    if not k and os.path.exists(p): k = open(p, encoding='utf-8').read().strip()
    return k or None


def eleven_grava(texto, cfg):
    """O mp3 (bytes) de uma fala na ElevenLabs. Gasta credito. "voice_tag" do video.json ("[serious] ") vai antes do texto e nao e falada."""
    import urllib.request
    cfg = voz_da_fala(texto, cfg); v, m, aj = voz(cfg); c = eleven_key()
    r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{v}?output_format=mp3_44100_128", data=json.dumps({"text": cfg.get("voice_tag", "") + texto, "model_id": m, "voice_settings": aj, **({"language_code": cfg["voice_lang"]} if cfg.get("voice_lang") else {})}).encode(), headers={"Content-Type": "application/json", **({"xi-api-key": c} if c else {})})
    return urllib.request.urlopen(r, timeout=180).read()


def voz_gratis(texto, voz_teste, mp3):
    """Gera a narracao de teste (edge-tts, gratis) em mp3. Levanta ImportError se o pacote faltar."""
    import asyncio, edge_tts
    os.makedirs(os.path.dirname(mp3), exist_ok=True)
    for t in range(4):   # o servico gratis as vezes nao devolve som: espera um pouco e tenta de novo
        try: asyncio.run(edge_tts.Communicate(texto, voz_teste).save(mp3 + '.part')); break
        except Exception:
            if t == 3: raise
            time.sleep(3 * (t + 1))
    os.replace(mp3 + '.part', mp3)
