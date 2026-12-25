# -*- coding: utf-8 -*-
"""E1(a), addition: a mirrored cell found with its middle held through R ohm um (e1c_search4.py): the same cell with a real side contact of the plan's 1.2 (length lc, total resistance R, the leaving fluid takes its momentum with it, extra friction kappa), both programs.
Rate per carrier period of a small odd wave under the steady pump.
As e1a_side.py, and the cell may give its pump in form P (row key form).
usage: e1a_side2.py <out name> <cells file> <island> [R=57.2] [lc=50,150] [kappa=0,0.45] [scales=0.9,1] [m=3] [sm=0.05] [nper=20] [last=5] [law=G] [tps=0.85] [round=1] [hold=1] [first=1]"""
import time

from gtools import *

t0 = time.time()
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
name, cfile, isl = sys.argv[1], sys.argv[2], sys.argv[3]
fl = lambda k, d: [float(v) for v in opt.get(k, d).split(",")]
R, LC, KA, SC, TP = float(opt.get("R", 57.2)), fl("lc", "50,150"), fl("kappa", "0,0.45"), fl("scales", "0.9,1"), float(opt.get("tps", 0.85))
m, sm, nper, last, law = int(opt.get("m", 3)), float(opt.get("sm", 0.05)), int(opt.get("nper", 20)), int(opt.get("last", 5)), opt.get("law", "G")
d = json.load(open(os.path.join(HERE, cfile)))
c = [b["cell"] for b in d["best"] if b["island"] == isl][0] if "best" in d else d[isl].get("cell", d[isl])
if opt.get("round", "1") == "1":
    c = dict(form=c.get("form", "V"), stack=tuple(round(float(v), 1) for v in c["stack"]), len=tuple(round(float(v), 1) for v in c["len"]), lev={q: round(float(v), 3) for q, v in c["lev"].items() if abs(v) > 1e-9}, pump=[(p[0], int(p[1]), round(float(p[2]), 3), round(float(p[3]), 0)) for p in c["pump"]])
c = {k: v for k, v in c.items() if k in ("stack", "len", "lev", "pump", "form")}
print("%s %s: %s" % (cfile, isl, json.dumps(c)), flush=True)
out = dict(cell=c, R=R, friction_ps=TP, law=law, cells=21 * m, smoothing=sm, scales=SC, runs=[])
G.SMOOTH = sm


def show(tag, mid, r):
    for s, x in zip(SC, r):
        out["runs"].append(dict(program=tag, middle=mid, scale=s, **{k: v for k, v in x.items() if not isinstance(v, (list, tuple))}))
    print("%-6s %-34s %s | %.0f s" % (tag, mid, "  ".join("x%g: %+.3f (speed %.3f, density %.2f%s)" % (s, x["rate"], x["u"], x["hminrun"], ", LOST" if x["dead"] else "" if abs(x["lock"]) < 0.5 and x["spread"] < 0.02 else ", turns %.1f deg, spread %.2f" % (x["lock"], x["spread"])) for s, x in zip(SC, r)), time.time() - t0), flush=True)
    dump(out, "e1a_side_%s.json" % name)


S12 = {"Si": "S1", "So": "S2", "T": "T"}
ran = []
if opt.get("hold", "1") == "1":
    ran.append(("held, R %g" % R, dict(hold=R)))
ran += [("side contact %g nm, kappa %g" % (l, k), dict(gc=ZU / R, lc=l, kappa=k)) for l in LC for k in KA]
rows = [row_of(c, s, "cw", TP, **kw) for _, kw in ran for s in SC]
r = grow2(rows, m, nper=nper, last=last, law=law, sm=sm)
for i, (tag, _) in enumerate(ran):
    show("second", tag, r[i * len(SC):(i + 1) * len(SC)])
if opt.get("first", "1") == "1":
    if opt.get("hold", "1") == "1":
        q = []
        for s in SC:
            x = row_of(c, s, "cw", TP)
            x["dr"] = [(S12[e[0]],) + tuple(e[1:]) for e in x["dr"]]
            q.append(dict(x, src="both", Rm=R))
        show("first", "held, R %g" % R, grow_pair1(q, m, nper=nper, last=last, law=law))
    rows = [row_of(c, s, "cw", TP, **kw) for _, kw in ran if "gc" in kw for s in SC]
    r = grow1(rows, m, nper=nper, last=last, law=law)
    for i, (tag, _) in enumerate([x for x in ran if "gc" in x[1]]):
        show("first", tag, r[i * len(SC):(i + 1) * len(SC)])
