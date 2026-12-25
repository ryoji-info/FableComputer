# -*- coding: utf-8 -*-
"""Checker's second program of round 2: finite differences on a staggered grid (density and stress at the cell centres, flow or momentum at the faces), central, second order, Runge-Kutta 4.
Taken over from my fd.py of round 1; law G written by me from PLAN2 1.1 in a form that keeps the energy of the ideal law exactly in space:
    B_i = v^2 sqrt(h_i) - m v^2 + E (h_i - h_s) - V + mean of the two faces' k,   k = v^2 sqrt(h_f) (G(X_f) - 1),  h_f = mean density of the two cells;   flow at a face = h_f u(h_f, p_f)
The weak odd wave can be carried as the imaginary part of the fields (complex step, 1e-30): the exact linearisation of the scheme.
filt: strength of a fourth-difference filter on h and v (0: none), per time step.
Ends: wall, or a wire (capacitance X, model units) behind R ohm um:  U_wire = B - (m/h) P - R q_out  (whole head and normal stress)."""
import json
import os
import sys
import time

import numpy as np

from model2 import *


class FD:
    def __init__(self, rows, N=120, cfl=0.9, envs=None, cplx=False, law=None, filt=0.0):
        B = self.B = len(rows)
        self.rows, self.N, self.filt = rows, N, filt
        self.law = law or rows[0].get("law", "G")
        L = np.array([sum(r["len"]) / LU for r in rows])
        self.L, dx = L, L / N
        self.dx = dx
        self.xc = ((np.arange(2 * N) + 0.5) - N)[:, None] * dx
        self.xf = (np.arange(1, 2 * N) - N)[:, None] * dx                       # inner faces
        cs = []
        for b, r in enumerate(rows):
            assert r.get("kw", 10) > 0
            cs.append(coefficients(dict(r, gates=sorted({d[0] for d in r.get("dr", [])})), self.xc[:, b], np.zeros(2 * N)))
        self.hs, self.m, self.K = [np.stack([c[i] for c in cs], 1) for i in range(3)]
        self.mK = self.m * self.K
        self.Es = self.mK - VF_ ** 2 / (2 * self.m)
        self.mf = 0.5 * (self.m[1:] + self.m[:-1])
        self.envs = envs or {"cw": lambda t: 1.0 if t >= 6 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 6)), "win": window}
        ch = {}
        for b, r in enumerate(rows):
            for e, k, a, ph, env in r.get("dr", []):
                if a:
                    for quad, c in (("s", math.cos(math.radians(ph))), ("c", math.sin(math.radians(ph)))):
                        if abs(c) > 1e-14:
                            ch.setdefault((k, quad, env), np.zeros_like(self.hs))[:, b] += a * c * cs[b][3][e]
        self.ch = [(k, q, env, v) for (k, q, env), v in ch.items()]
        self.it = np.array([1 / r.get("tau", TAU) for r in rows])
        self.nup = np.array([r.get("nu0", NU0) for r in rows]) / TEE
        gc = np.array([r.get("gc", 0.0) for r in rows])
        self.G = None
        self.itf = self.it
        if gc.any():
            lc = np.array([r.get("lc", 0.0) for r in rows]) / LU
            pr = step(self.xc + lc / 2) - step(self.xc - lc / 2)
            self.G = gc * pr / (dx * pr.sum(0))
            kap = np.array([r.get("kappa", 0.45) for r in rows])
            gam = kap * self.G * VF_ ** 2 / (2 * self.m)
            self.itf = self.it + 0.5 * (gam[1:] + gam[:-1])
        self.loads = any(r.get("load") for r in rows)
        if self.loads:
            self.X = np.array([r["load"]["X"] for r in rows])
            self.zl = np.array([r["load"]["R"] for r in rows]) / ZU
        self.cplx = cplx
        ty = complex if cplx else float
        cmax = 0.35 + np.sqrt((self.K * self.hs * 1.4).max(0) + self.nup)
        self.npp = 16 * int(math.ceil(T0 / (cfl * (dx / cmax).min() * 1.2) / 16))
        self.dt = T0 / self.npp
        self.n, self.t = 0, 0.0
        self.y = [self.hs.astype(ty), np.zeros((2 * N - 1, B), ty), np.zeros((2 * N, B), ty)]
        if self.loads:
            self.y.append(np.zeros((2, B), ty))                                 # potential of the wires, left and right
        self.dead = np.full(B, np.nan)

    def V(self, t):
        s = 0.0
        for k, q, env, v in self.ch:
            a = self.envs[env](t)
            if a:
                s = s + v * (a * (math.sin(k * W0 * t) if q == "s" else math.cos(k * W0 * t)))
        return s

    def f(self, y, t):
        h, v, P = y[:3]
        dx, B = self.dx, self.B
        Vt = self.V(t)
        z1 = np.zeros((1, B))
        hf = 0.5 * (h[1:] + h[:-1])
        wall = None
        if self.law == "M":
            u = v / hf
            q = v
            phi = self.mK * (h - self.hs) - Vt
        else:
            u, Bk, Gk, r = lawG(hf, v)
            q = hf * u
            k = Bk - VF_ ** 2 * r
            phi = VF_ ** 2 * (np.sqrt(h) - self.m) + self.Es * (h - self.hs) - Vt
        dU = None
        qw = [z1, z1]
        if self.loads:                                                          # flow into the wires (outwards), whole head kept:  B - (m/h) P - U = R q
            U = y[3]
            qw, dU = [], []
            for i, e in ((0, 0), (1, -1)):
                he, me = h[e], self.m[e]
                stat = phi[e] - me / he * P[e] - U[i]
                x = stat / self.zl
                for _ in range(4):
                    if self.law == "M":
                        kin, dk = 0.5 * me * (x / he) ** 2, me * x / he ** 2
                    else:
                        b2 = (x / he / VF_) ** 2
                        G4 = (1 - b2) ** -0.25
                        kin, dk = VF_ ** 2 * np.sqrt(he) * (G4 - 1), 0.5 * np.sqrt(he) * (x / he) * G4 ** 5 / he
                    x = x - (self.zl * x - stat - 0.5 * kin) / (self.zl - 0.5 * dk)
                qw.append(x[None])
                dU.append(x / self.X)
            dU = np.stack(dU)
        qq = np.concatenate([-qw[0], q, qw[1]])
        uu = np.concatenate([-qw[0] / h[:1], u, qw[1] / h[-1:]])
        if self.law == "M":
            qc = 0.5 * (qq[1:] + qq[:-1])
            T = qc * qc / h - P
            dv = -(T[1:] - T[:-1]) / dx - hf / self.mf * (phi[1:] - phi[:-1]) / dx - v * self.itf
        else:
            kw = [z1, z1]
            if self.loads:
                kw = [VF_ ** 2 * np.sqrt(h[e][None]) * ((1 - (uu[e][None] / VF_) ** 2) ** -0.25 - 1) for e in (0, -1)]
            kk = np.concatenate([kw[0], k, kw[1]])
            phi = phi + 0.5 * (kk[1:] + kk[:-1])
            dv = -(phi[1:] - phi[:-1]) / dx + self.mf / hf * (P[1:] - P[:-1]) / dx - v * self.itf
        dh = -(qq[1:] - qq[:-1]) / dx
        dP = self.nup * h * (uu[1:] - uu[:-1]) / dx - P / TEE
        if self.G is not None:
            S = -self.G * phi
            dh = dh + S
            Sf = 0.5 * (S[1:] + S[:-1])
            if self.law == "M":
                dv = dv + np.where(Sf.real < 0, Sf, 0) * u
            else:
                dv = dv - np.where(Sf.real > 0, Sf, 0) * v / hf
        return [dh, dv, dP] + ([dU] if dU is not None else [])

    @staticmethod
    def d4(a, sym):
        g = np.concatenate([sym * a[1::-1], a, sym * a[:-3:-1]])
        return g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:]

    def step1(self):
        y, t, dt, f = self.y, self.t, self.dt, self.f
        k1 = f(y, t)
        k2 = f([a + 0.5 * dt * b for a, b in zip(y, k1)], t + 0.5 * dt)
        k3 = f([a + 0.5 * dt * b for a, b in zip(y, k2)], t + 0.5 * dt)
        k4 = f([a + dt * b for a, b in zip(y, k3)], t + dt)
        y = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4)]
        if self.filt:
            z1 = np.zeros((1, self.B))
            y[0] = y[0] - self.filt * self.d4(y[0], 1)
            y[1] = y[1] - self.filt * self.d4(np.concatenate([z1, y[1], z1]), -1)[1:-1]
        self.y = y
        self.n += 1
        self.t = self.n * dt

    def speed(self):
        h, v = self.y[0].real, self.y[1].real
        hf = 0.5 * (h[1:] + h[:-1])
        return np.abs(lawG(hf, v)[0] if self.law == "G" else v / hf)

    def check(self):
        h = self.y[0].real
        bad = ~np.isfinite(self.y[1].real).all(0) | ~(h.min(0) > 0.01)
        new = bad & np.isnan(self.dead)
        self.dead[new] = self.t
        for b in np.where(bad)[0]:
            for i, a in enumerate(self.y):
                a[:, b] = self.hs[:, b] if i == 0 else 0.0
            for c in self.ch:
                c[3][:, b] = 0.0

    def wall_y(self):
        """density at the two walls minus what the gates ask for (left, right), from the potential, extrapolated with zero slope"""
        Vt = self.V(self.t)
        g = (self.y[0].real - self.hs) - (Vt / self.mK if isinstance(Vt, np.ndarray) else 0.0)
        return (9 * g[0] - g[1]) / 8, (9 * g[-1] - g[-2]) / 8


