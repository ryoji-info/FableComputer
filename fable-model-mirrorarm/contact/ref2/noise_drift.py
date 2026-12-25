# -*- coding: utf-8 -*-
"""R3, what rule B leaves out with drift: thermal noise at the drain with the drift current on (reference subagent, 23 December 2026).

With drift there is no equilibrium and no theorem.  Taken here: every place of loss makes the noise it would make at rest at 353 K,
    momentum equation   random force F(x,t),   one-sided spectral density  4 theta h_s/(m tau) per length            (friction)
    stress equation     random stress N(x,t),                              4 theta nu0 h/m per length                (viscosity)
    contact             random voltage in series,                          4 theta Zs
(no heating of the fluid by the current, no shot noise of the contact: with either the noise is larger).  The linear cell with drift (lin_cell.py) carries them to the drain:
    S_V(f) = integral |G_F(x)|^2 S_F dx + integral |G_N(x)|^2 S_N dx + |G_c|^2 4 theta Zs,
G from the transposed equations, one solution for all places.  Read as everywhere: y_w = (flux of momentum at the wall)/(h K - u^2 + nu^ s), weight w(f/f0).
Check: at a very small drift the result must be that of the cell at rest (noise_fdt.py for level 0; for the other levels the row 'model's stress' of noise_equi.py, 120 cells).

Compared with rule B: there the noise with drift is A_n(R) k(R, J), so it grows by k(R, J)/k(R, 0) when the drift is switched on; the thermal noise grows by sigma_T(R, J)/sigma_T(R, 0)."""
import json
import os
import sys
import time

import numpy as np
from scipy.linalg import lu_factor, lu_solve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *          # noqa
from noise_fdt import THETA1, w_read, gauss, k_lin
from share import gate

LEVELS = (0.0, -0.20, 0.40)
Zs = np.array(CONTACTS) / ZU


