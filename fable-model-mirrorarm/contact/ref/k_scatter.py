# -*- coding: utf-8 -*-
"""How much a k measured from 8 rows of 17 slots per bit level scatters by chance (linear model, no run; reference subagent, 23 December 2026).
A row's noise is a set of 64 tones as in third.py's tone_table (one tone in each of 64 equal bins of f0 (1 +- 0.25), random phases).  In the linear cell each tone f gives the phasor over the period that ends
at t:  Z(t) = A/8 [Y(f) e^{i(w-w0)t} e^{i p} sinc-part(+) - conj(...) sinc-part(-)].  400 repeats of the whole measurement; read at one end (42.864) and at all five."""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lin_cell import *
READS, SLOT = np.array([38.864, 42.864, 46.864, 50.864, 54.864]), 58.58
fg = np.linspace(0.75, 1.25, 41)
rng = np.random.default_rng(1)
out = []
for R in (0.0, 57.2, 200.0):
    yg = {s: np.array([Cell_.answer(1j*W0*x, [R/ZU], "half")[0][0, 1] for x in fg]) for s in (-0.20, 0.40) for Cell_ in [Cell(s, 0.0)]}
    t = (np.arange(1, 17)[:, None] * SLOT + READS[None]).ravel()
    est1, est5 = [], []
    for rep in range(400):
        m1, m5 = 0.0, 0.0
        for s in (-0.20, 0.40):
            for row in range(8):
                x = 0.75 + 0.5 * (np.arange(64) + rng.random(64)) / 64
                ph = rng.random(64) * 2 * np.pi
                Y = (np.interp(x, fg, yg[s].real) + 1j*np.interp(x, fg, yg[s].imag)) * np.exp(1j*ph) / 8
                # y(t) = Im(sum Y e^{i w t});  Z(t) = (2i/T0) int_{t-T0}^t y e^{-i w0 t'} dt'
                E = lambda a: np.exp(1j*a*W0*(t[:, None] - T0/2)) * np.sinc(a)
                Z = (E(x[None] - 1) @ Y[:, None])[:, 0] - (E(-(x[None] + 1)) @ np.conj(Y)[:, None])[:, 0]
                Z = Z.reshape(16, 5)
                m5 += np.mean(np.abs(Z)**2)/2/16
                m1 += np.mean(np.abs(Z[:, 1])**2)/2/16
        est1.append(np.sqrt(m1)); est5.append(np.sqrt(m5))
    e1, e5 = np.array(est1), np.array(est5)
    out.append(dict(R=R, k_mean_one=float(np.sqrt(np.mean(e1**2))), scatter_one=float(e1.std()/e1.mean()), k_mean_five=float(np.sqrt(np.mean(e5**2))), scatter_five=float(e5.std()/e5.mean())))
    print("R %5.1f: k, both bits: mean over 400 measurements %.4f (one read end), %.4f (five); scatter of one measurement %.1f %% with one read end per slot, %.1f %% with all five" % (R, out[-1]["k_mean_one"], out[-1]["k_mean_five"], 100*out[-1]["scatter_one"], 100*out[-1]["scatter_five"]))
json.dump(out, open(os.path.join(HERE, "k_scatter.json"), "w"), indent=1)
