# -*- coding: utf-8 -*-
"""Stage B, part B2: Part V's pumped cell with a second program of another kind (as b_indep.py for B3), written for this check only.  Written 24 December 2026.  Processor only.   writes b_indep2.json
Why: round 1's explorer has no onset with 20 ohm um under law M, this lane's program has one at 0.28.  And: do the pumped states have jumps from cell to cell?
Staggered grid: density and stress at the middles of the cells, flow (law M) or momentum (law G) at the faces.  The first face is the source end, the last one the closed drain end.  Central differences, Runge-Kutta 4, weak fourth-difference
filter of strength f per step (not on the first two cells).  The small wave is the imaginary part (1e-30) of the state.
Source end: density h_w = h_s(t) - Z q / K (contact law), the flow of the first face follows from the momentum equation over the first half cell.  Stress at the end: "both": none at all times.  "density": none while fluid flows in, the
value of the inside while it flows out; the change is spread over -0.01 ... +0.01 of the speed (linear), as in the table of B2.
usage: b_indep2.py <set>   sets: r0, r20, r57, g"""
import json
import math
import os
import sys
import time

import numpy as np

LU, F0, NU0, TEE, VF = 576.62, 0.247350, 0.01544, 0.3356, 0.42896
W0 = 2 * math.pi * F0; TC, PS, VF2, EPS, WID = 1 / F0, 0.24735, VF * VF, 1e-30, 0.01
HERE = os.path.dirname(os.path.abspath(__file__)); K1, K2, B0, B1, L = 0.240009, 0.265803, 109.967 / LU, (109.967 + 68.936) / LU, 288.869 / LU      # MODEL.md of Part V's package, section 2


num = lambda x: float(x) if np.isfinite(x) else None


def u_of(p, h):
    X2 = p * p / (VF2 * h); return p / (np.sqrt(h) * np.sqrt(0.5 * (X2 + np.sqrt(X2 * X2 + 4))))


