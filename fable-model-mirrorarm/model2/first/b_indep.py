# -*- coding: utf-8 -*-
"""Stage B, part B3: the pumped closed cells once more with a second program of another kind, written for this check only.  Written 24 December 2026.  Processor only.   writes b_indep.json
Why: under law M this code's rates lie 0.014 to 0.024 per ps below those of round 1's checker, whatever is changed (b_visc.json), although the equations read the same.  Is it the scheme?
This program shares nothing with cell3/card3/sim3 but the numbers of the cells: staggered grid (density and stress at the middles, flow or momentum at the faces), central differences, Runge-Kutta of fourth order, no predictor-corrector.
The small wave is carried as the imaginary part (1e-30) of the state, so it is the exact linearisation of the scheme.  A fourth-difference filter of strength f per step keeps ripples down; f is varied.
Law M: h_t = - q_x ;  q_t = - (q^2/h - P)_x - (h/m) phi_x - q/tau ;  phi = m K (h - h_s) - V ;  tau_ee P_t = - P + nu0 h u_x .
Law G: h_t = - (h u)_x ;  p_t = - B_x - p/tau + (m/h) P_x ;  B = sqrt(h) vF^2 G(b) - m vF^2 + E_s (h - h_s) - V ;  same P .        Closed ends: no flow.
usage: b_indep.py [quick]"""
import json
import math
import os
import sys
import time

import numpy as np

import b_closed as Q
from cell3 import HERE

LU, F0, NU0, TEE, VF, TAU, G10 = 576.62, 0.247350, 0.01544, 0.3356, 0.42896, 3.4359, 9.343570619760712
W0 = 2 * math.pi * F0; TC, PS, VF2, EPS = 1 / F0, 0.24735, VF * VF, 1e-30
sg = lambda g: (1 + g) / np.sqrt(1 + 2 * g); SC2 = 1 / sg(G10) ** 2


