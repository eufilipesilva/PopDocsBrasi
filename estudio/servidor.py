"""Estúdio PopDocs: a página local (http://localhost:8780) onde se acompanha, revisa, monta e publica cada dossiê.

abrir:  o programa "Estúdio PopDocs" (programa.py) ou dois cliques em estudio/ABRIR_ESTUDIO.bat     (ou: python estudio/servidor.py [--porta 8780] [--sem-navegador])

Só atende este computador. Quem trabalha são os programas da pasta motor/; o Estúdio põe os trabalhos numa fila, um por vez, e mostra o andamento.
  dados.py      em que etapa está cada dossiê, roteiro, cenas, textos, programação
  cenas.py      desenha as miniaturas da Ilha de edição
  editor.py     mexe nas cenas à mão e desenha a prévia na hora (um programa à parte, aberto só enquanto alguém edita)
  dev.py        aba Desenvolvedor: programas, saúde do sistema, guia e histórico
  ia.py         aba IA: as fichas de trabalho e a ligação com qualquer IA
  estudio.html  a página inteira (sem biblioteca de fora)      editor.js     a parte dela que edita as cenas
A fila fica em <pasta de trabalho>/estudio/fila.json: fechar o Estúdio no meio não perde nada, ela continua quando ele abre de novo.
MODO JOGO: quando um programa da lista "jogos" do config.json abre, a montagem é parada e a placa de vídeo fica livre; quando ele fecha, ela continua do ponto em que estava.
"""
import argparse, datetime, glob, json, mimetypes, os, re, subprocess, sys, threading, time, traceback, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse
import psutil
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import arte as AR, dados as DD, dev as DEV, ia as IA
from comum import work_dir
PORTA = 8780; RAIZ = DD.RAIZ; MOTOR = DD.MOTOR; BASE = os.path.join(os.path.dirname(work_dir("x")), "estudio"); os.makedirs(BASE, exist_ok=True)
CONF, FILA_F, TEMPOS_F, LOGS = os.path.join(AQUI, "config.json"), f"{BASE}/fila.json", f"{BASE}/tempos.json", f"{BASE}/registros"; os.makedirs(LOGS, exist_ok=True)
TRAVA = threading.RLock(); SITE = threading.Lock(); SOM = threading.Lock(); ARTE = threading.Lock(); NOVO = threading.Condition(TRAVA); FILA, HIST = [], []; EST = {"seq": 0, "pausada": False, "jogo": "", "fora": ""}; MAQ = {}
TUTORIAL = f"{BASE}/tutorial.mp4"      # o vídeo que explica o Estúdio, mostrado em Comece aqui
SEM_JANELA = getattr(subprocess, "CREATE_NO_WINDOW", 0); VERSAO = max(int(os.path.getmtime(os.path.join(AQUI, f))) for f in os.listdir(AQUI) if f.endswith(".py"))


def conf(): return {"modo_jogo": True, "jogos": [], **(DD.J(CONF, {}) or {})}
def prog(p, *a): return [sys.executable, "-X", "utf8", "-u", os.path.join(RAIZ, p), *a]


# ------------------------------------------------------------------ a fila
ROTULO = {"preparar": "Preparar as cenas", "longo": "Vídeo longo", "shorts": "Shorts", "pasta": "Pasta PUBLICAR", "ilha": "Miniaturas da Ilha", "fontes": "Conferir as fontes", "gerar": "Gerar as falas e conferir", "ia": "IA"}
PADRAO = {"preparar": 120, "longo": 330, "shorts": 420, "pasta": 25, "ilha": 80, "fontes": 30, "gerar": 40, "ia": 90}      # segundos, até o Estúdio medir neste computador
PESADO = {"preparar", "longo", "shorts", "ilha"}


def comandos(j):
    V = f"videos/{j['slug']}"; t = j["tipo"]
    if t == "preparar": return [prog("motor/produz.py", V), prog("motor/semana.py", V)] if os.path.exists(f"{RAIZ}/{V}/semana.json") else [prog("motor/produz.py", V)]
    if t == "longo":                                              # música trocada na tela Arte: antes de montar, o som é refeito
        A = DD.arquivos(j["slug"]); nova = (DD.J(f"{A['cenas']}/editadas.json", {}) or {}).get("longo/musica", 0) > DD.quando(f"{RAIZ}/{V}/saidas/{j['slug']}-som.m4a"); return [*([prog("motor/produz.py", V)] if nova else []), prog("motor/produz.py", V, "--final")]
    if t == "shorts": return [prog("motor/semana.py", V, *j.get("nomes", []), "--final", *(["--tudo"] if j.get("tudo") else []))]
    if t == "pasta": P = DD.programacao()[j["slug"]]; return [prog("motor/publicar.py", V, P["pasta"], *([P["link"]] if P["link"] else []))]
    if t == "ilha": return [prog("estudio/cenas.py", V)]
    if t == "fontes": return [prog("motor/fontes.py", V)]
    if t == "gerar": return [prog("motor/motor.py", V, "roteiro"), prog("motor/fontes.py", V)]
    if t == "ia": return [prog("estudio/ia.py", j["slug"], j["ficha"], j["papel"])]
    raise ValueError("trabalho desconhecido")