class Prog:
    def __init__(self, rows, law, N, per, filt, edge=10.0):
        self.rows, self.law, self.N, self.per, self.f = rows, law, N, per, filt; self.dx, self.dt = L / N, TC / per; w = edge / (2 * math.atanh(0.8)) / LU; wg = 10.0 / (2 * math.atanh(0.8)) / LU; st = lambda z, a: 0.5 * (1 + np.tanh(z / a))
        self.xc = (np.arange(N) + 0.5) * self.dx; g = lambda x: K1 + (K2 - K1) * (st(x - B0, w) - st(x - B1, w)); pat = lambda x: 1 - st(x - B0, wg) - st(x - B1, wg); self.K, self.Kw = g(self.xc), float(g(np.zeros(1))[0]); self.pat, self.patw = pat(self.xc), float(pat(np.zeros(1))[0])
        c = lambda k: np.array([r[k] for r in rows], float)[:, None]; self.p, self.Z, self.itau = c("p"), c("R") / 169.75, 1 / np.array([3.4359 if r["ps"] == 0.85 else 1.6169 for r in rows])[:, None]; self.both = np.array([r["end"] == "both" for r in rows])[:, None]; self.B = len(rows)

    def rhs(self, t, h, q, P, env):
        """h, P: (rows, N); q: (rows, N) flow or momentum at the faces 0 ... N - 1; the face N is closed"""
        K, dx = self.K, self.dx; s = env(t) * math.sin(2 * W0 * t) * self.p; ref, rw = 1 + s * self.pat, 1 + s * self.patw; z = np.zeros((self.B, 1), h.dtype); q0 = q[:, :1]; hf = 0.5 * (h[:, 1:] + h[:, :-1])
        if self.law == "M":
            hw = rw - self.Z * q0 / self.Kw; u0 = q0 / hw; J0 = q0; Jf = q; u = np.concatenate([u0, q[:, 1:] / hf, z], 1)
        else:
            hw = rw + 0 * q0
            for _ in range(5):
                hw = rw - self.Z * hw * u_of(q0, hw) / self.Kw
            u0 = u_of(q0, hw); uf = u_of(q[:, 1:], hf); J0 = hw * u0; Jf = np.concatenate([J0, hf * uf], 1); u = np.concatenate([u0, uf, z], 1)
        out = np.clip(0.5 - u0.real / (2 * WID), 0, 1); d = np.where((out > 0) & (out < 1), -1 / (2 * WID), 0.0); share = out + (1j * d * u0.imag if np.iscomplexobj(u0) else 0); Pw = np.where(self.both, 0, share * (1.5 * P[:, :1] - 0.5 * P[:, 1:2])); Ja = np.concatenate([Jf, z], 1); qa = np.concatenate([q, z], 1); qc = 0.5 * (qa[:, 1:] + qa[:, :-1])
        if self.law == "M":
            F = qc * qc / h - P; Fw = q0 * q0 / hw - Pw; phi = K * (h - ref); phw = self.Kw * (hw - rw)
            a0 = -(F[:, :1] - Fw) / (dx / 2) - 0.5 * (hw + h[:, :1]) * (phi[:, :1] - phw) / (dx / 2) - q0 * self.itau; a = -(F[:, 1:] - F[:, :-1]) / dx - hf * (phi[:, 1:] - phi[:, :-1]) / dx - q[:, 1:] * self.itau
        else:
            G = lambda p, h: np.sqrt(0.5 * (p * p / (VF2 * h) + np.sqrt((p * p / (VF2 * h)) ** 2 + 4))); Bm = VF2 * (np.sqrt(h) * G(qc, h) - 1) + (K - VF2 / 2) * (h - 1) - K * s * self.pat; Bw = VF2 * (np.sqrt(hw) * G(q0, hw) - 1) + (self.Kw - VF2 / 2) * (hw - 1) - self.Kw * s * self.patw
            a0 = -(Bm[:, :1] - Bw) / (dx / 2) - q0 * self.itau + (P[:, :1] - Pw) / (dx / 2) / (0.5 * (hw + h[:, :1])); a = -(Bm[:, 1:] - Bm[:, :-1]) / dx - q[:, 1:] * self.itau + (P[:, 1:] - P[:, :-1]) / dx / hf
        return -(Ja[:, 1:] - Ja[:, :-1]) / dx, np.concatenate([a0, a], 1), (-P + NU0 * h * (u[:, 1:] - u[:, :-1]) / dx) / TEE

    def smooth(self, a, even):
        s = 1 if even else -1; g = np.concatenate([a, s * (a[:, :-3:-1] if even else np.concatenate([np.zeros_like(a[:, :1]), a[:, :-2:-1]], 1))], 1); b = a.copy(); b[:, 2:] -= self.f / 16 * (g[:, 4:] - 4 * g[:, 3:-1] + 6 * g[:, 2:-2] - 4 * g[:, 1:-3] + g[:, :-4]); return b

    def run(self, h, q, P, n0, n, env, look=False):
        dt = self.dt; um, jump, hm = np.zeros(self.B), np.zeros(self.B), np.full(self.B, 9.0); out = []
        with np.errstate(all="ignore"):
            for i in range(n0, n0 + n):
                t = i * dt
                if look:
                    out.append((9 * h[:, -1] - h[:, -2]).imag / 8 / EPS)
                a = self.rhs(t, h, q, P, env); b = self.rhs(t + dt / 2, h + dt / 2 * a[0], q + dt / 2 * a[1], P + dt / 2 * a[2], env); c = self.rhs(t + dt / 2, h + dt / 2 * b[0], q + dt / 2 * b[1], P + dt / 2 * b[2], env); d = self.rhs(t + dt, h + dt * c[0], q + dt * c[1], P + dt * c[2], env)
                h, q, P = [y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4) for y, k1, k2, k3, k4 in zip((h, q, P), a, b, c, d)]
                if self.f:
                    h, q, P = self.smooth(h, True), self.smooth(q, False), self.smooth(P, True)
                if i % 8 == 0:
                    H, w = h.real, q.real; hf = np.concatenate([H[:, :1], 0.5 * (H[:, 1:] + H[:, :-1])], 1); um = np.fmax(um, np.abs(w / hf if self.law == "M" else u_of(w, hf)).max(1)); hm = np.fmin(hm, H.min(1)); jump = np.fmax(jump, np.abs(np.diff(H, axis=1)).max(1))
        return h, q, P, um, hm, jump, out

    def rate(self, settle=12, follow=40, mean=40):
        """pump on over 6 units, 12 carrier periods; then 40 times the mean of the state and the state half a carrier period later (this takes a 1-THz wave out and leaves the pumped state); then the small wave"""
        ramp = 6.0; env = lambda t: 1.0 if t >= ramp else 0.5 * (1 - math.cos(math.pi * t / ramp)); h, q, P = np.ones((self.B, self.N)), np.zeros((self.B, self.N)), np.zeros((self.B, self.N)); n = settle * self.per; h, q, P, um0, hm0, j0, _ = self.run(h, q, P, 0, n, env); H = [h]; g = self.per // 2
        
        for _ in range(mean):
            x = self.run(h, q, P, n, g, env); h, q, P = 0.5 * (h + x[0]), 0.5 * (q + x[1]), 0.5 * (P + x[2])
        h2 = self.run(h, q, P, n, g, env); rep = np.abs(h2[0] - h).max(1); h, q, P, um, hm, jump, y = self.run(h + 1j * EPS * np.sin(math.pi / 2 * self.xc / L), q + 0j, P + 0j, n, follow * self.per, env, True); y = np.array(y).reshape(follow, self.per, self.B); t = (n + np.arange(follow * self.per)).reshape(follow, self.per) * self.dt
        Z = np.array([2j / self.per * (np.exp(-1j * W0 * a)[:, None] * (b - b.mean(0))).sum(0) for a, b in zip(t, y)]); k = np.arange(follow); a = follow // 2; out = []
        for v in (h2[3], h2[4], h2[5]):
            v[~np.isfinite(rep)] = np.nan
        for i, r in enumerate(self.rows):
            ok = np.isfinite(Z[:, i]).all() and (np.abs(Z[:, i]) > 0).all(); out.append(dict(r, law=self.law, cells=self.N, steps_per_period=self.per, filter=self.f, rate_per_ps=float(np.polyfit(k[a:], np.log(np.abs(Z[a:, i])), 1)[0] / (TC * PS)) if ok else None, pumped_state_lost=not bool(np.isfinite(rep[i])), umax=num(h2[3][i]), density_min=num(h2[4][i]), largest_jump=num(h2[5][i]), repeats_within=num(rep[i]), Z=[[None if not np.isfinite(x) else float(x) for x in f] for f in (Z[:, i].real, Z[:, i].imag)]))
        return out


