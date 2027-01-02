"""O kit de cores e a letra dos títulos do vídeo. O canal é preto, creme e dourado; um vídeo ESPECIAL pode ter outro kit (video.json: "kit" e "cores").

COMO FUNCIONA: o código do motor é escrito sempre nas cores do canal. Quando o vídeo tem "kit", este módulo troca as cores enquanto o Python carrega
os módulos de desenho (MODULOS): os neutros quentes (do preto ao creme) seguem a escala fundo-texto do kit, e os dourados seguem o destaque.
O resto (o vermelho da gravata, o verde da planta) fica como está. Vídeo sem "kit": nada é trocado, o motor roda exatamente igual.
Assim, desenho novo não precisa saber de kits: basta usar as cores do canal. O mesmo vale para os arquivos do vídeo (filme.json, ajustes.json): neles o "tom"
da foto é sempre o do canal, e a troca é feita na hora de desenhar.

LETRA: video.json "letra" troca a letra dos títulos (Oswald) por outra de motor/letras.json. O carimbo PD fica sempre na letra do canal.

Quem começa um programa chama cores.entra(__file__) antes de importar os módulos de desenho. Os kits prontos estão em motor/kits.json.
uso:  python motor/cores.py              lista as cores do código e o que cada uma vira no primeiro kit
"""
import ast, colorsys, hashlib, importlib.machinery as IM, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
CANAL = {"fundo": "#15110C", "texto": "#F1E6D0", "destaque": "#D2A85A", "papel": "#E9DFC8", "fotos": "cor"}
MODULOS = ("tipografia", "mesa", "filme", "palco", "graficos", "gente", "semana", "pergunta")
FICAM = {(176, 136, 82), (160, 104, 58)}                       # a batata e o couro: são cor de coisa, não do canal
LUZ = {"quente": (1.015, .985, .925), "neutra": (1., 1., 1.), "fria": (.955, .99, 1.03)}      # a temperatura das fotos atuais (tipografia.grade)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); hexa = lambda c: "#%02X%02X%02X" % tuple(c)
lum = lambda c: .299 * c[0] + .587 * c[1] + .114 * c[2]
PRETO, CREME, OURO = (rgb(CANAL[k]) for k in ("fundo", "texto", "destaque"))


def contraste(a, b):
    L = lambda c: sum(p * (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4) for p, v in zip((.2126, .7152, .0722), [x / 255 for x in c])); x, y = sorted((L(a), L(b))); return (y + .05) / (x + .05)


def confere(k):
    """um kit precisa dar para ler: fundo escuro, letra clara e destaque que aparece no fundo e aceita letra escura"""
    f, t, d = (rgb(k[x]) for x in ("fundo", "texto", "destaque")); E = []
    if lum(f) > 60: E.append("o fundo precisa ser escuro: as fotos e as legendas foram feitas para ele")
    if contraste(f, t) < 9: E.append("a letra precisa ser mais clara")
    if contraste(f, d) < 4.5: E.append("o destaque está escuro demais: a letra da faixa não daria para ler")
    return E


def troca(c, k):
    """a cor c do código no kit k"""
    if c in FICAM or max(c) < 12: return c
    h, s, _ = colorsys.rgb_to_hsv(*[v / 255 for v in c]); h *= 360; f, t, d = (rgb(k[x]) for x in ("fundo", "texto", "destaque"))
    if not (24 if max(c) < 45 else 28) <= h <= 56: return c
    if s < .44 or max(c) < 45:                                 # neutro quente: o lugar dele entre o preto e o creme
        u = (lum(c) - lum(PRETO)) / (lum(CREME) - lum(PRETO)); return tuple(int(min(255, max(0, round(a + (b - a) * u)))) for a, b in zip(f, t))
    e = lum(c) / lum(OURO); q = [v * e for v in d]; m = max(q)
    if m > 255: g = lum(q); w = (255 - g) / (m - g) if m > g else 0; q = [g + (v - g) * w for v in q]
    return tuple(int(min(255, max(0, round(v)))) for v in q)


def tom(c): return troca(tuple(int(v) for v in c), KIT) if isinstance(c, (list, tuple)) and len(c) == 3 else c      # o tom da foto em preto e branco vem dos arquivos do vídeo


