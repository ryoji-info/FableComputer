# -*- coding: utf-8 -*-
"""Stage B, part B2: growth rate of a small 1-THz wave in Part V's pumped quarter cell against the pump p.

Cell: 109.967 / 68.936 / 109.967 nm, stack 2/2/2, 240 grid cells (Part V's standard grid), 1,760 steps per half carrier period (Part V's pump: 2 THz, form P, the two S gates in antiphase).

HOW A RATE IS MEASURED (one case = one pump p, one end, one law, one friction time)
 1  The pumped state.  From rest, the pump comes on within 6 time units (raised cosine); 2 carrier periods.  Then 50 times: one carrier period, and the mean of the states half a carrier period
    (one pump period) apart.  The pumped state repeats itself after one pump period, a 1-THz wave changes its sign: the mean takes the wave out and leaves the pumped state S, also where S is
    unstable against the wave.  rest = largest change of the density of S over one more pump period.  Speed and lowest density: all grid cells and steps of one carrier period of S.
    (The first batches, known_* and main_*, took the mean only after 30 periods and then every 4 periods.  That is right near an onset and below it, but where the wave grows fast the wave was
    already large and the mean was not the pumped state: rest up to 0.3.  Their rows with a rest above 0.002 are not used.)
 2  The wave.  Two rows S + D and S - D.  After every carrier period the half difference D of the two states is multiplied by the number f that brings the wave back to its target size a0
    (size = |phasor at 1 THz| of the half difference of the read y at the drain end over that period), and the next period begins from S + f D and S - f D.  40 periods.  So the wave has the same size
    in every period however fast it decays.  Two such pairs per case, one begun as a density wave, sin(pi x / 2L), one as a velocity wave, cos(pi x / 2L).
 3  Rate = ln|largest eigenvalue| of the real 2 x 2 matrix that takes (Re Z, Im Z) of the wave over one carrier period, fitted to both pairs over the periods 21 to 40 (one period is 1 ps).
    Beside it, for each pair, the slope of ln(size) of the wave that was never multiplied, ln|Z_n| - sum of ln f before period n, over the same periods, and its scatter about the line.  Where the wave is
    in step with the pump both are the same.
The size matters with the sharp change of the source end's condition: the program decides once per step, so a wave whose own flow at x = 0 is below about 4e-4 does not move the change.

DIRECT RUNS (FREE): one row per pump, from rest with a density wave of 0.002, 150 carrier periods, no factors and no means.

usage (through with_gpu.py):  b_pump.py run <batch> [<batch> ...]                       batches: see BATCH (direct runs: b_job1.py, step pump:<name>, names in FREE)
without the card:             b_pump.py show <batch or name of a direct run> [...]      tables of all batches together: b_result.py"""
import json, math, os, sys, time

import numpy as np

from b_tools import C, HERE, Periods, RAWB, line, phasors, two_by_two

CELL, M_ = (109.967, 68.936, 109.967), 1760
CEIL = 0.429                                                                    # the plan's mark for the fluid speed
P_PLAN = (0.10, 0.13, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36); R_PLAN = (0.0, 20.0, 57.2, 150.0)
FIRST, SYM, WAVE, FROM = 2, 50, 40, 20                                          # periods: switching on; number of periods with a mean; periods with the wave; first period that counts for the rate (0-based)


def case(p, R=0.0, tau="85", a0=0.005):
    return dict(p=float(p), R=float(R), tau=tau, a0=float(a0))


NEAR = (0.125, 0.13, 0.135, 0.14, 0.1425, 0.145, 0.1475, 0.15)
BATCH = {}                                                                      # name: (law, source end, width of the change, edge of K in nm, grid cells, cases)
BATCH["known_control"] = ("M", "control", 0.0, 0, 240, [case(p) for p in (0.0,) + NEAR])
BATCH["known_density"] = ("M", "density", 0.0, 0, 240, [case(p, a0=a) for a in (0.002, 0.005, 0.02) for p in NEAR])
for L in "MG":
    BATCH["main_" + L] = (L, "density", 0.0, 10, 240, [case(p, R) for R in R_PLAN for p in (0.0,) + P_PLAN] + [case(p, 0.0, "40") for p in (0.0,) + P_PLAN])
    BATCH["control_" + L] = (L, "control", 0.0, 10, 240, [case(p) for p in (0.0,) + P_PLAN] + [case(p, 0.0, "40") for p in (0.0,) + P_PLAN])