if __name__ == "__main__":
    f = os.path.join(HERE, "b_indep2.json"); out = json.load(open(f, encoding="utf-8"))["rows"] if os.path.exists(f) else []; what = sys.argv[1]; r = lambda R, end, ps, *p: [dict(p=x, R=R, end=end, ps=ps) for x in p]
    if what == "r0":
        rows, law, grids = r(0, "both", 0.85, 0.0, 0.10, 0.14, 0.15) + r(0, "density", 0.85, 0.10, 0.13, 0.14, 0.15) + r(0, "density", 0.4, 0.24, 0.26), "M", ((80, 800, 0.002), (160, 1600, 0.002), (80, 800, 0.0))
    elif what == "r20":
        rows, law, grids = [x for e in ("both", "density") for x in r(20.0, e, 0.85, 0.10, 0.20, 0.24, 0.26, 0.28, 0.30, 0.32, 0.34, 0.36)], "M", ((80, 800, 0.002), (80, 800, 0.008), (160, 1600, 0.002), (160, 1600, 0.008))
    elif what == "r57":
        rows, law, grids = r(57.2, "both", 0.85, 0.10, 0.24, 0.32, 0.36) + r(57.2, "density", 0.85, 0.10, 0.24, 0.32, 0.36) + r(150.0, "density", 0.85, 0.10, 0.32), "M", ((80, 800, 0.002),)
    else:
        rows, law, grids = r(0, "density", 0.85, 0.10, 0.24, 0.26, 0.28, 0.32) + r(0, "both", 0.85, 0.26, 0.28) + r(20.0, "density", 0.85, 0.20, 0.32, 0.36, 0.40, 0.43) + r(0, "density", 0.4, 0.36, 0.38, 0.40) + r(57.2, "density", 0.85, 0.24, 0.36), "G", ((80, 800, 0.002), (160, 1600, 0.002))
    try:
        mine = {(x["law"], x["source_end"], x["R_ohm_um"], x["friction_ps"], round(x["p"], 3)): x.get("rate_matrix") for x in json.load(open(os.path.join(HERE, "b_B2.json"), encoding="utf-8"))["rows"]}
    except OSError:
        mine = {}
    for N, per, filt in grids:
        t = time.time(); a = Prog(rows, law, N, per, filt).rate(); out = [x for x in out if not (x["law"] == law and (x["cells"], x["steps_per_period"], x["filter"]) == (N, per, filt) and any(all(x[k] == y[k] for k in ("p", "R", "end", "ps")) for y in rows))] + a
        json.dump(dict(what="second program for B2, 10-nm edge", time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(f, "w", encoding="utf-8")); print("law %s, %d cells, %d steps per period, filter %g, %.0f s" % (law, N, per, filt, time.time() - t), flush=True)
        for x in a:
            m = mine.get((law, x["end"], x["R"], x["ps"], round(x["p"], 3))); print("   R %5.1f %-7s %.2f ps p %.2f: %s (speed %s, density %s, largest step from cell to cell %s, repeats within %s) | this lane's matrix %s" % (x["R"], x["end"], x["ps"], x["p"], "LOST" if x["rate_per_ps"] is None else "%+.4f" % x["rate_per_ps"], *["-" if x[k] is None else "%.3f" % x[k] for k in ("umax", "density_min", "largest_jump")], "-" if x["repeats_within"] is None else "%.0e" % x["repeats_within"], "-" if m is None else "%+.4f" % m), flush=True)
