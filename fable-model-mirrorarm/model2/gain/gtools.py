# -*- coding: utf-8 -*-
"""Lane D, round 2: drivers for the two programs.
FIRST program (gcell.py):  grow1 (growth of a small odd wave on the pumped mirrored cell), grow_pair1 (two quarter cells that meet at a node held through Rm ohm um), LoadRun (a capacitor at each end), slot1 (one slot of the plan)
SECOND program (ghalf.py): grow2, slot2.
Cells are dicts  stack, len, lev, pump = [(electrode Si|So|T, harmonic, amplitude, phase)], optional tau, gc, lc, kappa, nu0."""
import json
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gcell as G
import ghalf as N
from gcell import E, EPS0, EPSZ, F0, LU, PART5, TAU, VF_, ZU, cw, u_of, window

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
V0 = ZU * 1e-6 * E * 1e16 * LU * 1e-9 / (F0 * 1e-12)                                   # volt per unit potential

VALUES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "plan2_values.json"), encoding="utf-8"))
RUN_B = dict(stack=(28.0, 6.0, 50.0), len=(339.50314133528735, 201.97824595939963, 57.79712706354892), lev={"T": 0.224178726536608}, pump=[("So", 2, 0.3512137769964725, 0.0)])
CELL_W = dict(stack=(51.22692208262582, 2.1779020149833768, 93.54516551237595), len=(248.43209759913537, 247.81560180308907, 50.03118302710334),
              lev={"T": 0.34622079484489776, "Si": -0.07304480076778486, "So": 0.2416019360395225},
              pump=[("Si", 2, 0.13199332356587892, -178.25915953240022), ("T", 2, 0.03142721857517777, -42.21596382570087), ("So", 2, 0.30582236309673444, -24.37328426220042)])
FIXED = dict(stack=(28.0, 6.0, 50.0), len=(316.950, 184.480, 49.037), lev={"T": 0.552959}, pump=[("Si", 2, 0.310583, 0.0)])
FREE = dict(stack=(50.843, 5.7876, 65.761), len=(334.166, 219.601, 37.361), lev={"T": 0.267238}, pump=[("Si", 2, 0.270179, 0.0)])


def X_of(ds_nm, length_nm):
    """charge (in units e n0 LU) that a gate of this length and distance holds per unit potential"""
    return EPS0 * EPSZ / (ds_nm * 1e-9) * V0 / (E * 1e16) * length_nm / LU


def shift_factor(st):
    return (1 - G.stack_g(st)[2]) / float(G.K_of(1.0, G.stack_g(st)[0]))


def row_of(cell, scale=1.0, env="cw", tps=None, extra=(), **kw):
    r = {k: v for k, v in cell.items() if k != "pump"}
    r.setdefault("form", "V")
    if tps is not None:
        r["tau"] = TAU * tps / 0.85
    r["dr"] = [(e, k, a * scale, ph, env) for e, k, a, ph in cell.get("pump", [])] + list(extra)
    r.update(kw)
    return r


# ---------------------------------------------------------------- first program
def split(c):
    hf, qf, Pf = c.h.flip(0), c.q.flip(0), c.P.flip(0)
    return (0.5 * (c.h + hf), 0.5 * (c.q - qf), 0.5 * (c.P + Pf)), (0.5 * (c.h - hf), 0.5 * (c.q + qf), 0.5 * (c.P - Pf))


def grow1(rows, m=3, nper=18, last=5, ramp=6.0, dt_factor=1.0, f0=F0, size=1e-6, block=256, npp=None, **kw):
    """as onset.grow of round 1: the odd part is scaled back to a fixed small size after every carrier period"""
    out = []
    for a in range(0, len(rows), block):
        rr = [dict(r, seed=size) for r in rows[a:a + block]]
        c = G.Run("mirror", rr, m, f0=f0, dt_factor=dt_factor, envs={"cw": cw(ramp)}, npp=npp, **kw)
        dx = torch.tensor(c.g.dx)
        norm = lambda o: torch.sqrt((dx * (c.mK * o[0] ** 2 + (0.5 * (o[1][1:] + o[1][:-1])) ** 2)).sum(0))
        ref = norm(split(c)[1]).clone()
        logs = []

        def hook(per, Z, umax):
            e, o = split(c)
            nn = norm(o)
            logs.append(torch.log(nn / ref).numpy().copy())
            f = ref / torch.clamp(nn, min=1e-300)
            for full, ev, od in zip((c.h, c.q, c.P), e, o):
                full.copy_(ev + f * od)
            return False
        r = c.go(nper, stop=hook)
        g, z = np.array(logs), r["odd"][1]
        for i in range(len(rr)):
            dead = not np.isnan(r["dead"][i])
            p1, p2 = np.degrees(np.angle(z[-1, i])), np.degrees(np.angle(z[-2, i]))
            out.append(dict(rate=float("nan") if dead else float(g[-last:, i].mean()), spread=float("nan") if dead else float(np.ptp(g[-last:, i])), lock=float((p1 - p2 + 180) % 360 - 180), dead=dead, u=float(r["umax"][-1, i]),
                            urun=float(r["umax"][:, i].max()), hmin=float(r["hmin"][-1, i]), hminrun=float(r["hmin"][:, i].min()), C2=float(abs(r["Z"]["C"][2][-1, i])), L2=float(abs(r["even"][2][-1, i])), npp=c.npp, seconds=r["seconds"]))
    return out


