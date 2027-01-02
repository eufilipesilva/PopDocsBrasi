"""As músicas livres do canal: baixa as da lista (motor/trilhas.json) para <pasta de trabalho>/estudio/trilhas.

uso:  python motor/trilhas.py            baixa as que faltam (uma por vez: o Commons pede pausa)

Só entra domínio público, CC0 e CC BY. CC BY-SA não: ela obrigaria o vídeo inteiro a ter a mesma licença.
Todas saem com o mesmo volume das que o canal já usava, para a troca de uma por outra não mudar a altura da música debaixo da voz.
"""
import json, os, re, subprocess, sys, unicodedata
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from comum import work_dir
ALVO = -28.0; SJ = getattr(subprocess, "CREATE_NO_WINDOW", 0)      # LUFS: entre a Gnossienne (-31,8) e a Gymnopédie (-26,2) que o canal usa


def chave(t): return re.sub(r"[^a-z0-9]+", "_", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()).strip("_")[:32].strip("_") or "musica"


def prepara(entra, sai):
    """mp3 com o volume do canal, sem silêncio no começo. Devolve a duração"""
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", entra, "-vn", "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=SJ)
    try: m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    except ValueError: raise ValueError("este arquivo não abriu como música: use MP3, WAV, OGG, FLAC ou M4A")
    g = min(ALVO - float(m["input_i"]), -1.5 - float(m["input_tp"]))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", entra, "-vn", "-map_metadata", "-1", "-af", f"silenceremove=start_periods=1:start_threshold=-60dB,volume={g:.2f}dB", "-ar", "48000", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "160k", sai], check=True, creationflags=SJ)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", sai], capture_output=True, text=True, creationflags=SJ).stdout)
    if d < 20: raise ValueError("a música é curta demais: precisa de pelo menos 20 segundos")
    return round(d)


def baixa():
    import acervo
    d = os.path.join(os.path.dirname(work_dir("x")), "estudio", "trilhas"); os.makedirs(d, exist_ok=True); f = f"{AQUI}/trilhas.json"; L = json.load(open(f, encoding="utf-8"))
    for x in L:
        o = f"{d}/{x['id']}.mp3"
        if os.path.exists(o): continue
        try: t = f"{d}/{x['id']}.entrada"; open(t, "wb").write(acervo.pede(x["url"])); x["dur"] = prepara(t, o); print(f"  {x['nome']}: {x['dur']} s", flush=True)
        except Exception as e: print(f"  ! {x['nome']}: {e}", flush=True)
    json.dump(L, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    baixa()
