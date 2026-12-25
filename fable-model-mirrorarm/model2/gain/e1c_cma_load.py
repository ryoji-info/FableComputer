# -*- coding: utf-8 -*-
"""Second sitting.  E1(c): evolution search (e1c_cma.py) for the ONE-SLOT GAIN WITH THE NEXT GATE AS LOAD (judge: Slot of e1c_slope_load.py).  Merit: ln(gain) with the hard limits of e1c_cma.strict (largest speed and lowest density of the whole slot).
usage: e1c_cma_load.py <out> <kind>[,<kind>] [the options of e1c_cma.py] [Rc=57.2]     from= takes e1c_slopeload_*.json, e1c_L*.json or e1c_cmaload_*.json"""
import e1c_slope_load as Q
import e1c_cma as C
from e1c_cma import *

C.run = Q.run                                                                          # every worker process runs this line too

if __name__ == "__main__":
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    o = dict(gen=int(opt.get("gen", 200)), pop=int(opt.get("pop", 40)), sig=float(opt.get("sig", 0.03)), n=int(opt.get("n", 42)), ulim=float(opt.get("ulim", 0.36)), hlim=float(opt.get("hlim", 0.30)), tps=float(opt.get("tps", 0.85)), wired=0,
             minutes=float(opt.get("minutes", 12)), dmin=float(opt.get("dmin", 5)), Rc=Q.RC, sm=float(opt.get("sm", 0.05)), prec=opt.get("prec", "f8"), settle=0, K=0)
    t0, jobs = time.time(), []
    old = [(b.get("kind", b.get("island", b.get("electrode", ""))).split("#")[0], b["cell"]) for f in opt["from"].split(",") for b in json.load(open(os.path.join(HERE, f), encoding="utf-8"))["best"]]
    for i, k in enumerate(sys.argv[2].split(",")):
        s = spec(k.split("#")[0], 0)
        c = [q for kk, q in old if kk == s["name"]] or [old[0][1]]
        jobs.append((k, encode(s, c[0], o["dmin"]), o, int(opt.get("seed", 1)) + i))
    with ProcessPoolExecutor(2) as pool:
        best = list(pool.map(C.evolve, jobs))
    for b in best:
        b["gain"] = math.exp(b["rate"])
    dump(dict(tag=sys.argv[1], options=o, seconds=time.time() - t0, best=sorted(best, key=lambda b: -b["merit"])), "e1c_cmaload_%s.json" % sys.argv[1])
    for b in best:
        c = b["cell"]
        print("%-10s gain %.3f, worst phase %.2f, speed %.3f, density %.2f | stack %s, half lengths %s, lev %s, %s" % (b["kind"], b["gain"], b["record"]["worst"], b["speed"], b["density"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), {k: round(v, 2) for k, v in c["lev"].items()},
              " ".join("%s %.3f@%.0f" % (p[0], p[2], p[3]) for p in c["pump"])), flush=True)
    print("%.0f s" % (time.time() - t0))
