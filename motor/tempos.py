"""Tempos: a hora em que cada palavra da narração é dita, conferida cena por cena.

O texto é conhecido (está no roteiro): o reconhecimento de voz só responde QUANDO. Às vezes ele pula uma frase, e as palavras dela ficam espremidas
em meio segundo: a legenda e a imagem sairiam fora de hora. Aqui cada cena passa por uma prova (fala rápida demais ou buraco no meio da frase) e a que
falha é ouvida de novo, sozinha, por um modelo maior (faster-whisper large-v3-turbo, na placa de vídeo, grátis).
O que já estava certo não muda. O resultado fica guardado em dinamico/tempos.json, na pasta de trabalho.
"""
import difflib, json, os, subprocess
import numpy as np
MODELO = "mobiuslabsgmbh/faster-whisper-large-v3-turbo"


def suspeita(ws, fim):
    """motivo para desconfiar dos tempos de uma cena, ou None. ws = [(início, fim, palavra)]"""
    for i in range(len(ws) - 5):
        if ws[i + 5][0] - ws[i][0] < .85: return f'fala rápida demais em "{" ".join(w[2] for w in ws[i:i + 6])}"'
    for a, b in zip(ws, ws[1:]):
        if b[0] - a[1] > 2.4: return f'{b[0] - a[1]:.1f} s de silêncio depois de "{a[2]}"'
    if ws and fim - ws[-1][1] > 4.5: return f"a fala termina {fim - ws[-1][1]:.1f} s antes da cena"


def casa(texto, rec, a0, b0):
    """[(início, fim, palavra)] do texto, com os tempos do que foi ouvido; o que não casou reparte o espaço entre as vizinhas"""
    from mesa import norm
    A = [norm(w) for w in texto]; B = [norm(r[2]) for r in rec]; T = [None] * len(texto)
    for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(a=A, b=B, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i1 - i0): T[i0 + k] = [rec[j0 + k][0], rec[j0 + k][1]]
        elif tag == "replace":                                     # "dois" ouvido como "2": o trecho inteiro ocupa o mesmo tempo
            t0, t1 = rec[j0][0], rec[j1 - 1][1]; tam = np.cumsum([0] + [len(w) + 2 for w in texto[i0:i1]]); tam = tam / tam[-1]
            for k in range(i1 - i0): T[i0 + k] = [t0 + (t1 - t0) * tam[k], t0 + (t1 - t0) * tam[k + 1]]
    ok = sum(t is not None for t in T); i = 0
    while i < len(T):
        if T[i] is not None: i += 1; continue
        j = i
        while j < len(T) and T[j] is None: j += 1
        t0 = T[i - 1][1] if i else (T[j][0] - .32 * (j - i) if j < len(T) else a0); t1 = T[j][0] if j < len(T) else min(b0, t0 + .36 * (j - i)); t0 = max(a0, min(t0, t1)); tam = np.cumsum([0] + [len(w) + 2 for w in texto[i:j]]); tam = tam / tam[-1]
        for k in range(j - i): T[i + k] = [t0 + (t1 - t0) * tam[k], t0 + (t1 - t0) * tam[k + 1]]
        i = j
    return [(round(float(a), 3), round(float(max(b, a + .05)), 3), w) for (a, b), w in zip(T, texto)], ok


_m = []
def ouve(som, a0, b0):
    """[(início, fim, palavra)] do que se ouve entre a0 e b0"""
    if not _m:
        from faster_whisper import WhisperModel
        try: _m.append(WhisperModel(MODELO, device="cuda", compute_type="int8_float16"))
        except Exception: _m.append(WhisperModel("medium", device="cpu", compute_type="int8"))
    S, _ = _m[0].transcribe(som[int(max(0, a0 - .1) * 16000):int((b0 + .1) * 16000)], language="pt", word_timestamps=True, condition_on_previous_text=False, beam_size=5, vad_filter=False); return [(max(0, a0 - .1) + w.start, max(0, a0 - .1) + w.end, w.word.strip()) for s in S for w in s.words]


def por_texto(P, palavras):
    """as palavras de cada cena contadas pelo texto dela, e não pela hora: quando o reconhecimento erra a hora, elas não vão parar na cena vizinha. None se a conta não fechar"""
    from mesa import norm
    N = [sum(1 for s in p.get("subs", []) for w in s[2].split() if norm(w)) for p in P]; L = [w for w in palavras if norm(w[2])]; i = 0; C = []
    for p, n in zip(P, N):
        C.append(L[i:i + n]); i += n
        if [norm(w[2]) for w in C[-1]] != [norm(w) for s in p.get("subs", []) for w in s[2].split() if norm(w)]: return None
    return C if i == len(L) else None


def corrige(WD, wav, P, palavras, avisa=print):
    """as palavras de dinamico.palavras, com as cenas suspeitas medidas de novo"""
    arq = f"{WD}/dinamico/tempos.json"; c = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else {}; out = []; som = None; mudou = False
    C = por_texto(P, palavras)
    for n, p in enumerate(P):
        a0, b0 = p["start"], p["start"] + p["dur"]; ws = C[n] if C else [w for w in palavras if a0 <= (w[0] + w[1]) / 2 < b0]; fora = sum(not a0 <= (w[0] + w[1]) / 2 < b0 for w in ws)
        pq = f"{fora} palavras caíram em outra cena" if fora else suspeita(ws, b0)
        if not pq: out += ws; continue
        k = f"{n}:{a0:.2f}:{hash_(' '.join(w[2] for w in ws))}"
        if k not in c:
            if som is None: som = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", wav, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout, np.float32)
            novo, ok = casa([w[2] for w in ws], ouve(som, a0, b0), a0, b0); ainda = suspeita(novo, b0); melhor = not ainda or ok >= .8 * len(ws); c[k] = {"ws": novo if melhor else ws, "antes": pq, "depois": ainda, "casadas": f"{ok}/{len(ws)}"}; mudou = True; avisa(f"  tempos da cena {n} refeitos ({pq}): {ok} de {len(ws)} palavras ouvidas" + (f"; ainda estranho: {ainda}" if ainda else ""), flush=True)
        out += [tuple(w) for w in c[k]["ws"]]
    if mudou: json.dump(c, open(arq, "w", encoding="utf-8"), ensure_ascii=False); _m.clear()
    return out


def hash_(s): import hashlib; return hashlib.md5(s.encode()).hexdigest()[:10]
