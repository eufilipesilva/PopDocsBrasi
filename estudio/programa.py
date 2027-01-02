"""O Estúdio como programa: janela própria, ícone na barra de tarefas e nenhuma tela preta.

abrir:     o atalho "Estúdio PopDocs", na Área de Trabalho e no Menu Iniciar
instalar:  python estudio/programa.py instala      cria os dois atalhos (rode uma vez em cada computador)

Por trás, liga o servidor.py escondido e mostra a página dele numa janela do Windows (pywebview, que usa o motor do Edge que já vem no Windows).
Fechar a janela desliga tudo. Se houver um vídeo sendo montado, ele pergunta antes; a montagem continua de onde parou na próxima vez.
Só abre um de cada vez: o segundo clique no ícone traz para a frente a janela que já existe. O que o servidor escreve fica em registros/servidor.txt.
"""
import ctypes, json, os, subprocess, sys, time, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); ICONE = f"{AQUI}/icone.ico"; NOME = "Estúdio PopDocs"; ID = "PopDocsBrasil.Estudio"; PORTA = int(os.environ.get("POPDOCS_PORTA", 8780)); URL = f"http://localhost:{PORTA}/"
SEM_JANELA = 0x08000000; U = ctypes.windll.user32; PY = os.path.join(os.path.dirname(sys.executable), "python.exe")
sys.path[:0] = [AQUI, os.path.join(RAIZ, "motor")]


def pede(c, d=None, t=3):
    """uma pergunta ao servidor; None se ele não estiver ligado"""
    try: return json.load(urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{PORTA}/api/{c}", None if d is None else json.dumps(d).encode(), {"X-Estudio": "1", "Content-Type": "application/json"}), timeout=t))
    except urllib.error.HTTPError as e: return {"http": e.code}
    except (OSError, ValueError): return None
def pergunta(t, sim_nao=False): return U.MessageBoxW(0, t, NOME, (0x4 | 0x20 if sim_nao else 0x40) | 0x10000 | 0x40000) == 6


def versao():
    """muda quando algum programa do Estúdio muda: um servidor antigo esquecido ligado é trocado"""
    return max(int(os.path.getmtime(os.path.join(AQUI, f))) for f in os.listdir(AQUI) if f.endswith(".py"))


def liga():
    """o servidor escondido. Devolve o processo, ou None se já havia um ligado e serve"""
    v = pede("versao")
    if v is not None:
        if "http" in v: pergunta("O Estúdio antigo ainda está aberto na janela preta.\n\nFeche a janela preta e abra o programa de novo."); sys.exit()
        if v["v"] == versao() or v["ocupado"]: return None
        pede("sair", {}); [time.sleep(.2) for _ in range(40) if pede("versao", t=1) is not None]
    from comum import work_dir
    d = os.path.join(os.path.dirname(work_dir("x")), "estudio", "registros"); os.makedirs(d, exist_ok=True)
    p = subprocess.Popen([PY, "-X", "utf8", f"{AQUI}/servidor.py", "--sem-navegador", "--porta", str(PORTA)], cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=open(f"{d}/servidor.txt", "w", encoding="utf-8"), stderr=subprocess.STDOUT, creationflags=SEM_JANELA)
    for _ in range(150):
        if pede("versao", t=1): return p
        if p.poll() is not None: break
        time.sleep(.1)
    pergunta(f"O Estúdio não ligou. O motivo está em:\n{d}\\servidor.txt"); sys.exit()


def abre():
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(ID)      # o Windows junta a janela ao atalho: dá para fixar na barra
    ctypes.windll.kernel32.CreateMutexW(None, False, f"{ID}.{PORTA}")
    if ctypes.windll.kernel32.GetLastError() == 183:
        if h := U.FindWindowW(None, NOME): U.ShowWindow(h, 9) if U.IsIconic(h) else None; U.SetForegroundWindow(h)
        return
    import webview
    from comum import work_dir
    ESPERA = '<body style="margin:0;height:100vh;display:grid;place-items:center;background:#15110C;color:#F1E6D0;font:600 17px Segoe UI"><div style="text-align:center"><div style="font:700 54px Oswald,Impact,sans-serif;border:5px solid #F1E6D0;padding:4px 16px;display:inline-block">PD</div><p style="color:#A99B82;font-weight:400">abrindo o Estúdio</p></div>'
    J = webview.create_window(NOME, html=ESPERA, width=1500, height=900, min_size=(1100, 680), maximized="--pequena" not in sys.argv, background_color="#15110C", text_select=True); est = {}
    def comeca():
        try: est["p"] = liga()
        except SystemExit: est["fim"] = 1; J.destroy(); return
        J.load_url(URL)
    def fecha():
        if est.get("fim"): return True
        f = pede("fila") or {}
        if any(j["estado"] == "rodando" for j in f.get("fila", [])) and not pergunta("Um vídeo está sendo montado.\n\nFechar mesmo assim? A montagem para agora e continua de onde parou quando você abrir o Estúdio de novo.", True): return False
        return True
    J.events.closing += fecha; webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True; webview.settings["ALLOW_DOWNLOADS"] = True
    webview.start(comeca, icon=ICONE, private_mode=False, storage_path=os.path.join(os.path.dirname(work_dir("x")), "estudio", "janela"))
    pede("sair", {}); p = est.get("p")
    if p:
        try: p.wait(8)
        except subprocess.TimeoutExpired: subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, creationflags=SEM_JANELA)


