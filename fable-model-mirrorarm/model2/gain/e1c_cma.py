# -*- coding: utf-8 -*-
"""Second sitting.  E1(c) again: evolution search (covariance adaptation, class Cma of e1c_search.py) with gfast.py as the judge: double precision, smoothing 0.05, Floquet multipliers, STEADY speed at most ulim, steady density at least hlim.
One worker process per kind (two at a time = one job).  Starts from the best cell of that kind in the given files.
usage: e1c_cma.py <out> <kind[#label]>[,<kind>...] [gen=120] [pop=48] [sig=0.03] [seed=1] [from=<files>] [n=42] [ulim=0.36] [hlim=0.30] [tps=0.85] [wired=0] [minutes=20] [dmin=5] [prec=f8]"""
from concurrent.futures import ProcessPoolExecutor

from e1c_search import Cma
from e1c_slope import *


def reflect(x):
    """the first seven numbers stay between 0 and 1"""
    x = x.copy()
    x[:7] = np.abs((x[:7] + 1) % 2 - 1)
    return x


def strict(r, ulim, hlim):
    """merit, but a cell that is clearly outside the limits can never win (at speeds near the Fermi velocity the programs give large rates, +0.7 to +1.4 per period, that are of no use here)"""
    over, under = max(0.0, r[1] - ulim), max(0.0, hlim - r[2])
    m = r[0] - 15 * over - 4 * under
    return min(m, -0.7) - 5 * over - 2 * under if over > 0.01 or under > 0.05 else m


def evolve(job):
    kind, x0, o, seed = job
    s, t0 = spec(kind.split("#")[0], o["wired"]), time.time()
    kw = dict(sm=o["sm"], wired=bool(o["wired"]), prec=o["prec"])
    rng = np.random.default_rng(seed)
    e, best, hist = Cma(s["n"], o["pop"], np.asarray(x0, float), o["sig"], rng), None, []
    for g in range(1, o["gen"] + 1):
        X = np.array([reflect(x) for x in e.ask()])
        if g == 1:
            X[0], e.y[0] = x0, 0.0
        cells = [decode(s, x, o["tps"], o["dmin"], o["Rc"]) for x in X]
        r = run((cells, [counts_of(c["len"], o["n"]) for c in cells], kw, o["settle"], o["K"]))
        f = np.array([strict(v, o["ulim"], o["hlim"]) for v in r])
        e.tell(f)
        k = int(np.argmax(f))
        if best is None or f[k] > best["merit"]:
            best = dict(kind=kind, merit=float(f[k]), cell=cells[k], rate=r[k][0], speed=r[k][1], density=r[k][2], record=r[k][3], x=[float(v) for v in X[k]], gen=g)
        hist.append(best["merit"])
        stop = (time.time() - t0) / 60 > o["minutes"] or e.sig < 2e-4
        if g % 10 == 0 or stop or g == 1:
            print("%-8s gen %3d, %5.0f s: best %+.4f (speed %.3f, density %.2f), this generation %+.4f, step %.4f" % (kind, g, time.time() - t0, best["rate"], best["speed"], best["density"], f[k], e.sig), flush=True)
        if stop:
            break
    best["history"] = hist
    return best


if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    o = dict(gen=int(opt.get("gen", 120)), pop=int(opt.get("pop", 48)), sig=float(opt.get("sig", 0.03)), n=int(opt.get("n", 42)), ulim=float(opt.get("ulim", 0.36)), hlim=float(opt.get("hlim", 0.30)), tps=float(opt.get("tps", 0.85)), wired=int(opt.get("wired", 0)),
             minutes=float(opt.get("minutes", 20)), dmin=float(opt.get("dmin", 5)), Rc=float(opt.get("Rc", 57.2)), sm=float(opt.get("sm", 0.05)), prec=opt.get("prec", "f8"), settle=int(opt.get("settle", 9)), K=int(opt.get("K", 5)))
    t0, jobs = time.time(), []
    files = [json.load(open(os.path.join(HERE, f), encoding="utf-8")) for f in opt.get("from", "e1c_slope_A85.json").split(",")]
    for i, k in enumerate(sys.argv[2].split(",")):
        s = spec(k.split("#")[0], o["wired"])
        c = [b["cell"] for d in files for b in d.get("best", []) if b.get("kind", b.get("island", b.get("electrode", ""))).split("#")[0] == s["name"]] or [b["cell"] for d in files for b in d.get("best", [])]
        jobs.append((k, encode(s, c[0], o["dmin"]), o, int(opt.get("seed", 1)) + i))
    with ProcessPoolExecutor(2) as pool:
        best = list(pool.map(evolve, jobs))
    dump(dict(tag=sys.argv[1], options=o, seconds=time.time() - t0, best=sorted(best, key=lambda b: -b["merit"])), "e1c_cma_%s.json" % sys.argv[1])
    for b in best:
        c = b["cell"]
        print("%-10s %+.4f per ps, speed %.3f, density %.2f, turn %.1f deg | stack %s, half lengths %s, lev %s, %s%s" % (b["kind"], b["rate"], b["speed"], b["density"], b["record"]["turn"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), {k: round(v, 2) for k, v in c["lev"].items()},
              " ".join("%s %.3f@%.0f" % (p[0], p[2], p[3]) for p in c["pump"]), " zeta %.2f theta %.0f" % (c["zeta"], c["theta"]) if o["wired"] else ""), flush=True)
    print("%.0f s" % (time.time() - t0))
