# -*- coding: utf-8 -*-
"""The scheme of cell2.py as one kernel for the graphics card (compiled at run time with the nvrtc library that PyTorch brings).

One row = one thread block of n + 1 threads; thread f holds face f (left face of cell f) and cell f; thread n holds the face at the right end.  Double precision, the same
formulas, the same random numbers as cell2.py (sums of products are written differently, so the two agree to rounding, not bit for bit).  Two barriers per step:
phase 1 all faces (stress of the step before, values at the middle of the step), phase 2 all cells.  In a quarter cell thread 0 computes the two states at the source end.

    k = Kernel2(geo, rows, m, nslot);  res = k.run(tend)      the same result as Cell2(...).run(tend)
Everything on the card runs through common/with_gpu.py."""
import ctypes
import math
import os
import time

import numpy as np
import torch

from cell2 import BLK, F0, NAMES, NAV, NU0_353, PK, TAU, TEE_353, CUT, Tables

SRC = r"""
typedef long long ll; typedef unsigned long long ull;
#define KV (NU0/TEE)
#define G2 (2.0*DT/(DX*8.0))
#define S3 1.7320508075688772
__device__ __forceinline__ double inv(double a) { const double x = (double)(1.0f/(float)a); const double e = fma(-a, x, 1.0); return fma(x, fma(e, e, e), x); }
__device__ __forceinline__ void normals(ll &X, double &z1, double &z2) {
  ull x = (ull)X; x ^= x >> 12; x ^= x << 25; x ^= x >> 27; X = (ll)x; const ull o = x*2685821657736338717ULL;
  const double u1 = ((double)(unsigned int)(o >> 32) + 0.5)/4294967296.0, u2 = ((double)(unsigned int)o + 0.5)/4294967296.0;
  const double r = sqrt(-2.0*log(u1)); double s, c; sincos(6.283185307179586*u2, &s, &c); z1 = r*c; z2 = r*s; }
struct Wave { double l, su, Pl, A1, rho, den; };
__device__ __noinline__ void waves(double h, double q, double K0, double mK, double Z, Wave &w) {
  const double u = q/h, u2 = u*u, D = KV - u2 + K0*h, X = D + 4.0/3.0*u2, sX = sqrt(X);
  const double a = acos(S3*u*(D + 8.0/9.0*u2 - 1.5*KV)/(X*sX))/3.0; double s, c; sincos(a, &s, &c); const double m = 2.0/3.0*u;
  w.l = m + 2.0/S3*sX*c; const double lg = w.l*(m - sX*(s + c/S3)), ku = KV*u; w.su = -ku/lg; w.Pl = ku/w.l - KV;
  w.A1 = mK + Z*w.l; w.rho = (mK + Z*w.su)/w.A1; w.den = w.Pl*w.rho + KV + lg; }
__device__ __noinline__ void source(double H0, double h, double q, double Pi, double K0, double mK, double Z, double v, const int pr, const Wave &w, double &hb, double &qb, double &Pb) {
  double a = (mK*(H0 - h) - Z*q + v)/w.A1, b = 0.0; const bool in = q > 0.0;
  if (pr && !in) for (int i = 0; i < 4; i++) { const double hh = h + a, H = H0 - (Z*(q + w.l*a) - v)/mK; a -= (0.5*K0*(hh*hh - H*H) - Pi - w.Pl*a)/(K0*hh - w.Pl + K0*H*Z*w.l/mK); }
  const double Po = Pi + w.Pl*a; if (in) b = Po/w.den; a -= w.rho*b;
  hb = h + a + b; qb = q + w.l*a + w.su*b; Pb = in ? 0.0 : Po; }

extern "C" __global__ void go(const int nb, const int ib0, const int NL, const int NROW, const double* s1, const double* s2, const int* kp, const int* ki, const double* ee,
    const double* LV, const double* WG, const double* PC, const double* GP, const double* GV, const double* GS, const double* ZZ, const double* TH, const int* PR,
    double* ST, ll* XX, double* QQ, double* WS, double* OUT)
{
  __shared__ double h_[N+2], q_[N+2], u_[N+2], fh_[N+2], fq_[N+2], fm_[N+2], a_[N+2], b_[N+2], c_[N+2], d_[N+2];
#if TWO
  __shared__ double e_[N+2];
#endif
  __shared__ double endc[8], cc[9], ps[4], vs, nf1;
  const int f = threadIdx.x, R = blockIdx.x; const bool cell = f < N, wall = f == N || (MIR && f == 0);
  double *Sh = ST + (size_t)R*3*(N+1), *Sq = Sh + (N+1), *SP = Sq + (N+1);
  double h = 1.0, q = 0.0, u = 0.0, P = SP[f]; ll X = XX[(size_t)R*(N+1) + f]; const double th = TH[R], Z = ZZ[R], G = cell ? GS[(size_t)R*N + f] : 0.0; const bool noisy = th > 0.0, sh = SHUNT && G > 0.0;
  double Pw = 0.0, Gw = 0.0, uf = 0.0, sq = 0.0; const int e = f == N ? 1 : 0; if (wall) { Pw = WS[R*5 + 2*e]; Gw = WS[R*5 + 2*e + 1]; } if (!MIR && f == 0) uf = WS[R*5 + 4];
#define PUBLISH { h_[f+1] = h; q_[f+1] = q; u_[f+1] = u; if (f == 0) { h_[0] = h; q_[0] = -q; u_[0] = -u; } if (f == N-1) { h_[N+1] = h; q_[N+1] = -q; u_[N+1] = -u; } }
#define ENDS(x) { if (f == 0) x[0] = x[1]; if (f == N-1) x[N+1] = x[N]; }
  if (cell) { h = Sh[f]; q = Sq[f]; u = q*inv(h); PUBLISH }
  __syncthreads();
  int lp = -1, li = -1; double le = -2.0;
  double dhs = 0, shs = 0, dF = 0, sF = 0, ck = 0, c1 = 0, cK2 = 0, dhh = 0, shh = 0, dG = 0, sG = 0, ek = 0, e1 = 0, eK2 = 0, cG = 0, gF = 0, gS = 0, gG = 0, nf = 0, ns = 0, nh = 0;
#if TWO
  double dF2 = 0, sF2 = 0, dG2 = 0, sG2 = 0;
#endif
  for (int ib = 0; ib < nb; ib++) {
    double um = 0.0, low = 1e300, Y = 0.0, W = 0.0, y = 0.0;
    for (int j = 0; j < 4; j++) {
      const int i = (ib0 + ib)*4 + j; const int k0 = kp[i], k1 = ki[i]; const double e0 = ee[i];
      if (k0 != lp || k1 != li || e0 != le) {                                                    // ---- what depends on the slow levels alone
        lp = k0; li = k1; le = e0;
        if (cell) {
          double Hs = 1.0; for (int g = 0; g < NG; g++) { const double* l = LV + ((size_t)R*NG + g)*NL; Hs += (l[k0] + (l[k1] - l[k0])*e0)*WG[g*N + f]; }
          const double x = Hs - 1.0; double K = 0.0; for (int n = 0; n < 11; n++) K = K*x + PC[f*11 + n];
          const double m = sqrt(Hs), mK = m*K, F1 = GP[(size_t)R*N + f] + GV[(size_t)R*N + f]/mK;
          a_[f+1] = Hs; b_[f+1] = K; c_[f+1] = 0.5*log(Hs); d_[f+1] = F1; ENDS(a_) ENDS(b_) ENDS(c_) ENDS(d_)
          if (f == 0) { endc[0] = Hs; endc[1] = K; endc[2] = F1; } if (f == N-1) { endc[4] = Hs; endc[5] = K; endc[6] = F1; }
#if TWO
          const double F2 = GP[((size_t)NROW + R)*N + f] + GV[((size_t)NROW + R)*N + f]/mK; e_[f+1] = F2; ENDS(e_) if (f == 0) endc[3] = F2; if (f == N-1) endc[7] = F2;
#endif
          cG = -0.5*DT*G*mK; gF = th*G2/(m*TAU); gG = sqrt(th*G2*G);
        }
        __syncthreads();
        const double Hl = a_[f], Hr = a_[f+1], Kl = b_[f], Kr = b_[f+1], dl = c_[f+1] - c_[f];
        dhs = Hr - Hl; shs = Hr + Hl; dF = d_[f+1] - d_[f]; sF = d_[f+1] + d_[f]; ck = 0.25*(Kr + Kl); cK2 = 0.25*(Kr - Kl); c1 = ck*0.5*dl + cK2;
        gS = (f > SCUT && f < N) ? th*G2*NU0/(TEE*TEE)*0.5/sqrt(0.5*shs) : 0.0;
#if TWO
        dF2 = e_[f+1] - e_[f]; sF2 = e_[f+1] + e_[f];
#endif
        __syncthreads();
        a_[f] = 0.5*shs; b_[f] = 0.5*(Kl + Kr); c_[f] = dl; d_[f] = 0.5*sF;
#if TWO
        e_[f] = 0.5*sF2;
#endif
        __syncthreads();
        if (cell) {
          dhh = a_[f+1] - a_[f]; shh = a_[f+1] + a_[f]; dG = d_[f+1] - d_[f]; sG = d_[f+1] + d_[f]; ek = 0.25*(b_[f+1] + b_[f]); eK2 = 0.25*(b_[f+1] - b_[f]); e1 = ek*0.25*(c_[f+1] + c_[f]) + eK2;
#if TWO
          dG2 = e_[f+1] - e_[f]; sG2 = e_[f+1] + e_[f];
#endif
          if (!MIR && f == 1) { cc[0] = dhh; cc[1] = shh; cc[2] = dG; cc[3] = sG; cc[4] = ek; cc[5] = e1; cc[6] = eK2;
#if TWO
            cc[7] = dG2; cc[8] = sG2;
#endif
          }
        }
        __syncthreads();
      }
      if (noisy) {                                                                               // ---- random increments per step for the next 8 steps
        double z1, z2; normals(X, z1, z2); nf = cell ? sqrt(gF*h)*z1 : 0.0; ns = gS > 0.0 ? sqrt(gS*(h_[f] + h_[f+1]))*z2 : 0.0;
        if (!MIR && f == 1) nf1 = nf;
        if (!MIR && f == N && j == 0) vs = sqrt(2.0*th*Z/(32.0*DT))*z1;
        if (sh) { normals(X, z1, z2); nh = gG*z1; }
      }
      else if (!MIR) { if (f == 1) nf1 = 0.0; if (f == N) vs = 0.0; }
      const double *p1 = s1 + (size_t)16*i, *p2 = s2 + (size_t)16*i;
      for (int s = 0; s < 8; s++) {
        const double a0 = p1[2*s], a1 = p1[2*s + 1];
#if TWO
        const double b0 = p2[2*s], b1 = p2[2*s + 1];
#endif
        {                                                                                        // ---- phase 1: faces
          const double hl = h_[f], hr = h_[f+1], ql = q_[f], qr = q_[f+1], ul = u_[f], ur = u_[f+1], A = hl + hr, dh = hr - hl;
          if (s > 0) P = fma(CM, P, KK*A*(ur - ul)) + ns;
#if TWO
          const double dD = dh - dhs - a1*dF - b1*dF2, sD = A - shs - a1*sF - b1*sF2;
#else
          const double dD = dh - dhs - a1*dF, sD = A - shs - a1*sF;
#endif
          const double t = A*(ck*dD + c1*sD) + cK2*dD*dh + (qr*ur - ql*ul);
          double Fq = (0.5 - 0.25*FR)*(qr + ql) - 0.5*RR*t; const double Fh = 0.5*(A - RR*(qr - ql)); if (f == 0 || f == N) Fq = 0.0;
          fh_[f] = Fh; fq_[f] = Fq; fm_[f] = Fq*Fq*inv(Fh) - P; if (!MIR && (f == 1 || f == 2)) ps[f] = P;
        }
        double ho1 = 0.0, qo1 = 0.0; if (!MIR && f == 0) { ho1 = h_[2]; qo1 = q_[2]; }
        __syncthreads();
        if (cell) {                                                                              // ---- phase 2: cells
          const double hR = fh_[f+1], qR = fq_[f+1], MR = fm_[f+1]; double hL = fh_[f], qL = fq_[f], ML = fm_[f];
          double hi, qi, Pi, Pb, W0_, H0; Wave w;
          if (!MIR && f == 0) {                                                                  // first state at x = 0
            hi = 1.5*h - 0.5*ho1; qi = 1.5*q - 0.5*qo1; Pi = 2.0*ps[1] - ps[2]; waves(hi, qi, endc[1], sqrt(endc[0])*endc[1], Z, w); H0 = endc[0] + a0*endc[2];
#if TWO
            H0 += b0*endc[3];
#endif
            source(H0, hi, qi, Pi, endc[1], sqrt(endc[0])*endc[1], Z, vs, PR[R], w, hL, qL, Pb); W0_ = qL*qL/hL; ML = W0_ - ps[1];        // with - P at face 1 on both sides the stress is left out here
          }
          const double S = hL + hR, dS = hR - hL;
#if TWO
          const double dD = dS - dhh - a1*dG - b1*dG2, sD = S - shh - a1*sG - b1*sG2;
#else
          const double dD = dS - dhh - a1*dG, sD = S - shh - a1*sG;
#endif
          const double t = S*(ek*dD + e1*sD) + eK2*dD*dS + (MR - ML);
          h -= RR*(qR - qL); q = q - RR*t - 0.5*FR*(qR + qL) + nf;
          if (sh) { const double g = sD*cG + nh; h += g; sq += g; }
          if (!MIR && f == 0) {                                                                  // second state at x = 0, from the new values of the cells 0 and 1 without the stress
            const double h2r = fh_[2], q2r = fq_[2], S1 = hR + h2r, d1 = h2r - hR;
#if TWO
            const double D1 = d1 - cc[0] - a1*cc[2] - b1*cc[7], D2 = S1 - cc[1] - a1*cc[3] - b1*cc[8];
#else
            const double D1 = d1 - cc[0] - a1*cc[2], D2 = S1 - cc[1] - a1*cc[3];
#endif
            const double t1 = S1*(cc[4]*D1 + cc[5]*D2) + cc[6]*D1*d1 + ((fm_[2] + ps[2]) - (MR + ps[1])), hn1 = ho1 - RR*(q2r - qR), qn1 = qo1 - RR*t1 - 0.5*FR*(q2r + qR) + nf1;
            const double hm = 0.5*(hi + 1.5*h - 0.5*hn1), qm = 0.5*(qi + 1.5*q - 0.5*qn1) + 0.5*RR*(ps[1] + 0.5*Pi - 1.5*Pb); H0 = endc[0] + a1*endc[2];
#if TWO
            H0 += b1*endc[3];
#endif
            double h2, q2, P2; waves(hm, qm, endc[1], sqrt(endc[0])*endc[1], Z, w); source(H0, hm, qm, Pi, endc[1], sqrt(endc[0])*endc[1], Z, vs, PR[R], w, h2, q2, P2);
            const double u2 = q2/h2, dq = q2 - qL, dF_ = q2*u2 - W0_ + 0.5*endc[1]*(h2 - hL)*(h2 + hL);
            h += RR*dq; q += RR*dF_ - 0.5*FR*dq + RR*(ps[1] - P2); P = P2; uf = fmax(uf, fabs(u2));
          }
          u = q*inv(h); um = fmax(um, fabs(u)); low = fmin(low, h); PUBLISH
        }
        __syncthreads();
      }
      P = fma(CM, P, KK*(h_[f] + h_[f+1])*(u_[f+1] - u_[f])) + ns;                               // stress of the last step
      if (wall || f == 0) {                                                                      // ---- the read at the ends
        const double a = p1[16], am = p1[17], H = h_[f == N ? N : 1], Q = q_[f == N ? N : 1], Hs = endc[4*e], K = endc[4*e + 1]; double r0 = Hs + a*endc[4*e + 2], rm = Hs + am*endc[4*e + 2];
#if TWO
        r0 += p2[16]*endc[4*e + 3]; rm += p2[17]*endc[4*e + 3];
#endif
        y = H - r0; Y += 0.25*y;
        if (wall) {
          const double D = 8.0*DT, k = D/(2.0*TEE), nu = NU0/(1.0 + k), al = (Gw - 0.5*D*Pw)/(1.0 + k), b = K*(H + (f == N ? RR : -RR)*Q) - P/H - nu/TEE;
          const double v = (b + sqrt(b*b + 4.0*K*al/TEE))/(2.0*K); Pw = (al - nu*v)/TEE; Gw = al + nu*k*v; W += 0.25*(v - rm);
        }
      }
    }
    // ---- record
    double* O = OUT + ((size_t)(ib0 + ib)*NROW + R)*13;
    if (f == N) { O[0] = y; O[1] = Y; O[4] = W; O[7] = h_[N]; }
    if (f == 0) { O[2] = y; O[3] = Y; O[5] = W; O[6] = MIR ? 0.5*(h_[N/2] + h_[N/2 + 1]) : 1.5*h_[1] - 0.5*h_[2]; O[8] = h_[1]; }
    double us = 0.0; if (f + NAV <= N) { for (int n = 1; n <= NAV; n++) us += u_[f + n]; us = fabs(us)/NAV; }
    if (cell) { a_[f] = um; b_[f] = low; c_[f] = us; d_[f] = h; }
    __syncthreads();
    if (f < 32) { double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0; for (int n = f; n < N; n += 32) { m1 = fmax(m1, a_[n]); m2 = fmin(m2, b_[n]); m3 = fmax(m3, c_[n]); m4 += d_[n]; }
                  fh_[f] = m1; fh_[f + 32] = m2; fh_[f + 64] = m3; fh_[f + 96] = m4; }
    __syncthreads();
    if (f == 0) { double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0; for (int n = 0; n < 32; n++) { m1 = fmax(m1, fh_[n]); m2 = fmin(m2, fh_[n + 32]); m3 = fmax(m3, fh_[n + 64]); m4 += fh_[n + 96]; }
                  O[9] = m1; O[10] = m3; O[11] = m2; O[12] = m4*DX; }
    __syncthreads();
  }
  if (cell) { Sh[f] = h; Sq[f] = q; if (sh) QQ[(size_t)R*N + f] += sq*DX; }
  SP[f] = P; XX[(size_t)R*(N+1) + f] = X; if (wall) { WS[R*5 + 2*e] = Pw; WS[R*5 + 2*e + 1] = Gw; } if (!MIR && f == 0) WS[R*5 + 4] = uf;
}
"""

