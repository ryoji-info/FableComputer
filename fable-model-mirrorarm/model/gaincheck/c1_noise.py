# -*- coding: utf-8 -*-
"""Thermal noise (plan, section 4).  (a) rest test: quarter cell 5/5/5, level 0, W = 1 um, reading at the wall: rms per quadrature, to compare with 0.008232 / 0.006870 / 0.005795 at R = 0 / 57.2 / 150 ohm um.
(b) claim 1: run B's cell and the two cells with a wire at each end, W = 0.686 um: weak input at its best phase, 128 rows each, noise from 6 periods before the slot on."""
import os; import json
import sys
import time
import warnings

from c1_slot import *

warnings.filterwarnings("ignore")


def theta(W_um, T=353.0):
    return KB * T / (1e16 * LU * 1e-9 * W_um * 1e-6 * HBAR * KF / VF * SU ** 2)


def attach(d, W_um, seed, wall_free=True):
    th = theta(W_um)
    rng = np.random.default_rng(seed)
    tau = 1 / d.it
    aq = np.sqrt(2 * th / (tau * d.wt * d.dt))
    aP = np.sqrt(2 * th * (d.nup * TEE) / (TEE ** 2 * d.wt * d.dt))
    if wall_free:                                                               # no random stress at the end points themselves
        aP = aP.copy()
        aP[-1, -1] = 0
        aP[0, 0] = 0
    z = d.zl if d.loads else d.zs                                               # the contact's own noise voltage, 4 k T R
    nh = max(1, int(round(0.02 / d.dt)))                                       # the contact's voltage is held for 0.02 units (5 fs): white far beyond the waves here
    aV = np.sqrt(2 * th * z / (nh * d.dt))
    keep = [None]

    def noise():
        if d.n % nh == 0 or keep[0] is None:
            keep[0] = aV * rng.standard_normal((2, d.B))
        return aq * rng.standard_normal(d.h.shape), aP * rng.standard_normal(d.h.shape), keep[0]
    d.noise = noise
    return d


def wall(d, side):
    """V = m K (h - h_ref) - (m/h) P at a wall"""
    i, e = (-1, -1) if side > 0 else (0, 0)
    Vt = d.V(d.t)
    V = np.broadcast_to(Vt, d.h.shape)[i, e] if isinstance(Vt, np.ndarray) else 0.0
    return d.mK[i, e] * (d.h[i, e] - d.hs[i, e]) - V - d.m[i, e] / d.h[i, e] * d.P[i, e]


def wall_norm(d, i, e):
    s = 1j * d.w0
    return d.m[i, e] * (d.K[i, e] + d.nup[0, 0] * TEE / (1 + s * TEE) * s)


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "rest":
        p, ne = 4, (4, 3, 4)
        nb = 64
        rows = [dict(geom="quarter", stack=(5, 5, 5), len=MAIN, form="P", src="both", R=R) for R in (0.0, 57.2, 150.0) for _ in range(nb)]
        d = attach(DG(rows, ne=ne, p=p), 1.0, 5)
        t0 = time.time()
        for _ in range(8 * d.npp):
            d.step1()
        nper = 24
        acc = np.zeros((nper, d.B), complex)
        for k in range(nper):
            for i in range(d.npp):
                acc[k] += wall(d, 1) * np.exp(-1j * d.w0 * d.t) * 2j / d.npp
                d.step1()
        Z = acc / wall_norm(d, -1, -1)
        for j, (R, ref) in enumerate(((0.0, 0.008232), (57.2, 0.006870), (150.0, 0.005795))):
            z = Z[:, j * nb:(j + 1) * nb]
            r = math.sqrt((np.abs(z) ** 2).mean() / 2)
            print("R %.1f: rms per quadrature %.6f (plan %.6f), ratio %.4f; expected scatter about %.1f %%; %.0f s" % (R, r, ref, r / ref, 100 / math.sqrt(2 * nper * nb) * 1.3, time.time() - t0), flush=True)
    else:
        W = 0.686
        p, ne = (3, (6, 5, 2)) if len(sys.argv) > 2 else (4, (5, 4, 3))
        nb = 128
        res = {}
        pick = sys.argv[2:]
        FOUND = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "search_c2_W.json")))["best"]["row"]
        FOUND = dict(FOUND, dr=[(q[0], q[1], q[2] * float(__import__("os").environ.get("GC_FSCALE", 1)), q[3], "win") for q in FOUND["dr"]])
        for name, row in [c for c in (("closed cell of run B", cellB(kw=20)), ("wire, free stack", cellFree(kw=20)), ("wire, fixed stack", cellFixed(kw=20)), ("wire, pump x 0.9, free stack", cellFree(0.9, kw=20)), ("found cell W, step 10 nm", FOUND)) if not pick or any(q in c[0] for q in pick)]:
            v = 0.01
            o, _ = [], None
            q = run_slot([dict(row, dr=row["dr"] + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]) for ph in (0.0, 90.0)], ne=ne, p=p)
            Z = q["Z"][38.864]
            if row.get("load"):
                gS, gG, tS, tG = stack(row["stack"])
                fac = (1 - tS) / stiff(1.0, gS)
                odd = 0.5 * (Z[3] - Z[2]) * fac
            else:
                odd = 0.5 * (Z[1] - Z[0])
            M = np.array([[odd[0].real, odd[1].real], [odd[0].imag, odd[1].imag]]) / v
            U, S, Vh = np.linalg.svd(M)
            best = math.degrees(math.atan2(Vh[0, 1], Vh[0, 0]))
            ax = U[:, 0]
            rows = []
            for sg in (0.0, 1.0):
                for _ in range(nb):
                    rows.append(dict(row, dr=row["dr"] + ([("SoR", 1, sg * v, best, "win"), ("SoL", 1, -sg * v, best, "win")] if sg else [])))
            t0 = time.time()
            d = attach(DG(rows, ne=ne, p=p), W, 11)
            d.n = -6 * d.npp
            d.t = d.n * d.dt
            ts, ys = [], []
            um = np.zeros(d.B)
            while d.t <= 38.864 + d.dt:
                if d.t > 38.864 - d.T0 - 3 * d.dt:
                    if row.get("load"):
                        y = 0.5 * (d.Uw[1] - d.Uw[0]) * fac
                    else:
                        y = 0.5 * (wall(d, 1) - wall(d, -1))
                    ts.append(d.t), ys.append(y.copy())
                if d.n % 8 == 0:
                    um = np.maximum(um, np.abs(d.q / d.h).max((0, 1)))
                    d.check()
                d.step1()
            Z = phasor(np.array(ts), np.array(ys), 38.864)
            if not row.get("load"):
                Z = Z / wall_norm(d, -1, -1)
            a = Z.real * ax[0] + Z.imag * ax[1]
            b = -Z.real * ax[1] + Z.imag * ax[0]
            on = a[nb:] * np.sign(a[nb:].mean())
            res[name] = dict(gain=[float(s) for s in S], best_phase=best, mean=float(on.mean()), sd=float(on.std()), sd0=float(a[:nb].std()), sd0_weak=float(b[:nb].std()), wrong=int((on < 0).sum()), rows=nb, dead=int((~np.isnan(d.dead)).sum()), speed_median=float(np.median(um)), speed_max=float(um.max()))
            print(name, json.dumps(res[name]), "%.0f s" % (time.time() - t0), flush=True)
        json.dump(res, open("c1_noise%s%s.json" % ("" if not pick else "_" + pick[0], __import__("os").environ.get("GC_FSCALE", "")), "w"), indent=1)
