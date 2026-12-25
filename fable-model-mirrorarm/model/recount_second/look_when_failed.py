# -*- coding: utf-8 -*-
"""Step 4, failed rows: is the clock on when they fail, and in which slot and bit?  Also the stretches of the mirrored arm M0 (driver's module), to name the place of the bad cells."""
import os, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, os.path.join(H, "..", "second"))
import rowsio as IO, reader as R, cell2 as M
S = M.SLOT; F = [r for r in IO.load_all() if r["failed"]]; print("failed rows", len(F), "  slot length", S, "  clock window: 0 to", M.SPAN, "of each slot, edges", M.EDGE)
import inspect
c = collections.OrderedDict()
for r in F:
    t = r["failed_at"]; k = int(t // S); ph = t - k * S; b = (R.A if r["arm"] == "A" else R.B)[k]; x = c.setdefault(r["set"], []); x.append((ph, k, int(b)))
for s, x in c.items():
    on = sum(0 <= p < M.SPAN for p, _, _ in x); print("%-7s %3d failed; clock on in %3d; phase in the slot %.2f to %.2f; bit 0 / 1: %d / %d; warm-up slot %d" % (s, len(x), on, min(p for p, _, _ in x), max(p for p, _, _ in x), sum(b == 0 for _, _, b in x), sum(b == 1 for _, _, b in x), sum(k == 0 for _, k, _ in x)))
g = M.mirror(480); print("M0: length", g.length, "nm;  source of its stretches:"); print(inspect.getsource(M.mirror)); print(inspect.getsource(M.quarter)); print("MAIN", M.MAIN)