def salva_fila(): DD.grava(FILA_F, {"seq": EST["seq"], "pausada": EST["pausada"], "fila": [{k: j[k] for k in CAMPOS if k in j} for j in FILA if j["estado"] != "acabou"], "hist": [{k: j[k] for k in CAMPOS if k in j} for j in HIST[:30]]})
CAMPOS = ("id", "slug", "tipo", "nomes", "tudo", "ficha", "papel", "estado", "criado", "inicio", "fim", "erro", "recado", "dur")


def enfileira(slug, tipo, **k):
    DD.pasta(slug); L = {"semana": ["longo", "shorts", "pasta"], "longo": ["longo", "pasta"], "shorts": ["shorts", "pasta"], "direcao": ["preparar", "ilha"]}.get(tipo, [tipo]); saiu = []
    if tipo in ("semana", "longo", "shorts") and DD.voz_falta(slug)[0]: raise ValueError("falta gravar a voz deste dossiê")
    if tipo in ("longo", "semana") and not os.path.exists(f"{DD.pasta(slug)}/filme.json"): raise ValueError("as cenas ainda não foram preparadas")
    with NOVO:
        for t in L:
            if t not in ROTULO: raise ValueError("trabalho desconhecido")
            igual = next((j for j in FILA if j["slug"] == slug and j["tipo"] == t and j["estado"] != "rodando" and j.get("nomes", []) == k.get("nomes", []) and j.get("ficha") == k.get("ficha")), None)
            if igual: FILA.remove(igual); FILA.append(igual); saiu.append(igual); continue
            EST["seq"] += 1; j = {"id": EST["seq"], "slug": slug, "tipo": t, "estado": "espera", "criado": time.time(), **{a: b for a, b in k.items() if b and (a != "nomes" or t == "shorts") and (a != "tudo" or t == "shorts")}}; FILA.append(j); saiu.append(j)
        salva_fila(); NOVO.notify_all()
    return [publico(j) for j in saiu]


def mata(p):
    """encerra o programa que o Estúdio abriu e tudo o que ele abriu"""
    try: P = psutil.Process(p.pid); L = [*P.children(recursive=True), P]
    except psutil.Error: return
    for x in L:
        try: x.kill()
        except psutil.Error: pass
    psutil.wait_procs(L, timeout=8)


def cancela(i):
    with NOVO:
        j = next((x for x in FILA if x["id"] == i), None)
        if not j: return False
        if j["estado"] != "rodando": FILA.remove(j); salva_fila(); return True
        j["cancelar"] = True; p = j.get("proc")
    if p: mata(p)
    return True


def para_tudo():
    """solta a placa de vídeo já: o trabalho da vez volta para o começo da fila e aproveita o que ficou pronto"""
    with TRAVA: j = next((x for x in FILA if x["estado"] == "rodando"), None); p = j and j.get("proc")
    if j: j["volta"] = True
    if p: mata(p)


def parado(): return EST["pausada"] or bool(EST["jogo"]) or bool(EST["fora"])


