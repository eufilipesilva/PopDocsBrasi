"""Confronto: cada frase precisa ser comparada com OUTRA fonte, por quem não escreveu o roteiro, antes de virar voz e antes de ir para a pasta de publicar.
Nasceu do erro do Machado (31/12/2026): a fonte dizia "sem meios para cursos regulares", o roteiro virou "não pôde fazer escola" e a capa, "SEM ESCOLA". Outras biografias contam que ele foi à escola pública.

uso:  python motor/confronto.py videos/<slug>                        o que falta confrontar. "!!" = frase forte (nunca, sem, primeiro, único...), título ou capa: pede duas fontes que não copiem uma da outra
      python motor/confronto.py videos/<slug> --ok "quem e com quê"          marca tudo o que falta como confrontado
      python motor/confronto.py videos/<slug> --ok "quem e com quê" 3 8 12   marca só estes números
Guarda em videos/<slug>/confronto.json pelo texto da frase: se uma palavra muda, só aquela frase volta a faltar.
regrava.py, voz_semana.py e publicar.py param quando falta alguma. Só com ordem do Filipe: --mesmo-assim
"""
import datetime, json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
FORTE = re.compile(r"\b(nunca|jamais|nada|únic[oa]s?|primeir[oa]s?|últim[oa]s?|sem|ninguém|nenhum[a]?|maior|menor|melhor|pior|só|sempre|tod[oa]s?|não (?:pôde|teve|tinha|podia|sabia|foi|quis)|proibi\w+|inventou|matou|roubou)\b", re.I)
chave = lambda t: re.sub(r"\W+", " ", t.lower()).strip()


def frases(V):
    """[(onde, frase, forte)] de tudo o que afirma alguma coisa: falas, capítulos, capas, títulos e descrições"""
    import dossie
    J = lambda f: json.load(open(f"{V}/{f}", encoding="utf-8")) if os.path.exists(f"{V}/{f}") else {}
    um = lambda c: len(set(re.findall(r"(?:^|[\s.;])([A-Z][A-Z0-9]{1,5})(?= ?[:(])", c.get("trecho") or ""))) < 2; L = [("fala", c["frase"], bool(FORTE.search(c["frase"])) and um(c)) for c in J("checagem.json")]
    M = dossie.ler(V); t = J("video.json").get("thumb", {}); L += [("capa do longo", f'{t.get("title", "")} / {t.get("band", "")}', True), ("título do longo", M.YT.get("titulo", ""), True), ("descrição do longo", M.YT.get("descricao", ""), False)]
    R = {s["nome"]: s for s in [*(getattr(M, "S", None) or []), *((getattr(M, "SEMANA", None) or {}).get("shorts", []))]}
    for s in J("semana.json").get("shorts", []):
        r = {**R.get(s["nome"], {}), **{k: v for k, v in s.items() if k != "capa"}}; c = {**(R.get(s["nome"], {}).get("capa") or {}), **(s.get("capa") or {})}; n = f'Short {s["nome"]}: '
        L += [(n + "capa", f'{c.get("titulo", "")} / {c.get("faixa", "")}', True), *[(n + "título", y, True) for y in r.get("yt", [])], (n + "descrição", r.get("desc", ""), False)]
        L += [(n + "fala", v[1], bool(FORTE.search(v[1]))) for v in [*s.get("voz", []), *([["diz", s["abre"]["diz"]]] if "diz" in (s.get("abre") or {}) else [])] if v[0] == "diz"] + [(n + "palavra gigante", x["texto"], True) for x in (s.get("abre") or {}).get("socos", []) if x.get("texto")]
    vistos = set(); return [x for x in L if chave(x[1]) and not (chave(x[1]) in vistos or vistos.add(chave(x[1])))]


def feitas(V): f = f"{V}/confronto.json"; return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}


def faltam(V): C = feitas(V); return [x for x in frases(V) if chave(x[1]) not in C]


def marca(V, L, quem):
    C = feitas(V); C.update({chave(t): {"em": f"{datetime.date.today():%d/%m/%Y}", "por": quem} for _, t, _ in L})
    with open(f"{V}/confronto.json", "w", encoding="utf-8", newline="\n") as a: json.dump(C, a, ensure_ascii=False, indent=1)
    print(f"   {len(L)} marcadas: {quem}")


def trava(V):
    """para tudo quando falta confronto (chamada antes de gastar voz e antes de montar a pasta de publicar)"""
    if "--mesmo-assim" in sys.argv or not os.path.exists(f"{V}/roteiro.py"): return
    n = len(faltam(V))
    if n: raise SystemExit(f"PAREI: {n} frases de {V} ainda não foram confrontadas com outra fonte. Veja: python motor/confronto.py {V}")


if __name__ == "__main__":
    a = sys.argv[1:]; V = a[0].replace("\\", "/").rstrip("/"); L = faltam(V)
    if "--ok" in a: i = a.index("--ok"); ns = [int(x) for x in a[i + 2:] if x.isdigit()]; marca(V, [L[n - 1] for n in ns] if ns else L, a[i + 1])
    else:
        for i, (o, t, f) in enumerate(L, 1): print(f'{"!!" if f else "  "} {i:3d} [{o}] {t}')
        print(f"{len(L)} de {len(frases(V))} frases faltam ser confrontadas, {sum(f for *_, f in L)} delas fortes")
