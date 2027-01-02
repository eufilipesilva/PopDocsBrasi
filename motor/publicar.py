"""Junta tudo o que vai para o YouTube numa pasta só: o vídeo longo e os 7 Shorts, cada um com a capa e os textos prontos para colar.

uso:  python motor/publicar.py videos/<slug> "Nome" [https://youtu.be/...]
      sem o endereço, os textos dos Shorts ficam com [cole aqui o link do vídeo completo]; com ele, rode de novo e só os textos mudam
saída: PUBLICAR - <Nome>/, ao lado do projeto se já existir lá; as novas vão para a pasta escrita em ~/.popdocs/pasta-de-publicar.txt (um disco com espaço)
"""
import filecmp, json, os, re, shutil, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from comum import work_dir
FALTA = "[cole aqui o link do vídeo completo]"


def copia(a, b):
    if os.path.exists(b) and os.path.getsize(a) == os.path.getsize(b) and os.path.getmtime(a) <= os.path.getmtime(b) + 2: return
    if os.path.exists(b): os.remove(b)
    try: os.link(a, b)                                          # no mesmo disco, o vídeo aparece nas duas pastas ocupando o lugar de um
    except OSError: shutil.copy2(a, b)


def destino(nome):
    """a pasta PUBLICAR deste dossiê"""
    velha = os.path.join(os.path.dirname(os.path.dirname(AQUI)), f"PUBLICAR - {nome}"); f = os.path.expanduser("~/.popdocs/pasta-de-publicar.txt")
    return velha if os.path.isdir(velha) or not os.path.exists(f) else os.path.join(open(f, encoding="utf-8-sig").read().strip(), f"PUBLICAR - {nome}")


def blocos(t, marcas):
    """{marca: texto} de um arquivo em que cada marca ocupa uma linha"""
    p = re.split("^(" + "|".join(map(re.escape, marcas)) + ")[ ]*$", t, flags=re.M); return {p[i]: p[i + 1].strip() for i in range(1, len(p) - 1, 2)}


def esc(f, t): open(f, "w", encoding="utf-8-sig", newline="\r\n").write(t.strip() + "\n")


def faz(V, nome, link):
    import confronto; confronto.trava(V)
    slug = json.load(open(f"{V}/video.json", encoding="utf-8"))["slug"]; W = work_dir(slug) + "-mesa"; S = f"{V}/saidas/semana"; D = destino(nome)
    troca = lambda t: re.sub(r"https://youtu\.be/[\w-]+", link or FALTA, t).replace(FALTA, link or FALTA)
    L = f"{D}/0 - VIDEO LONGO"; os.makedirs(L, exist_ok=True)
    copia(f"{W}/filme.mp4", f"{L}/1 video.mp4"); copia(f"{V}/saidas/{slug}-thumbnail.jpg", f"{L}/2 capa.jpg"); copia(f"{W}/legendas-{slug}.srt", f"{L}/3 legendas.srt")
    M = ["=== TÍTULO ===", "=== DESCRIÇÃO ===", "=== TAGS ===", "=== COMENTÁRIO FIXADO ===", "=== RESPOSTA AO COMENTÁRIO FIXADO (as fotos) ==="]; B = blocos(open(f"{W}/youtube-{slug}.txt", encoding="utf-8").read(), M)
    for m, n in zip(M, ("4 titulo", "5 descricao", "6 tags", "7 comentario fixado", "8 resposta ao comentario (fotos)")):
        if m in B: esc(f"{L}/{n}.txt", B[m])      # a resposta só existe quando as fotos não cabem no comentário
    P = re.split(r"^=+\n(DIA \d.*)\n=+$", open(f"{S}/publicar.txt", encoding="utf-8").read(), flags=re.M); M = ["TÍTULO (escolha um)", "DESCRIÇÃO", "TAGS", "COMENTÁRIO FIXADO"]; R = []
    for i in range(1, len(P) - 1, 2):
        k, data, arq = re.match(r"DIA (\d+) · (.*?) · (\S+)\.mp4", P[i]).groups(); B = blocos(P[i + 1], M); tit = B[M[0]].split("\n")[0]; d = f"{D}/{k} - SHORT " + re.sub(r'[\\/:*?"<>|]', "", tit.replace("#shorts", "")).strip()
        os.makedirs(d, exist_ok=True); copia(f"{S}/{arq}.mp4", f"{d}/1 video.mp4"); copia(f"{S}/{arq}-capa.jpg", f"{d}/2 capa.jpg"); R.append((k, data, tit))
        for m, n in zip(M, ("3 titulo (escolha um)", "4 descricao", "5 tags", "6 comentario fixado")): esc(f"{d}/{n}.txt", troca(B[m]))
    esc(f"{D}/LEIA PRIMEIRO.txt", "COMO PUBLICAR\n\n1. Suba primeiro o vídeo longo (pasta 0) e copie o link dele.\n" + (f"2. Os textos dos Shorts já estão com o link {link}.\n" if link else f"2. Nos textos dos Shorts, troque {FALTA} por esse link. Ou mande o link para o Claude, que ele troca em todos.\n") +
        '3. Suba os Shorts. Em "Vídeo relacionado", escolha o vídeo longo.\n4. Em "Uso de IA", marque SIM (a trilha é feita com IA; marcar não diminui o alcance).\n5. Depois que cada vídeo estiver no ar, cole o comentário e fixe.\n\nCALENDÁRIO SUGERIDO\n' + "\n".join(f"{k}. {a}: {t}" for k, a, t in R))
    print(D); [print("  ", x) for x in sorted(os.listdir(D))]


if __name__ == "__main__": (lambda a: faz(a[0].rstrip("/\\"), a[1], a[2] if len(a) > 2 else ""))([x for x in sys.argv[1:] if x[:2] != "--"])
