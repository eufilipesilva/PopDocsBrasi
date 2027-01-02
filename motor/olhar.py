"""Olhar: o que o motor enxerga numa imagem. Rostos (para não cortar ninguém), se é colorida, se é nítida, onde está o assunto e o texto impresso (para grifar).

uso:  python motor/olhar.py pagina.jpg "frase impressa na página"      mostra onde a frase está (0 a 1) e grava pagina.grifo.jpg para conferir

Rostos: YuNet, da OpenCV (licença MIT, fontes/rostos.onnx). Texto: o leitor que já vem no Windows, em português. Os dois rodam no PC, de graça.
"""
import difflib, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
_c = {}
norm = lambda w: "".join(c for c in unicodedata.normalize("NFD", w.lower().replace("ſ", "s")) if c.isalnum())


def _id(im): return hashlib.sha1(im[::37, ::37].tobytes() + str(im.shape).encode()).hexdigest()


def rostos(im, minimo=.62):
    """[(x, y, largura, altura, certeza)] de 0 a 1, do maior para o menor. im em RGB"""
    k = ("r", _id(im))
    if k not in _c:
        if "det" not in _c: cv2.setLogLevel(2) if hasattr(cv2, "setLogLevel") else None; _c["det"] = cv2.FaceDetectorYN.create(f"{AQUI}/fontes/rostos.onnx", "", (320, 320), .6, .3, 200)
        h, w = im.shape[:2]; e = min(1, 1280 / max(h, w)); b = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)[..., ::-1].copy(); _c["det"].setInputSize((b.shape[1], b.shape[0])); r = _c["det"].detect(b)[1]; H, W = b.shape[:2]; _c[k] = sorted([(float(x[0] / W), float(x[1] / H), float(x[2] / W), float(x[3] / H), float(x[14])) for x in (r if r is not None else [])], key=lambda x: -x[2] * x[3])
    return [x for x in _c[k] if x[4] >= minimo]


