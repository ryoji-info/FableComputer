# -*- coding: utf-8 -*-
"""E2(ii), first step: everything that the row of arms needs to know about one arm, from the full program:
 for every clock 2 x nr rows of 17 slots with random levels (half of the rows: random bits, lam = 0 or 1; the other half: lam uniform in 0 ... 1), once without and once with the thermal noise of scale 1.
Written: axis, threshold, M (from the noise-free bit rows), the read noise, the answer x(lam now, lam of the slot before) as a fitted polynomial with its misfit, and the noise as a function of lam.
usage: e2_map.py <arm> <friction ps> <grid> <out name> <clock> [...] [nr=32] [seed=5] [law=G]"""
from e2_tools import *


def arm_from_file(name):
    if name in ARMS:
        return ARMS[name]
    import e2_arm_design
    return e2_arm_design.arm(name)


if __name__ == "__main__":
    arm, tps, grid, name = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
    opt = dict(a.split("=") for a in sys.argv[5:] if "=" in a)
    CL = [float(a) for a in sys.argv[5:] if "=" not in a]
    nr, seed, law = int(opt.get("nr", 32)), int(opt.get("seed", 5)), opt.get("law", "G")
    A, t0 = arm_from_file(arm), time.time()
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, (nr, 17)).astype(float)
    sw = np.array([[b[0] for b in SEQ], [b[1] for b in SEQ]], float)
    bits[:2] = sw                                                                       # the two rows of Part VI's order are among them
    uni = rng.random((nr, 17))
    lam = np.concatenate([bits, uni])
    out = []
    k0 = len(lam)
    full = run_arm(A, np.repeat(CL, 2 * k0), np.tile(lam, (2 * len(CL), 1)), noise=np.tile(np.repeat([0.0, 1.0], k0), len(CL)), seed=seed, m=grid, tps=tps, law=law)      # all clocks, without and with noise, in one batch
    print("%d rows of 17 slots in %.0f s" % (2 * k0 * len(CL), time.time() - t0), flush=True)
    cut = lambda i: {k: (v[..., i * k0:(i + 1) * k0] if isinstance(v, np.ndarray) else v) for k, v in full.items()}
    for ic, c in enumerate(CL):
        z, r = cut(2 * ic), cut(2 * ic + 1)
        ok = np.isnan(r["dead"])
        rec = dict(arm=arm, tau_ps=tps, grid=grid, clock=c, speed=float(z["umax"].max()), density=float(z["hmin"].min()), speed_noise=float(r["umax"].max()), density_noise=float(r["hmin"].min()), lost=int((~ok).sum()), rows=len(lam), steps_per_period=r["npp"], reads=[])
        b = bits[:, 1:].T.astype(bool)
        for j, te in enumerate(READS):
            Z = z["y"][1:, j, :nr]
            a, th, M = axis_of(Z[~b], Z[b])
            X, Xn = proj(z["y"][1:, j], a, th).T, proj(r["y"][1:, j], a, th).T         # [rows, slots 1..16]
            L1, L0 = lam[:, 1:], lam[:, :-1]
            f = [np.ones_like(L1)] + [L1 ** k for k in range(1, 6)] + [L0, L0 ** 2, L0 * L1, L0 ** 2 * L1, L0 * L1 ** 2]
            F = np.stack([v.ravel() for v in f], 1)
            co, *_ = np.linalg.lstsq(F, X.ravel(), rcond=None)
            mis = (F @ co - X.ravel())
            d = (Xn - X)[ok]
            db = d[:int(ok[:nr].sum())]
            bb = bits[:, 1:][ok[:nr]].astype(bool)
            sig = float(np.sqrt((db ** 2).mean()))
            q = np.minimum((L1[ok] * 5).astype(int), 4)
            un = np.arange(len(lam))[ok] >= nr
            by = [float(np.sqrt((d[un][q[un] == k] ** 2).mean())) for k in range(5)]
            corr = float((d[:, 1:] * d[:, :-1]).mean() / (d ** 2).mean())
            wrong = int(((Xn[:nr][ok[:nr]] > 0) != bb).sum())
            rec["reads"].append(dict(read_end=te, axis=[a.real, a.imag], threshold=float(th), M=float(M), sigma=sig, sigma_bit0=float(np.sqrt((db[~bb] ** 2).mean())), sigma_bit1=float(np.sqrt((db[bb] ** 2).mean())), sigma_by_level=by, mean_shift_by_noise=float(d.mean()), F=float(M / sig), wrong=wrong,
                                     slots=int(bb.size), correlation_with_the_slot_before=corr, fit=co.tolist(), misfit_rms=float(np.sqrt((mis ** 2).mean())), misfit_max=float(np.abs(mis).max()), kurtosis=float(((d - d.mean()) ** 4).mean() / d.var() ** 2)))
            o = rec["reads"][-1]
            print("%s %.2f ps clock %.3f read end %.3f: M %.4f, noise %.4f (bit 0 %.4f, bit 1 %.4f; by level %s), F %.2f, wrong %d of %d, lost rows %d; fit misfit rms %.5f, largest %.4f; correlation %.2f, kurtosis %.2f, mean shift %.4f | speed %.3f, density %.2f (with noise %.3f, %.2f) | %.0f s" % (
                arm, tps, c, te, M, sig, o["sigma_bit0"], o["sigma_bit1"], np.round(by, 4), o["F"], wrong, bb.size, rec["lost"], o["misfit_rms"], o["misfit_max"], corr, o["kurtosis"], o["mean_shift_by_noise"], rec["speed"], rec["density"], rec["speed_noise"], rec["density_noise"], time.time() - t0), flush=True)
        out.append(rec)
        dump(out, "e2_map_%s.json" % name)