P_WIDE = (0.0, 0.10, 0.13, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36, 0.40, 0.44, 0.48)
for L in "MG":
    W = [case(p, R) for R in R_PLAN for p in P_WIDE] + [case(p, 0.0, "40") for p in P_WIDE]
    BATCH["wide_" + L] = (L, "density", 0.0, 10, 240, W)                        # this code's own ideal end
    BATCH["wfade_" + L] = (L, "density", 0.01, 10, 240, W)                      # the same with the change of the condition spread over a fluid speed of 0.01 to each side
    BATCH["wctl_" + L] = (L, "control", 0.0, 10, 240, [case(p) for p in P_WIDE] + [case(p, 0.0, "40") for p in P_WIDE])
BATCH["near_M"] = ("M", "density", 0.0, 10, 240, [case(p, a0=a) for a in (0.002, 0.005, 0.02) for p in NEAR])
BATCH["nearf_M"] = ("M", "density", 0.01, 10, 240, [case(p, a0=a) for a in (0.0005, 0.002, 0.005, 0.02) for p in NEAR])
BATCH["nearf_M_step"] = ("M", "density", 0.01, 0, 240, [case(p, a0=a) for a in (0.0005, 0.002, 0.005, 0.02) for p in NEAR])
# fine steps near the onsets and near the largest pump that still has a pumped state; names that begin with "slow": the pump comes on over 20 carrier periods instead of 1.5
S_M = {(0.0, "85"): (0.14, 0.1425, 0.145, 0.1475), (20.0, "85"): (0.24, 0.25, 0.26, 0.265, 0.27, 0.275, 0.28, 0.29, 0.30, 0.31), (0.0, "40"): (0.25, 0.26, 0.27, 0.275, 0.28, 0.29, 0.30), (57.2, "85"): (0.30, 0.31, 0.32, 0.33, 0.34, 0.36, 0.38, 0.40, 0.42, 0.44), (150.0, "85"): (0.29, 0.30, 0.31, 0.32, 0.36, 0.40, 0.42, 0.44)}
S_G = {(0.0, "85"): (0.26, 0.27, 0.275, 0.28, 0.285, 0.29, 0.30, 0.32, 0.36, 0.38, 0.40, 0.42, 0.44), (20.0, "85"): (0.36, 0.37, 0.38, 0.39, 0.40, 0.41, 0.42, 0.44), (57.2, "85"): (0.32, 0.33, 0.34, 0.35, 0.36, 0.37, 0.38, 0.40), (150.0, "85"): (0.28, 0.29, 0.30, 0.31, 0.32, 0.33, 0.34, 0.36), (0.0, "40"): (0.37, 0.38, 0.385, 0.39, 0.395, 0.40, 0.42, 0.44, 0.46, 0.48)}
F_M = {(0.0, "85"): (0.14, 0.1425, 0.145, 0.1475, 0.15), (20.0, "85"): (0.25, 0.26, 0.27, 0.28), (0.0, "40"): (0.26, 0.27, 0.28, 0.29), (57.2, "85"): (0.24, 0.28, 0.32), (150.0, "85"): (0.24, 0.28)}
F_G = {(0.0, "85"): (0.26, 0.27, 0.28, 0.29), (20.0, "85"): (0.32, 0.36), (0.0, "40"): (0.36, 0.38, 0.39, 0.40), (57.2, "85"): (0.28, 0.32), (150.0, "85"): (0.24, 0.28)}
for L, s_, f_ in (("M", S_M, F_M), ("G", S_G, F_G)):
    for w_, h_ in ((0.0, ""), (0.01, "f")):
        BATCH["slow%s_%s" % (h_, L)] = (L, "density", w_, 10, 240, [case(p, R, t_) for (R, t_), q_ in s_.items() for p in q_])
        BATCH["fine%s_%s" % (h_, L)] = (L, "density", w_, 10, 480, [case(p, R, t_) for (R, t_), q_ in f_.items() for p in q_])