def colorida(im):
    """foto em cores de verdade (e não preto e branco, sépia ou papel amarelado)"""
    a = cv2.cvtColor(cv2.resize(im, (160, 160), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2LAB).astype(np.float32)[..., 1:]; return float(np.sqrt(((a - np.median(a, (0, 1))) ** 2).sum(-1)).mean()) > 7.5


def assunto(im):
    """(x, y) do que interessa na imagem: o grupo dos maiores rostos ou, sem rosto, onde há mais detalhe"""
    R = rostos(im)
    if R: R = [r for r in R if r[2] * r[3] > R[0][2] * R[0][3] * .35]; p = np.array([r[2] * r[3] for r in R]); x = np.array([(r[0] + r[2] / 2, r[1] + r[3] / 2) for r in R]); return tuple(float(v) for v in (x * p[:, None]).sum(0) / p.sum())
    g = cv2.cvtColor(cv2.resize(im, (240, 240), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32); d = np.abs(g - cv2.GaussianBlur(g, (0, 0), 6)); d = cv2.GaussianBlur(d, (0, 0), 14); y, x = np.mgrid[:240, :240] / 239.; d = d * np.exp(-((x - .5) ** 2 + (y - .5) ** 2) / .28); d = np.clip(d - np.percentile(d, 70), 0, None); return float((x * d).sum() / d.sum()), float((y * d).sum() / d.sum())


def nitidez(im):
    """fração do tamanho em que há detalhe de verdade: 1 = nítida; 0,25 = é uma foto quatro vezes menor que alguém esticou"""
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32); h, w = g.shape; base = float(np.sqrt(((g - cv2.GaussianBlur(g, (0, 0), max(h, w) / 120)) ** 2).mean())) + 1e-3; n = 1.
    for f in (.7, .5, .35, .25, .18, .13):                          # diminui e volta ao tamanho: se quase nada se perdeu, aquele detalhe nunca existiu
        if float(np.sqrt(((g - cv2.resize(cv2.resize(g, (max(2, int(w * f)), max(2, int(h * f))), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_CUBIC)) ** 2).mean())) / base > .075: break
        n = f
    return n


PS = r'''param($f,$o)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null=[Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime];$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime];$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]
$t=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Espera($x,$r){$k=$t.MakeGenericMethod($r).Invoke($null,@($x));$k.Wait(-1)|Out-Null;$k.Result}
$a=Espera ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f)) ([Windows.Storage.StorageFile]);$s=Espera ($a.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream]);$d=Espera ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder]);$b=Espera ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$e=[Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('pt-BR'));$r=Espera ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult]);$n=0
$l=foreach($i in $r.Lines){foreach($w in $i.Words){,@($n,$w.Text,$w.BoundingRect.X,$w.BoundingRect.Y,$w.BoundingRect.Width,$w.BoundingRect.Height)};$n++}
[IO.File]::WriteAllText($o,(ConvertTo-Json @($l) -Compress),[Text.UTF8Encoding]::new($false))'''


def ler(im):
    """[(linha, palavra, x0, y0, x1, y1)] do texto impresso, de 0 a 1. A página é ampliada antes: letra pequena o leitor não pega"""
    k = ("t", _id(im))
    if k in _c: return _c[k]
    h, w = im.shape[:2]; e = min(3., 9000 / max(h, w), max(1., 3600 / w)); b = cv2.resize(im, None, fx=e, fy=e, interpolation=cv2.INTER_CUBIC) if e > 1.02 or e < 1 else im; H, W = b.shape[:2]
    with tempfile.TemporaryDirectory() as d:
        cv2.imencode(".png", b[..., ::-1])[1].tofile(f"{d}/p.png"); open(f"{d}/l.ps1", "w", encoding="utf-8-sig").write(PS); subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", f"{d}/l.ps1", os.path.abspath(f"{d}/p.png"), os.path.abspath(f"{d}/s.json")], check=True, capture_output=True, timeout=120); L = json.load(open(f"{d}/s.json", encoding="utf-8")) or []
    L = [L] if L and not isinstance(L[0], list) else L; _c[k] = [(n, t, x / W, y / H, (x + a) / W, (y + z) / H) for n, t, x, y, a, z in L]; return _c[k]


def grifo(im, frase, folga=.12):
    """as caixas [[x0, y0, x1, y1], ...], uma por linha impressa, que cobrem a frase; e a certeza de 0 a 1. Aguenta erro de leitura e palavra partida no fim da linha"""
    frase, _, vez = frase.partition("#"); P = ler(im); pal = [(norm(p[1]), p) for p in P if norm(p[1])]; alvo = [norm(x) for x in frase.split() if norm(x)]
    if not pal or not alvo: return [], 0.
    txt = "".join(a for a, _ in pal); dono = [i for i, (a, _) in enumerate(pal) for _ in a]; q = "".join(alvo); n = len(q)
    def procura(txt):
        melhor = (0, 0, 0)
        for i in range(0, max(1, len(txt) - n + 1), max(1, n // 12)):
            s = difflib.SequenceMatcher(None, q, txt[i:i + n], autojunk=False)
            if s.quick_ratio() > melhor[0] and (r := s.ratio()) > melhor[0]: melhor = (r, i, i + n)
        r, i, j = melhor
        for a in range(max(0, i - n // 6), min(len(txt), i + n // 6) + 1):      # acerta as pontas
            for b in (j, a + n, a + n - 1, a + n + 1):
                s = difflib.SequenceMatcher(None, q, txt[a:b], autojunk=False).ratio()
                if s > r: r, i, j = s, a, b
        return r, i, j
    V = [procura(txt)]
    while vez and len(V) < 5:                                      # "frase#2" = a segunda vez que ela aparece na página
        r, i, j = V[-1]; txt = txt[:i] + "\0" * (j - i) + txt[j:]; x = procura(txt)
        if x[0] < .8: break
        V.append(x)
    r, i, j = sorted(V, key=lambda x: x[1])[min(int(vez or 1), len(V)) - 1]
    usa = [pal[k][1] for k in sorted(set(dono[i:j]))]; C = {}
    for p in usa: C.setdefault(p[0], []).append(p)
    L = []
    for ps in C.values(): x0, y0, x1, y1 = min(p[2] for p in ps), float(np.median([p[3] for p in ps])), max(p[4] for p in ps), float(np.median([p[5] for p in ps])); y0, y1 = min(y0, min(p[3] for p in ps) + (y1 - y0) * .25), max(y1, max(p[5] for p in ps) - (y1 - y0) * .25); f = (y1 - y0) * folga; g = (x1 - x0) * .008; L.append([round(float(v), 5) for v in (max(0, x0 - g), y0 - f, min(1, x1 + g), y1 + f)])
    return sorted(L, key=lambda b: b[1]), r


if __name__ == "__main__":
    im = cv2.cvtColor(cv2.imdecode(np.fromfile(sys.argv[1], np.uint8), 1), cv2.COLOR_BGR2RGB); L, r = grifo(im, sys.argv[2]); print(f"certeza {r:.2f}", *L, sep="\n"); h, w = im.shape[:2]; b = im.copy()
    for x0, y0, x1, y1 in L: z = b[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; z[:] = (z * np.array([.95, .78, .38])).astype(np.uint8)
    cv2.imencode(".jpg", b[..., ::-1])[1].tofile(os.path.splitext(sys.argv[1])[0] + ".grifo.jpg")
