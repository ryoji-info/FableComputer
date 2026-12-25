# -*- coding: utf-8 -*-
"""Stage B, check of the last cell of B3: a second, independent program for the mirrored cell under law G with a wire at each wall (gain\\cells_law_G.json, law_G_loaded).

Written new from PLAN2.md, 1.1 and 1.3, and from the equations in the file; it shares only the clock's window (cell3.burst) with this code.  Staggered grid: density h and stress P in the cells, momentum p on
the faces; classical Runge-Kutta steps of fourth order; no smoothing.  At a wall the flow is algebraic: I = (B(h_w, p = 0) - U) / Z, h_w extrapolated from the two last cells; X dU/dt = I; no stress.
    h_t = -(h u)_x;   p_t = -B_x - p/tau + (m_s/h) P_x;   tau_ee P_t = nu0 h u_x - P;   B = v_F^2 (sqrt(h) G(b) - m_s) + E_s (h - h_s) - V;   u = v_F b, p = sqrt(h) u G(b), G = (1 - b^2)^(-1/4)
No stress at the wall: across the thin layer at the wall B - (m_s/h) P is continuous, so the wire sees B - (m_s/h) P of the inside.  Three forms, WALL = all (no stress at all times), in (only while fluid
flows into the sheet), free (nothing is asked of the stress).
With "closed" the walls let nothing through (the second cell of the file, law_G_closed, as a test of this program); its output is y = density of the last cell minus the density that its S gate asks for
(plan 1.5), odd part of the two ends.  The first two logs of the closed cell, 07:06 and 07:07, print the density itself, without that subtraction (gains 4.25 without pump).
usage: b_indep.py <loaded|closed> <grid cells> <input> <all|in|free> [scale ...]"""
import json, math, os, sys, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cell3 as C

LU, VF, NU, TE, W0, ZU, TAU = 576.62, 0.42896, 0.01544, 0.3356, 2 * math.pi * 0.247350, 169.75, 3.4359; VF2 = VF * VF; END, T0 = 38.864, 1 / 0.247350
s_ = lambda g: (1 + g) / np.sqrt(1 + 2 * g); G1 = 9.343570619760712; Kf = lambda h, d: (s_(G1 * d / 10 * np.sqrt(h)) / s_(G1)) ** 2 / h


def b_of(X):
    return np.sign(X) * np.sqrt(2 * X * X / (X * X + np.sqrt(X ** 4 + 4)))


def window(x, a, b):
    w = 10.0 / (2 * math.atanh(0.8)); return 0.5 * (np.tanh((x - a) / w) - np.tanh((x - b) / w))


