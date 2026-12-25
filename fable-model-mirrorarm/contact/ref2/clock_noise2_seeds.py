# -*- coding: utf-8 -*-
"""R5, test: is the source noise of clock_noise2.py with the clock off that of the linear cell FOR THE SAME SEEDS?  (reference subagent, second part, 23 December 2026)  Light.
The source noise is a sum of 64 tones; places and phases follow from the seed (third.py, tone_table).  Here each tone is sent through the linear cell (lin_cell.py), the drain is read as the program reads it
(one carrier period), and the same rms is formed (mean over the 16 copies taken off, both bits, five slots, six reads).  Compared with the run and with the linear value for the average over all seeds.
Writes clock_noise2_seeds.json."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import third as T3

S = np.load(os.path.join(HERE, "clock_noise2_source.npz"))
m = json.load(open(os.path.join(HERE, "clock_noise2_source.json")))
chk = {(x["contact"], x["J"]): x for x in json.load(open(os.path.join(HERE, "clock_noise2.json")))["check"]}
READS = np.array((26.864, 30.864, 34.864, 38.864, 42.864, 46.864))
te = np.array([[T3.SETTLE + s * T3.SLOT + r for r in READS] for s in range(5)])                    # ends of the reads
W0, T0, F0 = LC.W0, T3.T0, T3.F0
M = m["copies"]
tones = {}
for b in (0, 1):
    for c in range(M):
        rng = np.random.default_rng(20262300 + 100 * b + c)
        f = F0 * (0.75 + 0.5 * (np.arange(64) + rng.random(64)) / 64)
        tones[b, c] = (f, rng.random(64) * 2 * np.pi)
FG = F0 * np.linspace(0.745, 1.255, 103)                                                              # the answer is smooth in f: solved on a grid, interpolated
cells, sols = {}, {}


def H(level, J, R):
    """answer of the drain per unit noise at the source end, on FG"""
    if (level, J) not in cells:
        cells[level, J] = LC.Cell(level, J)
        sols[level, J] = [cells[level, J].solve(2j * math.pi * f) for f in FG]
    form = "pres" if J == 0 else "dens"
    return np.array([cells[level, J].answer(2j * math.pi * f, R / LC.ZU, form, o)[0][0, 1] for f, o in zip(FG, sols[level, J])])


def window(w):
    """(2/T0) x integral of exp(i w t) exp(-i w0 t) over one period that ends at te"""
    d = w - W0
    return np.where(np.abs(d) < 1e-12, 2.0, 2 / T0 * (np.exp(1j * d * te[..., None]) - np.exp(1j * d * (te[..., None] - T0))) / (1j * np.where(np.abs(d) < 1e-12, 1, d)))


out = []
for i, s in enumerate(m["states"]):
    if s["A"] != 0:
        continue
    Z = np.zeros((2, M, 5, 6), complex)
    for b in (0, 1):
        h = H(0.40 if b else -0.20, s["J"], s["R1"] if b else s["R0"])
        for c in range(M):
            f, ph = tones[b, c]
            G = (np.interp(f, FG, h.real) + 1j * np.interp(f, FG, h.imag)) * np.exp(1j * ph) / 8.0          # y = Im sum G exp(i w t)
            w = 2 * math.pi * f
            Z[b, c] = (window(w) @ G - window(-w) @ np.conj(G)) / 2j
    rms = lambda z: math.sqrt(((np.abs(z - z.mean(1, keepdims=True)) ** 2).sum(1).mean((1, 2)) / (M - 1) / 2).mean())
    run = S["Z"][i] * float(S["scale"])
    a, r = rms(Z), rms(run)
    # direct comparison of every single phasor, after a common factor of modulus 1 (the programs may count the phase from another moment)
    d0, d1 = Z - Z.mean(1, keepdims=True), run - run.mean(1, keepdims=True)
    k = np.vdot(d0, d1) / np.vdot(d0, d0)
    left = math.sqrt((np.abs(d1 - k * d0) ** 2).sum() / (np.abs(d1) ** 2).sum())
    x = chk[s["contact"], s["J"]]
    out.append(dict(contact=s["contact"], J=s["J"], run=r, linear_same_seeds=a, linear_all_seeds=x["source_linear"], factor=[abs(k), float(np.degrees(np.angle(k)))], left_over=left))
    print("%-11s J %.5f: run %.4f | linear cell, same seeds %.4f (run over it %.3f) | linear, mean over all seeds %s | phasor by phasor: factor %.3f at %+.1f deg, rest %.1f %%" % (
        s["contact"], s["J"], r, a, r / a, "-" if x["source_linear"] is None else "%.4f" % x["source_linear"], abs(k), np.degrees(np.angle(k)), 100 * left), flush=True)
json.dump(dict(note="meaning: clock_noise2_seeds.py", rows=out), open(os.path.join(HERE, "clock_noise2_seeds.json"), "w"), indent=1)