def instala():
    """os atalhos, com o ícone e a identidade do programa"""
    import pythoncom, winreg
    from win32com.propsys import propsys, pscon
    from win32com.shell import shell, shellcon
    pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    for onde in (shellcon.CSIDL_DESKTOPDIRECTORY, shellcon.CSIDL_PROGRAMS):
        f = os.path.join(shell.SHGetFolderPath(0, onde, None, 0), NOME + ".lnk"); l = pythoncom.CoCreateInstance(shell.CLSID_ShellLink, None, pythoncom.CLSCTX_INPROC_SERVER, shell.IID_IShellLink)
        l.SetPath(pyw); l.SetArguments(f'-X utf8 "{AQUI}\\programa.py"'); l.SetWorkingDirectory(RAIZ); l.SetIconLocation(os.path.abspath(ICONE), 0); l.SetDescription("Montar, revisar e publicar os dossiês do PopDocsBrasil")
        s = l.QueryInterface(propsys.IID_IPropertyStore); s.SetValue(pscon.PKEY_AppUserModel_ID, propsys.PROPVARIANTType(ID, pythoncom.VT_LPWSTR)); s.Commit(); l.QueryInterface(pythoncom.IID_IPersistFile).Save(f, 0); print("atalho:", f)


def icone():
    """o selo PD em vários tamanhos"""
    from PIL import Image, ImageDraw, ImageFont
    n = 1024; im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, n - 20, n - 20), 190, fill=(21, 17, 12, 255)); d.polygon([(20, 800), (n - 20, 735), (n - 20, n - 210), (n - 20, n - 20), (20, n - 20)], fill=(210, 168, 90, 255))
    m = Image.new("L", (n, n), 0); ImageDraw.Draw(m).rounded_rectangle((20, 20, n - 20, n - 20), 190, fill=255); im.putalpha(m); d = ImageDraw.Draw(im); f = ImageFont.truetype(f"{RAIZ}/motor/fontes/Oswald.ttf", 560); f.set_variation_by_axes([700]); b = d.textbbox((0, 0), "PD", font=f); d.text((n / 2 - (b[0] + b[2]) / 2, 410 - (b[1] + b[3]) / 2), "PD", font=f, fill=(241, 230, 208, 255))
    im.save(ICONE, sizes=[(s, s) for s in (16, 20, 24, 32, 40, 48, 64, 128, 256)]); return im


if __name__ == "__main__": {"instala": instala, "icone": icone}.get(sys.argv[1] if len(sys.argv) > 1 else "", abre)()