# the control end (no stress at the source end at all times) also with a contact and on 480 cells: there the pumped state stays steady on the finer grid (b_diag.py)
PC_ = (0.10, 0.13, 0.16, 0.20, 0.24, 0.26, 0.27, 0.28, 0.29, 0.30, 0.32, 0.34, 0.36, 0.38, 0.40)
for L in "MG":
    BATCH["wctlR_" + L] = (L, "control", 0.0, 10, 240, [case(p, R) for R in R_PLAN[1:] for p in PC_])
BATCH["nctl_M"] = ("M", "control", 0.0, 10, 240, [case(p) for p in (0.14, 0.1425, 0.145, 0.1475, 0.15)] + [case(p, 0.0, "40") for p in (0.25, 0.26, 0.265, 0.27, 0.275, 0.29, 0.30)])
BATCH["nctl_G"] = ("G", "control", 0.0, 10, 240, [case(p) for p in (0.26, 0.27, 0.275, 0.285, 0.29, 0.30)] + [case(p, 0.0, "40") for p in (0.38, 0.39, 0.395, 0.405, 0.41, 0.42)])
BATCH["fctl_M"] = ("M", "control", 0.0, 10, 480, [case(p) for p in (0.14, 0.145, 0.1475, 0.15)] + [case(p, 0.0, "40") for p in (0.26, 0.27, 0.28, 0.29, 0.30)] + [case(p, 20.0) for p in (0.24, 0.26, 0.27, 0.28, 0.29, 0.30, 0.32)])
BATCH["fctl_G"] = ("G", "control", 0.0, 10, 480, [case(p) for p in (0.24, 0.26, 0.27, 0.28, 0.29, 0.30)] + [case(p, 0.0, "40") for p in (0.36, 0.38, 0.39, 0.40, 0.41, 0.42)] + [case(p, 20.0) for p in (0.32, 0.36, 0.38, 0.40)])
SLOW = 20                                                                       # carrier periods
C.ENV["slow"] = lambda t: 0.5 * (1 - np.cos(math.pi * np.clip(t / (SLOW * C.T0), 0.0, 1.0)))

def geometry(cells, k_edge):
    return C.quarter(cells, CELL, stack=(2.0, 2.0, 2.0), k_edge=k_edge)


def rows(cases, law, env, times=1):
    return [C.row(dict(Ss=[0.0]), [("Ss", 2, c["p"], 0.0), ("Sd", 2, c["p"], 180.0)], "P", law=law, R=c["R"], tau=C.TAUS[c["tau"]], env=(env, env)) for c in cases for _ in range(times)]


