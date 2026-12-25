# -*- coding: utf-8 -*-
"""Growth rate per ps of a small odd wave under a steady pump, both programs, with a mean over many periods and a look at whether the wave is held in step by the pump.
usage: e1_rates.py <out name> <cells: B | W | FIXED | FREE | json file> [<name in the file> ...] [scales=0,0.8,0.9,1] [nper=60] [last=45] [tps=0.85] [law=G] [round=0] [n2=84] [m1=3] [f=1.0] [sm=0.2]
In step: the phase of the wave at the wall moves by less than 0.5 degree per period and the rate changes by less than 0.02 over the averaged periods."""
from gtools import *

opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
only = [a for a in sys.argv[3:] if "=" not in a]
KNOWN = {"B": RUN_B, "W": CELL_W, "FIXED": FIXED, "FREE": FREE}
if sys.argv[2] in KNOWN:
    cells = {sys.argv[2]: KNOWN[sys.argv[2]]}
else:
    d = json.load(open(os.path.join(HERE, sys.argv[2])))
    cells = {b["island"]: b["cell"] for b in d["best"]} if "best" in d else {k: v.get("cell", v) for k, v in d.items()}
    cells = {k: v for k, v in cells.items() if not only or k in only}
S = tuple(float(v) for v in opt.get("scales", "0,0.8,0.9,1").split(","))
T = [float(v) for v in opt.get("tps", "0.85").split(",")]
law, nper, last, f0 = opt.get("law", "G"), int(opt.get("nper", 60)), int(opt.get("last", 45)), F0 * float(opt.get("f", 1.0))
n2, m1, sm = int(opt.get("n2", 84)), int(opt.get("m1", 3)), float(opt.get("sm", 0.2))
rnd = int(opt.get("round", 0))
r_ = (lambda v, k: round(float(v), k)) if rnd else (lambda v, k: float(v))
t0, out = time.time(), []
G.SMOOTH = sm
for k, c in cells.items():
    c = dict(stack=tuple(r_(v, 1) for v in c["stack"]), len=tuple(r_(v, 1) for v in c["len"]), lev={q: r_(v, 3) for q, v in c["lev"].items() if abs(v) > 1e-9}, pump=[(p[0], int(p[1]), r_(p[2], 3), r_(p[3], 0)) for p in c["pump"]])
    print("%s: %s" % (k, json.dumps(c)), flush=True)
    for tps in T:
        rows = [row_of(c, s, "cw", tps) for s in S]
        for tag, r in (("first, %d cells" % (21 * m1), lambda: grow1(rows, m1, nper=nper, last=last, law=law, f0=f0)), ("second, %d cells" % n2, lambda: grow2(rows, n=n2, nper=nper, last=last, law=law, f0=f0, sm=sm))):
            r = r()
            out.append(dict(cell_name=k, cell=c, tps=tps, law=law, f_THz=f0 / F0, program=tag, scales=S, averaged_periods=last, periods=nper, rate_per_period=[x["rate"] for x in r], rate_per_ps=[per_ps(x["rate"], f0) for x in r], speed=[x["u"] for x in r], density=[x["hminrun"] for x in r], turn_per_period_deg=[x["lock"] for x in r], spread=[x["spread"] for x in r], lost=[bool(x["dead"]) for x in r]))
            print("%-8s %.2f ps law %s f %.1f THz, %-16s | %s | %.0f s" % (k, tps, law, f0 / F0, tag, "  ".join("x%g: %+.4f per ps (speed %.3f, density %.2f, %s)" % (s, per_ps(x["rate"], f0), x["u"], x["hminrun"], "LOST" if x["dead"] else "in step" if abs(x["lock"]) < 0.5 and x["spread"] < 0.02 else "turns %.1f deg, spread %.2f" % (x["lock"], x["spread"])) for s, x in zip(S, r)), time.time() - t0), flush=True)
            dump(out, "e1_rates_%s.json" % sys.argv[1])
