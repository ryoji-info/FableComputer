# -*- coding: utf-8 -*-
"""Q4, the final arm's contact of 160 nm.  Two-dimensional sheet (x along, y across, angle), linear kinetic equation, contact only at the two edges over |x| < lc/2; same equation and numerics as q4_patch.patch,
with two quantities measured at the edge in the last period (complex amplitudes, integrated over the contact):
   X  = x-momentum that goes into the contact per time / x-momentum of the sheet over the contact (mean across the width), per ps
   ex = charge that goes into the contact per time / (2/(R_c W C_q) x electrochemical potential of the sheet over the contact, mean across the width): 1 if the exchange of the one-dimensional programs is right.
Then: the one-dimensional answer (kin_arm.solve) with X from the long strip and ex = 1 (what round 1 and q1_kin use), and with the measured X and ex, against the two-dimensional wave at the end.
kappa = Re X over the exchange rate that the codes use (0 K, 2/(R_c W C_q)).
usage: python q4_finite.py <out name> <job> ...  ; job = W:n:T:lc:L:d:M      written: <out name>.json"""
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
from a85 import loss, share
from q4_patch import one
from q4_strip import exch

torch.set_grad_enabled(False)
V = ka.VF


def patch2(n, L, W, lc, rc=150.0, T=0.0, f=1.0, tau=ka.TAU, tee=ka.TEE, d=10.0, M=32, left="odd", G0=ka.G_S, t=None, Tend=9.0):
    k = math.sqrt(n) * ka.F_of(n, T)
    k1 = ka.F_of(1.0, T)
    G = G0 * k
    U1 = -(1 + G0 * k1) / k1
    t = share(n, rc, T) if t is None else t
    nx, ny = int(round(L / d)), int(round(W / 2 / d))
    dx, dy = L / nx, W / 2 / ny
    th = (torch.arange(M, dtype=torch.float64) + 0.5) * 2 * math.pi / M
    c, s = torch.cos(th), torch.sin(th)
    mx = torch.arange(M // 2 - 1, M // 2 - 1 - M, -1) % M
    my = torch.arange(M - 1, -1, -1)
    rp = (c > 0).nonzero()[:, 0]
    up = (s > 0).nonzero()[:, 0]
    x = (np.arange(nx) + 0.5) * dx
    cov = torch.tensor(np.clip((lc / 2 - x) / dx + 0.5, 0, 1) * t)[:, None]
    sg = -1.0 if left == "odd" else 1.0
    w = 2 * math.pi * f
    gee, gam = 1 / tee, 1 / tau
    nu = torch.zeros((nx, ny, M), dtype=torch.float64)

    def line(gp, gm, r0, rN):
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
    rpm, upm = mx[rp], my[up]
    out = torch.empty_like(nu)
    keep = {}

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
        keep["edge"] = b[0]                                                   # [nx, up]: electrons that arrive at the edge, per angle
        keep["Mx"], keep["g0"] = Mx.mean(1), g.mean((1, 2))
        o2 = out.transpose(0, 1)
        o2[:, :, up] -= V * s[up] * (a[1:] - a[:-1]) / dy
        o2[:, :, upm] += V * s[up] * (b[1:] - b[:-1]) / dy
        return out - (gee + gam) * nu + ((gee + gam) * M0)[..., None] + 2 * gee * (Mx[..., None] * c + My[..., None] * s), M0
    dt = 0.75 * min(1.0, 1.2 ** 2 / ((1 + G) / 2)) / (V * (1 / dx + 1 / dy))      # shorter where the charge wave is faster than 1.2 v_F (the first form had 0.75 always and failed at density 2)
    per = int(math.ceil(1 / f / dt))
    dt = 1 / f / per
    ns = int(round(Tend / dt))
    acc = np.zeros(ny, complex)
    e_, m_, g_ = 0, 0, 0
    cn = 0
    for q in range(ns):
        tm = q * dt
        r, M0 = rhs(nu, tm)
        if q >= ns - per:
            e = -2j * np.exp(1j * w * tm)
            acc += e * (k * M0[-1]).numpy()
            e_, m_, g_ = e_ + e * keep["edge"].numpy(), m_ + e * keep["Mx"].numpy(), g_ + e * keep["g0"].numpy()
            cn += 1
        n1 = nu + dt * r
        r, _ = rhs(n1, tm + dt)
        n2 = 0.75 * nu + 0.25 * (n1 + dt * r)
        r, _ = rhs(n2, tm + dt / 2)
        nu = nu / 3 + 2 / 3 * (n2 + dt * r)
    z = acc / cn + U1 * k / (1 + G)
    cv, su, cu = cov.numpy(), s[up].numpy(), c[upm].numpy()
    fl0 = 2 / W * V * (cv * su * e_).sum(1) / M                               # dM0/dt into the contact, mean across the width
    flx = 2 / W * V * (cv * su * cu * e_).sum(1) / M
    on = cv[:, 0] > 0
    wt = cv[:, 0] / t
    X = flx[on].sum() / (m_ * wt)[on].sum()
    D1 = 2 * math.sqrt(math.pi * 1e16) / (math.pi * ka.HBAR * 1e6)
    gc = 2 / (rc * 1e-6 * W * 1e-9 * ka.E ** 2 * D1 * k) * 1e-12
    ex = fl0[on].sum() / (gc * (g_ * wt)[on].sum())
    X0 = flx[0] / m_[0]
    return complex(z.mean()), float(np.abs(z).max() / abs(z.mean())), complex(X), complex(ex), complex(X0)


if __name__ == "__main__":
    t0 = time.time()
    p = os.path.join(HERE, sys.argv[1] + ".json")
    out = []
    print("X: extra friction measured at the edge (integrated over the contact), per ps ; ex: exchange over that of the one-dimensional programs ; X in the middle of the arm in brackets")
    for j in sys.argv[2:]:
        W, n, T, lc, L, d, M = [float(v) for v in j.split(":")]
        a, u, X, ex, X0 = patch2(n, L, W, lc, T=T, d=d, M=int(M))
        Xs = loss(n, 150.0, W, 1.0, T)
        lc1 = min(lc, 2 * L)
        b = one(n, L, W, lc1, Xs, T=T)
        b2 = one(n, L, W, lc1, X, T=T, ex=ex)
        b3 = one(n, L, W, lc1, X, T=T)
        c0 = one(n, L, W, 0.0, 0.0, T=T)
        e0 = exch(n, W)
        r = dict(W=W, n=n, T=T, lc=lc, L=L, d=d, M=M, two_d=[a.real, a.imag], uneven=u, X=[X.real, X.imag], ex=[ex.real, ex.imag], X_middle=[X0.real, X0.imag], X_strip=[Xs.real, Xs.imag], one_d_strip=[b.real, b.imag], one_d_measured=[b2.real, b2.imag],
                 one_d_X_only=[b3.real, b3.imag], no_contact=[c0.real, c0.imag], exchange=e0, kappa=X.real / e0, kappa_strip=Xs.real / e0)
        out.append(r)
        json.dump(out, open(p, "w"), indent=1)
        dg = lambda z: math.degrees(np.angle(z))
        print("W %4.0f nm, density %.1f, %3.0f K, contact %.0f nm, half length %.0f nm (grid %.0f nm, %d angles): X %.3f%+.3fi [%.3f%+.3fi], long strip %.3f%+.3fi ; kappa %.3f (long strip %.3f) ; ex %.3f%+.3fi ; wave at the end: two-dimensional %.3f at %.1f deg (largest/mean across %.2f) ; one-dimensional with the strip's X %.3f at %.1f ; with X and ex as measured %.3f at %.1f ; no contact %.3f at %.1f   %.0f s" % (
            W, n, T, lc, L, d, M, X.real, X.imag, X0.real, X0.imag, Xs.real, Xs.imag, X.real / e0, Xs.real / e0, ex.real, ex.imag, abs(a), dg(a), u, abs(b), dg(b), abs(b2), dg(b2), abs(c0), dg(c0), time.time() - t0), flush=True)
