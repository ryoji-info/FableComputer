# -*- coding: utf-8 -*-
"""E2(ii): a row of eight arms with seven electrical stages, full time-domain program (first program) with thermal noise in every arm (scale 1).
The stage works one way, so the arms are computed one after another: the reads of arm n (slot k) set the levels of arm n+1 (its slot k; in the machine that slot comes one slot later: every arm runs on its own slot count, the clock is delivered to it with the same phase).
Stage:  x = projection of y on the axis that separates the bits, minus the threshold;  x' = x + s_stage N(0,1);  lam = 0.5 + s g x'/(2 M), cut to 0 ... 1;  s = +1 (plain) or -1 (NOT).
M, axis, threshold: from the noise-free row that runs through the 17 slots of Part VI's order (bits a and b), lam = 0 or 1.
Cases are run side by side: rows = cases x 64.  Input: random bits (own fixed seed), slot 0 warms up and is not counted.
usage: e2_row.py <arm> <friction ps> <clock> <read index 0..4> <grid> <out name> <case> [<case> ...] [rows=64] [slots=17] [arms=8] [noise=1] [seed=1]      case  g:s_stage(in read noise):plain|not"""
import os; from e2_tools import *


def calibrate(arm, tps, clock, j, grid, dtf=1.4, prec=torch.float32, seed=77, nr=64, noise=1.0, law=None):
    """axis, threshold, M (noise-free, the two rows of Part VI's order), read noise sigma (rms of the projection minus the noise-free one, 2 x nr rows with the thermal noise)"""
    sw = np.array([[b[0] for b in SEQ], [b[1] for b in SEQ]], float)
    z = run_arm(arm, clock, sw, m=grid, dt_factor=dtf, prec=prec, tps=tps, law=law)
    Z, bits = z["y"][1:, j], sw.T[1:].astype(bool)
    a, th, M = axis_of(Z[~bits], Z[bits])
    r = run_arm(arm, clock, np.repeat(sw, nr, 0), noise=noise, seed=seed, m=grid, dt_factor=dtf, prec=prec, tps=tps, law=law)
    d = proj(r["y"][1:, j], a, th) - np.repeat(proj(Z, a, th), nr, 1)
    lost = ~np.isnan(r["dead"])
    s = float(np.sqrt((d[:, ~lost] ** 2).mean()))
    wrong = int(((proj(r["y"][1:, j], a, th) > 0) != np.repeat(bits, nr, 1))[:, ~lost].sum())
    return dict(axis=a, threshold=float(th), M=float(M), sigma=s, F=float(M / s), umax=float(z["umax"].max()), hmin=float(z["hmin"].min()), lost=int(lost.sum()), wrong=wrong, slots=int(16 * (2 * nr - lost.sum())), sigma0=float(np.sqrt((d[:, ~lost][~np.repeat(bits, nr, 1)[:, ~lost]] ** 2).mean())),
                sigma1=float(np.sqrt((d[:, ~lost][np.repeat(bits, nr, 1)[:, ~lost]] ** 2).mean())), npp=r["npp"], seconds=r["seconds"], umax_noise=float(r["umax"].max()), hmin_noise=float(r["hmin"].min()))


if __name__ == "__main__":
    arm, tps, clock, j, grid, name = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    cases = [(float(c.split(":")[0]), float(c.split(":")[1]), -1.0 if c.split(":")[2] == "not" else 1.0) for c in sys.argv[7:] if "=" not in c]
    nr, ns, na, noise, seed = int(opt.get("rows", 64)), int(opt.get("slots", 17)), int(opt.get("arms", 8)), float(opt.get("noise", 1.0)), int(opt.get("seed", 1))
    A = arm
    if arm.startswith("A"):
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design", "design_choice2.json"), encoding="utf-8"))
        A = arm_from_design(d, arm)
    t0 = time.time()
    cal = calibrate(A, tps, clock, j, grid)
    print("%s, clock %.3f, read end %.3f, grid %s: M %.4f, read noise %.4f (bit 0 %.4f, bit 1 %.4f), F %.2f, wrong %d of %d, lost rows %d, noise-free speed %.3f, density %.2f | %.0f s, %d steps per period" % (
        arm, clock, READS[j], grid, cal["M"], cal["sigma"], cal["sigma0"], cal["sigma1"], cal["F"], cal["wrong"], cal["slots"], cal["lost"], cal["umax"], cal["hmin"], time.time() - t0, cal["npp"]), flush=True)
    rng = np.random.default_rng(1000 + seed)
    bits = rng.integers(0, 2, (nr, ns))
    bits[:, 0] = 0
    lam = np.tile(bits.astype(float), (len(cases), 1))                                 # arm 1 gets the bit levels themselves
    a, th, M, sg = cal["axis"], cal["threshold"], cal["M"], cal["sigma"]
    g, s, sn = [np.repeat(np.array(cases, float)[:, k], nr)[:, None] for k in range(3)]
    want = np.tile(bits, (len(cases), 1)).astype(bool)
    hist, lost = [], np.zeros(len(lam), bool)
    for n in range(na):
        r = run_arm(A, clock, lam, noise=noise, seed=10000 * seed + n, m=grid, tps=tps, reads=READS)
        x = proj(r["y"][:, j], a, th).T                                                # [rows, slots]
        lost |= ~np.isnan(r["dead"])
        good = ~lost[:, None] & (np.arange(ns)[None] > 0)
        o = []
        for c in range(len(cases)):
            k = slice(c * nr, (c + 1) * nr)
            w = ((x[k] > 0) != want[k]) & good[k]
            xs = np.where(want[k], x[k], -x[k])[good[k]] / M                           # distance on the right side, in units of M
            o.append(dict(case=cases[c], wrong=int(w.sum()), slots=int(good[k].sum()), lost=int(lost[k].sum()), mean=float(xs.mean()), lowest=float(xs.min()), spread=float(xs.std())))
        hist.append(o)
        print("arm %d | %.0f s | %s" % (n + 1, time.time() - t0, "  ".join("g %.3g s %.3g %s: wrong %d/%d, distance %.2f (lowest %.2f)%s" % (q["case"][0], q["case"][1], "NOT" if q["case"][2] < 0 else "", q["wrong"], q["slots"], q["mean"], q["lowest"], " lost %d" % q["lost"] if q["lost"] else "") for q in o)), flush=True)
        dump(dict(arm=arm, tau_ps=tps, clock=clock, read_end=READS[j], grid=grid, noise=noise, seed=seed, calibration={k: v if k != "axis" else [v.real, v.imag] for k, v in cal.items()}, cases=cases, arms=hist), "e2_row_%s.json" % name)
        if n < na - 1:
            xs = x + s * sg * rng.standard_normal(x.shape)
            lam = np.clip(0.5 + sn * g * xs / (2 * M), 0.0, 1.0)
            lam[:, 0] = np.where(want[:, 0] ^ (sn[:, 0] < 0), 1.0, 0.0)                 # slot 0 warms up
            want = want ^ (sn < 0)
