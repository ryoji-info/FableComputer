# -*- coding: utf-8 -*-
"""g_leap8.py (lane design, second sitting, 27 December 2026): leap8.py on the graphics card.
The same model, grid and leapfrog step as leap8.py (the first sitting's row program, itself Part VII's leap.py): every line of its time loop is written once more in ONE CUDA program that does a whole piece of the time loop for one arm row in one
block of threads (one thread per cell); the profiles of the arms come from the first sitting's own classes (leap8.to_core, core3.Cells3, core3.strip_weights).  Number format: 64 bit (real='double') or 32 bit (real='float').
Noise: the same random fields as leap8.py (standard normal numbers on a grid of 9 nm, smoothed with 15 nm, held over 2 steps, the same three amplitudes).  The normal numbers come from a counter generator (Philox 4x32-10 and Box-Muller) with the key (k0, k1) of the row
and the counter (refresh number, call number), so an arm row gives the same numbers in any batch.  For the test against leap8.py on the processor the raw numbers can be handed in (rawfun).
In 64-bit runs the random fields themselves are made in 32 bit (nreal='float') unless raw numbers are handed in; the fluid is in 64 bit.

run(rows, ...) takes the rows of leap8.row() (with an optional entry 'key': two 32-bit numbers) and gives what run8 gives: y [row, slot, read] complex, umax, hmin [row, slot], dead, npp, dt, seconds, steps."""
import ctypes as C
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import g_cuda                                                                      # noqa
from leap8 import (CLK, CMAX, EDGE, H, L, LU, NU0, PHASE0, READS3, SHARE, SLOT, SM, SREF, T0, TC, TEE, TW, VF2, W0, row, theta_of, to_core, window)      # noqa
from core3 import Cells3, strip_weights                                             # noqa

