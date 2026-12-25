# -*- coding: utf-8 -*-
"""Second sitting: checks the best cells of an uphill search (e1c_slope_*.json) on finer grids and in the first program.
Closed cells: gfast.py (multipliers) on 63, 84 and 126 cells;  gcell.py (first program, whole cell; mean over the last periods) on 63 and 105 cells;  voltages x 0, 0.95, 1, 1.05.
Rows of wired cells: gfast.py on 63 and 105 cells;  the ring of whole cells of the first program (e1c_wired.py) when theta is 90 (one crossed link), 0 (ring of one) or 180 (ring of one, crossed).
Numbers rounded to what can be typed (0.1 nm, three digits, whole degrees).
usage: check_best.py <out> <slope file> [top=2] [kinds=Si,Si+So] [first=1] [scales=0,0.95,1,1.05] [fine=63,84,126]"""
from gfast import *

opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
d = json.load(open(os.path.join(HERE, sys.argv[2]), encoding="utf-8"))
kinds = opt["kinds"].split(",") if "kinds" in opt else None
S = [float(v) for v in opt.get("scales", "0,0.95,1,1.05").split(",")]
seen, use = {}, []
for b in d["best"]:
    if (kinds is None or b["kind"] in kinds) and seen.get(b["kind"], 0) < int(opt.get("top", 1)):
        seen[b["kind"]] = seen.get(b["kind"], 0) + 1
        use.append(b)
wired, tps, t0, out = bool(d["options"]["wired"]), d["options"]["tps"], time.time(), []


def tidy(c):
    q = dict(stack=tuple(round(v, 1) for v in c["stack"]), len=tuple(round(v, 1) for v in c["len"]), lev={k: round(v, 3) for k, v in c["lev"].items() if abs(v) > 5e-4}, tau=TAU * tps / 0.85, pump=[(p[0], 2, round(p[2], 3), float(round(p[3])) % 360) for p in c["pump"]])
    if wired:
        q.update(zeta=round(c["zeta"], 3), theta=float(round(c["theta"])), Rc=c["Rc"])
    return q


for b in use:
    c = tidy(b["cell"])
    r = dict(kind=b["kind"], cell=c, search=dict(rate=b["rate"], speed=b["speed"], density=b["density"]), tps=tps, runs=[])
    print("%s %s" % (b["kind"], json.dumps({k: v for k, v in c.items() if k != "tau"})), flush=True)
    rows = [dict(c, pump=[(p[0], 2, p[2] * s, p[3]) for p in c["pump"]]) for s in S]
    for n in [int(v) for v in opt.get("fine", "63,84,126").split(",")]:
        o = Fast(rows, [counts_of(c["len"], n)] * len(S), sm=0.05, wired=wired).growth(22, 9)
        r["runs"].append(dict(program="gfast.py", cells=n, scales=S, result=o))
        print("   gfast %3d cells: %s | %.0f s" % (n, "  ".join("x%g %+.4f (steady speed %.3f, density %.2f, start %.3f, turn %.1f)%s" % (s, x["rate"], x["speed"], x["density"], x["speed_run"], x["turn"], " LOST" if x["dead"] else "") for s, x in zip(S, o)), time.time() - t0), flush=True)
        dump(dict(source=sys.argv[2], cases=out + [r]), "check_best_%s.json" % sys.argv[1])
    if int(opt.get("first", 1)) and not wired:
        for m, sm in ((3, 0.05), (5, 0.05)):
            old, G.SMOOTH = G.SMOOTH, sm
            o = grow1([row_of(q) for q in rows], tuple(counts_of(c["len"], 21 * m)), nper=40, last=20, ramp=4.0, law="G")            # cells shared out by length (its usual 24/15/24 cells would make the time step far too short for an outer gate of 20 nm)
            G.SMOOTH = old
            r["runs"].append(dict(program="gcell.py", cells=21 * m, scales=S, result=o))
            print("   first program %3d cells: %s | %.0f s" % (21 * m, "  ".join("x%g %+.4f (steady speed %.3f, density %.2f, start %.3f, turn %.1f, spread %.3f)%s" % (s, x["rate"], x["u"], x["hmin"], x["urun"], x["lock"], x["spread"], " LOST" if x["dead"] else "") for s, x in zip(S, o)), time.time() - t0), flush=True)
            dump(dict(source=sys.argv[2], cases=out + [r]), "check_best_%s.json" % sys.argv[1])
    if int(opt.get("first", 1)) and wired:
        from e1c_wired import ring_rates, ring_rows
        th = int(round(c["theta"])) % 360
        N_, tw = {90: (2, True), 270: (2, True), 0: (1, False), 180: (1, True)}.get(th, (0, None))
        if N_:
            base = {k: v for k, v in c.items() if k in ("stack", "len", "lev", "pump", "zeta", "Rc")}
            cn = counts_of(c["len"], 63)
            o = ring_rates([ring_rows(base, N_, tw, s, tau=c["tau"]) for s in S], tuple(cn), 60, 40, 0.05, law="G")
            r["runs"].append(dict(program="e1c_wired.py ring of %d%s" % (N_, ", crossed" if tw else ""), cells=63, scales=S, result=o))
            print("   first program, ring of %d%s, 63 cells: %s | %.0f s" % (N_, ", crossed" if tw else "", "  ".join("x%g %+.4f (spread %.2f, speed %.3f, density %.2f)" % (s, x["rate"], x["spread"], x["last_speed"], x["hmin"]) for s, x in zip(S, o)), time.time() - t0), flush=True)
    out.append(r)
    dump(dict(source=sys.argv[2], cases=out), "check_best_%s.json" % sys.argv[1])