_LIB = os.path.join(os.path.dirname(torch.__file__), "lib")
_images = {}


def compile_(defs, arch="sm_75", show=False):
    """cubin of the kernel for these macro values (needs no card)"""
    key = tuple(sorted(defs.items()))
    if key in _images:
        return _images[key]
    with os.add_dll_directory(_LIB):
        rt = ctypes.CDLL(os.path.join(_LIB, "nvrtc64_120_0.dll"))
    prog = ctypes.c_void_p(); src = "".join("#define %s %s\n" % (k, (repr(v) if isinstance(v, float) else str(int(v)))) for k, v in defs.items()) + SRC

    def ok(rc, what):
        if rc:
            n = ctypes.c_size_t(); rt.nvrtcGetProgramLogSize(prog, ctypes.byref(n)); b = ctypes.create_string_buffer(n.value); rt.nvrtcGetProgramLog(prog, b)
            raise RuntimeError("%s: %d\n%s" % (what, rc, b.value.decode(errors="replace")))
    ok(rt.nvrtcCreateProgram(ctypes.byref(prog), src.encode(), b"cell2.cu", 0, None, None), "create")
    opts = [("--gpu-architecture=" + arch).encode(), b"--std=c++17", b"--prec-div=false", b"--maxrregcount=128"]
    ok(rt.nvrtcCompileProgram(prog, len(opts), (ctypes.c_char_p * len(opts))(*opts)), "compile")
    n = ctypes.c_size_t(); ok(rt.nvrtcGetCUBINSize(prog, ctypes.byref(n)), "size"); b = ctypes.create_string_buffer(n.value); ok(rt.nvrtcGetCUBIN(prog, b), "cubin")
    _images[key] = b.raw; return b.raw