class Pair(G.Run):
    """as mid.Pair of round 1, under both laws: B mirrored cells as 2 B quarter cells (right halves, left halves) that meet at a node tied to the lead by Rm ohm um (one contact for both halves)"""

    def __init__(self, rows, m=3, dt_factor=1.0, envs=None, size=1e-6, f0=F0, **kw):
        self.nb = len(rows)
        Rm = np.array([r.get("Rm", 0.0) for r in rows], float) / ZU
        two = [dict(r, seed=size, R=0.0) for r in rows] + [dict(r, seed=-size, R=0.0) for r in rows]
        g = G.Grid("quarter", two, m, kw.get("kw"))
        dxm = float(g.dx.min())
        npp = int(math.ceil((1 / f0) / min(dt_factor * dxm / G.CSM, 1.8 * dxm / (4 * max(Rm.max(), 1e-9) * 1.35), dt_factor * 1.0 * dxm / (math.sqrt(float(g.mK.max()) * 1.6 + 0.05) + 0.3))))
        super().__init__("quarter", two, m, f0=f0, dt_factor=dt_factor, envs=envs, npp=npp, **kw)
        self.zm = torch.tensor(np.r_[Rm, Rm]) / self.mK0
        self.swap = torch.tensor(np.r_[np.arange(self.nb, 2 * self.nb), np.arange(self.nb)])

    def source(self, h, q, P, t):
        H0 = self.hsf0.clone()
        for (key, _, _), e in zip(self.ch, self.ends_t):
            H0 = H0 + e[0] * self.amp(key, t)
        if self.law == "M":
            h0 = H0 - self.zm * (q[0] + q[0][self.swap])
        else:
            h0 = H0
            for _ in range(10 if bool((self.zm > 0).any()) else 0):
                h0 = H0 - self.zm * h0 * (u_of(q[0], h0) + u_of(q[0][self.swap], h0))
        P0 = torch.where((q[0] < 0) & ~self.both, 1.5 * P[0] - 0.5 * P[1], torch.zeros_like(h0))
        if self.law == "M":
            h0 = torch.where(self.pres & (q[0] < 0), torch.sqrt(torch.clamp(h0 * h0 + 2 * P0 / self.K0, min=1e-12)), h0)
        return h0, P0, H0


def grow_pair1(rows, m=3, nper=18, last=5, ramp=6.0, dt_factor=1.0, size=1e-6, block=128, f0=F0, **kw):
    out = []
    for a in range(0, len(rows), block):
        rr = rows[a:a + block]
        B = len(rr)
        c = Pair(rr, m, dt_factor=dt_factor, envs={"cw": cw(ramp)}, size=size, f0=f0, **kw)
        dx, mK = torch.tensor(c.g.dx[:, :B]), c.mK[:, :B]
        norm = lambda d: torch.sqrt((dx * (mK * d[0] ** 2 + (0.5 * (d[1][1:] + d[1][:-1])) ** 2)).sum(0))
        odd = lambda: [0.5 * (y[:, :B] - y[:, B:]) for y in (c.h, c.q, c.P)]
        ref = norm(odd())
        logs = []

        def hook(per, Z, umax):
            d = odd()
            nn = norm(d)
            logs.append(torch.log(nn / ref).numpy().copy())
            f = ref / torch.clamp(nn, min=1e-300)
            for y, dd in zip((c.h, c.q, c.P), d):
                e = 0.5 * (y[:, :B] + y[:, B:])
                y[:, :B], y[:, B:] = e + f * dd, e - f * dd
            return False
        r = c.go(nper, stop=hook)
        g = np.array(logs)
        z = 0.5 * (r["Z"]["R"][1][:, :B] - r["Z"]["R"][1][:, B:])
        for i in range(B):
            dead = not (np.isnan(r["dead"][i]) and np.isnan(r["dead"][B + i]))
            p1, p2 = np.degrees(np.angle(z[-1, i])), np.degrees(np.angle(z[-2, i]))
            out.append(dict(rate=float("nan") if dead else float(g[-last:, i].mean()), spread=float("nan") if dead else float(np.ptp(g[-last:, i])), lock=float((p1 - p2 + 180) % 360 - 180), dead=dead,
                            u=float(r["umax"][-1, [i, B + i]].max()), urun=float(r["umax"][:, [i, B + i]].max()), hmin=float(r["hmin"][-1, i]), hminrun=float(r["hmin"][:, i].min()), npp=int(c.npp)))
    return out