class Prog:
    def __init__(self, name, scales, law, N, per, filt, edge=10.0):
        d = Q.block(name); ln, (dT, dS, dB) = d["half_lengths_nm"], d["stack_nm"]; b0, b1 = ln["Si"], ln["Si"] + ln["gap"]; L = (b1 + ln["So"]) / LU; self.N, self.dx, self.law, self.f = N, 2 * L / N, law, filt; w = edge / (2 * math.atanh(0.8)); wg = 10.0 / (2 * math.atanh(0.8))
        xc = (np.arange(N) + 0.5) * self.dx - L; xf = np.arange(1, N) * self.dx - L; self.per = per; self.dt = TC / per; self.B = len(scales); st = lambda z, a: 0.5 * (1 + np.tanh(z / a))
        gS, gG = [G10 / 10 / (1 / dT + 1 / x) for x in (dS, dS + dB)]; tS, tG = [(1 / dT) / (1 / dT + 1 / x) for x in (dS, dS + dB)]

        def at(x):
            a = np.abs(x) * LU; win = dict(T=np.ones_like(a), Si=1 - st(a - b0, wg), So=st(a - b1, wg)); hs = 1 + sum(v * win[e] for e, v in d["levels"].items()); f = st(a - b0, w) - st(a - b1, w); k = lambda g: SC2 * sg(g * np.sqrt(hs)) ** 2 / hs; return hs, k(gS) + (k(gG) - k(gS)) * f, win, 1 + (tG / tS - 1) * f
        self.hs, K, win, r = at(xc); self.m = np.sqrt(self.hs); self.mK = self.m * K; hf = at(xf)[0]; self.mf = np.sqrt(hf); K1 = SC2 * sg(gS) ** 2; self.E = self.mK - VF2 / (2 * self.m); self.V = np.zeros((2, N)); self.K1 = K1
        for v in d["voltages_at_scale_1"]:
            assert v["THz"] == 2
            s = v["a"] * K1 * win[v["electrode"]] * (r if v["electrode"] == "T" else 1.0); ph = math.radians(v["phase_deg"]); self.V += s * np.array([math.cos(ph), math.sin(ph)])[:, None]
        self.S = np.array(scales, float)[:, None]; self.x = xc; self.L = L; odd = st(xc * LU - b1, wg) - st(-xc * LU - b1, wg); self.odd = K1 * odd

    def rhs(self, t, h, q, P, env, inp):
        V = env(t) * (self.S * (self.V[0] * math.sin(2 * W0 * t) + self.V[1] * math.cos(2 * W0 * t)) + (0 if inp is None else inp(t) * self.odd)); dx = self.dx; hf = 0.5 * (h[:, 1:] + h[:, :-1]); z = np.zeros((len(h), 1), h.dtype)
        if self.law == "M":
            phi = self.mK * (h - self.hs) - V; u = q / hf; qa = np.concatenate([z, q, z], 1); qc = 0.5 * (qa[:, 1:] + qa[:, :-1]); F = qc * qc / h - P
            dq = -(F[:, 1:] - F[:, :-1]) / dx - hf / self.mf * (phi[:, 1:] - phi[:, :-1]) / dx - q / TAU
        else:
            X2 = q * q / (VF2 * hf); b = q / (VF * np.sqrt(hf)) * np.sqrt(2 / (X2 + np.sqrt(X2 * X2 + 4))); u = VF * b; qa = np.concatenate([z, hf * u, z], 1)
            # sqrt(h) G at the middles: from the momentum averaged there
            pa = np.concatenate([z, q, z], 1); pc = 0.5 * (pa[:, 1:] + pa[:, :-1]); Y = pc * pc / (VF2 * h); bc2 = 2 * Y / (Y + np.sqrt(Y * Y + 4)); Bm = np.sqrt(h) * VF2 * (1 - bc2) ** -0.25 - self.m * VF2 + self.E * (h - self.hs) - V
            dq = -(Bm[:, 1:] - Bm[:, :-1]) / dx - q / TAU + self.mf / hf * (P[:, 1:] - P[:, :-1]) / dx
        ua = np.concatenate([z, u, z], 1); return -(qa[:, 1:] - qa[:, :-1]) / dx, dq, (-P + NU0 * h * (ua[:, 1:] - ua[:, :-1]) / dx) / TEE

    def smooth(self, a, even):
        s = 1 if even else -1; g = np.concatenate([s * a[:, 1::-1], a, s * a[:, :-3:-1]], 1); return a - self.f / 16 * (g[:, 4:] - 4 * g[:, 3:-1] + 6 * g[:, 2:-2] - 4 * g[:, 1:-3] + g[:, :-4])

    def run(self, h, q, P, n0, n, env, inp=None, look=None):
        dt = self.dt; um = np.zeros(len(h)); hm = np.full(len(h), 9.0); out = []
        for i in range(n0, n0 + n):
            t = i * dt
            if look:
                out.append(look(h))
            a = self.rhs(t, h, q, P, env, inp); b = self.rhs(t + dt / 2, h + dt / 2 * a[0], q + dt / 2 * a[1], P + dt / 2 * a[2], env, inp); c = self.rhs(t + dt / 2, h + dt / 2 * b[0], q + dt / 2 * b[1], P + dt / 2 * b[2], env, inp); d = self.rhs(t + dt, h + dt * c[0], q + dt * c[1], P + dt * c[2], env, inp)
            h, q, P = [self.smooth(y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), e) for y, k1, k2, k3, k4, e in zip((h, q, P), a, b, c, d, (True, False, True))]
            if i % 8 == 0:
                hf = 0.5 * (h[:, 1:] + h[:, :-1]).real; w = q.real; u = w / hf if self.law == "M" else VF * w / (VF * np.sqrt(hf)) * np.sqrt(2 / (w * w / (VF2 * hf) + np.sqrt((w * w / (VF2 * hf)) ** 2 + 4))); um = np.fmax(um, np.abs(u).max(1)); hm = np.fmin(hm, h.real.min(1))
        return h, q, P, um, hm, out

    def phasors(self, y, n0):
        t = (n0 + np.arange(len(y))) * self.dt; y = np.array(y).reshape(-1, self.per, len(y[0])); t = t.reshape(-1, self.per); return np.array([2j / self.per * (np.exp(-1j * W0 * a)[:, None] * (b - b.mean(0))).sum(0) for a, b in zip(t, y)])

    def rate(self, settle=50, follow=40):
        ramp = 6.0; env = lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * t / ramp)); h, q, P = np.tile(self.hs, (self.B, 1)), np.zeros((self.B, self.N - 1)), np.zeros((self.B, self.N)); h, q, P, um0, hm0, _ = self.run(h, q, P, 0, settle * self.per, env)
        h = h + 1j * EPS * self.hs * np.sin(math.pi / 2 * self.x / self.L); e = lambda a: 1.5 * a[:, -1] - 0.5 * a[:, -2]; look = lambda h: ((1.5 * h[:, -1] - 0.5 * h[:, -2]) - (1.5 * h[:, 0] - 0.5 * h[:, 1])).imag / 2 / EPS
        h, q, P, um, hm, y = self.run(h, q + 0j, P + 0j, settle * self.per, follow * self.per, env, None, look); Z = self.phasors(y, settle * self.per); k = np.arange(follow); a = follow // 2
        return dict(rate_per_ps=[float(np.polyfit(k[a:], np.log(np.abs(Z[a:, i])), 1)[0] / (TC * PS)) for i in range(self.B)], umax=um.tolist(), density_min=hm.tolist(), Z=[[Z[:, i].real.tolist(), Z[:, i].imag.tolist()] for i in range(self.B)])

    def slot(self, a=0.01, read=38.864):
        """one slot from rest: window of 0.8 slots with raised-cosine edges of 4 units; time counted from the start of the slot at a whole number of the plan's 150 units"""
        T0, on = 150.0, 0.8 * 58.58; env = lambda t: 0.0 if t <= T0 or t >= T0 + on else 0.5 * (1 - math.cos(math.pi * min(t - T0, T0 + on - t, 4.0) / 4.0)); n1 = int(math.floor((T0 + read) / self.dt)); n0 = int(T0 / self.dt); res = []
        for ph in (None, 0.0, 90.0):
            h, q, P = np.tile(self.hs, (self.B, 1)), np.zeros((self.B, self.N - 1)), np.zeros((self.B, self.N)); inp = None if ph is None else (lambda t, c=math.radians(ph): a * math.sin(W0 * t + c))
            h, q, P, um, hm, _ = self.run(h, q, P, n0, n1 - self.per - n0, env, inp); look = lambda h: ((1.5 * h[:, -1] - 0.5 * h[:, -2]) - (1.5 * h[:, 0] - 0.5 * h[:, 1])) / 2; h, q, P, um2, hm2, y = self.run(h, q, P, n1 - self.per, self.per, env, inp, look); res.append((self.phasors(y, n1 - self.per)[0], np.fmax(um, um2), np.fmin(hm, hm2)))
        out = []
        for i in range(self.B):
            # y = h - h_ref: the swing of h_ref at the wall (input and pump on the outer gate) is taken off
            off = lambda ph: 0 if ph is None else a * self.K1 / self.mK[-1] * np.exp(1j * math.radians(ph)); z = [res[k][0][i] - off(ph) for k, ph in enumerate((None, 0.0, 90.0))]; d = [(z[1] - z[0]) / a, (z[2] - z[0]) / a]; s = np.linalg.svd(np.array([[d[0].real, d[1].real], [d[0].imag, d[1].imag]]), compute_uv=False); out.append(dict(gain_largest=float(s[0]), gain_smallest=float(s[1]), umax=float(max(r[1][i] for r in res)), density_min=float(min(r[2][i] for r in res))))
        return out


