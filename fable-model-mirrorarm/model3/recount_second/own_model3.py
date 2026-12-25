# -*- coding: utf-8 -*-
"""Step 4: a program of the recount's own for one arm A85 or A85S (law G), written from PLAN2.md 1.1 to 1.5 and PLAN3.md 1.2 to 1.4.  It started from round 2's own_model2.py of this recount
(model2\\recount_second; staggered grid: density h and stress P in the cells, momentum per carrier p on the faces; Runge-Kutta of fourth order); nothing of the driver's module is used.
New here: width (contact g_c = 0.5279 W0/W), any level lambda between the bits, the clock's profile that ends 70 nm before each end, the strip read (mean of h - h_s over the last 60 nm).
One slot from rest with held levels; output at the read end 42.864 and, going back in time step by step (adjoint), the variance of that output for the plan's thermal noise (1.4), exact for weak noise:
at rest (clock 0) and under the clock.
usage: own_model3.py <A85 | A85S> <0.85 | 0.40> [cells: 1.489 nm x this, default 2] [nonoise]   -> own3_<...>.json"""
import json, math, os, sys, time

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
LU, VF, NU0, TEE, F0 = 576.62, 0.42896, 0.01544, 0.3356, 0.247350; VF2 = VF * VF; W0 = 2 * math.pi * F0; T0 = 1 / F0; SLOT = 58.581193853837874
EW = 10.0 / (2 * math.atanh(0.8)) / LU; G10 = 9.343570619760712                # tanh edge, 10 nm from 10 to 90 %
kF = math.sqrt(math.pi * 1e16); mstar = 1.054571817e-34 * kF / 1e6; SU = LU * 1e-9 / (F0 * 1e-12); THETA = 1.380649e-23 * 353.0 / (1e16 * LU * 1e-9 * 1e-6 * mstar * SU ** 2)      # k_B T in the model's units for W = 1 um
D = torch.float64; T = lambda a: torch.as_tensor(np.asarray(a, float), dtype=D)
s_ = lambda g: (1 + g) / np.sqrt(1 + 2 * g); Kf = lambda h, d: (s_(G10 * d / 10 * np.sqrt(h)) / s_(G10)) ** 2 / h; st = lambda x, a: 0.5 * (1 + np.tanh((x - a / LU) / EW)); KS1 = float(Kf(1.0, 2.5))
A_, G_, B_ = 240.0, 60.0, 85.0; LEN = A_ + G_ + B_
LEV = dict(Si=(-0.20, 1.00), SoL=(1.00, 0.20), SoR=(1.00, 0.20))


def envelope(t):
    e = 0.8 * SLOT; return 0.0 if t <= 0 or t >= e else 0.5 * (1 - math.cos(math.pi * min(t, e - t, 4.0) / 4.0))