def executa(j):
    j["log"] = f"{LOGS}/{j['id']}-{j['slug']}-{j['tipo']}.txt"; ok = False; j["inicio"] = time.time()
    try:
        with open(j["log"], "w", encoding="utf-8") as saida:
            for c in comandos(j):
                with TRAVA:
                    if j.get("cancelar") or j.get("volta"): break
                    j["proc"] = subprocess.Popen(c, cwd=RAIZ, stdin=subprocess.DEVNULL, stdout=saida, stderr=subprocess.STDOUT, creationflags=SEM_JANELA | getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0), env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                ok = j["proc"].wait() == 0
                if not ok: break
    except Exception as e: j["erro"] = str(e)
    with NOVO:
        j.pop("proc", None); j["fim"] = time.time()
        for f in glob.glob(f"{RAIZ}/videos/{j['slug']}/saidas/semana/*.parte.mp4") if not ok else []: os.remove(f)      # sobra de um Short parado no meio
        if j.pop("volta", False) and not j.get("cancelar") and not ok: j["estado"] = "espera"; j.pop("inicio", None); salva_fila(); return
        FILA.remove(j); j["estado"] = "cancelado" if j.pop("cancelar", False) and not ok else "pronto" if ok else "falhou"; j["dur"] = round(j["fim"] - j["inicio"]); j["recado"] = recado(j)
        if j["estado"] == "falhou": j["erro"] = j.get("erro") or motivo(j); [FILA.remove(x) for x in list(FILA) if x["slug"] == j["slug"] and x["tipo"] == "pasta" and j["tipo"] in ("longo", "shorts")]
        if ok and j["tipo"] in PADRAO and j["dur"] > 3: T = DD.J(TEMPOS_F, {}) or {}; T[j["tipo"]] = round(.6 * T.get(j["tipo"], j["dur"]) + .4 * j["dur"]); DD.grava(TEMPOS_F, T)
        HIST.insert(0, j); del HIST[30:]; salva_fila()


def texto_log(j):
    try: return open(j["log"], encoding="utf-8", errors="replace").read()
    except (OSError, KeyError): return ""
def motivo(j): L = [x.strip() for x in texto_log(j).split("\n") if x.strip() and "quadros" not in x]; R = [x for x in L if x.startswith("!!")]; return (R[0] if R else L[-1] if L else "parou sem explicar")[:400]
def recado(j):
    t = texto_log(j)
    if j["tipo"] == "longo": m = re.search(r"== arquivo pronto\s+(.+)", t); return m[1][:160] if m else ""
    if j["tipo"] == "shorts": m = re.search(r"(\d+) para gravar, (\d+) já prontos", t); return f"{m[1]} gravados" + (f", {m[2]} aproveitados" if m[2] != "0" else "") if m else ""
    if j["tipo"] in ("preparar", "fontes"): m = re.findall(r"\d+ defeitos? e \d+ avisos?|\d+ trechos? .+", t); return m[-1][:160] if m else ""
    return ""


def operario():
    while True:
        with NOVO:
            j = next((x for x in FILA if x["estado"] == "espera"), None)
            if not j or parado() and j["tipo"] in PESADO: NOVO.wait(2); continue
            j["estado"] = "rodando"; salva_fila()
        executa(j)


ETAPA_L = {"fontes": "conferindo as fontes", "conferência": "conferindo as cenas", "montagem": "desenhando", "arquivo pronto": "conferindo o arquivo pronto", "cópia leve": "fazendo a cópia leve", "textos do YouTube": "escrevendo os textos", "imagens": "baixando imagens", "som e tempos": "medindo a voz", "direção": "escolhendo as cenas", "conferência e prancha": "conferindo as cenas"}
def andamento(j):
    """(o que está fazendo, fração de 0 a 1)"""
    t = texto_log(j); T = {**PADRAO, **(DD.J(TEMPOS_F, {}) or {})}; livre = min(.95, (time.time() - j.get("inicio", time.time())) / max(5, T[j["tipo"]])); Q = {}
    for a, x, y in re.findall(r"^(\S+) (\d+)/(\d+) quadros", t, re.M): Q[a] = (int(x), int(y))
    if j["tipo"] == "longo":
        e = (re.findall(r"^== (.+)$", t, re.M) or [""])[-1]; m = re.search(r"(\d+) quadros para desenhar", t)
        if e == "montagem" and m: feitos = sum(y if re.search(rf"pronto: .*{a}", t) else x for a, (x, y) in Q.items()); return f"desenhando: {feitos * 100 // max(1, int(m[1]))}% dos quadros", .06 + .82 * min(1, feitos / max(1, int(m[1])))
        return ETAPA_L.get(e, "começando"), {"fontes": .01, "conferência": .03, "montagem": .06, "arquivo pronto": .90, "cópia leve": .95, "textos do YouTube": .99}.get(e, 0)
    if j["tipo"] == "shorts":
        m = re.search(r"(\d+) para gravar", t); n = int(m[1]) if m else 0
        if not n: return "conferindo os Shorts", min(.1, livre)
        prontos = len(re.findall(r"^   (\S+): \d+ s$", t, re.M)); meio = sum(x / y for a, (x, y) in Q.items() if not re.search(rf"^   {re.escape(a)}: \d+ s$", t, re.M)); return f"{min(n, prontos + 1)} de {n} Shorts", .1 + .88 * min(1, (prontos + meio) / n)
    e = (re.findall(r"^== (.+)$", t, re.M) or [""])[-1]; return ETAPA_L.get(e, "trabalhando"), livre


