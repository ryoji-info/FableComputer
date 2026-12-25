# -*- coding: utf-8 -*-
"""T0 (not in the plan, for myself): the new array program cell3.py with every new thing switched off against round 1's array program (model\\second\\cell2b.py, imported read only),
step for step on the processor, with noise and strong clocks, a quarter cell (R = 0 and 150 ohm um) and the mirrored arm with the contact c220.  Round 1's stiffness is Part VI's polynomial, mine the
closed form; to compare the steps themselves the polynomial's values are given to the new program for this test."""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "second"); sys.path.insert(0, HERE); sys.path.insert(1, OLD); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, cell2b as B2, cell2 as M2

NEW = dict(law="M", kappa=0.0, carry=False, sigma=0.0)
A, B_ = [-0.2, 0.4, -0.2], [0.4, -0.2, 0.4]
cases = [
    ("quarter", M2.quarter(240), C.quarter(240, k_edge=0),
     [M2.row(dict(Ss=A), [("T", 1, 0.12)], "P", 0.0, W=0.686, seed=11), M2.row(dict(Ss=B_), [("T", 1, 0.40)], "V", 150.0, W=0.1715, seed=12)],
     [C.row(dict(Ss=A), [("T", 1, 0.12)], "P", R=0.0, W=0.686, seed=11, **NEW), C.row(dict(Ss=B_), [("T", 1, 0.40)], "V", R=150.0, W=0.1715, seed=12, **NEW)]),
    ("mirror", M2.mirror(480), C.mirror(480, k_edge=0),
     [M2.row(dict(Si=A), [("TL", 1, -0.14), ("TR", 1, 0.14)], "V", gc=0.7258, lc=220.0, W=0.686, seed=13), M2.row(dict(Si=B_), [("TL", 1, -0.24), ("TR", 1, 0.24)], "P", gc=0.7258, lc=220.0, W=0.1715, seed=14)],
     [C.row(dict(Si=A), [("TL", 1, -0.14), ("TR", 1, 0.14)], "V", gc=0.7258, lc=220.0, W=0.686, seed=13, **NEW), C.row(dict(Si=B_), [("TL", 1, -0.24), ("TR", 1, 0.24)], "P", gc=0.7258, lc=220.0, W=0.1715, seed=14, **NEW)])]
tend = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
KK = C.K_of
for name, g2, g3, r2, r3 in cases:
    S = g3.stack; cs = {S.gS: M2.CS, S.gG: M2.CG}; Pk = {k: M2.P.Kpoly(c)[0] for k, c in cs.items()}

    def poly(h, g, Pk=Pk):
        x = h - 1.0; K = torch.zeros_like(h) if torch.is_tensor(h) else np.zeros_like(h)
        for a in Pk[g]:
            K = K * x + a
        return K
    a = B2.Cell2B(g2, r2); C.K_of = poly; e = C.Cell3(g3, r3, m=1751); x = a.run(tend); y = e.run(tend); C.K_of = KK
    print(name, "steps", y["nsteps"], "seconds old %.1f new %.1f" % (x["seconds"], y["seconds"]))
    print("  largest difference per record:", {k: float(np.nanmax(np.abs(x[k] - y[k]))) for k in C.NAMES if k in x}, "largest value of yr", float(np.abs(y["yr"]).max()))
    print("  state h, q, P: %.1e %.1e %.1e" % (float((a.h - e.h).abs().max()), float((a.q - e.w).abs().max()), float((a.Pf - e.Pf).abs().max())), "through contact", np.abs(x["through_contact"] - y["through_contact"]).max())
    e = C.Cell3(g3, r3, m=1751); y = e.run(tend); print("  with the closed form of K instead: state differs by %.1e" % float((a.h - e.h).abs().max()))
