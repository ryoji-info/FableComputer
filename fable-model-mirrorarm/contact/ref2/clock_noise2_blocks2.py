# -*- coding: utf-8 -*-
"""R5, test: as clock_noise2_blocks.py, 160 other blocks: is the mean over many seeds the exact mean of the read (2.5012, 0.8622, 0.4089)?  (reference subagent, second part).  Light."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import third as T3
READS = np.array((26.864, 30.864, 34.864, 38.864, 42.864, 46.864))
te = np.array([[T3.SETTLE + s * T3.SLOT + r for r in READS] for s in range(5)])
W0, T0, F0, M = LC.W0, T3.T0, T3.F0, 16
FG = F0 * np.linspace(0.745, 1.255, 103)
def window(w):
    d = w - W0
    return 2 / T0 * (np.exp(1j * d * te[..., None]) - np.exp(1j * d * (te[..., None] - T0))) / (1j * d)
res = {}
cells = {lv: LC.Cell(lv, 0.0) for lv in (-0.20, 0.40)}
sol = {lv: [cells[lv].solve(2j * math.pi * f) for f in FG] for lv in cells}
h = {(lv, R): np.array([cells[lv].answer(2j * math.pi * f, R / LC.ZU, "pres", o)[0][0, 1] for f, o in zip(FG, sol[lv])]) for lv in cells for R in (0.0, 57.2, 150.0)}
blocks = {R: [] for R in (0.0, 57.2, 150.0)}
for B in range(40, 200):
    Z = {R: np.zeros((2, M, 5, 6), complex) for R in blocks}
    for b, lv in enumerate((-0.20, 0.40)):
        for c in range(M):
            rng = np.random.default_rng(777000 + 1000 * B + 100 * b + c)
            f = F0 * (0.75 + 0.5 * (np.arange(64) + rng.random(64)) / 64)
            ph = np.exp(1j * rng.random(64) * 2 * np.pi)
            w = 2 * math.pi * f
            Wp, Wm = window(w), window(-w)
            for R in blocks:
                g = h[lv, R]
                G = (np.interp(f, FG, g.real) + 1j * np.interp(f, FG, g.imag)) * ph / 8.0
                Z[R][b, c] = (Wp @ G - Wm @ np.conj(G)) / 2j
    for R in blocks:
        z = Z[R]
        blocks[R].append(math.sqrt(((np.abs(z - z.mean(1, keepdims=True)) ** 2).sum(1).mean((1, 2)) / (M - 1) / 2).mean()))
want = {0.0: 2.5014, 57.2: 0.8622, 150.0: 0.4089}
mine = {0.0: 2.6495, 57.2: 0.8957, 150.0: 0.4232}
for R, v in blocks.items():
    v = np.array(v)
    print("R %5.1f: mean over 160 other blocks of 32 seeds %.4f +- %.4f (linear, all seeds: %.4f); scatter of one block %.1f %%; my block lies %.1f of these above the mean" % (R, math.sqrt((v ** 2).mean()), v.std(ddof=1) / math.sqrt(len(v)), want[R], 100 * v.std(ddof=1) / v.mean(), (mine[R] - v.mean()) / v.std(ddof=1)))
    res["%g" % R] = dict(blocks=v.tolist(), linear=want[R], my_block=mine[R])
json.dump(res, open(os.path.join(HERE, "clock_noise2_blocks2.json"), "w"), indent=1)
