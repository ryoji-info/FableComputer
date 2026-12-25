# -*- coding: utf-8 -*-
"""d1_why.py (lane C, round 3): why the strip arm needs a stronger clock and meets its density limit at the end wall.  Two slots, 100 cells per half, both bits held, both friction times: wall read and strip read of the same rows, swing of the density at the end wall,
the clock's own static swing there, lowest density at the wall; and A85S at the clock of A85."""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, with_lam, A85, A85S, TAUS, NOM, Cells3
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
clk = {0.85: 0.267, 0.40: 0.380}
rows, nm = [], []
for ps in (0.85, 0.40):
    for name, d in (("A85", dict(A85, A=NOM[ps])), ("A85S", dict(A85S, A=NOM[ps])), ("A85S", dict(A85S, A=clk[ps]))):
        for b in (0, 1):
            rows.append(dict(with_lam(d, [b, b]), tau=TAUS[ps]))
            nm.append((ps, name, d["A"], b))
lo = np.full((len(rows), 2), 9.0)
def tr(t, h, p, P, s0, c0):
    e = h[[0, -1]].double().numpy().T
    np.minimum(lo, e, out=lo)
o = run3(rows, N=100, nslot=2, read_slots=(1,), reads=(42.864,), trace=tr)
cl = Cells3(rows, 100, "mirror", 2, "soft", 0.45, TAU)
r = cl.rest(cl.lev[:, :, 1])
for i, (ps, name, A, b) in enumerate(nm):
    zw, zs = o["Z"][i, 0, 0], o["Zs"][i, 0, 0]
    we = r["we"][:, i]
    end = o["Zend"][i, 0, 0]
    print("%.2f ps %-4s clock %.3f bit %d: rest density at the end %.3f; wall read %.4f at %.1f deg; strip read %s; clock's own static swing at the wall %+.4f / %+.4f; swing of the density at the right wall %.4f; lowest density at the walls %.4f, of all cells %.4f (%.0f nm); speed %.4f" % (
        ps, name, A, b, r["he"][1, i], abs(zw), np.degrees(np.angle(zw)), "%.4f at %.1f deg, %.4f of the wall read" % (abs(zs), np.degrees(np.angle(zs)), abs(zs) / abs(zw)) if np.isfinite(zs) else "-", we[0], we[1], abs(end[1] + we[1]), lo[i].min(), o["hmin"][i], o["hmin_x_nm"][i], o["umax"][i]))
for k in range(0, len(nm), 2):
    z = o["Zs"] if nm[k][1] == "A85S" else o["Z"]
    print("%.2f ps %-4s clock %.3f: wave for unequal bits, wall read %.4f, strip read %.4f; per unit clock %.3f" % (nm[k][0], nm[k][1], nm[k][2], abs(o["Z"][k + 1, 0, 0] - o["Z"][k, 0, 0]), abs(o["Zs"][k + 1, 0, 0] - o["Zs"][k, 0, 0]), abs(z[k + 1, 0, 0] - z[k, 0, 0]) / nm[k][2]))
print("done", time.strftime("%H:%M:%S"), "%.0f s" % o["seconds"])
