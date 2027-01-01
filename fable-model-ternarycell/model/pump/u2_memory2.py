# -*- coding: utf-8 -*-
"""u2_memory2.py (lane pump, U2 b): u2_memory.py again with a fine grid of seeds (+-0.01 to +-200 uA, 40 per decade) and shorter pauses, because every offset there lay below its step of 1 uA.  No noise, my integrator.
offset > 0 after a plus means: the pair tends to turn away from its last decision; < 0: it tends to repeat it.  written: u2_memory2.json, printed: u2_memory2.out"""
import json, math, os, time
import numpy as np
import pumplib as pl
import seqlib as sq
HERE = os.path.dirname(os.path.abspath(__file__))
g = np.logspace(-2, math.log10(200), 170)
S2 = np.concatenate([-g[::-1], [0.0], g]) * 1e-3
rows = []
T0 = time.time()
for V, p, E, T in ((0.94, 0.25, 3.0, 14.49), (0.94, 0.25, 1.5, 14.49), (0.94, 0.40, 1.5, 28.98)):
    ph = pl.linear(pl.case(V=V, p=p, E=E, tc=5.0, tr=5.0 + E / 2 + 6.0), B=800, eps=1e-4)["phi0_deg"]
    u = np.exp(1j * math.radians(ph))
    for off in (1.0, 1.5, 2.0, 2.5, 3.0, 3.62, 4.5):
        c = sq.seq_case(V=V, p=p, E=E, Eoff=E, off=off, T=T)
        ax = sq.axis_seq(c, ph)
        z = sq.run_seq(c, np.stack([np.full(len(S2), 0.2), S2]) * u, noise=0.0)
        a = (z[1] * np.conj(ax[1])).real
        f = np.where((a[:-1] < 0) & (a[1:] >= 0))[0]
        val = float(0.5 * (S2[f[0]] + S2[f[0] + 1]) * 1e3) if len(f) == 1 else ("always repeats" if a[0] > 0 else "no single turn")
        rows.append(dict(V=V, pump=p, edge=E, T=T, off=off, offset_uA=val, level_mV=float(np.abs(z[1]).max() * 1e3)))
        print("%.2f V %2.0f %%, edges %.1f ps, T %.2f ps, off for %.2f ps: after a plus the next decision turns at %s uA ; %.0f s" % (V, 100 * p, E, T, off, val if isinstance(val, str) else "%.3f" % val, time.time() - T0), flush=True)
json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u2_memory2.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))