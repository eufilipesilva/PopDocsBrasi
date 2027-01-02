"""A aba Desenvolvedor do Estúdio: o guia, o manual de cada programa, a saúde do sistema e o histórico de mudanças.

O manual de cada programa é lido na hora, do texto que está no começo do próprio arquivo: mudou o programa, mudou o manual. O guia está em estudio/guia/*.md.
"""
import ast, glob, importlib.metadata, importlib.util, json, os, re, shutil, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); SJ = getattr(subprocess, "CREATE_NO_WINDOW", 0)
GRUPOS = [("Os que você usa", "produz semana publicar programa servidor"), ("Roteiro e checagem", "dossie verificar fontes confronto entrega"), ("Voz", "regrava voz_semana teste_voz comum"), ("Imagens", "acervo olhar baixar_imagens"), ("Vídeo longo", "diretor filme mesa tipografia cores trilhas tempos quadros"), ("Shorts e infográficos", "graficos palco gente pergunta dinamico"), ("O Estúdio", "dados cenas editor arte ia dev"), ("Redes", "redes"), ("Motor antigo, usado nos dossiês de antes", "motor clips trans deftrans align shorts capas studio")]
PACOTES = {"cv2": "opencv-python-headless", "PIL": "pillow", "faster_whisper": "faster-whisper", "soundfile": "soundfile", "edge_tts": "edge-tts", "yaml": "pyyaml", "winrt": "winrt", "webview": "pywebview", "win32com": "pywin32"}


def roda(*a, t=15):
    try: r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=t, cwd=RAIZ, creationflags=SJ); return (r.stdout or r.stderr).strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired): return ""


def arquivos(): return {os.path.basename(f)[:-3]: f for d in ("motor", "estudio") for f in sorted(glob.glob(f"{RAIZ}/{d}/*.py"))}
_M = {}
def le(n):
    f = arquivos()[n]; k = os.path.getmtime(f)
    if _M.get(n, (0,))[0] != k:
        t = open(f, encoding="utf-8").read(); A = ast.parse(t); casa = set(arquivos()); usa, fora = [], []
        for x in ast.walk(A):
            for m in ([a.name for a in x.names] if isinstance(x, ast.Import) else [x.module] if isinstance(x, ast.ImportFrom) and x.module else []):
                m = m.split(".")[0]; (usa if m in casa else fora).append(m)
        std = sys.stdlib_module_names; F = [{"n": x.name, "doc": (ast.get_docstring(x) or "").split("\n")[0], "l": x.lineno, "c": isinstance(x, ast.ClassDef)} for x in A.body if isinstance(x, (ast.FunctionDef, ast.ClassDef))]
        _M[n] = (k, {"nome": n + ".py", "k": n, "pasta": os.path.basename(os.path.dirname(f)), "manual": ast.get_docstring(A) or "", "linhas": t.count("\n") + 1, "usa": sorted(set(usa) - {n}), "pacotes": sorted({PACOTES.get(m, m) for m in fora if m not in std and m not in casa}), "partes": F, "externos": [p for p in ("ffmpeg", "ffprobe", "nvidia-smi", "git", "node") if re.search(rf"[\"']{p}[\"' ]", t)]})
    return _M[n][1]


def indice():
    G = [{"k": os.path.basename(f)[:-3], "t": re.search(r"^# (.+)$", open(f, encoding="utf-8").read(), re.M)[1]} for f in sorted(glob.glob(f"{AQUI}/guia/*.md"))]; tem = arquivos(); usados = set(); P = []
    for g, L in GRUPOS: L = [x for x in L.split() if x in tem]; usados |= set(L); P.append({"g": g, "p": [{"k": x, "r": le(x)["manual"].split("\n")[0]} for x in L]})
    if r := sorted(set(tem) - usados): P.append({"g": "Outros", "p": [{"k": x, "r": le(x)["manual"].split("\n")[0]} for x in r]})
    return {"guia": G, "programas": P}


def guia(k):
    if not re.fullmatch(r"[\w-]+", k) or not os.path.exists(f"{AQUI}/guia/{k}.md"): raise ValueError("página desconhecida")
    t = open(f"{AQUI}/guia/{k}.md", encoding="utf-8").read()
    if "{{historico}}" in t: t = t.replace("{{historico}}", "\n".join("| " + " | ".join(x.replace("|", "/").split("\t")) + " |" for x in roda("git", "log", "-40", "--date=format:%d/%m/%Y", "--format=%ad%x09%s%x09%h").split("\n") if x))
    if "{{dossies}}" in t: import dados; t = t.replace("{{dossies}}", "\n".join(f"| {x['nome']} | `videos/{s}` | {x['data'] or '-'} | {x['situacao'] or '-'} |" for s, x in sorted(dados.programacao().items(), key=lambda y: y[1]["data"] or "9")))
    return t