SRC = r"""
typedef REAL real;
typedef NREAL nreal;
#define HALF ((real)0.5)
#define TWO ((real)2)
#define A15 ((real)1.5)
struct Step { real c, cp, er, ei, al; int slot, mask, flag; };

__device__ __forceinline__ void philox(unsigned int c0, unsigned int c1, unsigned int c2, unsigned int c3, unsigned int k0, unsigned int k1, unsigned int* o)
{
  for (int q = 0; q < 10; q++) {
    const unsigned long long a = (unsigned long long)0xD2511F53u * c0, b = (unsigned long long)0xCD9E8D57u * c2;
    const unsigned int hi0 = (unsigned int)(a >> 32), lo0 = (unsigned int)a, hi1 = (unsigned int)(b >> 32), lo1 = (unsigned int)b;
    c0 = hi1 ^ c1 ^ k0; c1 = lo1; c2 = hi0 ^ c3 ^ k1; c3 = lo0;
    k0 += 0x9E3779B9u; k1 += 0xBB67AE85u;
  }
  o[0] = c0; o[1] = c1; o[2] = c2; o[3] = c3;
}

__device__ __forceinline__ void normal2(unsigned int a, unsigned int b, float* z)
{
  const float u = ((float)a + 0.5f) * 2.3283064365386963e-10f, r = sqrtf(-2.0f * logf(u));
  float s, c;
  sincospif(2.0f * ((float)b * 2.3283064365386963e-10f), &s, &c);
  z[0] = r * c; z[1] = r * s;
}

// raw random numbers of one refresh, for the test of the generator:  out [row, 384]
extern "C" __global__ void rawtest(int k, const unsigned int* rkey, float* out)
{
  const int r = blockIdx.x, i = threadIdx.x;
  unsigned int o[4]; float z[4];
  philox((unsigned int)k, (unsigned int)i, 0u, 0u, rkey[2 * r], rkey[2 * r + 1], o);
  normal2(o[0], o[1], z); normal2(o[2], o[3], z + 2);
  for (int q = 0; q < 4; q++) out[r * 384 + 4 * i + q] = z[q];
}
extern "C" __global__ void philoxtest(const unsigned int* in, unsigned int* out)
{
  const unsigned int* a = in + 6 * blockIdx.x;
  philox(a[0], a[1], a[2], a[3], a[4], a[5], out + 4 * blockIdx.x);
}

extern "C" __global__ void steps(int n0, int n1, int nslot, const int* rcls, const real* rlev, const real* rg, const real* rsth, const unsigned int* rkey, const real* cf, const real* cs, const nreal* cn, const int* cj, const int* ckr,
                                 const Step* st, real* state, double* Y, real* EX, int* dead, const nreal* rawin, int rawk0, int rawnr, int rawB)
{
  const int r = blockIdx.x, i = threadIdx.x, cl = rcls[r];
  __shared__ real s_ps[M + 1], s_p[M + 1], s_h[M + 1], s_hs[M + 1], s_P[M + 1], s_X[M + 1], s_eta[M + 1], s_Dp[M + 1], s_De[M + 2], s_U[M + 1], s_Q[M + 1];
  __shared__ int s_bad;
#if NOISY
  __shared__ nreal s_raw[3][128 + 2 * KW];
  const nreal* N = cn + (size_t)cl * 6 * M + i;
  const nreal fE = N[0], fB = N[M], fi = N[2 * M], cE = N[3 * M], cB = N[4 * M], ci = N[5 * M];
  const int fj = cj[cl * 2 * M + i] + KW, cjj = cj[cl * 2 * M + M + i] + KW, nraw = ckr[cl];
  const unsigned int k0 = rkey[2 * r], k1 = rkey[2 * r + 1];
  const nreal CK[KW + 1] = CKLIST;
#endif
  const real* F = cf + (size_t)cl * 12 * M + i;
  const real Pc0 = F[0], Pc1 = F[M], Pc2 = F[2 * M], Pf0 = F[3 * M], Pf1 = F[4 * M], Pf2 = F[5 * M], G = F[6 * M], Gf = F[7 * M], V = F[8 * M], fg = F[9 * M], WR = F[10 * M], aG1 = F[11 * M];
  const real* S = cs + cl * 8;
  const real dtdx = S[0], smd = S[1], nu = S[2], cq = S[3], aP1 = S[4], kap = S[5], itau = S[6];
  const bool inC = i >= CA && i < CB, inF = i > CA && i < CB;
  const real Gl = inF ? F[6 * M - 1] : (real)0, Gr = inF ? G : (real)0;
  const real sth = rsth[r];
  const real* lev = rlev + (size_t)r * nslot * 3;
  real hc, Es, B0, mf, mfdt, f1, f2, im4 = 0, sqa = 0;

  auto rest = [&](int s, real al) {
    const int t = s + 1 < nslot ? s + 1 : s;
    real l0 = lev[3 * s], l1 = lev[3 * s + 1], l2 = lev[3 * s + 2];
    if (al >= 1) { l0 = lev[3 * t]; l1 = lev[3 * t + 1]; l2 = lev[3 * t + 2]; }
    else if (al > 0) { l0 += al * (lev[3 * t] - l0); l1 += al * (lev[3 * t + 1] - l1); l2 += al * (lev[3 * t + 2] - l2); }
    hc = 1 + (Pc0 * l0 + Pc1 * l1 + Pc2 * l2);
    const real m = sqrt(hc);
    real g1 = m * GS, nn = g1 + 1;
    const real q0 = nn * nn / (nn + g1);
    g1 = m * GG; nn = g1 + 1;
    const real q1 = nn * nn / (nn + g1);
    const real K = ((q1 - q0) * fg + q0) / hc / S2;
    Es = m * K - (VF2 / 2) / m;
    B0 = -(Es * hc + VF2 * m);
    mf = sqrt(1 + (Pf0 * l0 + Pf1 * l1 + Pf2 * l2));
    const real it = Gf * kap * (VF2 / 2) / mf + itau;
    mfdt = mf * dtdx; f1 = 1 - it * (DT / 2); f2 = 1 / (1 + it * (DT / 2));
#if NOISY
    im4 = 1 / sqrt(m); sqa = sqrt(it) * cq * DT * sth;
#endif
  };

  // state
  real* T = state + (size_t)r * (8 + 2 * NRD) * M + i;
  real h, ho, p, po, P, Xo, um, hm, ar[NRD], ai[NRD];
  int sl = st[n0].slot;
  rest(sl, st[n0].al);
  if (n0 == 0) {
    h = ho = hc; p = po = P = Xo = 0; um = 0; hm = 9;
#pragma unroll
    for (int j = 0; j < NRD; j++) ar[j] = ai[j] = 0;
  } else {
    h = T[0]; ho = T[M]; p = T[2 * M]; po = T[3 * M]; P = T[4 * M]; Xo = T[5 * M]; um = T[6 * M]; hm = T[7 * M];
#pragma unroll
    for (int j = 0; j < NRD; j++) { ar[j] = T[(8 + 2 * j) * M]; ai[j] = T[(9 + 2 * j) * M]; }
  }
  real gs = rg[r * nslot + sl], gp = sl ? rg[r * nslot + sl - 1] : (real)0;
  real ps = A15 * p - HALF * po, hs = A15 * h - HALF * ho, eta = h - hc, X = 0;
  nreal rq = 0, rP = 0, rh = 0;
  s_ps[i] = ps; s_p[i] = p; s_h[i] = h; s_hs[i] = hs; s_P[i] = P; s_eta[i] = eta;
  if (i == 0) {
    s_bad = 0; s_ps[M] = s_p[M] = s_Dp[M] = s_U[M] = s_Q[M] = 0; s_De[0] = s_De[M + 1] = 0;
#if NOISY
    for (int f = 0; f < 3; f++) for (int j = 0; j < 128 + 2 * KW; j++) s_raw[f][j] = 0;
#endif
  }
  __syncthreads();

  for (int n = n0; n < n1; n++) {
    const Step q = st[n];
    if (q.flag) {
      if (q.flag >> 8) {                                                           // the read of a slot is over: sum over the strips
        const int sr = (q.flag >> 8) - 1;
#pragma unroll
        for (int j = 0; j < NRD; j++) {
          s_X[i] = ar[j] * WR; s_U[i] = ai[j] * WR; ar[j] = ai[j] = 0;
          __syncthreads();
          if (i == 0) {
            double a = 0, b = 0;
            for (int k = 0; k < M; k++) { a += (double)s_X[k]; b += (double)s_U[k]; }
            double* y = Y + ((size_t)r * nslot + sr) * NRD * 2 + 2 * j;
            y[0] = a; y[1] = b;
          }
          __syncthreads();
        }
      }
      if (q.flag & 2) {                                                            // a new slot begins: largest speed and lowest density of the old one
        s_X[i] = um; s_U[i] = hm; um = 0; hm = 9;
        __syncthreads();
        if (i == 0) {
          real a = 0, b = 9;
          for (int k = 0; k < M; k++) { a = s_X[k] > a ? s_X[k] : a; b = s_U[k] < b ? s_U[k] : b; }
          EX[(r * nslot + q.slot - 1) * 2] = a; EX[(r * nslot + q.slot - 1) * 2 + 1] = b;
        }
        __syncthreads();
        gs = rg[r * nslot + q.slot]; gp = rg[r * nslot + q.slot - 1];
      }
      if (q.flag & 1) { rest(q.slot, q.al); eta = h - hc; s_eta[i] = eta; __syncthreads(); }
    }
    if (q.mask) {
      const real e = h - hc;
#pragma unroll
      for (int j = 0; j < NRD; j++) if ((q.mask >> j) & 1) { ar[j] += e * q.er; ai[j] += e * q.ei; }
    }
#if NOISY
    if (n % HOLD == 0) {
      if (rawin) {
        for (int f = 0; f < 3; f++) for (int j = i; j < rawnr; j += M) s_raw[f][KW + j] = j >= nraw ? (nreal)0 : rawin[((size_t)(n / HOLD - rawk0) * 3 + f) * rawnr * rawB + (size_t)j * rawB + r];
      } else if (i < 96) {
        unsigned int o[4]; float z[4];
        const int f = i >> 5, j = (i & 31) * 4;
        if (j < nraw) {
          philox((unsigned int)(n / HOLD), (unsigned int)i, 0u, 0u, k0, k1, o);
          normal2(o[0], o[1], z); normal2(o[2], o[3], z + 2);
          for (int k = 0; k < 4; k++) s_raw[f][KW + j + k] = j + k < nraw ? (nreal)z[k] : (nreal)0;
        }
      }
      __syncthreads();
      nreal a = 0, b = 0, c = 0, d = 0;
#pragma unroll
      for (int k = KW; k >= 1; k--) { a = (a + CK[k] * s_raw[0][fj + k]) * fB; b = (b + CK[k] * s_raw[0][fj - k]) * fi; }
      rq = (s_raw[0][fj] + a + b) * fE * (nreal)sqa;
      a = b = 0;
#pragma unroll
      for (int k = KW; k >= 1; k--) { a = (a + CK[k] * s_raw[1][cjj + k]) * cB; b = (b + CK[k] * s_raw[1][cjj - k]) * ci; }
      rP = (s_raw[1][cjj] + a + b) * cE * (nreal)(aP1 * sth);
      if (inC) {
  #pragma unroll
      for (int k = KW; k >= 1; k--) { c = (c + CK[k] * s_raw[2][cjj + k]) * cB; d = (d + CK[k] * s_raw[2][cjj - k]) * ci; }
        rh = (s_raw[2][cjj] + c + d) * cE * (nreal)(aG1 * sth);
      }
    }
#endif
    const bool chk = n % EVERY == 0;
    const real drive = q.c * gs + q.cp * gp;
    for (;;) {
      const real a = ps + s_ps[i + 1], aa = a * a * (IV2 / 4), w = sqrt(aa + sqrt(aa * aa + h * h));
      if (chk) {
        const real u = fabs(a * HALF) / w;
        if (u < (real)3 && h > (real)1e-3) { um = u > um ? u : um; hm = h < hm ? h : hm; } else s_bad = 1;
      }
      X = VF2 * w + (Es * h + B0) - drive * V;
      s_X[i] = X;
      s_Dp[i] = i ? s_p[i + 1] + s_p[i - 1] - TWO * p : (real)0;
      s_De[i + 1] = (i > 0 && i < M - 1) ? s_eta[i + 1] + s_eta[i - 1] - TWO * eta : (real)0;
      __syncthreads();
      if (!chk || !s_bad) break;
      if (i == 0 && dead[r] < 0) dead[r] = n;                                       // the row is lost: back to rest, as leap8.py does
      h = ho = hs = hc; p = po = ps = P = Xo = eta = 0;
      s_ps[i] = s_p[i] = s_P[i] = s_eta[i] = 0; s_h[i] = s_hs[i] = h;
      __syncthreads();
      if (i == 0) s_bad = 0;
      __syncthreads();
    }
    real U = 0, Q = 0;
    if (i) {
      const real Xl = s_X[i - 1], iH = 1 / (HALF * (h + s_h[i - 1]));
      real dl = (P - s_P[i - 1]) * mfdt;
      const real Sf = (HALF * DT) * (Gr * X + Gl * Xl);
      if (Sf < 0) dl += Sf * ps;
      real d = (Xl - X) * dtdx + dl * iH + smd * (s_Dp[i + 1] + s_Dp[i - 1] - TWO * s_Dp[i]);
#if NOISY
      d += (real)(rq * sqrt(fabs((nreal)(mf * iH))));
#endif
      const real pn = (d + p * f1) * f2;
      po = p; p = pn;
      const real H2 = HALF * (hs + s_hs[i - 1]), af = p * p * IV2, wf = sqrt(af + sqrt(af * af + H2 * H2));
      U = p / wf; Q = H2 * U;
    }
    s_U[i] = U; s_Q[i] = Q;
    __syncthreads();
    P = P * E1 + (s_U[i + 1] - U) * hs * nu;
#if NOISY
    P += (real)(rP * sqrt(fabs((nreal)h)) * (nreal)im4);
#endif
    real hn = h + smd * (s_De[i + 2] + s_De[i] - TWO * s_De[i + 1]) + (Q - s_Q[i + 1]) * dtdx;
    if (inC) {
      hn -= DT * G * (A15 * X - HALF * Xo);
#if NOISY
      hn += (real)rh;
#endif
    }
    Xo = X; ho = h; h = hn;
    ps = A15 * p - HALF * po; hs = A15 * h - HALF * ho; eta = h - hc;
    s_ps[i] = ps; s_p[i] = p; s_h[i] = h; s_hs[i] = hs; s_P[i] = P; s_eta[i] = eta;
    __syncthreads();
  }
  T[0] = h; T[M] = ho; T[2 * M] = p; T[3 * M] = po; T[4 * M] = P; T[5 * M] = Xo; T[6 * M] = um; T[7 * M] = hm;
#pragma unroll
  for (int j = 0; j < NRD; j++) { T[(8 + 2 * j) * M] = ar[j]; T[(9 + 2 * j) * M] = ai[j]; }
}
"""
_dev = None
_mods = {}