def run(kind, N, inp, wall, scales):
    c = json.load(open(os.path.join(os.path.dirname(HERE), "gain", "cells_law_G.json"), encoding="utf-8"))["law_G_" + kind]; l = c["half_lengths_nm"]; Si, gap, So = l["Si"], l["gap"], l["So"]; L = Si + gap + So; dT, dS, dB = c["stack_nm"]; dS_, dG_ = 1 / (1 / dT + 1 / dS), 1 / (1 / dT + 1 / (dS + dB)); tS, tG = (1 / dT) / (1 / dT + 1 / dS), (1 / dT) / (1 / dT + 1 / (dS + dB))
    dx = 2 * L / N; x = -L + dx * (np.arange(N) + 0.5); far = 1e4; f = window(x, Si, Si + gap) + window(x, -Si - gap, -Si); hs = 1 + c["levels"]["T"] * np.ones(N); K = Kf(hs, dS_) + (Kf(hs, dG_) - Kf(hs, dS_)) * f; rT = 1 + (tG / tS - 1) * f; ms = np.sqrt(hs); Es = ms * K - VF2 / (2 * ms); KS1 = float(Kf(1.0, dS_)); d = dx / LU
    W = dict(Si=window(x, -Si, Si), SoR=window(x, Si + gap, far), SoL=window(x, -far, -Si - gap), T=rT); W["So"] = W["SoR"] + W["SoL"]; rows = [(s, ph) for s in scales for ph in (0.0, 90.0)]; B_ = len(rows); S = np.array([r[0] for r in rows])[:, None]; PH = np.radians([r[1] for r in rows])[:, None]
    X = c["load"]["capacitance_in_model_units_X"] if kind == "loaded" else 1.0; Z = c["load"]["series_resistance_ohm_um"] / ZU if kind == "loaded" else None
    pump = [(v["a"], v["THz"], math.radians(v["phase_deg"]), W[v["electrode"]]) for v in c["voltages_at_scale_1"]]; V = lambda t: KS1 * float(C.burst(np.array([t]))[0]) * (S * sum(a * math.sin(j * W0 * t + q) * w for a, j, q, w in pump) + inp * np.sin(W0 * t + PH) * (W["SoR"] - W["SoL"]))

    def rhs(t, h, p, P, U, u_out=False):
        v = V(t); hf = 0.5 * (h[:, 1:] + h[:, :-1]); pc = np.empty_like(h); u = np.zeros((B_, N + 1)); u[:, 1:-1] = VF * b_of(p[:, 1:-1] / (VF * np.sqrt(hf))); I = np.zeros((B_, 2)); q = np.zeros((B_, N + 1)); q[:, 1:-1] = hf * u[:, 1:-1]; pw = np.zeros((B_, 2))
        if Z is not None:
            for e, (i, j, s) in enumerate(((-1, -2, 1.0), (0, 1, -1.0))):
                hw = 1.5 * h[:, i] - 0.5 * h[:, j]; vw = 1.5 * v[:, i] - 0.5 * v[:, j]; I0 = (VF2 * (np.sqrt(hw) - ms[i]) + Es[i] * (hw - hs[i]) - vw - U[:, e]) / Z; I1 = I0 - ms[i] / hw * (1.5 * P[:, i] - 0.5 * P[:, j]) / Z; I[:, e] = I1 if wall == "all" else I0 if wall == "free" else np.where(I1 < 0, I1, np.maximum(I0, 0.0)); uw = s * I[:, e] / hw; b = uw / VF; pw[:, e] = np.sqrt(hw) * uw * (1 - b * b) ** -0.25; q[:, -1 if e == 0 else 0] = s * I[:, e]; u[:, -1 if e == 0 else 0] = uw
        pf = p.copy(); pf[:, -1], pf[:, 0] = pw[:, 0], pw[:, 1]; pc = 0.5 * (pf[:, 1:] + pf[:, :-1]); r = np.sqrt(h); b = b_of(pc / (VF * r)); B = VF2 * (r * (1 - b * b) ** -0.25 - ms) + Es * (h - hs) - v
        dp = np.zeros_like(p); dp[:, 1:-1] = -(B[:, 1:] - B[:, :-1]) / d - p[:, 1:-1] / TAU + 0.5 * (ms[1:] + ms[:-1]) / hf * (P[:, 1:] - P[:, :-1]) / d; return -(q[:, 1:] - q[:, :-1]) / d, dp, (NU * h * (u[:, 1:] - u[:, :-1]) / d - P) / TE, I / X, u

    h, p, P, U = np.repeat(hs[None], B_, 0), np.zeros((B_, N + 1)), np.zeros((B_, N)), np.zeros((B_, 2)); cmax = math.sqrt(float((K * hs / ms * 1.6).max()) + VF2) * 1.15 + VF; dt = 1.1 * d / cmax; n = int(math.ceil(END / dt)); dt = END / n; um, low = np.zeros(B_), np.full(B_, 9.0); acc = np.zeros((B_, 3, 5)); q0 = h.sum(1) * d; tic = time.time(); basis = lambda t: np.array([1.0, math.sin(W0 * t), math.cos(W0 * t), math.sin(2 * W0 * t), math.cos(2 * W0 * t)]); M = np.zeros((5, 5))
    for k in range(n):
        t = k * dt; a1 = rhs(t, h, p, P, U); y = lambda a, c_: (h + c_ * a[0], p + c_ * a[1], P + c_ * a[2], U + c_ * a[3]); a2 = rhs(t + dt / 2, *y(a1, dt / 2)); a3 = rhs(t + dt / 2, *y(a2, dt / 2)); a4 = rhs(t + dt, *y(a3, dt)); h, p, P, U = (z + dt / 6 * (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) for i, z in enumerate((h, p, P, U)))
        um, low = np.maximum(um, np.abs(a1[4]).max(1)), np.minimum(low, h.min(1))
        if t + dt > END - T0:
            g = basis(t + dt); M += np.outer(g, g); acc += np.stack([0.5 * (U[:, 0] - U[:, 1]), h[:, -1] - hs[-1], h[:, 0] - hs[0]], 1)[:, :, None] * g
    co = np.linalg.solve(M, acc.reshape(-1, 5).T).T.reshape(B_, 3, 5); ph = co[..., 1] + 1j * co[..., 2]; out = ph[:, 0] * (1 - tS) / KS1 if kind == "loaded" else 0.5 * (ph[:, 1] - ph[:, 2]) - inp * np.exp(1j * PH[:, 0]) * KS1 / float(ms[-1] * K[-1]); print("%s, wall %s, %d cells, %d steps, input %g, %.0f s; charge of sheet and wires changes by %.1e at most" % (kind, wall, N, n, inp, time.time() - tic, np.abs(h.sum(1) * d + X * U.sum(1) - q0).max() if kind == "loaded" else np.abs(h.sum(1) * d - q0).max()))
    res = []
    for i, s in enumerate(scales):
        z = out[2 * i:2 * i + 2] / inp; sv = np.linalg.svd(np.stack([z.real, z.imag]), compute_uv=False); res.append(dict(kind=kind, wall=wall, cells=N, steps=n, input=inp, scale=s, largest=float(sv[0]), smallest=float(sv[1]), umax=float(um[2 * i:2 * i + 2].max()), low=float(low[2 * i:2 * i + 2].min()))); print("   scale %g: gains %.4f, %.4f; largest speed %.4f, lowest density %.4f" % (s, sv[0], sv[1], res[-1]["umax"], res[-1]["low"]), flush=True)
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    r = run(a[0], int(a[1]), float(a[2]), a[3], [float(s) for s in a[4:]] or ([0.0, 0.9, 1.0, 1.05] if a[0] == "loaded" else [0.0, 0.8, 0.9, 1.0])); f = os.path.join(HERE, "b_indep.json"); old = json.load(open(f)) if os.path.exists(f) else []; json.dump(old + r, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
