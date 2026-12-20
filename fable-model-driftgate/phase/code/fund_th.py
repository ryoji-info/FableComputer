# Inviscid G0 and G1: the leading mode at threshold is the third (f ~ 2.96 f0). Threshold of the FUNDAMENTAL mode alone.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
out = {}
for cname, mk in (("G0", P.G0), ("G1", P.G1)):
    c = mk()
    def sf(J):
        L = P.Lin(c, J, visc=False); L.steady(); e = L.eig(); return e["sigma_f"], e["omega_f"] / P.W0
    a, b = 0.05, 0.25
    fa, fb = sf(a)[0], sf(b)[0]
    for _ in range(40):
        mm = 0.5 * (a + b); fm = sf(mm)[0]
        if fm < 0:
            a, fa = mm, fm
        else:
            b, fb = mm, fm
        if b - a < 2e-6:
            break
    J = a - fa * (b - a) / (fb - fa)
    out[cname] = dict(J_th_fund=J, M=J / math.sqrt(c["K"][0]), f_over_f0=sf(J)[1], bracket=[a, fa, b, fb])
    print(cname, out[cname], flush=True)
P.save_json(os.path.join(HERE, "..", "runs", "fund_th.json"), out)
