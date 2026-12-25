# -*- coding: utf-8 -*-
"""T6: decay rate of the free odd wave of the mirrored 5/5/5 arm (M220's lengths, level 0), law M, 0.85 ps, contact c220, kappa = 0, 0.45, 1, and without contact; from the eigenvalues of this
code's own step (lin3.py), on 480 and 960 cells.  Reference (round 1's gain subagent, PLAN2.md, T6): -0.763 (no contact), -0.823 (kappa 0), -1.025 per ps (kappa 1)."""
import os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L

out = []; t0 = time.time(); ref = {"no contact": -0.763, "0": -0.823, "1": -1.025}
for n in (480, 960):
    for ke in ((10.0, 0.0) if n == 480 else (10.0,)):
        g = C.mirror(n, k_edge=ke)
        for law in ("M", "G"):
            for name, gc, lc, kap in (("no contact", 0.0, 0.0, 0.0), ("0", 0.7258, 220.0, 0.0), ("0.45", 0.7258, 220.0, 0.45), ("1", 0.7258, 220.0, 1.0)):
                if n == 960 and law == "G":
                    continue
                a = L.Lin(g, C.row(dict(Si=[0.0]), law=law, gc=gc, lc=lc, kappa=kap)); lam, V = np.linalg.eig(a.A); s = np.log(lam.astype(complex) + 1e-300) / a.dt; f = s.imag / C.W0; best = None
                for i in np.argsort(-s.real):
                    if 0.4 < f[i] < 1.6:
                        v = V[:n, i]; v = v * np.exp(-1j * np.angle(v[-1])); odd = np.abs(v + v[::-1]).max() < 1e-3 * np.abs(v).max()                       # h odd about x = 0
                        if odd:
                            best = s[i]; break
                r = dict(cells=n, k_edge=ke, law=law, contact=name, rate_per_ps=best.real / C.F0, frequency_THz=best.imag / C.W0, reference=ref.get(name)); out.append(r)
                print("%d cells, edge of K %g nm, law %s, contact %-10s: decay %.4f per ps, frequency %.4f THz%s (%.0f s)" % (n, ke, law, ("kappa " if gc else "") + name, r["rate_per_ps"], r["frequency_THz"], "; reference %.3f, difference %+.2f %%" % (ref[name], 100 * (r["rate_per_ps"] / ref[name] - 1)) if name in ref else "", time.time() - t0), flush=True)
C.save(os.path.join(HERE, "t6_decay.json"), out)
