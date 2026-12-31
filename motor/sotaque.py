"""Regrava só as falas que saíram com sotaque de Portugal. O sotaque varia de uma gravação para outra, por isso cada fala ganha três versões para o Filipe ouvir e escolher.

uso:  python motor/sotaque.py videos/king 5 33                mostra as falas (número da cena no scenes.json, a partir de 0) e o custo: não gasta nada
      python motor/sotaque.py videos/king 5 33 --gravar       grava as versões que faltam em testes-voz/<slug>/sotaque/ (na nuvem, onde está a chave)
      python motor/sotaque.py videos/king 5=B 33=A --usa      põe a versão escolhida no vídeo, sem gastar nada. Depois: produz.py videos/king --final
"""
import glob, json, os, shutil, sys, urllib.error
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from comum import chave_narracao, eleven_grava, eleven_key
LIMITE = 2500                                                   # caracteres pagos numa rodada
SOTAQUE = "[Brazilian Portuguese accent, serious documentary narration] "
VERSOES = {"A": dict(voice_lang="pt", tomada="A"),                                                                                # o mesmo jeito de hoje, avisando que é português
           "B": dict(voice_lang="pt", voice_tag=SOTAQUE),                                                                         # pede o sotaque do Brasil
           "C": dict(voice_lang="pt", voice_tag=SOTAQUE, voice_settings={"stability": .6, "similarity_boost": .9})}               # pede o sotaque e varia menos


def main(V, cenas, gravar, usa):
    f = f"{V}/video.json"; cfg = json.load(open(f, encoding="utf-8")); S = json.load(open(f"{V}/scenes.json", encoding="utf-8")); D = f"{os.path.dirname(AQUI)}/testes-voz/{cfg['slug']}/sotaque"
    arq = lambda i, v: f"{D}/cena{i:02d}-{v}-{chave_narracao(S[i]['n'], com(i, v))[:6]}.mp3"; com = lambda i, v: {**cfg, "voz_refaz": {S[i]["n"]: VERSOES[v]}}
    if usa:
        for c in cenas:
            i, v = c.split("="); i = int(i); o = arq(i, v); o = o if os.path.exists(o) else next(iter(glob.glob(f"{os.path.dirname(AQUI)}/testes-voz/*/sotaque/*{os.path.basename(o)[6:]}")), o); k = chave_narracao(S[i]["n"], com(i, v)); os.makedirs(f"{V}/audio", exist_ok=True)
            shutil.copy(o, f"{V}/audio/{k}.mp3"); cfg.setdefault("voz_refaz", {})[S[i]["n"]] = VERSOES[v]; print(f"   cena {i}: versão {v} no vídeo ({k}.mp3)")
        with open(f, "w", encoding="utf-8", newline="\n") as a: json.dump(cfg, a, ensure_ascii=False, indent=1)
        return
    cenas = [int(c) for c in cenas]; falta = [(i, v) for i in cenas for v in VERSOES if not os.path.exists(arq(i, v))]
    custo = sum(len(VERSOES[v].get("voice_tag", cfg.get("voice_tag", "")) + S[i]["n"]) for i, v in falta)
    print(*[f"   cena {i}: {S[i]['n']}" for i in cenas], f"   faltam {len(falta)} gravações, {custo} caracteres", sep="\n")
    if not gravar or not falta: return
    if custo > LIMITE: raise SystemExit(f"passou do limite de {LIMITE} caracteres: nada foi gravado")
    if os.name == "nt" and not eleven_key(): raise SystemExit("este PC não tem a chave da ElevenLabs: rode na nuvem (projeto Canal Dossiê IA)")
    os.makedirs(D, exist_ok=True)
    for i, v in falta:
        try: b = eleven_grava(S[i]["n"], com(i, v))
        except urllib.error.HTTPError as e: raise SystemExit(f"   cena {i} {v}: a ElevenLabs recusou ({e.code}): {e.read().decode(errors='replace')[:400]}")
        with open(arq(i, v) + ".part", "wb") as a: a.write(b)
        os.replace(arq(i, v) + ".part", arq(i, v)); print(f"   {os.path.basename(arq(i, v))} gravado", flush=True)


if __name__ == "__main__": main(sys.argv[1].rstrip("/\\"), [a for a in sys.argv[2:] if a[:2] != "--"], "--gravar" in sys.argv, "--usa" in sys.argv)
