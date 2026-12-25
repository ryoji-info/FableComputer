# -*- coding: utf-8 -*-
"""Second sitting.  E1(c): a survey of random closed cells under law G, so that no other family of good cells is overlooked by the searches that start from round 1's cells.
Every cell: random stack (top gate 5 to 80 nm, S gates 5 to 15 nm, further depth under the gap 2 to 120 nm, uniform in the logarithm), random rest density 0.6 to 2.2, random shares of the three stretches; then all lengths are scaled so that the lowest (or the second) free odd wave has a random frequency between 0.98 and 1.20 THz at rest
(from the linear problem on the same grid);  cells with a stretch below 20 or above 450 nm are left out.
Pump: 2 THz on Si, So, T, or on Si and So together (in phase or in antiphase), four strengths.  Each is run with gfast.py (30 grid cells, single precision, 7 periods to settle, 4 for the multipliers).
Counted: best merit = rate - 15 x (steady speed - 0.36)+ - 4 x (0.30 - density)+ over the four strengths.
usage: e1c_survey.py <out> [cells=800] [seed=1] [n=30] [tps=0.85] [strengths=0.12,0.22,0.34,0.5] [modes=1,2] [minutes=15]"""
from concurrent.futures import ProcessPoolExecutor

from e1c_slope import *

PUMPS = {"Si": [("Si", 1.0, 0.0)], "So": [("So", 1.0, 0.0)], "T": [("T", 0.5, 0.0)], "Si+So in phase": [("Si", 1.0, 0.0), ("So", 1.0, 0.0)], "Si+So antiphase": [("Si", 1.0, 0.0), ("So", 1.0, 180.0)]}


def odd_frequency(c, n=60):
    """THz of the lowest free odd waves without friction, uniform rest density"""
    N3 = counts_of(c["len"], n)
    L = np.array(c["len"]) / LU
    dx = np.repeat(L / N3, N3)
    xf = np.r_[0.0, np.cumsum(dx)]
    xc = 0.5 * (xf[1:] + xf[:-1])
    gS, gG, _, _ = G.stack_g(c["stack"])
    h = 1 + c["lev"].get("T", 0.0)
    w = 10.0 / LU / (2 * math.atanh(0.8))
    fg = N.stp(xc - L[0], w) - N.stp(xc - L[0] - L[1], w)
    K = float(G.K_of(h, gS)) + (float(G.K_of(h, gG)) - float(G.K_of(h, gS))) * fg
    # h_t = -(q_(i+1) - q_i)/dx ;  q_t = -h (K h1)_x ;  q = 0 at the wall;  middle: h1 = 0 half a cell outside
    A = np.zeros((n, n))
    d = np.r_[0.5 * dx[0], 0.5 * (dx[1:] + dx[:-1])]
    for i in range(n):                                                                 # face i lies left of cell i
        for cell, sg in ((i, 1.0), (i - 1, -1.0)):
            if cell >= 0:
                A[cell, i] += sg * h * K[i] / d[i] / dx[cell]
                if i > 0:
                    A[cell, i - 1] -= sg * h * K[i - 1] / d[i] / dx[cell]
    s = np.sort(np.sqrt(np.maximum(np.linalg.eigvals(A).real, 0)))
    return s[:3] / (2 * math.pi) / F0


def batch(args):
    cells, counts, kw = args
    o = Fast(cells, counts, **kw).growth(7, 4)
    return [(r["rate"] if np.isfinite(r["rate"]) else -9.0, r["speed"] if not r["dead"] else 0.6, r["density"] if not r["dead"] else 0.0, r["turn"], r["residual"]) for r in o]


