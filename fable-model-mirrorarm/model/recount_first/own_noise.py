# My own program (own_cell.py) with the thermal noise of the plan's section 4, strengths derived here from the fluctuation-dissipation theorem:
#   random force       sqrt(2 theta h/(m tau dx T_h))          with the friction
#   random stress rate sqrt(2 theta nu0 h/(m tau_ee^2 dx T_h)) with the viscosity
#   random current     sqrt(2 theta G_c/(dx T_h))              with the side contact
# theta = k_B T/(n0 L0 W m* c^2) n^2; one normal number per cell, held for T_h = hold steps.
# usage: own_noise.py geo design contact clock cells steps pairs noise seed out.npz [one more noise-free pair is always row 0, 1]
import math, sys, time
import numpy as np
import own_cell as O
from own_cell import Arm, LEV, W0, T1, TSET, SLOT, NSL, ENDS, KS, NU0, TEE, TAU, stiff, window


def run(geo, design, contact, clock, N, npp, pairs, n, seed, W=0.686, hold=None, form='V', bits=(O.A_BITS, O.B_BITS), flux='energy', coarse=1):
    # flux 'energy': momentum flux (mean q)(mean u), which keeps the kinetic energy on the grid; 'plain': (mean q)^2/h, as own_cell.py
    # coarse: random numbers belong to every coarse-th cell, linear in between (the sum over the cells stays the same)
    hold = hold or 8 * npp // 400
    a = Arm(geo, N); arms = [0, 1] + [k for _ in range(pairs) for k in (0, 1)]; B = len(arms); dt = T1 / (2 * npp); dx = a.dx; Th = hold * dt
    lv = np.array([[LEV[design][b][k] for k in ('Si', 'So')] for b in (0, 1)])                                     # bit, gate
    seq = np.stack([lv[np.array(bits[k])] for k in arms])                                                           # row, slot, gate
    Gc = a.gc(contact); D = clock * a.clock * a.share * 2 * KS; assert form == 'V'
    th = O.TH1 / W * n * n; amp = np.array([0.0, 0.0] + [1.0] * (2 * pairs))[:, None]
    cF, cP, cI = math.sqrt(2 * th / (TAU * dx * Th)), math.sqrt(2 * th * NU0 / (TEE ** 2 * dx * Th)), np.sqrt(2 * th * Gc / (dx * Th))
    rng = np.random.default_rng(seed)

    def level(t):
        tl = t - TSET; k = int(min(max(math.floor((tl - 51.0) / SLOT), 0), NSL - 2)); x = min(max((tl - k * SLOT - 51.0) / 6.0, 0.0), 1.0)
        return k, 0.5 * (1 - math.cos(math.pi * x))
    # the two arms only differ in their bits: profiles per arm type, then spread over the rows
    pick = np.array(arms); cache = {}

    def prof(t):
        k, w = level(t)
        if w == 1.0:
            k, w = k + 1, 0.0
        if (k, w) not in cache:
            if len(cache) > 6:
                cache.clear()
            s = seq[:2, k] if w == 0 else seq[:2, k] + w * (seq[:2, k + 1] - seq[:2, k])
            hc = 1 + s[:, :1] * a.wsi(a.xc) + s[:, 1:] * a.wso(a.xc); hf = 1 + s[:, :1] * a.wsi(a.xf) + s[:, 1:] * a.wso(a.xf)
            mk = np.sqrt(hc) * stiff(hc, a.xc, a.b0, a.b1)
            cache[(k, w)] = tuple(v[pick] for v in (hc, mk, 1 / (np.sqrt(hf) * dx), np.sqrt(1 / np.sqrt(hf)), np.sqrt(1 / np.sqrt(hc))))
        return cache[(k, w)]

    def normal(k):
        if coarse == 1:
            return rng.standard_normal((B, k))
        m = k // coarse + 2; g = rng.standard_normal((B, m)) / math.sqrt(coarse); x = (np.arange(k) + 0.5) / coarse; i = x.astype(int); w = x - i
        return g[:, i] * (1 - w) + g[:, i + 1] * w
    q = np.zeros((B, N + 1)); u = np.zeros((B, N + 1)); xF, xP, xI = np.zeros((B, N - 1)), np.zeros((B, N)), np.zeros((B, N))

    def rhs(t, h, qi, P):
        hc, mk, imf, _, _ = prof(t); c = window(t - TSET) * math.sin(W0 * t); ph = mk * (h - hc) - c * D
        q[:, 1:-1] = qi; hf = 0.5 * (h[:, 1:] + h[:, :-1]); u[:, 1:-1] = qi / hf
        m = 0.5 * (q[:, 1:] + q[:, :-1]); F = (m * 0.5 * (u[:, 1:] + u[:, :-1]) if flux == 'energy' else m * m / h) - P
        return -(q[:, 1:] - q[:, :-1]) / dx - Gc * ph + xI, -hf * imf * (ph[:, 1:] - ph[:, :-1]) - (F[:, 1:] - F[:, :-1]) / dx - qi / TAU + xF, (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE + xP

    h = prof(0.0)[0].copy(); qi = np.zeros((B, N - 1)); P = np.zeros((B, N)); umax = np.zeros(B); hmin = np.full(B, 9.0); dead = np.zeros(B, bool); dead_t = np.full(B, np.inf)
    ns = int(math.ceil((TSET + NSL * SLOT + 1) / dt)); dec = max(1, npp // 100)
    tr = np.array([TSET + j * SLOT + e for e in ENDS for j in range(NSL)]); S1 = np.zeros((len(tr), 2, B), complex); S0 = np.zeros((len(tr), 2, B)); E1 = np.zeros(len(tr), complex); cnt = np.zeros(len(tr), int)
    t0 = time.time()
    for i in range(ns):
        t = i * dt
        if i % hold == 0 and n > 0:
            _, _, _, rf, rc = prof(t); hf = 0.5 * (h[:, 1:] + h[:, :-1])
            xF[:] = cF * amp * normal(N - 1) * np.sqrt(np.maximum(hf, 0)) * rf; xP[:] = cP * amp * normal(N) * np.sqrt(np.maximum(h, 0)) * rc; xI[:] = cI * amp * normal(N)
        if i % dec == 0:
            k = np.nonzero((t >= tr - T1 - 1e-9) & (t < tr - 1e-9))[0]
            if len(k):
                hc, mk, _, _, _ = prof(t); V = mk * (h - hc) - window(t - TSET) * math.sin(W0 * t) * D - P / np.sqrt(hc)
                y = np.stack([(9 * V[:, -1] - V[:, -2]) / 8, (9 * V[:, 0] - V[:, 1]) / 8]); e = np.exp(-1j * W0 * t); S1[k] += e * y; S0[k] += y; E1[k] += e; cnt[k] += 1
            umax = np.maximum(umax, np.where(dead, 0, np.abs(qi / (0.5 * (h[:, 1:] + h[:, :-1]))).max(1))); lo = h.min(1); hmin = np.minimum(hmin, np.where(dead, 9, lo))
            new = ~dead & (lo < 0.02)                                                                                # a row whose density comes near zero has failed; it is set back to rest and not read again
            if new.any():
                dead |= new; dead_t[new] = t; amp[new] = 0
            if dead.any():
                h[dead] = prof(t)[0][dead]; qi[dead] = 0; P[dead] = 0; xF[dead] = 0; xP[dead] = 0; xI[dead] = 0
        a1 = rhs(t, h, qi, P); a2 = rhs(t + dt / 2, h + dt / 2 * a1[0], qi + dt / 2 * a1[1], P + dt / 2 * a1[2])
        a3 = rhs(t + dt / 2, h + dt / 2 * a2[0], qi + dt / 2 * a2[1], P + dt / 2 * a2[2]); a4 = rhs(t + dt, h + dt * a3[0], qi + dt * a3[1], P + dt * a3[2])
        h = h + dt / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]); qi = qi + dt / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]); P = P + dt / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
    Z = 2j * (S1 - S0 / cnt[:, None, None] * E1[:, None, None]) / cnt[:, None, None]; Z = np.moveaxis(Z.reshape(5, NSL, 2, B), 3, 0)
    s = 1j * W0; hw = 1 + seq[:, :NSL, 1]; Kw = stiff(hw, np.full(hw.shape, a.l), a.b0, a.b1); den = np.sqrt(hw) * (Kw + NU0 / (1 + s * TEE) * s)
    ZZ = (Z[..., 0] - Z[..., 1]) / 2 / den[:, None]; ends = np.array(tr).reshape(5, NSL)
    ZZ = np.where(ends[None] > dead_t[:, None, None], np.nan + 1j * np.nan, ZZ)
    return dict(Z=ZZ, umax=umax, hmin=hmin, dead=dead, dead_t=dead_t, arms=np.array(arms), seconds=time.time() - t0)


if __name__ == '__main__':
    geo, design, contact, clock, N, npp, pairs, n, seed, out = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), float(sys.argv[8]), int(sys.argv[9]), sys.argv[10]
    r = run(geo, design, contact, clock, N, npp, pairs, n, seed); np.savez(out, **r)
    print(design, contact, clock, 'cells', N, 'steps', npp, 'pairs', pairs, 'noise', n, 'seconds %.0f' % r['seconds'], 'failed', int(r['dead'].sum()), 'umax noise-free %.4f' % r['umax'][:2].max(), 'with noise %.4f' % r['umax'][2:].max(), 'hmin %.3f' % r['hmin'][2:].min())
