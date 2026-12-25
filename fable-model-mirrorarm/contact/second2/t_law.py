# -*- coding: utf-8 -*-
"""Does the resistance of a contact that follows the density switch with the gate level at the same moment as m and K at x = 0?  (Rlaw = p: R times the rest density at x = 0 to the power -p.)
Processor, no noise-row of the plan.  Rows with switching bits -0.20 -> +0.40 -> -0.20, laws 0.5 and 0.26 and 0 in one batch, both designs, both engines (engine2.Ref2, engine2.Fast2).
1  every value of the rest density h_s(0), of K, of m K and of Z that the step used through a whole switching edge is recorded.  Compared with the edge as Part VI's brief writes it
   (r3core.level_formula), with Z = R/169.75 h_s(0)^-p, and with each other: first and last update in which each of them moves.
2  the same run with the law switched off and Z put in by hand from the formula of the edge: the waves must be the same.
3  held levels: a row with the law against a row with one R of the value that the law gives for that level.
usage: python t_law.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import torch

torch.set_num_threads(2)
import engine2 as E

C, R3 = E.C, E.C.R3
lv = [-0.20, 0.40, -0.20]
SPEC = [(57.2, 0.5, 0.0, 0.320), (150, 0.26, 0.0, 0.400), (65, 0.5, 0.5, 0.140), (100, 0.0, 0.0, 0.200)]           # R, law, bias, clock
T0, T1 = 50.0, 58.4                                                         # the edge is centred at 54, 6 wide: 51 ... 57
ok = True


def tell(text, x):
    global ok
    ok &= bool(x); print("%s  %s" % ("yes" if x else "NO ", text), flush=True)


def rows(law=True):
    return [C.row(0, c, f, levels=lv, noise=C.NOISE, seed=11 + i, R=R, Rlaw=p if law else 0.0) for i, (R, p, f, c) in enumerate(SPEC)]


def run(K, by_hand=False):
    e = K(rows(not by_hand), dev="cpu", ncell=240, m=1751); e.t.fill_(T0); log = []; real = e.ends.contact; when = []
    prof = e.prof_t

    def prof_t(t):
        when.append(t.clone()); return prof(t)

    def contact(hs0, K0):
        if by_hand:                                                             # Z from the edge as the brief writes it, at the time of this update
            t = when[-1].tolist(); e.ends.Z = torch.tensor([r / C.ZU * (1 + R3.level_formula(t[i], lv[0], lv[1], 54.0)) ** (-p) for i, (r, p, f, c) in enumerate(SPEC)], dtype=torch.float64)
        mK, Z = real(hs0, K0); log.append([x.clone().numpy() for x in (when[-1], hs0, K0, mK, Z if Z.dim() else Z.expand(4))]); return mK, Z
    e.prof_t = prof_t; e.ends.contact = contact
    res = e.run(T1 - T0)
    return res, np.array(log), e                                                # log [update][t, hs0, K0, mK, Z][row]


W = {}
for K in (E.Ref2, E.Fast2):
    res, L, e = run(K); W[K.__name__] = res["y"]; t, hs, K0, mK, Z = (L[:, i] for i in range(5)); R = np.array([s[0] for s in SPEC]); p = np.array([s[1] for s in SPEC])
    edge = np.array([[1 + R3.level_formula(x, lv[0], lv[1], 54.0) for x in row] for row in t])
    print("%s: %d updates of the profile from t = %.3f to %.3f, one every %d steps (%.4f time units)" % (K.__name__, len(L), t[0, 0], t[-1, 0], R3.PK, R3.PK * e.dt))
    tell("rest density at x = 0 against the edge of the brief: %.1e" % np.abs(hs - edge).max(), np.abs(hs - edge).max() < 1e-12)
    tell("Z against R/169.75 times that density to the power -p: %.1e;  m K against sqrt(h_s) K: %.1e" % (np.abs(Z - R / C.ZU * hs ** (-p)).max(), np.abs(mK - np.sqrt(hs) * K0).max()), max(np.abs(Z - R / C.ZU * hs ** (-p)).max(), np.abs(mK - np.sqrt(hs) * K0).max()) < 1e-15)
    for i in range(3):
        mv = [np.nonzero(np.abs(np.diff(x[:, i])) > 0)[0] for x in (hs, K0, mK, Z)]
        tell("row %d (R %g, law %g): density, K, m K and Z start to move in update %s and end in update %s; Z %.4f -> %.4f ohm um" % (i, R[i], p[i], "/".join(str(m[0] + 1) for m in mv), "/".join(str(m[-1] + 1) for m in mv), Z[0, i] * C.ZU, Z[-1, i] * C.ZU),
             len({m[0] for m in mv}) == 1 and max(m[-1] for m in mv) - min(m[-1] for m in mv) <= 1 and abs(Z[0, i] * C.ZU / R[i] - 0.8 ** -p[i]) < 1e-12 and abs(Z[-1, i] * C.ZU / R[i] - 1.4 ** -p[i]) < 1e-12)
    tell("row 3 (law 0): Z stays the same", np.ptp(Z[:, 3]) == 0)
    r2, L2, e2 = run(K, by_hand=True)
    d = np.abs(res["y"] - r2["y"]).max(1); tell("drain density with Z put in by hand from the formula of the edge: largest difference per row %s (size %.2f)" % (" ".join("%.1e" % x for x in d), np.abs(res["y"]).max()), d.max() < 1e-12)
    a = [C.row(s, 0.200, 0.5, nslot=1, R=65, Rlaw=0.5) for s in (-0.20, 0.40)] + [C.row(s, 0.200, 0.5, nslot=1, R=65 * (1 + s) ** -0.5) for s in (-0.20, 0.40)]
    e = K(a, dev="cpu", ncell=240, m=1751); y = e.run(12.0)["y"]; d = np.abs(y[:2] - y[2:]).max(); tell("held level, 65 ohm um with the exponent 0.5 against one R of 72.67 (bit 0) and 54.94 (bit 1): %.1e (size %.2f)" % (d, np.abs(y).max()), d < 1e-12)
print("faster against reference step, drain density: %.1e" % np.abs(W["Ref2"] - W["Fast2"]).max())
print("passed" if ok else "FAILED"); sys.exit(0 if ok else 1)
