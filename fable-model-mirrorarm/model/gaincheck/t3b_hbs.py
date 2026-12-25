# -*- coding: utf-8 -*-
"""Test 3b: run B's cell with the harmonic-balance program at rising voltage."""
import sys
import time
from hbs import *

CB = dict(stack=(28, 6, 50), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, form="V", dr=[("So", 2, 0.3512137769964725, 0.0)])
for N, Nt, kw, near in ((64, 17, 20, 3.0),):
    c = Closed(dict(CB, kw=kw), N=N, Nt=Nt, near=near)
    Y, Y0, s0 = None, None, 0
    for s in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1.0):
        t = time.time()
        c, Y = pumped(None, scale=s, steps=(1.0,) if Y0 is not None else (1.0,), cell=c) if False else (c, c.solve(s, Y0))
        if Y is None:
            print("scale %.2f: no state" % s); break
        w = c.odd_rate()
        print("N %d Nt %d scale %.2f: rates %s speed %.4f at %.0f nm, lowest density %.3f, tails space %.1e time %.1e | %.1f s gmres %s" % (N, Nt, s, [(round(a, 4), round(b, 1)) for a, b in w[:3]], *c.speed(), *c.tail(), time.time() - t, c.its[0]), flush=True)
        Y0 = Y
