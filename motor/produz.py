"""Produz: do roteiro ao vídeo pronto, com um comando.

uso:  python motor/produz.py videos/<slug>            PREPARA: confere as fontes do roteiro, baixa as imagens que faltam, mede as palavras, dirige, confere e escreve a prancha
      python motor/produz.py videos/<slug> --final    MONTA: o vídeo inteiro, a conferência do arquivo pronto, uma cópia leve e os textos do YouTube
      python motor/produz.py videos/<slug> --textos   só os textos do YouTube e a legenda

ANTES: roteiro.py e voz prontos (motor.py ... roteiro; a voz é gravada na nuvem) e a lista videos/<slug>/imagens.json (cada imagem e a palavra que a chama; veja diretor.py).
A PRANCHA (videos/<slug>/previas/prancha.html) é o storyboard: cada plano com a imagem, a hora, a fala e o motivo da escolha. Abre com dois cliques.
O número de cada plano (13.2 = segundo plano da cena 13) é o mesmo que se usa no ajustes.json para mudar alguma coisa. Depois de mudar, rode de novo.
Nada aqui gasta crédito de voz, publica nem mexe no vídeo antigo: a saída fica na pasta de trabalho (filme.mp4 e filme-leve.mp4).
"""
import base64, html, json, os, re, subprocess, sys, time
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import cores; cores.entra()
mmss = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"


class Etapas:
    """mostra cada etapa e quanto ela levou"""
    def __init__(self): self.t0 = time.time(); self.L = []
    def __call__(self, nome, f, *a):
        t = time.time(); print(f"\n== {nome}", flush=True); r = f(*a); self.L.append((nome, time.time() - t)); print(f"   {self.L[-1][1]:.0f} s", flush=True); return r


def conferidas(E):
    """cada trecho citado no roteiro tem de estar na página da fonte, e a Wikipédia não vale como fonte (fontes.py)"""
    import fontes
    if fontes.mostra(E) and "--assim" not in sys.argv: raise SystemExit("há frase sem fonte segura: corrija o roteiro.py e rode de novo (ou --assim para seguir mesmo assim)")


def baixa(E):
    import acervo
    P = {k: v["arquivo"] for k, v in json.load(open(f"{E}/imagens.json", encoding="utf-8")).items() if k[0] != "_" and v.get("arquivo") and v.get("usa") is not False} if os.path.exists(f"{E}/imagens.json") else {}
    falta = {k: a for k, a in P.items() if not os.path.exists(f"{E}/img/acervo/{k}.jpg")}; print(f"   {len(P)} imagens de acervo na lista, {len(falta)} para baixar")
    if falta: acervo.pega(E, falta)


def som(E):
    """a voz, a música, os tempos, a legenda e a miniatura, sem desenhar cena nenhuma. Dossiê que já tem o vídeo do motor antigo fica como está"""
    import motor
    v = motor.Video(E); s = f"{v.V}/saidas/{v.slug}"; m = s + "-som.m4a"; J = lambda f: json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []
    if os.path.exists(s + ".mp4") and os.path.exists(s + "-legendas.srt") and len(J(v.w("plan.json")) or J(f"{v.V}/previas/plan.json")) == len(v.S): print("   o som é o do vídeo que já existe"); return
    v.tts(); v.plan(); v.som(); v.srt()
    if os.path.exists(s + "-som.wav"):                          # o som sem compressão pesa 100 MB: fica só o m4a, que é o que vai no vídeo
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", s + "-som.wav", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", s + "-som.parte.m4a"], check=True); os.replace(s + "-som.parte.m4a", m); os.remove(s + "-som.wav")
    v.thumb()


def dirige(E):
    import diretor
    D = diretor.Diretor(E); L, mao = D.dirige(); us = {x[3] for x in D.porque if x[3]}; print(f"   {len(L)} planos, {len(us)} imagens diferentes, {mao} planos ajustados à mão"); D.avisa()


FOLGA = 12                                                      # quantos anos a foto pode estar longe da época de que a voz fala


