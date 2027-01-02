"""Grava toda a voz que falta de vários dossiês, longo e Shorts, com a voz definida no video.json de cada um. Roda na nuvem, onde está a chave.

uso:  python motor/regrava.py videos/machado videos/king ...            mostra o que falta e o custo (não gasta nada)
      python motor/regrava.py videos/machado videos/king ... --gravar   grava. Cada fala é paga uma vez: se parar no meio, rode de novo que ele continua
O teto (TETO) e o saldo da conta são conferidos antes da primeira gravação.
"""
import json, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import confronto, voz_semana
from comum import achar_narracao, chave_narracao, eleven_grava, eleven_key
TETO = 82000                                                    # caracteres numa rodada


def falta(V):
    """(ajustes, {chave: fala}) do que ainda não tem voz: as cenas do longo e as falas dos Shorts"""
    cfg, L = voz_semana.faltam(V); R = {}
    for s in json.load(open(f"{V}/scenes.json", encoding="utf-8")):
        if s.get("n") and not achar_narracao(k := chave_narracao(s["n"], cfg), (V,), V): R[k] = s["n"]
    return cfg, {**R, **dict(L)}


def saldo():
    """caracteres que restam no plano, ou None quando a chave não deixa ver"""
    c = eleven_key()
    try: d = json.load(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/user/subscription", headers={"xi-api-key": c} if c else {}), timeout=60)); return d["character_limit"] - d["character_count"]
    except Exception as e: print(f"   não consegui ver o saldo: {str(e)[:120]}"); return None


def main(Vs):
    T = {V: falta(V) for V in Vs}; n = {V: sum(len(cfg.get("voice_tag", "") + t) for t in R.values()) for V, (cfg, R) in T.items()}; tot = sum(n.values())
    print(*[f"   {V}: {len(T[V][1])} falas, {n[V]} caracteres" for V in Vs], f"   total {tot} caracteres", sep="\n")
    if "--gravar" not in sys.argv or not tot: return
    for V in Vs: confronto.trava(V)
    if os.name == "nt" and not eleven_key(): raise SystemExit("este PC não tem a chave da ElevenLabs: rode na nuvem (projeto Canal Dossiê IA)")
    if tot > TETO: raise SystemExit(f"passou do teto de {TETO} caracteres: nada foi gravado")
    s = saldo(); print(f"   saldo do plano: {s}")
    if s is not None and s < tot: raise SystemExit("o saldo do plano não cobre tudo: nada foi gravado")
    for V, (cfg, R) in T.items():
        os.makedirs(f"{V}/audio", exist_ok=True)

        def uma(x):
            f = f"{V}/audio/{x[0]}.mp3"; b = eleven_grava(x[1], cfg)
            with open(f + ".part", "wb") as a: a.write(b)
            os.replace(f + ".part", f)
        try:
            with ThreadPoolExecutor(2) as e: list(e.map(uma, R.items()))
        except urllib.error.HTTPError as e: raise SystemExit(f"a ElevenLabs recusou em {V} ({e.code}): {e.read().decode(errors='replace')[:400]}")
        print(f"   ok {V}: {len(R)} falas", flush=True)


if __name__ == "__main__": main([a.rstrip("/\\") for a in sys.argv[1:] if a[:2] != "--"])
