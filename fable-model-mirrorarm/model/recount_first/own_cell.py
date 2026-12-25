# A small program of my own for the mirrored arm, written from the plan's sections 1 to 4 and Part VI's MODEL.md (section 1), not from the driver's code.
# Staggered grid: h, P at cell centres, q at cell faces, q = 0 at the two walls; classical Runge-Kutta of 4th order in time.
#   dh/dt = - dq/dx - G_c phi,   phi = m K (h - h_ref)
#   dq/dt = - d(q^2/h - P)/dx - (h/m) dphi/dx - q/tau
#   dP/dt = (nu0 h d(q/h)/dx - P)/tau_ee
# run():   noise-free rows with switching bits.   rest_noise():  thermal noise of the read at rest from the linear equations (Lyapunov equation).
import math, json, sys, time
import numpy as np

LU, F0, TAU, NU0, TEE = 576.62, 0.247350, 3.4359, 0.01544, 0.3356
SLOT, TSET, NSL = 58.58, 150.0, 17
W0, T1 = 2 * math.pi * F0, 1 / F0
ENDS = (38.864, 42.864, 46.864, 50.864, 54.864)
EDGE = 10.0 / (2 * math.atanh(0.8))                                    # nm: 10 to 90 % over 10 nm
KS, KG, GS, GG = 0.361032, 0.430922, 2.335892654940178, 3.114523539920238
A_BITS = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]
B_BITS = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
LEN = {'M': (136.056, 85.290, 136.056), 'MC': (255.0, 50.0, 110.0)}
CON = {'none': (0.0, 0.0), 'c50': (0.1650, 50.0), 'c220': (0.7258, 220.0), 'c250': (0.8248, 250.0)}
LEV = {'M0': ({'Si': -0.2, 'So': 0.0}, {'Si': 0.4, 'So': 0.0}), 'MC1': ({'Si': -0.5, 'So': 1.0}, {'Si': 1.0, 'So': 0.1}), 'MC2': ({'Si': -0.3, 'So': 0.5}, {'Si': 0.5, 'So': 0.05})}
KBT = 1.380649e-23 * 353.0
MST = 1.054571817e-34 * math.sqrt(math.pi * 1e16) / 1e6
TH1 = KBT / (1e16 * LU * 1e-9 * 1e-6 * MST * (LU * 1e-9 / (F0 * 1e-12)) ** 2)      # W = 1 um


def stiff(hs, x_nm, b0, b1):
    """K at the shifted rest density (Part I's Eq. 1 at the local density)"""
    gap = (np.abs(x_nm) >= b0) & (np.abs(x_nm) < b1); k0, g0 = np.where(gap, KG, KS), np.where(gap, GG, GS)
    s2 = lambda g: (1 + g) ** 2 / (1 + 2 * g)
    return k0 * s2(g0 * np.sqrt(hs)) / s2(g0) / hs


class Arm:
    def __init__(self, geo, N):
        self.b0, self.b1, self.l = LEN[geo][0], LEN[geo][0] + LEN[geo][1], sum(LEN[geo])
        self.N, self.dx = N, 2 * self.l / LU / N
        self.xc = (-self.l + (np.arange(N) + 0.5) * 2 * self.l / N); self.xf = (-self.l + np.arange(1, N) * 2 * self.l / N)     # nm; interior faces
        up, dn = lambda x, c: 0.5 * (1 + np.tanh((x - c) / EDGE)), lambda x, c: 0.5 * (1 - np.tanh((x - c) / EDGE))
        self.wsi = lambda x: 0.5 * (1 - np.tanh((np.abs(x) - self.b0) / EDGE)); self.wso = lambda x: dn(x, -self.b1) + up(x, self.b1)
        gap = (np.abs(self.xc) >= self.b0) & (np.abs(self.xc) < self.b1); self.share = np.where(gap, 2 / 3, 0.5)
        self.clock = up(self.xc, 0.0) - dn(self.xc, 0.0)                # TR +, TL -

    def hs(self, si, so, x):
        return 1 + np.multiply.outer(np.asarray(si, float), self.wsi(x)) + np.multiply.outer(np.asarray(so, float), self.wso(x))

    def state(self, si, so):
        hc, hf = self.hs(si, so, self.xc), self.hs(si, so, self.xf)
        return hc, np.sqrt(hc) * stiff(hc, self.xc, self.b0, self.b1), np.sqrt(hf)

    def gc(self, name):
        g, l = CON[name]
        return np.zeros(self.N) if g == 0 else g * 0.5 * (np.tanh((self.xc + l / 2) / EDGE) - np.tanh((self.xc - l / 2) / EDGE)) / (l / LU)


