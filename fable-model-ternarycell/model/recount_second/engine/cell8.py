# -*- coding: utf-8 -*-
"""Part VIII, lane second: Part VII's second code on the processor, with a clock factor per slot (PLAN8.md, 1.1) and arms of another length (1.4).

The scheme is that of cell4.py (unchanged copy of Part VII's round 3): law G, mirrored cell with the side contact, thermal noise smoothed over 15 nm, strip read; Richtmyer's two steps, 518 cells, 1,751 steps per half
carrier period, the same random numbers at the same times.  cell4.py's array version needs 27 to 130 s per arm row here, so this file writes the same formulas once more, for speed:

  - class Tile: numpy and BLAS (y += a x) on flat arrays [cell][row] with one ghost cell at each end; one thread; double ("f8") or single ("f4") precision;
  - the variables are scaled so that most constants drop out.  With v = sqrt(2) v_F, r = dt/dx:
        cells   h;  w = p / v;   t = w^2, R = sqrt(t + sqrt(t^2 + h^2)), u' = w/R  (u = v u')               (the closure of law G without a factor)
        faces   H2 = 2 h*;  y = p*/v_F;  t = y^2, R2 = sqrt(t + sqrt(t^2 + H2^2)), u* = v y/R2
        stress  s = P / (kk v),  kk = dt nu0 / (2 dx tau_ee)
  - the clock: V(x, t) = g[slot] a(t) V(x) with the row's own profile V(x) (kind P or N, amplitude inside); the factor g of a slot acts from the first group of 8 steps that begins in the slot (the burst is zero there);
  - the largest speed and the lowest density are taken at every `ext`-th step (cell4.py: every step); in addition the lowest density of all rows together is looked at in every step, and if it is below 0.1 every row's.

class Ref8: cell4.Cell3 itself (PyTorch) with the clock factor, for tests of Tile.
Subagent "second" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import math
import os
import sys
import time

for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np
import torch
from scipy.linalg import blas

import cell4 as C
from cell4 import BLK, KV, NU0, PK, SLOT, TEE, VF, VF2, K_of

LENGTHS, STRIP, SLIT, LC, GC0 = (240.0, 60.0, 85.0), 60.0, 10.0, 160.0, 0.5279       # A85S (PLAN3.md, 1.4): inner S gate / gap / outer S gate; strip, slit; length and conductance of the contact
NCELL = C.cells_for(LENGTHS)                                                          # 518
RT2 = math.sqrt(2.0)


def geometry(eps=0.0, times=1):
    """the arm A85S with every length along the arm times (1 + eps) (PLAN8.md, 1.4); the same number of cells, edges of 10 nm"""
    k = 1.0 + eps
    return C.mirror(NCELL * times, tuple(k * x for x in LENGTHS), strip=k * STRIP, slit=k * SLIT)


def model_row(levels, clock, kind, tau, width_um=None, seed=None, eps=0.0):
    """cell4.row for one arm: levels {gate: [per slot]}; kind P: TL = -clock, TR = +clock, kind N: TL = +clock, TR = -clock.  The contact of a longer arm is longer, so its conductance goes with (1 + eps)"""
    s = {"P": 1.0, "N": -1.0}[kind]
    return C.row(levels, [("TL", 1, -s * clock), ("TR", 1, s * clock)] if clock else (), "V", law="G", tau=tau, gc=GC0 * (1.0 + eps), lc=LC * (1.0 + eps), kappa=0.45, carry=True, W=width_um, seed=seed, sigma=15.0)


def slot_of_group(ngroup, dt, nslot):
    """slot whose clock factor acts in each group of 8 steps"""
    return np.minimum((np.arange(ngroup) * PK * dt // SLOT).astype(int), nslot - 1)


class Ref8(C.Cell3):
    """cell4.Cell3 with the clock factor g [row][slot]"""

    def __init__(self, geo, rows, g, nslot=None, m=None):
        self.g = torch.tensor(np.asarray(g, float), dtype=torch.float64); self.now = 0; super().__init__(geo, rows, "cpu", m, nslot)

    def _coef(self, kp, ki, e):
        super()._coef(kp, ki, e); f = self.g[:, self.now][:, None]; c = self.c; c["Vx"] = [v * f for v in c["Vx"]]; c["Vf"] = [v * f for v in c["Vf"]]; c["F"] = [v * f for v in c["F"]]

    def run(self, tend):
        nb = int(math.ceil(tend / (BLK * self.dt))); s, (kp, ki, ee) = self.T.times(nb); q = BLK // PK; names = self.geo.names(); o = {k: np.zeros((nb, self.B)) for k in names}; noise = self.T.noise; tic = time.time(); last = None; sl = slot_of_group(nb * q, self.dt, self.g.shape[1])
        for ib in range(nb):
            self.um = torch.zeros_like(self.um); self.low = torch.full_like(self.low, math.inf); Y = [0.0] * 8
            for j in range(q):
                i = ib * q + j; now = (int(kp[i]), int(ki[i]), float(ee[i]), int(sl[i]))
                if now != last:
                    self.now = now[3]; self._coef(*now[:3]); last = now; self._ghosts()
                if noise:
                    self._draw(j == 0)
                for k in range(i * PK, (i + 1) * PK):
                    self.step(s[:, 2 * k], s[:, 2 * k + 1], noise)
                y = self.sample(s[:, 2 * k + 2], s[:, 2 * k + 3]); Y = [p + v / q for p, v in zip(Y, y)]
            for k, v in zip(names, [y[0], Y[0], y[1], Y[1], self.h[:, 0], self.h[:, -1], self.h[:, 0], self.um, self.low, self.h.sum(1) * self.geo.dx] + Y[2:] + [self.ium, self.ilow]):
                o[k][ib] = v.cpu().numpy()
        return dict(o, t=(np.arange(nb) + 1) * BLK * self.dt, dt=self.dt, seconds=time.time() - tic, nsteps=nb * BLK, state=self.state())


# ------------------------------------------------------------------------------------------------ random numbers
class Lanes:
    """the generator of cell4.normals (xorshift64*, one state per lane and row, Box and Muller) with the lanes in the first index and without new memory in every call"""

    def __init__(self, first, D, lo, hi):
        self.X = np.ascontiguousarray(first).astype(np.int64).view(np.uint64).copy(); s = self.X.shape; self.o = np.empty_like(self.X); w = self.o.view(np.uint32).reshape(s + (2,)); assert sys.byteorder == "little"; self.hi32, self.lo32 = w[..., 1], w[..., 0]
        self.a = [np.zeros(s, D) for _ in range(4)]; self.t = [torch.from_numpy(x) for x in self.a]; self.cut = slice(lo, hi); self.k = [np.array(x, np.uint64) for x in (12, 25, 27, C.MUL)]

    def advance(self):
        X, o, k = self.X, self.o, self.k; np.right_shift(X, k[0], o); np.bitwise_xor(X, o, X); np.left_shift(X, k[1], o); np.bitwise_xor(X, o, X); np.right_shift(X, k[2], o); np.bitwise_xor(X, o, X); np.multiply(X, k[3], o)

    def pair(self, part=slice(None), second=True):
        """two independent normal numbers per lane, in a[2] and a[3] (only the first, for the lanes of `part`, if second is False)"""
        self.advance(); u, v, c, s = (x[part] for x in self.a); tu, tv, tc, ts = (x[part] for x in self.t); np.copyto(u, self.hi32[part], casting="unsafe"); np.copyto(v, self.lo32[part], casting="unsafe")
        for x in (u, v):
            np.add(x, 0.5, x); np.divide(x, 4294967296.0, x)
        torch.log(tu, out=tu); np.multiply(u, -2.0, u); np.sqrt(u, u); np.multiply(v, 2 * math.pi, v); torch.cos(tv, out=tc); np.multiply(c, u, c)
        if second:
            torch.sin(tv, out=ts); np.multiply(s, u, s)


class Tile:
    """B arm rows of one geometry and one friction time, side by side"""

    def __init__(self, geo, rows, g, nslot, dtype="f8", m=None, ext=PK, block=40):
        tb = self.T = C.Tables(geo, rows, m, nslot); self.geo, self.ext, self.dt = geo, int(ext), tb.dt; assert geo.mirror and geo.nstrip and tb.law == "G" and tb.use == [0] and len(set(tb.tau)) == 1 and set(tb.env) == {"slot"} and tb.shunt and PK % self.ext == 0
        B, n = self.B, self.n = tb.B, tb.n; self.nslot = nslot; self.g = np.asarray(g, float); assert self.g.shape == (B, nslot); self.D = D = np.dtype(dtype); self.axpy = blas.daxpy if D == np.float64 else blas.saxpy
        self.L = tb.L; self.gS, self.gG = geo.stack.gS, geo.stack.gG; self.fg, self.ff = geo.f[:, None], geo.ff[:, None]; self.Gc = tb.G.T; self.tau = float(tb.tau[0]); self.i0, self.i1 = tb.i0, tb.i1; assert np.all(tb.cy == 1.0)
        self.Vc, self.Vf = tb.GV[0].T, tb.GVf[0].T                                          # clock's profile of every row, cells and faces
        dt, dx = tb.dt, geo.dx; r = self.r = dt / dx; self.kk = 0.5 * dt * KV / dx; self.v = RT2 * VF; self.cm0 = 1.0 - dt / TEE
        self.cd, self.cq, self.e1, self.e2 = r * self.v, r * VF / RT2, 0.5 * r * VF, 0.5 * r * VF
        self.ca, self.cf = (1.0 - 0.5 * dt / self.tau) / RT2, 0.5 * dt / self.tau / RT2      # friction outside the contact
        z = lambda k: np.zeros(k * B, D); nc, nf = n + 2, n + 1
        self.h, self.w, self.u, self.q, self.b = (z(nc) for _ in range(5)); self.s, self.sn = z(nf), z(nf); self.H2, self.y, self.vv, self.f = (z(nf) for _ in range(4)); self.t, self.R, self.z = (z(nc) for _ in range(3)); self.S, self.d = z(n), z(n)
        self.E1 = z(nc); self.E2, self.ch2, self.y0, self.y1, self.ns = (z(nf) for _ in range(5)); self.w0, self.nw, self.w1, self.cm = (z(n) for _ in range(4)); self.k = k = self.i1 - self.i0
        self.dcA = z(k + 1); self.dcF, self.cG, self.g0, self.g1, self.nh, self.o2, self.o3 = (z(k) for _ in range(7)); self.o1 = z(k + 1); self.noise = tb.noise; self.cnf, self.cns, self.cnh = z(n), z(nf), z(k)
        st = tb.first(); self.last = None; self.coef(0, 0, 0.0); self.clock(0); self.h2 = self.h.reshape(nc, B); self.w2 = self.w.reshape(nc, B); self.h2[1:-1] = st[:, 0, :n].T; self.w2[1:-1] = st[:, 1, :n].T / self.v; self.s.reshape(nf, B)[:] = st[:, 2].T / (self.kk * self.v); self.refresh()
        if self.noise:
            E = tb.E; wt = np.concatenate([tb.w[:0:-1], tb.w]); nb = int(block); self.gen = Lanes(tb.lan.T, D, self.i0, self.i1 + 2 * E); big = np.zeros((nb, nb + 2 * E), D)      # smoothing: a band matrix (faces <- lanes), done in blocks of nb faces
            for i in range(nb):
                big[i, i:i + 2 * E + 1] = wt
            self.zo = [np.zeros((n + 1, B), D) for _ in range(2)] + [np.zeros((self.i1 - self.i0, B), D)]; self.jobs = []
            for j, (src, off, m) in enumerate(((2, 0, n + 1), (3, 0, n + 1), (2, self.i0, self.i1 - self.i0))):                       # which array of the generator, first face, number of faces
                a, o = self.gen.t[src], torch.from_numpy(self.zo[j]); self.jobs.append([(torch.from_numpy(big[:min(nb, m - f), :min(nb, m - f) + 2 * E].copy()), a[off + f:off + f + min(nb, m - f) + 2 * E], o[f:f + min(nb, m - f)]) for f in range(0, m, nb)])
            self.zf = [x.reshape(-1) for x in self.zo]; self.zc = self.zf[0][:n * B]; self.rt = np.zeros((n + 1) * B, D); self.rtc = self.rt[:n * B]

    # ---- everything that depends on the slow levels alone
    def coef(self, kp, ki, e):
        B, n, dt, r, v = self.B, self.n, self.dt, self.r, self.v; tb = self.T; lev = self.L[:, :, kp] + (self.L[:, :, ki] - self.L[:, :, kp]) * e; ext = lambda x: np.concatenate([x[:1], x, x[-1:]]); av = lambda x: 0.5 * (x[1:] + x[:-1])
        Hs = 1.0 + (lev @ tb.WG).T; a, b = K_of(Hs, self.gS), K_of(Hs, self.gG); K = a + (b - a) * self.fg; m = np.sqrt(Hs); mK = m * K; rate = 1.0 / self.tau + tb.kap[0] * self.Gc * VF2 / (2 * m); fr = dt * rate; frf = av(ext(fr))
        hf = 1.0 + (lev @ tb.WGf).T; a, b = K_of(hf, self.gS), K_of(hf, self.gG); kf = a + (b - a) * self.ff; mf = np.sqrt(hf); mKf = mf * kf; Es, Ef = mK - VF2 / (2 * m), mKf - VF2 / (2 * mf); B0, Bf = -VF2 * m - Es * Hs, -VF2 * mf - Ef * hf
        put = lambda dst, x: np.copyto(dst.reshape(x.shape), x, casting="same_kind"); y0 = np.zeros((n + 1, B)); y0[1:-1] = -(0.5 * r / VF) * (B0[1:] - B0[:-1])
        put(self.E1, (0.5 * r / VF) * ext(Es)); put(self.E2, r / (2 * v) * Ef); put(self.ch2, 2 * (hf - av(ext(Hs)))); put(self.y0, y0); put(self.w0, -(r / v) * (Bf[1:] - Bf[:-1])); put(self.cm, 4 * r * self.kk * m)
        i0, i1 = self.i0, self.i1; put(self.dcA, ((1.0 - 0.5 * frf) / RT2 - self.ca)[i0:i1 + 1]); put(self.dcF, ((fr / (2 * RT2) - self.cf) / RT2)[i0:i1]); put(self.cG, (-0.5 * dt * self.Gc * v / r)[i0:i1]); put(self.g0, ((r / v) * (Bf[1:] + Bf[:-1]))[i0:i1])
        k = self.geo.nstrip; ws = self.geo.ws; self.hsR, self.hsL = ws @ Hs[:-k - 1:-1], ws @ Hs[:k]
        if self.noise:                                                       # strengths of the random increments, without the factors that follow the density: 1/sqrt(h) (force), sqrt(H2) (stress)
            gn = 2 * tb.th * dt / (self.geo.dx * PK); cs = np.sqrt(gn * NU0 / TEE ** 2 * 0.5 / np.sqrt(hf)) / (self.kk * v); cs[0] = 0.0; cs[-1] = 0.0; put(self.cnf, np.sqrt(gn * rate * m) / v); put(self.cns, cs); put(self.cnh, np.sqrt(gn * self.Gc[i0:i1]))
        else:
            self.nw[:] = self.w0

    def clock(self, slot):
        """the clock's force with the factor of the slot"""
        r, v, g = self.r, self.v, self.g[:, slot]; Vc, Vf = self.Vc * g, self.Vf * g; y1 = np.zeros((self.n + 1, self.B)); y1[1:-1] = (0.5 * r / VF) * (Vc[1:] - Vc[:-1]); put = lambda dst, x: np.copyto(dst.reshape(x.shape), x, casting="same_kind")
        put(self.y1, y1); put(self.w1, (r / v) * (Vf[1:] - Vf[:-1])); put(self.g1, ((r / v) * (Vf[1:] + Vf[:-1]))[self.i0:self.i1])

    def refresh(self):
        """ghost cells and everything that follows from h, w (needed after a change of the coefficients)"""
        B, h, w, t, R, z = self.B, self.h, self.w, self.t, self.R, self.z; h[:B] = h[B:2 * B]; h[-B:] = h[-2 * B:-B]; w[:B] = -w[B:2 * B]; w[-B:] = -w[-2 * B:-B]
        np.square(w, t); np.square(t, R); np.square(h, z); R += z; np.sqrt(R, R); R += t; np.sqrt(R, R); np.divide(w, R, self.u); np.multiply(h, self.u, self.q); np.multiply(self.E1, h, self.b); self.axpy(R, self.b, a=self.e1); np.add(h[B:], h[:-B], self.H2)

    def draw(self):
        """random increments per step for the next 8 steps: force on the cells (with the constant force w0), stress on the inner faces, current of the contact"""
        mm = torch.mm; zc, zs, zn = self.zc, self.zf[1], self.zf[2]; self.gen.pair()
        for a, x, o in self.jobs[0] + self.jobs[1]:
            mm(a, x, out=o)
        self.gen.pair(self.gen.cut, False)
        for a, x, o in self.jobs[2]:
            mm(a, x, out=o)
        np.sqrt(self.h[self.B:-self.B], self.rtc); np.divide(zc, self.rtc, zc); np.multiply(zc, self.cnf, zc); np.add(self.w0, zc, self.nw)
        np.sqrt(self.H2, self.rt); np.multiply(zs, self.rt, zs); np.multiply(zs, self.cns, self.ns); np.multiply(zn, self.cnh, self.nh)

    def run(self, tend, log=None):
        T, B, n, dt, D, axpy = self.T, self.B, self.n, self.dt, self.D, self.axpy; nb = int(math.ceil(tend / (BLK * dt))); q4 = BLK // PK; s_, (kp, ki, ee) = T.times(nb); A1 = s_[0][1::2].tolist(); sl = slot_of_group(nb * q4, dt, self.nslot); same = [bool(np.all(self.L[:, :, a] == self.L[:, :, b])) for a, b in zip(range(self.nslot), range(1, self.nslot + 1))]
        key = np.zeros(self.nslot + 1, int)                                                 # slots with the same levels in every row share a number
        for a in range(self.nslot):
            key[a + 1] = key[a] if same[a] else key[a] + 1
        sq, sqrt, add, sub, mul, div, mx, mn, neg, maxi = np.square, np.sqrt, np.add, np.subtract, np.multiply, np.divide, np.maximum.reduce, np.minimum.reduce, np.negative, np.maximum
        h, w, u, q, b, H2, y, v, f, S, d = self.h, self.w, self.u, self.q, self.b, self.H2, self.y, self.vv, self.f, self.S, self.d; mf = (n + 1) * B; tC, RC, zC = self.t, self.R, self.z; tF, RF, zF = tC[:mf], RC[:mf], zC[:mf]
        qL, qR, bL, bR, wL, wR, uL, uR, hL, hR = q[:-B], q[B:], b[:-B], b[B:], w[:-B], w[B:], u[:-B], u[B:], h[:-B], h[B:]; wi, hi = w[B:-B], h[B:-B]; yL, yR, fL, fR, vL, vR, HL, HR = y[:-B], y[B:], f[:-B], f[B:], v[:-B], v[B:], H2[:-B], H2[B:]
        h0, h1, hn, hm, w0, w1_, wn, wm = h[:B], h[B:2 * B], h[-B:], h[-2 * B:-B], w[:B], w[B:2 * B], w[-B:], w[-2 * B:-B]
        i0, i1 = self.i0 * B, self.i1 * B; wLr, wRr, yr = wL[i0:i1 + B], wR[i0:i1 + B], y[i0:i1 + B]; yLr, yRr, fLr, fRr, Sr, wr, hr = yL[i0:i1], yR[i0:i1], fL[i0:i1], fR[i0:i1], S[i0:i1], wi[i0:i1], hi[i0:i1]; o1, o1c, o2, o3 = self.o1, self.o1[:i1 - i0], self.o2, self.o3
        E1, E2, ch2, y0, y1, nw, w1, cm, ns, dcA, dcF, cG, g0, g1, nh = self.E1, self.E2, self.ch2, self.y0, self.y1, self.nw, self.w1, self.cm, self.ns, self.dcA, self.dcF, self.cG, self.g0, self.g1, self.nh; cd, cq, ca, cf, e1, e2, cm0 = self.cd, self.cq, self.ca, self.cf, self.e1, self.e2, self.cm0
        s, sn = self.s, self.sn; sL, sR, snL, snR = s[:-B], s[B:], sn[:-B], sn[B:]; zero = np.zeros((), D); noise, ext, vel = self.noise, self.ext, self.v; k = self.geo.nstrip; ws = self.geo.ws; h2, u2 = self.h2[1:-1], u.reshape(n + 2, B)[1:-1]
        out ={k_: np.zeros((nb, B)) for k_ in ("sr", "sl", "umax", "low")}; tic = time.time(); last, lslot = None, -1; flat = np.inf
        for ib in range(nb):
            um, lo = np.zeros(B), np.full(B, np.inf); YR, YL = np.zeros(B), np.zeros(B)
            for j in range(q4):
                i = ib * q4 + j; a, c, e = int(kp[i]), int(ki[i]), float(ee[i]); now = (key[a],) if key[a] == key[c] else (a, c, e)
                if now != last:
                    if last is not None:
                        self.coef(a, c, e)
                        self.refresh()
                    last = now
                if sl[i] != lslot:
                    lslot = sl[i]; self.clock(lslot)
                if noise:
                    self.draw()
                for st in range(i * PK, (i + 1) * PK):
                    a1 = A1[st]
                    # ---- faces at the middle of the step: density (twice), momentum, closure
                    axpy(qR, H2, a=-cd); axpy(qL, H2, a=cd); axpy(ch2, H2)
                    sub(bL, bR, y); axpy(wL, y, a=ca); axpy(wR, y, a=ca); axpy(y0, y)
                    if a1:
                        axpy(y1, y, a=a1)
                    add(wLr, wRr, o1); mul(o1, dcA, o1); axpy(o1, yr)
                    sq(y, tF); sq(tF, RF); sq(H2, zF); axpy(zF, RF); sqrt(RF, RF); axpy(tF, RF); sqrt(RF, RF); div(y, RF, v); mul(v, H2, v); mul(E2, H2, f); axpy(RF, f, a=e2)
                    # ---- momentum of the cells
                    axpy(fL, wi); axpy(fR, wi, a=-1.0); axpy(yL, wi, a=-cf); axpy(yR, wi, a=-cf); axpy(nw, wi)
                    if a1:
                        axpy(w1, wi, a=a1)
                    add(HL, HR, S); sub(sR, sL, d); mul(d, cm, d); div(d, S, d); axpy(d, wi)
                    # ---- side contact: current, and what it does to the momentum
                    add(yLr, yRr, o1c); add(fLr, fRr, o2); axpy(g0, o2)
                    if a1:
                        axpy(g1, o2, a=-a1)
                    mul(o2, cG, o2); maxi(o2, zero, o3); div(o3, Sr, o3); axpy(dcF, o3); mul(o3, o1c, o3); axpy(o3, wr, a=-RT2)
                    # ---- density of the cells
                    axpy(vR, hi, a=-cq); axpy(vL, hi, a=cq)
                    if noise:
                        axpy(nh, o2)
                    axpy(o2, hr); h0[:] = h1; hn[:] = hm; neg(w1_, w0); neg(wm, wn)
                    # ---- closure of the cells, stress on the faces
                    sq(w, tC); sq(tC, RC); sq(h, zC); axpy(zC, RC); sqrt(RC, RC); axpy(tC, RC); sqrt(RC, RC); div(w, RC, u); mul(h, u, q); mul(E1, h, b); axpy(RC, b, a=e1)
                    add(hL, hR, H2); sub(uR, uL, sn); mul(sn, H2, sn); axpy(s, sn, a=cm0)
                    if noise:
                        axpy(ns, sn)
                    s, sn, sL, sR, snL, snR = sn, s, snL, snR, sL, sR
                    flat = mn(hi)
                    if not flat > 0.1:                                                      # also true for a number that is not finite
                        lo = np.fmin(lo, np.where(np.isfinite(h2).all(0), h2.min(0), -1.0))
                    elif ext < PK and (st + 1) % ext == 0:
                        lo = np.minimum(lo, mn(h2, axis=0)); um = np.maximum(um, np.maximum(mx(u2, axis=0), -mn(u2, axis=0)))
                lo = np.fmin(lo, mn(h2, axis=0)); um = np.fmax(um, np.maximum(mx(u2, axis=0), -mn(u2, axis=0))); YR += ws @ h2[:-k - 1:-1].astype(float) - self.hsR; YL += ws @ h2[:k].astype(float) - self.hsL
            out["sr"][ib], out["sl"][ib], out["umax"][ib], out["low"][ib] = YR / q4, YL / q4, um * vel, lo
            if log and ib % max(1, nb // 10) == 0:
                log("   %3.0f %%, %.0f s" % (100.0 * ib / nb, time.time() - tic))
        self.s, self.sn = s, sn
        return dict(out, t=(np.arange(nb) + 1) * BLK * dt, dt=dt, seconds=time.time() - tic, nsteps=nb * BLK)

    def state(self):
        """[row][h, p, P] as cell4.Cell3.state()"""
        o = np.zeros((self.B, 3, self.n + 1)); o[:, 0, :-1] = self.h2[1:-1].T; o[:, 1, :-1] = self.w2[1:-1].T * self.v; o[:, 2] = self.s.reshape(self.n + 1, self.B).T.astype(float) * self.kk * self.v; return o


# ------------------------------------------------------------------------------------------------ reading
def strip_reads(res, nslot, ends):
    """[row][slot][read end][right, left]: phasors at the carrier of the mean of h - h_s over the strips, over one carrier period before each read end (cell4.phasor, read "strip")"""
    class N:
        nl = nslot
    B = res["sr"].shape[1]; out = np.full((B, nslot, len(ends), 2), np.nan, complex)
    for s in range(nslot):
        for j, e in enumerate(ends):
            b = s * SLOT + e
            if b <= res["t"][-1] + 1e-9:
                out[:, s, j] = C.phasor(res, N, "strip", b - C.T0, b, s)
    return out


def lost_at(res):
    """[row]: end of the first block in which a density reached zero or a number was not finite; inf if there is none"""
    bad = ~(res["low"] > 0)
    for k in ("sr", "sl", "umax"):
        bad |= ~np.isfinite(res[k])
    return np.where(bad.any(0), res["t"][np.argmax(bad, 0)], np.inf)
