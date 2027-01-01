#!/usr/bin/env python3
"""PopDocsBrasil video engine.

usage:  python3 motor.py <video_dir> [--teste] [step ...]
steps:  tts plan shots clips trans mix srt thumb previas   (default: all, in that order)
        celular   (not in the default list) makes a light 540p copy of the final video for phones
        verificar  checks photos, credits, fact-check and missing narration before a render (renders nothing)
        shorts [nome ...]  vertical Shorts from this episode, configured in shorts.json (see shorts.py)
--teste renders a draft with a free synthetic voice (edge-tts): no ElevenLabs credits are spent.
        The draft has its own work dir and narration cache and is saved as saidas/<slug>-TESTE.mp4.

<video_dir> (kept in the project files) holds:
  video.json         title, texts, voice, music, thumbnail settings
  scenes.json        the scene list (type, on-screen fields, narration "n")
  transitions.json   one entry per boundary (created with defaults if missing)
  fotos.json         photo library: key -> {cap, credit, license, source}
  img/<key>.jpg      the photos (or img/<key>.mp4 / .webm: a short silent clip used like a photo)
  audio/<hash>.mp3   cached narration, named by text+voice (only generated when a text is new)
  saidas/            final video, subtitles, thumbnail
A Short (see shorts.py) is a small video folder whose video.json has "base": "../.." (the episode folder):
photos, photo library, music and the episode's narration cache are read from there, so nothing is copied.
"legendas": false in video.json renders without the small burned-in subtitles.
Heavy intermediate files go to the work dir ($POPDOCS_WORK or /tmp/popdocs-work/<slug>).
Each step only redoes scenes whose inputs changed (hashes in the work dir).
"""
import functools, hashlib, inspect, json, os, sys, shutil, subprocess, urllib.request, urllib.error
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from comum import ACABAMENTO, FREIO_S, NIVEL, le_voz, H, ENV, run, limpo, work_dir, voz, chave_narracao, chave_teste, achar_narracao, eleven_key, eleven_grava, voz_gratis, nvenc, VOZ_TESTE  # noqa: E402
from clips import find_bg, still, treat, IMG_EXT, VID_EXT  # noqa: E402
import cores as CO
from deftrans import CORES_PADRAO, default_transitions  # noqa: E402
from align import build_plan  # noqa: E402
SR = 24000; FPS = 30
FX_VER = 2   # raise when the look of an effect in clips.py changes (ambient, extra photos, detail zoom): scenes that use it are redrawn
STEPS = ['tts', 'plan', 'shots', 'clips', 'trans', 'mix', 'srt', 'thumb', 'previas']
@functools.lru_cache(None)
def fhash(path):
    """Hash of the file's content, not of its date: git pull, a copy or a new line-ending no longer redraws the whole video."""
    if not path or not os.path.exists(path): return None
    b = open(path, 'rb').read(); return hashlib.sha1(b.replace(b'\r\n', b'\n') if path.endswith(('.html', '.py', '.js')) else b).hexdigest()[:16]

