# -*- coding: utf-8 -*-
"""u2_joined.py (lane pump, U2 and U3): kinetic arms and Part IV's pair stepped together, for what the cloud record did not run: a TAP of ternary cells read by one pair, and a CLOCK LINE of several cells driven by one pair.
In-model, one program (Part VII's kinetic arm and Part IV's integrator, joined by the cloud task's program as extended in joint8.py).  Strip as one point, hot arms, 2.5 ps of cooling, no noise unless said.
Cells: weight +1 = arm P at H and arm N at L, -1 the other way, 0 = both H or both L in turn (plan, 1.2); arm N has its clock halves exchanged; the sign of the burst turns the clock of both arms of a cell.
Arms in the same state see the same strip, so four arms (H or L, clock + or -) with multiplicities stand for all 2 K arms of a tap.
stages:
  hold   the four states with held strips: current per count, its phase (and the record's hs_85 / hs_40 numbers)
  tap    a pair on a tap of K cells: thresholds one count away; the pair joined against the pair alone with the held current; final sign, time, level, what the strips do to the arms
  ladder two decisions of one pair on one tap, a slot apart: what the first leaves in the arms
  line   a pair as the source of a clock line with n cells (load inside the tank, damping lowered)
usage: PY_SYS -B -X utf8 u2_joined.py <stage> <friction ps> [key=value ...] ; written: u2_joined_<stage>_<friction>[tag].json"""
import json
import math
import os
import sys
import time

os.environ.setdefault("FC_THREADS", "2")
import numpy as np

import joint8 as J

HERE = os.path.dirname(os.path.abspath(__file__))
stage, tau = sys.argv[1], float(sys.argv[2])
kw = dict(a.split("=", 1) for a in sys.argv[3:])
HT = kw.get("hold", "")                                                       # tag of the 'hold' run (grid) that belongs to this run
f = "%02d" % round(tau * 100)
A0 = J.NOMS[tau]
T0 = time.time()
SENS = lambda th: 5.0 + (th - 45.0) / 2                                        # the pair's sensitive phase for the pump phase th (record, b1.py; my own linear method gives 5.7 at 45 degrees)
ORDER = [(1.0, 1.0), (1.0, -1.0), (0.0, 1.0), (0.0, -1.0)]                     # (level: 1 = H, 0 = L; sign of the clock)


def mult_of(t, q):
    """multiplicities of the four states for trits t and burst signs q"""
    n = {k: 0 for k in ORDER}
    z = 0
    for a, b in zip(t, q):
        if a == 1:
            s = [(1.0, float(b)), (0.0, float(-b))]
        elif a == -1:
            s = [(0.0, float(b)), (1.0, float(-b))]
        else:
            z += 1
            lv = 1.0 if z % 2 == 1 else 0.0
            s = [(lv, float(b)), (lv, float(-b))]
        for k in s:
            n[k] += 1
    return [n[k] for k in ORDER]


if stage == "hold":
    tr = J.run(4, tau, [dict(lam=[o[0] for o in ORDER], clock=A0, clock_sign=[o[1] for o in ORDER])], [], 14.6)
    t = tr["t"]
    out = dict(what=__doc__.split("\n")[0], tau=tau, states=ORDER, windows={})
    for a, b in ((9.6, 10.6), (12.6, 13.6), (13.6, 14.6)):
        I = J.phasor(t, tr["Ioc"][:, 0], a, b) * 1e3
        step = 0.5 * ((I[0] + I[3]) - (I[1] + I[2]))                           # +1 cell with a plus burst: H+ and L- ; with a minus burst H-, L+
        out["windows"]["%g-%g" % (a, b)] = dict(uA=[float(abs(v)) for v in I], deg=[float(J.deg(v)) for v in I], count_uA=float(abs(step)), count_deg=float(J.deg(step)), T_K=[float(x) for x in tr["Te"][(t >= a) & (t < b), 0].mean(0)])
        print("%.2f ps, strips held, %g to %g ps: H+ %.2f uA at %.1f, L+ %.2f at %.1f deg ; one count %.2f uA at %.1f deg ; T %s K ; %.0f s" % (tau, a, b, abs(I[0]), J.deg(I[0]), abs(I[2]), J.deg(I[2]), abs(step), J.deg(step), " ".join("%.0f" % x for x in out["windows"]["%g-%g" % (a, b)]["T_K"]), time.time() - T0))
    np.savez_compressed(os.path.join(HERE, "u2_joined_hold_%s%s.npz" % (f, HT)), t=t, Ioc=tr["Ioc"][:, 0])
    json.dump(out, open(os.path.join(HERE, "u2_joined_hold_%s%s.json" % (f, HT)), "w"), indent=1)

