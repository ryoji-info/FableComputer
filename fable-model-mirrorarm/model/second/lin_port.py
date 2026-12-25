# -*- coding: utf-8 -*-
"""Linear noise of the read of a mirrored arm at rest by two ways, both from this code's own step (lin2.LinStep):
  "sources"  random force, stress and shunt current in every cell with their strengths (what the rows with noise have);
  "port"     Nyquist's formula at the closed ends: a current I put into the last cell gives the wall voltage V = m [K (h - h_ref) - P/h_s] there and at the other end; the noise of
             the odd part (V_R - V_L)/2 has the one-sided density 4 theta Re(Z_RR - Z_RL)/2.
The two are the same where every loss of the model is a pure loss.  At a step of the rest density the model's viscous force is not (its power is P d(m u)/dx, the stress is made by h du/dx).
"nu = 0": the same with the viscosity taken out (stress and random stress), so that only friction and shunt are left.   Processor.  writes lin_port.json"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lin2 as L, cell2 as M, kwide as KW                                    # kwide: K of the time step right up to rest density 2.0 (19:48 JST; the first run had the wrong K for MC1, files with _oldK)

DES = json.load(open(os.path.join(HERE, "designs_C.json"))); ch = {d["name"]: d["expected"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json")))["designs"]}
fd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "fdt_mirror.json")))["sigma"]
st = [("M0 c220 level 0", M.MAIN, dict(Si=[0.0]), 0.7258, 220.0, fd["c220"]["level0"]), ("M0 c220 bit 0", M.MAIN, dict(Si=[-0.2]), 0.7258, 220.0, fd["c220"]["bit0"]), ("M0 c220 bit 1", M.MAIN, dict(Si=[0.4]), 0.7258, 220.0, fd["c220"]["bit1"])]
st += [("%s bit %d" % (d["name"], b), tuple(d["lengths"]), {g: [v[b]] for g, v in d["bit"].items()}, d["gc"], d["lc"], ch[d["name"]]["noise_read_1um_bit%d" % b]) for d in DES for b in (0, 1)]


def port(a, X=40.0):
    """rms per quadrature of the read (part A's divisor) from the impedance at the ends"""
    n = a.n; (cR, K), (cL, _) = a.end(True), a.end(False); C = np.stack([cR[2], cL[2]]) * K; m = a.m[-1]; b = np.zeros((a.N, 2)); b[n - 1, 0] = b[0, 1] = a.dt / a.geo.dx                    # unit current into the last / the first cell
    x, w, wr = L.nodes(X); lam, V = np.linalg.eig(a.A.T); cv = np.linalg.solve(V, C.T.astype(complex)); BV = V.T @ b; acc = 0.0; last = 0.0; th = M.THETA1
    for xi, wi, ri in zip(np.append(x, X), np.append(w, 0.0), np.append(wr, 0.0)):
        s = 1j * M.W0 * xi; z = np.exp(s * a.dt); Z = m * ((cv / (z - lam)[:, None]).T @ BV) * np.sqrt(z); S = 4 * th * (Z[0, 0] - 0.5 * (Z[0, 1] + Z[1, 0])).real / 2 / abs(m * (K + M.NU0_353 * s / (1 + s * M.TEE_353))) ** 2     # sqrt(z): current in the middle of the step
        acc += wi * ri * S * M.F0; last = S
    return math.sqrt(acc + last * M.F0 / (math.pi ** 2 * X))


out = []
print("| arm at rest | sources in every cell | Nyquist at the ends | lane C (its own program) | sources over Nyquist | nu = 0: sources, Nyquist, ratio |\n|---|---|---|---|---|---|")
for name, lens, lev, gc, lc, ref in st:
    r = M.row(lev, gc=gc, lc=lc, W=1.0, seed=1); g = M.mirror(480, lens); KW.widen(g, [{k: x[0] for k, x in lev.items()}]); a = L.LinStep(g, r); v = math.sqrt(a.noise()[3, 2].sum()); p = port(a)
    keep = M.NU0_353; M.NU0_353 = 1e-12
    try:
        a0 = L.LinStep(g, r); v0 = math.sqrt(a0.noise()[3, 2].sum()); p0 = port(a0)
    finally:
        M.NU0_353 = keep
    out.append(dict(state=name, sources=v, port=p, lane_C=ref, without_viscosity=dict(sources=v0, port=p0))); print("| %s | %.6f | %.6f | %.6f | %.4f | %.6f, %.6f, %.4f |" % (name, v, p, ref, v / p, v0, p0, v0 / p0), flush=True)
M.save(os.path.join(HERE, "lin_port.json"), out)
