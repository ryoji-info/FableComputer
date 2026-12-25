# -*- coding: utf-8 -*-
"""Second sitting.  E1(c) again: the best growth rate of a closed pumped cell under law G, now with an uphill search that uses gradients (program gfast.py, double precision, 42 cells, smoothing 0.05, stable time step).
Every start is improved in rounds.  One round:  (1) the slopes of rate, largest speed and lowest density with respect to every free number, from steps of +-0.008 in the search variables (grid counts held fixed);
(2) a linear programme: the best change of all numbers inside a box of half width D that keeps the linearised speed below the limit and the density above it;  (3) the proposals for five widths D are run, the best one is taken if it is better.
Limits: STEADY speed at most ulim (0.36), steady density at least hlim (0.30);  every gate at least dmin (5) nm from the sheet;  lengths 20 to 450 nm;  rest density 0.6 to 2.2.  (The first sitting's searches held the limit for the whole run with its fast start, which is a little stricter.)
usage: e1c_slope.py <out> <kinds, comma> [rounds=30] [starts=2] [seed=1] [ulim=0.36] [hlim=0.30] [tps=0.85] [n=42] [from=<search file>[,<search file>]] [wired=0] [minutes=40] [dmin=5] [Rc=57.2] [rand=0] [outmin=20] [zmin=0.1]
kinds: electrodes joined by +, with :lev for free levels on Si and So (Si, So, T, Si+So, Si+T, Si+So+T, Si+So:lev).
starts: how many starts per kind: first the cells of the files (the island of that kind, else the first island), then copies of them moved by 0.06, then random cells (rand of them).
wired=1: an endless row of directly wired cells: zeta (covered part of the outer stretch) and the step theta from cell to cell are free too."""
from concurrent.futures import ProcessPoolExecutor

from scipy.optimize import linprog

from gfast import *

KIND = {}
ARGV = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)                          # read in every worker process too
OUTMIN, ZMIN = float(ARGV.get("outmin", 20)), float(ARGV.get("zmin", 0.1))                  # shortest outer stretch (nm);  smallest covered part of it (row of wired cells)


def spec(k, wired):
    a = k.split(":")
    el, lev = a[0].split("+"), "lev" in a[1:]
    return dict(name=k, el=el, lev=lev, wired=wired, n=7 + 2 * lev + 2 * len(el) - 1 + 2 * wired)


def limits(dmin):
    return np.log([20.0, 20.0, OUTMIN, dmin, dmin, 2.0, 0.6]), np.log([450.0, 450.0, 450.0, 80.0, 15.0, 120.0, 2.2])


def decode(s, x, tps, dmin, Rc=57.2):
    LO, HI = limits(dmin)
    v = np.exp(LO + (HI - LO) * np.clip(x[:7], 0, 1))
    i, lev = 7, {"T": float(v[6] - 1)}
    if s["lev"]:
        lev["Si"], lev["So"] = float(1.4 * (x[7] - 0.5)), float(1.4 * (x[8] - 0.5))
        i = 9
    pump = [(s["el"][0], 2, float(abs(x[i])), 0.0)]
    i += 1
    for e in s["el"][1:]:
        a, b = x[i], x[i + 1]
        i += 2
        pump.append((e, 2, float(math.hypot(a, b)), float(math.degrees(math.atan2(b, a))) % 360.0))
    c = dict(stack=tuple(float(q) for q in v[3:6]), len=tuple(float(q) for q in v[:3]), lev=lev, tau=TAU * tps / 0.85, pump=pump)
    if s["wired"]:
        c.update(zeta=float(np.clip(x[i], ZMIN, 1.0)), theta=float(180 * x[i + 1]), Rc=Rc)
    return c


def encode(s, c, dmin):
    LO, HI = limits(dmin)
    x = list(np.clip((np.log(np.r_[c["len"], c["stack"], 1 + c["lev"].get("T", 0.0)]) - LO) / (HI - LO), 0.0, 1.0))
    if s["lev"]:
        x += [c["lev"].get(e, 0.0) / 1.4 + 0.5 for e in ("Si", "So")]
    d = {p[0]: (p[2], p[3]) for p in c["pump"]}
    a0, turn = d.get(s["el"][0], (0.10, 0.0))
    x.append(a0)
    for e in s["el"][1:]:
        a, ph = d.get(e, (0.02, turn))
        x += [a * math.cos(math.radians(ph - turn)), a * math.sin(math.radians(ph - turn))]
    if s["wired"]:
        x += [c.get("zeta", 0.7), c.get("theta", 90.0) / 180]
    return np.array(x, float)


