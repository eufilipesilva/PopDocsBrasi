"""As fichas de trabalho da IA: o que ela faz em cada etapa, com as regras, o exemplo aprovado e os arquivos do dossiê, prontos para entregar a qualquer IA.

uso:  python estudio/ia.py <slug> <ficha> executora|revisora        manda o pedido para a IA ligada e guarda a resposta
      python estudio/ia.py <slug> <ficha> executora --ver           só mostra o pedido que seria mandado

DUAS IAS EM EQUIPE: a executora faz; a revisora confere o que a outra fez, sem saber quem fez. Podem ser marcas diferentes: uma costuma achar o erro da outra.
TRÊS JEITOS DE LIGAR (aba IA do Estúdio; fica em estudio/config.json):
  copiar     sem ligação: o Estúdio monta o pedido, você cola no site de qualquer IA e cola a resposta de volta
  openai     endereço no formato "chat/completions", que quase todas aceitam (OpenAI, Gemini, DeepSeek, Mistral, e as que rodam no PC: Ollama, LM Studio)
  anthropic  a API do Claude
A chave de cada uma fica só em ~/.popdocs/ia-executora.txt e ia-revisora.txt, fora do projeto e do GitHub. O Estúdio nunca mostra a chave.
FICHAS: estudio/ia/*.md. O começo de cada uma diz: nome, ordem, quem, recebe (arquivos do dossiê), exemplo, entrega e confere (o programa que valida).
RESPOSTAS: videos/<slug>/ia/<ficha>-<papel>.md. "Aplicar" escreve o arquivo do dossiê depois de validar, e guarda o anterior em videos/<slug>/historico/.
"""
import ast, datetime, glob, json, os, re, shutil, sys, urllib.error, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import dados as DD
CONF = os.path.join(AQUI, "config.json"); CASA = os.path.expanduser("~/.popdocs"); PAPEIS = ("executora", "revisora"); TIPOS = ("copiar", "openai", "anthropic"); LIMITE = 60000
MODELOS = {"roteiro.py": "python", "imagens.json": "json", "ajustes.json": "json", "semana.json": "json"}


def le_ficha(k):
    if not re.fullmatch(r"[a-z_-]+", k) or not os.path.exists(f := f"{AQUI}/ia/{k}.md"): raise ValueError("ficha desconhecida")
    _, cab, corpo = open(f, encoding="utf-8").read().split("---\n", 2); D = dict(re.findall(r"^(\w+): *(.*)$", cab, re.M)); L = lambda x: [y.strip() for y in D.get(x, "").split(",") if y.strip()]
    return {"k": k, "nome": D["nome"], "ordem": int(D["ordem"]), "resumo": D.get("resumo", ""), "recebe": L("recebe"), "exemplo": L("exemplo"), "entrega": D.get("entrega", ""), "confere": D.get("confere", ""), "tipo": D.get("tipo", "longo"), "corpo": corpo.strip()}
def fichas(): return sorted((le_ficha(os.path.basename(f)[:-3]) for f in glob.glob(f"{AQUI}/ia/*.md") if os.path.basename(f)[0] != "_"), key=lambda x: x["ordem"])
FICHAS_NOME = {x["k"]: x["nome"] for x in fichas()}


def ligada(p): c = (DD.J(CONF, {}) or {}).get("ia", {}).get(p, {}); return {"tipo": "copiar", "url": "", "modelo": "", **c}
def chave(p): f = f"{CASA}/ia-{p}.txt"; return open(f, encoding="utf-8-sig").read().strip() if os.path.exists(f) else ""
def indice(): return {"fichas": fichas(), "regras": open(f"{AQUI}/ia/_regras.md", encoding="utf-8").read(), "ligadas": {p: {**ligada(p), "tem_chave": bool(chave(p))} for p in PAPEIS}}


def liga(b):
    p = b["papel"]; t = b["tipo"]; u = str(b.get("url") or "").strip().rstrip("/"); m = str(b.get("modelo") or "").strip()[:80]
    if p not in PAPEIS or t not in TIPOS: raise ValueError("ligação desconhecida")
    if t == "openai" and not re.fullmatch(r"https://[\w./:-]+|http://(localhost|127\.0\.0\.1)(:\d+)?[\w./-]*", u): raise ValueError("o endereço começa com https:// (ou http://localhost, para IA que roda neste computador)")
    if t != "copiar" and not m: raise ValueError("diga o nome do modelo")
    C = DD.J(CONF, {}) or {}; C.setdefault("ia", {})[p] = {"tipo": t, "url": u, "modelo": m}; DD.grava(CONF, C)
    if k := str(b.get("chave") or "").strip(): os.makedirs(CASA, exist_ok=True); open(f"{CASA}/ia-{p}.txt", "w", encoding="utf-8").write(k)


