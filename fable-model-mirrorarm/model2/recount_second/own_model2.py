# -*- coding: utf-8 -*-
"""Steps 4 and 5: a program of the recount's own, written from PLAN2.md 1.1 to 1.5 (nothing of the driver's module is used).

What it does for one cell with a held bit, from rest (or from its steady drift) through one slot:
  1  the noise-free run (staggered grid: density h, stress P in the cells, second variable w (law M: flow q, law G: momentum p) on the faces; Runge-Kutta, fourth order) and the read y of plan 1.5;
  2  the linear noise of that read: going back in time step by step, the derivative of y with respect to every random number of every step (adjoint, by torch's automatic derivative of one step).
     Sum of squares = variance of the read with the plan's noise 1.4, as long as the noise is small.  With the clock at 0 this is the thermal noise at rest; with the clock on it is the noise in the driven cell.
Result per bit: y, largest speed, lowest density, and the 2 x 2 covariance of (Re y, Im y) for a cell 1 um wide (divide by W in um).

FASTER FORM (own_model2.py), the model itself is that of own_model.py.  Option soft=s (quarter cells): the stress at the source end goes over from "kept at 0" (inflow) to "free" (outflow) within a speed of about s; 0 = at once, which the derivative does not see.  usage: own_model2.py <job> [cells per 1.489 nm grid divided by this, default 2]      jobs: see JOBS          -> own2_<job>.json"""
import json, math, os, sys, time
import numpy as np
import torch

torch.set_num_threads(2); HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
LU, VF, NU0, TEE, F0, KS1 = 576.62, 0.42896, 0.01544, 0.3356, 0.247350, 0.361032; VF2 = VF * VF; W0 = 2 * math.pi * F0; T0 = 1 / F0; SLOT = 58.581193853837874; EW = 10.0 / (2 * math.atanh(0.8)) / LU; G10 = 9.343570619760712
kF = math.sqrt(math.pi * 1e16); mstar = 1.054571817e-34 * kF / 1e6; SU = LU * 1e-9 / (F0 * 1e-12); THETA = 1.380649e-23 * 353.0 / (1e16 * LU * 1e-9 * 1e-6 * mstar * SU ** 2)      # k_B T in the model's units for W = 1 um
D = torch.float64; T = lambda a: torch.as_tensor(np.asarray(a, float), dtype=D)
s_ = lambda g: (1 + g) / np.sqrt(1 + 2 * g); Kf = lambda h, d: (s_(G10 * d / 10 * np.sqrt(h)) / s_(G10)) ** 2 / h; step_ = lambda x, a: 0.5 * (1 + np.tanh((x - a / LU) / EW))


def envelope(t):
    """the clock's window in the slot: 0.8 of the slot, raised-cosine edges of 4"""
    e = 0.8 * SLOT; return 0.0 if t <= 0 or t >= e else 0.5 * (1 - math.cos(math.pi * min(t, e - t, 4.0) / 4.0))


