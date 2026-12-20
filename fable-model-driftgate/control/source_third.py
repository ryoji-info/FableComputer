# A third program for the test of the source end, written from the paper alone: the equations, units and cell of Appendix A,
# the slot and the clock window of Appendix A.4, and the wave speed of Part I's Eq. (1).  It imports nothing from the two
# codes and uses another kind of scheme: the density h and the viscous stress P live in the middle of N equal cells, the
# flow q on the N + 1 cell faces; all space differences are centred; time steps are fourth-order Runge-Kutta.  A weak smoothing
# by fourth differences (SMOOTH) keeps waves of the length of the grid from growing; it shrinks with the third power of the
# cell size, faster than the error of the scheme.
#
# Question: do the values of Table B9 depend on the scheme?  Same held bit states, no noise, same three forms of the source
# end (both / density / pressure; source_forms.py says what they are), read in the third slot, read end 38.864.
# Orchestrating session, 20 December 2026.   numpy only, processor.
# usage: python source_third.py [N N ...]      (default 100 200 400; writes source_third.json)
import cmath
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ Tables A1 and A2, Appendix A.1 and A.4
F0, TAU, NU0, TEE = 0.247350, 3.4359, 0.01544, 0.3356
LU = 576.62                                                     # nm per length unit
L, B0, B1 = 357.402 / LU, 136.056 / LU, (136.056 + 85.290) / LU
W = 10.0 / LU / (2 * math.atanh(0.8))                           # edges of 10 nm from 10 to 90 %
SLOT, EDGE, READ, SETTLE, NSLOT = 58.58, 4.0, 38.864, 150.0, 3
W0, T0 = 2 * math.pi * F0, 1 / F0
SMOOTH = float(os.environ.get("SMOOTH", "0.2"))                # share of the largest wave speed
JTH = 0.11950                                                   # threshold current of the first code (Table A2)

# Part I's Eq. (1): s = v_F (1 + g) / sqrt(1 + 2 g), g = 2 e^2 k_F d / (pi eps0 eps_z hbar v_F); gates on both sides act as
# parallel plates: 1/d = 1/d_above + 1/d_below.  Speeds in units of Part I's s at d = 10 nm.
E2, EPS0, EPSZ, HBAR, VF = 1.602176634e-19 ** 2, 8.8541878128e-12, 3.32, 1.054571817e-34, 1.0e6
KF = math.sqrt(math.pi * 1e16)                                  # 1e12 electrons per cm^2


def g_of(d_nm):
    return 2 * E2 * KF * d_nm * 1e-9 / (math.pi * EPS0 * EPSZ * HBAR * VF)


def speed(g):
    return (1 + g) / np.sqrt(1 + 2 * g)


G_S, G_GAP, S0 = g_of(1 / (1 / 5 + 1 / 5)), g_of(1 / (1 / 5 + 1 / 10)), speed(g_of(10.0))


def stiffness(x, hs):
    g = np.where((x < B0) | (x > B1), G_S, G_GAP) * np.sqrt(hs)
    return (speed(g) / S0) ** 2 / hs


def window(t):
    """1 from 4 units after the slot start until 4 units before 0.8 of the slot, raised-cosine edges, 0 elsewhere"""
    t = t - SETTLE
    if t < 0 or t >= NSLOT * SLOT:
        return 0.0
    t = t % SLOT
    end = 0.8 * SLOT
    if t >= end:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * min(t, end - t, EDGE) / EDGE))


# ------------------------------------------------------------------ the rows: three forms of the source end x four states
STATES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40),
          ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
FORMS = ["both", "density", "pressure"]
ROWS = [(f, s) for f in FORMS for s in STATES]


