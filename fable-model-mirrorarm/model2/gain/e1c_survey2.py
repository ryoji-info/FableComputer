# -*- coding: utf-8 -*-
"""Second sitting.  E1(c): a second survey of random closed cells under law G (other random numbers than e1c_survey.py), with the pump of every cell brought to the limits.
Same random cells as in e1c_survey.py (stack, density, shares of the three stretches at random, lengths scaled so that the lowest or the second odd wave has a random frequency between 0.98 and 1.20 THz at rest).
e1c_survey.py used four fixed strengths of the pump, so most cells were judged far from the speed limit or beyond it.  Here the strength is a number of the cell:
start 0.22;  then it is scaled three times so that the steady speed comes to 0.357 or the lowest density to 0.305, whichever comes first (the last step only for the 120 best cells of every pump).
Counted: the best rate of a cell among its runs with speed <= 0.361 and density >= 0.299.
Written: the best cells of every pump, in the form that e1c_slope.py takes as starts.
usage: e1c_survey2.py <out> [cells=800] [seed=2] [n=30] [tps=0.85]"""
from e1c_survey import *

KINDS = {"Si+So in phase": "Si+So", "Si+So antiphase": "Si+So"}


def random_cells(want, rng, tps, modes=(1, 2)):
    base, tried = [], 0
    while len(base) < want:
        tried += 1
        r = rng.random(4)
        st = (math.exp(math.log(5) + r[0] * math.log(80 / 5)), math.exp(math.log(5) + r[1] * math.log(15 / 5)), math.exp(math.log(2) + r[2] * math.log(120 / 2)))
        share = rng.dirichlet([1.0, 1.0, 1.0])
        c = dict(stack=st, len=tuple(share * 600.0), lev={"T": math.exp(math.log(0.6) + r[3] * math.log(2.2 / 0.6)) - 1})
        if min(c["len"]) < 6:
            continue
        mode, aim = modes[tried % len(modes)], rng.uniform(0.98, 1.20)
        for _ in range(3):
            fr = float(odd_frequency(c)[mode - 1]) / aim
            c["len"] = tuple(v * fr for v in c["len"])
        if min(c["len"]) < 20 or max(c["len"]) > 450:
            continue
        base.append(dict(c, tau=TAU * tps / 0.85, mode=mode))
    return base, tried


if __name__ == "__main__":
    opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    seed, t0 = int(opt.get("seed", 2)), time.time()
    n, tps = int(opt.get("n", 30)), float(opt.get("tps", 0.85))
    base, tried = random_cells(int(opt.get("cells", 800)), np.random.default_rng(seed), tps)
    print("%d cells tuned to 1 THz out of %d tried, %.0f s" % (len(base), tried, time.time() - t0), flush=True)
    kw, names = dict(sm=0.1, prec="f4"), list(PUMPS)
    cnt = [counts_of(c["len"], n) for c in base]
    size = np.array([min(np.array(c["len"]) / k) for c, k in zip(base, cnt)])
    make = lambda p, i, a: dict({k: v for k, v in base[i].items() if k != "mode"}, pump=[(e, 2, float(a * f), ph) for e, f, ph in PUMPS[p]])
    A = {(p, i): 0.22 for p in names for i in range(len(base))}
    seen, runs = {}, 0
    with ProcessPoolExecutor(2) as pool:
        for step in range(4):
            keys = list(A)
            if step == 3:                                                              # the last step: only the best so far
                keys = []
                for p in names:
                    v = sorted(((max(r[0] for r in seen[p, i] if r[4]), i) for i in range(len(base)) if any(r[4] for r in seen[p, i])), reverse=True)
                    keys += [(p, i) for _, i in v[:120]]
            keys.sort(key=lambda k: size[k[1]])
            parts = [keys[j:j + 400] for j in range(0, len(keys), 400)]
            jobs = [([make(p, i, A[p, i]) for p, i in q], [cnt[i] for _, i in q], kw) for q in parts]
            for q, res in zip(parts, pool.map(batch, jobs)):
                for (p, i), (rate, u, h, turn, _) in zip(q, res):
                    a, runs = A[p, i], runs + 1
                    ok = u <= 0.361 and h >= 0.299 and rate > -8
                    seen.setdefault((p, i), []).append((rate, u, h, a, ok, turn))
                    h0 = min(1.0, 1.0 + base[i]["lev"]["T"])                             # lowest density at rest
                    if u >= 0.6 or h <= 0:                                             # the run ended early
                        f = 0.5
                    else:
                        f = min(0.357 / max(u, 0.02), (h0 - 0.305) / max(h0 - h, 1e-3))
                    A[p, i] = a * float(np.clip(f, 0.3, 2.5))
            print("step %d: %d runs so far, %.0f s" % (step + 1, runs, time.time() - t0), flush=True)
    rows = []
    for (p, i), v in seen.items():
        good = [r for r in v if r[4]]
        if good:
            r = max(good)
            rows.append(dict(kind=KINDS.get(p, p), pump=p, mode=base[i]["mode"], rate=r[0], speed=r[1], density=r[2], strength=r[3], turn=r[5], cell=make(p, i, r[3])))
    rows.sort(key=lambda r: -r["rate"])
    per = {p: [r for r in rows if r["pump"] == p] for p in names}
    dump(dict(options=opt, seed=seed, cells=len(base), tried=tried, runs=runs, seconds=time.time() - t0, best=[r for r in rows if r in per[r["pump"]][:12]], rates_inside_the_limits={p: [round(r["rate"], 4) for r in per[p]] for p in names}), "e1c_survey_%s.json" % sys.argv[1])
    for p in names:
        v = [r["rate"] for r in per[p]]
        print("%-16s %d cells inside the limits; best %s; share above -0.30: %.1f %%, above -0.20: %.1f %%" % (p, len(v), " ".join("%+.3f" % x for x in v[:6]), 100 * np.mean(np.array(v) > -0.30), 100 * np.mean(np.array(v) > -0.20)))
    for r in rows[:16]:
        c = r["cell"]
        print("%-16s wave %d: %+.3f per ps, speed %.3f, density %.2f, turn %.0f | stack %s, half lengths %s, T %+.2f, strength %.2f" % (r["pump"], r["mode"], r["rate"], r["speed"], r["density"], r["turn"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), c["lev"]["T"], r["strength"]))
    print("%.0f s" % (time.time() - t0))