def publico(j):
    d = {k: j.get(k) for k in ("id", "slug", "tipo", "nomes", "ficha", "papel", "estado", "erro", "recado", "dur", "fim")}; P = DD.programacao().get(j["slug"], {}); d["nome"] = P.get("nome", j["slug"]); T = {**PADRAO, **(DD.J(TEMPOS_F, {}) or {})}; n = len(j.get("nomes") or [])
    d["rotulo"] = (f"Short {j['nomes'][0]}" if n == 1 else f"{n} Shorts") if n else IA.FICHAS_NOME.get(j.get("ficha"), "IA") if j["tipo"] == "ia" else ROTULO[j["tipo"]]; d["prev"] = round(T[j["tipo"]] * (n / 7 if n else 1))
    if j["estado"] == "rodando":
        d["passo"], d["fracao"] = andamento(j); g = time.time() - j.get("inicio", time.time()); d["seg"] = round(g); f = d["fracao"] or 0; d["falta"] = round(max(3, g * (1 - f) / f if f > .15 else d["prev"] - g))
    return d


def vigia():
    """a cada 3 segundos: medidores, jogo aberto e montagem rodando fora do Estúdio"""
    psutil.cpu_percent(); n = 0; meu = os.getpid()
    while True:
        try:
            g = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu", "--format=csv,noheader,nounits"], capture_output=True, text=True, creationflags=SEM_JANELA).stdout.strip().split("\n")[0].split(", "); m = psutil.virtual_memory()
            MAQ.update(cpu=round(psutil.cpu_percent()), mem=round(m.percent), gpu=int(g[0]) if g[0].isdigit() else 0, vram=round(int(g[1]) / int(g[2]) * 100) if len(g) > 2 else 0, temp=int(g[3]) if len(g) > 3 else 0, discos={d: round(psutil.disk_usage(d + "\\").free / 1e9) for d in dict.fromkeys(("C:", os.path.splitdrive(BASE)[0].upper() or "C:"))})
        except Exception: pass
        try:
            C = conf(); J = {x.lower() for x in C["jogos"]} if C["modo_jogo"] else set(); jogo = fora = ""; n += 1
            for p in psutil.process_iter(["name", "pid"]):
                nm = (p.info["name"] or "").lower()
                if nm in J: jogo = p.info["name"]
                if n % 2 and nm.startswith("python"):
                    try: c = " ".join(p.cmdline()).replace("\\", "/")
                    except psutil.Error: continue
                    if re.search(r"motor/(produz|filme|semana|mesa)\.py|estudio/cenas\.py", c) and meu not in [x.pid for x in p.parents()]: fora = "outra montagem está usando a placa de vídeo"
            abriu, EST["jogo"] = jogo and not EST["jogo"], jogo                      # marca antes de parar: senão a fila recomeça com o jogo aberto
            if abriu: para_tudo(); Edita.fecha()
            if Edita.p and time.time() - Edita.usado > 300 and Edita.trava.acquire(blocking=False):
                try: Edita.fecha()
                finally: Edita.trava.release()
            EST["fora"] = fora if n % 2 else EST["fora"]
        except Exception: traceback.print_exc()
        time.sleep(3)


def novo(nome, titulo):
    """cria a pasta de um dossiê, com o modelo do roteiro"""
    import unicodedata
    nome, titulo = nome.strip()[:60], titulo.strip()[:80]; s = re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", nome.lower()).encode("ascii", "ignore").decode())[:24]
    if len(s) < 3 or not titulo: raise ValueError("escreva o nome e o título")
    if os.path.exists(f"{RAIZ}/videos/{s}"): raise ValueError("já existe um dossiê com este nome")
    r = subprocess.run(prog("motor/motor.py", f"videos/{s}", "novo", nome, titulo), cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=SEM_JANELA)
    if r.returncode or not os.path.exists(f"{RAIZ}/videos/{s}/roteiro.py"): raise ValueError("não deu para criar: " + (r.stderr or r.stdout).strip().split("\n")[-1][:200])
    return s


