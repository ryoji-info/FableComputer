# -*- coding: utf-8 -*-
"""Check: reflection of a small pulse at the source end of a uniform cell without loss, third program, against theory.
Wave impedance Z0 = m K / sqrt(K h) = sqrt(K) for the unshifted S stretch.  A pulse in the potential phi = m K (h - h_ref) that runs towards x = 0 meets phi = - Zs q there, so
     reflected / incoming = (Zs - Z0) / (Zs + Z0).
Length 4 units, pulse of Gaussian form (width 0.2 units, 115 nm) and size 1e-4, started in the middle.  The amplitude is read in two ways: the sum of the wave that runs back over the sum of the
wave that ran in, and the peaks.  Grid step as on 100 and 200 cells of the main cell.  Also with the standard smoothing off, and in the pressure form (without stress the same)."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3

K = 0.361032
c, LEN, X0, WID, EPS = np.sqrt(K), 4.0, 2.0, 0.2, 1e-4
ratios = (0.0, 0.2, 0.5, 1.0, 2.0, 5.0)
out = []


def start(xc, xf):
    g = lambda x: EPS * np.exp(-((x - X0) / WID) ** 2)
    return np.tile(g(xc), (len(ratios), 1)), np.tile(-c * g(xf), (len(ratios), 1))


for cells in (100, 200):
    N = int(round(LEN / (T3.L / cells)))
    for form, smooth in (("density", 0.2), ("pressure", 0.2), ("density", 0.0)):
        rows = [dict(J=0.0, A=0.0, sig=0.0, R=r * c * T3.ZU, form=form) for r in ratios]
        r = T3.run(rows, N, uniform=dict(L=LEN, K=K), tau=np.inf, nu0=0.0, init=start, tend=2 * X0 / c, t_start=0.0, smooth_=smooth, dt_factor=0.75)
        q = 0.5 * (r["q"][:, 1:] + r["q"][:, :-1])
        back, still = 0.5 * (r["h"] + q / c), 0.5 * (r["h"] - q / c)
        inc = EPS * np.exp(-((r["xc"] - X0) / WID) ** 2)
        for i, z in enumerate(ratios):
            th = (z - 1) / (z + 1)
            s = back[i].sum() / inc.sum()
            j = int(np.argmax(np.abs(back[i])))
            pk = back[i][j] / EPS                                    # Zs = Z0: what is left runs nowhere in particular, its largest value is taken as it is
            if abs(th) > 0 and 0 < j < N - 1:
                a, b, d = back[i][j - 1:j + 2]
                pk = (b - 0.125 * (a - d) ** 2 / (a - 2 * b + d)) / EPS
            out.append(dict(grid_step_as_cells=cells, form=form, smoothing=smooth, Zs_over_Z0=z, theory=th, by_sum=float(s), by_peak=float(pk), left_running=float(np.abs(still[i]).max() / EPS)))
            print("grid step as %3d cells, %-8s smoothing %.1f  Zs/Z0 %.1f: theory %+.5f, by the sum %+.5f (%+.1e), by the peak %+.5f (%+.1e)" % (cells, form, smooth, z, th, s, s - th, pk, pk - th), flush=True)
json.dump(out, open(os.path.join(HERE, "third_reflect.json"), "w"), indent=1)
print("steps per carrier period on the last grid %d; largest distance: by the sum %.1e, by the peak %.1e" % (int(round(T3.T0 / r["dt"])), max(abs(x["by_sum"] - x["theory"]) for x in out), max(abs(x["by_peak"] - x["theory"]) for x in out)))
