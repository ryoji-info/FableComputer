# -*- coding: utf-8 -*-
"""Test 3: the harmonic-balance program.  (a) free waves without pump against the exact values (step of K made narrow); (b) run B's cell with the pump, step of K over 20 nm."""
import sys
import time
from exactlin import *
from hbs import *

CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0)])
M5 = dict(stack=(5, 5, 5), len=MAIN, form="V", dr=[("So", 2, 0.05, 0.0)])
print("exact:", [free(dict(dict(lev={}), **r), 1.0) for r in (M5, CB)])
for N, kw, near in ((48, 10, 3.0), (72, 10, 2.0), (72, 5, 1.5), (96, 2.5, 1.0)):
    for r in (M5, CB):
        t = time.time()
        c = Closed(dict(r, kw=kw), N=N, near=near, Nt=5)
        c.Y = np.stack([np.repeat(c.hs[:, None], 5, 1), np.zeros((N, 5)), np.zeros((N, 5))])
        c.row["dr"] = []
        w = c.odd_rate(Nt=8)
        print("N %d kw %.1f: rates %s  (%.2f s, gmres %s)" % (N, kw, [(round(a, 5), round(b, 2)) for a, b in w[:3]], time.time() - t, c.its[:2]), flush=True)
for N, Nt, kw, near in ((64, 11, 20, 3.0), (84, 15, 20, 2.5), (84, 15, 10, 2.0)):
    t = time.time()
    c, Y = pumped(dict(CB, kw=kw), N=N, Nt=Nt, near=near, log=N == 64)
    t1 = time.time() - t
    if Y is None:
        print("N %d: no steady state (%.1f s)" % (N, t1)); continue
    w = c.odd_rate()
    print("run B, N %d Nt %d kw %g: rates %s speed %.4f at %.0f nm, lowest density %.3f, tails %.1e %.1e  | %.1f s + %.1f s, gmres %s" % (N, Nt, kw, [(round(a, 4), round(b, 1)) for a, b in w[:3]], *c.speed(), *c.tail(), t1, time.time() - t - t1, c.its[:3]), flush=True)
