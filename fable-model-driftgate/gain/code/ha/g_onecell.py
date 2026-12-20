# best single-cell SUM (XOR) and CARRY (AND) by gain control from a map summary (g_mapan.py output): exhaustive search over the
# four levels (a0, a1 on the source-side S gate; b0, b1 on the drain-side S gate) on the map grid, excluding flagged points.
# usage: g_onecell.py summary.json [allow_flags 0/1]
import sys, json, itertools
import numpy as np
d = json.load(open(sys.argv[1])); allow = len(sys.argv) > 2 and sys.argv[2] == '1'
G = np.array(d['G_dB']); F = np.array(d['flags'], dtype=object); sv = d['sv']; n = len(sv)
ok = np.array([[allow or F[i, j] == '' for j in range(n)] for i in range(n)])
best = {'SUM': (-1e9, None), 'CARRY': (-1e9, None)}
for a0, a1, b0, b1 in itertools.product(range(n), repeat=4):
    if a0 == a1 and b0 == b1:
        continue
    if not (ok[a0, b0] and ok[a0, b1] and ok[a1, b0] and ok[a1, b1]):
        continue
    s = min(G[a1, b0], G[a0, b1]) - max(G[a0, b0], G[a1, b1])
    c = G[a1, b1] - max(G[a0, b0], G[a1, b0], G[a0, b1])
    if s > best['SUM'][0]:
        best['SUM'] = (s, (a0, a1, b0, b1))
    if c > best['CARRY'][0]:
        best['CARRY'] = (c, (a0, a1, b0, b1))
out = {}
for k, (v, idx) in best.items():
    a0, a1, b0, b1 = idx
    lv = dict(a0=sv[a0], a1=sv[a1], b0=sv[b0], b1=sv[b1])
    st = {f'{x}{y}': G[(a0, a1)[x], (b0, b1)[y]] for x in (0, 1) for y in (0, 1)}
    print(f'{k}: best worst-case on/off = {v:+.2f} dB at levels {lv}; G(a,b) dB: {{ {", ".join(f"{q}: {w:+.2f}" for q, w in st.items())} }}')
    out[k] = dict(margin_dB=v, levels=lv, G=st)
print(json.dumps(out))
