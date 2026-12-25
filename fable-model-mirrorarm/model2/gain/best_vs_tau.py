# -*- coding: utf-8 -*-
"""Second sitting.  The best closed cell of a search, nothing tuned again: rate per ps against friction time and pump voltage (gfast.py, law G), and the rate where the steady speed is 0.36.
usage: best_vs_tau.py <out> <search file> <kind> [tps=0.4,0.5,0.6,0.7,0.8,0.85,0.9,1.0,1.2] [scales=0.8,0.9,0.95,1,1.05,1.1,1.2] [n=63] [ulim=0.36]"""
from gfast import *

opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
d = json.load(open(os.path.join(HERE, sys.argv[2]), encoding="utf-8"))
c = [b["cell"] for b in d["best"] if sys.argv[3] in ("best", b["kind"])][0]
TP, S = [float(v) for v in opt.get("tps", "0.4,0.5,0.6,0.7,0.8,0.85,0.9,1.0,1.2").split(",")], [float(v) for v in opt.get("scales", "0.8,0.9,0.95,1,1.05,1.1,1.2").split(",")]
n, ulim, t0 = int(opt.get("n", 63)), float(opt.get("ulim", 0.36)), time.time()
rows = [dict(c, tau=TAU * t / 0.85, pump=[(p[0], 2, p[2] * s, p[3]) for p in c["pump"]]) for t in TP for s in S]
o = Fast(rows, [counts_of(c["len"], n)] * len(rows), sm=0.05).growth(20, 8)
out = []
for i, t in enumerate(TP):
    r = o[i * len(S):(i + 1) * len(S)]
    u, g, h = [np.array([x[k] for x in r]) for k in ("speed", "rate", "density")]
    ok = ~np.array([x["dead"] for x in r]) & np.isfinite(g)
    at = float(np.interp(ulim, u[ok], g[ok])) if ok.any() and u[ok].min() <= ulim <= u[ok].max() else None
    out.append(dict(tau_ps=t, friction_alone=-0.5 / t, scales=S, rate=g.tolist(), speed=u.tolist(), density=h.tolist(), rate_at_the_speed_limit=at, lost=(~ok).tolist()))
    print("%.2f ps (friction alone %+.3f): %s | at speed %.2f: %s" % (t, -0.5 / t, "  ".join("x%g %+.3f (%.3f, %.2f)%s" % (s, a, b, e, "" if k else " LOST") for s, a, b, e, k in zip(S, g, u, h, ok)), ulim, "%+.3f" % at if at is not None else "not reached"), flush=True)
dump(dict(source=sys.argv[2], kind=sys.argv[3], cell=c, cells_per_half=n, runs=out), "check_best_tau_%s.json" % sys.argv[1])
print("%.0f s" % (time.time() - t0))
