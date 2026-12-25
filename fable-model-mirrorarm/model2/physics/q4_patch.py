# -*- coding: utf-8 -*-
"""Q4: the side contacts in two dimensions (x along the arm, y across, angle), linear kinetic equation, 1 THz.  Own program, 24 December 2026.

A sheet of uniform density n between the plates, half length L (mirror at x = L; at x = 0 odd or even), half width W/2 (mirror at the middle line), edge at y = 0.
The edge is a mirror, except for x < lc/2: there a share t of the electrons that arrive enters the contact, and the same share of the electrons that leave comes from the lead at rest.
   d nu/dt + v cos d_x g + v sin d_y g = - gee (nu - M0 - 2 cos Mx - 2 sin My) - (nu - M0)/tau ,   g = nu + G k M0 + U ,  density h = k M0
   edge: g_in = (1 - t) g_out (lead: g = 0)
One-dimensional partner (kin_arm.solve): the exchange gam_c = 2/(R_c W e^2 D) and the extra rate X in the stretch x < lc/2.  X is found so that both give the same answer at the end x = L.
Tests: t = 0 against kin_arm.solve; contact along the whole length against the strip calculation.
Numerics: finite volumes, third-order upwind, third-order Runge-Kutta; torch on the processor."""
import json
import math
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kin_arm as ka
from a85 import RS, share
from p1_strip import strip

torch.set_grad_enabled(False)
V = ka.VF
T00 = time.time()


def patch(n, L, W, lc, rc=150.0, T=0.0, f=1.0, tau=ka.TAU, tee=ka.TEE, d=5.0, M=48, left="odd", G0=ka.G_S, t=None, Tend=9.0, profile=False):
    """answer h - h_ref (complex, factor exp(-i w t)) at x = L, mean over the width, per clock of size 1"""
    k = math.sqrt(n) * ka.F_of(n, T)
    k1 = ka.F_of(1.0, T)
    G = G0 * k
    U1 = -(1 + G0 * k1) / k1
    t = share(n, rc, T) if t is None else t
    nx, ny = int(round(L / d)), int(round(W / 2 / d))
    dx, dy = L / nx, W / 2 / ny
    th = (torch.arange(M, dtype=torch.float64) + 0.5) * 2 * math.pi / M
    c, s = torch.cos(th), torch.sin(th)
    mx = torch.arange(M // 2 - 1, M // 2 - 1 - M, -1) % M                    # pi - theta
    my = torch.arange(M - 1, -1, -1)                                          # - theta
    rp, rm = (c > 0).nonzero()[:, 0], (c < 0).nonzero()[:, 0]
    up, um = (s > 0).nonzero()[:, 0], (s < 0).nonzero()[:, 0]
    x = (np.arange(nx) + 0.5) * dx
    cov = torch.tensor(np.clip((lc / 2 - x) / dx + 0.5, 0, 1) * t)[:, None]   # share that enters, per cell of the edge
    sg = -1.0 if left == "odd" else 1.0
    w = 2 * math.pi * f
    gee, gam = 1 / tee, 1 / tau
    nu = torch.zeros((nx, ny, M), dtype=torch.float64)

    def line(gp, gm, r0, rN):
        """values at the n + 1 faces along dim 0, third-order upwind.  gp: movers in + direction, gm: their mirror partners.  r0, rN: share of the outgoing electrons that comes back at the first and
        at the last face (1 mirror, -1 odd symmetry, 1 - t contact)"""
        F, H = torch.empty((gp.shape[0] + 1,) + gp.shape[1:], dtype=gp.dtype), torch.empty((gp.shape[0] + 1,) + gp.shape[1:], dtype=gp.dtype)
        a0 = abs(r0)
        H[0] = (2 * (r0 * gp[0] + (1 - a0) * gm[0]) + 5 * gm[0] - gm[1]) / 6
        F[0] = r0 * H[0]
        F[1] = (-r0 * gm[0] + 5 * gp[0] + 2 * gp[1]) / 6
        F[2:-1] = (-gp[:-2] + 5 * gp[1:-1] + 2 * gp[2:]) / 6
        F[-1] = (2 * rN * gm[-1] + 5 * gp[-1] - gp[-2]) / 6
        H[-1] = rN * F[-1]
        H[-2] = (-rN * gp[-1] + 5 * gm[-1] + 2 * gm[-2]) / 6
        H[1:-2] = (2 * gm[:-2] + 5 * gm[1:-1] - gm[2:]) / 6
        return F, H
    # partner orders: angles rp and their mirror images
    rpm = mx[rp]                                                              # left movers that belong to rp
    upm = my[up]
    out = torch.empty_like(nu)

    def rhs(nu, tm):
        env = min(tm / 2.0, 1.0)
        env = env * env * (3 - 2 * env)
        M0 = nu.mean(2)
        Mx, My = (nu * c).mean(2), (nu * s).mean(2)
        g = nu + (G * M0 + U1 * env * math.sin(w * tm))[..., None]
        a, b = line(g[:, :, rp], g[:, :, rpm], sg, 1.0)
        out[:, :, rp] = -V * c[rp] * (a[1:] - a[:-1]) / dx
        out[:, :, rpm] = V * c[rp] * (b[1:] - b[:-1]) / dx
        gy = g.transpose(0, 1)
        a, b = line(gy[:, :, up], gy[:, :, upm], 1 - cov, 1.0)
        o2 = out.transpose(0, 1)
        o2[:, :, up] -= V * s[up] * (a[1:] - a[:-1]) / dy
        o2[:, :, upm] += V * s[up] * (b[1:] - b[:-1]) / dy
        return out - (gee + gam) * nu + ((gee + gam) * M0)[..., None] + 2 * gee * (Mx[..., None] * c + My[..., None] * s), M0
    dt = 0.75 / (V * (1 / dx + 1 / dy) / 1.0) * 1.0
    per = int(math.ceil(1 / f / dt))
    dt = 1 / f / per
    ns = int(round(Tend / dt))
    acc = np.zeros(ny, complex)
    prof = torch.zeros((nx, ny), dtype=torch.complex128)
    cn = 0
    for q in range(ns):
        tm = q * dt
        r, M0 = rhs(nu, tm)
        if q >= ns - per:
            e = np.exp(1j * w * tm)
            acc += -2j * (k * M0[-1] * 1.0).numpy() * e
            if profile:
                prof += (-2j * e) * (k * M0)
            cn += 1
        n1 = nu + dt * r
        r, _ = rhs(n1, tm + dt)
        n2 = 0.75 * nu + 0.25 * (n1 + dt * r)
        r, _ = rhs(n2, tm + dt / 2)
        nu = nu / 3 + 2 / 3 * (n2 + dt * r)
    acc /= cn
    ref = -U1 * k / (1 + G)
    z = acc - ref
    return (complex(z.mean()), z, (prof / cn).numpy() - ref) if profile else (complex(z.mean()), float(np.abs(z).max() / np.abs(z.mean())))


def one(n, L, W, lc, X, rc=150.0, T=0.0, f=1.0, tau=ka.TAU, tee=ka.TEE, left="odd", G0=ka.G_S, ex=1.0):
    """one-dimensional partner; X complex extra rate under the contact, ex: factor on the exchange"""
    k = math.sqrt(n) * ka.F_of(n, T)
    D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)
    gc = 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1 * k) * 1e-12 * ex
    R = [dict(L=min(lc / 2, L - 1e-6), n=n, GB=G0, top=1.0, si=1.0, so=0.0, gc=gc if lc else 0.0)]
    if lc / 2 < L - 1e-6:
        R.append(dict(L=L - lc / 2, n=n, GB=G0, top=1.0, si=1.0, so=0.0, gc=0.0))
    if not lc:
        R = [dict(L=L, n=n, GB=G0, top=1.0, si=1.0, so=0.0, gc=0.0)]
    return complex(ka.solve(R, f, left, T=T, tau=tau, tee=tee, iso=True, extra=[X] + [0.0] * (len(R) - 1), nth=12, grade=5)[0])