# ------------------------------------------------------------------ o pedido
def bloco(titulo, t): t = t if len(t) <= LIMITE else t[:LIMITE] + f"\n[... cortado: o arquivo tem {len(t)} caracteres]"; return f"\n\n<{titulo}>\n{t.strip()}\n</{titulo}>"
def arquivo_do(s, nome):
    V = DD.pasta(s)
    if nome == "pedidos": P = DD.pedidos(s); D = {x["h"]: x["t"] for p in DD.linhas(s)[0] + DD.linhas(s)[1] for x in p["falas"]}; C = lista_cenas(s, set(x["cena"] for x in P["cenas"])); return json.dumps({"falas": [{**x, "fala_atual": D.get(x["marca"], "(a fala já mudou)")} for x in P["falas"]], "cenas": [{**x, **C.get(x["cena"], {})} for x in P["cenas"]], "recado_geral": DD.meu(s).get("geral", "")}, ensure_ascii=False, indent=1)
    if nome == "cenas": return "\n".join(f"{k}\t{c['t']:.1f}s\t{c['d']:.1f}s\timagem: {', '.join(c['imagens']) or '-'}\tfala: {c['fala']}" for k, c in lista_cenas(s).items())
    if nome == "acervo": return "\n".join(f"{x['k']}: {x['cap']} ({x['ano'] or 'sem ano'})" for x in DD.acervo(s))
    if nome == "narracao": return "\n".join(f"cena {i}: {c['n']}" for i, c in enumerate(DD.J(f"{V}/scenes.json", []) or []) if c.get("n"))
    f = f"{V}/{nome}"; return open(f, encoding="utf-8").read() if os.path.exists(f) else ""
def lista_cenas(s, so=None):
    C = DD.cenas(s)["cenas"] or {}; R = {}
    for onde, L in [("longo", C.get("longo", {}).get("cenas", [])), *[(k, v.get("cenas", [])) for k, v in C.get("shorts", {}).items()]]:
        for c in L:
            k = f"{onde}/{c['id']}"
            if so is None or k in so: R[k] = {"t": c["t"], "d": c["d"], "fala": c["fala"], "imagens": [x["k"] for x in c["imagens"]], "desenho": c.get("texto", "")}
    return R


def resposta(s, ficha, papel): f = f"{DD.pasta(s)}/ia/{ficha}-{papel}.md"; return open(f, encoding="utf-8").read() if os.path.exists(f) else ""
def pedido(ficha, s, papel="executora"):
    """o texto completo para colar numa IA"""
    if papel not in PAPEIS: raise ValueError("papel desconhecido")
    x = le_ficha(ficha); nome = DD.programacao()[s]["nome"]; regras = open(f"{AQUI}/ia/_regras.md", encoding="utf-8").read(); usados = []
    if papel == "executora": t = f"Você é a IA executora do canal PopDocsBrasil. O dossiê é: {nome}. Faça a tarefa abaixo inteira, sem pedir confirmação, e entregue só o que o formato pede."
    else: t = f"Você é a IA revisora do canal PopDocsBrasil. O dossiê é: {nome}. Outra IA fez a tarefa abaixo. Confira a entrega dela contra as regras, as fontes e o formato. Não elogie e não reescreva tudo: ache o que está errado."
    t += bloco("regras_do_canal", regras) + bloco("tarefa", x["corpo"])
    for a in x["exemplo"]:
        d, _, n = a.partition("/")
        if d != s and (y := arquivo_do(d, n)): t += bloco(f"exemplo_aprovado de=\"{d}/{n}\"", y); usados.append(f"exemplo: {d}/{n}")
    for a in x["recebe"]:
        if y := arquivo_do(s, a): t += bloco(f"arquivo nome=\"{a}\"", y); usados.append(a)
    if papel == "revisora": t += bloco("entrega_da_executora", resposta(s, ficha, "executora") or "(cole aqui a resposta da outra IA)") + "\n\nResponda assim: na primeira linha, APROVADO ou CORRIGIR. Depois, um problema por item, do mais grave para o mais leve: onde está (a frase ou o campo exato), o que está errado, a prova (regra ou trecho da fonte) e como fica corrigido. Se não achar nada, só a primeira linha."
    elif r := resposta(s, ficha, "revisora"):
        if r.lstrip().upper().startswith("CORRIGIR"): t += bloco("sua_entrega_anterior", resposta(s, ficha, "executora")) + bloco("o_que_a_revisora_achou", r) + "\n\nCorrija o que a revisora provou e entregue tudo de novo, no mesmo formato. Se discordar de algum item, mantenha e explique em uma linha no fim."
    return {"texto": t, "tamanho": len(t), "usados": usados, "respostas": {p: resposta(s, ficha, p) for p in PAPEIS}, "ligada": ligada(papel)["tipo"], "entrega": x["entrega"], "aplica": x["entrega"] in MODELOS}