class LoadRun(G.Run):
    """the last grid cell at each end is joined to a wire that carries a capacitor: row keys load (in units of the plate capacitance of the cell's own outer S gate, other plate at rest), Rc (ohm um between sheet and wire).
    The wire has the sheet's potential with the fluid at rest there:  U = m K (h - h_ref) (law M),  U = v^2 sqrt(h) - m v^2 + E_s (h - h_s) - V (law G: B at p = 0);  no viscous stress there;  charge of the wire X U."""

    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        g, T = self.g, self.T
        X = np.array([r.get("load", 0.0) * X_of(r["stack"][1], r["len"][2]) for r in rows])
        self.X, self.on = T(X), torch.tensor(X > 0)
        self.mKl, self.dxl = T(np.stack([g.mK[0], g.mK[-1]])), T(np.stack([g.dx[0], g.dx[-1]]))
        self.ffl = self.X * self.mKl / (self.dxl + self.X * self.mKl)
        self.rcl = T(np.array([r.get("Rc", 0.0) for r in rows]) / ZU)
        self.rec_t, self.U = [], []

    def wires(self, h, t):
        s = 0.0
        for key, D, _ in self.ch:
            a = self.amp(key, t)
            if a:
                s = s + a * D[[0, -1]]
        he = h[[0, -1]]
        if self.law == "M":
            return self.mKl * (he - self.hs[[0, -1]]) - s
        return VF_ ** 2 * torch.sqrt(he) + self.Es[[0, -1]] * he + self.c0[[0, -1]] - s

    def wall_flow(self, q, kin):
        kin[0] = torch.where(self.on, -kin[1], kin[0])                                 # then B of the last cell holds no kinetic part
        kin[-1] = torch.where(self.on, -kin[-2], kin[-1])

    def slope(self, t):
        d, sw = 1e-4, 0.0
        for key, D, _ in self.ch:
            s = (self.amp(key, t + d) - self.amp(key, max(t - d, 0.0))) / (t + d - max(t - d, 0.0))
            if s:
                sw = sw + s * D[[0, -1]]
        return sw

    def rates(self, h, q, P, t, out):
        if h is self.h:
            U = self.wires(h, t)
            self.rec_t.append(t)
            self.U.append((U[1].clone(), U[0].clone()))
        dh, dq, dP = out
        add = self.X * self.slope(t)
        z = torch.zeros(self.B, dtype=self.prec)
        one = lambda a, i: a[i] if isinstance(a, torch.Tensor) and a.dim() == 2 else z
        if self.law == "M":
            f = self.ffl
            q[0], q[-1] = f[0] * q[1], f[1] * q[-2]
            super().rates(h, q, P, t, out)
            w = (1 - f) / self.dxl
            dh[0] = (dh[0] * self.dxl[0] - f[0] * q[1] + one(add, 0)) * w[0]
            dh[-1] = (dh[-1] * self.dxl[1] + f[1] * q[-2] + one(add, 1)) * w[1]
            for i, face, fx, sg in ((0, 1, 0, -1.0), (-1, -2, -1, 1.0)):
                qi, e = q[face], 0 if i == 0 else 1
                old = P[i] - (0.5 * (1 + f[e]) * qi) ** 2 / h[i]
                new = -0.5 * qi * qi / h[i]
                dq[face] += torch.where(self.on, sg * (new - old) * self.idxf[fx] - self.Hi[fx] * (-self.imf[fx]) * self.rcl * qi * self.idxf[fx], z)
            q[0], q[-1] = 0.0, 0.0
            dq[0], dq[-1] = 0.0, 0.0
            return
        super().rates(h, q, P, t, out)
        he = h[[0, -1]]
        Uh = 0.5 * VF_ ** 2 / torch.sqrt(he) + self.Es[[0, -1]]
        new = (dh[[0, -1]] * self.dxl + (add if isinstance(add, torch.Tensor) and add.dim() == 2 else 0.0)) / (self.dxl + self.X * Uh)
        dh[0], dh[-1] = torch.where(self.on, new[0], dh[0]), torch.where(self.on, new[1], dh[-1])
        for i, face, fx, sg in ((0, 1, 0, 1.0), (-1, -2, -1, -1.0)):
            dq[face] += torch.where(self.on, (sg * self.mfi[fx] / self.Hi[fx] * P[i] - self.rcl * self.qf[face]) * self.idxf[fx], z)

    def odd(self):
        return np.array(self.rec_t), np.stack([0.5 * (a - b).numpy().astype(float) for a, b in self.U])


