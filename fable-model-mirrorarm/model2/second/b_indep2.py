# -*- coding: utf-8 -*-
"""Stage B, check of B2: an independent program for Part V's pumped quarter cell under law M and law G.  Written new from PLAN2.md, 1.1 and 1.3 (nothing of cell3.py is used).

Staggered grid: density h and stress P in the cells, momentum (law M: flow q, law G: p) on the faces; classical Runge-Kutta steps of fourth order; no numerical smoothing at all.
Pump: 2 THz, form P, S gate at the source +p sin(2 w0 t), S gate at the drain -p sin(2 w0 t); it comes on over <ramp> carrier periods and then stays.
Source end (x = 0): R = 0: the density is kept, h = 1 + p sin(2 w0 t) at the wall (the rest density follows the gate); no stress at the wall only while fluid flows in ("in"), at all times ("all"), or nothing is
asked of the stress ("free").  R > 0: flow at the wall = -(m K/Z)(h_wall - h_rest).  Drain end: closed.
Measured: a wave of 1 THz is put in at the start as a density change seed x sin(pi x/2L); per carrier period the phasors at 1 and 3 THz of the density of the last cell, the largest speed, the lowest density, and
the change of the state from one pump period to the next with the wave taken out: short = largest |h(t + T0/2) + h(t - T0/2) - 2 h(t)| / 4 ... see code.
usage: b_indep2.py <name> <law> <R> <tau 85|40> <cells> <in|all|free> <seed> <periods> <ramp> <p> [<p> ...]     -> b_raw\\b2indep_<name>.npz"""
import math, os, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); RAWB = os.path.join(HERE, "b_raw"); LU, VF, NU, TE, F0, ZU = 576.62, 0.42896, 0.01544, 0.3356, 0.247350, 169.75; VF2, W0, T0 = VF * VF, 2 * math.pi * F0, 1 / F0; G1 = 9.343570619760712
s_ = lambda g: (1 + g) / np.sqrt(1 + 2 * g); Kf = lambda h, d: (s_(G1 * d / 10 * np.sqrt(h)) / s_(G1)) ** 2 / h; Gb = lambda b: (1 - b * b) ** -0.25
b_of = lambda X: np.sign(X) * np.sqrt(2 * X * X / (X * X + np.sqrt(X ** 4 + 4))); window = lambda x, a, b: 0.5 * (np.tanh((x - a) * 2 * math.atanh(0.8) / 10.0) - np.tanh((x - b) * 2 * math.atanh(0.8) / 10.0))