class Cell:
    """rows = [dict(levels, clock, tau, kappa, gc, lc, J)] of one law and one kind of cell"""

    def __init__(self, kind, lengths, law, rows, coarse=2, sigma=15.0, steps=None):
        a, g, b = lengths; self.kind, self.law, self.rows = kind, law, rows; self.soft = 0.0; L = a + g + b; full = 2 * L if kind == "mirror" else L; self.n = n = 2 * int(round(L / 1.48917 / coarse)) if kind == "mirror" else int(round(L / 1.48917 / coarse)); left = -L if kind == "mirror" else 0.0
        self.dx = dx = full / n / LU; x, xf = left / LU + (np.arange(n) + 0.5) * dx, left / LU + np.arange(n + 1) * dx; self.x = x; B = len(rows)
        if kind == "mirror":
            win = {"Si": lambda x: step_(x, -a) - step_(x, a), "SoL": lambda x: 1 - step_(x, -a - g), "SoR": lambda x: step_(x, a + g)}; gap = lambda x: step_(x, -a - g) - step_(x, -a) + step_(x, a) - step_(x, a + g)
        else:
            win = {"Ss": lambda x: 1 - step_(x, a), "Sd": lambda x: step_(x, a + g)}; gap = lambda x: step_(x, a) - step_(x, a + g)
        col = lambda k: np.array([r.get(k, 0.0) for r in rows], float)[:, None]; f = {}
        for name, X in (("c", x), ("f", xf)):                               # in the cells and on the faces
            hs = 1 + sum(np.array([r["levels"].get(k, 0.0) for r in rows])[:, None] * w(X)[None] for k, w in win.items()) + np.zeros((B, len(X))); m = np.sqrt(hs); K = Kf(hs, 2.5) + (Kf(hs, 10 / 3) - Kf(hs, 2.5)) * gap(X)
            if kind == "mirror":                                            # clock -c on the left, +c on the right half of the top gate, form V: K_S(1) r_T(x)
                V = (2 * step_(X, 0.0) - 1)[None] * KS1 * (1 + (4 / 3 - 1) * gap(X)) + np.zeros((B, 1))
            else:                                                           # top gate over everything, form P: m K
                V = m * K
            f[name] = (hs, m, K, V)
        lc = col("lc"); p = np.where(lc > 0, 0.5 * (np.tanh((x + lc / LU / 2) / EW) - np.tanh((x - lc / LU / 2) / EW)) / np.maximum(lc / LU, 1e-9), 0.0); G = col("gc") * p; hs, m, K, V = f["c"]; hf, mf, Kf_, Vf = f["f"]; gam = 1 / col("tau") + col("kappa") * G * VF2 / (2 * m); av = lambda y: np.concatenate([y[:, :1], 0.5 * (y[:, 1:] + y[:, :-1]), y[:, -1:]], 1)
        self.hs, self.m, self.K, self.V, self.G, self.gam = map(T, (hs, m, K, V, G, gam)); self.hf, self.mf, self.gamf = map(T, (hf, mf, av(gam))); self.mK = self.m * self.K; self.Es = self.mK - VF2 / (2 * self.m); self.J = T(col("J")); self.clock = T(col("clock")); us = self.J / self.hf; bs = us / VF; self.ps = torch.sqrt(self.hf) * us * (1 - bs * bs) ** -0.25
        self.steps = steps or int(math.ceil(T0 / (1.05 * dx / 0.95) / 40) * 40); self.dt = T0 / self.steps
        # random numbers: three fields (force on the faces, stress in the cells, current of the contact in the cells), smoothed along x, raw numbers up to 4 sigma beyond the ends
        if sigma:
            q = sigma / LU / dx; k = np.arange(-math.ceil(4 * q), math.ceil(4 * q) + 1); w = np.exp(-0.5 * (k / q) ** 2); w /= w.sum()
        else:
            w = np.ones(1)
        self.ker = T(w)[None, None]; self.lanes = (n + 1 + len(w) - 1, n + len(w) - 1); c = 2 * THETA / (dx * self.dt); self.cF, self.cP, self.cC = T(c * av(gam)), c * NU0, T(c * G); self.cut = T((x * LU >= 15.0).astype(float)) if kind == "quarter" else torch.ones(n, dtype=D)
        wall = lambda y, i: y[:, i]; self.hw, self.mw, self.Kw = (np.stack([f["f"][j][:, -1], f["f"][j][:, 0]], 1) for j in range(3)); s = 1j * W0; self.nus = NU0 * s / (1 + s * TEE); self.Aw = np.stack([Vf[:, -1], Vf[:, 0]], 1) / (self.mw * self.Kw)      # swing of h_ref at the two walls per unit of the clock's sine

    def smooth(self, z):
        return torch.nn.functional.conv1d(z[:, None], self.ker)[:, 0]

    def rhs(self, t, h, w, P, z=None):
        """time derivatives; z = (z1, z2, z3): random numbers of this step"""
        n, dx = self.n, self.dx; a = self.clock * envelope(t) * math.sin(W0 * t); V = a * self.V; hi = 0.5 * (h[:, 1:] + h[:, :-1]); quarter = self.kind == "quarter"
        if quarter:
            H0 = self.hf[:, :1] + a; hF = torch.cat([H0, hi, 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]], 1)
        else:
            hF = torch.cat([1.5 * h[:, :1] - 0.5 * h[:, 1:2], hi, 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]], 1)
        if self.law == "M":
            u = w / hF; q = w; phi = self.mK * (h - self.hs) - V
        else:
            if quarter: b_ = self.J / hF[:, -1:] / VF; w = torch.cat([w[:, :-1], VF * b_ * torch.sqrt(hF[:, -1:]) * (1 - b_ * b_) ** -0.25], 1)          # drain: the current J is kept, not the momentum (corrected 24 Dec 2026, 10:00; matters only with a drift)
            y = (w / VF) ** 2; R = torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * hF * hF))); u = w / R; q = hF * u; pc = 0.5 * (w[:, 1:] + w[:, :-1]); y = (pc / VF) ** 2; phi = VF2 * (torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * h * h))) - self.m) + self.Es * (h - self.hs) - V
        S = -self.G * phi; Sf = 0.5 * (S[:, 1:] + S[:, :-1]); dh = -(q[:, 1:] - q[:, :-1]) / dx + S; dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE; i = slice(1, -1); wi, hi_, ui = w[:, i], hF[:, i], u[:, i]
        if self.law == "M":
            qc = 0.5 * (q[:, 1:] + q[:, :-1]); M = qc * qc / h - P; dw = -(M[:, 1:] - M[:, :-1]) / dx - hi_ / self.mf[:, i] * (phi[:, 1:] - phi[:, :-1]) / dx - self.gamf[:, i] * (wi - hi_ * self.J / self.hf[:, i]) + ui * Sf.clamp(max=0)
        else:
            dw = -(phi[:, 1:] - phi[:, :-1]) / dx + self.mf[:, i] / hi_ * (P[:, 1:] - P[:, :-1]) / dx - self.gamf[:, i] * (wi - self.ps[:, i]) - Sf.clamp(min=0) * wi / hi_
        if z is not None:
            z1, z2, z3 = z; amp = torch.sqrt(self.cF * (hF / self.mf if self.law == "M" else self.mf / hF)); F = amp * self.smooth(z1); dw = dw + F[:, i]; dP = dP + torch.sqrt(self.cP * h / self.m) * self.cut * self.smooth(z2) / TEE; dh = dh + torch.sqrt(self.cC) * self.smooth(z3)
        if quarter:                                                         # source end: density kept, no stress while fluid flows in; half a cell of momentum at x = 0
            w0, u0 = w[:, 0], u[:, 0]; Po = 1.5 * P[:, 0] - 0.5 * P[:, 1]; Pw = Po * torch.sigmoid(-u0 / self.soft) if self.soft else torch.where(u0 > 0, torch.zeros_like(u0), Po); H = hF[:, 0]; g0 = self.gamf[:, 0]
            if self.law == "M":
                d0 = -(M[:, 0] - (w0 * w0 / H - Pw)) / (dx / 2) - H / self.mf[:, 0] * phi[:, 0] / (dx / 2) - g0 * (w0 - H * self.J[:, 0] / self.hf[:, 0])      # phi = 0 at x = 0: the kept density follows the gate
            else:
                y = (w0 / VF) ** 2; Bw = VF2 * (torch.sqrt(0.5 * (y + torch.sqrt(y * y + 4 * H * H))) - self.mf[:, 0]) + (self.mf[:, 0] * T(self.Kw[:, 1]) - VF2 / (2 * self.mf[:, 0])) * (H - self.hf[:, 0]) - a[:, 0] * self.mf[:, 0] * T(self.Kw[:, 1]); d0 = -(phi[:, 0] - Bw) / (dx / 2) + self.mf[:, 0] / H * (P[:, 0] - Pw) / (dx / 2) - g0 * (w0 - self.ps[:, 0])
            if z is not None:
                d0 = d0 + F[:, 0]
            return dh, torch.cat([d0[:, None], dw, torch.zeros_like(dw[:, :1])], 1), dP
        zero = torch.zeros_like(dw[:, :1]); return dh, torch.cat([zero, dw, zero], 1), dP

    def advance(self, t, X, z=None):
        d = self.dt; add = lambda X, k, c: tuple(x + c * y for x, y in zip(X, k)); k1 = self.rhs(t, *X, z); k2 = self.rhs(t + d / 2, *add(X, k1, d / 2), z); k3 = self.rhs(t + d / 2, *add(X, k2, d / 2), z); k4 = self.rhs(t + d, *add(X, k3, d), z); return tuple(x + d / 6 * (a + 2 * b + 2 * c + e) for x, a, b, c, e in zip(X, k1, k2, k3, k4))

    def start(self):
        B, n = len(self.rows), self.n; X = (self.hs.clone(), torch.zeros(B, n + 1, dtype=D), torch.zeros(B, n, dtype=D))
        if float(self.J.abs().max()) == 0:
            return X
        c, self.clock = self.clock, 0 * self.clock; X = (X[0], (self.J * torch.ones(1, n + 1, dtype=D)) if self.law == "M" else self.ps.clone(), X[2])       # the steady drift: the cell's own motion until it stands still
        for i in range(int(160 / self.dt)):
            Y = self.advance(0.0, X)
            if i % 2000 == 0: ch = max(float((a - b).abs().max()) for a, b in zip(X, Y)) / self.dt
            X = Y
        self.rest_rate = ch; self.clock = c; return X

    def volt(self, X, t):
        """V = m K (h - h_ref) - (m/h_s) P at the two walls (right, left), straight line through the last two cells"""
        h, _, P = X; a = self.clock * envelope(t) * math.sin(W0 * t); v = self.mK * (h - self.hs) - a * self.V - self.m / self.hs * P; return torch.stack([1.5 * v[:, -1] - 0.5 * v[:, -2], 1.5 * v[:, 0] - 0.5 * v[:, 1]], 1)

    def go(self, end, noise=True):
        """noise-free run to the read end, then the way back.  Returns per row y, speed, density and the covariance"""
        N = int(round(end / self.dt)); N1 = N - self.steps; off = end - N * self.dt; ts = lambda i: off + i * self.dt                       # grid of times that ends at the read end
        with torch.no_grad():
            X = self.start(); keep = [X]; um, lo = torch.zeros(len(self.rows), dtype=D), torch.full((len(self.rows),), 9.0, dtype=D); v = []
            for i in range(N):
                if i >= N1: v.append(self.volt(X, ts(i)))
                X = self.advance(ts(i), X); keep.append(X); hF = 0.5 * (X[0][:, 1:] + X[0][:, :-1]); w = X[1][:, 1:-1]; u = w / hF if self.law == "M" else w / torch.sqrt(0.5 * ((w / VF) ** 2 + torch.sqrt((w / VF) ** 4 + 4 * hF * hF))); um = torch.maximum(um, u.abs().amax(1)); lo = torch.minimum(lo, X[0].amin(1))
        t = np.array([ts(i) for i in range(N1, N)]); W = 2j / self.steps * np.exp(-1j * W0 * t); v = torch.stack(v).numpy(); Zv = np.tensordot(W, v, 1); swing = np.array([envelope(x) * math.sin(W0 * x) for x in t]); a = (W @ swing) * self.clock.numpy() * self.Aw          # phasors: x = Im(Z exp(i w t))
        r = self.mw / self.hw; den = self.mw * self.Kw + r * self.nus; y = (Zv - r * self.nus * a) / den; out = 0.5 * (y[:, 0] - y[:, 1]) if self.kind == "mirror" else y[:, 0]; res = dict(y=out, umax=um.numpy(), low=lo.numpy())
        if not noise:
            return res
        c = (0.5 / den[:, 0], -0.5 / den[:, 1]) if self.kind == "mirror" else (1 / den[:, 0], 0 * den[:, 1]); B = len(self.rows); two = lambda x: torch.cat([x, x]) if x.shape[0] == B else x
        # faster form of own_model.py: the rows twice, the first copy for the real part of y, the second for the imaginary part (rows do not touch each other), so one way back gives both;
        # only the last `memory` carrier periods before the read end; share of every period in the variance is kept
        for k, x in list(vars(self).items()):
            if isinstance(x, torch.Tensor) and x.dim() == 2 and x.shape[0] == B: setattr(self, k, two(x))
        self.Kw = np.concatenate([self.Kw, self.Kw]); lam = tuple(torch.zeros(2 * B, x.shape[1], dtype=D) for x in keep[-1]); C = np.zeros((B, 2, 2)); part = np.zeros((B, 3)); first = max(0, N - int(round(self.memory * self.steps))); share = np.zeros((int(math.ceil((N - first) / self.steps)), B)); torch.set_grad_enabled(True)
        for i in range(N - 1, first - 1, -1):
            Xi = tuple(two(x).requires_grad_(True) for x in keep[i]); z = tuple(torch.zeros(2 * B, k, dtype=D, requires_grad=True) for k in (self.lanes[0], self.lanes[1], self.lanes[1])); Y = self.advance(ts(i), Xi, z); keep[i + 1] = None; f = sum((l * y).sum() for l, y in zip(lam, Y))
            if i >= N1:
                q = np.stack([W[i - N1] * c[0], W[i - N1] * c[1]], 1); f = f + (T(np.concatenate([q.real, q.imag])) * self.volt(Xi, ts(i))).sum()
            r_ = torch.autograd.grad(f, Xi + z, allow_unused=True); lam = tuple(x if x is not None else torch.zeros_like(k) for x, k in zip(r_[:3], Xi))
            for k in range(3):
                if r_[3 + k] is None: continue
                a_, b_ = r_[3 + k][:B], r_[3 + k][B:]; aa, bb, ab = (a_ * a_).sum(1).numpy(), (b_ * b_).sum(1).numpy(), (a_ * b_).sum(1).numpy(); C[:, 0, 0] += aa; C[:, 1, 1] += bb; C[:, 0, 1] += ab; C[:, 1, 0] += ab; part[:, k] += 0.5 * (aa + bb); share[(N - 1 - i) // self.steps] += 0.5 * (aa + bb)
        torch.set_grad_enabled(False); res.update(cov=C, parts=part, share=share); return res

J_ = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); PV = J_(BASE, "common", "plan2_values.json"); DF = J_(BASE, "design", "design_choice2.json"); ARM = dict({k: PV["arms"][k] for k in ("M220", "MC2")}, A85=next(a for a in DF["arms"] if a["name"] == "A85"))
S85, S40 = 3.4359, 1.6169
JOBS = {"M220-M-85": ("M220", "M", S85, 0.14, 42.864), "MC2-M-85": ("MC2", "M", S85, 0.13, 42.864), "MC2-M-85_015": ("MC2", "M", S85, 0.15, 38.864), "M220-G-85": ("M220", "G", S85, 0.14, 42.864), "MC2-G-85": ("MC2", "G", S85, 0.19, 42.864), "A85-G-85": ("A85", "G", S85, 0.185, 38.864), "A40-G-40": ("A85", "G", S40, 0.255, 38.864), "MC2-G-40": ("MC2", "G", S40, 0.27, 42.864),
        "P6N-M": ("N", "M", S85, 0.12, 42.864), "P6N-G": ("N", "G", S85, 0.12, 38.864), "P6D-M": ("D", "M", S85, 0.06, 46.864), "P6D-G": ("D", "G", S85, 0.06, 38.864)}


