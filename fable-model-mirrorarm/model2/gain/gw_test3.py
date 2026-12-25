# -*- coding: utf-8 -*-
"""Second sitting.  Second half of the test of the wired rows: the second program (half cell, multipliers) for the three rings that the first program finished in logs\\gw_test2.log (ring of two whole cells with one crossed link, 63 cells per half, mean over the last 40 of 60 periods).
The first half (no coupling: equal to ghalf.py's own load) is in the same log.  writes gwired2_test.json"""
import re

from gfast import *

s = json.load(open(os.path.join(HERE, "cells_wired_start.json"), encoding="utf-8"))
log = open(os.path.join(HERE, "logs", "gw_test2.log"), encoding="utf-8").read()
first = {m.group(1): float(m.group(2)) for m in re.finditer(r"first program: (.+?) ([+-]\d\.\d+), \d+ s", log)}
cases = [("start Si", s["Si"], 1.0), ("start Si, no pump", s["Si"], 0.0), ("start T", s["T"], 1.0)]
out, t0 = [], time.time()
for n in (42, 63):
    y = krylov(Row2([rows_of(dict(q, theta=90.0), sc) for _, q, sc in cases], n=n, sm=0.05, ramp=4.0), settle=26, K=12)
    for (nm, _, _), v in zip(cases, y):
        out.append(dict(case=nm, cells=n, first_program_ring_63_cells=first.get(nm), second_program=v))
        print("%-20s first program, ring of two: %+.4f | half cell, second program, %d cells: %+.4f, turn %.1f deg per period, residual %.0e, speed %.3f, density %.2f; next multipliers %s | %.0f s" % (nm, first.get(nm, float("nan")), n, v["rate"], v["turn"], v["residual"], v["last_speed"], v["hmin"],
              " ".join("%+.3f (turn %.0f)" % (math.log(max(abs(complex(a, b)), 1e-30)), math.degrees(math.atan2(b, a))) for a, b, _ in v["multipliers"][:4]), time.time() - t0), flush=True)
m = re.search(r"fields differ by ([^(]+)\(", log)
dump(dict(against_ghalf_load_without_coupling=[float(v) for v in m.group(1).split()], against_the_ring=out), "gwired2_test.json")
