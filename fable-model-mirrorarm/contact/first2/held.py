# -*- coding: utf-8 -*-
"""Held bit states, as control/source_closure.py of Part VI's package holds them, with the source end of contact_first.py.
Copy of first/held.py (morning); the only change: the row key law (exponent of the contact law, see contact_first.py) is passed on.

run_held(rows, N, ...): rows = list of dict(J, A, s [level of the source-side gate], R, form); returns the drain phasors of every slot at the five read
ends, the largest fluid speed of each row and the time used.  cont=True: the clock stays on from the first slot to the end instead of the slot window."""
import math
import time

import numpy as np

import contact_first as C

TR5 = [38.864, 42.864, 46.864, 50.864, 54.864]
TSET = 150.0


def run_held(rows, N=99, nsl=3, ends="wave", graph=False, cont=False, Tset=TSET, hook=None, noise=None, keep=False, cell="G1", npp=None):
    E, G, L = C.E, C.G, C.L
    B = len(rows)
    npp = npp or 400 * (N + 1) // 100
    A = np.array([r.get("A", 0.0) for r in rows], float)

    def gsw(t):
        if cont:
            x = np.clip((t - Tset) / 4.0, 0, 1); w = 0.5 * (1 - np.cos(np.pi * x))
        else:
            w, _ = E.window(t - Tset, nsl, S=E.SLOT, edge=4.0)
        g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = A[None] * w[:, None] * np.sin(E.W0 * t)[:, None]
        return g
    kw = {}
    if ends != "package":                                      # "package": the class of the package itself, untouched
        kw = dict(R=[r.get("R", 0.0) for r in rows], law=[r.get("law", 0.0) for r in rows], form=[r.get("form", "density") for r in rows], ends=ends, graph=graph)
    cls = C.BASE if ends == "package" else C.CSim
    sim = cls(N, npp, [cell] * B, J=[r["J"] for r in rows], sig0=np.array([[[r.get("s", 0.0), 0.0]] for r in rows]), gsw=gsw if A.any() else None, C=1, visc=True,
              dec=max(1, npp // 150), yref=True, inp=noise, **L.mat([r.get("visc", True) for r in rows], B), **kw)
    sim.hook = hook
    t0 = time.time()
    sim.run(int(math.ceil((Tset + nsl * E.SLOT + 1.0) / sim.dt)))
    t, y = sim.series()
    Z = np.array([[L.ph(t, y[:, :, 0], E.W0, Tset + j * E.SLOT + tr, 1) for j in range(nsl)] for tr in TR5])      # (read end, slot, row)
    out = dict(Z=np.moveaxis(Z, 2, 0), umax=sim.umax_np()[:, 0], dead=sim.dead.copy(), seconds=time.time() - t0)     # Z: (row, read end, slot)
    if keep:
        out.update(sim=sim, t=t, y=y[:, :, 0])
    return out
