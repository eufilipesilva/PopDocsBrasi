"""Grava só as frases novas dos Shorts da semana ("diz" no semana.json). Cada frase é paga uma vez.
Funciona na nuvem (a chave é acrescentada pela rede) e não precisa das fotos nem do vídeo.

uso:  python motor/voz_semana.py videos/<slug>            mostra o que falta e quantos caracteres custa (não gasta nada)
      python motor/voz_semana.py videos/<slug> --gravar   grava em videos/<slug>/audio/<chave>.mp3
"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from comum import achar_narracao, chave_narracao, eleven_key, eleven_grava


def faltam(V):
    """(ajustes do episódio, [(chave, frase)]) das frases sem voz gravada"""
    cfg = json.load(open(f"{V}/video.json", encoding="utf-8")); E = json.load(open(f"{V}/semana.json", encoding="utf-8"))
    T = [d["abre"]["diz"] for d in E["shorts"] if "diz" in (d.get("abre") or {})] + [v[1] for d in E["shorts"] for v in d["voz"] if v[0] == "diz"]
    if (E.get("chamada") or [""])[0] == "diz": T.append(E["chamada"][1])
    # trechos dos Shorts do roteiro (["capitu", 1]): o texto mora em shorts.json. Com a voz trocada, eles também precisam de gravação nova
    f = f"{V}/shorts.json"; C = {c["nome"]: c["cenas"] for c in json.load(open(f, encoding="utf-8"))} if os.path.exists(f) else {}
    T += [C[v[0]][v[1]]["n"] for d in E["shorts"] for v in [*d["voz"], *([d["abre"]["voz"]] if (d.get("abre") or {}).get("voz") else [])] if v[0] not in ("diz", "longo")]
    R = {chave_narracao(t, cfg): t for t in T}
    return cfg, [(k, t) for k, t in R.items() if not achar_narracao(k, (V,), V)]


def grava(V):
    import confronto; confronto.trava(V); cfg, L = faltam(V); c = eleven_key(); n = 0
    if L and not c and os.name == "nt": raise SystemExit("este PC não tem a chave da ElevenLabs: peça a voz na nuvem (projeto Canal Dossiê IA) e depois dê git pull")
    os.makedirs(f"{V}/audio", exist_ok=True)
    for k, t in L:
        b = eleven_grava(t, cfg); f = f"{V}/audio/{k}.mp3"
        with open(f + ".part", "wb") as a: a.write(b)
        os.replace(f + ".part", f); n += len(t); print(f"   {k}.mp3  {t}", flush=True)
    print(f"{n} caracteres novos")


if __name__ == "__main__":
    V = sys.argv[1].rstrip("/\\")
    if "--gravar" in sys.argv: grava(V)
    else:
        L = faltam(V)[1]; print(*[f"   {t}" for _, t in L], f"{len(L)} frases, {sum(len(t) for _, t in L)} caracteres", sep="\n")
