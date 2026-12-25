# -*- coding: utf-8 -*-
"""Second sitting: run C of the report (simple cells for a 0.5-THz wave with the 1-THz clock as pump, s22_half.py, second program) once more with the first program (two quarter cells of cell.py that meet at a node).
2/2/2 x 1.9 and 5/5/5 x 2.0, density kept through R 10, 15, 20 and the whole head kept (R 0 and 15), clock on Si +p, So -p, form P, 24 periods, mean of the last 6.   usage: s34_runC_cell.py <m>"""
import json
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mid
from half import MAIN, PART5
from s12_headcheck import HeadPair

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
mid.Pair = HeadPair
m, t = int(sys.argv[1]), time.time()
ref = {(tuple(r["stack"]), r["name"]): r for r in json.load(open(os.path.join(HERE, "s22_half_m4.json")))}
cases = []
for st, ln, f, s in (((2, 2, 2), PART5, 1.9, "2/2/2 x 1.9"), ((5, 5, 5), MAIN, 2.0, "5/5/5 x 2.0")):
    L = tuple(f * v for v in ln)
    for R, hd, nm in ((10.0, (0.0, 0.0), "%s, density kept, R 10.0"), (15.0, (0.0, 0.0), "%s, density kept, R 15.0"), (20.0, (0.0, 0.0), "%s, density kept, R 20.0"), (0.0, (1.0, 1.0), "%s, head kept, R 0"), (15.0, (1.0, 1.0), "%s, head kept, R 15")):
        for p in (0.10, 0.15, 0.20, 0.25, 0.30):
            cases.append((nm % s, st, L, R, hd, p))
q = mid.grow_pair([dict(stack=st, len=L, form="P", src="both", Rm=R, head=hd, dr=[("S1", 1, p, 0.0, "cw"), ("S2", 1, -p, 0.0, "cw")]) for _, st, L, R, hd, p in cases], m, nper=24, last=6)
out = []
for (nm, st, L, R, hd, p), r in zip(cases, q):
    z = next((x for x in ref[(st, nm)]["scan"] if abs(x["p"] - p) < 1e-9), None) if (st, nm) in ref else None
    out.append(dict(name=nm, stack=st, R=R, head=hd, p=p, cell=r, half_m4=None if z is None else dict(rate=z["rate"], speed=z["urun"], dead=z["dead"])))
    print("%-34s p %.2f: cell.py %+.4f (speed %.3f)%s | half.py, 84 cells %s" % (nm, p, r["rate"], r["urun"], " DEAD" if r["dead"] else "", "-" if z is None else "%+.4f (%.3f)%s" % (z["rate"], z["urun"], " DEAD" if z["dead"] else "")), flush=True)
json.dump(out, open(os.path.join(HERE, "s34_runC_cell_m%d.json" % m), "w"), indent=0)
print("%.0f s" % (time.time() - t))