def epocas(E, F):
    """[(gravidade 1, hora, aviso)]: fotos de uma época enquanto a voz fala de outra. Página, desenho antigo e imagem sem ano não contam; nem plano aceito em "_epocas" do imagens.json: {"40": 0} (cena sem época) ou {"36": ["rosa"]} (imagens que podem)"""
    import semana
    X = json.load(open(f"{E}/imagens.json", encoding="utf-8")).get("_epocas", {}) if os.path.exists(f"{E}/imagens.json") else {}; R, N = [], {}
    for p, a, b in F.L:
        c = p["q"][0]; N[c] = N.get(c, 0) + 1; ok = X.get(str(c), []); ws = F.fala.c[c] if c < len(F.fala.c) else []
        if ok == 0 or not ws or "capitulo" in p: continue
        tk = [w for w in F.S[c]["n"].split() if re.sub(r"\W", "", w)]; n = min(len(ws), len(tk)); fala = lambda x, y: semana.anos_de(" ".join(tk[k] for k in range(n) if x <= ws[k][0] < y))
        for k, t0, t1 in [(p.get("peca", {}).get("doc"), a, b)] + [(d.get("foto"), a, b) for d in p.get("cards", [])]:
            m = k and k not in ok and re.search(r"1[89]\d\d|20\d\d", str(F.pecas.credito(k)["ano"])); antes = [y for i in range(n) if ws[i][0] < a - .15 for y in semana.anos_de(tk[i])]
            if not m: continue
            e = fala(a - .15, b - .15) or antes[-1:] or fala(0, 1e9)[:1]; y = int(m[0])
            if not e or y < 1895 or y < 1950 and max(e) < 1950: continue
            d = min(abs(y - x) for x in e)
            if d > FOLGA: R.append((1, a, f"{c}.{N[c]}: a voz fala de {e[0]} e a imagem {k} é de {y}"))
    return R


def confere(E):
    import filme
    F = filme.Filme(E); R = F.confere() + epocas(E, F); print(*[f'   {"!!" if g > 1 else " ."} {mmss(t)}  {s}' for g, t, s in R], f"   {sum(g > 1 for g, _, _ in R)} defeitos e {sum(g == 1 for g, _, _ in R)} avisos", sep="\n"); return F, R


CSS = """body{background:#15110C;color:#F1E6D0;font:15px/1.45 'IBM Plex Mono',Consolas,monospace;margin:0;padding:28px 34px}h1{font:700 34px Oswald,Impact,sans-serif;margin:0 0 4px;letter-spacing:.5px}h2{font:700 21px Oswald,Impact,sans-serif;margin:34px 0 12px;color:#15110C;background:#D2A85A;display:inline-block;padding:3px 14px;transform:rotate(-.6deg)}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:20px}.p{background:#1E1912;border:1px solid #3a3022}.p img{width:100%;display:block}.t{padding:9px 12px 12px}.n{color:#D2A85A;font-weight:700}.m{color:#968A70;font-size:12.5px;margin-top:6px}.a{color:#FFB36B;font-size:13px;margin-top:6px}.r{color:#968A70;margin:0 0 6px}"""


PARTES = 3


def quadros(E, k, n, saida):
    """uma parte da prancha: os planos k, k + n, k + 2n... em miniatura (cada parte num processo)"""
    import filme
    F = filme.Filme(E); tela = F.tela(); Q = {}
    for i, (p, a, b) in list(enumerate(F.L))[k::n]:
        if "capitulo" not in p: t = a + (b - a) * .72; q = cv2.resize(F.quadro(tela, t, int(t * 30)).cpu().numpy(), (640, 360), interpolation=cv2.INTER_AREA); Q[i] = base64.b64encode(cv2.imencode(".jpg", q[..., ::-1], [1, 80])[1].tobytes()).decode()
    json.dump(Q, open(saida, "w"))


def olha(E):
    """a conferência e as miniaturas da prancha, ao mesmo tempo"""
    import tempfile
    d = tempfile.mkdtemp(prefix="prancha_"); fs = [f"{d}/{k}.json" for k in range(PARTES)]; P = [subprocess.Popen([sys.executable, "-X", "utf8", os.path.abspath(__file__), E, "--parte", str(k), f]) for k, f in enumerate(fs)]; F, R = confere(E)
    if any([p.wait() for p in P]): raise SystemExit("uma parte da prancha falhou")
    Q = {}; [Q.update(json.load(open(f))) for f in fs]; [os.remove(f) for f in fs]; os.rmdir(d); prancha(E, F, R, Q); return F, R


