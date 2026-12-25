# -*- coding: utf-8 -*-
"""P3/P4: does a metal contact 'keep the density' when a current flows, and can a drift through it amplify a wave?  Nonlinear kinetic run (zero temperature, 23 December 2026).
Sheet from x = 0 (source end) to x = L (drain end), S gates over all of it, rest density 1, friction 0.85 ps, collisions 0.083 ps.
drain end: the current is held at J (what the plan's models assume); a wave is reflected there without loss.
source end, one of
   ideal : the density at x = 0 is held at 1, electrons enter with the drift of the sheet (Part V's and VI's ideal end)
   metal : electrons that arrive go into the metal (share t); the metal sends electrons of a lead at rest with a fixed voltage (share t); the rest is reflected.  t = 1: perfect contact
Equation and numerics as in kin_nl2.py.  Units nm, ps, density 1 = rest density, speeds in v_F, energies in E_F.
job dc   : voltage that the lead must add so that the sheet's density, read off in the sheet and extrapolated to x = 0, stays 1, against the drift; compared with the arithmetic E_F (0.785 b - 0.058 b^2)
(The ideal end fails at a drift of 0.45: its mirror rule then asks for a negative number of electrons.  Drifts up to 0.30 are used.)
job wave : a small wave is added to the steady state; the difference of two runs (with and without it) gives the decay rate of the quarter wave (density node at the source)
job hydro: test of the drift's effect against the formulas of a Dirac fluid and of a fluid of constant mass ; job fine: finer grid, other collision and friction times
usage: python p3_contact.py dc | wave | test | hydro | fine | high"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from kin_nl import face

V, GS = ka.VF, ka.G_S
OHM = 1e6 * (ka.HBAR * 1e6 * math.sqrt(math.pi * 1e16)) / (ka.E * ka.E * 1e16 * 1e6)      # E_F/e over (e n v_F), in ohm um


def we_(n, b, c):
    d = 1 - b[:, None] * c
    return n[:, None] / 2 * (1 - b[:, None] ** 2) ** 1.5 / d ** 2


class Cell:
    def __init__(self, rows, L=315.0, dx=4.0, M=24, tau=ka.TAU, tee=ka.TEE):
        N = int(round(L / dx))
        self.dx, self.N, self.M = L / N, N, M
        self.x = (np.arange(N) + 0.5) * self.dx
        th = (np.arange(M) + 0.5) * math.pi / M
        self.c, self.dth = np.cos(th), math.pi / M
        self.sf = np.sin(np.arange(1, M) * math.pi / M)
        self.J = np.array([q["J"] for q in rows], float)
        self.ideal = np.array([q["end"] == "ideal" for q in rows])
        self.tr = np.array([q.get("t", 1.0) for q in rows], float)
        self.dmu = np.array([q.get("dmu", 0.0) for q in rows], float)
        self.gee, self.gam = 1 / tee, 1 / tau
        B = len(rows)
        self.w = np.repeat(we_(np.ones(B), self.J, self.c)[:, None, :], N, axis=1)
        self.b = np.repeat(self.J[:, None], N, axis=1)
        self.dt = 0.45 * self.dx / V
        self.t = 0.0

    def rhs(self, w):
        n = 2 * w.mean(axis=2)
        B, N, M = w.shape
        h = M // 2
        u = GS / 2 * (n - 1)
        id_ = self.ideal
        ug = np.where(id_, -u[:, 0], 2 * u[:, 0] - u[:, 1])
        ue = np.concatenate([ug[:, None], u, u[:, -1:]], axis=1)
        f = -V * (ue[:, 2:] - ue[:, :-2]) / (2 * self.dx)
        E = np.empty((B, N + 4, M))
        E[:, 2:-2] = w
        m0, m1 = w[:, 0, ::-1], w[:, 1, ::-1]
        # source end
        b0 = 2 * (w[:, 0] * self.c).mean(axis=1)
        eq = we_(np.ones(B), np.clip(b0, -0.95, 0.95), self.c)
        S = eq + eq[:, ::-1]
        uw = 1.5 * u[:, 0] - 0.5 * u[:, 1]
        wl = np.maximum(1 + self.dmu - uw, 0)[:, None] ** 2 / 2
        t = self.tr[:, None]
        for k, m, near in ((1, m0, w[:, 0]), (0, m1, w[:, 0])):
            g = t * wl + (1 - t) * m
            g = np.where(self.c[None] > 0, g, near)
            E[:, k] = np.where(id_[:, None], np.maximum(S - m, 1e-6), g)       # never a negative number of electrons (matters only above a drift of 0.40)
        # drain end: mirror plus the odd part of a drifting state with the held current
        nL = n[:, -1]
        eq = we_(nL, np.clip(self.J / nL, -0.95, 0.95), self.c)
        O = eq - eq[:, ::-1]
        E[:, -2], E[:, -1] = w[:, -1, ::-1] + O, w[:, -2, ::-1] + O
        Fl = np.empty((B, N + 1, M))
        Fl[:, :, :h] = face(E[:, 0:-3, :h], E[:, 1:-2, :h], E[:, 2:-1, :h])
        Fl[:, :, h:] = face(E[:, 3:, h:], E[:, 2:-1, h:], E[:, 1:-2, h:])
        Fl *= V * self.c
        out = -(Fl[:, 1:] - Fl[:, :-1]) / self.dx
        T = np.empty((B, N, M + 2))
        T[:, :, 1:-1] = w
        T[:, :, 0], T[:, :, -1] = w[:, :, 0], w[:, :, -1]
        up = f[:, :, None] < 0
        vl = face(T[:, :, 0:-3], T[:, :, 1:-2], T[:, :, 2:-1])
        vr = face(T[:, :, 3:], T[:, :, 2:-1], T[:, :, 1:-2])
        PF = np.sqrt(2 * np.maximum(np.where(up, vl, vr), 1e-9))
        G = np.zeros((B, N, M + 1))
        G[:, :, 1:-1] = -f[:, :, None] * self.sf * PF
        out -= (G[:, :, 1:] - G[:, :, :-1]) / self.dth
        cP = self.c * np.sqrt(2 * w)
        s1 = (cP * w).mean(axis=2)
        b = self.b
        for _ in range(2):
            d = 1 - b[:, :, None] * self.c
            we = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5 / d ** 2
            r = s1 - (cP * we).mean(axis=2)
            dr = (cP * we * (2 * self.c / d - 3 * b[:, :, None] / (1 - b[:, :, None] ** 2))).mean(axis=2)
            b = np.clip(b + r / dr, -0.95, 0.95)
        self.b = b
        d = 1 - b[:, :, None] * self.c
        we = n[:, :, None] / 2 * (1 - b[:, :, None] ** 2) ** 1.5 / d ** 2
        out += self.gee * (we - w) + self.gam * (n[:, :, None] / 2 - w)
        return out, n

    def step(self):
        w, dt = self.w, self.dt
        k, n = self.rhs(w)
        w1 = w + dt * k
        k, _ = self.rhs(w1)
        w2 = 0.75 * w + 0.25 * (w1 + dt * k)
        k, _ = self.rhs(w2)
        self.w = np.maximum(w / 3 + 2 / 3 * (w2 + dt * k), 1e-9)
        self.t += dt
        return n

    def go(self, T, rec=None):
        for _ in range(int(round(T / self.dt))):
            t = self.t
            n = self.step()
            if rec is not None:
                rec.append((t, n[:, -1].copy()))
        if not np.all(np.isfinite(self.w)):
            raise RuntimeError("run failed")


def poles(t, y, p=6):
    """damped waves in y(t) (matrix pencil): list of (frequency THz, rate 1/ps, size at the start)"""
    h = t[1] - t[0]
    n = len(y)
    m = n // 2
    Y = np.array([y[i:i + m + 1] for i in range(n - m)])
    U, s, Vh = np.linalg.svd(Y, full_matrices=False)
    k = min(p, int((s > 1e-7 * s[0]).sum()))
    Vk = Vh[:k].T
    z = np.linalg.eigvals(np.linalg.pinv(Vk[:-1]) @ Vk[1:])
    A = np.vander(z, n, increasing=True).T
    a = np.linalg.lstsq(A, y.astype(complex), rcond=None)[0]
    g = np.log(z) / h
    return sorted([(abs(q.imag) / 2 / math.pi, q.real, 2 * abs(v)) for q, v in zip(g, a) if q.imag > 1e-6], key=lambda r: -r[2])


def wave(rows, T0=9.0, T1=3.6, eps=2e-3, **kw):
    a = Cell([dict(q) for q in rows for _ in (0, 1)], **kw)
    a.go(T0)
    n0 = 2 * a.w.mean(axis=2)
    a.w[1::2] *= (1 + eps * np.sin(math.pi * a.x / 2 / a.x[-1]))[None, :, None]
    rec = []
    a.go(T1, rec)
    t = np.array([r[0] for r in rec]) - rec[0][0]
    y = np.array([r[1] for r in rec])
    d = y[:, 1::2] - y[:, 0::2]
    tt = np.arange(0.25, T1 - 0.02, 0.03)
    return n0[0::2], [poles(tt, np.interp(tt, t, d[:, i])) for i in range(len(rows))], a


if __name__ == "__main__":
    job = sys.argv[1]
    T00 = time.time()
    print("E_F over (e n v_F): %.1f ohm um; perfect contact by arithmetic 0.785 of it = %.1f" % (OHM, 0.785 * OHM), flush=True)
    if job == "test":
        import kin_nl2 as k2
        a = k2.Arms([dict(si=0.0, so=0.0, A=0.0)], (200.0, 0.0, 115.0), scale=1.0)
        a.drive = lambda t: (0.0 * a.A, 0.0 * a.A)
        a.w = a.w * (1 + 2e-3 * np.sin(math.pi * a.x / 2 / a.x[-1]))[None, :, None]
        rec = []
        for _ in range(int(3.6 / a.dt)):
            t = a.t
            n = a.step()
            rec.append((t, 0.5 * (n[0, -1] - n[0, 0])))
        t, y = np.array([r[0] for r in rec]), np.array([r[1] for r in rec])
        tt = np.arange(0.25, 3.58, 0.03)
        print("closed cell of twice the length (kin_nl2.py), odd wave: ", ["%.3f THz %.4f per ps (%.1e)" % r for r in poles(tt, np.interp(tt, t, y))[:2]])
        _, p, _ = wave([dict(J=0.0, end="ideal")], T0=0.1)
        print("quarter cell with the ideal end, no drift:              ", ["%.3f THz %.4f per ps (%.1e)" % r for r in p[0][:2]], " %.0f s" % (time.time() - T00))
    if job == "dc":
        out = []
        for M, dx in ((24, 4.0), (48, 2.5)):
            bs = (-0.3, -0.2, -0.1, -0.03, 0.03, 0.1, 0.2, 0.3)
            rows = [dict(J=b, end="metal", dmu=0.785 * b - 0.058 * b * b) for b in bs]
            a = Cell(rows, M=M, dx=dx)
            a.go(9.0)
            n = 2 * a.w.mean(axis=2)
            J = 2 * (a.w * a.c).mean(axis=2)
            m = a.x > 120
            for i, b in enumerate(bs):
                pf = np.polyfit(a.x[m], n[i, m], 2)
                ne = pf[-1]                                                   # density of the sheet, carried back to the contact
                bl = J[i].mean() / ne
                drop = 1 + rows[i]["dmu"] - (math.sqrt(ne) + GS / 2 * (ne - 1))
                law = math.sqrt(ne) * (0.785 * bl - 0.058 * bl * bl)
                out.append(dict(M=M, b=b, J0=float(J[i, 0]), JL=float(J[i, -1]), n_wall=float(1.5 * n[i, 0] - 0.5 * n[i, 1]), n_ex=float(ne), nL=float(n[i, -1]), drop=drop, law=law))
                print("grid %.1f nm x %d  J %+.2f (in the sheet %.4f to %.4f): density at the wall %.4f, carried back to the wall %.4f, at the drain %.4f ; drift there %+.4f ; the lead must add %+.4f E_F, arithmetic %+.4f" % (a.dx, M, b, J[i].min(), J[i].max(), out[-1]["n_wall"], ne, n[i, -1], bl, drop, law), flush=True)
            q = [r for r in out if r["M"] == M]
            B = np.array([r["J0"] / r["n_ex"] for r in q])
            y = np.array([r["drop"] / math.sqrt(r["n_ex"]) for r in q])
            k = np.linalg.lstsq(np.stack([B, B ** 2, B ** 3], 1), y, rcond=None)[0]
            print("   fit: drop = E_F (%.3f b %+.3f b^2 %+.3f b^3) -> %.1f ohm um at rest, change %+.1f ohm um per v_F of drift (arithmetic 57.2 and -8.4)   %.0f s" % (k[0], k[1], k[2], k[0] * OHM, 2 * k[1] * OHM, time.time() - T00), flush=True)
            json.dump(out, open(os.path.join(HERE, "p3_contact_dc.json"), "w"), indent=1)
    if job == "wave":
        res = []
        for L in (315.0,):
            rows = [dict(J=b, end=e, t=t, dmu=0.0 if e == "ideal" else (0.785 * (2 - t) / t) * b - 0.058 * b * b) for e, t in (("ideal", 1.0), ("metal", 1.0), ("metal", 0.55)) for b in (0.0, 0.10, 0.20, 0.30)]
            n0, p, a = wave(rows, L=L)
            for q, n, r in zip(rows, n0, p):
                name = "ideal end" if q["end"] == "ideal" else "metal, t %.2f" % q["t"]
                res.append(dict(q, L=L, n=[float(n.min()), float(n.max())], poles=r))
                print("L %.0f nm  %-14s drift %.2f: density in the sheet %.3f to %.3f ; strongest waves: %s" % (L, name, q["J"], n.min(), n.max(), " | ".join("%.3f THz, rate %+.3f per ps (size %.1e)" % s for s in r[:3])), flush=True)
            print("time %.0f s" % (time.time() - T00))
        json.dump(res, open(os.path.join(HERE, "p3_contact_wave.json"), "w"), indent=1)
    if job == "hydro":
        # very frequent collisions, no friction, ideal end: growth of the quarter wave against the exact answer of a Dirac fluid (own derivation) and of a fluid of constant mass
        def speeds(b, kind):
            if kind == "mass":
                s = math.sqrt((1 + GS) / 2)
                return s + b, s - b
            g = lambda x: (1 - x * x) ** -0.5
            g1 = lambda x: math.sqrt(g(x)) * x
            g2 = lambda x: math.sqrt(g(x)) * x * x + g(x) ** -1.5 / 3
            e = 1e-5
            d1, d2 = (g1(b + e) - g1(b - e)) / 2 / e, (g2(b + e) - g2(b - e)) / 2 / e
            A, B, C = -d1, -1.5 * g1(b) + d1 * b + d2, 1.5 * g2(b) - d2 * b + GS / 2
            r = math.sqrt(B * B - 4 * A * C)
            q = sorted([(-B + r) / 2 / A, (-B - r) / 2 / A])
            return q[1], -q[0]
        L = 315.0
        bs = (0.0, 0.10, 0.20, 0.30)
        out = []
        for tee in (0.02, 0.01):
            _, p, _ = wave([dict(J=b, end="ideal") for b in bs], T0=1.0, T1=3.6, tau=1e9, tee=tee)
            for b, r in zip(bs, p):
                th = []
                for kind in ("dirac", "mass"):
                    cp, cm = speeds(b, kind)
                    cp, cm = cp * V / 1000, cm * V / 1000                     # um per ps
                    th.append((math.log(cp / cm) / (L / 1000 / cp + L / 1000 / cm), 1 / (2 * (L / 1000 / cp + L / 1000 / cm)), cp, cm))
                out.append(dict(tee=tee, b=b, f=r[0][0], rate=r[0][1], dirac=th[0], mass=th[1]))
                print("collisions %.3f ps, no friction, drift %.2f: run %.3f THz, rate %+.4f per ps (change %+.4f) ; Dirac fluid without viscosity %.3f THz, %+.4f (speeds %.3f, %.3f) ; constant mass %.3f THz, %+.4f" % (tee, b, r[0][0], r[0][1], r[0][1] - out[-1 - bs.index(b)]["rate"], th[0][1], th[0][0], th[0][2], th[0][3], th[1][1], th[1][0]), flush=True)
        print("time %.0f s" % (time.time() - T00))
        json.dump(out, open(os.path.join(HERE, "p3_contact_hydro.json"), "w"), indent=1)
    if job == "fine":
        out = []
        for tau, tee, M, dx, bs in ((ka.TAU, ka.TEE, 48, 2.5, (0.0, 0.30)), (ka.TAU, 0.0083, 24, 4.0, (0.0, 0.10, 0.20, 0.30)), (ka.TAU, 0.83, 24, 4.0, (0.0, 0.10, 0.20, 0.30)), (1.7, ka.TEE, 24, 4.0, (0.0, 0.10, 0.20, 0.30)), (0.40, ka.TEE, 24, 4.0, (0.0, 0.10, 0.20, 0.30))):
            try:
                n0, p, _ = wave([dict(J=b, end="ideal") for b in bs], M=M, dx=dx, tau=tau, tee=tee, T0=6.0)
            except RuntimeError:
                print("failed", tau, tee, M, dx)
                continue
            for b, r, n in zip(bs, p, n0):
                out.append(dict(tau=tau, tee=tee, M=M, dx=dx, b=b, f=r[0][0], rate=r[0][1]))
                print("ideal end, friction %.2f ps, collisions %.4f ps, grid %.1f nm x %d, drift %.2f: %.3f THz, rate %+.3f per ps ; density %.3f to %.3f" % (tau, tee, dx, M, b, r[0][0], r[0][1], n.min(), n.max()), flush=True)
            json.dump(out, open(os.path.join(HERE, "p3_contact_fine.json"), "w"), indent=1)
        print("time %.0f s" % (time.time() - T00))
    if job == "high":
        # ideal end, larger drifts: is there a threshold in the kinetic picture?
        out = []
        for tee, M, dx in ((ka.TEE, 24, 4.0), (0.0083, 24, 4.0)):
            for bs in ((0.30, 0.35, 0.40), (0.45, 0.50), (0.55, 0.60)):
                try:
                    n0, p, a = wave([dict(J=b, end="ideal") for b in bs], M=M, dx=dx, tee=tee, T0=7.0)
                except RuntimeError:
                    print("collisions %.4f ps: the runs at" % tee, bs, "fail", flush=True)
                    continue
                n = 2 * a.w.mean(axis=2)
                b = 2 * (a.w * a.c).mean(axis=2) / n
                for i, (q, r) in enumerate(zip(bs, p)):
                    out.append(dict(tee=tee, J=q, f=r[0][0], rate=r[0][1], bmin=float(b[2 * i].min()), bmax=float(b[2 * i].max()), n0=float(n[2 * i, 0]), poles=r))
                    print("ideal end, collisions %.4f ps, current %.2f: drift in the sheet %.3f to %.3f v_F, density at the source %.3f, at the drain %.3f ; %.3f THz, rate %+.3f per ps ; next wave %.3f THz %+.3f" % (tee, q, b[2 * i].min(), b[2 * i].max(), n[2 * i, 0], n[2 * i, -1], r[0][0], r[0][1], r[1][0], r[1][1]), flush=True)
                json.dump(out, open(os.path.join(HERE, "p3_contact_high.json"), "w"), indent=1)
        print("time %.0f s" % (time.time() - T00))
