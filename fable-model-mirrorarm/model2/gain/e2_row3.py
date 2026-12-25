# -*- coding: utf-8 -*-
"""Second sitting.  E2(ii): the row of eight arms in the full simulation, as e2_row2.py, with one more kind of stage:
  centre:  a plain stage whose threshold lies where the arm's read is when its levels are at lam = 0.5 (measured here first: x_half, noise-free, all slots at lam = 0.5).  The final read of arm 8 is judged against the usual threshold (middle between the two bits).
usage: e2_row3.py <arm> <friction ps> <clock> <read index 0..4> <grid> <out name> <case> [<case> ...] [slots=17] [arms=8] [seed=1] [kappa=0.45] [dtf=1.6]      case  g:s_stage(in read noise):plain|not|centre[:rows]"""
from e2_row2 import *

if __name__ == "__main__":
    arm, tps, clock, j, grid, name = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    raw = [c.split(":") for c in sys.argv[7:] if "=" not in c]
    kinds = [c[2] for c in raw]
    cases = [(float(c[0]), float(c[1]), -1.0 if c[2] == "not" else 1.0) for c in raw]
    size = [int(c[3]) if len(c) > 3 else 64 for c in raw]
    ns, na, seed, kappa, dtf = int(opt.get("slots", 17)), int(opt.get("arms", 8)), int(opt.get("seed", 1)), float(opt.get("kappa", 0.45)), float(opt.get("dtf", 1.6))
    A, t0 = ARMS[arm], time.time()
    cal = calibrate(A, tps, clock, j, grid, kappa=kappa, dtf=dtf)
    a, th, M, sg = cal["axis"], cal["threshold"], cal["M"], cal["sigma"]
    h = run_arm(A, clock, np.full((2, 6), 0.5), noise=0.0, m=grid, tps=tps, kappa=kappa, dt_factor=dtf)
    x_half = float(proj(h["y"][-1, j, 0], a, th))
    print("%s, %.2f ps, clock %.3f, read end %.3f, grid %s: M %.4f, read noise %.4f, F %.2f, wrong %d of %d, lost rows %d; the read at lam = 0.5 lies at %+.3f M | %.0f s" % (arm, tps, clock, READS[j], grid, M, sg, cal["F"], cal["wrong"], cal["slots"], cal["lost"], x_half / M, time.time() - t0), flush=True)
    rng = np.random.default_rng(1000 + seed)
    bits = rng.integers(0, 2, (max(size), ns))
    bits[:, 0] = 0
    part = np.concatenate([[0], np.cumsum(size)])
    want = np.concatenate([bits[:k] for k in size]).astype(bool)
    lam = want.astype(float)
    g, s, sn = (np.repeat(np.array([c[k] for c in cases], float), size)[:, None] for k in range(3))
    off = np.repeat(np.array([x_half if k == "centre" else 0.0 for k in kinds]), size)[:, None]
    hist, lost = [], np.zeros(len(lam), bool)
    for n in range(na):
        r = run_arm(A, clock, lam, noise=1.0, seed=10000 * seed + n, m=grid, tps=tps, kappa=kappa, dt_factor=dtf)
        x = proj(r["y"][:, j], a, th).T
        lost |= ~np.isnan(r["dead"])
        good = ~lost[:, None] & (np.arange(ns)[None] > 0)
        o = []
        for c in range(len(cases)):
            k = slice(part[c], part[c + 1])
            w = ((x[k] > 0) != want[k]) & good[k]
            wc = ((x[k] > off[k]) != want[k]) & good[k]
            xs = np.where(want[k], x[k], -x[k])[good[k]] / M
            o.append(dict(g=cases[c][0], s_stage=cases[c][1], stage={"not": "NOT"}.get(kinds[c], kinds[c]), wrong=int(w.sum()), wrong_against_the_stage_threshold=int(wc.sum()), slots=int(good[k].sum()), lost=int(lost[k].sum()), mean=float(xs.mean()), lowest=float(xs.min()), spread=float(xs.std())))
        hist.append(o)
        print("arm %d | %.0f s | %s" % (n + 1, time.time() - t0, "  ".join("[g %.3g s %.3g %s: wrong %d/%d, distance %.2f, lowest %.2f%s]" % (q["g"], q["s_stage"], q["stage"], q["wrong"], q["slots"], q["mean"], q["lowest"], ", lost %d" % q["lost"] if q["lost"] else "") for q in o)), flush=True)
        dump(dict(arm=arm, tau_ps=tps, clock=clock, read_end=READS[j], grid=grid, dtf=dtf, noise=1.0, seed=seed, kappa=kappa, x_half=x_half, x_half_in_M=x_half / M, calibration={k: v if k != "axis" else [v.real, v.imag] for k, v in cal.items()}, arms=hist), "e2_row_%s.json" % name)
        if n < na - 1:
            xs = x - off + s * sg * rng.standard_normal(x.shape)
            lam = np.clip(0.5 + sn * g * xs / (2 * M), 0.0, 1.0)
            want = want ^ (sn < 0)
            lam[:, 0] = want[:, 0]