def dev():
    global _dev
    if _dev is None:
        _dev = g_cuda.Dev()
    return _dev


def program(defs, fast=False):
    key = (tuple(sorted(defs.items())), fast)
    if key not in _mods:
        src = "".join("#define %s %s\n" % (k, v) for k, v in defs.items()) + SRC
        op = ["--gpu-architecture=sm_75", "--std=c++14"] + (["--use_fast_math"] if fast else [])
        img, _ = g_cuda.compile_(src, tuple(op), "g_leap8.cu")
        _mods[key] = dev().module(img)
    return _mods[key]


class Prof:
    """constant arrays of the different arms of a batch (one arm of kind P per different length, width and clock)"""

    def __init__(s, rows, N, f, hold, sigma_n=15.0, kappa=0.45):
        key = [(r["ps"], r["eps"], r["width"], r["A"]) for r in rows]
        u = {}
        s.cls = np.array([u.setdefault(k, len(u)) for k in key], np.int32)
        first = [None] * len(u)
        for r, c in zip(rows, s.cls):
            if first[c] is None:
                first[c] = dict(r, kind="P")
        cl = s.cl = Cells3([to_core(r) for r in first], N, "mirror", 1, "soft", kappa, 1.0)
        M, B = s.M, s.B = cl.M, cl.B
        s.npp = int(math.ceil(T0 / (f * float(cl.dx.min()) / CMAX)))
        s.dt = T0 / s.npp
        ic = np.nonzero(cl.G.max(1) > 1e-7 * cl.G.max())[0]
        s.ca, s.cb = int(ic[0]), int(ic[-1]) + 1
        fg = np.clip(1 - cl.Pc.sum(0), 0, 1)
        V = cl.MK1[None] * (cl.sc + cl.tc * (1 + (cl.rT - 1) * fg))
        s.gS, s.gG = float(cl.gS[0]), float(cl.gG[0])
        WS = strip_weights(cl)
        dx, dth = cl.dx, s.dt * hold
        G = cl.G.copy()
        G[:s.ca] = 0
        G[s.cb:] = 0
        Gf = cl.Gf[:-1].copy()
        s.cf = np.stack([cl.Pc[0], cl.Pc[1], cl.Pc[2], cl.Pf[0, :-1], cl.Pf[1, :-1], cl.Pf[2, :-1], G, Gf, V, fg, 0.5 * (WS[1] - WS[0]), s.dt * np.sqrt(2 * G / (dx * dth))]).transpose(2, 0, 1)      # [class, field, cell]
        e1 = s.e1 = math.exp(-s.dt / TEE)
        s.cs = np.stack([s.dt / dx, -SM * CMAX / (16 * dx) * s.dt, (1 - e1) * NU0 / dx, np.sqrt(2 / (dx * dth)), (1 - e1) * TEE * np.sqrt(2 * NU0 / (TEE ** 2 * dx * dth)), cl.kappa, 1 / cl.tau, 0 * dx], 1)
        # smoothing of the random numbers (core.smooth_matrix) as a sum over the raw grid: nearest raw point j0, distance r, exp(-(r - k step)^2 / 2 sig^2) = E0 B^k C_k
        step = 0.6 * sigma_n
        Ln, dn = cl.L * LU, dx * LU
        n = np.array([int(math.ceil((x + 4 * sigma_n) / step)) for x in Ln])
        s.nraw = (2 * n + 1).astype(np.int32)
        if s.nraw.max() > 128:
            raise ValueError("raw grid longer than 128")
        cn, cj = [], []
        for x in (cl.xf[:-1] * LU, cl.xc * LU):
            j0 = np.rint(x / step).astype(int)
            r = x - j0 * step
            E0 = np.sqrt(dn * step) / (sigma_n * math.sqrt(2 * math.pi)) * np.exp(-0.5 * (r / sigma_n) ** 2)
            Bf = np.exp(r * step / sigma_n ** 2)
            cn += [E0, Bf, 1 / Bf]
            cj.append(j0 + n)
        s.cn, s.cj = np.stack(cn).transpose(2, 0, 1), np.stack(cj).transpose(2, 0, 1).astype(np.int32)