class Kernel2:
    def __init__(self, geo, rows, dev="cuda", m=1751, nslot=None, tables=None):
        self.T = tb = tables or Tables(geo, rows, m, nslot); self.geo, self.dev = geo, dev; B, n = tb.B, tb.n; self.B, self.n, self.dt = B, n, tb.dt
        r, dt = tb.dt / geo.dx, tb.dt
        self.defs = dict(N=n, MIR=int(geo.mirror), TWO=int(tb.any2), SHUNT=int(np.any(tb.G)), NG=len(geo.sgates), SCUT=tb.scut, NAV=NAV, DT=float(dt), DX=float(geo.dx), RR=float(r), FR=float(dt / TAU),
                         CM=float(1.0 - dt / TEE_353), KK=float(0.5 * dt * NU0_353 / TEE_353 / geo.dx), NU0=float(NU0_353), TEE=float(TEE_353), TAU=float(TAU))
        self.image = compile_(self.defs)
        torch.zeros(1, device=dev); self.cu = cu = ctypes.WinDLL("nvcuda.dll"); mod, fn, ctx = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p()
        cu.cuCtxGetCurrent(ctypes.byref(ctx)); assert ctx.value, "no context"
        self._ok(cu.cuModuleLoadData(ctypes.byref(mod), self.image), "load"); self._ok(cu.cuModuleGetFunction(ctypes.byref(fn), mod, b"go"), "function"); self.mod, self.fn = mod, fn
        a = ctypes.c_int(); cu.cuFuncGetAttribute(ctypes.byref(a), 4, fn); self.regs = a.value; cu.cuFuncGetAttribute(ctypes.byref(a), 0, fn); self.maxthreads = a.value
        cu.cuFuncGetAttribute(ctypes.byref(a), 1, fn); self.shared = a.value
        T = lambda x, t=torch.float64: torch.tensor(np.ascontiguousarray(x), dtype=t, device=dev)
        self.par = [T(x) for x in (tb.L, tb.WG, geo.PC, tb.GP, tb.GV, tb.G, tb.Z, tb.th)] + [T(tb.pres.astype(np.int32), torch.int32)]
        Hs = 1.0 + np.einsum("bg,gn->bn", tb.L[:, :, 0], tb.WG); st = np.zeros((B, 3, n + 1)); st[:, 0, :n] = Hs; self.st = T(st)
        ws = np.zeros((B, 5)); ws[:, 1], ws[:, 3] = NU0_353 * Hs[:, 0], NU0_353 * Hs[:, -1]; self.ws = T(ws)
        self.X = T(tb.lan, torch.int64); self.Q = T(np.zeros((B, n)))

    @staticmethod
    def _ok(rc, what):
        if rc:
            raise RuntimeError("%s failed: error %d of the driver" % (what, rc))

    def begin(self, tend):
        self.nb = nb = int(math.ceil(tend / (BLK * self.dt))); s1, s2, (kp, ki, ee) = self.T.times(nb); d = self.dev
        self.clock = [torch.tensor(x, dtype=torch.float64, device=d) for x in (s1, s2)] + [torch.tensor(x, dtype=torch.int32, device=d) for x in (kp, ki)] + [torch.tensor(ee, dtype=torch.float64, device=d)]
        self.out = torch.zeros(nb, self.B, len(NAMES), dtype=torch.float64, device=d); self.done = 0

    def advance(self, blocks):
        """one launch"""
        t = self.clock + self.par + [self.st, self.X, self.Q, self.ws, self.out]
        args = [ctypes.c_int(blocks), ctypes.c_int(self.done), ctypes.c_int(self.T.nl + 1), ctypes.c_int(self.B)] + [ctypes.c_uint64(x.data_ptr()) for x in t]
        ptr = (ctypes.c_void_p * len(args))(*[ctypes.cast(ctypes.pointer(a), ctypes.c_void_p) for a in args])
        self._ok(self.cu.cuLaunchKernel(self.fn, self.B, 1, 1, self.n + 1, 1, 1, 0, None, ptr, None), "launch"); self.done += blocks

    def run(self, tend, log=None, per_launch=0.12):
        """launches of about per_launch seconds each, so that the screen stays usable"""
        self.begin(tend); tic = time.time(); step, last = 1, time.time()
        while self.done < self.nb:
            k = min(step, self.nb - self.done); t0 = time.time(); self.advance(k); torch.cuda.synchronize(); s = time.time() - t0
            if k == step:
                step = int(max(1, min(4 * step, k * per_launch / max(s, 1e-4), 512)))
            if log and time.time() - last > 60:
                log("   %3.0f %%, %.0f s" % (100.0 * self.done / self.nb, time.time() - tic)); last = time.time()
        fin = (torch.isfinite(self.st[:, 0]).all(1) & torch.isfinite(self.st[:, 1]).all(1)).cpu().numpy(); sec = time.time() - tic
        o = {k: self.out[:, :, i].cpu().numpy() for i, k in enumerate(NAMES)}
        return dict(o, t=(np.arange(self.nb) + 1) * BLK * self.dt, dt=self.dt, finite=fin, x0speed=self.ws[:, 4].cpu().numpy(), seconds=sec, nsteps=self.nb * BLK, through_contact=self.Q.sum(1).cpu().numpy(),
                    state=[self.st[:, 0, :-1].cpu().numpy(), self.st[:, 1, :-1].cpu().numpy(), self.st[:, 2].cpu().numpy()])

    def close(self):
        self.cu.cuModuleUnload(self.mod); self.clock = self.par = self.out = None; torch.cuda.empty_cache()


if __name__ == "__main__":                                                  # compile only, no card
    import cell2 as M
    for g, two, sh in ((M.quarter(), 0, 0), (M.mirror(), 0, 1), (M.mirror(), 1, 1)):
        t = time.time()
        img = compile_(dict(N=g.n, MIR=int(g.mirror), TWO=two, SHUNT=sh, NG=len(g.sgates), SCUT=0 if g.mirror else CUT, NAV=NAV, DT=1.1e-3, DX=2.5e-3, RR=0.44, FR=3e-4, CM=0.99, KK=0.01, NU0=0.015, TEE=0.33, TAU=3.4))
        print(g.kind, "two", two, "shunt", sh, "cubin bytes", len(img), "%.1f s" % (time.time() - t))
