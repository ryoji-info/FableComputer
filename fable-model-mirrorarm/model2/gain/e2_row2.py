# -*- coding: utf-8 -*-
"""E2(ii): a row of eight arms with seven electrical stages, full time-domain program (first program) with thermal noise in every arm (scale 1).  As e2_row.py, with its own number of rows for every case (that file was never run).
The stage works one way, so the arms are computed one after another: the reads of arm n (slot k) set the levels of arm n+1 (its slot k; in the machine that slot comes one slot later: every arm runs on its own slot count, the clock is delivered to it with the same phase).
Stage:  x = projection of y on the axis that separates the bits, minus the threshold;  x' = x + s_stage N(0,1);  lam = 0.5 + s g x'/(2 M), cut to 0 ... 1;  s = +1 (plain) or -1 (NOT).
M, axis, threshold: from the noise-free pair of rows that runs through the 17 slots of Part VI's order (bits a and b), lam = 0 or 1.
Input: random bits (own fixed seed), slot 0 warms up and is not counted.
usage: e2_row2.py <arm> <friction ps> <clock> <read index 0..4> <grid> <out name> <case> [<case> ...] [slots=17] [arms=8] [noise=1] [seed=1] [kappa=0.45] [dtf=1.4]      case  g:s_stage(in read noise):plain|not[:rows]  (64 rows if not given)"""
from e2_tools import *


def calibrate(arm, tps, clock, j, grid, dtf=1.4, prec=torch.float32, seed=77, nr=64, noise=1.0, law=None, kappa=0.45):
    """axis, threshold, M (noise-free pair), read noise sigma (rms of the projection minus the noise-free one, 2 x nr rows with the thermal noise), all in one batch"""
    sw = np.array([[b[0] for b in SEQ], [b[1] for b in SEQ]], float)
    r = run_arm(arm, clock, np.concatenate([sw, np.repeat(sw, nr, 0)]), noise=np.r_[0.0, 0.0, np.full(2 * nr, noise)], seed=seed, m=grid, dt_factor=dtf, prec=prec, tps=tps, law=law, kappa=kappa)
    bits = sw.T[1:].astype(bool)
    Z = r["y"][1:, j, :2]
    a, th, M = axis_of(Z[~bits], Z[bits])
    X = proj(r["y"][1:, j, 2:], a, th)
    d, B = X - np.repeat(proj(Z, a, th), nr, 1), np.repeat(bits, nr, 1)
    lost = ~np.isnan(r["dead"][2:])
    d, B, X = d[:, ~lost], B[:, ~lost], X[:, ~lost]
    s = float(np.sqrt((d ** 2).mean()))
    return dict(axis=a, threshold=float(th), M=float(M), sigma=s, F=float(M / s), umax=float(r["umax"][:2].max()), hmin=float(r["hmin"][:2].min()), lost=int(lost.sum()), wrong=int(((X > 0) != B).sum()), slots=int(X.size), sigma0=float(np.sqrt((d[~B] ** 2).mean())),
                sigma1=float(np.sqrt((d[B] ** 2).mean())), npp=r["npp"], seconds=r["seconds"], umax_noise=float(r["umax"].max()), hmin_noise=float(r["hmin"].min()))


if __name__ == "__main__":
    arm, tps, clock, j, grid, name = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    raw = [c.split(":") for c in sys.argv[7:] if "=" not in c]
    cases = [(float(c[0]), float(c[1]), -1.0 if c[2] == "not" else 1.0) for c in raw]
    size = [int(c[3]) if len(c) > 3 else 64 for c in raw]
    ns, na, noise, seed, kappa, dtf = int(opt.get("slots", 17)), int(opt.get("arms", 8)), float(opt.get("noise", 1.0)), int(opt.get("seed", 1)), float(opt.get("kappa", 0.45)), float(opt.get("dtf", 1.4))
    if arm in ARMS:
        A = arm
    else:
        import e2_arm_design
        A = e2_arm_design.arm(arm)
    t0 = time.time()
    cal = calibrate(A, tps, clock, j, grid, kappa=kappa, dtf=dtf)
    print("%s, %.2f ps, clock %.3f, read end %.3f, grid %s: M %.4f, read noise %.4f (bit 0 %.4f, bit 1 %.4f), F %.2f, wrong %d of %d, lost rows %d, noise-free speed %.3f, density %.2f (with noise %.3f, %.2f) | %.0f s, %d steps per period" % (
        arm, tps, clock, READS[j], grid, cal["M"], cal["sigma"], cal["sigma0"], cal["sigma1"], cal["F"], cal["wrong"], cal["slots"], cal["lost"], cal["umax"], cal["hmin"], cal["umax_noise"], cal["hmin_noise"], time.time() - t0, cal["npp"]), flush=True)
    rng = np.random.default_rng(1000 + seed)
    bits = rng.integers(0, 2, (max(size), ns))
    bits[:, 0] = 0
    part = np.concatenate([[0], np.cumsum(size)])
    want = np.concatenate([bits[:k] for k in size]).astype(bool)                       # every case gets the same input bits
    lam = want.astype(float)                                                           # arm 1 gets the bit levels themselves
    a, th, M, sg = cal["axis"], cal["threshold"], cal["M"], cal["sigma"]
    g, s, sn = (np.repeat(np.array([c[k] for c in cases], float), size)[:, None] for k in range(3))
    hist, lost = [], np.zeros(len(lam), bool)
    for n in range(na):
        r = run_arm(A, clock, lam, noise=noise, seed=10000 * seed + n, m=grid, tps=tps, kappa=kappa, dt_factor=dtf)
        x = proj(r["y"][:, j], a, th).T                                                # [rows, slots]
        lost |= ~np.isnan(r["dead"])
        good = ~lost[:, None] & (np.arange(ns)[None] > 0)
        o = []
        for c in range(len(cases)):
            k = slice(part[c], part[c + 1])
            w = ((x[k] > 0) != want[k]) & good[k]
            xs = np.where(want[k], x[k], -x[k])[good[k]] / M                           # distance from the threshold on the right side, in units of M
            o.append(dict(g=cases[c][0], s_stage=cases[c][1], stage="NOT" if cases[c][2] < 0 else "plain", wrong=int(w.sum()), slots=int(good[k].sum()), lost=int(lost[k].sum()), mean=float(xs.mean()), lowest=float(xs.min()), spread=float(xs.std())))
        hist.append(o)
        print("arm %d | %.0f s | %s" % (n + 1, time.time() - t0, "  ".join("[g %.3g s %.3g %s: wrong %d/%d, distance %.2f, lowest %.2f%s]" % (q["g"], q["s_stage"], q["stage"], q["wrong"], q["slots"], q["mean"], q["lowest"], ", lost %d" % q["lost"] if q["lost"] else "") for q in o)), flush=True)
        dump(dict(arm=arm, tau_ps=tps, clock=clock, read_end=READS[j], grid=grid, dtf=dtf, noise=noise, seed=seed, kappa=kappa, calibration={k: v if k != "axis" else [v.real, v.imag] for k, v in cal.items()}, arms=hist), "e2_row_%s.json" % name)
        if n < na - 1:
            xs = x + s * sg * rng.standard_normal(x.shape)
            lam = np.clip(0.5 + sn * g * xs / (2 * M), 0.0, 1.0)
            want = want ^ (sn < 0)
            lam[:, 0] = want[:, 0]                                                     # slot 0 warms up at the level of its bit