def timeline(npp, dt, nslot, reads, slot, wend, edge, tc, tw, cont, change, real):
    """what every step needs from the clock: the lines of leap8.run8 at the head of its loop, step by step"""
    nR = len(reads)
    last = max(int(round(((nslot - 1) * slot + r[0]) / dt)) for r in reads)
    a = np.zeros(last + 1, np.dtype([(k, real) for k in ("c", "cp", "er", "ei", "al")] + [(k, np.int32) for k in ("slot", "mask", "flag")], align=True))
    for s in range(nslot):
        t0 = s * slot
        n0_, n1_ = int(math.ceil(t0 / dt - 1e-9)), int(math.ceil((t0 + slot) / dt - 1e-9))
        nrd = [int(round((t0 + r[0]) / dt)) for r in reads]
        nlen = [npp * r[1] for r in reads]
        if s == nslot - 1:
            n1_ = last + 1
        c, cp, al = np.zeros(n1_ - n0_), np.zeros(n1_ - n0_), np.zeros(n1_ - n0_)
        for n in range(n0_, n1_):
            t = n * dt
            loc = t - t0
            car = math.sin(W0 * (t + PHASE0))
            if cont:
                e_ = 0.5 * (1 - math.cos(math.pi * loc / edge)) if loc < edge else 1.0
                c[n - n0_], cp[n - n0_] = car * e_, (car * (1 - e_) if s else 0.0)
            else:
                c[n - n0_] = window(loc, wend, edge) * car
            if change[s] and loc > tc - tw / 2:
                al[n - n0_] = 1.0 if loc >= tc + tw / 2 else 0.5 * (1 - math.cos(math.pi * (loc - (tc - tw / 2)) / tw))
        q = a[n0_:n1_]
        q["c"], q["cp"], q["al"], q["slot"] = c, cp, al, s
        if s:
            a["flag"][n0_] |= 2
        if change[s]:
            fl = (al > 0) & ((al < 1) | (np.r_[0.0, al[:-1]] < 1))
            q["flag"] |= fl.astype(np.int32)
        for j in range(nR):
            a["mask"][max(nrd[j] - nlen[j], 0):nrd[j]] |= 1 << j
        a["flag"][max(nrd)] |= (s + 1) << 8
    n = np.nonzero(a["mask"])[0]
    ph = np.array([W0 * (k * dt + PHASE0) for k in n])
    a["er"][n], a["ei"][n] = 2 / npp * np.array([math.sin(x) for x in ph]), 2 / npp * np.array([math.cos(x) for x in ph])
    return a, last


