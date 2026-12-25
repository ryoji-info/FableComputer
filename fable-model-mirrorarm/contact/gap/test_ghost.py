# -*- coding: utf-8 -*-
"""Quick tests of gap_second.py before the long runs: (1) all switches as published against the package's own engine, bit for bit over a short run;
(2) the ghost-cell rows with one condition stay finite over one slot.  Processor, about two minutes."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
import gap_second as S
torch.set_num_threads(2)
C = S.C

ncell, T = 120, 62.0
pub = [C.row(s, c, f, nslot=2) for _, f, c, s in S.STATES]
a = S.R3.R3Engine(pub, dev="cpu", ncell=ncell); ra = a.run(T)
v = [dict(place="outside", number="two", drain="outside", ghostq="speed"), dict(place="outside", number="one", drain="outside", ghostq="speed"), dict(place="outside", number="one", drain="outside", ghostq="waves"),
     dict(place="outside", number="one", drain="end", ghostq="speed"), dict(place="mirror", number="two", drain="outside", ghostq="speed"), dict(place="mirror", number="one", drain="outside", ghostq="speed")]
rows = [dict(C.row(s, c, f, nslot=2), **x) for x in v for _, f, c, s in S.STATES]
t0 = time.time(); b = S.GhostEngine(rows, dev="cpu", ncell=ncell); rb = b.run(T)
print("m", a.m, b.m, "seconds", round(time.time() - t0))
n = len(pub)
print("all switches as published against the package's engine: largest difference of the drain density %.1e, of a speed %.1e, of the final state %.1e" % (
    np.abs(ra["y"] - rb["y"][:n]).max(), np.abs(ra["um"] - rb["um"][:n]).max(), float((a.h - b.h[:n]).abs().max())))
for i, x in enumerate(v):
    for k, s in enumerate(S.STATES):
        j = i * n + k
        z = S.R3.slot_phasors(rb["t"][j], rb["y"][j], 1, [38.864], S.P.SLOT)[0][0]; z0 = S.R3.slot_phasors(ra["t"][k], ra["y"][k], 1, [38.864], S.P.SLOT)[0][0]
        print("%-8s %-4s %-8s %-6s %-14s bad %s  size %.4f (published %.4f)  largest speed %.4f (%.4f)" % (x["place"], x["number"], x["drain"], x["ghostq"], s[0], rb["bad"][j], abs(z), abs(z0), rb["um"][j].max(), ra["um"][k].max()))
