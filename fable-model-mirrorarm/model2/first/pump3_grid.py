# -*- coding: utf-8 -*-
"""Test of the tools for stage B: run B's cell on twice the cells (664, 1600 steps per half period) against pump3_test.json (332, 800).  Written 24 December 2026.  Only through with_gpu.py.  writes pump3_grid.json"""
import json
import os
import time

import cell3 as M
import pump3

c0, row, d = pump3.pumped("run_B"); c = M.Cell("mirror", c0.lengths, c0.stack, N=2 * c0.N); out = []; t = time.time()
for law, sc in (("M", (0.9, 1.0)), ("G", (1.0,))):
    o = pump3.one_slot(c, [row(s) for s in sc], law, npp=1600)
    for s, y in zip(sc, o):
        out.append(dict(cell="run_B", cells=c.N, law=law, scale=s, floquet=pump3.floquet(c, row(s), law, npp=1600), one_slot=y)); print(json.dumps(out[-1]), flush=True)
json.dump(out, open(os.path.join(M.HERE, "pump3_grid.json"), "w"), indent=1); print("%.0f s" % (time.time() - t))