def run(name, law, R, tau, N, wall, seed, periods, ramp, ps, stack=(2.0, 2.0, 2.0), cell=(109.967, 68.936, 109.967)):
    a, g, b = cell; L = a + g + b; x = L * (np.arange(N) + 0.5) / N; d = L / N / LU; dT, dS, dB = stack; f = window(x, a, a + g); KS, KG = Kf(1.0, 1 / (1 / dT + 1 / dS)), Kf(1.0, 1 / (1 / dT + 1 / (dS + dB))); K = KS + (KG - KS) * f; Es = K - VF2 / 2; W = window(x, -1e4, a) - window(x, a + g, 1e4); P0 = np.array(ps)[:, None]; B_ = len(ps); Z = R / ZU; TAU = {"85": 3.4359, "40": 1.6169}[tau]
    env = (lambda t: 1.0) if ramp <= 0 else lambda t: 0.5 * (1 - math.cos(math.pi * min(t / (ramp * T0), 1.0))); act = lambda t: env(t) * math.sin(2 * W0 * t)

    def rhs(t, h, w, P):
        sw = P0 * act(t); v = sw * W * K; hf = 0.5 * (h[:, 1:] + h[:, :-1]); m0 = np.zeros((B_, N + 1)); m0[:, :-1] = w; u = np.zeros((B_, N + 1)); q = np.zeros((B_, N + 1)); H0 = 1 + sw[:, 0]; hw = 1.5 * h[:, 0] - 0.5 * h[:, 1]
        if Z > 0:
            q[:, 0] = -(K[0] / Z) * (hw - H0); u[:, 0] = q[:, 0] / hw; m0[:, 0] = q[:, 0] if law == "M" else np.sqrt(hw) * u[:, 0] * Gb(u[:, 0] / VF)
            if wall != "free":                                              # the wall sees K (h - 1) - P / h of the inside
                P1 = 1.5 * P[:, 0] - 0.5 * P[:, 1]; q1 = -(K[0] * (hw - H0) - P1 / hw) / Z; new = q1 if wall == "all" else np.where(q1 > 0, q1, np.minimum(q[:, 0], 0.0)); q[:, 0] = new; u[:, 0] = new / hw; m0[:, 0] = new if law == "M" else np.sqrt(hw) * u[:, 0] * Gb(u[:, 0] / VF)
            h0 = hw
        else:
            h0 = H0; u[:, 0] = w[:, 0] / H0 if law == "M" else VF * b_of(w[:, 0] / (VF * np.sqrt(H0))); q[:, 0] = H0 * u[:, 0]
        u[:, 1:-1] = w[:, 1:] / hf if law == "M" else VF * b_of(w[:, 1:] / (VF * np.sqrt(hf))); q[:, 1:-1] = w[:, 1:] if law == "M" else hf * u[:, 1:-1]; mc = 0.5 * (m0[:, 1:] + m0[:, :-1]); dw = np.zeros_like(w); r = np.sqrt(h); Pw = np.zeros(B_) if wall == "all" else P[:, 0] if wall == "free" else np.where(u[:, 0] > 0, 0.0, P[:, 0])
        if law == "G":
            B = VF2 * (r * Gb(b_of(mc / (VF * r))) - 1) + Es * (h - 1) - v; dw[:, 1:] = -(B[:, 1:] - B[:, :-1]) / d - w[:, 1:] / TAU + (P[:, 1:] - P[:, :-1]) / d / hf
            if Z == 0:
                Bw = VF2 * (np.sqrt(H0) * Gb(u[:, 0] / VF) - 1) + Es[0] * (H0 - 1) - sw[:, 0] * K[0]; dw[:, 0] = -(B[:, 0] - Bw) / (d / 2) - w[:, 0] / TAU + (P[:, 0] - Pw) / (d / 2) / H0
        else:
            phi = K * (h - 1) - v; M = mc * mc / h - P; dw[:, 1:] = -(M[:, 1:] - M[:, :-1]) / d - hf * (phi[:, 1:] - phi[:, :-1]) / d - w[:, 1:] / TAU
            if Z == 0:
                Mw = w[:, 0] ** 2 / H0 - Pw; dw[:, 0] = -(M[:, 0] - Mw) / (d / 2) - H0 * (phi[:, 0] - (K[0] * (H0 - 1) - sw[:, 0] * K[0])) / (d / 2) - w[:, 0] / TAU
        return -(q[:, 1:] - q[:, :-1]) / d, dw, (NU * h * (u[:, 1:] - u[:, :-1]) / d - P) / TE, u

    h = 1 + seed * np.sin(0.5 * math.pi * x / L) * np.ones((B_, 1)); w, P = np.zeros((B_, N)), np.zeros((B_, N)); c = math.sqrt(1.6 * float(K.max())) + VF; n2 = int(math.ceil(0.5 * T0 / min(1.2 * d / c, 1.3 * Z * d / (1.5 * 1.3 * K[0]) if Z > 0 else 9.0))); dt = 0.5 * T0 / n2; tb = (np.arange(2 * n2) + 1) * dt; e1, e3 = np.exp(-1j * W0 * tb), np.exp(-3j * W0 * tb)
    Z1, Z3, um, low, dis = [np.zeros((periods, B_), t) for t in (complex, complex, float, float, float)]; prev = [h.copy(), h.copy()]; keep = []; tic = time.time()
    with np.errstate(all="ignore"):
        for i in range(periods):
            z1, z3, U, l = np.zeros(B_, complex), np.zeros(B_, complex), np.zeros(B_), np.full(B_, 9.0); mid = None
            for k in range(2 * n2):
                t = (i * 2 * n2 + k) * dt; a1 = rhs(t, h, w, P); a2 = rhs(t + dt / 2, h + dt / 2 * a1[0], w + dt / 2 * a1[1], P + dt / 2 * a1[2]); a3 = rhs(t + dt / 2, h + dt / 2 * a2[0], w + dt / 2 * a2[1], P + dt / 2 * a2[2]); a4 = rhs(t + dt, h + dt * a3[0], w + dt * a3[1], P + dt * a3[2])
                h, w, P = (y + dt / 6 * (a1[j] + 2 * a2[j] + 2 * a3[j] + a4[j]) for j, y in enumerate((h, w, P))); z1 += (h[:, -1] - 1) * e1[k]; z3 += (h[:, -1] - 1) * e3[k]; U = np.maximum(U, np.abs(a1[3]).max(1)); l = np.minimum(l, h.min(1))
                if k == n2 - 1:
                    mid = h.copy()
            Z1[i], Z3[i], um[i], low[i] = 2j * z1 / (2 * n2), 2j * z3 / (2 * n2), U, l; dis[i] = np.abs((h - prev[1]) + (mid - prev[0])).max(1) / 2; prev = [mid, h.copy()]          # change over a carrier period of the mean of two states half a period apart
            if i >= periods - 2:
                keep += [mid, h.copy()]
    f = os.path.join(RAWB, "b2indep_%s.npz" % name); np.savez(f, law=law, R=R, tau=tau, cells=N, wall=wall, seed=seed, ramp=ramp, p=ps, Z1=Z1, Z3=Z3, umax=um, low=low, dis=dis, states=np.array(keep), x=x, steps=2 * n2, finished=time.strftime("%Y-%m-%d %H:%M:%S")); show(name, time.time() - tic)


