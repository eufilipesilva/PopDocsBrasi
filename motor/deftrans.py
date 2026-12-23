"""Default transition for each boundary (scene i -> i+1). The Studio panel edits the result."""
CORES_PADRAO = {'fundo': '#0B0B0B', 'texto': '#F2F2F2', 'destaque': '#F2F2F2', 'papel': '#EDEDED', 'fotos': 'pb'}
def default_transitions(S, cfg):
    # chapters get the same short dip to dark as everywhere else: Filipe asked twice for no chapter effects (19 and 22/12/2026)
    T = []
    for i in range(len(S) - 1):
        a, b = S[i]['t'], S[i + 1]['t']; k, P = 'zoom', {}
        if b == 'end': k = 'dissolve'
        elif 'chapter' in (a, b): pass
        elif b == 'photo': k = 'flash'
        elif b == 'headline': k = 'paper'
        T.append({'from': i, 'to': i + 1, 'kind': k, 'params': P})
    return T