def ar2(x):
    """x [periods, quantities]: two largest multipliers of  x(n+2) = c1 x(n+1) + c0 x(n)  (least squares, rows scaled to equal size)"""
    A, b = [], []
    for n in range(len(x) - 2):
        s = np.abs(x[n:n + 3]).max()
        for j in range(x.shape[1]):
            A.append([x[n + 1, j] / s, x[n, j] / s]), b.append(x[n + 2, j] / s)
    c = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
    z = np.roots([1, -c[0], -c[1]])
    k = np.argsort(-np.abs(z))
    return z[k]


def fd_rates(rows, N=120, nper=40, last=14, filt=0.0, every=4, cfl=0.9, log=False):
    """growth of the odd wave per period (= per ps) from the last periods: the largest multiplier of a two-term recursion, and the plain mean; largest speed, lowest density"""
    c = FD(rows, N=N, cplx=True, filt=filt, cfl=cfl)
    xi = c.xc / c.L
    c.y[0] = c.y[0] + 1e-30j * np.sin(0.5 * np.pi * xi) / c.K
    c.y[1] = c.y[1] + 1e-30j * 0.3 * np.cos(0.5 * np.pi * c.xf / c.L)
    w1, w2 = np.sin(0.5 * np.pi * xi), np.cos(0.5 * np.pi * c.xf / c.L)          # smooth parts of the odd wave
    w3, w4 = np.sin(1.5 * np.pi * xi), np.cos(1.5 * np.pi * c.xf / c.L)
    seq, um, hm, urun = [], np.zeros(c.B), np.full(c.B, 9.0), np.zeros(c.B)
    scale = np.zeros(c.B)
    tic = time.time()
    for per in range(nper):
        if per == nper - 3:
            um[:], hm[:] = 0, 9
        for i in range(c.npp):
            c.step1()
            if i % every == 0:
                u = c.speed().max(0)
                um, urun = np.maximum(um, u), np.maximum(urun, u)
                hm = np.minimum(hm, c.y[0].real.min(0))
                c.check()
        h, v = c.y[0].imag, c.y[1].imag
        a = np.stack([(w1 * h).sum(0), (w2 * v).sum(0), (w3 * h).sum(0), (w4 * v).sum(0)])
        n1 = np.sqrt((a[:2] ** 2).sum(0))
        seq.append((a / np.maximum(n1, 1e-300), scale + np.log(np.maximum(n1, 1e-300))))
        # scale back
        fac = 1e-30 / np.maximum(n1, 1e-300) * c.N
        scale = scale - np.log(fac)
        for j in range(len(c.y)):
            c.y[j] = c.y[j].real + 1j * c.y[j].imag * fac
    out = []
    lg = np.array([s[1] for s in seq])
    for b in range(c.B):
        if not np.isnan(c.dead[b]):
            out.append(dict(rate=float("nan"), dead=True, speed=float(urun[b]), hmin=float(hm[b])))
            continue
        x = np.array([seq[n][0][:, b] * math.exp(lg[n, b] - lg[-last, b]) for n in range(nper - last, nper)])
        z = ar2(x[:, :2])
        out.append(dict(rate=float(np.log(abs(z[0]))), turn=float(np.degrees(np.angle(z[0]))), mean=float((lg[-1, b] - lg[-last, b]) / (last - 1)), second=float(np.log(max(abs(z[1]), 1e-9))), speed=float(um[b]), speed_run=float(urun[b]), hmin=float(hm[b]), dead=False))
    return out, dict(npp=c.npp, seconds=time.time() - tic, N=N, filt=filt)


