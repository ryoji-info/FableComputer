# -*- coding: utf-8 -*-
"""Design "one unit": a pair of Part IV, m times smaller, with its two ends on the arm's own two read strips.
The arm is clocked as Part VII has it (A85S), the bits are the S gates' levels.
A reference current of the clock's frequency centres the threshold between the two bits; the pump's phase puts the pair's axis on the difference of the two bits.

stages:
  cal   m list, three pump phases around the one worked out from the held strip, two reference currents, both bits, no noise
        -> pump phase and reference per m (file <stem>_cal.json)
  ver   the chosen settings, both bits, no noise, to 16 ps: does the pair latch each bit, how fast, what the arm does
  noise the chosen settings for one m: 2 rows without noise and N rows per bit with Part IV's noise -> F
usage: python a1.py <stage> <friction ps> <stem> [key=value ...]   keys: m=1,2,4,8  N=48  ton=5  edge=3  tend=...  seed=5  V=0.94  pump=0.25  cext=0"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import numpy as np

import joint as J

HELD = {0.85: (0.5031, 140.9, 0.4727, 71.6), 0.40: (0.5245, 148.2, 0.5311, 106.6)}     # strip read of bit 0 and bit 1, strip held (package, repeated here)
stage, tau, stem = sys.argv[1], float(sys.argv[2]), sys.argv[3]
kw = dict(a.split("=", 1) for a in sys.argv[4:])
ms = [float(v) for v in kw.get("m", "1,2,4,8").split(",")]
N, ton, edge, seed = int(kw.get("N", 48)), float(kw.get("ton", 5.0)), float(kw.get("edge", 3.0)), int(kw.get("seed", 5))
V, pump, cext = float(kw.get("V", 0.94)), float(kw.get("pump", 0.25)), float(kw.get("cext", 0.0))
A = J.NOMS[tau]
a0, p0, a1, p1 = HELD[tau]
D = a1 * np.exp(1j * np.radians(p1)) - a0 * np.exp(1j * np.radians(p0))
psi = 180.0 - 36.0 - np.degrees(np.angle(D))                 # phase of the difference current C_src d/dt(-gam (y1 - y0)), as cos(w t + psi)
th0 = 45.0 + 2 * (psi - 5.0)
axis = lambda th: 13.5 + (th - 45.0) / 2                    # phase of the pair's held level (measured at 45 deg: 13.5 deg)
sens = lambda th: 5.0 + (th - 45.0) / 2                     # phase of the input current that the pair follows best (measured at 45 deg: about 5 deg)


MEAN = {0.85: (0.06992, 16.4), 0.40: (0.09774, -0.4)}           # mean of the two bits' currents of the held strips (mA, deg; hs.py)
FULL = kw.get("full", "0") == "1"                               # the reference takes away the whole mean current, not only its part along the pair's axis


def pairs(m, th, ref):
    if FULL:
        return [dict(m=m, V=V, pump=pump, theta=np.radians(th), ton=ton, edge=edge, seed=ref, seed_ph=sens(np.asarray(th, float)), seedc=-MEAN[tau][0] * np.exp(1j * np.radians(MEAN[tau][1])), seed_t0=0.0, seed_t1=11.59, seed_tau=0.5, cext=cext)]
    return [dict(m=m, V=V, pump=pump, theta=np.radians(th), ton=ton, edge=edge, seed=ref, seed_ph=sens(np.asarray(th, float)), seed_t0=0.0, seed_t1=11.59, seed_tau=0.5, cext=cext)]


def arms(lam):
    return [dict(lam=lam, clock=A, clock_off=float(kw.get("clock_off", 11.59)), strip=(0, 1.0))]


if stage == "cal":
    ths = [th0 - 40, th0, th0 + 40]
    refs = [0.0, 0.03]
    rows = [(m, th, r, b) for m in ms for th in ths for r in refs for b in (0, 1)]
    m_, th_, r_, b_ = [np.array(v, float) for v in zip(*rows)]
    tend = float(kw.get("tend", ton + 5.5))
    tr = J.run(len(rows), tau, arms(b_), pairs(m_, th_, r_), tend, log=400)
    t = tr["t"]
    z = J.sliding(t, tr["Vp"][:, 0].astype(float))
    out = dict(tau=tau, th0=th0, psi=psi, rows=[], seconds=tr["seconds"])
    print("friction %.2f ps, clock %.3f; difference current at %.1f deg -> pump phase %.1f deg; %d rows, %.0f s" % (tau, A, psi, th0, len(rows), tr["seconds"]))
    for m in ms:
        best = None
        for th in ths:
            g = np.exp(1j * np.radians(axis(th)))
            i = [rows.index((m, th, r, b)) for r in refs for b in (0, 1)]            # (r0,b0) (r0,b1) (r1,b0) (r1,b1)
            # time: the first at which the half distance of the two bits reaches 20 mV, else the end
            dif = np.abs(z[:, i[0]] - z[:, i[1]]) / 2
            k = np.argmax(dif > 0.02) if (dif > 0.02).any() else len(t) - 1
            k = max(k, np.searchsorted(t, ton + 1.0))
            x = [(z[k, j] * np.conj(g)).real for j in i]
            d = (x[0] - x[1]) / 2
            c = ((x[2] + x[3]) - (x[0] + x[1])) / 2 / (refs[1] - refs[0])
            rs = -(x[0] + x[1]) / 2 / c
            kpre = np.searchsorted(t, ton - edge / 2 - 0.05)
            e = dict(m=m, theta=th, t=float(t[k]), d_mV=d * 1e3, c_mV_per_uA=c, ref_uA=rs * 1e3, pre_mV=[abs(z[kpre, j]) * 1e3 for j in i[:2]], pre_deg=[float(J.deg(z[kpre, j])) for j in i[:2]])
            out["rows"].append(e)
            print("  m %2.0f, pump %6.1f deg: at %.2f ps half distance along the axis %7.2f mV, reference that centres %6.1f uA (%.2f mV per uA) ; before switch-on %.2f mV at %.0f, %.2f mV at %.0f" % (m, th, t[k], d * 1e3, rs * 1e3, c, e["pre_mV"][0], e["pre_deg"][0], e["pre_mV"][1], e["pre_deg"][1]))
    json.dump(out, open(stem + "_cal.json", "w"), indent=1)
    np.savez_compressed(stem + "_cal.npz", t=t, z=z.astype(np.complex64), rows=np.array(rows))
    sys.exit()

cal = json.load(open(kw.get("cal", stem + "_cal.json")))


def chosen(m):
    """pump phase by a parabola through the three half distances at equal times is not safe (the times differ); take the phase with the largest growth, i.e. the earliest time of 20 mV, else the largest d"""
    rr = [r for r in cal["rows"] if r["m"] == m]
    if "theta" in kw and "ref" in kw:
        return float(kw["theta"]), float(kw["ref"]) * 1e-3
    if "theta" in kw:
        th = float(kw["theta"])
        r = min(rr, key=lambda q: abs(q["theta"] - th))
        return th, float(kw.get("ref", r["ref_uA"])) * 1e-3
    r = min(rr, key=lambda q: (round(q["t"], 2), -abs(q["d_mV"])))
    return r["theta"], float(kw.get("ref", r["ref_uA"])) * 1e-3


if stage == "ver":
    rows = [(m, b) for m in ms for b in (0, 1)]
    m_, b_ = [np.array(v, float) for v in zip(*rows)]
    th_ = np.array([chosen(m)[0] for m, b in rows])
    r_ = np.array([chosen(m)[1] for m, b in rows])
    tend = float(kw.get("tend", 16.0))
    tr = J.run(len(rows), tau, arms(b_), pairs(m_, th_, r_), tend, log=400, dt=float(kw.get("dt", 0.005)))
    t = tr["t"]
    z = J.sliding(t, tr["Vp"][:, 0].astype(float))
    print("friction %.2f ps, clock %.3f, switch-on %.1f ps over %.1f ps, time step %s ps; %d rows, %.0f s" % (tau, A, ton, edge, kw.get("dt", "0.005"), len(rows), tr["seconds"]))
    out = dict(tau=tau, rows=[])
    for j, (m, b) in enumerate(rows):
        g = np.exp(1j * np.radians(axis(th_[j])))
        x = (z[:, j] * np.conj(g)).real
        fin = x[-1]
        k90 = np.argmax(np.abs(x) > 0.9 * abs(fin))
        k20 = np.argmax(np.abs(x) > 0.02)
        per = lambda key, w0: J.pk(t, tr[key][:, 0, j].astype(float), w0, w0 + 1.0)
        S = [per("S", w) for w in np.arange(3.6, tend - 0.99, 1.0)]
        msk = (t >= tend - 1.0)
        e = dict(m=m, bit=b, theta=float(th_[j]), ref_uA=float(r_[j] * 1e3), final_mV=float(fin * 1e3), final_deg=float(J.deg(z[-1, j])), t20=float(t[k20]), t90=float(t[k90]),
                 x_mV=[float(x[np.searchsorted(t, tt)] * 1e3) for tt in np.arange(4.0, tend - 0.01, 1.0)],
                 S_abs=[float(abs(s)) for s in S], S_deg=[float(J.deg(s)) for s in S], T_K=[float(tr["Te"][(t >= w) & (t < w + 1), 0, j].mean()) for w in np.arange(3.6, tend - 0.99, 1.0)],
                 clock_uW=[float(tr["Pg"][(t >= w) & (t < w + 1), 0, j].mean() * 1e3) for w in np.arange(3.6, tend - 0.99, 1.0)],
                 strip_uW=[float(tr["Ps"][(t >= w) & (t < w + 1), 0, j].mean() * 1e3) for w in np.arange(3.6, tend - 0.99, 1.0)],
                 supply_mA=float(tr["Isup"][msk, 0, j].mean()), supply_mW_per_m=float((tr["Isup"][msk, 0, j] * V).mean()), nmin=float(tr["nmin"][0, j]), nmax=float(tr["nmax"][0, j]), umax=float(tr["umax"][0, j]))
        out["rows"].append(e)
        print("  m %2.0f bit %d (pump %.0f deg, reference %.1f uA): held level %7.1f mV (at %6.1f deg), 20 mV at %.2f ps, 90 %% at %.2f ps ; supply %.2f mA ; density %.2f to %.2f, drift %.2f" % (m, b, th_[j], r_[j] * 1e3, fin * 1e3, e["final_deg"], e["t20"], e["t90"], e["supply_mA"], e["nmin"], e["nmax"], e["umax"]))
        print("      level along the axis, 4 ps on (mV): " + " ".join("%.1f" % v for v in e["x_mV"]))
        print("      arm's strip read per period from 3.6 ps: " + " ".join("%.3f@%.0f" % (a_, d_) for a_, d_ in zip(e["S_abs"], e["S_deg"])))
        print("      electrons' T (K): " + " ".join("%.0f" % v for v in e["T_K"]) + " ; clock power (uW): " + " ".join("%.1f" % v for v in e["clock_uW"]) + " ; power from the pair into the strips (uW, x 1/m): " + " ".join("%.1f" % v for v in e["strip_uW"]))
    json.dump(out, open(stem + "_ver.json", "w"), indent=1)
    np.savez_compressed(stem + "_ver.npz", t=t, Vp=tr["Vp"][:, 0], S=tr["S"][:, 0], Vs=tr["Vs"][:, 0], Isup=tr["Isup"][:, 0], Iel=tr["Iel"][:, 0], rows=np.array(rows))
    sys.exit()

if stage in ("noise", "open"):
    # noise: the arm and the pair together.  open: the pair alone with the current of the held strip (no action of the pair on the arm), same rows, same random numbers
    m = ms[0]
    th, ref = chosen(m)
    B = 2 + 2 * N
    b_ = np.r_[0.0, 1.0, np.zeros(N), np.ones(N)]
    nz = np.r_[0.0, 0.0, np.ones(2 * N)]
    tend = float(kw.get("tend", ton + 5.5))
    if stage == "noise":
        tr = J.run(B, tau, arms(b_), pairs(m, th, ref), tend, noise=nz, seed=seed, log=400)
    else:
        h = np.load(kw["held"])
        P = pairs(m, th, ref)
        ns = int(round(tend / 0.005))
        P[0].update(drive=h["Ioc"][:ns][:, b_.astype(int)], cadd=J.C_SRC)
        tr = J.run(B, tau, [], P, tend, noise=nz, seed=seed)
        stem = stem + "_open"
    t = tr["t"]
    z = J.sliding(t, tr["Vp"][:, 0].astype(float))
    f = J.fstat(t, z[:, 0], z[:, 1], z[:, 2:2 + N], z[:, 2 + N:])
    print("%s: friction %.2f ps, m %.0f, pump %.1f deg, reference %.1f uA, %d rows with noise per bit, seed %d, %.0f s" % (stage, tau, m, th, ref * 1e3, N, seed, tr["seconds"]))
    if N >= 500:
        zf = z[-1]
        w0, w1 = int(((zf[2:2 + N] * np.conj(zf[0])).real < 0).sum()), int(((zf[2 + N:] * np.conj(zf[1])).real < 0).sum())
        same = (zf[0] * np.conj(zf[1])).real > 0
        print("  counted at %.1f ps: bit 0 wrong %d, bit 1 wrong %d of %d each%s" % (tend, w0, w1, N, " ; THE TWO ROWS WITHOUT NOISE END ALIKE" if same else ""))
    tab = []
    for tt in np.arange(ton - 2.0, tend - 0.001, 0.5):
        i = min(np.searchsorted(t, tt), len(t) - 1)
        tab.append(dict(t=float(tt), d_mV=float(f["d"][i] * 1e3), m0=float(f["m0"][i] * 1e3), m1=float(f["m1"][i] * 1e3), s0=float(f["s0"][i] * 1e3), s1=float(f["s1"][i] * 1e3), F=float(f["F"][i]), wrong=float(N * (f["wrong0"][i] + f["wrong1"][i]))))
        print("  %5.1f ps: half distance %7.2f mV, means %7.2f %7.2f, spreads %6.2f %6.2f mV, F %5.2f, wrong sign now %d of %d" % (tt, tab[-1]["d_mV"], tab[-1]["m0"], tab[-1]["m1"], tab[-1]["s0"], tab[-1]["s1"], tab[-1]["F"], tab[-1]["wrong"], 2 * N))
    dm = (f["m0"] - f["m1"]) / 2
    for lo, hi in ((0.010, 0.025), (0.025, 0.050), (0.050, 0.080)):
        w_ = (dm > lo) & (dm < hi)
        if w_.any():
            print("  half distance of the means %.0f to %.0f mV (%.2f to %.2f ps): F %.3f" % (lo * 1e3, hi * 1e3, t[w_][0], t[w_][-1], f["F"][w_].mean()))
    win = (dm > 0.025) & (dm < 0.050)
    Fw = float(f["F"][win].mean()) if win.any() else float("nan")
    print("  F where the half distance is 25 to 50 mV: %.2f (%.2f to %.2f ps)" % (Fw, t[win][0] if win.any() else 0, t[win][-1] if win.any() else 0))
    json.dump(dict(tau=tau, m=m, theta=th, ref_uA=ref * 1e3, N=N, seed=seed, table=tab, F_window=Fw, seconds=tr["seconds"]), open("%s_noise_m%d_s%d.json" % (stem, int(m), seed), "w"), indent=1)
    np.savez_compressed("%s_noise_m%d_s%d.npz" % (stem, int(m), seed), t=t[::4], z=z[::4].astype(np.complex64))