def fejer(M):
    th = (np.arange(M) + 0.5) * np.pi / M
    j = np.arange(1, M // 2 + 1)
    return 2 / M * (1 - 2 * (np.cos(2 * np.outer(th, j)) / (4 * j ** 2 - 1)).sum(1))


def grid(X):
    xs, ws = [], []
    for a, b, n in [(0, 0.1, 8), (0.1, 0.5, 12)] + [(0.5 + 0.125 * i, 0.625 + 0.125 * i, 8) for i in range(8)] + [(1.5 + 0.25 * i, 1.75 + 0.25 * i, 6) for i in range(10)] + [(4 + i, 5 + i, 8) for i in range(int(X - 4))]:
        x, w = gauss(a, b, n)
        xs.append(x)
        ws.append(w)
    return np.concatenate(xs), np.concatenate(ws)


def sigma_drift(sig, J, X=24):
    c = Cell(sig, J, 16, 4.0 if J < 0.01 else 1.0)
    M, n1, n = c.M, c.M + 1, c.n
    wq, wp, SF, SN, rq, rp = [], [], [], [], [], []
    P = down(M, M)
    for j, (a, b, _) in enumerate(c.pc):
        w = fejer(M) * (b - a) / 2
        o = 3 * n1 * j
        rq += list(range(o + n1 + 1, o + n1 + 1 + M))
        rp += list(range(o + 2 * n1 + 1, o + 2 * n1 + 1 + M))
        wq += list(w)
        SF += list(P @ (c.hs[j] / c.m[j]) / TAU)
        SN += list(P @ (c.hb[j] / c.m[j]) * NU0)
    wq, SF, SN = np.array(wq), 4 * THETA1 * np.array(SF), 4 * THETA1 * np.array(SN)
    hb, uL = c.hb[-1][-1], J / c.hb[-1][-1]
    e0, eV = np.zeros(n), np.zeros(n)
    e0[0] = c.mK0
    eV[n - 2 * n1 - 1] = hb * c.KL - uL ** 2                        # flux of momentum at the wall: h K h' - u^2 h' - P'
    eV[n - 1] = -1.0
    x, w = grid(X)
    I = np.zeros(len(Zs))
    parts = np.zeros((3, len(Zs)))
    last = 0
    for xi, wi in zip(x, w):
        gate('held_D_100.json')
        s = 1j * W0 * xi
        lu = lu_factor(c.A0 + s * c.A1)
        r = np.zeros(n, complex)
        r[0] = 1.0
        U0 = lu_solve(lu, r)                                         # unit current at the source end
        AT = lu_solve(lu, np.stack([e0, eV], 1).astype(complex), trans=1)
        f0, V0 = e0 @ U0, eV @ U0
        g = V0 / (f0 + Zs)                                           # answer of V to a voltage in series with the contact
        nh = NU0 / (1 + s * TEE)
        cf = 1 / np.abs(hb * c.KL - uL ** 2 + nh * s) ** 2
        aF = AT[rq, 1][:, None] - AT[rq, 0][:, None] * g[None]
        aN = AT[rp, 1][:, None] - AT[rp, 0][:, None] * g[None]
        p = np.stack([(np.abs(aF) ** 2 * (SF / wq)[:, None]).sum(0), (np.abs(aN) ** 2 * (SN / wq)[:, None]).sum(0), np.abs(g) ** 2 * 4 * THETA1 * Zs]) * cf
        parts += wi * p * w_read(xi) * F0
        last = p
    parts += last * F0 / (np.pi ** 2 * X)
    return np.sqrt(parts.sum(0)), parts / parts.sum(0)


if __name__ == "__main__":
    t0 = time.time()
    ref = json.load(open(os.path.join(HERE, "noise_ref.json")))
    eq = json.load(open(os.path.join(HERE, "noise_equi.json")))["rows"]
    fd = json.load(open(os.path.join(HERE, "noise_fdt.json")))
    out = dict(contacts_ohm_um=CONTACTS, drifts=[0.002, 0.05975, 0.08365], sigma={}, shares={}, k={}, rest={})
    still = {}
    for s in LEVELS:
        still[s] = np.array(fd["sigma"]["%+.2f" % s]["pres"]["wave"]) if s == 0 else np.array([[r["terminal_model_stress"] for r in eq if r["N"] == 120 and r["level"] == s and r["R"] == R][0] for R in CONTACTS])
        out["rest"]["%+.2f" % s] = still[s].tolist()
    for J in out["drifts"]:
        for s in LEVELS:
            v, sh = sigma_drift(s, J)
            out["sigma"]["%.5f|%+.2f" % (J, s)] = v.tolist()
            out["shares"]["%.5f|%+.2f" % (J, s)] = sh.tolist()
            print("drift %.5f level %+.2f: sigma %s | over the cell at rest %s | shares at 0 and 57.2 ohm um: friction %.2f %.2f, viscosity %.2f %.2f, contact %.2f %.2f   %.0f s" % (
                J, s, np.round(v, 6), np.round(v / still[s], 4), sh[0, 0], sh[0, 5], sh[1, 0], sh[1, 5], sh[2, 0], sh[2, 5], time.time() - t0), flush=True)
            json.dump(out, open(os.path.join(HERE, "noise_drift.json"), "w"), indent=1)
    bits = lambda d: np.sqrt(0.5 * (np.asarray(d[-0.20]) ** 2 + np.asarray(d[0.40]) ** 2))
    k0 = bits({s: 0.5 * (k_lin(s, 0.0, "dens") + k_lin(s, 0.0, "pres")) for s in (-0.20, 0.40)})
    s0 = bits(still)
    print("both bits, growth when the drift is switched on:   R | thermal noise | source noise (rule B) | rule B over thermal")
    for J in out["drifts"][1:]:
        k1 = bits({s: k_lin(s, J) for s in (-0.20, 0.40)})
        s1 = bits({s: out["sigma"]["%.5f|%+.2f" % (J, s)] for s in (-0.20, 0.40)})
        out["k"]["%.5f" % J] = dict(k_drift=k1.tolist(), k_rest=k0.tolist(), thermal_growth=(s1 / s0).tolist(), source_growth=(k1 / k0).tolist(), rule_B_over_thermal=(k1 / k0 / (s1 / s0)).tolist())
        for i, R in enumerate(CONTACTS):
            print("   drift %.5f  %5.1f | %.4f | %.4f | %.4f" % (J, R, s1[i] / s0[i], k1[i] / k0[i], k1[i] / k0[i] / (s1[i] / s0[i])))
    json.dump(out, open(os.path.join(HERE, "noise_drift.json"), "w"), indent=1)
    print("%.0f s" % (time.time() - t0))