class Arm:
    def __init__(self, rows, strip, coarse=2.0, sigma=15.0):
        """rows = [dict(lam, clock, tau, W)]"""
        self.rows, self.strip = rows, strip; n = self.n = 2 * int(round(LEN / 1.48917 / coarse)); dx = self.dx = 2 * LEN / n / LU; x, xf = -LEN / LU + (np.arange(n) + 0.5) * dx, -LEN / LU + np.arange(n + 1) * dx; B = len(rows)
        win = dict(Si=lambda x: st(x, -A_) - st(x, A_), SoL=lambda x: 1 - st(x, -A_ - G_), SoR=lambda x: st(x, A_ + G_)); gap = lambda x: st(x, -A_ - G_) - st(x, -A_) + st(x, A_) - st(x, A_ + G_)
        e = LEN - 70.0; prof = (lambda x: st(x, 0.0) - st(x, e) - (st(x, -e) - st(x, 0.0))) if strip else (lambda x: 2 * st(x, 0.0) - 1)            # clock: + on the right half, - on the left half
        col = lambda k: np.array([r[k] for r in rows], float)[:, None]; f = {}
        for name, X in (("c", x), ("f", xf)):
            hs = 1 + sum(((1 - col("lam")) * a + col("lam") * b) * win[k](X)[None] for k, (a, b) in LEV.items()); m = np.sqrt(hs); K = Kf(hs, 2.5) + (Kf(hs, 10 / 3) - Kf(hs, 2.5)) * gap(X); V = prof(X)[None] * KS1 * (1 + (4 / 3 - 1) * gap(X)) + np.zeros((B, 1)); f[name] = (hs, m, K, V)
        lc = 160.0; p = 0.5 * (np.tanh((x + lc / LU / 2) / EW) - np.tanh((x - lc / LU / 2) / EW)) / (lc / LU); G = 0.5279 / col("W") * p; hs, m, K, V = f["c"]; hf, mf, Kf_, Vf = f["f"]; gam = 1 / col("tau") + 0.45 * G * VF2 / (2 * m); av = lambda y: np.concatenate([y[:, :1], 0.5 * (y[:, 1:] + y[:, :-1]), y[:, -1:]], 1)
        self.hs, self.m, self.K, self.V, self.G, self.hf, self.mf, self.gamf = map(T, (hs, m, K, V, G, hf, mf, av(gam))); self.mK = self.m * self.K; self.Es = self.mK - VF2 / (2 * self.m); self.clock = T(col("clock")); self.steps = int(math.ceil(T0 / (1.05 * dx / 0.95) / 40) * 40); self.dt = T0 / self.steps
        q = sigma / LU / dx; k = np.arange(-math.ceil(4 * q), math.ceil(4 * q) + 1); w = np.exp(-0.5 * (k / q) ** 2); w /= w.sum(); self.ker = T(w)[None, None]; self.lanes = (n + 1 + len(w) - 1, n + len(w) - 1); c = 2 * THETA / (dx * self.dt); self.cF, self.cP, self.cC = T(c * av(gam)), c * NU0, T(c * G)
        self.hw, self.mw, self.Kw = (np.stack([f["f"][j][:, -1], f["f"][j][:, 0]], 1) for j in range(3)); s = 1j * W0; self.nus = NU0 * s / (1 + s * TEE); self.Aw = np.stack([Vf[:, -1], Vf[:, 0]], 1) / (self.mw * self.Kw)
        c = 60.0 / LU / dx; self.ws = T(np.clip(c - np.arange(int(math.ceil(c - 1e-9))), 0.0, 1.0) / c)                # share of the cells from the end in the mean over the strip

    def smooth(self, z):
        return torch.nn.functional.conv1d(z[:, None], self.ker)[:, 0]

    def rhs(self, t, h, w, P, z=None):
        dx = self.dx; a = self.clock * envelope(t) * math.sin(W0 * t); hF = torch.cat([1.5 * h[:, :1] - 0.5 * h[:, 1:2], 0.5 * (h[:, 1:] + h[:, :-1]), 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]], 1)
        y = (w / VF) ** 2; R = torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * hF * hF))); u = w / R; q = hF * u; pc = 0.5 * (w[:, 1:] + w[:, :-1]); y = (pc / VF) ** 2; phi = VF2 * (torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * h * h))) - self.m) + self.Es * (h - self.hs) - a * self.V
        S = -self.G * phi; Sf = 0.5 * (S[:, 1:] + S[:, :-1]); dh = -(q[:, 1:] - q[:, :-1]) / dx + S; dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE; i = slice(1, -1); wi, hi = w[:, i], hF[:, i]
        dw = -(phi[:, 1:] - phi[:, :-1]) / dx + self.mf[:, i] / hi * (P[:, 1:] - P[:, :-1]) / dx - self.gamf[:, i] * wi - Sf.clamp(min=0) * wi / hi
        if z is not None:
            dw = dw + (torch.sqrt(self.cF * (self.mf / hF)) * self.smooth(z[0]))[:, i]; dP = dP + torch.sqrt(self.cP * h / self.m) * self.smooth(z[1]) / TEE; dh = dh + torch.sqrt(self.cC) * self.smooth(z[2])
        o = torch.zeros_like(dw[:, :1]); return dh, torch.cat([o, dw, o], 1), dP

    def advance(self, t, X, z=None):
        d = self.dt; add = lambda X, k, c: tuple(x + c * y for x, y in zip(X, k)); k1 = self.rhs(t, *X, z); k2 = self.rhs(t + d / 2, *add(X, k1, d / 2), z); k3 = self.rhs(t + d / 2, *add(X, k2, d / 2), z); k4 = self.rhs(t + d, *add(X, k3, d), z)
        return tuple(x + d / 6 * (a + 2 * b + 2 * c + e) for x, a, b, c, e in zip(X, k1, k2, k3, k4))

    def ends(self, X, t):
        """what the read takes at the right and at the left end now: strip mean of h - h_s, or V = m K (h - h_ref) - (m/h_s) P at the wall"""
        h, _, P = X
        if self.strip:
            d = h - self.hs; k = len(self.ws); return torch.stack([(d[:, -k:].flip(1) * self.ws).sum(1), (d[:, :k] * self.ws).sum(1)], 1)
        a = self.clock * envelope(t) * math.sin(W0 * t); v = self.mK * (h - self.hs) - a * self.V - self.m / self.hs * P; return torch.stack([1.5 * v[:, -1] - 0.5 * v[:, -2], 1.5 * v[:, 0] - 0.5 * v[:, 1]], 1)

    def go(self, end=42.864, noise=True, memory=5):
        N = int(round(end / self.dt)); N1 = N - self.steps; off = end - N * self.dt; ts = lambda i: off + i * self.dt; B = len(self.rows)
        with torch.no_grad():
            X = (self.hs.clone(), torch.zeros(B, self.n + 1, dtype=D), torch.zeros(B, self.n, dtype=D)); keep = [X]; um, lo, v = torch.zeros(B, dtype=D), torch.full((B,), 9.0, dtype=D), []; first = max(0, N - memory * self.steps)
            for i in range(N):
                if i >= N1: v.append(self.ends(X, ts(i)))
                X = self.advance(ts(i), X); keep.append(X if noise and i + 1 >= first else None); hF = 0.5 * (X[0][:, 1:] + X[0][:, :-1]); y = (X[1][:, 1:-1] / VF) ** 2; um = torch.maximum(um, (X[1][:, 1:-1] / torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * hF * hF)))).abs().amax(1)); lo = torch.minimum(lo, X[0].amin(1))
            if noise and first == 0: keep[0] = (self.hs.clone(), torch.zeros(B, self.n + 1, dtype=D), torch.zeros(B, self.n, dtype=D))
        t = np.array([ts(i) for i in range(N1, N)]); W = 2j / self.steps * np.exp(-1j * W0 * t); Zv = np.tensordot(W, torch.stack(v).numpy(), 1)
        if self.strip:
            y, c = Zv, (np.full(B, 0.5 + 0j), np.full(B, -0.5 + 0j))
        else:
            a = (W @ np.array([envelope(x) * math.sin(W0 * x) for x in t])) * self.clock.numpy() * self.Aw; r = self.mw / self.hw; den = self.mw * self.Kw + r * self.nus; y = (Zv - r * self.nus * a) / den; c = (0.5 / den[:, 0], -0.5 / den[:, 1])
        res = dict(y=0.5 * (y[:, 0] - y[:, 1]), umax=um.numpy(), low=lo.numpy())
        if not noise:
            return res
        two = lambda x: torch.cat([x, x]) if x.shape[0] == B else x
        for k, x in list(vars(self).items()):
            if isinstance(x, torch.Tensor) and x.dim() == 2 and x.shape[0] == B: setattr(self, k, two(x))
        lam = tuple(torch.zeros(2 * B, x.shape[1], dtype=D) for x in keep[-1]); C = np.zeros((B, 2, 2)); share = np.zeros((memory + 1, B)); torch.set_grad_enabled(True)
        for i in range(N - 1, first - 1, -1):
            Xi = tuple(two(x).requires_grad_(True) for x in keep[i]); z = tuple(torch.zeros(2 * B, k, dtype=D, requires_grad=True) for k in (self.lanes[0], self.lanes[1], self.lanes[1])); Y = self.advance(ts(i), Xi, z); keep[i + 1] = None; f = sum((l * y).sum() for l, y in zip(lam, Y))
            if i >= N1:
                q = np.stack([W[i - N1] * c[0], W[i - N1] * c[1]], 1); f = f + (T(np.concatenate([q.real, q.imag])) * self.ends(Xi, ts(i))).sum()
            g = torch.autograd.grad(f, Xi + z, allow_unused=True); lam = tuple(x if x is not None else torch.zeros_like(k) for x, k in zip(g[:3], Xi))
            for k in range(3):
                a_, b_ = g[3 + k][:B], g[3 + k][B:]; aa, bb, ab = (a_ * a_).sum(1).numpy(), (b_ * b_).sum(1).numpy(), (a_ * b_).sum(1).numpy(); C[:, 0, 0] += aa; C[:, 1, 1] += bb; C[:, 0, 1] += ab; C[:, 1, 0] += ab; share[(N - 1 - i) // self.steps] += 0.5 * (aa + bb)
        torch.set_grad_enabled(False); res.update(cov=C, share=share); return res


if __name__ == "__main__":
    kind, f = sys.argv[1], float(sys.argv[2]); coarse = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "nonoise" else 2.0; noise = "nonoise" not in sys.argv; tau = {0.85: 3.4359, 0.4: 1.6169}[f]; ck = {("A85", 0.85): 0.185, ("A85", 0.4): 0.255, ("A85S", 0.85): 0.26, ("A85S", 0.4): 0.375}[kind, f]; tic = time.time(); out = []
    jobs = [dict(lam=l, clock=c, tau=tau, W=w) for w in (1.0, 1.2088, 0.7912) for c in ((0.0, ck) if noise else (ck,)) for l in (0.0, 0.5, 1.0)]
    if kind == "A85S":
        jobs += [dict(lam=l, clock=c, tau=tau, W=1.0) for c in {0.85: (0.236, 0.267), 0.4: (0.338, 0.38)}[f] for l in (0.0, 1.0)]
    for a in range(0, len(jobs), 6):
        rows = jobs[a:a + 6]; c = Arm(rows, kind == "A85S", coarse); r = c.go(noise=noise)
        for i, q in enumerate(rows):
            e = dict(q, y=[r["y"][i].real, r["y"][i].imag], umax=float(r["umax"][i]), density_min=float(r["low"][i]))
            if noise:
                C = r["cov"][i] / (0.686 * q["W"]); e.update(cov_scale_1=C.tolist(), per_quadrature_scale_1=float(math.sqrt(0.5 * np.trace(C))), share_by_period=[float(v / r["share"][:, i].sum()) for v in r["share"][:, i]])
            out.append(e); print("%s %.2f ps W %.4f clock %.3f lambda %.1f: y %.5f %+.5fi  |y| %.4f %.2f deg; speed %.4f density %.4f%s" % (kind, f, q["W"], q["clock"], q["lam"], r["y"][i].real, r["y"][i].imag, abs(r["y"][i]), math.degrees(np.angle(r["y"][i])), e["umax"], e["density_min"], "; noise per quadrature at scale 1: %.6f" % e["per_quadrature_scale_1"] if noise else ""), flush=True)
        print("   %d cells, %d steps per period, %.0f s" % (c.n, c.steps, time.time() - tic), flush=True)
    fn = os.path.join(HERE, "own3_%s_%.2f_%g%s.json" % (kind, f, coarse, "" if noise else "_nonoise")); json.dump(dict(kind=kind, friction_ps=f, cells=c.n, steps_per_period=c.steps, read_end=42.864, rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w", encoding="utf-8"), indent=1); print(fn)