class Video:
    def __init__(self, vdir, teste=False, sufixo=''):
        self.V = os.path.abspath(vdir); self.teste = teste
        self.cfg = json.load(open(f'{self.V}/video.json'))
        self.B = os.path.normpath(os.path.join(self.V, self.cfg['base'])) if self.cfg.get('base') else self.V   # where photos and music live
        self.slug = self.cfg['slug']
        self.WD = work_dir(self.slug) + ('-teste' if teste else '') + sufixo
        self.out = self.slug + ('-TESTE' if teste else '')
        os.makedirs(self.WD, exist_ok=True); os.makedirs(f'{self.V}/saidas', exist_ok=True); os.makedirs(f'{self.V}/audio', exist_ok=True)
        self.S = json.load(open(f'{self.V}/scenes.json'))
        if self.cfg.get('respiro'):                                 # extra silence (s) after each spoken scene: the v4 voice runs faster
            for s in self.S:
                if s['t'] not in ('chapter', 'title', 'end', 'clip') and 'post' not in s: s['post'] = round(.6 + self.cfg['respiro'], 2)
        fp = next((f for f in (f'{self.V}/fotos.json', f'{self.B}/fotos.json') if os.path.exists(f)), None)
        self.fotos = json.load(open(fp)) if fp else {}
        hp = f'{self.WD}/hashes.json'
        self.hashes = json.load(open(hp)) if os.path.exists(hp) else {}

    def save_hashes(self): json.dump(self.hashes, open(f'{self.WD}/hashes.json', 'w'), indent=0)
    def w(self, *p): return os.path.join(self.WD, *p)

    # ---------- scenes as rendered (photo caption/credit resolved from the library) ----------
    def resolved(self):
        out = []
        for s in self.S:
            s = dict(s)
            bg = s.get('bg')
            if bg:
                if not self.bgpath(bg):
                    print(f'  ! foto ou vídeo "{bg}" não encontrado em img/; cena fica sem foto'); s.pop('bg')
                else:
                    f = self.fotos.get(bg, {})
                    if f.get('modo') in ('pb', 'cor', 'tom'): s['fotoModo'] = f['modo']
                    for k, v in (('foco', 'fotoFoco'), ('enquadrar', 'fotoEnq'), ('recorte', 'fotoRecorte')):   # framing: scene overrides library
                        if s.get(k) or f.get(k): s[v] = s.get(k) or f.get(k)
                    if s['t'] != 'title': s.setdefault('cap', f.get('cap', ''))
                    s.setdefault('credit', f.get('credit', ''))
                    if self.cfg.get('ambiente'): s['amb'] = 'luz'; s['fxv'] = FX_VER   # the light breathes over photos and background clips (the dust layer was dropped: it looked artificial)
                    extra = []   # more photos in the same scene ('bgs'): each one framed and credited from the library
                    for k2 in s.pop('bgs', None) or []:
                        f2 = self.fotos.get(k2, {}); p2 = self.bgpath(k2)
                        if not p2: print(f'  ! foto extra "{k2}" não encontrada em img/'); continue
                        if p2.lower().endswith(('.mp4', '.webm', '.mov', '.m4v')): print(f'  ! "{k2}" é vídeo: fotos extras precisam ser imagens'); continue
                        e = {'key': k2, 'auto': True, 'hash': fhash(p2), 'cap': f2.get('cap', ''), 'credit': f2.get('credit', ''), 'date': f2.get('date', '')}   # each photo shows its own caption and credit
                        if f2.get('modo') in ('pb', 'cor', 'tom'): e['fotoModo'] = f2['modo']
                        for k, v in (('foco', 'fotoFoco'), ('enquadrar', 'fotoEnq'), ('recorte', 'fotoRecorte')):
                            if f2.get(k): e[v] = f2[k]
                        extra.append(e)
                    if extra: s['fundos'] = extra; s['fxv'] = FX_VER
                    if s.get('zoom'): s['fxv'] = FX_VER
            out.append(s)
        return out

    def bgpath(self, key):
        return find_bg(f'{self.B}/img', key)

    def prepare(self):
        for t in ('frame.html', 'thumb.html'): shutil.copy(f'{HERE}/templates/{t}', self.w(t))
        for t in ('shots.js', 'clips.py', 'trans.py'): shutil.copy(f'{HERE}/{t}', self.w(t))
        ENV['POPDOCS_NVENC'] = '1' if nvenc() else '0'   # the workers (clips.py, trans.py) encode on the NVIDIA card when there is one
        ENV['POPDOCS_IMG'] = os.path.join(self.B, 'img')
        ENV['POPDOCS_LEGENDAS'] = '0' if self.cfg.get('legendas') is False else '1'
        json.dump(self.resolved(), open(self.w('scenes.json'), 'w'), ensure_ascii=False)
        json.dump(self.meta(), open(self.w('meta.json'), 'w'), ensure_ascii=False)
        json.dump(self.cores(), open(self.w('cores.json'), 'w'), ensure_ascii=False)

    def cores(self):
        return {**CORES_PADRAO, **{k: v for k, v in (self.cfg.get('cores') or {}).items() if v}}

    def meta(self):
        c = self.cfg
        m = {k: c.get(k, '') for k in ('brand', 'titleKick', 'title', 'subtitle', 'endTitle', 'endNote', 'endCredits', 'photoTag')}
        m['cores'] = self.cores(); return m

    def meta_of(self, t):
        """The video-wide texts one scene type really shows. Used in the cache key, so that editing the final
        credits only redraws the closing scene and editing the title only redraws the opening."""
        m = self.meta(); own = {'title': ('titleKick', 'title', 'subtitle'), 'end': ('endTitle', 'endNote', 'endCredits')}
        drop = [k for tt, ks in own.items() if tt != t for k in ks]
        return {k: v for k, v in m.items() if k not in drop}

    # ---------- 1. narration ----------
    def tts(self):
        """Final voice (ElevenLabs) or, with --teste, the free draft voice (edge-tts). Each text is generated once:
        the mp3 is named by text + voice, so reordering scenes or rendering again costs nothing."""
        os.makedirs(self.w('aud'), exist_ok=True)
        if self.teste:
            vt = self.cfg.get('voz_teste', VOZ_TESTE); pasta = f'{self.V}/audio-teste'; os.makedirs(pasta, exist_ok=True)
            import importlib.util
            if not importlib.util.find_spec('edge_tts'): sys.exit('  ! falta o pacote edge-tts. Rode: pip install edge-tts')
        for i, s in enumerate(self.S):
            if not s.get('n'): continue
            if self.teste:
                key = chave_teste(s['n'], vt); mp3 = f'{pasta}/{key}.mp3'
                if not os.path.exists(mp3): voz_gratis(s['n'], vt, mp3); print(f'  voz de teste: cena {i}', flush=True)
            else:
                key = chave_narracao(s['n'], self.cfg)
                # a Short also finds the episode's narration (base) and the one of other Shorts (the hook's closing line)
                mp3 = achar_narracao(key, [self.V, self.B], self.B if self.B != self.V else None) or self.eleven(s['n'], f'{self.V}/audio/{key}.mp3', i)
            wav = self.w('aud', f'{i:02d}.wav')
            if self.hashes.get(f'wav{i:02d}') != key or not os.path.exists(wav):
                run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav])
                self.hashes[f'wav{i:02d}'] = key
        self.save_hashes()

    def eleven(self, texto, mp3, i):
        """Generates one narration with ElevenLabs (spends credits) and saves it as `mp3`."""
        k = eleven_key()
        try: data = eleven_grava(texto, self.cfg)
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f'  ! A ElevenLabs recusou a narração da cena {i + 1} (erro {e.code}). '
                         + ('Confira a chave em ~/.popdocs/elevenlabs.txt (permissão de Text to Speech).' if k else
                            'Este computador não tem a chave: faça a versão de teste (voz grátis) ou peça ao Claude para gerar a voz na nuvem e depois rode git pull.'))
            raise
        os.makedirs(os.path.dirname(mp3), exist_ok=True); open(mp3 + '.part', 'wb').write(data); os.replace(mp3 + '.part', mp3)
        print(f'  voz gerada: cena {i} ({len(texto)} caracteres)', flush=True)
        return mp3

    # ---------- 2. timing plan + narration track ----------
    def plan(self):
        plan, narr = build_plan(self.S, self.w('aud'), SR)
        json.dump(plan, open(self.w('plan.json'), 'w'), ensure_ascii=False)
        if not self.teste or not os.path.exists(f'{self.V}/saidas/{self.slug}.mp4'):   # a draft only fills the Studio timings while there is no final video
            os.makedirs(f'{self.V}/previas', exist_ok=True); json.dump(plan, open(f'{self.V}/previas/plan.json', 'w'), ensure_ascii=False)
        sf.write(self.w('narr.wav'), narr, SR)
        total = plan[-1]['start'] + plan[-1]['dur']
        print(f'  duração total {total:.1f}s ({int(total//60)}min{int(total%60):02d}s), {sum(len(p["subs"]) for p in plan)} legendas')
        tp = f'{self.V}/transitions.json'
        if not os.path.exists(tp) or len(json.load(open(tp))) != len(self.S) - 1:   # scenes were added or removed: the old list no longer fits
            json.dump(default_transitions(self.S, self.cfg), open(f'{self.V}/transitions.json', 'w'), ensure_ascii=False, indent=1)
            print('  transições padrão criadas')

    def scene_keys(self):
        P = json.load(open(self.w('plan.json'))); R = self.resolved()
        tpl = [fhash(f'{HERE}/{f}') for f in ('templates/frame.html', 'shots.js', 'clips.py')]
        keys = []
        for i, s in enumerate(R):
            # the start time is left out: a longer or shorter scene earlier in the video no longer redraws all the later ones
            q = {k: v for k, v in P[i].items() if k != 'start'}; q['frames'] = round((P[i]['start'] + P[i]['dur']) * FPS) - round(P[i]['start'] * FPS)
            keys.append(H(s, q, tpl, self.meta_of(s['t']), [fhash(self.bgpath(b)) for b in [s.get('bg'), *(self.S[i].get('bgs') or [])] if b]))
        return keys

    # ---------- 3. still frames of each scene state + subtitles ----------
    def shots(self):
        self.prepare(); keys = self.scene_keys()
        todo = [i for i, k in enumerate(keys) if self.hashes.get(f'shot{i:02d}') != k or not os.path.exists(self.w('png', f'{i:02d}_0.png'))]
        if todo:
            run(['node', 'shots.js', *map(str, todo)], cwd=self.WD)
            for i in todo: self.hashes[f'shot{i:02d}'] = keys[i]
            self.save_hashes()
        print(f'  {len(todo)} cenas redesenhadas')

    # ---------- 4. one clip per scene ----------
    def clips(self):
        self.prepare(); keys = self.scene_keys()
        todo = [i for i, k in enumerate(keys) if self.hashes.get(f'clip{i:02d}') != k or not os.path.exists(self.w('clips', f'{i:02d}.mp4'))]
        if todo:
            run([sys.executable, 'clips.py', *map(str, todo)], cwd=self.WD)
            for i in todo:
                self.hashes[f'clip{i:02d}'] = keys[i]
                # a re-rendered clip always invalidates its transition segment and its neighbours',
                # even when the key is the same (e.g. the clips folder was deleted by hand)
                for j in (i - 1, i, i + 1): self.hashes.pop(f'tr{j:02d}', None)
            self.save_hashes()
        print(f'  {len(todo)} clipes renderizados')

    # ---------- 5. transitions + subtitles burned in ----------
    def trans(self):
        self.prepare()
        T = json.load(open(f'{self.V}/transitions.json'))
        json.dump(T, open(self.w('transitions.json'), 'w'), ensure_ascii=False)
        # scenes whose clip, neighbours or boundary transitions changed
        n = len(self.S); todo = []
        for i in range(n):
            k = H(self.hashes.get(f'clip{i:02d}'), self.hashes.get(f'clip{i-1:02d}'), self.hashes.get(f'clip{i+1:02d}'),
                  T[i - 1] if i > 0 else None, T[i] if i < n - 1 else None,
                  fhash(f'{HERE}/trans.py'), self.cores(), ENV['POPDOCS_LEGENDAS'])
            if self.hashes.get(f'tr{i:02d}') != k or not os.path.exists(self.w('trans', f'{i:02d}.mp4')): todo.append((i, k))
        if todo:
            run([sys.executable, 'trans.py', '--edges', *[str(i) for i, _ in todo]], cwd=self.WD)
            for i, k in todo: self.hashes[f'tr{i:02d}'] = k
        self.save_hashes()
        print(f'  {len(todo)} cenas com transição refeitas')

    def music_loop(self, file, length, out):
        """Repeat one music file (4 s crossfade between repeats) to `length` seconds."""
        src = file if os.path.isabs(file) else f"{self.B}/{file}"
        ln = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
        loops = int(length // (ln - 4)) + 1
        ins = sum([['-i', src] for _ in range(loops)], [])
        if loops == 1: fc = '[0]'
        else:
            fc = ''; cur = '[0]'
            for k in range(1, loops):
                nxt = f'[x{k}]'; fc += f'{cur}[{k}]acrossfade=d=4{nxt};'; cur = nxt
            fc += cur
        fc += f'atrim=0:{length}[m]'
        run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[m]', '-ar', '48000', '-ac', '2', out])
        return out

    # ---------- 6. final mix ----------
    def voz_final(self, P):
        """The narration at 48 kHz straight from the recorded mp3s, with the finish, in narr48.wav. narr.wav stays at 24 kHz: it only times the words
        (it used to go into the video too, and lost everything above 12 kHz)."""
        from align import pads
        R = 48000; som = np.zeros(int(round((P[-1]['start'] + P[-1]['dur']) * R)) + R, np.float32)
        for i, s in enumerate(self.S):
            if not s.get('n'): continue
            if self.teste: mp3 = f"{self.V}/audio-teste/{chave_teste(s['n'], self.cfg.get('voz_teste', VOZ_TESTE))}.mp3"
            else: mp3 = achar_narracao(chave_narracao(s['n'], self.cfg), [self.V, self.B], self.B if self.B != self.V else None)
            x = le_voz(mp3, {} if self.teste else self.cfg)
            a = int(round((P[i]['start'] + pads(s)[0]) * R)); b = min(a + len(x), int(round((P[i]['start'] + P[i]['dur']) * R)), len(som)); som[a:b] = x[:b - a]
        sf.write(self.w('narr48.wav'), som[:-R], R, subtype='FLOAT')

    def ganho_voz(self):
        """One fixed gain (dB) that brings the whole narration to the target loudness. The old one-pass loudnorm changed the gain
        along the way: it started too loud, hit the ceiling and made the first seconds of every video sound harsh."""
        t = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', self.w('narr48.wav'), '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
        return round(float(self.cfg.get('lufs', -14)) - float(json.loads(t[t.rindex('{'):t.rindex('}') + 1])['input_i']), 2)

    def som(self):
        """Only the final sound (narration + music) in saidas/<slug>-som.wav, without drawing any scene: enough for a "dinamico" Short."""
        self.mix(so_som=True)

    def mix(self, so_som=False):
        P = json.load(open(self.w('plan.json'))); total = P[-1]['start'] + P[-1]['dur']
        out = f"{self.V}/saidas/{self.out}" + ('-som.wav' if so_som else '.mp4'); segs = self.cfg.get('musicas') or [dict(self.cfg['music'], cena=1)]
        chave = H(P, segs, self.cfg.get('music_volume'), self.cfg.get('music_cede'), self.cfg.get('lufs'), fhash(self.w('narr.wav')), [fhash(m['file'] if os.path.isabs(m['file']) else f"{self.B}/{m['file']}") for m in segs],
              None if so_som else [self.hashes.get(f'tr{i:02d}') for i in range(len(self.S))], [fhash(self.bgpath(s['bg'])) for s in self.S if s['t'] == 'clip' and s.get('bg')],
              [inspect.getsource(f) for f in (Video.mix, Video.music_loop, Video.ganho_voz, Video.cite_track, Video.voz_final, le_voz)], ACABAMENTO, FREIO_S, NIVEL)
        if os.path.exists(out) and self.hashes.get('som' if so_som else 'mix') == chave: print('  nada mudou:', out); return
        if not so_som: open(self.w('trans', 'list.txt'), 'w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(self.S))))
        if not so_som: run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', self.w('trans', 'list.txt'), '-c', 'copy', self.w('video.mp4')])
        # music: one track for the whole video ('music'), or one per section ('musicas': [{cena, file, credit}], cena = first scene, 1-based)
        starts = [P[s['cena'] - 1]['start'] if s.get('cena', 1) > 1 else 0 for s in segs]; ends = starts[1:] + [total]
        parts = []
        for k, s in enumerate(segs):   # each section is longer by the 3 s crossfade, so every change starts exactly on its scene
            parts.append(self.music_loop(s['file'], ends[k] - starts[k] + (3 if k < len(segs) - 1 else 0), self.w(f'music_part{k}.wav')))
        ins = sum([['-i', p] for p in parts], []); fc = '[0]'
        if len(parts) > 1:
            fc = ''; cur = '[0]'
            for k in range(1, len(parts)):
                nxt = f'[y{k}]'; fc += f'{cur}[{k}]acrossfade=d=3{nxt};'; cur = nxt
            fc += cur
        fc += f'atrim=0:{total},afade=t=in:d=2,afade=t=out:st={total-7}:d=7[m]'
        run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[m]', '-ar', '48000', '-ac', '2', self.w('music_bed.wav')])
        cites = self.cite_track(P, total)   # original sound of 'clip' scenes; music goes to zero under them
        vol = self.cfg.get('music_volume', 0.20)   # music_cede: quanto a música baixa quando a voz entra (5 = padrão; 1.5 = quase não mexe, para trilha contínua e bem no fundo)
        limpo(out); self.voz_final(P)
        run(['ffmpeg', '-loglevel', 'error', '-y', *(['-f', 'lavfi', '-i', 'anullsrc'] if so_som else ['-i', self.w('video.mp4')]), '-i', self.w('narr48.wav'), '-i', self.w('music_bed.wav'), *(['-i', cites] if cites else []), '-filter_complex',
             f"[1:a]aresample=48000,volume={self.ganho_voz()}dB,alimiter=limit=0.89:attack=5:release=250:asc=1:level=false,aformat=channel_layouts=stereo,apad,asplit=2[n][sc];[2:a]volume={vol}[mu];"
             f"[mu][sc]sidechaincompress=threshold=0.02:ratio={self.cfg.get('music_cede', 5)}:attack=40:release=700:makeup=1[duck];"
             + ("[3:a]aformat=sample_rates=48000:channel_layouts=stereo,apad[ct];[n][duck][ct]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89:attack=5:release=250:asc=1:level=false[a]" if cites else
                "[n][duck]amix=inputs=2:normalize=0:duration=shortest,alimiter=limit=0.89:attack=5:release=250:asc=1:level=false[a]"),
             *([] if so_som else ['-map', '0:v']), '-map', '[a]', *(['-c:a', 'pcm_s16le', '-t', f'{total:.2f}'] if so_som else ['-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', f'{total:.2f}', '-movflags', '+faststart']), out])
        self.hashes['som' if so_som else 'mix'] = chave; self.save_hashes()
        print('  som final:' if so_som else '  vídeo final:', out)

    def cite_track(self, P, total):
        """Scenes of type 'clip' keep the clip's own sound (field "som": false turns it off).
        Builds cites.wav with those sounds at their place in the timeline and silences the music bed under them."""
        R = self.resolved(); SRM = 48000; spans = []
        track = np.zeros((int(total * SRM) + SRM, 2), np.float32)
        for i, s in enumerate(R):
            if s['t'] != 'clip' or not s.get('bg') or s.get('som') is False: continue
            src = self.bgpath(s['bg']); a0 = P[i]['start']; d = P[i]['dur']; wav = self.w(f'cite{i:02d}.wav')
            run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(float(s.get('vin', 0) or 0)), '-t', f'{d:.2f}', '-i', src, '-vn',
                 '-af', f"loudnorm=I=-16:TP=-1.5:LRA=11,volume={float(s.get('vol', 1.0))},afade=t=in:d=0.15,afade=t=out:st={max(0, d - 0.3):.2f}:d=0.3",
                 '-ar', str(SRM), '-ac', '2', wav])
            if not os.path.exists(wav) or os.path.getsize(wav) < 1000: print(f'  ! cena {i}: o vídeo não tem som'); continue
            x, _ = sf.read(wav, dtype='float32', always_2d=True); k = int(a0 * SRM); x = x[:len(track) - k]
            track[k:k + len(x)] += x; spans.append((a0, a0 + d))
        if not spans: return None
        m, msr = sf.read(self.w('music_bed.wav'), dtype='float32', always_2d=True)
        t = np.arange(len(m)) / msr; env = np.ones(len(m), np.float32); ramp = 0.6
        for a, b in spans:
            g = np.clip(np.maximum((a - t) / ramp, (t - b) / ramp), 0, 1); env = np.minimum(env, g)
        sf.write(self.w('music_bed.wav'), m * env[:, None], msr)
        sf.write(self.w('cites.wav'), track[:int(total * SRM)], SRM)
        print(f'  {len(spans)} trecho(s) com som original; música zerada embaixo'); return self.w('cites.wav')

    def celular(self):
        """A light copy of the final video for phones and messaging apps (540p, small file)."""
        src = f"{self.V}/saidas/{self.out}.mp4"; out = f"{self.V}/saidas/{self.out}-celular.mp4"
        if not os.path.exists(src): sys.exit('  ! renderize o vídeo antes de fazer a cópia para celular')
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', 'scale=-2:540', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30',
             '-c:a', 'aac', '-b:a', '64k', '-ac', '1', '-movflags', '+faststart', out])
        print(f'  cópia para celular: {out} ({os.path.getsize(out) / 1e6:.1f} MB)')

    def srt(self):
        P = json.load(open(self.w('plan.json')))
        def ts(t):
            ms = int(round(t * 1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
        out = []; k = 0
        for s in P:
            for a, b, t in s['subs']:
                k += 1; out.append(f"{k}\n{ts(s['start']+a)} --> {ts(s['start']+b)}\n{t}\n")
        open(limpo(f"{self.V}/saidas/{self.out}-legendas.srt"), 'w', encoding='utf-8').write("\n".join(out)); print('  legendas:', k)

    def thumb(self):
        """The official cover (video.json "thumb") and the other options for the A/B test ("thumbs": same fields plus "nome")."""
        for T in [self.cfg.get('thumb') or {}, *(self.cfg.get('thumbs') or [])]: self.capa(dict(T))

    def capa(self, T):
        import cv2
        if not T.get('photo'): print('  sem foto de thumbnail em video.json'); return
        src = self.bgpath(T['photo'])
        if not src: print(f"  ! foto da thumbnail \"{T['photo']}\" não encontrada"); return
        out = f"{self.V}/saidas/{self.slug}-{'capa-' + T['nome'] if T.get('nome') else 'thumbnail'}.jpg"; lt = CO.letra(self.cfg); k = H(T, self.cores(), fhash(src), fhash(f'{HERE}/templates/thumb.html'), *([lt] if lt else []))
        if self.hashes.get(os.path.basename(out)) == k and os.path.exists(out): return
        im = still(src, float(T.get('t', 1.0))); h, w = im.shape[:2]
        cx = float(T.get('face_x', 0.5)); cw = int(min(w, h * 0.62 * 0.95)); x0 = int(max(0, min(w - cw, cx * w - cw / 2)))
        rec = im if T.get('cheia') else im[0:int(h * 0.95), x0:x0 + cw]   # cheia: the photo fills the whole cover, text over it
        cv2.imwrite(self.w('thumb_face.png'), treat(rec, self.cores(), clahe=2.0, modo=self.fotos.get(T['photo'], {}).get('modo')))
        T['photo'] = 'thumb_face.png'; T['cores'] = self.cores(); shutil.copy(f'{HERE}/templates/thumb.html', self.w('thumb.html'))
        if lt: shutil.copyfile(f'{HERE}/fontes/{lt}.ttf', self.w('letra.ttf'))
        js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720}});"
              "await p.goto(require('url').pathToFileURL(require('path').join(process.cwd(),'thumb.html')).href);await p.evaluate(T=>window.setT(T)," + json.dumps(T, ensure_ascii=False) + ");"
              + ("await p.addStyleTag({content:'@font-face{font-family:Letra;src:url(letra.ttf)}.big,.band{font-family:Letra!important}'});await p.evaluate(()=>document.fonts.load('40px Letra'));" if lt else "") +
              "await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);await p.evaluate(()=>window.cabe());await p.locator('#t').screenshot({path:'thumb.png'});await b.close()})();")
        open(self.w('thumbshot.js'), 'w').write(js); run(['node', 'thumbshot.js'], cwd=self.WD)
        im = cv2.imread(self.w('thumb.png')); cv2.imwrite(limpo(out), im, [cv2.IMWRITE_JPEG_QUALITY, 92])
        self.hashes[os.path.basename(out)] = k; self.save_hashes(); print('  capa pronta:', os.path.basename(out))

    # ---------- quick preview of one scene ----------
    def cena(self, i):
        """A light preview of one scene (540p, with its narration, no transitions, subtitles or music), in seconds.
        Never spends credits: uses the real narration if it is already in the cache, else the free draft voice,
        else silence with the estimated length."""
        if not 0 <= i < len(self.S): sys.exit(f'  ! cena {i + 1} não existe')
        s = self.S[i]; os.makedirs(self.w('aud'), exist_ok=True); wav = self.w('aud', f'{i:02d}.wav'); fonte = 'sem narração'
        S2 = [dict(x, n='', dur=1) if j != i else dict(x) for j, x in enumerate(self.S)]   # only this scene needs real timing
        if s.get('n'):
            vt = self.cfg.get('voz_teste', VOZ_TESTE); draft = f"{self.V}/audio-teste/{chave_teste(s['n'], vt)}.mp3"
            mp3 = achar_narracao(chave_narracao(s['n'], self.cfg), [self.V, self.B])
            if mp3: fonte = 'voz final'
            else:
                mp3 = draft; fonte = 'voz de teste'
                if not os.path.exists(draft):
                    try: voz_gratis(s['n'], vt, draft)
                    except Exception as e:
                        print(f'  ! sem voz de teste ({type(e).__name__}); prévia muda com a duração estimada'); mp3 = None; fonte = 'sem voz'
            if mp3: run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), wav])
            else: S2[i] = dict(s, n='', dur=round(len(s['n']) / 15 + 0.5, 1))
        plan, narr = build_plan(S2, self.w('aud'), SR)
        self.prepare(); json.dump(plan, open(self.w('plan.json'), 'w'), ensure_ascii=False)
        os.makedirs(self.w('clips'), exist_ok=True)
        ENV['POPDOCS_PREVIA'] = '1'
        run(['node', 'shots.js', str(i)], cwd=self.WD); run([sys.executable, 'clips.py', str(i)], cwd=self.WD)
        a = int(plan[i]['start'] * SR); sf.write(self.w('cena.wav'), narr[a:a + int(plan[i]['dur'] * SR)], SR)
        os.makedirs(f'{self.V}/previas', exist_ok=True); out = f'{self.V}/previas/cena-{i:02d}.mp4'
        run(['ffmpeg', '-loglevel', 'error', '-y', '-i', self.w('clips', f'{i:02d}.mp4'), '-i', self.w('cena.wav'), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '96k', '-shortest', '-movflags', '+faststart', out])
        print(f"  prévia da cena {i + 1}: {out} ({plan[i]['dur']:.1f}s, {fonte})")

    # ---------- 9. small previews for the Studio ----------
    def previas(self):
        import cv2
        os.makedirs(f'{self.V}/previas', exist_ok=True)
        for i in range(len(self.S) if not self.teste or not os.path.exists(f'{self.V}/saidas/{self.slug}.mp4') else 0):   # a draft never replaces the previews of the final video
            p = self.w('edges', f'{i:02d}_last.png')
            if os.path.exists(p):
                cv2.imwrite(f'{self.V}/previas/cena-{i:02d}.jpg', cv2.resize(cv2.imread(p), (480, 270), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
        for f in (os.listdir(f'{self.V}/img') if os.path.isdir(f'{self.V}/img') else []):   # a Short has no photos of its own
            key, ext = os.path.splitext(f)
            if ext.lower() not in IMG_EXT + VID_EXT: continue
            out = f'{self.V}/previas/foto-{key}.jpg'
            if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(f'{self.V}/img/{f}'): continue
            im = still(f'{self.V}/img/{f}')
            if im is None: continue
            h, w = im.shape[:2]
            cv2.imwrite(out, cv2.resize(im, (480, int(480 * h / w)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 80])
        print('  prévias atualizadas')

def limpar(V):
    """Deletes the heavy intermediate files of a finished video (long, Shorts, covers and tests) from the work dir.
    Only folders the engine made (they hold hashes.json, lista.json or meta.json), and only when saidas/<slug>.mp4 exists.
    Never touches videos/<slug>: the final files, narration and photos stay, and a new render rebuilds the rest without credits."""
    slug = os.path.basename(os.path.abspath(V)); W = work_dir(slug); raiz = os.path.dirname(W)
    if not os.path.exists(f'{V}/saidas/{slug}.mp4'): sys.exit(f'  ! {slug} ainda não tem o vídeo final em saidas; nada foi apagado')
    outros = [d for d in os.listdir(os.path.dirname(os.path.abspath(V))) if d.startswith(slug + '-')]   # another video whose slug starts the same way
    total = 0
    for d in sorted(os.listdir(raiz) if os.path.isdir(raiz) else []):
        p = os.path.join(raiz, d)
        if not (d == slug or d.startswith(slug + '-')) or any(d == o or d.startswith(o + '-') for o in outros) or not os.path.isdir(p) or os.path.islink(p): continue
        if not any(os.path.exists(os.path.join(p, f)) for f in ('hashes.json', 'lista.json', 'meta.json')): print('  mantida (não é do motor):', d); continue
        n = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(p) for f in fs); shutil.rmtree(p); total += n; print(f'  apagada: {d} ({n / 1e6:.0f} MB)')
    print(f'  {total / 1e9:.1f} GB liberados em {raiz}')

if __name__ == '__main__':
    if not sys.flags.utf8_mode:  # Windows opens files as cp1252 by default; the project files are UTF-8
        sys.exit(subprocess.call([sys.executable, '-X', 'utf8'] + sys.argv))
    args = [a for a in sys.argv[2:] if a not in ('--teste', '--antigo')]; teste = '--teste' in sys.argv
    # since 26/12/2026 the official renderer is produz.py (long video) + semana.py (Shorts); this one still draws the older dossiers, which have no roteiro.py
    if '--antigo' not in sys.argv and os.path.exists(f'{sys.argv[1]}/roteiro.py') and (not args or args[0] in ('tudo', 'shorts', 'capas', 'cena') or {'shots', 'clips', 'trans', 'mix'} & set(args)):
        sys.exit(f'  ! o motor antigo foi aposentado. Vídeo longo: python motor/produz.py {sys.argv[1]} (e depois com --final). Shorts: python motor/semana.py {sys.argv[1]} --final.\n    Para usar o antigo mesmo assim, acrescente --antigo.')
    if args[:1] == ['novo']:   # python motor.py videos/<slug> novo "Nome" "TÍTULO"  (new dossier folder, see dossie.py)
        import dossie; dossie.novo(sys.argv[1], *args[1:3]); sys.exit(0)
    if args[:1] == ['roteiro']:   # python motor.py videos/<slug> roteiro  (roteiro.py -> scenes, Shorts, fact-check; no credits)
        import dossie; dossie.roteiro(sys.argv[1]); sys.exit(0)
    if args[:1] == ['entrega']:   # python motor.py videos/<slug> entrega  (YouTube texts, publishing folder, review page; see entrega.py)
        import entrega; entrega.entrega(sys.argv[1]); sys.exit(0)
    if args[:1] == ['limpar']:   # python motor.py videos/<slug> limpar  (after publishing: frees the work dir, keeps the final files)
        limpar(sys.argv[1]); sys.exit(0)
    if args[:1] == ['tudo']:   # python motor.py videos/<slug> tudo  (checks, long video, Shorts with covers, delivery: one command once the voice exists)
        import verificar, shorts, entrega
        if not verificar.verificar(sys.argv[1]): sys.exit('  ! resolva o que está marcado com ! antes de renderizar')
        run([sys.executable, *sys.argv[:2], '--antigo']); shorts.fazer(sys.argv[1]); entrega.entrega(sys.argv[1]); sys.exit(0)
    if args[:1] == ['shorts']:   # python motor.py videos/<slug> shorts [nome ...] [--teste]  (see shorts.py)
        import shorts; shorts.fazer(sys.argv[1], args[1:], teste); sys.exit(0)
    if args[:1] == ['capas']:   # python motor.py videos/<slug> capas [nome ...]  (vertical covers of the Shorts, see capas.py)
        import capas; capas.fazer(sys.argv[1], args[1:]); sys.exit(0)
    if args[:1] == ['verificar']:   # python motor.py videos/<slug> verificar  (no render, no credits; see verificar.py)
        import verificar; sys.exit(0 if verificar.verificar(sys.argv[1]) else 1)
    if args[:1] == ['cena']:   # python motor.py videos/<slug> cena 12  (scene number as shown in the Studio)
        print('== passos: cena\n== cena', flush=True); Video(sys.argv[1], sufixo='-cena').cena(int(args[1]) - 1); sys.exit(0)
    v = Video(sys.argv[1], teste=teste)
    steps = args or (['tts', 'plan', 'shots', 'clips', 'trans', 'mix', 'previas'] if teste else STEPS)
    print(f'== passos: {" ".join(steps)}', flush=True)
    for st in steps:
        print(f'== {st}', flush=True); getattr(v, st)()