def window(t):
    ph = np.mod(t, SLOT); on = 0.8 * SLOT
    if t < 0 or t >= NSL * SLOT or ph >= on:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * ph / 4)) if ph < 4 else 0.5 * (1 - math.cos(math.pi * (on - ph) / 4)) if ph > on - 4 else 1.0


def run(geo, rows, N, npp, tag='', slots=NSL, trace=None, keep=None):
    """rows: dict(design, contact, form, clock, bits); returns phasors (row, end, slot) of the arm's output with the read of part A, both ends, and the largest speed"""
    a = Arm(geo, N); B = len(rows); dt = T1 / (2 * npp); dx = a.dx
    lo = np.array([[LEV[r['design']][b][k] for b in (0, 1)] for r in rows for k in ('Si', 'So')]).reshape(B, 2, 2)      # row, gate, bit
    seq = np.array([[lo[i][:, b] for b in r['bits']] for i, r in enumerate(rows)])                                      # row, slot, gate
    Gc = np.array([a.gc(r['contact']) for r in rows]); amp = np.array([r['clock'] for r in rows])[:, None]
    isV = np.array([r['form'] == 'V' for r in rows])[:, None]
    DV = amp * a.clock * a.share * 2 * KS; DP = amp * a.clock

    def level(t):
        tl = t - TSET; k = int(min(max(math.floor((tl - 51.0) / SLOT), 0), slots - 2)); x = min(max((tl - k * SLOT - 51.0) / 6.0, 0.0), 1.0)
        w = 0.5 * (1 - math.cos(math.pi * x)); return k, w

    cache = {}

    def prof(t):
        k, w = level(t); key = (k, w)
        if w == 1.0:
            key = (k + 1, 0.0)
        if key not in cache:
            if len(cache) > 8:
                cache.clear()
            kk, ww = key; s = seq[:, kk] if ww == 0 else seq[:, kk] + ww * (seq[:, kk + 1] - seq[:, kk])
            hc = 1 + s[:, :1] * a.wsi(a.xc) + s[:, 1:] * a.wso(a.xc); hf = 1 + s[:, :1] * a.wsi(a.xf) + s[:, 1:] * a.wso(a.xf)
            mk = np.sqrt(hc) * stiff(hc, a.xc, a.b0, a.b1); cache[key] = (hc, mk, 1 / (np.sqrt(hf) * dx), np.where(isV, DV, DP * mk))
        return cache[key]

    def phi_of(t, h):
        hc, mk, imf, D = prof(t); return mk * (h - hc) - window(t - TSET) * math.sin(W0 * t) * D

    q = np.zeros((B, N + 1)); q0 = np.zeros((B, N + 1)); u = np.zeros((B, N + 1))

    def rhs(t, h, qi, P):
        hc, mk, imf, D = prof(t); ph = mk * (h - hc) - (window(t - TSET) * math.sin(W0 * t)) * D
        q[:, 1:-1] = qi; hf = 0.5 * (h[:, 1:] + h[:, :-1]); u[:, 1:-1] = qi / hf
        c = 0.5 * (q[:, 1:] + q[:, :-1]); F = c * c / h - P
        return -(q[:, 1:] - q[:, :-1]) / dx - Gc * ph, -hf * imf * (ph[:, 1:] - ph[:, :-1]) - (F[:, 1:] - F[:, :-1]) / dx - qi / TAU, (NU0 * h * (u[:, 1:] - u[:, :-1]) / dx - P) / TEE

    h = prof(0.0)[0].copy(); qi = np.zeros((B, N - 1)); P = np.zeros((B, N)); umax = np.zeros(B); hmin = np.full(B, 9.0)
    ns = int(math.ceil((TSET + slots * SLOT + 1) / dt)); dec = max(1, npp // 100)
    tr = np.array([TSET + j * SLOT + e for e in ENDS for j in range(slots)]); S1 = np.zeros((len(tr), 4, B), complex); S0 = np.zeros((len(tr), 4, B)); E1 = np.zeros(len(tr), complex); n = np.zeros(len(tr), int)
    t0 = time.time()
    for i in range(ns):
        t = i * dt
        if i % dec == 0:
            k = np.nonzero((t >= tr - T1 - 1e-9) & (t < tr - 1e-9))[0]
            if len(k):
                hc, mk, imf, D = prof(t); ph = phi_of(t, h); V = ph - P / np.sqrt(hc)                                    # (m/h_s) P = P/sqrt(h_s)
                y = np.stack([(9 * V[:, -1] - V[:, -2]) / 8, (9 * V[:, 0] - V[:, 1]) / 8, (3 * ph[:, -1] - ph[:, -2]) / 2 / mk[:, -1], (3 * ph[:, 0] - ph[:, 1]) / 2 / mk[:, 0]])
                e = np.exp(-1j * W0 * t); S1[k] += e * y; S0[k] += y; E1[k] += e; n[k] += 1
            if trace is not None:
                sp = np.abs(qi / (0.5 * (h[:, 1:] + h[:, :-1]))); trace.append((t, sp.max(1).copy(), a.xf[sp.argmax(1)]) + ((h[0].copy(), qi[0].copy(), P[0].copy()) if keep and keep[0] <= t - TSET <= keep[1] else ()))
            umax = np.maximum(umax, np.abs(qi / (0.5 * (h[:, 1:] + h[:, :-1]))).max(1)); hmin = np.minimum(hmin, h.min(1))
        a1 = rhs(t, h, qi, P); a2 = rhs(t + dt / 2, h + dt / 2 * a1[0], qi + dt / 2 * a1[1], P + dt / 2 * a1[2])
        a3 = rhs(t + dt / 2, h + dt / 2 * a2[0], qi + dt / 2 * a2[1], P + dt / 2 * a2[2]); a4 = rhs(t + dt, h + dt * a3[0], qi + dt * a3[1], P + dt * a3[2])
        h = h + dt / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0]); qi = qi + dt / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1]); P = P + dt / 6 * (a1[2] + 2 * a2[2] + 2 * a3[2] + a4[2])
        if not np.isfinite(h).all():
            raise SystemExit('numbers broke down at t = %.2f' % t)
    Z = 2j * (S1 - S0 / n[:, None, None] * E1[:, None, None]) / n[:, None, None]; Z = np.moveaxis(Z.reshape(5, slots, 4, B), 3, 0)      # row, end, slot, kind
    s = 1j * W0; nh = NU0 / (1 + s * TEE)
    hsw = 1 + seq[:, :slots, 1]; Kw = stiff(hsw, np.full(hsw.shape, a.l), a.b0, a.b1); den = np.sqrt(hsw) * (Kw + nh * s)                    # wall: level of the outer S gate
    ZR, ZL = Z[..., 0] / den[:, None], Z[..., 1] / den[:, None]
    return dict(Z=(ZR - ZL) / 2, ZR=ZR, ZL=ZL, Y=(Z[..., 2] - Z[..., 3]) / 2, umax=umax, hmin=hmin, seconds=time.time() - t0)


