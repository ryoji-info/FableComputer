# -*- coding: utf-8 -*-
"""u2_memory.py (lane pump, U2 b): what a pair remembers of its last decision when it decides again after a short pause.  In-model, one program; no noise.
First decision forced by a seed of +0.2 mA; the second decision gets seeds from -120 to +120 uA in steps of 1 uA.  The seed at which the second decision turns is the offset that the memory stands for.
Swept: the pause 'off' and the edges, supply 0.94 V, pumps of 25, 30, 40 % ; m = 1 (for a smaller pair the offset is divided by m, the noise by the root of m).
Test: one line again with Part IV's integrator.
written: u2_memory.json, printed: u2_memory.out"""
import json
import math
import os
import time

import numpy as np

import pumplib as pl
import seqlib as sq

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
rows = []
S2 = np.arange(-120, 121, 1.0) * 1e-3


def one(eng="fast", **k):
    c = sq.seq_case(**k)
    ph = pl.linear(pl.case(V=c["V"], p=c["p"], E=c["E"], tc=5.0, tr=5.0 + c["E"] / 2 + 6.0), B=800, eps=1e-4)["phi0_deg"]
    u = np.exp(1j * math.radians(ph))
    ax = sq.axis_seq(c, ph, engine=eng)
    out = {}
    for s1 in (0.2, -0.2):
        S = np.stack([np.full(len(S2), s1), S2]) * u
        z = sq.run_seq(c, S, noise=0.0, engine=eng)
        g = (z[1] * np.conj(ax[1])).real
        first = (z[0] * np.conj(ax[0])).real
        flip = np.where((g[:-1] < 0) & (g[1:] >= 0))[0]
        out["after +" if s1 > 0 else "after -"] = float(S2[flip[0]] * 1e3 + 0.5) if len(flip) == 1 else (None if len(flip) else (float("-inf") if g[0] > 0 else float("inf")))
        out["level_mV"] = float(np.abs(z[1]).max() * 1e3)
    r = dict(engine=eng, V=c["V"], pump=c["p"], edge=c["E"], fall=c["Eoff"], off=c["off"], T=c["T"], phi0_deg=ph, **out)
    rows.append(r)
    print("%-4s %.2f V %2.0f %%, edges %.2f and %.2f ps, off for %.2f of %.2f ps: the second decision turns at %s uA after a plus, %s uA after a minus ; level %.0f mV ; %.0f s" % (eng, c["V"], 100 * c["p"], c["E"], c["Eoff"], c["off"], c["T"], out["after +"], out["after -"], out["level_mV"], time.time() - T0), flush=True)
    json.dump(dict(what=__doc__.split("\n")[0], rows=rows), open(os.path.join(HERE, "u2_memory.json"), "w"), indent=1)


for E, Eo in ((3.0, 3.0), (1.5, 1.5)):
    for off in (3.0, 3.62, 4.5, 5.5, 6.5):
        one(E=E, Eoff=Eo, off=off)
one("p4", E=3.0, Eoff=3.0, off=3.62)
one("p4", E=1.5, Eoff=1.5, off=4.5)
for p in (0.30, 0.40):
    for off in (3.62, 5.5):
        one(E=1.5, Eoff=1.5, off=off, p=p, T=14.49 if p < 0.4 else 28.98)
# twice the slot: the same pause
one(E=6.0, Eoff=3.0, off=4.5, tr0=4.0, T=28.98)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