class _Troca(ast.NodeTransformer):
    def __init__(self, k): self.k, self.L = k, []
    def visit_Constant(self, n): return ast.copy_location(ast.Constant(self.k["letra"]), n) if n.value == "Oswald" and self.k.get("letra") else n
    def _n(self, n):
        self.generic_visit(n)
        if not self.k.get("kit", 1): return n                      # só a letra mudou
        v = [getattr(e, "value", None) for e in n.elts]
        if len(v) == 3 and all(type(x) is int and 0 <= x <= 255 for x in v):
            q = troca(tuple(v), self.k)
            if q != tuple(v): self.L.append((n.lineno, tuple(v), q)); n.elts = [ast.copy_location(ast.Constant(x), e) for x, e in zip(q, n.elts)]
        elif tuple(v) in (LUZ["quente"], (1., .965, .90)): n.elts = [ast.copy_location(ast.Constant(x), e) for x, e in zip(LUZ[self.k.get("luz") or "neutra"], n.elts)]
        return n
    visit_Tuple = visit_List = _n
    def _tom(self, n): return ast.copy_location(ast.Call(ast.copy_location(ast.Attribute(ast.copy_location(ast.Call(ast.copy_location(ast.Name("__import__", ast.Load()), n), [ast.copy_location(ast.Constant("cores"), n)], []), n), "tom", ast.Load()), n), [n], []), n)
    def visit_Call(self, n):
        if isinstance(n.func, ast.Attribute) and n.func.attr == "set_variation_by_axes" and self.k.get("letra"):      # letra de um peso só
            self.generic_visit(n); f = n.func.value; n.func = ast.copy_location(ast.Attribute(ast.copy_location(ast.Call(ast.copy_location(ast.Name("__import__", ast.Load()), n), [ast.copy_location(ast.Constant("cores"), n)], []), n), "peso", ast.Load()), n); n.args.insert(0, f); return n
        if self.k.get("letra") and getattr(n.func, "attr", getattr(n.func, "id", "")) == "tipo" and len(n.args) == 2 and getattr(n.args[0], "value", 0) == "titulo":
            q = n.args[1]; c = q if isinstance(q, ast.Constant) else q.left if isinstance(q, ast.BinOp) and isinstance(q.op, ast.Mult) and isinstance(q.left, ast.Constant) else None
            if c is q and getattr(q, "value", 0) == 50: n.args[0] = ast.copy_location(ast.Constant("marca"), n.args[0])      # o carimbo PD
            elif isinstance(q, ast.BinOp) and getattr(q.left, "id", "") == "t": q.left = ast.copy_location(ast.BinOp(q.left, ast.Mult(), ast.copy_location(ast.Constant(self.k.get("cabe", 1)), q)), q)      # as etiquetas da foto
            elif c: c.value = round(c.value * self.k.get("cabe", 1), 2)      # texto de tamanho fixo: a letra larga diminui para caber no mesmo lugar
        if self.k.get("kit", 1) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" and n.args and getattr(n.args[0], "value", 0) == "tom": return self._tom(n)
        return self.generic_visit(n) or n
    def visit_Subscript(self, n):
        self.generic_visit(n); return self._tom(n) if self.k.get("kit", 1) and isinstance(n.ctx, ast.Load) and getattr(n.slice, "value", 0) == "tom" else n


def compila(f, k): return compile(_Troca(k).visit(ast.parse(open(f, encoding="utf-8").read(), f)), f, "exec")


class _Carrega(IM.SourceFileLoader):
    def get_code(self, nome): return compila(self.path, KIT)
    def exec_module(self, m):
        super().exec_module(m)
        if self.name == "tipografia" and KIT.get("letra"): m.tipo = _tipo(m.tipo)
def _tipo(velho):
    """o carimbo PD é a marca: não muda de letra"""
    from PIL import ImageFont
    def tipo(nome, tam):
        if nome != "marca": return velho(nome, tam)
        f = ImageFont.truetype(f"{AQUI}/fontes/Oswald.ttf", int(tam)); f.set_variation_by_axes([700]); return f
    return tipo
def peso(f, eixos):
    try: f.set_variation_by_axes(eixos)
    except OSError: pass
class _Acha:
    @staticmethod
    def find_spec(nome, caminho=None, alvo=None):
        if nome in MODULOS: import importlib.util as U; f = f"{AQUI}/{nome}.py"; return U.spec_from_file_location(nome, f, loader=_Carrega(nome, f))


KIT = None
def do_video(E):
    """o kit do vídeo, ou None se ele usa as cores do canal"""
    try: c = json.load(open(os.path.join(E, "video.json"), encoding="utf-8"))
    except (OSError, ValueError): return None
    l = letra(c)
    return {**CANAL, **{k: v for k, v in (c.get("cores") or {}).items() if v}, "kit": c.get("kit") or "", "letra": l, "cabe": next((x.get("cabe", 1) for x in letras() if x["id"] == c.get("letra")), 1)} if c.get("kit") or l else None
def letras(): return json.load(open(f"{AQUI}/letras.json", encoding="utf-8"))
def letra(c): return next((x["arquivo"][:-4] for x in letras() if x["id"] == c["letra"]), "") if c.get("letra") else ""      # o arquivo em motor/fontes, sem o .ttf
def marca(): return hashlib.sha1(json.dumps(KIT, sort_keys=True).encode()).hexdigest()[:10] if KIT else ""      # entra no nome das peças prontas: kit novo, peça nova


def entra(arquivo=None):
    """liga o kit do vídeo que está nos argumentos. arquivo: o próprio programa, quando ele também desenha"""
    global KIT
    if KIT or __name__ == "__main__": return
    E = next((a for a in sys.argv[1:] if os.path.exists(os.path.join(a, "video.json"))), None); KIT = do_video(E) if E else None
    if not KIT: return
    sys.meta_path.insert(0, _Acha)
    for n in MODULOS: sys.modules.pop(n, None)                  # o que já tinha sido importado nas cores do canal
    m = sys.modules["__main__"]
    if arquivo and os.path.abspath(getattr(m, "__file__", "") or "") == os.path.abspath(arquivo) and os.path.splitext(os.path.basename(arquivo))[0] in MODULOS: exec(compila(arquivo, KIT), m.__dict__); sys.exit()


if __name__ == "__main__":
    k = {**CANAL, **json.load(open(f"{AQUI}/kits.json", encoding="utf-8"))[1]}
    for m in MODULOS:
        T = _Troca(k); T.visit(ast.parse(open(f"{AQUI}/{m}.py", encoding="utf-8").read()))
        print(m, *sorted({f"  {a} -> {b}   linha {l}" for l, a, b in T.L}), sep="\n")
