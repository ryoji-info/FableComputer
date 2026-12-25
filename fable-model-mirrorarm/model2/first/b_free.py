# -*- coding: utf-8 -*-
"""Stage B, part B3: free waves of the closed cells at rest from a linear calculation (no time stepping), for several edges of the stiffness.  Written 24 December 2026.  Processor only.   writes b_free.json
Staggered grid: q at the nodes (0 at both walls), h and P at the middles.   h_t = - q_x ,  q_t = - q/tau + P_x - m phi_x ,  phi = m K h ,  tau_ee P_t = - P + nu0 h_s (q/h_s)_x ,  m = sqrt(h_s).   All eigenvalues of this matrix.
(A first form of this file, 06:25 JST, looked for single zeros by inverse iteration and jumped to other waves; it is replaced.)
Known: round 1's checker, exact transfer matrices, run B's cell with a sharp step: -0.6689 to -0.6691 per ps; cell W (its own program, step of K not said): odd 1.006 THz, even 1.69 and 3.23 THz."""
import json
import os
import time

import numpy as np

import b_closed as Q
import cell3 as M
from cell3 import HERE, NU0, TEE


def waves(name, N, edge):
    d = Q.block(name); ln = d["half_lengths_nm"]; c = M.Cell("mirror", (ln["Si"], ln["gap"], ln["So"]), d["stack_nm"], N=N, edge=edge or 1e-4); hs = np.ones(c.NN)
    for e, a in d["levels"].items():
        hs = hs + a * c.W[e]
    m, phi = np.sqrt(hs), np.sqrt(hs) * c.K(hs); mid = lambda a: 0.5 * (a[1:] + a[:-1]); n, dx = c.N, c.dx; ni = n - 1
    if not edge:                                                      # sharp: the middles lie on one side of the step
        xm = mid(np.abs(c.x)) * M.LU; f = ((xm >= c.b0) & (xm < c.b1)).astype(float); hm = mid(hs); a = c.K1(hm, c.gS, c.cS); pm = np.sqrt(hm) * (a + (c.K1(hm, c.gG, c.cG) - a) * f)
    else:
        pm = mid(phi)
    D = np.zeros((n, ni)); i = np.arange(ni); D[i, i] = 1 / dx; D[i + 1, i] = -1 / dx                                                                 # q at the inner nodes -> q_x at the middles
    G = -D.T                                                          # value at the middles -> its x derivative at the inner nodes
    hq = np.diag(mid(hs)) @ D @ np.diag(1 / hs[1:-1]); Z = np.zeros; A = np.block([[Z((n, n)), -D, Z((n, n))], [-np.diag(m[1:-1]) @ G @ np.diag(pm), -np.eye(ni) / M.TAU["85"], G], [Z((n, n)), NU0 / TEE * hq, -np.eye(n) / TEE]])
    s, v = np.linalg.eig(A); L = []
    for k in np.argsort(s.imag):
        fr = s[k].imag / 2 / np.pi / M.PS; h = v[:n, k]
        if 0.05 < fr < 4 and s[k].real / M.PS > -2:
            L.append(dict(THz=float(fr), rate_per_ps=float(s[k].real / M.PS), density="odd" if np.abs(h + h[::-1]).max() < np.abs(h - h[::-1]).max() else "even"))
    return L


if __name__ == "__main__":
    out = []; t = time.time()
    for name, N in (("run_B", 332), ("cell_W", 302), ("law_G_closed", 264)):
        for edge, k in ((10.0, 1), (10.0, 2), (0.0, 1), (0.0, 2), (5.0, 2), (20.0, 2)):
            L = waves(name, N * k, edge); out.append(dict(cell=name, cells=N * k, edge_nm=edge, waves=L))
            print("%-13s %4d cells, edge %4.1f nm: %s" % (name, N * k, edge, "  ".join("%s %.4f THz %.4f per ps" % (x["density"], x["THz"], x["rate_per_ps"]) for x in L[:4])), flush=True)
    json.dump(dict(what="free waves of the closed cells, linear", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_free.json"), "w", encoding="utf-8"), indent=1); print("%.0f s" % (time.time() - t))