def phasor(ts, y, tend, f0=F0):
    T0, w0 = 1 / f0, 2 * math.pi * f0
    k = (ts > tend - T0 + 1e-9) & (ts <= tend + 1e-9)
    return 2j * (y[k] * np.exp(-1j * w0 * ts[k])[:, None]).mean(0)


def svd2(a, b):
    if not (np.isfinite(a) and np.isfinite(b)):
        return float("nan"), float("nan")
    g = np.linalg.svd(np.array([[a.real, b.real], [a.imag, b.imag]]), compute_uv=False)
    return float(g[0]), float(g[1])


def slot1(cells, scales=(1.0,), v=0.002, m=3, load=0.0, Rc=57.2, tends=(38.864,), nper=10, dt_factor=1.0, sm=0.2, tps=None, block=200, law=None, kw=None):
    """one slot from rest in the first program: pump and a weak odd input (SoR +v, SoL -v, form V, 1 THz) inside the plan's window, input phases 0 and 90 degrees.
    returns [cell][scale] -> dict(gain, worst (first read end), all (every read end), speed, hmin, dead).  Without load: density at the wall minus what the gates ask for, per input;  with load: voltage of the wire per input voltage"""
    old, G.SMOOTH = G.SMOOTH, sm
    ext = lambda ph: [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]
    rows = [row_of(c, s, "win", tps if tps is not None else None, ext(ph), **(dict(load=load, Rc=Rc) if load else {})) for c in cells for s in scales for ph in (0.0, 90.0)]
    out = []
    try:
        for a in range(0, len(rows), block):
            c = (LoadRun if load else G.Run)("mirror", rows[a:a + block], m, envs={"win": lambda t: window(t, 1)}, dt_factor=dt_factor, law=law, kw=kw)
            r = c.go(nper, keep=not load)
            if load:
                t, y = c.odd()
            else:
                t, y = r["ts"], 0.5 * (r["raw"]["R"] - r["raw"]["L"])
            Z = [phasor(t, y, te) / v for te in tends]
            for i in range(len(rows[a:a + block]) // 2):
                j = [2 * i, 2 * i + 1]
                f = shift_factor(rows[a + 2 * i]["stack"]) if load else 1.0
                g = [svd2(z[j[0]], z[j[1]]) for z in Z]
                out.append(dict(gain=g[0][0] * f, worst=g[0][1] * f, all=[[x * f, y_ * f] for x, y_ in g], speed=float(r["umax"][:, j].max()), hmin=float(r["hmin"][:, j].min()), dead=bool((~np.isnan(r["dead"][j])).any()), npp=c.npp))
    finally:
        G.SMOOTH = old
    k = len(scales)
    return [out[i:i + k] for i in range(0, len(out), k)]


# ---------------------------------------------------------------- second program
def grow2(rows, m=3, nper=18, last=5, ramp=6.0, **kw):
    return N.rates(rows, m, nper=nper, last=last, ramp=ramp, **kw)


def slot2(cells, scales=(1.0,), n=63, sm=0.2, load=0.0, Rc=57.2, tend=38.864, tps=None, **kw):
    rows = []
    for c in cells:
        for s in scales:
            r = row_of(c, s, "cw", tps)
            if load:
                r.update(X=load * X_of(r["stack"][1], r["len"][2]), Rc=Rc)
            rows.append(r)
    o = N.one_slot(rows, n=n, sm=sm, tend=tend, **kw)
    k = len(scales)
    return [o[i:i + k] for i in range(0, len(o), k)]


def zero(x, g):
    for i in range(len(x) - 1):
        if g[i] < 0 <= g[i + 1]:
            return float(x[i] - g[i] * (x[i + 1] - x[i]) / (g[i + 1] - g[i]))
    return None


def per_ps(rate, f0=F0):
    """log growth per carrier period -> per picosecond (carrier period of the base frequency f0 in units of 1 THz / 0.24735)"""
    return rate * f0 / F0


def dump(obj, name):
    json.dump(obj, open(os.path.join(HERE, name), "w"), indent=1, default=float)
