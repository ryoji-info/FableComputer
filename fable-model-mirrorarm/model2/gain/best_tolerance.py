# -*- coding: utf-8 -*-
"""Second sitting.  How exactly must the best closed cell of a search be built?  Copies with random errors (normal, standard deviation e in percent) of every length, every gate distance, every voltage, and e percentage points of the rest density, e degrees of the phases; rate, steady speed, lowest density (gfast.py, law G).
usage: best_tolerance.py <out> <search file> <kind> [e=1,2,5] [copies=96] [n=42] [seed=5] [scale=1]"""
from gfast import *

opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
d = json.load(open(os.path.join(HERE, sys.argv[2]), encoding="utf-8"))
c = [b["cell"] for b in d["best"] if sys.argv[3] in ("best", b["kind"])][0]
rng, N_, n, t0 = np.random.default_rng(int(opt.get("seed", 5))), int(opt.get("copies", 96)), int(opt.get("n", 42)), time.time()
q, out = float(opt.get("scale", 1)), []
for e in [float(v) for v in opt.get("e", "1,2,5").split(",")]:
    rows = []
    for i in range(N_):
        z = rng.standard_normal
        f = lambda v: tuple(x * (1 + 0.01 * e * z()) for x in v)
        rows.append(dict(stack=f(c["stack"]), len=f(c["len"]), lev={k: v + 0.01 * e * z() for k, v in c["lev"].items()}, tau=c["tau"], pump=[(p[0], 2, p[2] * q * (1 + 0.01 * e * z()), p[3] + e * z()) for p in c["pump"]]))
    r = Fast(rows, [counts_of(x["len"], n) for x in rows], sm=0.05).growth(12, 6)
    g, u, h, lost = np.array([x["rate"] for x in r]), np.array([x["speed"] for x in r]), np.array([x["density"] for x in r]), np.array([x["dead"] for x in r])
    ok = ~lost & np.isfinite(g)
    out.append(dict(error_percent=e, copies=N_, lost=int(lost.sum()), above_onset=int((g[ok] > 0).sum()), above_onset_and_inside_the_limits=int(((g > 0) & (u <= 0.36) & (h >= 0.30) & ok).sum()), rate_mean=float(g[ok].mean()), rate_std=float(g[ok].std()), rate_quantiles=np.quantile(g[ok], [0.05, 0.25, 0.5, 0.75, 0.95]).tolist(), speed_mean=float(u[ok].mean()), rates=g.tolist(), speeds=u.tolist()))
    print("errors of %g percent: %d copies, %d lost; rate %+.3f +- %.3f (5 percent below %+.3f, half below %+.3f); above the onset %d, and inside the limits %d; speed %.3f +- %.3f | %.0f s" % (e, N_, lost.sum(), g[ok].mean(), g[ok].std(), out[-1]["rate_quantiles"][0], out[-1]["rate_quantiles"][2], out[-1]["above_onset"], out[-1]["above_onset_and_inside_the_limits"], u[ok].mean(), u[ok].std(), time.time() - t0), flush=True)
dump(dict(source=sys.argv[2], kind=sys.argv[3], cell=c, voltage_scale=q, cells_per_half=n, cases=out), "check_best_tolerance_%s.json" % sys.argv[1])
