# Round 3: direct test of the switching-edge forms of g3_row.edge_w against the formulas of BRIEF5 Section 2 (levels -0.20 / +0.40).
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ha'))
import numpy as np, g3_row as R
L0, L1, tc = -0.20, 0.40, 100.0
dts = [-3.5, -3, -2, -1, -0.001, 0, 1, 2, 3, 3.5]
out = {}
for fm in ('E6', 'E3', 'EH'):
    got = L0 + (L1 - L0) * R.edge_w(tc + np.array(dts), tc, 6.0, fm)
    ref = []
    for d in dts:
        t = tc + d
        if fm == 'E3':
            x = min(max((t - (tc - 1.5)) / 3.0, 0), 1)
        else:
            x = min(max((t - (tc - 3.0)) / 6.0, 0), 1)
        v = L0 + (L1 - L0) * 0.5 * (1 - np.cos(np.pi * x))
        if fm == 'EH' and t < tc:
            v = L0
        ref.append(v)
    out[fm] = dict(dt=dts, got=[round(float(v), 5) for v in got], formula=[round(float(v), 5) for v in ref],
                   maxdiff=float(np.max(np.abs(got - np.array(ref)))))
    print(fm, out[fm]['got'], 'maxdiff', out[fm]['maxdiff'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'r3', 'edge_check.json'), 'w'), indent=1)