if stage == "tap":
    h = json.load(open(os.path.join(HERE, "u2_joined_hold_%s%s.json" % (f, HT))))["windows"]["9.6-10.6"]
    hz = np.load(os.path.join(HERE, "u2_joined_hold_%s%s.npz" % (f, HT)))
    ic, ph = h["count_uA"] * 1e-3, h["count_deg"]
    th = 45.0 + 2 * (ph - 5.0)
    ton, tend = float(kw.get("ton", 6.0)), float(kw.get("tend", 16.0))
    V, pump = float(kw.get("V", 0.94)), float(kw.get("pump", 0.25))
    N = int(kw.get("N", 0))
    # rows: K, m, trits, signs, threshold
    cases = []
    for K, m in [tuple(float(x) for x in s.split(":")) for s in kw.get("km", "4:1,4:1.25,2:1,2:2.5,1:1").split(",")]:
        K = int(K)
        L = {4: [((1, 1, 1, 1), (1, 1, 1, 1), 3), ((1, 1, 1, 1), (1, 1, 1, -1), 3), ((1, -1, 1, -1), (1, 1, 1, 1), -1), ((1, -1, 1, -1), (1, 1, 1, 1), 1), ((1, 0, 0, 0), (1, 1, -1, 1), 0), ((1, 0, 0, 0), (-1, 1, -1, 1), 0)],
             2: [((1, 1), (1, 1), 1), ((1, -1), (1, 1), 1), ((1, 0), (1, 1), 0), ((1, 0), (-1, 1), 0)],
             1: [((1,), (1,), 0), ((1,), (-1,), 0)]}[K]
        for t_, q_, thr in L:
            cases.append(dict(K=K, m=m, t=t_, q=q_, thr=thr, c=int(np.dot(t_, q_)), n=int(np.count_nonzero(t_)), mult=mult_of(t_, q_)))
    if "only" in kw:
        cases = [cases[int(i)] for i in kw["only"].split(",")]
    reps = max(1, N)
    B = len(cases) * reps
    rows = [c for c in cases for _ in range(reps)]
    mult = np.array([r["mult"] for r in rows], float).T                        # [4, B]
    m_ = np.array([r["m"] for r in rows])
    ref = np.array([-r["thr"] for r in rows], float)
    spaces = np.array([(2 * r["K"] - 1) * 0.041859319434773584 for r in rows])  # 200 nm between the arms (physics lane)
    P = lambda **k: dict(dict(m=m_, V=V, pump=pump, theta=math.radians(th), ton=ton, edge=float(kw.get("edge", 3.0)), seedc=ref * ic * np.exp(1j * math.radians(ph)), seed_t0=0.0, seed_tau=1.7), **k)
    arms = [dict(lam=o[0], clock=A0, clock_sign=o[1], strip=(0, 1.0), mult=mult[k], even=float(kw.get("even", 0))) for k, o in enumerate(ORDER)]
    nz = np.ones(B) if N else None
    if N:
        nz[::reps] = 0.0                                                       # the first row of every case has no noise
    try:
        tr = J.run(B, tau, arms, [P(cadd=spaces)], tend, noise=nz, seed=int(kw.get("seed", 5)), log=None)
    except ValueError as e:
        print("NOT POSSIBLE:", e)
        sys.exit(1)
    # the pair alone: the same currents, prescribed (strips held), the same fixed capacitance
    ns = len(tr["t"])
    Ih = hz["Ioc"][:ns]                                                       # [steps, 4 states] mA
    if len(Ih) < ns:
        Ih = np.concatenate([Ih, np.zeros((ns - len(Ih), 4))])
        t_h = np.arange(ns) * 0.005 + 0.0025
        zst = J.phasor(hz["t"], hz["Ioc"], 13.6, 14.6)
        Ih[len(hz["t"]):] = (zst[None] * np.exp(1j * J.W1 * t_h[len(hz["t"]):, None])).real
    drive = Ih @ mult                                                          # [steps, B]
    fixed = np.array([2 * r["K"] * J.C_SRC for r in rows]) + spaces
    tr0 = J.run(B, tau, [], [P(cadd=fixed, drive=drive)], tend, noise=nz, seed=int(kw.get("seed", 5)))
    t = tr["t"]
    z, z0 = J.sliding(t, tr["Vp"][:, 0].astype(float)), J.sliding(t, tr0["Vp"][:, 0].astype(float))
    ax = np.exp(1j * np.radians(13.5 + (th - 45.0) / 2))
    out = dict(what=__doc__.split("\n")[0], tau=tau, count_uA=ic * 1e3, count_deg=ph, theta_deg=th, ton=ton, V=V, pump=pump, N=N, rows=[], seconds=tr["seconds"])
    print("%.2f ps: one count %.2f uA at %.1f deg, pump phase %.1f deg, supply edge at %.1f ps ; %d rows, %.0f s" % (tau, ic * 1e3, ph, th, ton, B, tr["seconds"]))
    for i in range(len(cases)):
        j = i * reps
        r = cases[i]
        want = 1.0 if r["c"] > r["thr"] else -1.0
        x, x0 = (z[:, j] * np.conj(ax)).real * want, (z0[:, j] * np.conj(ax)).real * want
        ts = np.arange(ton + 1, tend + 0.01, 1.0)
        k = [min(np.searchsorted(t, v), len(t) - 1) for v in ts]
        # joined against alone while the wave is small: swing between 10 and 40 mV
        w = (x0 > 0.010) & (x0 < 0.040) & (t > ton)
        ratio = float((x[w] / x0[w]).mean()) if w.any() else None
        t100 = lambda y: float(t[np.argmax(y > 0.1)]) if (y > 0.1).any() else None
        Vs = J.phasor(t, tr["Vs"][:, 0, j].astype(float), ton - 1.6, ton - 0.6)
        e = dict(K=r["K"], m=r["m"], trits=r["t"], signs=r["q"], count=r["c"], nonzero=r["n"], threshold=r["thr"], right=bool(x[-1] > 0), right_alone=bool(x0[-1] > 0), final_mV=float(x[-1] * 1e3), final_alone_mV=float(x0[-1] * 1e3), t100=t100(x), t100_alone=t100(x0),
                 ratio_small=ratio, times=[float(v) for v in ts], swing_mV=[float(x[q] * 1e3) for q in k], swing_alone_mV=[float(x0[q] * 1e3) for q in k], strip_before_mV=float(abs(Vs) * 1e3), T_K=[[float(tr["Te"][(t >= a) & (t < a + 1), s, j].mean()) for s in range(4)] for a in (ton - 1, tend - 1.0)],
                 supply_mA=float(tr["Isup"][t > tend - 1.0, 0, j].mean()), free_capacitor_fF=float(3.0403256 / 1.0 - 0 if False else (2.8255813953488373 * J.RET / r["m"] - fixed[j])))
        if N:
            s1 = slice(j + 1, j + reps)
            y, y0 = (z[:, s1] * np.conj(ax)).real * want, (z0[:, s1] * np.conj(ax)).real * want
            e["wrong"], e["wrong_alone"], e["runs"] = int((y[-1] < 0).sum()), int((y0[-1] < 0).sum()), reps - 1
            w = (x0 > 0.015) & (x0 < 0.050) & (t > ton)
            e["F_joined"], e["F_alone"] = [float(np.mean(q[w].mean(1) / q[w].std(1, ddof=1))) for q in (y, y0)]
        out["rows"].append(e)
        print("  K %d m %.2f trits %s signs %s: count %+d against %+d (n %d): %s, %.0f mV (alone %s, %.0f mV) ; 100 mV at %s (%s) ps ; joined / alone while small %s ; strip before the switch-on %.1f mV ; T %.0f to %.0f K%s" % (
            r["K"], r["m"], r["t"], r["q"], r["c"], r["thr"], r["n"], "right" if e["right"] else "WRONG", e["final_mV"], "right" if e["right_alone"] else "WRONG", e["final_alone_mV"], e["t100"], e["t100_alone"], "%.3f" % ratio if ratio else "-", e["strip_before_mV"], min(e["T_K"][1]), max(e["T_K"][1]),
            " ; noise: F %.2f joined, %.2f alone, wrong %d ; %d of %d" % (e["F_joined"], e["F_alone"], e["wrong"], e["wrong_alone"], e["runs"]) if N else ""), flush=True)
        json.dump(out, open(os.path.join(HERE, "u2_joined_tap_%s%s.json" % (f, kw.get("tag", ""))), "w"), indent=1)

