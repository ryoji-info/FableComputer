# -*- coding: utf-8 -*-
"""Stage B, part B1: do the law M numbers of Part VI's published cell hang on the form of the pressure force (b_consv.py)?  Written 24 December 2026.  Only through common\\with_gpu.py.
The sets P6N-M and P6D-M once more with the momentum-conserving force: noise-free pair on 99 and 198 cells; 8 tuning and 64 test pairs with the same seeds and settings as in B1.  Rows in b_rows_consv\\ (not for the recount), counts in b_consv_b1.json."""
import json
import os
import sys
import time

import numpy as np

sys.argv = sys.argv[:1]
import b_consv                                                          # changes the card's program in memory
import b_rows as R1
import card3
import cell3 as M
import rows3 as R
from arms3 import BITS, RC
from cell3 import HERE

R1.ROWS = os.path.join(HERE, "b_rows_consv"); os.makedirs(R1.ROWS, exist_ok=True); out = []
for name in ("P6N-M", "P6D-M"):
    s = R1.BY[name]; j = list(RC.TR).index(R1.KNOWN[s.design]["read_end"]); e = dict(set=name, noise_free=[])
    for k in (1, 2):
        job = M.Job(s.cell(k), [s.plain(BITS[a]) for a in "AB"], "M", nslots=R1.NS, npp=400 * k, dec=2 * k); r = card3.run(job); x = R1.pair_numbers(r["Z"], r["Y"], r["umax"], r["hmin"], j); e["noise_free"].append(dict(cells=job.cell.N, **x)); y = x["read_1.5"]
        print("%s, noise-free, %d cells, read end %g: sizes %.4f, %.4f; angle %.1f; wave %.4f; speed %.4f; lowest density %.4f" % (name, job.cell.N, x["read_end"], *y["sizes"], y["angle_deg"], y["wave_unequal"], x["speed"], x["density_min"]), flush=True)
    R1.run([name]); D = R1.results("tune_%s.json" % name); b = R.one_clock(s, s.clock, D); T = R1.results("test_%s_c%.3f.json" % (name, s.clock)); t = R1.tests(s, T, b, "n1"); e.update(clock=b, test=t); out.append(e)
    print("%s with noise: read end %g, wave %.4f, F tuning %s, F test %s, wrong %s, rows lost %d, lowest right %s, speed %.4f, density %.4f" % (name, b["read_end"], b["wave_unequal"], R.t3(b["F"]), R.t3(t["F"]), R.t3(t["wrong"], "%d"), t["rows_lost"], R.t3(t["lowest_right"], "%.3f"), t["speed_with_noise"], t["density_min_with_noise"]), flush=True)
    json.dump(dict(what="B1, law M, momentum-conserving force", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=out), open(os.path.join(HERE, "b_consv_b1.json"), "w", encoding="utf-8"), indent=1)