def prancha(E, F, R, Q):
    """uma página com todos os planos do filme"""
    N = {}; S = []
    for i, (p, a, b) in enumerate(F.L):
        c = p["q"][0]; N[c] = N.get(c, 0) + 1
        if "capitulo" in p: S.append(f'</div><h2>{F.S[c]["num"]} · {html.escape(F.S[c]["name"])}</h2><div class="g">'); continue
        ws = F.fala.c[c] if c < len(F.fala.c) else []; tk = [w for w in F.S[c].get("n", "").split() if re.sub(r"\W", "", w)]; fala = " ".join(tk[k] for k in range(min(len(ws), len(tk))) if a - .15 <= ws[k][0] < b - .15); av = [s for g, ts, s in R if abs(ts - a) < .02]
        S.append(f'<div class="p"><img src="data:image/jpeg;base64,{Q[str(i)]}"><div class="t"><span class="n">{c}.{N[c]}</span> · {mmss(a)} · {b - a:.1f} s' + (" · ajustado à mão" if p.get("mao") else "") + f'<div>{html.escape(fala) or "(sem fala)"}</div><div class="m">{html.escape(p.get("pq", ""))}</div>' + "".join(f'<div class="a">{html.escape(x)}</div>' for x in av) + "</div></div>")
    T = F.cfg["title"]; doc = f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Prancha · {html.escape(T)}</title><style>{CSS}</style><h1>{html.escape(T)}</h1><p class="r">{len(F.L)} planos · {mmss(F.fim)} · {sum(g > 1 for g, _, _ in R)} defeitos e {sum(g == 1 for g, _, _ in R)} avisos</p><div class="g">' + "".join(S) + "</div></html>"; os.makedirs(f"{E}/previas", exist_ok=True); o = f"{E}/previas/prancha.html"; open(o, "w", encoding="utf-8").write(doc); print(f"   {os.path.abspath(o)} ({os.path.getsize(o) / 1e6:.1f} MB)")