def run(N):
    form = np.array([FORMS.index(f) for f, _ in ROWS])
    J = np.array([[s[1] * JTH] for _, s in ROWS])
    A = np.array([s[2] for _, s in ROWS])
    sig = np.array([[s[3]] for _, s in ROWS])
    dx = L / N
    xc, xf = (np.arange(N) + 0.5) * dx, np.arange(N + 1) * dx

    def rest(x):
        return 1 + sig * 0.5 * (1 - np.tanh((x[None] - B0) / W))
    hc, hf = rest(xc), rest(xf)                                 # rest density at the middles and at the faces
    mc, mf = np.sqrt(hc), np.sqrt(hf)
    Kc = stiffness(xc[None], hc)
    K0 = stiffness(xf[None, :1], hf[:, :1])[:, 0]
    npp = int(math.ceil(T0 / (0.5 * dx / 1.1)))                 # steps per carrier period
    dt = T0 / npp
    both, dens, pres = form == 0, form == 1, form == 2

    def source(P, q0, H0):
        """density and stress at the face x = 0; the conditions there depend on the direction of the flow"""
        inside = 1.5 * P[:, 0] - 0.5 * P[:, 1]
        out = q0 < 0
        P0 = np.where(out & ~both, inside, 0.0)
        h0 = np.where(out & pres, np.sqrt(np.maximum(H0 ** 2 + 2 * P0 / K0, 1e-12)), H0)
        return h0, P0

    def faces(h, q, h0):
        """density at the faces, and the fluid speed there"""
        last = 1.5 * h[:, -1:] - 0.5 * h[:, -2:-1]
        H = np.concatenate([h0[:, None], 0.5 * (h[:, 1:] + h[:, :-1]), last], 1)
        return H, q / H

    def smooth(v):
        d2, o = v[:, 2:] - 2 * v[:, 1:-1] + v[:, :-2], np.zeros_like(v)
        o[:, 2:] += d2
        o[:, 1:-1] -= 2 * d2
        o[:, :-2] += d2
        return -SMOOTH * 1.1 / (16 * dx) * o

    def rates(h, q, P, t):
        s = A * window(t) * math.sin(W0 * t)                    # the clock's swing of the reference density
        H0 = hf[:, 0] + s
        h0, P0 = source(P, q[:, 0], H0)
        H, u = faces(h, q, h0)
        dh = -(q[:, 1:] - q[:, :-1]) / dx + smooth(h - hc)
        dP = (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE
        qm = 0.5 * (q[:, 1:] + q[:, :-1])
        F = qm * qm / h - P                                     # momentum flux at the middles
        phi = mc * Kc * (h - hc - s[:, None])                   # m K (h - h_ref) at the middles
        F0_, phi0 = q[:, 0] ** 2 / h0 - P0, mf[:, 0] * K0 * (h0 - H0)
        dF = np.empty_like(q)
        dphi = np.empty_like(q)
        dF[:, 1:-1], dphi[:, 1:-1] = (F[:, 1:] - F[:, :-1]) / dx, (phi[:, 1:] - phi[:, :-1]) / dx
        dF[:, 0], dphi[:, 0] = (F[:, 0] - F0_) / (dx / 2), (phi[:, 0] - phi0) / (dx / 2)
        dq = -dF - H / mf * dphi - (q - H * J / hf) / TAU + smooth(q)
        dq[:, -1] = 0.0                                         # drain end: q = J
        return dh, dq, dP

    h, q, P = hc.copy(), np.repeat(J, N + 1, 1), np.zeros_like(hc)
    nt = int(math.ceil((SETTLE + 2 * SLOT + READ) / dt)) + 2
    t_read = SETTLE + 2 * SLOT + READ
    keep_from = int((t_read - T0) / dt) - 2
    ts, ys, umax = [], [], np.zeros(len(ROWS))
    out_steps, burst_steps = np.zeros(len(ROWS)), 0
    for k in range(nt + 1):
        t = k * dt
        if k >= keep_from or k % 10 == 0:
            s = A * window(t) * math.sin(W0 * t)
            h0, _ = source(P, q[:, 0], hf[:, 0] + s)
            H, u = faces(h, q, h0)
            if k >= keep_from:
                ts.append(t)
                ys.append(H[:, -1] - hf[:, -1] - s)
            umax = np.maximum(umax, np.abs(u).max(1))
            if 2 * SLOT + EDGE <= t - SETTLE <= 2 * SLOT + READ:
                out_steps += q[:, 0] < 0
                burst_steps += 1
            if not np.isfinite(h).all():
                raise SystemExit("not finite at t = %.1f" % t)
        a1 = rates(h, q, P, t)
        a2 = rates(h + 0.5 * dt * a1[0], q + 0.5 * dt * a1[1], P + 0.5 * dt * a1[2], t + 0.5 * dt)
        a3 = rates(h + 0.5 * dt * a2[0], q + 0.5 * dt * a2[1], P + 0.5 * dt * a2[2], t + 0.5 * dt)
        a4 = rates(h + dt * a3[0], q + dt * a3[1], P + dt * a3[2], t + dt)
        h, q, P = (v + dt / 6 * (b1 + 2 * b2 + 2 * b3 + b4) for v, b1, b2, b3, b4 in zip((h, q, P), a1, a2, a3, a4))
    ts, ys = np.array(ts), np.array(ys)
    tt = t_read - T0 + (np.arange(2000) + 0.5) * T0 / 2000      # one carrier period that ends at the read end
    Z = [complex(2j * np.mean(np.interp(tt, ts, ys[:, b]) * np.exp(-1j * W0 * tt))) for b in range(len(ROWS))]     # phase against the clock
    return Z, umax, out_steps / burst_steps, npp


if __name__ == "__main__":
    print("stiffness over the S gates and in the gap at the rest density: %.6f, %.6f" % ((speed(G_S) / S0) ** 2, (speed(G_GAP) / S0) ** 2))
    out = []
    for N in [int(a) for a in sys.argv[1:]] or [100, 200, 400]:
        t0 = time.time()
        Z, u, share, npp = run(N)
        for (f, s), z, v, w in zip(ROWS, Z, u, share):
            out.append(dict(form=f, cells=N, case=s[0], Z=[z.real, z.imag], umax=float(v), outflow=float(w)))
            print("third program, %-8s, %3d cells, %-24s wave %.4f at %7.2f deg, largest speed %.4f, fluid flows out for %2.0f %% of the burst"
                  % (f, N, s[0], abs(z), math.degrees(cmath.phase(z)), v, 100 * w), flush=True)
        print("   %d steps per carrier period, %.0f s" % (npp, time.time() - t0), flush=True)
        json.dump(out, open(os.path.join(HERE, "source_third.json"), "w"), indent=1)
