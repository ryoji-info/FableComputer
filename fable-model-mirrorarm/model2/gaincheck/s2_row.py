# -*- coding: utf-8 -*-
"""Claim 3 (second sitting): a row of arms with electrical stages between them, full simulation with thermal noise in every arm and slot, in my own program (arm2.py).
What is built (from PLAN2 and from the words of lane D's report, not from its code):
  - arm A85, clock +-c on the halves of the top gate, 17 slots, slot 0 warms up; the arms are computed one after another; every arm counts its own slots.
  - calibration: two noise-free rows with the bits of input a and of input b in Part VI's order of the 16 changes; axis = direction from the mean read of bit 0 to the mean read of bit 1; M = half of the distance between the nearest reads of the two bits
    along the axis; threshold in the middle between them; read noise = rms along the axis over 2 x nr rows with noise.
  - stage: x = place of the read on the axis minus the threshold;  lambda = 0.5 + s g (x + s_stage x read noise x N(0,1)) / (2 M), cut to 0 ... 1,  s = +1 (plain) or -1 (NOT);  'centre': the threshold of the stage lies where the read is at lambda = 0.5.
  - the levels of the three S gates of the next arm: bit 0 + lambda (bit 1 - bit 0), with the plan's edge (centre 54.0, width 6.0).
usage: s2_row.py <name> <friction 0.85|0.40> <clock> <cells per half> <steps per period> <seed> <case> [<case> ...] [key=value ...]
   case  g:s_stage:plain|not|centre[:rows]     keys: arms=8 slots=17 nr=32 read=42.864 threads=2 noise=1 spread=0 (percent, every arm of the row gets its own random errors of all lengths) only=stage kappa=0.45"""
import sys
from multiprocessing import Pool

from arm2 import *

SEQ = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]


POOL = None


def _part(a):
    B, lam, clock, slots, kw = a
    o = run(B, lam, clock, slots, **kw)
    return {k: o[k] for k in ("y", "umax", "hmin", "dead", "seconds")}


def simulate(lam, clock, seed, threads=2, noise=1.0, **kw):
    """lam [slots, rows] -> reads [slots, rows], largest speed, lowest density, time of loss;  the rows are shared out over the processes"""
    B = lam.shape[1]
    parts = [p for p in np.array_split(np.arange(B), threads) if len(p)]
    jobs = [(len(p), lam[:, p], clock, lam.shape[0], dict(kw, scale=noise, seed=(seed, k))) for k, p in enumerate(parts)]
    o = list(POOL.map(_part, jobs)) if len(jobs) > 1 else [_part(j) for j in jobs]
    cat = lambda k: np.concatenate([q[k] for q in o], -1)
    return cat("y")[0], cat("umax"), cat("hmin"), cat("dead"), max(q["seconds"] for q in o)


def axis_of(z0, z1):
    a = z1.mean() - z0.mean()
    a = a / abs(a)
    p0, p1 = (z0 * np.conj(a)).real, (z1 * np.conj(a)).real
    return a, 0.5 * (p0.max() + p1.min()), 0.5 * (p1.min() - p0.max())