if __name__ == "__main__":
    opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    rng, t0 = np.random.default_rng(int(opt.get("seed", 1))), time.time()
    want, n, tps = int(opt.get("cells", 800)), int(opt.get("n", 30)), float(opt.get("tps", 0.85))
    ST, modes = [float(v) for v in opt.get("strengths", "0.12,0.22,0.34,0.5").split(",")], [int(v) for v in opt.get("modes", "1,2").split(",")]
    base, tried = [], 0
    while len(base) < want:
        tried += 1
        r = rng.random(4)
        st = (math.exp(math.log(5) + r[0] * math.log(80 / 5)), math.exp(math.log(5) + r[1] * math.log(15 / 5)), math.exp(math.log(2) + r[2] * math.log(120 / 2)))
        share = rng.dirichlet([1.0, 1.0, 1.0])
        c = dict(stack=st, len=tuple(share * 600.0), lev={"T": math.exp(math.log(0.6) + r[3] * math.log(2.2 / 0.6)) - 1})
        if min(c["len"]) < 6:
            continue
        mode = modes[tried % len(modes)]
        aim = rng.uniform(0.98, 1.20)                                                  # a strong pump lowers the frequency: the best cell of the first sitting has 1.10 THz at rest
        for _ in range(3):                                                             # the 10-nm edges do not scale, so three rounds
            fr = float(odd_frequency(c)[mode - 1]) / aim
            c["len"] = tuple(v * fr for v in c["len"])
        if min(c["len"]) < 20 or max(c["len"]) > 450:
            continue
        base.append(dict(c, tau=TAU * tps / 0.85, mode=mode))
    print("%d cells tuned to 1 THz out of %d tried, %.0f s" % (len(base), tried, time.time() - t0), flush=True)
    jobs, tags = [], []
    kw = dict(sm=0.1, prec="f4")
    for name, P in PUMPS.items():
        for a in ST:
            cells = [dict(c, pump=[(e, 2, a * f, ph) for e, f, ph in P]) for c in base]
            cm = np.array([min(np.array(c["len"]) / counts_of(c["len"], n)) for c in cells])
            o = np.argsort(cm)
            for part in np.array_split(o, max(1, len(o) // 400)):
                jobs.append(([cells[i] for i in part], [counts_of(cells[i]["len"], n) for i in part], kw)), tags.append((name, a, part))
    res = {}
    with ProcessPoolExecutor(2) as pool:
        for k, (tag, r) in enumerate(zip(tags, pool.map(batch, jobs))):
            for i, v in zip(tag[2], r):
                res.setdefault((tag[0], int(i)), {})[tag[1]] = v
            print("%d of %d batches, %.0f s" % (k + 1, len(jobs), time.time() - t0), flush=True)
    rows = []
    for (name, i), d in res.items():
        m, a = max((merit(v, 0.36, 0.30), a) for a, v in d.items())
        inside = [v[0] for v in d.values() if v[1] <= 0.36 and v[2] >= 0.30]
        rows.append(dict(pump=name, mode=base[i]["mode"], merit=m, strength=a, rate=d[a][0], speed=d[a][1], density=d[a][2], turn=d[a][3], residual=d[a][4], best_inside=max(inside) if inside else None,
                         cell=dict(stack=base[i]["stack"], len=base[i]["len"], lev=base[i]["lev"], tau=base[i]["tau"], pump=[(e, 2, a * f, ph) for e, f, ph in PUMPS[name]])))
    rows.sort(key=lambda r: -r["merit"])
    dump(dict(options=opt, cells=len(base), tried=tried, runs=sum(len(j[0]) for j in jobs), seconds=time.time() - t0, best=[dict(kind={"Si+So in phase": "Si+So", "Si+So antiphase": "Si+So"}.get(r["pump"], r["pump"]), **r) for r in rows[:60]],
              best_inside_the_limits={p: sorted([r["best_inside"] for r in rows if r["pump"] == p and r["best_inside"] is not None], reverse=True)[:20] for p in PUMPS}), "e1c_survey_%s.json" % sys.argv[1])
    for p in PUMPS:
        v = sorted([r["best_inside"] for r in rows if r["pump"] == p and r["best_inside"] is not None], reverse=True)
        print("%-16s best rates inside the limits: %s" % (p, " ".join("%+.3f" % x for x in v[:8])))
    for r in rows[:14]:
        c = r["cell"]
        print("%-16s wave %d: %+.3f per ps, speed %.3f, density %.2f, turn %.0f | stack %s, half lengths %s, T %+.2f, strength %.2f" % (r["pump"], r["mode"], r["rate"], r["speed"], r["density"], r["turn"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), c["lev"]["T"], r["strength"]))
    print("%.0f s" % (time.time() - t0))