def roda(*a): return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")
def dura(f): return float(roda("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f).stdout)


def confere_pronto(F, f):
    """o arquivo final: duração, erros, telas pretas, imagem parada e som igual ao do vídeo longo. Devolve os problemas"""
    P = [subprocess.Popen(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "info", "-hwaccel", "cuda", "-i", f, "-map", "0:v", "-vf", "scale=480:270,blackdetect=d=0.5:pix_th=0.045:pic_th=0.985,freezedetect=n=-62dB:d=9", "-f", "null", "-"], stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")] + [subprocess.Popen(["ffmpeg", "-nostdin", "-v", "error", "-i", x, "-map", "0:a", "-c", "copy", "-f", "md5", "-"], stdout=subprocess.PIPE, text=True) for x in (f, F.som)]; log = P[0].communicate()[1]; som = [p.communicate()[0] for p in P[1:]]; E = []; d = dura(f)
    if abs(d - F.fim) > .15: E.append(f"duração {d:.2f} s; o som tem {F.fim:.2f} s")
    if (n := len(re.findall(r"error while decoding|corrupt|Invalid data", log))): E.append(f"{n} erros de leitura")
    E += [f"tela preta de {float(m[2]) - float(m[1]):.1f} s em {mmss(float(m[1]))}" for m in re.finditer(r"black_start:([\d.]+) black_end:([\d.]+)", log)] + [f"imagem parada em {mmss(float(m[1]))}" for m in re.finditer(r"freeze_start: ([\d.]+)", log)]
    if F.ate_cena == len(F.S) - 1 and som[0] != som[1]: E.append("o som não é o mesmo do vídeo longo")
    print(f"   {d:.2f} s · {os.path.getsize(f) / 1e6:.0f} MB · " + ("sem problemas" if not E else "; ".join(E))); return E


def usadas(F): return list(dict.fromkeys(k for p, _, _ in F.L for k in [p.get("peca", {}).get("doc"), *(c["foto"] for c in p.get("cards", []))] if k))


def paginas(F, ks):
    """{chave: endereço curto da página da imagem}; no Commons, o número da página cabe no comentário do YouTube e o nome do arquivo não"""
    import acervo
    arq = f"{F.WD}/paginas.json"; N = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}; fo = F.pecas.F; T = {}
    for k in ks:
        u = fo[k].get("source", ""); m = re.search(r"commons\.wikimedia\.org/wiki/(File:.+)$", u)
        if m and not fo[k].get("pagina") and u not in N: T[acervo.urllib.parse.unquote(m[1]).replace("_", " ")] = u
    ts = list(T)
    for b in range(0, len(ts), 40):
        q = acervo.api(titles="|".join(ts[b:b + 40]))["query"]; de = {x["to"]: x["from"] for x in q.get("normalized", [])}
        for p in q["pages"].values():
            if p.get("pageid"): N[T.get(p["title"]) or T.get(de.get(p["title"]), "")] = p["pageid"]
    json.dump(N, open(arq, "w", encoding="utf-8")); g = lambda f: f.get("pagina") or N.get(f.get("source", "")); return {k: f"https://commons.wikimedia.org/?curid={g(fo[k])}" if g(fo[k]) else fo[k].get("source", "") for k in ks}


def textos(E, F):
    """título, descrição, tags e comentário fixado do YouTube com os créditos das imagens deste filme, e a legenda no tempo certo; ficam ao lado do filme.mp4"""
    import entrega
    L = entrega.textos(E)["longo"]; ks = usadas(F); fo = F.pecas.F; por = {}; li = lambda f: "domínio público" if re.match(r"public|pd|dom", f["license"], re.I) else f["license"]; pg = paginas(F, ks); linhas = []
    for k in ks: por.setdefault(li(fo[k]), {})[re.sub(r" · (?:dom|CC).*$", "", entrega.autor(fo[k])) or "autor desconhecido"] = 1
    for k in ks: c = F.pecas.credito(k); linhas.append(f'- {c["cap"]}{", " + c["ano"] if c["ano"] else ""}: {pg[k]}')
    a, _, z = L["descricao"].partition("\nFOTOS"); L["descricao"] = a + "\nFOTOS (cada uma com crédito na tela; links no comentário fixado):\n" + "\n".join(f"• {l}: {', '.join(sorted({y.lower(): y for y in sorted(x)}.values(), key=str.lower))}" for l, x in sorted(por.items(), key=lambda x: x[0][0] == "d")) + "\n\n" + z.rsplit("\n\n", 1)[-1]
    base = L["comentario"].partition("\nFotos:")[0].rstrip(); fotos = "Fotos:\n" + "\n".join(dict.fromkeys(linhas)); junto = base + "\n\n" + fotos; L["comentario"] = junto if len(junto) <= entrega.LIMITES["comentario"] else base; sobra = "" if L["comentario"] == junto else fotos; slug = F.slug
    T = [f"YOUTUBE · {F.cfg['title']} (versão em filme; gerado por produz.py, não edite aqui)", "=== TÍTULO ===", L["titulo"], "=== DESCRIÇÃO ===", L["descricao"], "=== TAGS ===", L["tags"], "=== COMENTÁRIO FIXADO ===", L["comentario"]] + (["=== RESPOSTA AO COMENTÁRIO FIXADO (as fotos) ===", sobra] if sobra else [])
    open(f"{F.WD}/youtube-{slug}.txt", "w", encoding="utf-8").write("\n\n".join(T) + "\n"); hh = lambda t: (lambda t: f"{int(t // 3600):02d}:{int(t // 60) % 60:02d}:{int(t % 60):02d},{int(t * 1000) % 1000:03d}")(max(0, t)); open(f"{F.WD}/legendas-{slug}.srt", "w", encoding="utf-8").write("\n".join(f"{i}\n{hh(x)} --> {hh(y)}\n{s}\n" for i, (x, y, s) in enumerate(F.leg, 1)))
    longos = [f"{n} com {len(L[n])} caracteres (o YouTube aceita {v})" for n, v in entrega.LIMITES.items() if len(L[n]) > v] + ([f"lista de fotos com {len(sobra)} caracteres: divida em duas respostas"] if len(sobra) > 10000 else []); print(f"   {F.WD}/youtube-{slug}.txt e legendas-{slug}.srt · {len(ks)} imagens creditadas · " + ("; ".join(longos) or "tudo dentro dos limites do YouTube")); return longos


def leve(f, o, k=1500):
    r = roda("ffmpeg", "-nostdin", "-v", "error", "-y", "-hwaccel", "cuda", "-i", f, "-vf", "scale=1280:720:flags=lanczos", "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-b:v", f"{k}k", "-maxrate", f"{k * 2}k", "-bufsize", f"{k * 4}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", o)
    if r.returncode: raise SystemExit("a cópia leve falhou: " + r.stderr[-300:])
    print(f"   {o} ({os.path.getsize(o) / 1e6:.0f} MB)")


if __name__ == "__main__":
    if not sys.flags.utf8_mode: sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    E = sys.argv[1].rstrip("/\\"); et = Etapas()
    if "--parte" in sys.argv: k = sys.argv.index("--parte"); quadros(E, int(sys.argv[k + 1]), PARTES, sys.argv[k + 2]); sys.exit()
    if "--textos" in sys.argv: import filme; textos(E, filme.Filme(E)); sys.exit()
    if "--final" not in sys.argv:
        et("fontes", conferidas, E); et("imagens", baixa, E); et("som e tempos", som, E); et("direção", dirige, E); et("conferência e prancha", olha, E)
    else:
        import filme
        et("fontes", conferidas, E); F, R = et("conferência", confere, E)
        if any(g > 1 for g, _, _ in R) and "--assim" not in sys.argv: raise SystemExit("há defeitos: corrija e rode de novo (ou --assim para montar mesmo assim)")
        o = f"{F.WD}/filme.mp4"; et("montagem", F.tudo, E, "filme.json"); P = et("arquivo pronto", confere_pronto, F, o); et("cópia leve", leve, o, f"{F.WD}/filme-leve.mp4"); et("textos do YouTube", textos, E, F)
    print("\n" + " · ".join(f"{n} {t:.0f} s" for n, t in et.L) + f" · total {time.time() - et.t0:.0f} s")