def guarda(s, ficha, papel, t):
    x = le_ficha(ficha)
    if papel not in PAPEIS or not t.strip(): raise ValueError("cole a resposta da IA")
    os.makedirs(f"{DD.pasta(s)}/ia", exist_ok=True); f = f"{DD.pasta(s)}/ia/{x['k']}-{papel}.md"
    with open(f, "w", encoding="utf-8", newline="\n") as a: a.write(t.replace("\r\n", "\n").strip() + "\n")
    return os.path.basename(f)


# ------------------------------------------------------------------ aplicar a resposta
PODE = (ast.Module, ast.Assign, ast.Expr, ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.Call, ast.keyword, ast.Name, ast.Load, ast.Store, ast.ImportFrom, ast.alias, ast.BinOp, ast.Add, ast.UnaryOp, ast.USub, ast.Starred); CHAMA = {"f", "u", "cap", "dict"}
def seguro(t):
    """o roteiro.py é um programa: só passa se tiver apenas textos, listas e as funções do roteiro, nada que mexa no computador"""
    try: A = ast.parse(t)
    except SyntaxError as e: raise ValueError(f"o roteiro tem erro de escrita na linha {e.lineno}: {e.msg}")
    for n in ast.walk(A):
        if not isinstance(n, PODE) or isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in CHAMA) or isinstance(n, ast.ImportFrom) and n.module != "dossie": raise ValueError(f"o roteiro tem um comando que não é de roteiro na linha {getattr(n, 'lineno', '?')}: não foi aplicado")


def aplica(s, ficha):
    """escreve no dossiê o arquivo que a executora entregou, depois de validar; o anterior fica no histórico"""
    x = le_ficha(ficha); nome = x["entrega"]; r = resposta(s, ficha, "executora")
    if nome not in MODELOS: raise ValueError("esta ficha não gera arquivo do dossiê")
    B = re.findall(r"^```[\w]*\n(.*?)^```", r, re.S | re.M); t = max(B, key=len) if B else r
    if nome.endswith(".py"): seguro(t)
    else:
        try: d = json.loads(t)
        except ValueError as e: raise ValueError(f"o {nome} veio com erro de escrita: {e}")
        if not isinstance(d, dict): raise ValueError(f"o {nome} tem de ser um objeto")
    f = f"{DD.pasta(s)}/{nome}"
    if os.path.exists(f): os.makedirs(f"{DD.pasta(s)}/historico", exist_ok=True); shutil.copy2(f, f"{DD.pasta(s)}/historico/{datetime.datetime.now():%Y-%m-%d-%H%M%S}-{nome}")
    with open(f, "w", encoding="utf-8", newline="\n") as a: a.write(t.strip() + "\n")
    return nome


# ------------------------------------------------------------------ a ligação
def manda(p, texto):
    c = ligada(p); k = chave(p); H = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
    if c["tipo"] == "copiar": raise SystemExit(f"a IA {p} não está ligada: use Copiar o pedido, ou ligue uma na aba IA")
    if c["tipo"] == "anthropic": u = "https://api.anthropic.com/v1/messages"; H.update({"x-api-key": k, "anthropic-version": "2023-06-01"}); corpo = {"model": c["modelo"], "max_tokens": 16000, "messages": [{"role": "user", "content": texto}]}
    else:
        u = c["url"] if c["url"].endswith("/chat/completions") else c["url"] + "/chat/completions"; corpo = {"model": c["modelo"], "messages": [{"role": "user", "content": texto}]}
        if k: H["Authorization"] = f"Bearer {k}"
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, json.dumps(corpo).encode(), H), timeout=900))
    except urllib.error.HTTPError as e: raise SystemExit(f"a IA respondeu com erro {e.code}: " + {401: "a chave não foi aceita", 402: "acabou o saldo da conta", 404: "o modelo ou o endereço não existe", 429: "limite de uso atingido: tente mais tarde"}.get(e.code, e.read().decode("utf-8", "replace")[:200]))
    except OSError as e: raise SystemExit(f"não deu para falar com a IA: {getattr(e, 'reason', e)}")
    if c["tipo"] == "anthropic": t = "".join(x.get("text", "") for x in d.get("content", [])); cheio = d.get("stop_reason") == "max_tokens"
    else: t = d["choices"][0]["message"].get("content") or ""; cheio = d["choices"][0].get("finish_reason") == "length"
    if not t.strip(): raise SystemExit("a IA devolveu uma resposta vazia")
    return t + ("\n\n[a resposta foi cortada pelo limite de tamanho da IA]" if cheio else "")


if __name__ == "__main__":
    if not sys.flags.utf8_mode: import subprocess; sys.exit(subprocess.call([sys.executable, "-X", "utf8"] + sys.argv))
    s, k, p = sys.argv[1:4]; P = pedido(k, s, p)
    if "--ver" in sys.argv: print(P["texto"]); sys.exit()
    print(f"mandando {P['tamanho']} caracteres para a IA {p}", flush=True); print("resposta guardada em", guarda(s, k, p, manda(p, P["texto"])))
