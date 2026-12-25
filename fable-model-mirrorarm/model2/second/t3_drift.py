# -*- coding: utf-8 -*-
"""T3, linear part: Part VI's quarter cell with a drift (ideal source end, density kept, form P), from the linearised step of this code, under law G and law M.
  threshold   the drift J at which the fundamental free wave neither grows nor decays, level 0 (secant search)
  gain        size of the answer to a weak 1-THz clock at J = 0.05975 over that at J = 0, in dB, at the levels 0, -0.20, +0.40 on the source-side S gate
References: PLAN2.md, T3 (law G: 0.2060; 2.61, 2.59, 1.53 dB); law M: Part VI's second code 0.11922.
usage: t3_drift.py [cells] [k_edge]"""
import math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L

n = int(sys.argv[1]) if len(sys.argv) > 1 else 240; ke = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0; g = C.quarter(n, k_edge=ke); t0 = time.time(); out = dict(cells=n, k_edge=ke)


def growth(law, J, lev=0.0):
    r = C.row(dict(Ss=[lev]), law=law, J=J); s, U, err = L.steady(g, r, full=True); a = L.Lin(g, r, U=U); w = a.fundamental(1.0, 0.7); umax = float(np.abs(U[n:2 * n] / U[:n] if law == "M" else C.closure(torch.tensor(U[:n]), torch.tensor(U[n:2 * n]))[1].numpy()).max()); return w, err, umax


for law, a, b in (("M", 0.115, 0.125), ("G", 0.200, 0.212)):
    fa, fb = growth(law, a)[0].real, growth(law, b)[0].real
    for _ in range(6):
        c = b - fb * (b - a) / (fb - fa); a, fa = b, fb; b = c; w, err, um = growth(law, c); fb = w.real
        if abs(fb) < 1e-9:
            break
    out["threshold_" + law] = dict(J=b, frequency_THz=w.imag / C.W0, largest_speed=um, residue=err); print("law %s: threshold of the drift J = %.5f (growth %.1e, frequency %.4f THz, largest speed %.4f, residue of the steady state %.1e), %.0f s" % (law, b, fb, w.imag / C.W0, um, err, time.time() - t0), flush=True)
    for lev in (0.0, -0.20, 0.40):
        y = []
        for J in (0.0, 0.05975):
            r = C.row(dict(Ss=[lev]), [("T", 1, 1.0)], "P", law=law, J=J); U = L.steady(g, r, full=True)[1] if J else None; y.append(L.Lin(g, r, U=U, branch=None if J else "in", clock=True).answer()[0])
        d = 20 * math.log10(abs(y[1]) / abs(y[0])); out["gain_dB_%s_%+.2f" % (law, lev)] = d; print("law %s, level %+.2f: answer per unit clock %.4f at J = 0, %.4f at J = 0.05975: gain %.3f dB" % (law, lev, abs(y[0]), abs(y[1]), d), flush=True)
C.save(os.path.join(HERE, "t3_drift_%d_%g.json" % (n, ke)), out)