def rest_noise(geo, design, bit, contact, N, dense=200):
    """root mean square per quadrature of the read (W = 1 um): arm's output, right end alone, even part"""
    from scipy.linalg import solve_continuous_lyapunov, expm
    a = Arm(geo, N); l = LEV[design][bit]; hc, mk, mf = a.state(l['Si'], l['So']); hf = mf ** 2; dx = a.dx; G = a.gc(contact); M = 3 * N - 1
    ih, iq, ip = np.arange(N), N + np.arange(N - 1), 2 * N - 1 + np.arange(N); X = np.zeros((M, M))
    for i in range(N):
        if i < N - 1:
            X[ih[i], iq[i]] -= 1 / dx
        if i > 0:
            X[ih[i], iq[i - 1]] += 1 / dx
        X[ih[i], ih[i]] -= G[i] * mk[i]
        if i < N - 1:
            X[ip[i], iq[i]] += NU0 * hc[i] / hf[i] / dx / TEE
        if i > 0:
            X[ip[i], iq[i - 1]] -= NU0 * hc[i] / hf[i - 1] / dx / TEE
        X[ip[i], ip[i]] -= 1 / TEE
    for i in range(N - 1):
        c = hf[i] / mf[i] / dx; X[iq[i], ih[i + 1]] -= c * mk[i + 1]; X[iq[i], ih[i]] += c * mk[i]; X[iq[i], ip[i + 1]] += 1 / dx; X[iq[i], ip[i]] -= 1 / dx; X[iq[i], iq[i]] -= 1 / TAU
    Q = np.zeros(M); Q[ih] = 2 * TH1 * G / dx; Q[iq] = 2 * TH1 * hf / mf / TAU / dx; Q[ip] = 2 * TH1 * NU0 * np.sqrt(hc) / TEE ** 2 / dx       # h_s/m = sqrt(h_s)
    C = solve_continuous_lyapunov(X, -np.diag(Q))
    def v(i, j):
        c = np.zeros(M); c[ih[i]] += 9 / 8 * mk[i]; c[ip[i]] -= 9 / 8 / math.sqrt(hc[i]); c[ih[j]] -= mk[j] / 8; c[ip[j]] += 1 / 8 / math.sqrt(hc[j]); return c
    R, L = v(N - 1, N - 2), v(0, 1); s = 1j * W0; den = abs(math.sqrt(hc[-1]) * (mk[-1] / math.sqrt(hc[-1]) + NU0 / (1 + s * TEE) * s))
    dt = T1 / dense; Mx = expm(X * dt); out = []
    for c in ((R - L) / 2, R, (R + L) / 2):
        w = C @ c; r = np.zeros(dense)
        for k in range(dense):
            r[k] = c @ w; w = Mx @ w
        k = np.arange(1, dense); s2 = 4 / dense ** 2 * (dense * r[0] + 2 * np.sum((dense - k) * r[1:] * np.cos(W0 * k * dt)))
        out.append(math.sqrt(s2 / 2) / den)
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'rest':
        res = {}
        print('thermal noise of the read at rest, W = 1 um, per quadrature: arm output, right end alone, even part of the two ends (theta %.6e)' % TH1)
        for g, d, c in (('M', 'M0', 'none'), ('M', 'M0', 'c50'), ('M', 'M0', 'c220'), ('MC', 'MC1', 'c250'), ('MC', 'MC2', 'c250')):
            for b in (0, 1):
                for N in ((198, 396) if g == 'M' else (230, 460)):
                    r = rest_noise(g, d, b, c, N); res['%s %s bit%d %d' % (d, c, b, N)] = r
                    print('%-4s %-5s bit %d  %3d cells: %.6f %.6f %.6f' % ((d, c, b, N) + tuple(r)), flush=True)
        json.dump(res, open(sys.argv[2], 'w'), indent=1)