if __name__ == "__main__":
    name, fr, clock, N, npp, seed = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    cases = [c.split(":") for c in sys.argv[7:] if "=" not in c]
    cases = [(float(c[0]), float(c[1]), c[2], int(c[3]) if len(c) > 3 else 64) for c in cases]
    na, ns, nr, th_, noise = int(opt.get("arms", 8)), int(opt.get("slots", 17)), int(opt.get("nr", 32)), int(opt.get("threads", 2)), float(opt.get("noise", 1.0))
    spread, kappa = float(opt.get("spread", 0)), float(opt.get("kappa", 0.45))
    POOL = Pool(th_)
    tau = {0.85: TAU, 0.40: 1.6169}[fr]
    reads = (float(opt.get("read", READ)),)
    base = dict(A85, kappa=kappa)
    kw = dict(N=N, npp=npp, tau=tau, reads=reads, threads=th_, arm=base)
    tic = time.time()
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
    # ---------------------------------------------- calibration
    sw = np.array(SEQ, float)                                                     # [slots, 2]: bits of input a and of input b
    y0, u0, h0, d0, _ = simulate(sw, clock, 0, noise=0.0, **dict(kw, threads=1))
    bits = sw[1:] > 0.5
    a, th, M = axis_of(y0[1:][~bits], y0[1:][bits])
    pr = lambda z: (z * np.conj(a)).real - th
    yh, _, _, _, _ = simulate(np.full((3, 1), 0.5), clock, 0, noise=0.0, hold=False, **dict(kw, threads=1))
    mid = pr(yh[2, 0])                                                             # read at lambda = 0.5, held
    yn, un, hn, dn, sec = simulate(np.repeat(sw, nr, 1), clock, 900 + seed, noise=noise, **kw)
    ok = np.isnan(dn)
    e = pr(yn[1:]) - np.repeat(pr(y0[1:]), nr, 1)
    bn = np.repeat(bits, nr, 1)
    sg = float(np.sqrt((e[:, ok] ** 2).mean()))
    wr = int(((pr(yn[1:]) > 0) != bn)[:, ok].sum())
    cal = dict(M=float(M), sigma=sg, F=float(M / sg), sigma0=float(np.sqrt((e[:, ok][~bn[:, ok]] ** 2).mean())), sigma1=float(np.sqrt((e[:, ok][bn[:, ok]] ** 2).mean())), mid=float(mid / M), speed=float(u0.max()), density=float(h0.min()), speed_noise=float(un.max()), density_noise=float(hn.min()),
               lost=int((~ok).sum()), wrong=wr, reads=int(ok.sum() * len(bits)), axis=[a.real, a.imag], threshold=float(th), wave_unequal=float(abs(y0[1:][bits].mean() - y0[1:][~bits].mean())))
    print("calibration: M %.4f, read noise %.5f (bit 0 %.5f, bit 1 %.5f; statistical error %.1f %%), F %.1f, read at lambda 0.5: %+.3f M, wrong %d of %d, lost rows %d; speed %.3f, density %.3f (with noise %.3f, %.3f); %.0f s for %d rows" % (
        M, sg, cal["sigma0"], cal["sigma1"], 100 / math.sqrt(2 * ok.sum() * len(bits)), cal["F"], cal["mid"], wr, cal["reads"], cal["lost"], cal["speed"], cal["density"], cal["speed_noise"], cal["density_noise"], sec, 2 * nr), flush=True)
    # ---------------------------------------------- the row
    rng = np.random.default_rng([77, seed])
    size = [c[3] for c in cases]
    cut = np.concatenate([[0], np.cumsum(size)])
    first = rng.integers(0, 2, (ns, max(size))).astype(bool)
    want = np.concatenate([first[:, :k] for k in size], 1)                         # every case gets the same bits
    lam = want.astype(float)
    g, s = [np.concatenate([np.full(k, c[i]) for c, k in zip(cases, size)]) for i in (0, 1)]
    inv = np.concatenate([np.full(k, c[2] == "not") for c, k in zip(cases, size)])
    off = np.concatenate([np.full(k, mid if c[2] == "centre" else 0.0) for c, k in zip(cases, size)])
    lost = np.zeros(len(g), bool)
    hist, geo = [], []
    er = np.random.default_rng([5, seed])
    for n in range(na):
        arm = base
        if spread:
            f = 1 + 0.01 * spread * er.standard_normal(3)
            arm = dict(base, len=tuple(float(v) for v in np.array(base["len"]) * f))
            geo.append(arm["len"])
        y, um, hm, dead, sec = simulate(lam, clock, 1000 * seed + n, noise=noise, **dict(kw, arm=arm))
        x = pr(y)
        lost |= ~np.isnan(dead)
        o = []
        for c, k in zip(cases, range(len(cases))):
            j = np.arange(cut[k], cut[k + 1])
            j = j[~lost[j]]
            d = np.where(want[1:, j], x[1:, j], -x[1:, j]) / M
            o.append(dict(g=c[0], s_stage=c[1], kind=c[2], wrong=int((d <= 0).sum()), slots=int(d.size), lost=int(lost[cut[k]:cut[k + 1]].sum()), mean=float(d.mean()), lowest=float(d.min()), spread=float(d.std())))
        hist.append(dict(cases=o, speed=float(um.max()), density=float(hm.min())))
        print("arm %d | %5.0f s | " % (n + 1, time.time() - tic) + "  ".join("[%g:%g:%s wrong %d/%d mean %.3f lowest %.2f%s]" % (q["g"], q["s_stage"], q["kind"], q["wrong"], q["slots"], q["mean"], q["lowest"], " lost %d" % q["lost"] if q["lost"] else "") for q in o) + "  speed %.3f density %.3f" % (um.max(), hm.min()), flush=True)
        json.dump(dict(command=" ".join(sys.argv[1:]), calibration=cal, arms=hist, spread_lengths=geo, seconds=time.time() - tic, complete=n == na - 1), open(os.path.join(HERE, "s2_row_%s.json" % name), "w"), indent=1)
        xs = x - off + s * sg * rng.standard_normal(x.shape)
        lam = np.clip(0.5 + np.where(inv, -1.0, 1.0) * g * xs / (2 * M), 0.0, 1.0)
        want = want ^ inv
        lam[0] = want[0]                                                           # slot 0 warms up at the level of its own bit
    print("end %s, %.0f s" % (time.strftime("%H:%M:%S"), time.time() - tic))
