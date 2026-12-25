# -*- coding: utf-8 -*-
"""Second sitting.  Third part of the test of the wired rows.  gw_test2 took the mean over the periods 21 to 60 of a ring that is never scaled back.  A wave that decays with 0.7 per period is then below the rounding of the numbers (1e-16) after about 40 periods,
so the means of 'no pump' (-0.358) and 'start T' (-0.348) are wrong (too small a decay).  Here the same two rings once more, mean over the periods 5 to 24.  Adds the result to gwired2_test.json"""
from e1c_wired import *
from gfast import counts_of

s = json.load(open(os.path.join(HERE, "cells_wired_start.json"), encoding="utf-8"))
d = json.load(open(os.path.join(HERE, "gwired2_test.json"), encoding="utf-8"))
t0, out = time.time(), []
for nm, q, sc in (("start Si, no pump", s["Si"], 0.0), ("start T", s["T"], 1.0)):
    r = ring_rates([ring_rows(dict({k: v for k, v in q.items() if k in ("stack", "len", "lev", "pump")}, zeta=q["zeta"]), 2, True, sc, tau=TAU)], tuple(counts_of(q["len"], 63)), 24, 20, 0.05, law="G")[0]
    y = [x["second_program"] for x in d["against_the_ring"] if x["case"] == nm and x["cells"] == 63][0]
    out.append(dict(case=nm, first_program_ring_63_cells_mean_of_periods_5_to_24=r, second_program_rate=y["rate"], second_program_speed=y["last_speed"]))
    print("%-20s first program, ring of two, mean over the periods 5 to 24: %+.4f (spread %.2f, speed %.3f, density %.2f) | second program %+.4f (speed %.3f, density %.2f) | %.0f s" % (nm, r["rate"], r["spread"], r["last_speed"], r["hmin"], y["rate"], y["last_speed"], y["hmin"], time.time() - t0), flush=True)
d["against_the_ring_short"] = out
d["note"] = "first_program_ring_63_cells for 'no pump' and 'start T' in against_the_ring is a mean over the periods 21 to 60 and ends in the rounding error; use against_the_ring_short for them"
dump(d, "gwired2_test.json")