def fd_slot(cells, N=120, v=0.002, tend=38.864, filt=0.0, every=2, cfl=0.9, log=True):
    """as tdg2.slot_gain: one slot from rest, output per input (closed cell: density at the walls; load: wires' potential x (1 - tS)/K_S(1))"""
    rows = [dict(r, dr=list(r.get("dr", [])) + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]) for _, r in cells for ph in (0.0, 90.0)]
    c = FD(rows, N=N, filt=filt, cfl=cfl)
    um, hm, ts, ys = np.zeros(c.B), np.full(c.B, 9.0), [], []
    tic = time.time()
    while c.t <= tend + c.dt:
        if c.t > tend - T0 - 3 * c.dt:
            l, r = c.wall_y()
            ts.append(c.t), ys.append([l, r] + ([c.y[3][0].copy(), c.y[3][1].copy()] if c.loads else []))
        if c.n % every == 0:
            um = np.maximum(um, c.speed().max(0))
            hm = np.minimum(hm, c.y[0].min(0))
        if c.n % 16 == 0:
            c.check()
        c.step1()
    from tdg2 import phasor, response
    ts, ys = np.array(ts), np.array(ys)
    Z = [phasor(ts, ys[:, i], tend) for i in range(ys.shape[1])]
    out = []
    for i, (name, r) in enumerate(cells):
        if c.loads:
            gS, gG, tS, tG = stack(r["stack"])
            odd = 0.5 * (Z[3] - Z[2]) * (1 - tS) / stiff(1.0, gS)
        else:
            odd = 0.5 * (Z[1] - Z[0])
        g = response(odd[2 * i], odd[2 * i + 1], v)
        out.append(dict(name=name, gain=[float(x) for x in g], speed=float(um[2 * i:2 * i + 2].max()), hmin=float(hm[2 * i:2 * i + 2].min()), dead=bool((~np.isnan(c.dead[2 * i:2 * i + 2])).any()), N=N, filt=filt, npp=c.npp))
        if log:
            print("   %-46s gain %.3f / %.3f   largest speed %.4f, lowest density %.3f %s" % (name, *g, out[-1]["speed"], out[-1]["hmin"], "DEAD" if out[-1]["dead"] else ""), flush=True)
    return out