def run(args):
    """rows (cells, counts) -> list of (rate, speed, density, record)"""
    cells, counts, kw, settle, K = args
    o = Fast(cells, counts, **kw).growth(settle, K)
    return [(r["rate"] if np.isfinite(r["rate"]) else -9.0, r["speed"] if not r["dead"] else 0.6, r["density"] if not r["dead"] else 0.0, r) for r in o]


def merit(r, ulim, hlim):
    return r[0] - 15 * max(0.0, r[1] - ulim) - 4 * max(0.0, hlim - r[2])


def improve(job):
    """one worker: rounds for a set of starts"""
    name, kinds, X, o = job
    t0, S = time.time(), [spec(k, o["wired"]) for k in kinds]
    kw = dict(sm=o["sm"], wired=bool(o["wired"]), prec=o["prec"])
    dec = lambda s, x: decode(s, x, o["tps"], o["dmin"], o["Rc"])
    cnt = [counts_of(dec(s, x)["len"], o["n"]) for s, x in zip(S, X)]
    base = run(([dec(s, x) for s, x in zip(S, X)], cnt, kw, o["settle"], o["K"]))
    D = [0.04] * len(S)
    hist = [[merit(b, o["ulim"], o["hlim"]) for b in base]]
    say = lambda g: print("%s round %2d, %5.0f s: %s" % (name, g, time.time() - t0, "  ".join("%s %+.4f (u %.3f, h %.2f, box %.3f)" % (s["name"], b[0], b[1], b[2], d) for s, b, d in zip(S, base, D))), flush=True)
    say(0)
    e = 0.008
    for g in range(1, o["rounds"] + 1):
        live = [i for i in range(len(S)) if D[i] > 0.0015]
        if not live or (time.time() - t0) / 60 > o["minutes"]:
            break
        cells, cc, where = [], [], []
        for i in live:                                                                 # the grid follows the lengths from round to round, but not inside a round
            cnt[i] = counts_of(dec(S[i], X[i])["len"], o["n"])
            for k in range(-1, S[i]["n"]):
                for sg in ((0,) if k < 0 else (-1, 1)):
                    x = X[i].copy()
                    if k >= 0:
                        x[k] += sg * e
                    cells.append(dec(S[i], x)), cc.append(cnt[i]), where.append((i, k, sg))
        r = dict(zip(where, run((cells, cc, kw, o["settle"], o["K"]))))
        cells, cc, prop = [], [], []
        for i in live:
            n = S[i]["n"]
            base[i] = r[i, -1, 0]
            J = np.array([[(r[i, k, 1][j] - r[i, k, -1][j]) / (2 * e) for j in range(3)] for k in range(n)])
            for f in (0.25, 0.5, 1.0, 2.0, 4.0):
                d = min(0.25, f * D[i])
                lo, hi = np.full(n, -d), np.full(n, d)
                lo[:7], hi[:7] = np.maximum(lo[:7], -X[i][:7]), np.minimum(hi[:7], 1 - X[i][:7])      # stays inside the bounds of lengths, stack, density
                if S[i]["wired"]:
                    lo[n - 2], hi[n - 2] = max(-d, max(ZMIN, 0.15) - X[i][n - 2]), min(d, 1.0 - X[i][n - 2])
                    lo[n - 1], hi[n - 1] = 2 * lo[n - 1], 2 * hi[n - 1]
                A = np.array([np.r_[J[:, 1], -1.0, 0.0], np.r_[-J[:, 2], 0.0, -1.0]])                # two slack numbers, so that a start outside the limits can come back
                b = np.array([o["ulim"] - base[i][1], base[i][2] - o["hlim"]])
                q = linprog(np.r_[-J[:, 0], 15.0, 4.0], A_ub=A, b_ub=b, bounds=[(p, z) for p, z in zip(np.minimum(lo, hi), hi)] + [(0, None), (0, None)], method="highs")
                if q.status == 0:
                    x = X[i] + q.x[:n]
                    cells.append(dec(S[i], x)), cc.append(cnt[i]), prop.append((i, f, x))
        if not cells:
            break
        new = run((cells, cc, kw, o["settle"], o["K"]))
        for i in live:
            c = [(merit(b, o["ulim"], o["hlim"]), f, x, b) for (j, f, x), b in zip(prop, new) if j == i]
            old = merit(base[i], o["ulim"], o["hlim"])
            if c:
                m, f, x, b = max(c, key=lambda v: v[0])
                if m > old + 1e-5:
                    X[i], base[i] = x, b
                    D[i] = float(np.clip(D[i] * (0.5 if f < 0.5 else 1.0 if f <= 1 else 2.0), 0.002, 0.12))
                    continue
            D[i] /= 4
        hist.append([merit(b, o["ulim"], o["hlim"]) for b in base])
        if g % 2 == 0 or g <= 2:
            say(g)
    say(g)
    return dict(name=name, kinds=kinds, history=hist, best=[dict(kind=s["name"], cell=dec(s, x), rate=b[0], speed=b[1], density=b[2], record=b[3], x=[float(v) for v in x]) for s, x, b in zip(S, X, base)])


