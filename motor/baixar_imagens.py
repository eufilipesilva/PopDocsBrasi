"""Baixa as imagens livres de videos/<slug>/fotos-candidatas.json para videos/<slug>/img/ e cria fotos.json (com credito e licenca).
Uso: python motor/baixar_imagens.py diesel eastman kellogg
Pode ser interrompido e rodado de novo: pula o que ja foi baixado. Precisa de: pip install -r motor/requirements.txt"""
import json, os, sys, time, urllib.request, urllib.parse, io
import cv2, numpy as np
UA = "PopDocsBrasil/1.0 (documentario sem fins de assedio; imagens livres com credito)"
import os as _os
BASE = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "videos")
SRC = BASE
PAUSA = 4.0
def get(url, tries=6):
    for t in range(tries):
        try:
            r = urllib.request.Request(url, headers={"User-Agent": UA})
            return urllib.request.urlopen(r, timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 403): return None
            if e.code in (429, 503):
                espera = int(e.headers.get("Retry-After", "0") or 0) or 60 * (t + 1)
                print(f"   {e.code}, esperando {espera}s", flush=True); time.sleep(espera)
            elif e.code == 404: return None
            else: raise
        except Exception as e:
            print("   erro", e, flush=True); time.sleep(10)
    return None
MAXL = 3200   # lado maior guardado. A tela pede 2150 x 1210 px (1920 x 1080 com a folga de 12% do zoom), e retrato vertical precisa de ~2900 px de altura
PRECISA = (2150, 1210)
def candidatos(url):
    """URLs a tentar, sem usar a API: miniatura de 3840 px em upload.wikimedia.org (tamanho padrão do Commons), depois a de 1920 px, depois o original."""
    u = url.split("?")[0]
    pre, _, nome = u.rpartition("/")
    ext = nome.rsplit(".", 1)[-1].lower()
    out = []
    if "/commons/thumb/" not in u and "/wikipedia/commons/" in u:
        base = pre.replace("/wikipedia/commons/", "/wikipedia/commons/thumb/")
        suf = {"svg": ".png", "tif": ".jpg", "tiff": ".jpg", "webp": ".jpg", "gif": ".jpg"}.get(ext, "")
        if ext in ("jpg", "jpeg", "png", "svg", "tif", "tiff", "webp", "gif"):
            out += [f"{base}/{nome}/3840px-{nome}{suf}", f"{base}/{nome}/1920px-{nome}{suf}"]   # a miniatura maior que o original falha e cai na seguinte
    if ext in ("jpg", "jpeg", "png"): out.append(u)
    return out
def tojpg(data, dest):
    im = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if im is None: return False
    h, w = im.shape[:2]
    if max(h, w) > MAXL:
        k = MAXL / max(h, w); im = cv2.resize(im, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
    for q in (92, 88, 82, 75):
        ok, buf = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, q])
        if len(buf) < 3_000_000: break
    open(dest, "wb").write(buf.tobytes()); return True
def pequena(p):
    """Fator de ampliação na tela (>1 = a foto é esticada e perde nitidez), pelo lado que limita o corte."""
    im = cv2.imread(p)
    if im is None: return 0
    h, w = im.shape[:2]; return max(PRECISA[0] / w, PRECISA[1] / h)   # a foto cobre a tela inteira (corte do motor)
REFAZER = "--refazer" in sys.argv   # baixa de novo as fotos já salvas que ficam esticadas na tela (mantém legenda e crédito do fotos.json)
for slug in [a for a in sys.argv[1:] if not a.startswith("--")]:
    cand = json.load(open(f"{SRC}/{slug}/fotos-candidatas.json"))
    os.makedirs(f"{BASE}/{slug}/img", exist_ok=True)
    fp = f"{BASE}/{slug}/fotos.json"
    fotos = json.load(open(fp)) if os.path.exists(fp) else {}
    print(f"{slug}: {len(cand)} candidatas", flush=True)
    for k, c in cand.items():
        dest = f"{BASE}/{slug}/img/{k}.jpg"
        existe = os.path.exists(dest) and k in fotos
        if existe and not (REFAZER and pequena(dest) > 1.0): continue
        antes = pequena(dest) if existe else None
        data = None
        tmp = dest + ".novo"
        for url in candidatos(c["url"]):
            data = get(url)
            time.sleep(PAUSA)
            if data and tojpg(data, tmp): break
            data = None
        if not data: print("  FALHOU:", k, c["url"][-60:], flush=True); continue
        if existe and pequena(tmp) >= antes:   # o original não é maior: fica a que já estava
            os.remove(tmp); print(f"  {k}: original não é maior (ampliação {antes:.2f}x na tela)", flush=True); continue
        os.replace(tmp, dest)
        if not existe:
            fotos[k] = {"cap": c.get("cap", ""), "credit": c["credit"], "license": c["license"], "source": c["source"], "file": c["file"]}
            json.dump(fotos, open(fp, "w"), ensure_ascii=False, indent=1)
        z = pequena(dest)
        print(f"  ok {k}" + (f" (era {antes:.2f}x)" if existe else "") + (f"  AVISO: ainda esticada {z:.2f}x na tela" if z > 1.05 else ""), flush=True)
print("FIM", flush=True)
