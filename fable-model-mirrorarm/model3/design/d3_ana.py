# -*- coding: utf-8 -*-
"""d3_ana.py (lane C, round 3): arm rows with levels between the bits for Q1, Q2, Q3 and Q3S (PLAN3 2.4), with this grid's own tables (job 'table' of d3_rows.py: d3_table.npz).
Arms do not act on each other, so every arm of a set gets its own rows, in which the input x changes at random from slot to slot; the analysis (d3_read.py) puts independent reads of arm A and arm B together.
usage: d3_ana.py <out stem> <seed> <friction> <rows per arm and case at scale 1> [strip]
cases  q1: W 1, corrected, x from 21 values;  c7A c7B: w 0.7 corrected;  u7A u7B: uncorrected;  c5, u5: w 0.5 (twice the rows, they stand for both arms);  s7A s7B: arm A85S, w 0.7, corrected
x of the other cases: 45 percent from the grid of 5 values, 40 percent from that of 11, 15 percent from that of 9."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_rows import *            # noqa
from d3_rows import go, HERE
from ana3 import Tab, Case, G5, G9, G11, G21, WIDTHS


def tables(name="d3_table.npz"):
    z = np.load(os.path.join(HERE, name))
    out = {}
    for arm in ("A85", "A85S"):
        for ps in (0.85, 0.40):
            for W in (1.0, 1.2088, 0.7912):
                q = (z["w_arm"] == arm) & (np.abs(z["w_ps"] - ps) < 1e-9) & (np.abs(z["w_W"] - W) < 1e-9)
                out.setdefault((arm, ps), {})[W] = Tab(z["y"][q, 2, 1])
    return out


def cases_of(tab, ps):
    c7, u7, c5, u5, s7 = Case(tab["A85", ps], 0.7, True), Case(tab["A85", ps], 0.7, False), Case(tab["A85", ps], 0.5, True), Case(tab["A85", ps], 0.5, False), Case(tab["A85S", ps], 0.7, True)
    return dict(c7A=(c7, 0), c7B=(c7, 1), u7A=(u7, 0), u7B=(u7, 1), c5=(c5, 0), u5=(u5, 0), s7A=(s7, 0), s7B=(s7, 1))


if __name__ == "__main__":
    stem, seed, ps, n = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    strip = len(sys.argv) > 5 and sys.argv[5] == "strip"
    rng = np.random.default_rng(seed)
    tab = tables()
    cas = cases_of(tab, ps)
    what, lam, xs = [], [], []
    for nm in (("s7A", "s7B") if strip else ("q1", "c7A", "c7B", "u7A", "u7B", "c5", "u5")):
        for sc, m in ((0, 4), (1, n), (2, n // 2)):
            for r in range(m * (2 if nm in ("c5", "u5") and sc else 1)):
                if nm == "q1":
                    x = rng.choice(G21, 17)
                    l, W, arm = tab["A85", ps][1.0].L(x), 1.0, "A85"
                else:
                    k = rng.random(17)
                    x = np.where(k < 0.45, rng.choice(G5, 17), np.where(k < 0.85, rng.choice(G11, 17), rng.choice(G9, 17)))
                    c, i = cas[nm]
                    l, W, arm = c.lam(i, x), c.W[i], "A85S" if strip else "A85"
                what.append(dict(arm=arm, ps=ps, W=W, scale=sc, case=nm, x=x))
                lam.append(l)
    X = np.array([w.pop("x") for w in what])
    np.savez_compressed(stem + "_x.npz", x=X)
    go(what, lam, seed + 1000, stem)
