# -*- coding: utf-8 -*-
"""Second sitting: best rows of the searches with a middle that keeps the head, on fine grids.  half.py with n equal cells (as the search: 84 and 121 for cells longer than 430 nm), double precision, normal time step; cell.py on its own grid (8 m, 5 m, 8 m cells in
the three stretches).  Exact head relation in both (exacthead.py).   usage: s52_verify_fine.py <n,n,..> <m,m,..> <out name> <search3 file> [<island,island>]"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exacthead import half, pair_rates
import torch
from s20_verify import quarter

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
f = lambda r: ("chokes" if r.get("choked") else "fails") if r["dead"] else "%+.3f (speed %.2f, M^2 %.2f, spread %.2f)" % (r["rate"], r["urun"], r["M2"], r["spread"])
ns, ms, name, fn = [int(v) for v in sys.argv[1].split(",") if v], [int(v) for v in sys.argv[2].split(",") if v], sys.argv[3], sys.argv[4]
isl = sys.argv[5].split(",") if len(sys.argv) > 5 else None
tic, out = time.time(), []
for b in json.load(open(os.path.join(HERE, fn)))["best"]:
    if isl and not any(b["island"].startswith(i) for i in isl):
        continue
    w, o = b["row"], dict(file=fn, island=b["island"], row=b["row"], search=b["result"])
    out.append(o)
    print("%s generation %d: search %+.3f, half length %.0f nm" % (b["island"], b["gen"], b["result"]["rate"], sum(w["len"])), flush=True)
    for n in ns:
        o["half_n%d" % n] = r = half.rates([w], nper=18, last=4, n=n)[0]
        print("   half.py %3d equal cells: %s | %.0f s" % (n, f(r), time.time() - tic), flush=True)
    for m in ms:
        o["cell_m%d" % m] = r = pair_rates([quarter(w)], m, nper=18, last=4)[0]
        print("   cell.py %3d cells: %s | %.0f s" % (21 * m, f(r), time.time() - tic), flush=True)
    json.dump(out, open(os.path.join(HERE, "s52_%s.json" % name), "w"), indent=0)
