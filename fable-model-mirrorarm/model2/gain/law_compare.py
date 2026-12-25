# -*- coding: utf-8 -*-
"""Second sitting.  The best closed cell of the rate searches (made for law G) under both laws, first program, 63 cells per half shared out by length, smoothing 0.05: rate per ps, steady speed and lowest density against the voltage.
usage: law_compare.py <out> <file>:<key or best> [scales=0,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1] [tps=0.85] [nper=40] [last=20]"""
from gfast import *

opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
f, k = sys.argv[2].rsplit(":", 1)
d = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
b = d["best"][0]["cell"] if k == "best" else d[k].get("cell", d[k])
c = dict(stack=tuple(round(v, 1) for v in b["stack"]), len=tuple(round(v, 1) for v in b["len"]), lev={q: round(v, 3) for q, v in b["lev"].items() if abs(v) > 5e-4}, tau=TAU * float(opt.get("tps", 0.85)) / 0.85, pump=[(p[0], 2, round(p[2], 3), float(round(p[3])) % 360) for p in b["pump"]])
S = [float(v) for v in opt.get("scales", "0,0.3,0.4,0.5,0.6,0.7,0.8,0.9,1").split(",")]
rows = [dict(c, pump=[(p[0], 2, p[2] * s, p[3]) for p in c["pump"]]) for s in S]
t0, out, old = time.time(), dict(cell=c, scales=S, runs=[]), G.SMOOTH
G.SMOOTH = 0.05
for law in ("M", "G"):
    o = grow1([row_of(q) for q in rows], tuple(counts_of(c["len"], 63)), nper=int(opt.get("nper", 40)), last=int(opt.get("last", 20)), ramp=4.0, law=law)
    out["runs"].append(dict(law=law, result=o))
    print("law %s: %s | %.0f s" % (law, "  ".join("x%g %+.4f (speed %.3f, density %.2f, turn %.1f, spread %.3f)%s" % (s, x["rate"], x["u"], x["hmin"], x["lock"], x["spread"], " LOST" if x["dead"] else "") for s, x in zip(S, o)), time.time() - t0), flush=True)
    dump(out, "law_compare_%s.json" % sys.argv[1])
G.SMOOTH = old