def go(name):
    law, end, wid, ke, cells, cases = BATCH[name]; tic = time.time(); g = geometry(cells, ke); m = M_ * cells // 240; kw = dict(ctl=int(end == "control"), wid=wid); n = g.n; N = len(cases)
    slow = name.startswith("slow"); FIRST = SLOW + 2 if slow else globals()["FIRST"]; k = Periods(g, rows(cases, law, "slow" if slow else "steady"), m, **kw); o = k.run(2 * FIRST); X = k.get(); um0, lo0 = C.extremes(o); lost = C.lost_at(o); k.close()
    k = Periods(g, rows(cases, law, "on"), m, state=X, **kw); odd = []; um1, lo1 = um0.copy(), lo0.copy()
    for i in range(SYM):
        o1 = k.run(1); A = k.get(); o2 = k.run(1); B = k.get(); odd.append(np.abs(B - A)[:, 0, :n].max(1) / 2); k.put(0.5 * (A + B))
        for o, h in ((o1, 0), (o2, 1)):
            t = C.lost_at(o); lost = np.where(np.isfinite(lost), lost, (FIRST + i + 0.5 * h) * C.T0 + t); u, l = C.extremes(o); um1, lo1 = np.fmax(um1, u), np.fmin(lo1, l)
    S = k.get(); k.run(1); rest = np.abs(k.get() - S)[:, 0, :n].max(1); k.put(S); k.k.uf.zero_(); o = k.run(2); um, lo = o["umax"].max(0), o["low"].min(0); x0 = o["x0speed"]; lost2 = C.lost_at(o); k.close()
    bad = np.isfinite(lost) | np.isfinite(lost2) | ~np.isfinite(S).all((1, 2))
    x = g.x / (n * g.dx); D = np.zeros((N, 2, 3, n + 1)); a0 = np.array([c["a0"] for c in cases]); D[:, 0, 0, :n] = np.sin(0.5 * math.pi * x) * a0[:, None]; D[:, 1, 1, :n] = 0.5 * np.cos(0.5 * math.pi * x) * a0[:, None]
    S1 = np.where(bad[:, None, None], C.Tables(g, rows(cases[:1], law, "on")).first()[0], S)      # a lost case gets the state of rest, its numbers are not used
    k = Periods(g, rows(cases, law, "on", 4), m, state=np.zeros((4 * N, 3, n + 1)) + np.array([1.0, 0, 0])[None, :, None], **kw); put = lambda D: k.put((S1[:, None, None] + np.stack([D, -D], 2)).reshape(4 * N, 3, n + 1)); put(D)
    Z, F, U = np.zeros((WAVE, N, 2), complex), np.zeros((WAVE, N, 2)), np.zeros((WAVE, N, 2))
    for i in range(WAVE):
        o = k.run(2); z = phasors(o, k.T, 1)[0][:, 0].reshape(N, 2, 2); Z[i] = 0.5 * (z[..., 0] - z[..., 1]); X = k.get().reshape(N, 2, 2, 3, n + 1); D = 0.5 * (X[:, :, 0] - X[:, :, 1]); F[i] = a0[:, None] / np.abs(Z[i]); U[i] = o["umax"].max(0).reshape(N, 2, 2).max(2)
        F[i] = np.where(np.isfinite(F[i]), F[i], 1.0); put(D * F[i][:, :, None, None])
    dt, need = k.k.dt, k.T.m_need; k.close(); f = os.path.join(RAWB, "b2_%s.npz" % name)
    np.savez(f + ".tmp.npz", slow=slow, law=law, end=end, wid=wid, k_edge=ke, cells=n, m=m, dt=dt, p=[c["p"] for c in cases], R=[c["R"] for c in cases], tau=[c["tau"] for c in cases], a0=a0, Z=Z, F=F, wave_speed=U, umax_on=um1, low_on=lo1, umax=um, low=lo, x0speed=x0, lost=bad, lost_at=np.minimum(lost, (FIRST + SYM) * C.T0 + lost2), rest=rest, odd=np.array(odd), S=S, finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    os.replace(f + ".tmp.npz", f); C.log("%s: law %s, %s, %d cases on %d cells, m %d (needed %d), %.0f s; lost %d; largest rest of the pumped state %.1e" % (name, law, end, N, n, m, need, time.time() - tic, bad.sum(), np.nanmax(np.where(bad, 0, rest))))


def rates(d):
    """per case: rate of the first and of the second pair, scatter of ln(size) about the line, and the rate from the 2 x 2 map of the phasor (both pairs)"""
    Z, F = d["Z"], d["F"]
    with np.errstate(all="ignore"):
        l = np.log(np.abs(Z)) - np.concatenate([np.zeros((1,) + Z.shape[1:]), np.cumsum(np.log(F), 0)[:-1]])
    out = []
    for i in range(Z.shape[1]):
        if d["lost"][i] or not np.isfinite(l[:, i]).all():
            out.append(None); continue
        r = [line(l[FROM:, i, j]) for j in (0, 1)]; e = two_by_two(Z[:, i], F[:, i], d["a0"][i], FROM); out.append(dict(map=e[0], angle=e[1], second=e[2], rate=r[0][0], scatter=r[0][1], rate2=r[1][0], scatter2=r[1][1], ln=l[:, i]))
    return out


def load(name):
    d = dict(np.load(os.path.join(RAWB, "b2_%s.npz" % name))); return {k: (v.item() if v.ndim == 0 else v) for k, v in d.items()}


def show(name):
    d = load(name); r = rates(d); print("\n### %s: law %s, source end %s%s, edge of K %g nm, %d cells, m %d; finished %s\n\n| R (ohm um) | friction (ps) | target size | p | rate per ps (2 x 2 map), turn per period (deg) | slope of ln(size), first pair (scatter) | second pair (scatter) | speed of the pumped state; at x = 0; while the pump comes on | lowest density | rest | lost |\n|---|---|---|---|---|---|---|---|---|---|---|" % (name, d["law"], d["end"], ", change over %g" % d["wid"] if d["wid"] else "", d["k_edge"], d["cells"], d["m"], d["finished"]))
    for i, x in enumerate(r):
        h = "| %g | 0.%s | %g | %.4f |" % (d["R"][i], d["tau"][i], d["a0"][i], d["p"][i])
        print(h + (" - | - | - |" if x is None else " %+.4f, %.0f | %+.4f (%.3f) | %+.4f (%.3f) |" % (x["map"], x["angle"], x["rate"], x["scatter"], x["rate2"], x["scatter2"])) + " %.4f%s; %.4f; %.4f | %.4f | %.0e | %s |" % (d["umax"][i] if not d["lost"][i] else float("nan"), " OVER" if d["umax"][i] > CEIL else "", d["x0speed"][i], d["umax_on"][i], d["low"][i] if not d["lost"][i] else float("nan"), d["rest"][i], "at %.1f" % d["lost_at"][i] if d["lost"][i] else "no"))
    return d, r

FREE = dict(free_G=("G", "density", 0.0, 10, 240, [case(p, 0.0) for p in (0.20, 0.24, 0.26, 0.27, 0.275, 0.28, 0.285, 0.29, 0.30, 0.32)]), free_M=("M", "density", 0.0, 10, 240, [case(p, 0.0) for p in (0.13, 0.14, 0.145, 0.15, 0.16)] + [case(p, 20.0) for p in (0.24, 0.25, 0.26, 0.27, 0.28, 0.30, 0.32)]),
            free_M_control=("M", "control", 0.0, 0, 240, [case(p, 0.0) for p in (0.14, 0.145, 0.1475, 0.15, 0.16)]),
            free_G_480=("G", "density", 0.0, 10, 480, [case(p, 0.0) for p in (0.20, 0.22, 0.24, 0.25, 0.26, 0.27, 0.28, 0.30)]), free_G_control=("G", "control", 0.0, 10, 240, [case(p, 0.0) for p in (0.20, 0.24, 0.26, 0.27, 0.275, 0.28, 0.285, 0.29, 0.30, 0.32)]), free_G_control_480=("G", "control", 0.0, 10, 480, [case(p, 0.0) for p in (0.20, 0.24, 0.26, 0.27, 0.28, 0.29, 0.30)]),
            free_M20_control=("M", "control", 0.0, 10, 240, [case(p, 20.0) for p in (0.26, 0.27, 0.28, 0.29, 0.30, 0.31, 0.32)]), free_M20_control_480=("M", "control", 0.0, 10, 480, [case(p, 20.0) for p in (0.26, 0.27, 0.28, 0.29, 0.30, 0.31, 0.32)]))


FREE.update(free_M20_more=("M", "density", 0.0, 10, 240, [case(p, 20.0) for p in (0.285, 0.29, 0.295, 0.31)]), free_40_M=("M", "density", 0.0, 10, 240, [case(p, 0.0, "40") for p in (0.25, 0.26, 0.27, 0.275, 0.28, 0.29, 0.30, 0.32)]), free_40_G=("G", "density", 0.0, 10, 240, [case(p, 0.0, "40") for p in (0.36, 0.38, 0.39, 0.40, 0.41, 0.42)]),
            free_20_G=("G", "density", 0.0, 10, 240, [case(p, 20.0) for p in (0.32, 0.36, 0.38, 0.39, 0.40, 0.42)]), free_40_M_480=("M", "density", 0.0, 10, 480, [case(p, 0.0, "40") for p in (0.25, 0.26, 0.27, 0.28, 0.30)]), free_40_G_480=("G", "density", 0.0, 10, 480, [case(p, 0.0, "40") for p in (0.36, 0.38, 0.39, 0.40, 0.42)]))


def free(name, periods=150, seed=0.002):
    """the direct way, as in Part V's folder source_end: one row per pump, from rest with a density wave of 0.002, no factors, no means; the pump comes on within 6 time units.  150 periods"""
    law, end, wid, ke, cells, cases = FREE[name]; g = geometry(cells, ke); m = M_ * cells // 240; R = rows(cases, law, "steady"); tb = C.Tables(g, R, m); s = tb.first(); s[:, 0, :g.n] += seed * np.sin(0.5 * math.pi * g.x / (g.n * g.dx)); k = Periods(g, R, m, state=s, ctl=int(end == "control"), wid=wid); o = k.run(2 * periods); Z = phasors(o, k.T, periods)[..., 0]; nb = 2 * m // C.BLK; q = lambda v, f: np.stack([f(v[i * nb:(i + 1) * nb], 0) for i in range(periods)])
    np.savez(os.path.join(RAWB, "b2_%s.free.npz" % name), law=law, end=end, wid=wid, k_edge=ke, cells=g.n, m=m, p=[c["p"] for c in cases], R=[c["R"] for c in cases], tau=[c["tau"] for c in cases], seed=seed, Z=Z, umax=q(o["umax"], np.max), low=q(o["low"], np.min), lost_at=C.lost_at(o), finished=time.strftime("%Y-%m-%d %H:%M:%S")); C.log("%s: %d rows, %d periods, %.0f s" % (name, len(cases), periods, o["seconds"])); k.close()


def show_free(name):
    d = dict(np.load(os.path.join(RAWB, "b2_%s.free.npz" % name))); A = np.abs(d["Z"]); at = (5, 10, 20, 40, 60, 80, 100, 120, 149); print("\n### %s: law %s, source end %s, edge of K %g nm, from rest, start wave %g; finished %s\n\n| R | friction (ps) | p | size of the 1-THz wave in the periods %s | slope of ln(size) per ps over the periods 21 to 60; 61 to 150 | largest speed, lowest density over the periods 141 to 150 | lost at |\n|---|---|---|---|---|---|---|" % (name, d["law"], d["end"], d["k_edge"], d["seed"], d["finished"], ", ".join(str(i + 1) for i in at)))
    for i in range(len(d["p"])):
        s = lambda a, b: float(np.polyfit(np.arange(a, b), np.log(A[a:b, i]), 1)[0]) if np.isfinite(A[a:b, i]).all() else float("nan"); print("| %g | 0.%s | %g | %s | %+.4f; %+.4f | %.4f, %.4f | %s |" % (d["R"][i], d["tau"][i], d["p"][i], ", ".join("%.4f" % A[j, i] for j in at), s(20, 60), s(60, 150), d["umax"][140:, i].max() if not np.isfinite(d["lost_at"][i]) else float("nan"), d["low"][140:, i].min() if not np.isfinite(d["lost_at"][i]) else float("nan"), "-" if not np.isfinite(d["lost_at"][i]) else "%.0f" % d["lost_at"][i]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "run":
        for n in a[1:]:
            go(n)
    elif a[0] == "show":
        for n in a[1:]:
            show_free(n) if n in FREE else show(n)