def rows_of(job, clocks, kappa=0.45):
    a, law, tau, _, _ = JOBS[job]
    if a in "ND":
        return "quarter", (136.056, 85.290, 136.056), law, [dict(levels={"Ss": l}, clock=c, tau=tau, J=0.05975 if a == "D" else 0.0) for c in clocks for l in (-0.20, 0.40)]
    A = ARM[a]; l = A["lengths_nm"]; return "mirror", (l["inner_S"], l["gap"], l["outer_S"]), law, [dict(levels=A["levels"]["bit%d" % b], clock=c, tau=tau, kappa=kappa, gc=A["contact"]["g_c"], lc=A["contact"]["l_c_nm"]) for c in clocks for b in (0, 1)]


if __name__ == "__main__":
    for job in sys.argv[1].split(","):
        name, *opt = job.split(":"); opt = dict(o.split("=") for o in opt); coarse = float(opt.get("coarse", 2)); sig = float(opt.get("sigma", 15)); kap = float(opt.get("kappa", 0.45)); base = JOBS[name]; clocks = [float(c) for c in opt["clocks"].split("/")] if "clocks" in opt else [0.0, base[3]]; end = float(opt.get("end", base[4])); tic = time.time()
        kind, lengths, law, rows = rows_of(name, clocks, kap); c = Cell(kind, lengths, law, rows, coarse, sig); c.soft = float(opt.get("soft", 0)); c.memory = float(opt.get("memory", 8 if name.startswith("P6D") else 5)); r = c.go(end, "nonoise" not in opt); out = dict(job=job, law=law, tau=base[2], kappa=kap, sigma=sig, cells=c.n, steps_per_period=c.steps, read_end=end, written=None, rows=[]); print("%s: %d cells, %d steps per period, read end %g, %.0f s" % (job, c.n, c.steps, end, time.time() - tic), flush=True)
        for i, q in enumerate(rows):
            e = dict(clock=q["clock"], bit=i % 2, y=[r["y"][i].real, r["y"][i].imag], umax=float(r["umax"][i]), density_min=float(r["low"][i]))
            if "cov" in r: e.update(cov=r["cov"][i].tolist(), per_quadrature=float(math.sqrt(0.5 * np.trace(r["cov"][i]))), parts_force_stress_contact=[float(v) for v in r["parts"][i]], share_by_period_before_the_read_end=[float(v / r["share"][:, i].sum()) for v in r["share"][:, i]])
            out["rows"].append(e); w = np.sqrt(np.linalg.eigvalsh(r["cov"][i])) if "cov" in r else (0, 0); print("   clock %.3f bit %d: |y| %.4f, %.1f deg; speed %.4f, density %.4f; noise at 1 um per quadrature %.6f (smallest and largest direction %.6f, %.6f)" % (q["clock"], i % 2, abs(r["y"][i]), math.degrees(np.angle(r["y"][i])), e["umax"], e["density_min"], e.get("per_quadrature", 0), *w), flush=True)
        out["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); f = "own2_" + job.replace(":", "_").replace("=", "").replace("/", "-") + ".json"; json.dump(out, open(os.path.join(HERE, f), "w", encoding="utf-8"), indent=1)