# ------------------------------------------------------------------ o editor de cenas
class Edita:
    """o editor.py aberto: um só, do dossiê em que se está mexendo. Fecha depois de 5 minutos parado, ou na hora em que o jogo abre"""
    trava = threading.Lock(); p = None; slug = ""; usado = 0.
    @classmethod
    def fecha(c):
        p, c.p, c.slug = c.p, None, ""
        if p: mata(p)
    @classmethod
    def pede(c, s, b):
        ocupado = next((j for j in FILA if j["slug"] == s and j["estado"] == "rodando" and j["tipo"] in ("preparar", "longo", "shorts", "ilha", "gerar")), None); muda = b.get("op") in ("guarda", "corta", "junta", "restaura", "desfaz")
        if muda and ocupado: raise ValueError(f"este dossiê está sendo montado ({ROTULO[ocupado['tipo']].lower()}): espere terminar para guardar")
        if EST["jogo"]: raise ValueError("o jogo está aberto: a placa de vídeo está livre para ele")
        with c.trava:
            if c.p and (c.slug != s or c.p.poll() is not None): c.fecha()
            if not c.p:
                saida = open(f"{LOGS}/editor.txt", "w", encoding="utf-8"); c.p = subprocess.Popen(prog("estudio/editor.py", f"videos/{s}"), cwd=RAIZ, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=saida, text=True, encoding="utf-8", creationflags=SEM_JANELA, env={**os.environ, "PYTHONIOENCODING": "utf-8"}); c.slug = s
            p = c.p; c.usado = time.time()
            try: p.stdin.write(json.dumps(b, ensure_ascii=False) + "\n"); p.stdin.flush(); l = p.stdout.readline()
            except OSError: l = ""
            c.usado = time.time()
        if not l:
            if EST["jogo"]: raise ValueError("o jogo abriu: a edição parou para soltar a placa de vídeo. O que não foi guardado continua na tela")
            c.fecha(); raise ValueError("o editor fechou: tente de novo (o motivo fica em registros/editor.txt)")
        r = json.loads(l)
        if "erro" in r: raise ValueError(r["erro"])
        return r["ok"]


# ------------------------------------------------------------------ imagens pequenas
def pequena(f, larg):
    """uma cópia pequena da imagem, guardada na pasta de trabalho"""
    import hashlib
    from PIL import Image
    k = hashlib.sha1(f"{os.path.abspath(f)}|{os.path.getmtime(f)}|{larg}".encode()).hexdigest()[:16]; o = f"{BASE}/pequenas/{k}.jpg"
    if not os.path.exists(o): os.makedirs(os.path.dirname(o), exist_ok=True); im = Image.open(f).convert("RGB"); im.thumbnail((larg, larg * 2)); im.save(o + f".{threading.get_ident()}", "JPEG", quality=84); os.replace(o + f".{threading.get_ident()}", o)
    return o


def achado(s, qual):
    """o arquivo de vídeo pedido: longo ou o nome de um Short"""
    A = DD.arquivos(s)
    if qual == "longo": return A["leve"] if os.path.exists(A["leve"]) else A["longo"]
    if not DD.RE_NOME.fullmatch(qual): raise ValueError("vídeo desconhecido")
    return f"{A['semana']}/{s}-{qual}.mp4"


