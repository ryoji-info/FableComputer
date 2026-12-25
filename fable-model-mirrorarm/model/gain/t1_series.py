# -*- coding: utf-8 -*-
"""look at the raw series of the odd wave in the pumped mirrored cell: is the fit window above rounding, and does the pump act on the odd wave at all?"""
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import *

torch.set_num_threads(1)
ps = [0.0, 0.02, 0.05, 0.08, 0.13]
for seed in (1e-6, 1e-3):
    rows = [dict(stack=(5, 5, 5), len=MAIN, form="V", seed=seed, dr=[("Si", 2, p, 0.0, "cw"), ("So", 2, -p, 0.0, "cw")]) for p in ps]
    c = Run("mirror", rows, 3, envs={"cw": cw(8.0)})
    r = c.go(30)
    print("seed", seed, "  log10 of the odd 1-THz wave at the ends, by period; free decay would be %.3f per period in log10" % (0.1887 * 4.0428 / math.log(10)))
    for i, p in enumerate(ps):
        print("p %.2f" % p, " ".join("%6.2f" % math.log10(max(1e-99, abs(z))) for z in r["odd"][1][:, i]))
    print("   even 2-THz at centre:", " ".join("%.3f" % abs(z) for z in r["Z"]["C"][2][-1]), "  even 2-THz at ends:", " ".join("%.3f" % abs(z) for z in r["even"][2][-1]))
    print("   odd content of other harmonics, last period: 0: %s | 2: %s" % (" ".join("%.1e" % abs(z) for z in r["odd"][0][-1]), " ".join("%.1e" % abs(z) for z in r["odd"][2][-1])))
