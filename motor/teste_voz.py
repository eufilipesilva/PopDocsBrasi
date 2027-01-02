"""Teste de modelo de voz: a mesma fala do dossiê no Multilingual v2 (já gravada) e no Eleven v4. Roda na nuvem, onde está a chave.

uso:  python motor/teste_voz.py videos/king            mostra as falas e o custo (não gasta nada)
      python motor/teste_voz.py videos/king --gravar   grava as versões que faltam em testes-voz/<slug>/ (cada uma é paga uma vez)
"""
import json, os, sys, urllib.error, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from comum import achar_narracao, chave_narracao, eleven_key, voz
LIMITE = 1300                                                   # caracteres pagos no teste inteiro (uns 10 centavos de dólar)
VERSOES = {"v4-padrao": ({"stability": .5, "similarity_boost": .75}, ""), "v4-expressiva": ({"stability": .35, "similarity_boost": .75}, "[serious] ")}


def main(V):
    cfg = json.load(open(f"{V}/video.json", encoding="utf-8")); S = [s["n"] for s in json.load(open(f"{V}/scenes.json", encoding="utf-8")) if s.get("n")][:2]; fala = " ".join(S)
    D = f"{os.path.dirname(AQUI)}/testes-voz/{cfg['slug']}"; falta = {k: v for k, v in VERSOES.items() if not os.path.exists(f"{D}/{k}.mp3")}; custo = sum(len(t + fala) for _, t in falta.values())
    print(f"   {fala}\n   v2 já gravada: {[achar_narracao(chave_narracao(n, cfg), (V,), V) for n in S]}\n   faltam {list(falta)}: {custo} caracteres")
    if "--gravar" not in sys.argv or not falta: return
    if custo > LIMITE: raise SystemExit(f"o teste passou de {LIMITE} caracteres: nada foi gravado")
    c = eleven_key()
    if not c and os.name == "nt": raise SystemExit("este PC não tem a chave da ElevenLabs: rode na nuvem (projeto Canal Dossiê IA)")
    os.makedirs(D, exist_ok=True)
    for k, (aj, tag) in falta.items():
        r = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voz(cfg)[0]}?output_format=mp3_44100_128", data=json.dumps({"text": tag + fala, "model_id": "eleven_v4", "voice_settings": aj}).encode(), headers={"Content-Type": "application/json", **({"xi-api-key": c} if c else {})})
        try: b = urllib.request.urlopen(r, timeout=180).read()
        except urllib.error.HTTPError as e: print(f"   {k}: a ElevenLabs recusou ({e.code}): {e.read().decode(errors='replace')[:400]}"); continue
        open(f"{D}/{k}.mp3", "wb").write(b); print(f"   {k}.mp3 gravado")


if __name__ == "__main__": main(sys.argv[1].rstrip("/\\"))