def programa(k):
    if k not in arquivos(): raise ValueError("programa desconhecido")
    x = dict(le(k)); x["usado_por"] = [n for n in arquivos() if k in le(n)["usa"]]; f = os.path.relpath(arquivos()[k], RAIZ).replace("\\", "/"); x["arquivo"] = f; m = roda("git", "log", "-5", "--date=format:%d/%m/%Y", "--format=%ad%x09%s", "--", f); x["mudancas"] = [y.split("\t", 1) for y in m.split("\n") if "\t" in y]; return x


def busca(q):
    """procura uma palavra no guia e nos manuais"""
    q = q.strip().lower(); R = []
    if len(q) < 2: return []
    for f in sorted(glob.glob(f"{AQUI}/guia/*.md")):
        t = open(f, encoding="utf-8").read()
        for l in t.split("\n"):
            if q in l.lower(): R.append({"tipo": "guia", "k": os.path.basename(f)[:-3], "t": re.search(r"^# (.+)$", t, re.M)[1], "l": l.strip("#|- ")[:160]}); break
    for n in arquivos():
        x = le(n); L = [l.strip() for l in x["manual"].split("\n") if q in l.lower()] + [f"{p['n']}: {p['doc']}" for p in x["partes"] if q in (p["n"] + p["doc"]).lower()]
        if L or q in n: R.append({"tipo": "programa", "k": n, "t": n + ".py", "l": (L or [x["manual"].split("\n")[0]])[0][:160]})
    return R[:40]


def saude():
    """o que o motor precisa para funcionar, conferido agora: [nome, situação (ok, atencao, falta), detalhe, como resolver]"""
    from comum import work_dir
    R = []; ad = lambda n, ok, d="", como="", grave=True: R.append({"n": n, "e": "ok" if ok else "falta" if grave else "atencao", "d": d, "como": "" if ok else como})
    ad("Python", sys.version_info >= (3, 11), sys.version.split()[0], "instale o Python 3.11 ou mais novo"); v = roda("ffmpeg", "-version"); ad("ffmpeg", bool(v), v.split(" ")[2][:24] if v else "", "winget install Gyan.FFmpeg, e abra o Estúdio de novo"); ad("Gravação pela placa de vídeo", "h264_nvenc" in roda("ffmpeg", "-hide_banner", "-encoders"), "NVENC", "atualize o driver da NVIDIA e o ffmpeg")
    g = roda("nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"); ad("Placa de vídeo", bool(g), g.replace("NVIDIA GeForce ", ""), "precisa de placa NVIDIA com o driver instalado")
    for m, p, serve in (("torch", "torch", "desenho na placa de vídeo"), ("cv2", "opencv-python-headless", "imagens"), ("numpy", "numpy", "contas"), ("PIL", "pillow", "letras"), ("faster_whisper", "faster-whisper", "tempo das palavras"), ("openpyxl", "openpyxl", "planilha de checagem"), ("psutil", "psutil", "fila e modo jogo")):
        tem = importlib.util.find_spec(m) is not None; ver = ""
        for q in (p, p.replace("-headless", "")):
            try: ver = importlib.metadata.version(q); break
            except importlib.metadata.PackageNotFoundError: pass
        ad(f"Pacote {p}", tem, f"{ver} · {serve}", f"pip install {p}")
    f = [x for x in ("Oswald", "Desenhos") if not glob.glob(f"{RAIZ}/motor/fontes/{x}*.ttf")]; ad("Letras e desenhos", not f, f"{len(glob.glob(RAIZ + '/motor/fontes/*.ttf'))} fontes", "faltam em motor/fontes: git checkout motor/fontes")
    wd = os.path.dirname(work_dir("x"))
    for d, minimo in (("C:", 15), (os.path.splitdrive(wd)[0].upper() or "C:", 40)):
        l = shutil.disk_usage(d + "\\").free / 1e9; ad(f"Disco {d}", l > minimo, f"{l:.0f} GB livres", "libere espaço: os vídeos prontos dos dossiês que já foram ao ar podem ir para outro disco", False)
    ad("Pasta de trabalho", os.path.isdir(wd), wd, "escreva o caminho em ~/.popdocs/pasta-de-trabalho.txt"); n = roda("git", "status", "--porcelain"); atras = roda("git", "rev-list", "--count", "@{u}..HEAD"); mudou = [x for x in n.split("\n") if x and not x.startswith("??")]
    ad("Cópia no GitHub", atras == "0" and not mudou, "em dia" if atras == "0" and not mudou else f"{len(mudou)} arquivos mudados sem guardar, {atras or '?'} versões sem enviar", "git add, git commit e git push na pasta do projeto", False); return {"itens": R, "em": time.strftime("%H:%M")}