# ------------------------------------------------------------------ o servidor
class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass

    def envia(self, d, cod=200, tipo="application/json; charset=utf-8", guarda=False):
        c = d if isinstance(d, bytes) else json.dumps(d, ensure_ascii=False).encode(); self.send_response(cod); self.send_header("Content-Type", tipo); self.send_header("Content-Length", str(len(c))); self.send_header("Cache-Control", "max-age=31536000" if guarda else "no-store"); self.end_headers(); self.wfile.write(c)

    def arquivo(self, f):
        if not f or not os.path.isfile(f): return self.envia({"erro": "arquivo não encontrado"}, 404)
        n = os.path.getsize(f); a, b, cod = 0, n - 1, 200; m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
        if m and (m[1] or m[2]):
            a, b = (int(m[1]), min(int(m[2]) if m[2] else n - 1, n - 1)) if m[1] else (max(0, n - int(m[2])), n - 1); cod = 206
            if a > b: self.send_response(416); self.send_header("Content-Range", f"bytes */{n}"); self.send_header("Content-Length", "0"); self.end_headers(); return
        self.send_response(cod); self.send_header("Content-Type", mimetypes.guess_type(f)[0] or "application/octet-stream"); self.send_header("Accept-Ranges", "bytes"); self.send_header("Content-Length", str(b - a + 1)); self.send_header("Cache-Control", "max-age=86400")
        if cod == 206: self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        self.end_headers()
        with open(f, "rb") as h:
            h.seek(a); r = b - a + 1
            while r > 0 and (c := h.read(min(1 << 18, r))): self.wfile.write(c); r -= len(c)

    def do_GET(self): self.trata(self.get)
    def do_POST(self): self.trata(self.post)
    def trata(self, f):
        try:
            if self.headers.get("Host", "").split(":")[0] not in ("localhost", "127.0.0.1"): return self.envia({"erro": "acesso negado"}, 403)      # só páginas deste computador
            f()
        except (ConnectionError, BrokenPipeError): self.close_connection = True
        except (ValueError, KeyError, TypeError, StopIteration) as e: self.envia({"erro": str(e) or "pedido inválido"}, 400)
        except (Exception, SystemExit) as e: traceback.print_exc(); self.envia({"erro": str(e)}, 500)

    def get(self):
        u = urlparse(self.path); p = [unquote(x) for x in u.path.strip("/").split("/")]; q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path == "/": return self.envia(open(f"{AQUI}/estudio.html", "rb").read(), tipo="text/html; charset=utf-8")
        if u.path == "/editor.js": return self.envia(open(f"{AQUI}/editor.js", "rb").read(), tipo="text/javascript; charset=utf-8")
        if u.path == "/arte.js": return self.envia(open(f"{AQUI}/arte.js", "rb").read(), tipo="text/javascript; charset=utf-8")
        if u.path == "/molde": return self.arquivo(f"{MOTOR}/templates/thumb.html")
        if p[0] == "capafoto" and len(p) == 3: return self.envia(AR.capa_foto(p[1], p[2], min(1., max(0., float(q.get("x", .5)))), q.get("c") == "1"), tipo="image/jpeg")
        if p[0] == "som" and len(p) == 3: return self.arquivo(AR.som_de(p[1], p[2]))
        if p[0] == "ouvir" and len(p) == 3:
            with SOM: return self.envia(open(AR.ouve(p[1], p[2], float(q.get("t", 0)), float(q.get("v", .2))), "rb").read(), tipo="audio/mp4")
        if p[0] == "previa" and len(p) == 2: DD.pasta(p[1]); return self.arquivo(f"{DD.arquivos(p[1])['cenas']}/previa.mp4")
        if u.path == "/tutorial": return self.arquivo(TUTORIAL)
        if p[0] == "fonte": return self.arquivo({"oswald": f"{MOTOR}/fontes/Oswald.ttf", "plex": f"{MOTOR}/fontes/Plex.ttf", **{x["id"]: f"{MOTOR}/fontes/{x['arquivo']}" for x in DD.J(f"{MOTOR}/letras.json", []) if x["id"]}}.get(p[1]))
        if p == ["api", "painel"]: return self.envia({"etapas": DD.ETAPAS, "dossies": [DD.resumo(s) for s in DD.dossies() if DD.programacao()[s]["situacao"] not in ("arquivo", "fora")]})
        if p == ["api", "versao"]: return self.envia({"v": VERSAO, "ocupado": any(j["estado"] == "rodando" for j in FILA)})
        if p == ["api", "fila"]:
            with TRAVA: return self.envia({"fila": [publico(j) for j in FILA], "hist": [publico(j) for j in HIST[:12]], "maq": MAQ, **{k: EST[k] for k in ("pausada", "jogo", "fora")}, "modo_jogo": conf()["modo_jogo"], "jogos": conf()["jogos"]})
        if p[:2] == ["api", "registro"]:
            j = next((x for x in [*FILA, *HIST] if x["id"] == int(p[2])), None); return self.envia({"t": texto_log({**(j or {}), "log": (j or {}).get("log") or (f"{LOGS}/{j['id']}-{j['slug']}-{j['tipo']}.txt" if j else "")})[-20000:]})
        if p[:2] == ["api", "d"] and len(p) == 4:
            s = p[2]; DD.pasta(s); f = {"roteiro": DD.roteiro, "cenas": DD.cenas, "acervo": DD.acervo, "publicacao": DD.publicacao, "voz": DD.pedido_voz, "arte": AR.tudo, "pedidos": DD.pedidos, "resumo": DD.resumo}.get(p[3])
            if f: return self.envia(f(s))
        if p[0] == "mini" and len(p) == 4: DD.pasta(p[1]); return self.arquivo(f"{DD.arquivos(p[1])['cenas']}/{p[2]}/{p[3]}") if DD.RE_NOME.fullmatch(p[2]) and re.fullmatch(r"[\d.]+\.jpg", p[3]) else self.envia({"erro": "não encontrado"}, 404)
        if p[0] == "img" and len(p) == 3: f = DD.imagem(p[1], p[2]); return self.arquivo(pequena(f, min(1600, int(q.get("l", 360)))) if f else None)
        if p[0] == "capa" and len(p) == 2: f = DD.arquivos(p[1])["capa"]; return self.arquivo(pequena(f, min(1280, int(q.get("l", 480)))) if os.path.exists(f) else None)
        if p[0] == "capa" and len(p) == 3 and DD.RE_NOME.fullmatch(p[2]): f = f"{DD.arquivos(p[1])['semana']}/{p[1]}-{p[2]}-capa.jpg"; return self.arquivo(pequena(f, min(1080, int(q.get("l", 160)))) if os.path.exists(f) else None)
        if p[0] == "video" and len(p) == 3: return self.arquivo(achado(p[1], p[2]))
        if p == ["api", "dev"]: return self.envia(DEV.indice())
        if p == ["api", "dev", "saude"]: return self.envia(DEV.saude())
        if p[:3] == ["api", "dev", "guia"] and len(p) == 4: return self.envia({"t": DEV.guia(p[3]), "tutorial": p[3].startswith("01") and os.path.isfile(TUTORIAL)})
        if p[:3] == ["api", "dev", "programa"] and len(p) == 4: return self.envia(DEV.programa(p[3]))
        if p == ["api", "dev", "busca"]: return self.envia(DEV.busca(q.get("q", "")))
        if p == ["api", "ia"]: return self.envia(IA.indice())
        if p[:2] == ["api", "ia"] and len(p) == 4: return self.envia(IA.pedido(p[2], p[3], q.get("papel", "executora")))
        self.envia({"erro": "não encontrado"}, 404)

    def post(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > (60_000_000 if self.path.endswith(("/foto", "/arte")) else 2_000_000): self.close_connection = True; raise ValueError("pedido grande demais")
        corpo = self.rfile.read(n)
        if self.headers.get("X-Estudio") != "1": return self.envia({"erro": "acesso negado"}, 403)      # outro site não consegue mandar este cabeçalho
        b = json.loads(corpo or b"{}"); p = urlparse(self.path).path.strip("/").split("/"); ok = lambda **k: self.envia({"ok": True, **k})
        if p == ["api", "trabalho"]:
            nomes = [str(x) for x in b.get("nomes", [])]; s = b["slug"]
            if nomes and not set(nomes) <= {d["nome"] for d in (DD.J(f"{DD.pasta(s)}/semana.json", {}) or {}).get("shorts", [])}: raise ValueError("Short desconhecido")
            return ok(fila=enfileira(s, str(b["tipo"]), nomes=nomes, tudo=bool(b.get("tudo")), ficha=str(b.get("ficha") or ""), papel=str(b.get("papel") or "")))
        if p == ["api", "sair"]: ok(); threading.Thread(target=self.server.shutdown, daemon=True).start(); return
        if p == ["api", "cancelar"]: return ok(saiu=cancela(int(b["id"])))
        if p == ["api", "pausar"]:
            with NOVO: EST["pausada"] = bool(b.get("pausada")); salva_fila(); NOVO.notify_all()
            if EST["pausada"]: para_tudo()
            return ok()
        if p == ["api", "config"]:
            C = DD.J(CONF, {}) or {}
            if "modo_jogo" in b: C["modo_jogo"] = bool(b["modo_jogo"])
            if "jogos" in b: C["jogos"] = [str(x).strip()[:80] for x in b["jogos"] if str(x).strip()][:20]
            DD.grava(CONF, C); return ok()
        if p == ["api", "novo"]: return ok(slug=novo(str(b.get("nome") or ""), str(b.get("titulo") or "")))
        if p == ["api", "ia", "aplicar"]: s = b["slug"]; DD.pasta(s); a = IA.aplica(s, b["ficha"]); return ok(arquivo=a, fila=enfileira(s, "gerar") if a == "roteiro.py" else [])
        if p == ["api", "ia", "ligar"]: IA.liga(b); return self.envia(IA.indice())
        if p == ["api", "ia", "resposta"]: return ok(arquivo=IA.guarda(b["slug"], b["ficha"], b.get("papel", "executora"), str(b["texto"])))
        if p[:2] == ["api", "d"] and len(p) == 4:
            s = p[2]; DD.pasta(s)
            if p[3] == "editor":
                if b.get("op") == "graficos": b["pasta"] = f"{BASE}/graficos"
                return self.envia({"r": Edita.pede(s, b)})
            if p[3] in ("foto", "commons"):
                try:
                    if p[3] == "foto": k = DD.foto_nova(s, b)
                    else:
                        with SITE:                                # o Commons aceita um pedido por vez
                            if "arquivo" not in b: return ok(fotos=DD.commons(str(b.get("busca") or "")))
                            k = DD.commons_pega(s, str(b["arquivo"]), str(b.get("cap") or ""), str(b.get("date") or ""))
                except (SystemExit, OSError) as e: raise ValueError(str(e) if isinstance(e, SystemExit) else "o site do Commons não respondeu: tente daqui a pouco")
                if Edita.p and Edita.slug == s: Edita.pede(s, {"op": "fotos"})
                return ok(chave=k)
            if p[3] == "arte":
                f = {"capa": AR.capa_guarda, "cores": AR.cores_guarda, "volta": lambda s, b: AR.volta(s, str(b["tipo"])), "musica": lambda s, b: AR.musica_guarda(s, b["escolha"], b["volume"]), "nova": lambda s, b: {"id": AR.musica_nova(s, b), **AR.tudo(s)}, "kit": lambda s, b: {"id": AR.kit_novo(b), **AR.tudo(s)}, "kit_tira": lambda s, b: AR.kit_tira(str(b["id"])) or AR.tudo(s)}[b["op"]]
                if b["op"] in ("capa", "cores", "volta", "musica") and any(j["slug"] == s and j["estado"] == "rodando" and j["tipo"] in ("preparar", "longo", "shorts", "ilha") for j in FILA): raise ValueError("este dossiê está sendo montado: espere terminar para guardar")
                with ARTE:
                    r = f(s, b)
                    if Edita.p and Edita.slug == s and b["op"] in ("cores", "volta"):
                        with Edita.trava: Edita.fecha()            # o editor de cenas abre de novo com as cores novas
                return self.envia(r)
            if p[3] == "decide":
                with TRAVA: [DD.decide(s, b["tipo"], c, b.get("e", ""), str(b.get("nota") or "")) for c in (b["chaves"] if "chaves" in b else [b["chave"]])]
                return ok()
            if p[3] == "geral":
                with TRAVA: D = DD.meu(s); D["geral"] = str(b.get("t") or "").strip()[:4000]; DD.grava(f"{DD.pasta(s)}/estudio.json", D)
                return ok()
            if p[3] == "imagem":
                with TRAVA: DD.troca_imagem(s, b["short"], str(b["quando"]), str(b.get("chave") or ""))
                return ok(fila=enfileira(s, "ilha"))
            if p[3] == "programacao":
                k = {}
                if "data" in b: k["data"] = str(datetime.date.fromisoformat(b["data"])) if b["data"] else ""
                if "situacao" in b:
                    if b["situacao"] not in ("", "agendado", "no ar"): raise ValueError("situação desconhecida")
                    k["situacao"] = b["situacao"]
                if "short" in b: k["shorts"] = {**DD.programacao()[s]["shorts"], str(b["short"])[:40]: str(b.get("estado", ""))[:20]}
                if "link" in b:
                    m = re.search(r"(?:youtu\.be/|v=|shorts/)([\w-]{11})", b["link"] or "")
                    if b["link"] and not m: raise ValueError("cole o link do YouTube do vídeo longo")
                    k["link"] = f"https://youtu.be/{m[1]}" if m else ""
                with TRAVA: DD.muda_programacao(s, **k)
                return ok(fila=enfileira(s, "pasta") if "link" in k else [])
            if p[3] == "abrir":
                A = DD.arquivos(s); f = {"publicar": A["publicar"], "dossie": DD.pasta(s), "trabalho": os.path.dirname(A["longo"])}.get(b.get("o"))
                if not f or not os.path.isdir(f): raise ValueError("esta pasta ainda não existe")
                subprocess.Popen(["explorer", os.path.abspath(f)]); return ok()
        self.envia({"erro": "não encontrado"}, 404)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--porta", type=int, default=PORTA); ap.add_argument("--sem-navegador", action="store_true"); a = ap.parse_args(); url = f"http://127.0.0.1:{a.porta}"; H.timeout = 120; ThreadingHTTPServer.allow_reuse_address = False
    try: srv = ThreadingHTTPServer(("127.0.0.1", a.porta), H)
    except OSError:
        print("O Estúdio já está aberto em", url)
        if not a.sem_navegador: webbrowser.open(url)
        return
    S = DD.J(FILA_F, {}) or {}; EST["seq"] = S.get("seq", 0); EST["pausada"] = S.get("pausada", False); FILA.extend({**j, "estado": "espera"} for j in S.get("fila", [])); HIST.extend(S.get("hist", []))
    for f in (operario, vigia): threading.Thread(target=f, daemon=True).start()
    print(f"Estúdio PopDocs aberto em {url}\nDeixe esta janela aberta enquanto usa. Para fechar, feche a janela: a fila continua de onde parou na próxima vez.", flush=True)
    if not a.sem_navegador: webbrowser.open(url)
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally: para_tudo(); Edita.fecha(); time.sleep(.5)


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    main()
