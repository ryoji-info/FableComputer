# -*- coding: utf-8 -*-
"""Check of cells found by a search (or given cells): both programs, finer grids, double precision.
For every cell: the growth rate of a small odd wave under the steady pump at the voltages x 0, 0.8, 0.9, 1.0, 1.1, on 63 and 126 cells (second program) and 63 cells (first program);
one slot from rest: output per input without load and with the next gate as load, both programs, 63 cells, and the first program on 105 cells.
usage: e1_check.py <out name> <friction ps or 0 = as in the file> <file | B | W | FIXED | FREE> [<island> ...] [quick=0]"""
import time

from gtools import *

name, tps, src = sys.argv[1], float(sys.argv[2]), sys.argv[3]
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
want = [a for a in sys.argv[4:] if "=" not in a]
KNOWN = {"B": RUN_B, "W": CELL_W, "FIXED": FIXED, "FREE": FREE}
if src in KNOWN:
    cells = {src: KNOWN[src]}
else:
    d = json.load(open(os.path.join(HERE, src)))
    cells = {b["island"]: b["cell"] for b in d["best"] if not want or b["island"] in want}
law, quick = opt.get("law", "G"), int(opt.get("quick", 0))
f0 = F0 * float(opt.get("f", 1.0))
t0, out = time.time(), {}
S = (0.0, 0.8, 0.9, 1.0, 1.1)
for k, c in cells.items():
    c = {q: (tuple(v) if q in ("stack", "len") else v) for q, v in c.items()}
    c["pump"] = [tuple(p[:4]) for p in c["pump"]]
    if tps:
        c["tau"] = TAU * tps / 0.85
    rec = out[k] = dict(cell=c, scales=S)
    rows = [row_of(c, s) for s in S]
    rec["rate_second_63"] = grow2(rows, n=63, nper=int(opt.get('nper', 30)), last=int(opt.get('last', 15)), law=law, f0=f0)
    rec["rate_first_63"] = grow1(rows, 3, nper=int(opt.get('nper', 30)), last=int(opt.get('last', 15)), law=law, f0=f0)
    print("%s | stack %s, len %s, lev %s, pump %s, tau %.2f ps | %.0f s" % (k, np.round(c["stack"], 2), np.round(c["len"], 1), {a: round(b, 3) for a, b in c.get("lev", {}).items()}, [(e, round(a, 4), round(p, 1)) for e, _, a, p in c["pump"]], c.get("tau", TAU) / TAU * 0.85, time.time() - t0))
    say = lambda tag, r: print("   rate %-22s %s | speed %s | density %s" % (tag, " ".join("%+.4f" % x["rate"] for x in r), " ".join("%.3f" % x["u"] for x in r), " ".join("%.2f" % x["hminrun"] for x in r)) + " | %s" % " ".join("locked" if abs(x["lock"]) < 0.5 and x["spread"] < 0.02 else "turns %.1f deg (spread %.2f)" % (x["lock"], x["spread"]) for x in r), flush=True)
    say("second, 63 cells", rec["rate_second_63"]), say("first, 63 cells", rec["rate_first_63"])
    if not quick:
        rec["rate_second_126"] = grow2(rows, n=126, nper=int(opt.get('nper', 30)), last=int(opt.get('last', 15)), law=law, f0=f0)
        rec["rate_second_126_sm05"] = grow2(rows[3:4], n=126, nper=int(opt.get('nper', 30)), last=int(opt.get('last', 15)), law=law, f0=f0, sm=0.05)
        say("second, 126 cells", rec["rate_second_126"]), say("second, 126, sm 0.05", rec["rate_second_126_sm05"])
    if f0 == F0:
        for load in (0.0, 1.0):
            a = slot1([c], S, v=0.002, m=3, load=load, law=law)[0]
            b = slot2([c], S, n=63, load=load, law=law)[0]
            rec["slot_load%g" % load] = dict(first_63=a, second_63=b)
            txt = lambda r: " ".join("%.2f/%.2f (%.3f, %.2f)" % (x["gain"], x["worst"], x["speed"], x["hmin"]) for x in r)
            print("   one slot, load %g: first %s\n                     second %s" % (load, txt(a), txt(b)), flush=True)
            if not quick:
                q = slot1([c], (0.0, 1.0), v=0.002, m=5, load=load, law=law)[0]
                rec["slot_load%g" % load]["first_105"] = q
                print("                     first, 105 cells, x 0 and 1: %s" % txt(q), flush=True)
    dump(out, "e1_check_%s.json" % name)
print("%.0f s" % (time.time() - t0))
