# From the second fact checker of the paper's text (27 December 2026), its program trace_read.py.  Changed for the package: the traces are looked for in a folder that the call names.
# -*- coding: utf-8 -*-
"""trace_read.py -- reads the strip signals of trace_run.py with both codes' readers and with variants of them: the cause of the second code's change from slot to slot (the paper's Section 6.7 and Appendix B.1).

    python recount/trace_read.py 85|40 [<folder with trace_first_*.npz and trace_second_*.npz, default: the current one>]          needs numpy and scipy

"PH" and "PL" are arm P at the high and at the low set; the numbers are the largest difference between the outputs of the slots 1, 2 and 3, in steps.
"""
import math
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline

if len(sys.argv) < 2:
    sys.exit(__doc__)
fr = sys.argv[1]
HERE = sys.argv[2] if len(sys.argv) > 2 else "."
F0 = 0.247350
W0 = 2 * math.pi * F0
TC = 1 / F0
SLOT = 58.58
END = 42.864
STEP = {"85": (0.5790744, 0.5735416408), "40": (0.4020, 0.3980004965)}[fr]
A, B = np.load(os.path.join(HERE, "trace_first_%s.npz" % fr)), np.load(os.path.join(HERE, "trace_second_%s.npz" % fr))


def fit(t, y, orders):
    """least squares: a constant and the harmonics `orders` of the carrier; phasor of the first, y = Im(Z exp(i w t)); also the sizes of all"""
    X = np.stack([np.ones_like(t)] + [f(j * W0 * t) for j in orders for f in (np.sin, np.cos)], 1)
    c = np.linalg.lstsq(X, y, rcond=None)[0]
    Z = c[1::2] + 1j * c[2::2]
    return Z[0], np.abs(Z)


def grid_first(k):                    # the first code's sample times in the window of slot k: 400 per period, from the run's own grid
    t = A["t"]
    b = k * SLOT + END
    return t[(t >= b - TC - 1e-9) & (t < b - 1e-9)]


dt2 = float(B["dt"])
BLK, PK = 32, 8


def grid_second(k):                   # times that belong to the second code's block means (after 8, 16, 24, 32 steps)
    t = B["t"] - 0.5 * (BLK - PK) * dt2
    b = k * SLOT + END
    return t[(t >= b - TC) & (t < b)]


d = 0.5 * PK * dt2 * W0
q = BLK // PK
FAC = math.sin(q * d) / (q * math.sin(d))
print("samples of one carrier period: first code %.4f, second code %.4f" % (TC / (A["t"][1] - A["t"][0]), TC / (BLK * dt2)))
print("samples in the window of the slots 0 to 3: first", [len(grid_first(k)) for k in range(4)], "second", [len(grid_second(k)) for k in range(4)])
print("part of a period that the second code's samples cover:", ["%.5f" % (len(grid_second(k)) * BLK * dt2 / TC) for k in range(4)])
odd = lambda D, row: 0.5 * (D["sr"][:, row] - D["sl"][:, row])


def show(name, Z, step):
    Z = np.array(Z)
    v = [max(abs(Z[i, a] - Z[i, b]) for a in (1, 2, 3) for b in (1, 2, 3)) / step for i in range(2)]
    print("  %-88s PH %.2e  PL %.2e steps" % (name, v[0], v[1]))


for name, D, own, step in (("FIRST code's signals", A, "first", STEP[0]), ("SECOND code's signals", B, "second", STEP[1])):
    print(name)
    t = D["t"] - (0.5 * (BLK - PK) * dt2 if own == "second" else 0.0)
    f = FAC if own == "second" else 1.0
    S = [CubicSpline(t, odd(D, i)) for i in range(2)]

    def project(k, i):               # the first code's read: 400 equal samples over exactly one period, mean taken off
        b = k * SLOT + END
        tt = b - TC + (np.arange(400) + 0.5) * TC / 400
        y = S[i](tt)
        return 2j * ((y - y.mean()) * np.exp(-1j * W0 * tt)).mean() / f

    show("the code's own stored outputs", D["stored"], step)
    show("as the FIRST code reads: 400 samples over exactly one period, mean off", [[project(k, i) for k in range(4)] for i in range(2)], step)
    show("as the SECOND code reads: its 109 or 110 samples, fit of constant + 1 + 2 THz", [[fit(grid_second(k), S[i](grid_second(k)), (1, 2))[0] / f for k in range(4)] for i in range(2)], step)
    for o in ((1, 2, 3), (1, 2, 3, 4, 5), (1, 2, 3, 4, 5, 6, 7)):
        show("the second code's samples, fit of constant + harmonics %s" % (o,), [[fit(grid_second(k), S[i](grid_second(k)), o)[0] / f for k in range(4)] for i in range(2)], step)
    for i, r in enumerate(("PH", "PL")):
        b = 2 * SLOT + END
        tt = b - TC + (np.arange(400) + 0.5) * TC / 400
        h = fit(tt, S[i](tt), (1, 2, 3, 4, 5, 6, 7))[1]
        print("   sizes of the harmonics 1 to 5 of the output, slot 2, %s, in steps: %s; the third is %.0f %% of the first" % (r, " ".join("%.5f" % (x / step) for x in h[:5]), 100 * h[2] / h[0]))