if stage == "ladder":
    # two decisions of one pair on the same tap, one slot apart: does the first one (its 190-mV swing on the strips) leave something in the arms for the second?
    h = json.load(open(os.path.join(HERE, "u2_joined_hold_%s%s.json" % (f, HT))))["windows"]["9.6-10.6"]
    ic, ph = h["count_uA"] * 1e-3, h["count_deg"]
    th = 45.0 + 2 * (ph - float(kw.get("phi0", 5.0)))                          # phi0: the seed's best phase for a pump phase of 45 degrees, from the operating point's own linear run
    V, pump = float(kw.get("V", 0.94)), float(kw.get("pump", 0.25))
    T, ton, E = 14.49 * float(kw.get("slots", 1)), 6.0, 1.5
    rlx, carm = float(kw.get("rlx", 1.0)), float(kw.get("carm", 0.0))              # the tank cut for the arms: damping resistor times rlx, capacitance of the sheet per arm (fF) taken out of the tank's metal
    on = [ton, ton + T]
    off = [ton + T - 3.62, ton + 2 * T - 3.62]
    tend = on[1] + 9.0
    cases = []
    KM = [tuple(float(x) for x in s.split(":")) for s in kw.get("km", "4:1.25,2:2.5").split(",")]
    for K, m, t_, q_ in [(int(k), m_, (1, 1, 1, 1) if k == 4 else (1, 1), (1, 1, 1, -1) if k == 4 else (1, -1)) for k, m_ in KM]:
        c = int(np.dot(t_, q_))
        for ev in [float(x) for x in kw.get("evens", "1").split(",")]:
            for th1 in (c - 1, c + 1):                                         # first decision plus or minus (one count away), second always one count below its threshold
                cases.append(dict(K=K, m=m, t=t_, q=q_, c=c, th1=th1, th2=c + 1, even=ev, mult=mult_of(t_, q_)))
    out = dict(what=__doc__.split("\n")[0], tau=tau, count_uA=ic * 1e3, V=V, pump=pump, slots=T / 14.49, RL_x=rlx, sheet_fF_per_arm=carm, phi0_deg=float(kw.get("phi0", 5.0)), first_edge_ps=on[0], second_edge_ps=on[1], rows=[])
    for ev in sorted(set(c["even"] for c in cases)):
        cs = [c for c in cases if c["even"] == ev]
        B = len(cs)
        mult = np.array([r["mult"] for r in cs], float).T
        m_ = np.array([r["m"] for r in cs])
        spaces = np.array([(2 * r["K"] - 1) * 0.041859319434773584 for r in cs])
        u = ic * np.exp(1j * math.radians(ph))
        P = dict(m=m_, V=V, pump=pump, theta=math.radians(th), ton=on[0], toff=off[0], edge=E, more_windows=[(on[1], 1e9)], seedc=np.array([-r["th1"] for r in cs], float) * u, seedc_later=[(on[1] - 2.0, np.array([-r["th2"] for r in cs], float) * u)], seed_t0=0.0, seed_tau=1.7, cadd=spaces, RL_x=rlx, cext=np.array([2 * r["K"] * carm for r in cs]))
        arms = [dict(lam=o[0], clock=A0, clock_sign=o[1], strip=(0, 1.0), mult=mult[k], even=ev) for k, o in enumerate(ORDER)]
        tr = J.run(B, tau, arms, [P], tend)
        t = tr["t"]
        z = J.sliding(t, tr["Vp"][:, 0].astype(float))
        # the pair alone: held strips' currents, prescribed (after 14.6 ps the last period goes on)
        hz = np.load(os.path.join(HERE, "u2_joined_hold_%s%s.npz" % (f, HT)))
        zst = J.phasor(hz["t"], hz["Ioc"], 13.6, 14.6)
        Ih = (zst[None] * np.exp(1j * J.W1 * t[:, None])).real
        n0 = min(len(hz["t"]) - 40, len(t))
        Ih[:n0] = hz["Ioc"][:n0]
        P0 = dict(P, cadd=np.array([2 * r["K"] * J.C_SRC for r in cs]) + spaces, drive=Ih @ mult, RL_x=1.0, cext=0.0, V=0.94)                # Part IV's own tank and supply, no load
        z0 = J.sliding(t, J.run(B, tau, [], [P0], tend)["Vp"][:, 0].astype(float))
        ax = np.exp(1j * np.radians(13.5 + (th - 45.0) / 2))
        x, x0 = (z * np.conj(ax)).real, (z0 * np.conj(ax)).real
        for K in sorted(set(r["K"] for r in cs), reverse=True):
            j = [i for i, r in enumerate(cs) if r["K"] == K]
            a, b = x[:, j[0]], x[:, j[1]]                                      # after a plus, after a minus
            w = (t > on[1] + 1.0) & (np.abs(b) > 0.012) & (np.abs(b) < 0.045) & (t < on[1] + 6.0)
            half, mean = 0.5 * (a - b), 0.5 * (a + b)
            rat = []
            for i in j:                                                        # joined against alone while the wave is small, first decision
                q = (np.abs(x0[:, i]) > 0.012) & (np.abs(x0[:, i]) < 0.045) & (t > on[0]) & (t < on[0] + 6.0)
                rat.append(float((x[q, i] / x0[q, i]).mean()) if q.any() else None)
            t100 = lambda y, a0: float(t[(t > a0) & (np.abs(y) > 0.1)][0] - a0) if ((t > a0) & (np.abs(y) > 0.1)).any() else None
            half0 = 0.5 * (x0[:, j[0]] - x0[:, j[1]])
            r = dict(K=K, m=cs[j[0]]["m"], even=ev, joined_over_alone_first=rat, t100_first=[t100(x[:, i], on[0]) for i in j], t100_first_alone=[t100(x0[:, i], on[0]) for i in j], t100_second=[t100(x[:, i], on[1]) for i in j], memory_alone_counts=float(np.mean(half0[w] / np.abs(mean[w]))) if w.any() else None, first_after_plus_mV=float(x[np.searchsorted(t, off[0] - 1.0), j[0]] * 1e3), first_after_minus_mV=float(x[np.searchsorted(t, off[0] - 1.0), j[1]] * 1e3), second_after_plus_mV=float(a[-1] * 1e3), second_after_minus_mV=float(b[-1] * 1e3),
                     memory_counts=float(np.mean(half[w] / np.abs(mean[w]))) if w.any() else None, seen_from_ps=float(t[w][0] - on[1]) if w.any() else None, seen_to_ps=float(t[w][-1] - on[1]) if w.any() else None,
                     strip_read_before_second=[[float(abs(J.pk(t, tr["S"][:, s, i].astype(float), on[1] - 1.6, on[1] - 0.6))) for s in range(4)] for i in j], T_K=[float(tr["Te"][(t > on[1] - 1) & (t < on[1]), :, i].max()) for i in j])
            out["rows"].append(r)
            print("%.2f ps, tap of %d, m %.2f, common voltage of the pads %s: first decision %.0f / %.0f mV ; second (one count below its threshold) %.0f mV after a plus, %.0f mV after a minus ; what the first leaves: %s of a count (seen %s to %s ps after the edge) ; T %.0f K ; %.0f s" % (
                tau, K, r["m"], "on the strips" if ev else "left out", r["first_after_plus_mV"], r["first_after_minus_mV"], r["second_after_plus_mV"], r["second_after_minus_mV"], "%+.3f" % r["memory_counts"] if r["memory_counts"] is not None else "-", "%.1f" % r["seen_from_ps"] if r["seen_from_ps"] else "-", "%.1f" % r["seen_to_ps"] if r["seen_to_ps"] else "-", max(r["T_K"]), time.time() - T0), flush=True)
            print("        joined over alone, first decision (a plus, a minus): %s ; 100 mV after %s ps joined, %s alone ; second %s ; memory of the pair alone %+.4f counts" % (r["joined_over_alone_first"], r["t100_first"], r["t100_first_alone"], r["t100_second"], r["memory_alone_counts"] or 0.0), flush=True)
        json.dump(out, open(os.path.join(HERE, "u2_joined_ladder_%s%s.json" % (f, kw.get("tag", ""))), "w"), indent=1)