def match(z, *a, x0=0.32 - 0.03j, **kw):
    """X (complex) at which the one-dimensional answer is z (secant in the complex plane)"""
    f = lambda X: one(*a, X, **kw) - z
    p, q = x0, x0 * 1.1 + 0.01
    fp, fq = f(p), f(q)
    for _ in range(30):
        r = q - fq * (q - p) / (fq - fp)
        p, fp, q = q, fq, r
        fq = f(q)
        if abs(q - p) < 1e-7:
            break
    return q


if __name__ == "__main__":
    job = sys.argv[1]
    pth = os.path.join(HERE, "q4_patch.json")
    res = json.load(open(pth)) if os.path.exists(pth) else {}

    def keep(k, v):
        res[k] = v
        json.dump(res, open(pth, "w"), indent=1)
    if job == "test":
        for d, M in ((10.0, 32), (5.0, 48)):
            a, u = patch(1.0, 300.0, 686.0, 0.0, t=0.0, d=d, M=M)
            b = one(1.0, 300.0, 686.0, 0.0, 0.0)
            print("no contact, L 300 nm, d %.0f nm, %d angles: 2-D %.4f%+.4fi, 1-D kinetic %.4f%+.4fi, difference %.2f %% ; uniform over the width to %.1e   %.0f s" % (d, M, a.real, a.imag, b.real, b.imag, 100 * abs(a - b) / abs(b), u - 1, time.time() - T00), flush=True)
        for d, M in ((10.0, 32), (5.0, 48)):
            a, u = patch(1.0, 300.0, 686.0, 600.0, d=d, M=M)
            X = strip(686.0, share(1.0, T=0.0))
            b = one(1.0, 300.0, 686.0, 600.0, X)
            Xm = match(a, 1.0, 300.0, 686.0, 600.0)
            print("contact along the whole length, d %.0f nm, %d angles: 2-D %.4f%+.4fi (largest over mean across the width %.2f), 1-D with the strip's X %.4f%+.4fi ; X that matches %.3f%+.3fi (strip %.3f%+.3fi)   %.0f s" % (d, M, a.real, a.imag, u, b.real, b.imag, Xm.real, Xm.imag, X.real, X.imag, time.time() - T00), flush=True)