if __name__ == "__main__":
    # tests against numbers that do not come from lane D:  free waves (exact), law M run B (my round 1)
    from tdg2 import A_B, BEST, LOADED, RUN_B, driven
    N, filt = int(sys.argv[1]), float(sys.argv[2])
    cells = [("5/5/5 main, law M", dict(stack=(5, 5, 5), len=MAIN, law="M")), ("2/2/2 Part V", dict(stack=(2, 2, 2), len=PART5)), ("run B", RUN_B), ("lane D best", BEST), ("lane D loaded", LOADED)]
    print(time.strftime("%Y-%m-%d %H:%M:%S"), "N %d per half, filter %g" % (N, filt))
    for law in ("M", "G"):
        o, q = fd_rates([dict(c, law=law, dr=[]) for _, c in cells], N=N, nper=10, last=8, filt=filt)
        for (n, _), v in zip(cells, o):
            print("   law %s %-20s free odd wave %.5f per ps, turn %.3f" % (law, n, v["rate"], v["turn"]), flush=True)
    o, q = fd_rates([driven(RUN_B, (("So", 2, A_B, 0.0),), s, law="M") for s in (0.9, 1.0)], N=N, nper=30, last=10, filt=filt)
    for s, v in zip((0.9, 1.0), o):
        print("   law M run B x %.1f rate %.4f (mean %.4f, turn %.1f), speed %.4f, density %.3f   (round 1, elements, 10 nm: -0.12 at 0.9, -0.072 (0.325) at 1.0)" % (s, v["rate"], v["mean"], v["turn"], v["speed"], v["hmin"]), flush=True)
    fd_slot([("law M run B x %.1f" % s, driven(RUN_B, (("So", 2, A_B, 0.0),), s, "win", law="M")) for s in (0.0, 0.9, 1.0)], N=N, v=0.01, filt=filt)
    print("   (round 1: 1.37;  4.66 / 0.64 (0.308);  5.30 / 0.58 (0.358))   steps per period %d, %.0f s" % (q["npp"], q["seconds"]))
