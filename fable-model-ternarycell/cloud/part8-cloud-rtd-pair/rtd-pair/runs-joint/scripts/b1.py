# -*- coding: utf-8 -*-
"""Design "pair on the next gate": pair P1 -> arm A1 -> pair P2 (-> arm A2).
P1's two ends hang on the two halves of A1's clock gate through an ideal divider (ratio alpha): the bit is the phase (0 or 180 deg) of P1's
oscillation, and so of A1's clock.  A1's S gates stay at one level.  A1's two read strips hang on P2's two ends.  P2 is switched on later and
takes the phase of A1's wave.  No clock from outside reaches the arm and no reference is needed: a bit turns every sign.

stages:
  pas    P2's supply off: what P1 does with the gate on it, A1's wave, the current that reaches P2 and its phase (-> pump phase of P2)
  ver    P2 on (three pump phases), no noise: does P2 take P1's phase, how fast; optional second arm A2 on P2 (a2=1)
  noise  2 rows without noise and N rows per bit with noise in both pairs -> F of P2's decision
  open   the pair P2 alone with the current of A1's strips taken from a "pas"-like run (strips held), same random numbers as "noise"
usage: python b1.py <stage> <friction ps> <stem> [key=value ...]
  keys: m=1,2,4  lam=0  alpha=0.535  ton1=2  ton2=7  edge=3  N=32  seed=5  tend=..  theta2=..  cext=..  rlx=1  a2=0"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import numpy as np

import joint as J

stage, tau, stem = sys.argv[1], float(sys.argv[2]), sys.argv[3]
kw = dict(a.split("=", 1) for a in sys.argv[4:])
ms = [float(v) for v in kw.get("m", "1,2,4").split(",")]
lams = [float(v) for v in kw.get("lam", "0").split(",")]
alpha = float(kw.get("alpha", 0.535))
ton1, ton2, edge = float(kw.get("ton1", 2.0)), float(kw.get("ton2", 7.0)), float(kw.get("edge", 3.0))
N, seed = int(kw.get("N", 32)), int(kw.get("seed", 5))
V, pump = float(kw.get("V", 0.94)), float(kw.get("pump", 0.25))
cext, rlx = float(kw.get("cext", 0.0)), float(kw.get("rlx", 1.0))
TH1 = 45.0
axis = lambda th: 13.5 + (th - 45.0) / 2
sens = lambda th: 5.0 + (th - 45.0) / 2


def setup(m, lam, bit, th2, on2=True, a2=False, strip_held=False):
    """bit: +1 / -1 (sign of P1's seed)"""
    m = np.asarray(m, float)
    P1 = dict(m=m, V=V, pump=pump, theta=np.radians(TH1), ton=ton1, edge=edge, seed=0.4 * np.asarray(bit, float) / m, seed_ph=sens(TH1), seed_t0=0.0, seed_t1=ton1 + 2.0, seed_tau=0.5, cext=cext * alpha ** 2)
    P2 = dict(m=m, V=V if on2 else 0.0, pump=pump, theta=np.radians(th2), ton=ton2, edge=edge, RL_x=rlx, cext=(cext * alpha ** 2 if a2 else 0.0))
    A = [dict(lam=lam, gate=(0, alpha), strip=None if strip_held else (1, 1.0))]
    if a2:
        A.append(dict(lam=lam, gate=(1, alpha)))
    return A, [P1, P2]


if stage == "pas":
    rows = [(m, lam, b) for m in ms for lam in lams for b in (1.0,)]
    m_, l_, b_ = [np.array(v, float) for v in zip(*rows)]
    held = kw.get("held", "0") == "1"
    tend = float(kw.get("tend", 18.5 if held else 12.0))            # the held strips' current is used by the pair alone up to 18 ps
    A, P = setup(m_, l_, b_, 45.0, on2=False, strip_held=held)
    tr = J.run(len(rows), tau, A, P, tend, log=400)
    t = tr["t"]
    print("friction %.2f ps, divider %.3f, P1 on at %.1f ps, P2's supply off%s; %d rows, %.0f s ; gate half %.4f fF fixed" % (tau, alpha, ton1, ", A1's strips held" if held else "", len(rows), tr["seconds"], tr["CgRR"] - tr["CgRL"]))
    out = dict(tau=tau, alpha=alpha, rows=[])
    w0 = tend - 1.0
    for j, (m, lam, b) in enumerate(rows):
        ph = lambda x: J.phasor(t, x.astype(float), w0, tend)
        v1, v2, vg = ph(tr["Vp"][:, 0, j]), ph(tr["Vp"][:, 1, j]), ph(tr["Vg"][:, 0, j])
        i1, i2 = ph(tr["Iel"][:, 0, j]), ph(tr["Iel"][:, 1, j])
        ioc = ph(tr["Ioc"][:, 0, j])
        S = [J.pk(t, tr["S"][:, 0, j].astype(float), w, w + 1.0) for w in np.arange(0.0, tend - 0.99, 1.0)]
        yg = -i1 / alpha / vg                      # admittance of a gate half through the sheet's charge: current into the gate half / its voltage (mA/V = mS)
        msk = t >= w0
        e = dict(m=m, lam=lam, P1_mV=abs(v1) * 1e3, P1_deg=float(J.deg(v1)), gate_mV=abs(vg) * 1e3, P2_passive_mV=abs(v2) * 1e3, I_to_P2_uA=abs(i2) * 1e3, I_to_P2_deg=float(J.deg(i2)), Ioc_uA=abs(ioc) * 1e3, Ioc_deg=float(J.deg(ioc)),
                 gate_sheet_fF=float(yg.imag / J.W1), gate_sheet_mS=float(yg.real), theta2=float(45.0 + 2 * (J.deg(i2 if not held else ioc) - 5.0)), S_abs=[float(abs(s)) for s in S], T_K=float(tr["Te"][msk, 0, j].mean()),
                 clock_uW=float(tr["Pg"][msk, 0, j].mean() * 1e3), supply1_mA=float(tr["Isup"][msk, 0, j].mean()), P1_mV_per_ps=[float(abs(J.phasor(t, tr["Vp"][:, 0, j].astype(float), w, w + 1.0)) * 1e3) for w in np.arange(0.0, tend - 0.99, 1.0)])
        out["rows"].append(e)
        print("  m %2.0f, S level %.1f: P1 holds %.1f mV at %.0f deg (supply %.2f mA), gate %.1f mV ; gate half through the sheet: %.3f fF and %.3f mS ; arm: T %.0f K, clock power %.1f uW" % (m, lam, e["P1_mV"], e["P1_deg"], e["supply1_mA"], e["gate_mV"], e["gate_sheet_fF"], e["gate_sheet_mS"], e["T_K"], e["clock_uW"]))
        print("      P1 per ps (mV): " + " ".join("%.0f" % v for v in e["P1_mV_per_ps"]) + " ; strip read per ps: " + " ".join("%.3f" % v for v in e["S_abs"]))
        print("      current of the strips: held %.1f uA at %.0f deg ; into P2's end %.1f uA at %.0f deg (P2 passive: %.2f mV) -> pump phase of P2 %.0f deg" % (e["Ioc_uA"], e["Ioc_deg"], e["I_to_P2_uA"], e["I_to_P2_deg"], e["P2_passive_mV"], e["theta2"]))
    json.dump(out, open(stem + "_pas.json", "w"), indent=1)
    if held:
        np.savez_compressed(stem + "_held.npz", t=t, Ioc=tr["Ioc"][:, 0], rows=np.array(rows))
    sys.exit()

pas = json.load(open(kw.get("pas", stem + "_pas.json")))


def th2_of(m, lam):
    if "theta2" in kw:
        return float(kw["theta2"])
    r = [q for q in pas["rows"] if q["m"] == m and q["lam"] == lam][0]
    return r["theta2"] + float(kw.get("dth", 0.0))


if stage == "ver":
    dths = [float(v) for v in kw.get("dths", "-40,0,40").split(",")]
    a2 = kw.get("a2", "0") == "1"
    rows = [(m, lam, b, d) for m in ms for lam in lams for d in dths for b in ((1.0, -1.0) if kw.get("both", "0") == "1" else (1.0,))]
    m_, l_, b_, d_ = [np.array(v, float) for v in zip(*rows)]
    th_ = np.array([th2_of(m, lam) for m, lam, b, d in rows]) + d_
    tend = float(kw.get("tend", ton2 + 9.0))
    A, P = setup(m_, l_, b_, th_, a2=a2)
    tr = J.run(len(rows), tau, A, P, tend, log=400, dt=float(kw.get("dt", 0.005)))
    t = tr["t"]
    z1, z2 = J.sliding(t, tr["Vp"][:, 0].astype(float)), J.sliding(t, tr["Vp"][:, 1].astype(float))
    print("friction %.2f ps, divider %.3f, P1 on at %.1f, P2 on at %.1f ps, edge %.1f%s; %d rows, %.0f s" % (tau, alpha, ton1, ton2, edge, ", second arm on P2" if a2 else "", len(rows), tr["seconds"]))
    out = dict(tau=tau, alpha=alpha, ton1=ton1, ton2=ton2, rows=[])
    for j, (m, lam, b, d) in enumerate(rows):
        g = np.exp(1j * np.radians(axis(th_[j])))
        x = (z2[:, j] * np.conj(g)).real
        fin = x[-1]
        k90 = int(np.argmax(np.abs(x) > 0.9 * abs(fin)))
        k20 = int(np.argmax(np.abs(x) > 0.02))
        tt = np.arange(ton2 - 2.0, tend - 0.01, 1.0)
        e = dict(m=m, lam=lam, bit=b, theta2=float(th_[j]), P2_final_mV=float(fin * 1e3), P2_final_deg=float(J.deg(z2[-1, j])), P1_final_mV=float(abs(z1[-1, j]) * 1e3), P1_final_deg=float(J.deg(z1[-1, j])), t20=float(t[k20]), t90=float(t[k90]),
                 x_mV=[float(x[np.searchsorted(t, v)] * 1e3) for v in tt], P1_mV=[float(abs(z1[np.searchsorted(t, v), j]) * 1e3) for v in tt],
                 S_abs=[float(abs(J.pk(t, tr["S"][:, 0, j].astype(float), w, w + 1.0))) for w in tt[:-1]], T_K=[float(tr["Te"][(t >= w) & (t < w + 1), 0, j].mean()) for w in tt[:-1]],
                 strip_uW=[float(tr["Ps"][(t >= w) & (t < w + 1), 0, j].mean() * 1e3) for w in tt[:-1]], clock_uW=[float(tr["Pg"][(t >= w) & (t < w + 1), 0, j].mean() * 1e3) for w in tt[:-1]],
                 supply_mA=[float(tr["Isup"][t >= tend - 1.0, p_, j].mean()) for p_ in (0, 1)], nmin=float(tr["nmin"][0, j]), nmax=float(tr["nmax"][0, j]), umax=float(tr["umax"][0, j]))
        if a2:
            e.update(gate2_mV=float(abs(J.phasor(t, tr["Vg"][:, 1, j].astype(float), tend - 1.0, tend)) * 1e3), S2_abs=float(abs(J.pk(t, tr["S"][:, 1, j].astype(float), tend - 1.0, tend))), T2_K=float(tr["Te"][t >= tend - 1.0, 1, j].mean()))
        out["rows"].append(e)
        print("  m %2.0f, S level %.1f, bit %+.0f, P2's pump %6.1f deg: P2 holds %7.1f mV (at %6.1f deg), 20 mV at %.2f ps, 90 %% at %.2f ps ; P1 %.1f mV at %.1f deg ; supplies %.2f %.2f mA ; density %.2f to %.2f, drift %.2f" % (m, lam, b, th_[j], fin * 1e3, e["P2_final_deg"], e["t20"], e["t90"], e["P1_final_mV"], e["P1_final_deg"], e["supply_mA"][0], e["supply_mA"][1], e["nmin"], e["nmax"], e["umax"]))
        print("      from %.0f ps, per ps: P2 along its axis (mV) " % tt[0] + " ".join("%.1f" % v for v in e["x_mV"]) + " ; P1 (mV) " + " ".join("%.0f" % v for v in e["P1_mV"]))
        print("      strip read " + " ".join("%.3f" % v for v in e["S_abs"]) + " ; T (K) " + " ".join("%.0f" % v for v in e["T_K"]) + " ; power into the gate (uW, x 1/m) " + " ".join("%.1f" % v for v in e["clock_uW"]) + " ; into the strips " + " ".join("%.1f" % v for v in e["strip_uW"]))
        if a2:
            print("      second arm: gate %.1f mV, strip read %.3f, T %.0f K" % (e["gate2_mV"], e["S2_abs"], e["T2_K"]))
    json.dump(out, open(stem + "_ver%s.json" % kw.get("tag", ""), "w"), indent=1)
    np.savez_compressed(stem + "_ver%s.npz" % kw.get("tag", ""), t=t, Vp=tr["Vp"], S=tr["S"], Iel=tr["Iel"], Isup=tr["Isup"], Vg=tr["Vg"], rows=np.array(rows))
    sys.exit()

if stage in ("noise", "open"):
    m, lam = ms[0], lams[0]
    th2 = th2_of(m, lam)
    B = 2 + 2 * N
    b_ = np.r_[1.0, -1.0, np.ones(N), -np.ones(N)]
    nz = np.r_[0.0, 0.0, np.ones(2 * N)]
    tend = float(kw.get("tend", ton2 + 5.5))
    if stage == "noise":
        A, P = setup(m, lam, b_, th2)
        tr = J.run(B, tau, A, P, tend, noise=nz, seed=seed, log=400)
        tag = ""
    else:
        h = np.load(kw["held"])
        hr = [tuple(r) for r in h["rows"].tolist()]
        j = [i for i, r in enumerate(hr) if r[0] == m and r[1] == lam][0]
        ns = int(round(tend / 0.005))
        A, P = setup(m, lam, b_, th2)
        ds = float(kw.get("dscale", 1.0))                 # the strips' current times this factor: makes wrong decisions frequent enough to count
        P[1].update(drive=ds * h["Ioc"][:ns, j][:, None] * b_[None, :], cadd=J.C_SRC)
        P[0].update(seed=0.0, V=0.0)                       # P1 stays in the run so that P2 draws the same random numbers; it is off
        tr = J.run(B, tau, [], P, tend, noise=nz, seed=seed)
        tag = "_open" + (("x%d" % round(ds * 100)) if ds != 1.0 else "")
    t = tr["t"]
    z = J.sliding(t, tr["Vp"][:, 1].astype(float))
    f = J.fstat(t, z[:, 0], z[:, 1], z[:, 2:2 + N], z[:, 2 + N:])
    print("%s: friction %.2f ps, m %.0f, S level %.1f, divider %.3f, P2's pump %.1f deg, P2 on at %.1f ps, %d rows with noise per bit, seed %d, %.0f s" % (stage, tau, m, lam, alpha, th2, ton2, N, seed, tr["seconds"]))
    if N >= 500:
        zf = z[-1]
        w0, w1 = int(((zf[2:2 + N] * np.conj(zf[0])).real < 0).sum()), int(((zf[2 + N:] * np.conj(zf[1])).real < 0).sum())
        print("  counted at %.1f ps: wrong %d and %d of %d each" % (tend, w0, w1, N))
    tab = []
    for tt in np.arange(ton2 - 2.0, tend - 0.001, 0.5):
        i = min(np.searchsorted(t, tt), len(t) - 1)
        tab.append(dict(t=float(tt), d_mV=float(f["d"][i] * 1e3), m0=float(f["m0"][i] * 1e3), m1=float(f["m1"][i] * 1e3), s0=float(f["s0"][i] * 1e3), s1=float(f["s1"][i] * 1e3), F=float(f["F"][i]), wrong=float(N * (f["wrong0"][i] + f["wrong1"][i]))))
        print("  %5.1f ps: half distance %7.2f mV, means %7.2f %7.2f, spreads %6.2f %6.2f mV, F %5.2f, wrong sign now %d of %d" % (tt, tab[-1]["d_mV"], tab[-1]["m0"], tab[-1]["m1"], tab[-1]["s0"], tab[-1]["s1"], tab[-1]["F"], tab[-1]["wrong"], 2 * N))
    dm = (f["m0"] - f["m1"]) / 2
    Fw = {}
    for lo, hi in ((0.010, 0.025), (0.025, 0.050), (0.050, 0.080)):
        w_ = (dm > lo) & (dm < hi)
        if w_.any():
            Fw["%d-%d" % (lo * 1e3, hi * 1e3)] = float(f["F"][w_].mean())
            print("  half distance of the means %.0f to %.0f mV (%.2f to %.2f ps): F %.3f" % (lo * 1e3, hi * 1e3, t[w_][0], t[w_][-1], f["F"][w_].mean()))
    json.dump(dict(tau=tau, m=m, lam=lam, alpha=alpha, theta2=th2, ton2=ton2, N=N, seed=seed, table=tab, F_windows=Fw, seconds=tr["seconds"]), open("%s%s_noise_m%d_l%d_s%d.json" % (stem, tag, int(m), int(lam), seed), "w"), indent=1)
    np.savez_compressed("%s%s_noise_m%d_l%d_s%d.npz" % (stem, tag, int(m), int(lam), seed), t=t[::4], z=z[::4].astype(np.complex64))