def show(name, sec=None):
    d = np.load(os.path.join(RAWB, "b2indep_%s.npz" % name)); A = np.abs(d["Z1"]); T = len(A); at = sorted(set([5, 10, 20, 30, 40, 60, 80, T - 1])); at = [a for a in at if a < T]; print("\n### independent program, %s: law %s, R %g, 0.%s ps, %d cells, wall %s, start wave %g, pump on over %g periods, %d steps per period%s\n\n| p | 1-THz wave at the drain in the periods %s | slopes of ln(size) per ps: periods %d to %d; %d to %d | 3-THz, last period | change of the mean state over a period: middle, end | largest speed, lowest density, last ten periods |\n|---|---|---|---|---|---|" % (name, d["law"], d["R"], d["tau"], d["cells"], d["wall"], d["seed"], d["ramp"], d["steps"], "" if sec is None else ", %.0f s" % sec, ", ".join(str(a + 1) for a in at), T // 4 + 1, T // 2, T // 2 + 1, T))
    for i, p in enumerate(d["p"]):
        s = lambda a, b: float(np.polyfit(np.arange(a, b), np.log(A[a:b, i]), 1)[0]) if np.isfinite(A[a:b, i]).all() else float("nan"); print("| %g | %s | %+.4f; %+.4f | %.4f | %.1e, %.1e | %.4f, %.4f |" % (p, ", ".join("%.5f" % A[j, i] for j in at), s(T // 4, T // 2), s(T // 2, T), abs(d["Z3"][-1, i]), d["dis"][T // 2, i], d["dis"][-1, i], d["umax"][-10:, i].max(), d["low"][-10:, i].min()), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 1:
        show(a[0]); sys.exit()
    if len(a) < 10:
        sys.exit(__doc__)
    run(a[0], a[1], float(a[2]), a[3], int(a[4]), a[5], float(a[6]), int(a[7]), float(a[8]), [float(v) for v in a[9:]])
