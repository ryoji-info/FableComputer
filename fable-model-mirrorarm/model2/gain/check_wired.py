# -*- coding: utf-8 -*-
"""Second sitting.  Check of the best rows of directly wired cells (e1c_slope.py / e1c_cma.py with wired=1) with rounded numbers.
Second program (gwired2.py): rate against the step theta from cell to cell and against the grid, with and without the pump.
First program (e1c_wired.py): one whole cell whose wires lead back to its own outer gates (theta = 0), mean growth over the last periods.
usage: check_wired.py <out> <search file> [kinds=Si+So,Si+T] [grids=63,84] [first=63] [theta=0,15,30,45,60,90,135,180] [scales=0,0.9,1] [nper=40] [last=20]"""
from e1c_wired import *
from gfast import counts_of
from gwired2 import Row2, krylov, rows_of

opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
fl = lambda k, d: [float(v) for v in opt.get(k, d).split(",") if v]
d = json.load(open(os.path.join(HERE, sys.argv[2]), encoding="utf-8"))
kinds = opt["kinds"].split(",") if "kinds" in opt else None
t0, out = time.time(), []
for b in d["best"]:
    if kinds and b["kind"].split("#")[0] not in kinds:
        continue
    q = b["cell"]
    c = dict(stack=tuple(round(v, 1) for v in q["stack"]), len=tuple(round(v, 1) for v in q["len"]), lev={k: round(v, 3) for k, v in q["lev"].items()}, tau=q["tau"], pump=[(p[0], p[1], round(p[2], 3), float(round(p[3]))) for p in q["pump"]], zeta=round(q["zeta"], 3), theta=float(round(q["theta"])), Rc=q["Rc"])
    TH = sorted(set(fl("theta", "0,15,30,45,60,90,135,180") + [c["theta"] % 360]))
    r = dict(kind=b["kind"], source=sys.argv[2], cell=c, rate_in_the_search=b["rate"], runs=[])
    print("%s (%s, %+.4f in the search) %s" % (b["kind"], sys.argv[2], b["rate"], json.dumps({k: c[k] for k in ("stack", "len", "lev", "pump", "zeta", "theta")})), flush=True)
    for n in [int(v) for v in fl("grids", "63,84")]:
        cases = [(s, th) for s in fl("scales", "0,0.9,1") for th in (TH if s == 1 or n == 63 else [c["theta"] % 360])]
        k = Row2([rows_of(dict(c, theta=th), s) for s, th in cases], n=n, sm=0.05, ramp=4.0)
        res = krylov(k, 16, 8)
        r["covered_nm"] = float(k.covered[0])
        for (s, th), v in zip(cases, res):
            r["runs"].append(dict(program="second (gwired2.py)", cells=n, scale=s, theta=th, rate=v["rate"], turn=v["turn"], residual=v["residual"], speed=v["last_speed"], density=v["hmin"], dead=v["dead"]))
        for s in sorted(set(s for s, _ in cases)):
            print("   second, %3d cells, voltage x %-4g rate (step): %s | speed %.3f, density %.2f | %.0f s" % (n, s, "  ".join("%+.3f (%g)" % (v["rate"], th) for (z, th), v in zip(cases, res) if z == s), max(v["last_speed"] for (z, _), v in zip(cases, res) if z == s), min(v["hmin"] for (z, _), v in zip(cases, res) if z == s), time.time() - t0), flush=True)
    for n in [int(v) for v in fl("first", "63")]:
        S = fl("scales", "0,0.9,1")
        for s in S:
            v = ring_rates([ring_rows(c, 1, False, s, tau=c["tau"])], tuple(counts_of(c["len"], n)), int(opt.get("nper", 40)) if s else 24, int(opt.get("last", 20)) if s else 16, 0.05, law="G")[0]
            r["runs"].append(dict(program="first (e1c_wired.py), one cell wired to itself", cells=n, scale=s, theta=0.0, rate=v["rate"], spread=v["spread"], speed=v["last_speed"], density=v["hmin"], dead=v["dead"]))
            print("   first,  %3d cells, voltage x %-4g rate (step 0): %+.3f (spread %.2f) | speed %.3f, density %.2f%s | %.0f s" % (n, s, v["rate"], v["spread"], v["last_speed"], v["hmin"], " LOST" if v["dead"] else "", time.time() - t0), flush=True)
    r["covered_nm"] = r.get("covered_nm")
    out.append(r)
    dump(out, "check_wired_%s.json" % sys.argv[1])
