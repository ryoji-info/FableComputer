# Round 2: test rows with frozen axes (BRIEF4 5.3). usage: g2_test.py <tuning-tag-prefix> <tuning files (comma)> <test files (comma)> <out.json> [grid]
# The axes, thresholds and t_r are recomputed from the tuning noise-free pair exactly as g2_grid/g2_an did (deterministic), and frozen.
import os, sys, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, g2_an as A
TR = [38.864, 42.864, 46.864, 50.864, 54.864]
p = sys.argv[1]
tun = A.load(sys.argv[2].split(','))
t = A.tune(tun, p)
b = t['best']; i = b['i_tr']
ax = {k: b[k] for k in ('th_S', 'c_S', 'm_S', 'th_C', 'c_C', 'm_C')}
nf, _ = A.split(tun, p)
tst = A.load(sys.argv[3].split(','))
res = A.test(tst, p, ax, i, nf_rows=nf)
out = dict(point=p, t_r=TR[i], axes=ax, tune=dict(F_S=b['F_S'], F_C=b['F_C'], wrong_S=b['wrong_S'], wrong_C=b['wrong_C']), test=res)
json.dump(out, open(sys.argv[4], 'w'), indent=1)
print(json.dumps(out, indent=1))