if __name__ == "__main__":
    out = []; MINE = {("run_B", "M"): "-0.1361, -0.0985; gains 4.390, 4.904", ("cell_W", "M"): "-0.0200, +0.0539", ("law_G_closed", "G"): "-0.4668; gain 7.934", ("run_B", "G"): "-0.6683, -0.6685; gains 2.018, 2.082"}; CH = {("run_B", "M"): "-0.11 to -0.13, -0.07 to -0.08; gains 4.66, 5.30", ("cell_W", "M"): "+0.002, +0.088", ("law_G_closed", "G"): "-0.459; gain 8.3 (lane D)", ("run_B", "G"): "-"}
    todo = [("run_B", "M", (0.0, 0.9, 1.0), 166, 1200, 0.004, True), ("run_B", "M", (0.0, 0.9, 1.0), 332, 2400, 0.002, True), ("run_B", "M", (0.0, 0.9, 1.0), 332, 2400, 0.0005, False), ("cell_W", "M", (0.9, 1.0), 302, 3200, 0.002, False), ("cell_W", "M", (0.9, 1.0), 302, 3200, 0.0005, False), ("law_G_closed", "G", (0.0, 1.0), 264, 3200, 0.002, True), ("run_B", "G", (0.9, 1.0), 332, 2400, 0.002, True)]
    if sys.argv[1:] == ["quick"]:
        todo = todo[:1]
    for name, law, S, N, per, f, gain in todo:
        t = time.time(); p = Prog(name, S, law, N, per, f); r = p.rate(); g = p.slot() if gain else None; out.append(dict(cell=name, law=law, scales=list(S), cells=N, steps_per_period=per, filter=f, rate=r, one_slot=g))
        print("%s law %s, %d cells, %d steps per period, filter %g: scales %s: rates %s (speeds %s)%s | this lane's code (0.9, 1.0) %s | others %s | %.0f s" % (name, law, N, per, f, S, " ".join("%+.4f" % x for x in r["rate_per_ps"]), " ".join("%.4f" % x for x in r["umax"]), "" if g is None else "; gains " + " ".join("%.3f/%.3f (%.3f)" % (x["gain_largest"], x["gain_smallest"], x["umax"]) for x in g), MINE[name, law], CH[name, law], time.time() - t), flush=True)
        json.dump(dict(what="second program for B3, 10-nm edge", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(os.path.join(HERE, "b_indep.json"), "w", encoding="utf-8"))