if __name__ == "__main__":
    opt = dict(a.split("=") for a in sys.argv[3:] if "=" in a)
    out, kinds = sys.argv[1], sys.argv[2].split(",")
    o = dict(rounds=int(opt.get("rounds", 30)), ulim=float(opt.get("ulim", 0.36)), hlim=float(opt.get("hlim", 0.30)), tps=float(opt.get("tps", 0.85)), n=int(opt.get("n", 42)), wired=int(opt.get("wired", 0)), minutes=float(opt.get("minutes", 40)), dmin=float(opt.get("dmin", 5)),
             Rc=float(opt.get("Rc", 57.2)), sm=float(opt.get("sm", 0.05)), prec=opt.get("prec", "f8"), settle=int(opt.get("settle", 9)), K=int(opt.get("K", 5)))
    rng, t0 = np.random.default_rng(int(opt.get("seed", 1))), time.time()
    files = [json.load(open(os.path.join(HERE, f), encoding="utf-8")) for f in opt.get("from", "e1c_R85b.json").split(",")]
    KK, X = [], []
    for k in kinds:
        s = spec(k, o["wired"])
        old = []
        for d in files:
            if "best" in d:
                same = [b["cell"] for b in d["best"] if b.get("island", b.get("electrode", b.get("kind"))) == k]
                old += same or [d["best"][0]["cell"]]
            else:
                old += [d[k.split("+")[0]]] if k.split("+")[0] in d else []
        x0 = [encode(s, c, o["dmin"]) for c in old]
        st = int(opt.get("starts", 2))
        xs = x0[:st]
        while len(xs) < st:
            xs.append(np.clip(x0[len(xs) % len(x0)] + 0.06 * rng.standard_normal(s["n"]), -0.9, 1.9))
        for _ in range(int(opt.get("rand", 0))):
            x = np.concatenate([rng.uniform(0.1, 0.9, 7), rng.uniform(0.3, 0.7, 2) if s["lev"] else [], [0.15], 0.05 * rng.standard_normal(2 * len(s["el"]) - 2), [0.6, 0.5] if o["wired"] else []])
            xs.append(x)
        for x in xs:
            x[:7] = np.clip(x[:7], 0.0, 1.0)
            KK.append(k), X.append(x)
    half = [list(range(0, len(KK), 2)), list(range(1, len(KK), 2))]                       # one job, two worker processes
    jobs = [("w%d" % i, [KK[j] for j in h], [X[j] for j in h], o) for i, h in enumerate(half) if h]
    print("%d starts: %s" % (len(KK), ", ".join(KK)), flush=True)
    with ProcessPoolExecutor(2) as pool:
        res = list(pool.map(improve, jobs))
    best = sorted([b for r in res for b in r["best"]], key=lambda b: -(b["rate"] - 15 * max(0, b["speed"] - o["ulim"]) - 4 * max(0, o["hlim"] - b["density"])))
    dump(dict(tag=out, options=o, kinds=kinds, seconds=time.time() - t0, best=best, histories=[r["history"] for r in res]), "e1c_slope_%s.json" % out)
    for b in best:
        c = b["cell"]
        print("%-10s %+.4f per ps, speed %.3f, density %.2f, turn %.1f deg | stack %s, half lengths %s, lev %s, %s%s" % (b["kind"], b["rate"], b["speed"], b["density"], b["record"]["turn"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), {k: round(v, 2) for k, v in c["lev"].items()},
              " ".join("%s %.3f@%.0f" % (p[0], p[2], p[3]) for p in c["pump"]), " zeta %.2f theta %.0f" % (c["zeta"], c["theta"]) if o["wired"] else ""), flush=True)
    print("%.0f s" % (time.time() - t0))
