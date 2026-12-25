# -*- coding: utf-8 -*-
"""Second sitting: the best cells of the searches for the one-slot gain into the next gate (e1c_slopeload_*.json, e1c_cmaload_*.json), rounded to what can be typed (0.1 nm, three digits, whole degrees), in both programs and on finer grids.
First program: gtools.slot1 on 63 and 105 cells SHARED OUT BY LENGTH (its usual 24/15/24 split would make the time step far too short for a short outer gate).  Second: the class Slot of e1c_slope_load.py on 63, 84 and 126 cells.
usage: check_loaded.py <out> <file>[,<file>] [kinds=Si,Si+T,...] [scales=0,0.9,1] [tps=0.85] [first=1]"""
from e1c_slope_load import *
from gtools import slot1

if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    S_, tps, t0 = [float(v) for v in opt.get("scales", "0,0.9,1").split(",")], float(opt.get("tps", 0.85)), time.time()
    cand = {}
    for f in sys.argv[2].split(","):
        for b in json.load(open(os.path.join(HERE, f), encoding="utf-8"))["best"]:
            k = b["kind"].split("#")[0]
            if ("kinds" not in opt or k in opt["kinds"].split(",")) and b["speed"] <= 0.37 and b["density"] >= 0.295 and (k not in cand or b["rate"] - 15 * max(0.0, b["speed"] - 0.36) > cand[k][3]):
                cand[k] = (b["rate"], b["cell"], f, b["rate"] - 15 * max(0.0, b["speed"] - 0.36))
    out = []
    for k, (r, b, f, _) in sorted(cand.items(), key=lambda q: -q[1][3]):
        c = dict(stack=tuple(round(v, 1) for v in b["stack"]), len=tuple(round(v, 1) for v in b["len"]), lev={q: round(v, 3) for q, v in b["lev"].items() if abs(v) > 5e-4}, tau=TAU * tps / 0.85, pump=[(p[0], 2, round(p[2], 3), float(round(p[3])) % 360) for p in b["pump"]])
        print("%s (%s, gain %.2f in the search) %s" % (k, f, math.exp(r), json.dumps({q: v for q, v in c.items() if q != "tau"})), flush=True)
        o = dict(kind=k, source=f, cell=c, gain_in_the_search=math.exp(r), tps=tps, scales=S_, runs=[])
        rows = [dict(c, pump=[(p[0], 2, p[2] * s, p[3]) for p in c["pump"]]) for s in S_]
        say = lambda tag, x: print("   %-28s %s | %.0f s" % (tag, "  ".join("x%g %.3f/%.2f (speed %.3f, density %.2f)%s" % (s, y["gain"], y["worst"], y["speed"], y.get("density", y.get("hmin")), " LOST" if y["dead"] else "") for s, y in zip(S_, x)), time.time() - t0), flush=True)
        for n in (63, 84, 126):
            x = Slot(rows, [counts_of(c["len"], n)] * len(rows), sm=0.05).slot()
            o["runs"].append(dict(program="second (Slot)", cells=n, result=x)), say("second, %d cells" % n, x)
        if int(opt.get("first", 1)):
            for n in (63, 105):
                q = {a: v for a, v in c.items() if a != "tau"}
                x = slot1([q], tuple(S_), v=0.002, m=tuple(counts_of(c["len"], n)), load=1.0, law="G", tps=tps, Rc=RC, sm=0.05)[0]
                o["runs"].append(dict(program="first (gtools.slot1)", cells=n, result=x)), say("first, %d cells" % n, x)
        out.append(o)
        dump(out, "check_loaded_%s.json" % sys.argv[1])