def run(rows, N=100, f=1.0, reads=READS3, hold=2, every=4, real="double", nreal=None, sigma_n=15.0, slot=SLOT, wend=None, edge=EDGE, tc=TC, tw=TW, cont=False, rawfun=None, rawnr=0, target=0.25, log=None, kw=None, fast=False, chunk=None, stats=None):
    tic = time.time()
    d = dev()
    wend = SHARE * SLOT if wend is None else wend
    p = Prof(rows, N, f, hold, sigma_n)
    M, B, nslot, nR = p.M, len(rows), len(rows[0]["g"]), len(reads)
    lev = np.stack([r["L"] for r in rows])
    g = np.stack([r["g"] for r in rows]) * np.array([1.0 if r["kind"] == "P" else -1.0 for r in rows])[:, None]
    th = np.array([theta_of(r["scale"]) / (1 + r["width"]) if r["scale"] else 0.0 for r in rows])
    noisy = bool((th > 0).any())
    change = [s + 1 < nslot and not np.array_equal(lev[:, s], lev[:, s + 1]) for s in range(nslot)]
    rt = np.float64 if real == "double" else np.float32
    nreal = nreal or ("double" if rawfun and real == "double" else "float")
    nt = np.float64 if nreal == "double" else np.float32
    st, last = timeline(p.npp, p.dt, nslot, reads, slot, wend, edge, tc, tw, cont, change, rt)
    KW = kw or (15 if nreal == "double" else 11)
    ck = [math.exp(-0.5 * (k * 0.6) ** 2) for k in range(KW + 1)]
    fr = (lambda x: "((real)%.17g)" % x) if real == "double" else (lambda x: "((real)%.9gf)" % np.float32(x) if ("." in "%.9g" % np.float32(x) or "e" in "%.9g" % np.float32(x)) else "((real)%.9g.0f)" % np.float32(x))
    defs = dict(REAL=real, NREAL=nreal, M=M, NRD=nR, KW=KW, NOISY=int(noisy), HOLD=hold, EVERY=every, CA=p.ca, CB=p.cb, GS=fr(p.gS), GG=fr(p.gG), S2=fr(SREF ** 2), VF2=fr(VF2), IV2=fr(1 / (2 * VF2)), DT=fr(p.dt), E1=fr(p.e1),
                CKLIST="{" + ",".join("(nreal)%.17g" % x for x in ck) + "}")
    mod = program(defs, fast)
    fn = d.func(mod, "steps")
    key = np.array([r.get("key", (0, i)) for i, r in enumerate(rows)], np.uint64).astype(np.uint32)
    bl = []
    up = lambda a: (bl.append(d.up(a)) or bl[-1])
    try:
        a_ = [up(p.cls), up(lev.astype(rt)), up(g.astype(rt)), up(np.sqrt(th).astype(rt)), up(key), up(p.cf.astype(rt)), up(p.cs.astype(rt)), up(p.cn.astype(nt)), up(p.cj), up(p.nraw), up(st)]
        ns = (8 + 2 * nR) * M
        state = d.alloc(B * ns * rt().nbytes)
        Yb, Eb, Db = d.alloc(B * nslot * nR * 16), d.alloc(B * nslot * 2 * rt().nbytes), up(np.full(B, -1, np.int32))
        bl += [state, Yb, Eb]
        d.zero(Yb, B * nslot * nR * 16)
        d.zero(Eb, B * nslot * 2 * rt().nbytes)
        if stats is not None:
            stats.update(d.attr(fn), M=M, npp=p.npp, classes=p.B, contact=(p.ca, p.cb), prepare=time.time() - tic)
        n, size, t1 = 0, chunk or 64, time.time()
        n_end = last + 1
        while n < n_end:
            m = min(n + size, n_end)
            if rawfun:
                rk = up(np.ascontiguousarray(rawfun(n // hold, (m - 1) // hold + 1)).astype(nt))
            t2 = time.time()
            d.launch(fn, B, M, C.c_int(n), C.c_int(m), C.c_int(nslot), *a_, state, Yb, Eb, Db, rk if rawfun else C.c_uint64(0), C.c_int(n // hold), C.c_int(rawnr), C.c_int(B))
            d.sync()
            t2 = time.time() - t2
            if rawfun:
                d.free(rk)
                bl.pop()
            if log and (n // log) != (m // log):
                print("      step %d of %d, %.0f s" % (m, n_end, time.time() - tic), flush=True)
            n = m
            if chunk is None:
                size = int(min(max(size * min(target / max(t2, 1e-4), 4.0), 16), 8192)) // 8 * 8
        t1 = time.time() - t1
        Y = d.down(Yb, (B, nslot, nR, 2), np.float64)
        E = d.down(Eb, (B, nslot, 2), rt).astype(float)
        S = d.down(state, (B, 8 + 2 * nR, M), rt)
        dd = d.down(Db, (B,), np.int32)
    finally:
        for b in bl:
            d.free(b)
    E[:, -1, 0], E[:, -1, 1] = S[:, 6].max(1), S[:, 7].min(1)
    y = (Y[..., 0] + 1j * Y[..., 1]) / np.array([r[1] for r in reads])[None, None]
    dead = np.where(dd >= 0, dd * p.dt, np.nan)
    for b in np.nonzero(dd >= 0)[0]:
        y[b, int(dead[b] // slot):] = np.nan
    return dict(y=y, umax=E[..., 0], hmin=E[..., 1], dead=dead, npp=p.npp, dt=p.dt, seconds=time.time() - tic, seconds_card=t1, steps=n_end, real=real, nreal=nreal if noisy else None)