if stage == "line":
    # one pair drives n cells of weight +-1 on its clock line: every cell hangs one arm at H and one at L on it (N arms by symmetry like P arms)
    ns = [float(v) for v in kw.get("n", "1,3,5").split(",")]
    al = [float(v) for v in kw.get("alpha", "0.481,0.468,0.459").split(",")]
    rl = [float(v) for v in kw.get("rlx", "0.85,0.58,0.34").split(",")]
    vs = [float(v) for v in kw.get("V", "0.94,0.94,0.94").split(",")]
    cs = [float(v) for v in kw.get("cext", "0,0,0").split(",")]
    B = len(ns)
    n_, a_, r_ = np.array(ns), np.array(al), np.array(rl)
    out = dict(what=__doc__.split("\n")[0], tau=tau, rows=[])
    tend = float(kw.get("tend", 16.0))
    # rows may have different supplies: one run per supply level
    for V in sorted(set(vs)):
        idx = [i for i in range(B) if vs[i] == V]
        b = len(idx)
        arms = [dict(lam=lv, gate=(0, a_[idx]), strip=None, mult=n_[idx]) for lv in (1.0, 0.0)]
        P = [dict(m=1.0, V=V, pump=float(kw.get("pump", 0.25)), theta=math.radians(45.0), ton=2.0, edge=3.0, seed=0.1, seed_ph=5.0, seed_t0=0.0, seed_tau=0.5, RL_x=r_[idx], cext=np.array(cs)[idx])]
        tr = J.run(b, tau, arms, P, tend)
        t = tr["t"]
        for q, i in enumerate(idx):
            v = J.phasor(t, tr["Vp"][:, 0, q].astype(float), tend - 1.0, tend)
            g = [J.phasor(t, tr["Vg"][:, k, q].astype(float), tend - 1.0, tend) for k in (0, 1)]
            pw = [float(tr["Pg"][t > tend - 1.0, k, q].mean() * 1e3) for k in (0, 1)]
            S = [J.pk(t, tr["S"][:, k, q].astype(float), tend - 1.0, tend) for k in (0, 1)]
            sup = float(tr["Isup"][t > tend - 1.0, 0, q].mean())
            e = dict(n=ns[i], alpha=al[i], RL_x=rl[i], V=V, cext=cs[i], pair_mV=float(abs(v) * 1e3), line_mV=float(abs(g[0]) * 1e3), uW_per_cell=sum(pw), to_the_cells_uW=ns[i] * sum(pw), supply_mA=sup, supply_mW=sup * V, efficiency=ns[i] * sum(pw) * 1e-3 / (sup * V), step=float(abs(S[0] - S[1])), pair_per_ps=[float(abs(J.phasor(t, tr["Vp"][:, 0, q].astype(float), w, w + 1.0)) * 1e3) for w in np.arange(1.0, tend - 0.99, 1.0)])
            out["rows"].append(e)
            print("%.2f ps, %g cells on one pair, step-down %.3f, damping x %.2f, %.3f V: pair %.1f mV, line %.1f mV (wanted %.1f) ; %.1f uW per cell, %.0f uW in all from %.2f mW = %.2f %% ; step of the held strips %.4f ; %.0f s" % (tau, ns[i], al[i], rl[i], V, e["pair_mV"], e["line_mV"], 104.4 if tau > 0.5 else 150.6, sum(pw), e["to_the_cells_uW"], e["supply_mW"], 100 * e["efficiency"], e["step"], time.time() - T0), flush=True)
            print("      pair per ps: " + " ".join("%.0f" % x for x in e["pair_per_ps"]))
        json.dump(out, open(os.path.join(HERE, "u2_joined_line_%s%s.json" % (f, kw.get("tag", ""))), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"), "%.0f s" % (time.time() - T0))
