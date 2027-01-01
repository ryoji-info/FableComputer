# -*- coding: utf-8 -*-
"""ROUND 3: made from round 2's cell3_gpu.py by make4.py, which lists every change (the strip read, macro NSTRIP; with NSTRIP = 0 the kernel is round 2's).  Round 2's text:
The scheme of cell3.py as one kernel for the graphics card (compiled at run time with the nvrtc library that PyTorch brings).  Built from round 1's cell2_gpu.py.

One row = one thread block of M + 1 threads; thread f holds face f (left face of cell f) and cell f; thread M holds the face at the right end.  Double precision, the formulas and
the random numbers of cell3.py (sums of products are written differently: the two agree to rounding, not bit for bit).  Two barriers per step: phase 1 all faces, phase 2 all cells.
A row with more cells than one block can hold (about 670) is cut into PARTS blocks that overlap by HALO = 33 cells on each side; each launch then makes one record block of 32 steps, in
which a wrong value at a cut runs at most 32 cells far; every block writes back only its own cells, from one buffer into another.  Both blocks draw the same random numbers for the cells
they share, so the result does not depend on the cut (tested in t7_gpu.py).

    k = Kernel3(geo, rows, m=None, nslot=None);  res = k.run(tend)      the same result as Cell3(...).run(tend)
Everything on the card runs through common/with_gpu.py."""
import ctypes
import math
import os
import time

import numpy as np
import torch

import cell4 as C
from cell4 import BLK, NU0, TEE, VF, Tables

HALO = 33
SRC = r"""
typedef long long ll; typedef unsigned long long ull;
#define KV (NU0/TEE)
#define G2 (2.0*DT/(DX*8.0))
#define S3 1.7320508075688772
#define VF2 (VF*VF)
#define IVF2 (1.0/(VF*VF))
#define NLAN (M + 1 + 2*E)
#define FI __device__ __forceinline__
FI double inv(double a) { const double x = (double)(1.0f/(float)a); const double e = fma(-a, x, 1.0); return fma(x, fma(e, e, e), x); }
FI double rsq(double a) { const double x = (double)rsqrtf((float)a); const double e = fma(-a*x, x, 1.0); return fma(x*e, fma(e, 0.375, 0.5), x); }
FI void closure(double h, double p, double &R, double &u) { const double z = p*p*IVF2, y = fma(z, z, 4.0*h*h), s = y*rsq(y), r2 = 0.5*(z + s), i = rsq(r2); R = r2*i; u = p*i; }
__device__ __noinline__ double p_of(double h, double u) { double b = u/VF; b = fmin(fmax(b, -0.99999), 0.99999); return sqrt(h)*b*VF/sqrt(sqrt(1.0 - b*b)); }
FI double K_of(double h, double m, double g) { const double x = g*m; return (1.0 + x)*(1.0 + x)/((1.0 + 2.0*x)*S10SQ*h); }
FI void normals(ll &X, double &z1, double &z2) {
  ull x = (ull)X; x ^= x >> 12; x ^= x << 25; x ^= x >> 27; X = (ll)x; const ull o = x*2685821657736338717ULL;
  const double u1 = ((double)(unsigned int)(o >> 32) + 0.5)/4294967296.0, u2 = ((double)(unsigned int)o + 0.5)/4294967296.0;
  const double r = sqrt(-2.0*log(u1)); double s, c; sincos(6.283185307179586*u2, &s, &c); z1 = r*c; z2 = r*s; }
struct Wave { double l, su, Pl, A1, rho, den, kr; };
__device__ __noinline__ void waves(double h, double q, double K0, double m0, double E0, double Z, Wave &w) {
  const double u = q/h, mK = m0*K0;
#if LAWG
  const double b2 = u*u/VF2, g2 = sqrt(fmax(1.0 - b2, 1e-10)), G = 1.0/sqrt(g2), s0 = sqrt(h), d = 2.0 - b2, cc = u/d, qp = 2.0*s0*g2*g2/(G*d), A = qp*(VF2/(s0*G*G*G*d) + E0), kp = qp*m0*KV/h;
#else
  const double cc = u, A = K0*h, kp = KV;
#endif
  const double D = A + kp - cc*cc, X = D + 4.0/3.0*cc*cc, sX = sqrt(X), a = acos(fmin(fmax(S3*(cc*(D + 8.0/9.0*cc*cc) - 1.5*kp*u)/(X*sX), -1.0), 1.0))/3.0; double s, c; sincos(a, &s, &c); const double m = 2.0/3.0*cc;
  w.l = m + 2.0/S3*sX*c; const double lg = w.l*(m - sX*(s + c/S3)); w.su = -kp*u/lg; w.Pl = KV*u/w.l - KV; w.A1 = mK + Z*w.l; w.rho = (mK + Z*w.su)/w.A1; w.den = w.Pl*w.rho + KV + KV*lg/kp; w.kr = kp/KV; }
__device__ __noinline__ void source(double H0, double h, double q, double Pi, double mK, double Z, double J, double v, const Wave &w, double &hb, double &qb, double &Pb) {
  double a = (mK*(H0 - h) + Z*(J - q) + v)/w.A1, b = 0.0; const bool in = q > 0.0; const double Po = Pi + w.Pl*a; if (in) b = Po/w.den; a -= w.rho*b;
  hb = h + a + b; qb = q + w.l*a + w.su*b; Pb = in ? 0.0 : Po; }

extern "C" __global__ void go(const int nb, const int ib0, const int NL, const int NROW, const int NT, const double* TS, const int* kp, const int* ki, const double* ee,
    const double* LV, const double* WG, const double* WGF, const double* FG, const double* FGF, const double* GP, const double* GV, const double* GPF, const double* GVF, const double* GS, const double* RP, const double* WK,
    const double* SA, double* SB, const ll* XA, ll* XB, double* QQ, double* UF, double* OUT
#if NSTRIP
    , const double* WS
#endif
    )
{
  __shared__ double h_[M+2], w_[M+2], u_[M+2];
#if LAWG
  __shared__ double b_[M+2];
#endif
  __shared__ double wa[NWA], endc[2*(4 + NB)], cc[8 + 2*NB], ps[4], wk[E + 1];
  double *const fh = wa, *const fw = wa + (M+2), *const fq = wa + 2*(M+2), *const fb = wa + 3*(M+2), *const fP = wa + 4*(M+2);
  const int f = threadIdx.x, R = blockIdx.x/PARTS, part = blockIdx.x % PARTS;
#if PARTS == 1
  const int c0 = 0, o0 = 0, o1 = N;
#else
  const int o0 = (int)((ll)part*N/PARTS), o1 = (int)((ll)(part + 1)*N/PARTS); int c0_ = o0 - HALO; if (c0_ < 0) c0_ = 0; if (c0_ > N - M) c0_ = N - M; const int c0 = c0_;
#endif
  const int F = c0 + f; const bool cell = f < M, wl = part == 0 && f == 0, wr = part == PARTS - 1 && f == M, mine = cell && F >= o0 && F < o1, src = !MIR && wl;
  const double *Sh = SA + (size_t)R*3*(N+1), *Sq = Sh + (N+1), *SP = Sq + (N+1); const double *rp = RP + (size_t)R*8;
  const double Z = rp[0], th = rp[1], J = rp[2], itau = rp[3], kap = rp[4], cy = rp[5], G = cell ? GS[(size_t)R*N + F] : 0.0; const bool rc = SHUNT && rp[6] > 0.0, sh = SHUNT && G > 0.0, noisy = th > 0.0, two = E > 0 ? rc : sh;
  double h = 1.0, q = 0.0, u = 0.0, P = SP[F]; const ll* XR = XA + (size_t)R*(N + 1 + 2*E) + c0; ll X = XR[f], X2 = f < 2*E ? XR[M + 1 + f] : 0; double uf = src ? UF[R] : 0.0, sq = 0.0; if (f <= E) wk[f] = WK[f];
#if LAWG
  double Es = 0, C0 = 0, B = 0;
#define CLOSE { double r_; closure(h, q, r_, u); B = VF2*r_ + Es*h + C0; }
#define PUBLISH { h_[f+1] = h; w_[f+1] = q; u_[f+1] = u; b_[f+1] = B; if (f == 0) { h_[0] = h; w_[0] = -q; u_[0] = -u; b_[0] = B; } if (f == M-1) { h_[M+1] = h; w_[M+1] = -q; u_[M+1] = J == 0.0 ? -u : 2.0*J/h - u; b_[M+1] = B; } }
#else
#define CLOSE { u = q*inv(h); }
#define PUBLISH { h_[f+1] = h; w_[f+1] = q; u_[f+1] = u; if (f == 0) { h_[0] = h; w_[0] = -q; u_[0] = -u; } if (f == M-1) { h_[M+1] = h; w_[M+1] = 2.0*J - q; u_[M+1] = J == 0.0 ? -u : 2.0*J/h - u; } }
#endif
#define AR(k) (wa + (k)*(M+2))
#define ENDS(x) { if (f == 0) (x)[0] = (x)[1]; if (f == M-1) (x)[M+1] = (x)[M]; }
  if (cell) { h = Sh[F]; q = Sq[F]; }
  int lp = -1, li = -1; double le = -2.0;
#if NSTRIP
  double hsS = 0.0;                                                                              // round 3: mean of h_s over the strip
#endif
  double fr = 0, frf = 0, cG = 0, gF = 0, gS = 0, gG = 0, nf = 0, ns = 0, nh = 0, eps = 0, cps = 0;
#if LAWG
  double ch = 0, Ef = 0, Bf = 0, mr = 0, dV[NB], Vf[NB];
#else
  double dhs = 0, shs = 0, ck = 0, c1 = 0, cK2 = 0, dhh = 0, shh = 0, ek = 0, e1 = 0, eK2 = 0, dF[NB], sF[NB], dG[NB], sG[NB];
#endif
  for (int ib = 0; ib < nb; ib++) {
    double um = 0.0, low = 1e300, Y = 0.0, y = 0.0, Am = 0.0, Bm = 0.0;
#if NSTRIP
    double Sm = 0.0;
#endif
    for (int j = 0; j < 4; j++) {
      const int i = (ib0 + ib)*4 + j; const int k0 = kp[i], k1 = ki[i]; const double e0 = ee[i];
      if (k0 != lp || k1 != li || e0 != le) {                                                    // ---- what depends on the slow levels alone
        lp = k0; li = k1; le = e0; double Hs = 1.0, m = 1.0, K = 0.0, mK = 0.0, rate = 0.0, V[NB];
        if (cell) {
          for (int g = 0; g < NG; g++) { const double* l = LV + ((size_t)R*NG + g)*NL; Hs += (l[k0] + (l[k1] - l[k0])*e0)*WG[g*N + F]; }
          m = sqrt(Hs); const double a = K_of(Hs, m, GSS), b = K_of(Hs, m, GSG); K = a + (b - a)*FG[F]; mK = m*K; rate = itau + kap*G*VF2/(2.0*m); fr = DT*rate; eps = 0.0;
          double* en = f == 0 ? endc : endc + (4 + NB); const bool ed = f == 0 || f == M - 1; if (ed) { en[0] = Hs; en[1] = K; en[2] = m; }
          for (int k = 0; k < NB; k++) { const size_t c = ((size_t)k*NROW + R)*N + F; V[k] = GP[c]*mK + GV[c]; if (ed) en[4 + k] = GP[c] + GV[c]/mK; }
          AR(0)[f+1] = Hs; AR(1)[f+1] = K; AR(2)[f+1] = fr; AR(3)[f+1] = 0.5*log(Hs); ENDS(AR(0)) ENDS(AR(1)) ENDS(AR(2)) ENDS(AR(3))
#if LAWG
          Es = mK - VF2/(2.0*m); C0 = -VF2*m - Es*Hs; cG = -0.5*DT*G; gF = th*G2*rate*m; mr = 2.0*RR*m; if (J != 0.0) eps = fr*p_of(Hs, J/Hs); if (ed) en[3] = Es;
#else
          cG = -0.5*DT*G*mK; gF = th*G2*rate/m; if (J != 0.0) eps = 0.5*fr*J/Hs;
#endif
          gG = sqrt(th*G2*G);
        }
        __syncthreads();
        const double Hl = AR(0)[f], Hr = AR(0)[f+1]; frf = 0.5*(AR(2)[f] + AR(2)[f+1]); const double hh = 0.5*(Hl + Hr);
#if NSTRIP
        if (wl || wr) { hsS = 0.0; for (int k = 0; k < NSTRIP; k++) hsS += WS[k]*AR(0)[wr ? M - k : 1 + k]; }
#endif
#if LAWG
        { double hf = 1.0; for (int g = 0; g < NG; g++) { const double* l = LV + ((size_t)R*NG + g)*NL; hf += (l[k0] + (l[k1] - l[k0])*e0)*WGF[g*(N+1) + F]; }
          const double mf = sqrt(hf), a = K_of(hf, mf, GSS), b = K_of(hf, mf, GSG), mKf = mf*(a + (b - a)*FGF[F]); Ef = mKf - VF2/(2.0*mf); Bf = -VF2*mf - Ef*hf; ch = hf - hh;
          for (int k = 0; k < NB; k++) { const size_t c = ((size_t)k*NROW + R)*(N+1) + F; Vf[k] = GPF[c]*mKf + GVF[c]; }
          cps = J != 0.0 ? 0.5*frf*p_of(hf, J/hf) : 0.0; gS = (F > SCUT && F < N) ? th*G2*NU0/(TEE*TEE)*0.5*rsq(hf) : 0.0; }
#else
        const double Kl = AR(1)[f], Kr = AR(1)[f+1], dl = AR(3)[f+1] - AR(3)[f];
        dhs = Hr - Hl; shs = Hr + Hl; ck = 0.25*(Kr + Kl); cK2 = 0.25*(Kr - Kl); c1 = ck*0.5*dl + cK2; cps = 0.25*frf*J/hh; gS = (F > SCUT && F < N) ? th*G2*NU0/(TEE*TEE)*0.5/sqrt(hh) : 0.0;
        __syncthreads();
        AR(0)[f] = hh; AR(1)[f] = 0.5*(Kl + Kr); AR(2)[f] = dl;
        __syncthreads();
        if (cell) { dhh = AR(0)[f+1] - AR(0)[f]; shh = AR(0)[f+1] + AR(0)[f]; ek = 0.25*(AR(1)[f+1] + AR(1)[f]); eK2 = 0.25*(AR(1)[f+1] - AR(1)[f]); e1 = ek*0.25*(AR(2)[f+1] + AR(2)[f]) + eK2; }
#endif
        __syncthreads();
        if (cell) for (int k = 0; k < NB; k++) {                                                 // the fast voltages: law G as potentials V, law M as densities V/(m K)
#if LAWG
          AR(k)[f+1] = V[k];
#else
          AR(k)[f+1] = V[k]/mK;
#endif
          ENDS(AR(k)) }
        __syncthreads();
#if LAWG
        for (int k = 0; k < NB; k++) dV[k] = AR(k)[f+1] - AR(k)[f];
#else
        for (int k = 0; k < NB; k++) { dF[k] = AR(k)[f+1] - AR(k)[f]; sF[k] = AR(k)[f+1] + AR(k)[f]; }
        __syncthreads();
        for (int k = 0; k < NB; k++) AR(k)[f] = 0.5*sF[k];
        __syncthreads();
        if (cell) for (int k = 0; k < NB; k++) { dG[k] = AR(k)[f+1] - AR(k)[f]; sG[k] = AR(k)[f+1] + AR(k)[f]; }
#endif
        if (!MIR && f == 1) { cc[0] = fr; cc[1] = eps;
#if !LAWG
          cc[2] = dhh; cc[3] = shh; cc[4] = ek; cc[5] = e1; cc[6] = eK2; for (int k = 0; k < NB; k++) { cc[8 + 2*k] = dG[k]; cc[9 + 2*k] = sG[k]; }
#endif
        }
        if (cell) { CLOSE PUBLISH }
        __syncthreads();
      }
      if (noisy) {                                                                               // ---- random increments per step for the next 8 steps
        double *const r1 = wa, *const r2 = wa + NLAN, *const r3 = wa + 2*NLAN; double z1, z2; normals(X, z1, z2); r1[f] = z1; r2[f] = z2; if (f < 2*E) { normals(X2, z1, z2); r1[M+1+f] = z1; r2[M+1+f] = z2; }
        if (two) { normals(X, z1, z2); r3[f] = z1; if (f < 2*E) { normals(X2, z1, z2); r3[M+1+f] = z1; } }
        __syncthreads();
        double s1 = wk[0]*r1[f+E], s2 = wk[0]*r2[f+E], s3 = 0.0; for (int k = 1; k <= E; k++) { const double w = wk[k]; s1 += w*(r1[f+E-k] + r1[f+E+k]); s2 += w*(r2[f+E-k] + r2[f+E+k]); }
        if (sh) { s3 = wk[0]*r3[f+E]; for (int k = 1; k <= E; k++) s3 += wk[k]*(r3[f+E-k] + r3[f+E+k]); }
#if LAWG
        nf = cell ? sqrt(gF/h)*s1 : 0.0;
#else
        nf = cell ? sqrt(gF*h)*s1 : 0.0;
#endif
        ns = gS > 0.0 ? sqrt(gS*(h_[f] + h_[f+1]))*s2 : 0.0; nh = gG*s3; if (!MIR && f == 1) ps[3] = nf; if (src && j == 0) ps[0] = sqrt(2.0*th*Z/(32.0*DT))*r1[M + 2*E];
        __syncthreads();
      }
      else if (!MIR) { if (f == 1) ps[3] = 0.0; if (f == 0) ps[0] = 0.0; }
      const double *p1 = TS + (size_t)16*i;
      for (int s = 0; s < 8; s++) {
        double a1[NB]; for (int k = 0; k < NB; k++) a1[k] = p1[(size_t)k*NT + 2*s + 1];
        {                                                                                        // ---- phase 1: faces
          const double hl = h_[f], hr = h_[f+1], ul = u_[f], ur = u_[f+1], A = hl + hr;
          if (s > 0) P = fma(CM, P, KK*A*(ur - ul)) + ns;
          if (!MIR && (f == 1 || f == 2)) ps[f] = P;
#if LAWG
          double dB = b_[f+1] - b_[f]; for (int k = 0; k < NB; k++) dB -= a1[k]*dV[k];
          const double Fh = 0.5*(A - RR*(hr*ur - hl*ul)) + ch; double Fp = (0.5 - 0.25*frf)*(w_[f] + w_[f+1]) - 0.5*RR*dB + cps, Fu, Rr; const bool wall = f == 0 || f == M; if (wall) Fp = (wr && J != 0.0) ? p_of(Fh, J/Fh) : 0.0;
          closure(Fh, Fp, Rr, Fu); double FB = VF2*Rr + Ef*Fh + Bf; for (int k = 0; k < NB; k++) FB -= a1[k]*Vf[k];
          fh[f] = Fh; fw[f] = Fp; fq[f] = wall ? (wr ? J : 0.0) : Fh*Fu; fb[f] = FB; fP[f] = P;
#else
          const double dh = hr - hl, ql = w_[f], qr = w_[f+1]; double dD = dh - dhs, sD = A - shs; for (int k = 0; k < NB; k++) { dD -= a1[k]*dF[k]; sD -= a1[k]*sF[k]; }
          const double t = A*(ck*dD + c1*sD) + cK2*dD*dh + (qr*ur - ql*ul);
          double Fq = (0.5 - 0.25*frf)*(qr + ql) + A*cps - 0.5*RR*t; const double Fh = 0.5*(A - RR*(qr - ql)); if (f == 0) Fq = 0.0; if (f == M) Fq = wr ? J : 0.0;
          fh[f] = Fh; fq[f] = Fq; fw[f] = Fq*Fq*inv(Fh) - P;
#endif
        }
        double ho1 = 0.0, wo1 = 0.0, uo1 = 0.0; if (src) { ho1 = h_[2]; wo1 = w_[2]; uo1 = u_[2]; }
        __syncthreads();
        if (cell) {                                                                              // ---- phase 2: cells
          double hL = fh[f], qL = fq[f], wL = fw[f]; const double hR = fh[f+1], qR = fq[f+1], wR = fw[f+1];
          double hi, qi, Pi, Pb = 0.0, H0; Wave w; const double hs0 = endc[0], K0 = endc[1], m0 = endc[2], E0 = endc[3];
#if LAWG
          double BL = fb[f]; const double BR = fb[f+1];
#endif
          if (src) {                                                                             // first state at x = 0
            hi = 1.5*h - 0.5*ho1; qi = 1.5*h*u - 0.5*ho1*uo1; Pi = 2.0*ps[1] - ps[2]; waves(hi, qi, K0, m0, E0, Z, w); H0 = hs0; for (int k = 0; k < NB; k++) H0 += p1[(size_t)k*NT + 2*s]*endc[4 + k];
            source(H0, hi, qi, Pi, m0*K0, Z, J, ps[0], w, hL, qL, Pb);
#if LAWG
            wL = p_of(hL, qL/hL); double Rr, uu; closure(hL, wL, Rr, uu); BL = VF2*Rr + Ef*hL + Bf; for (int k = 0; k < NB; k++) BL -= a1[k]*Vf[k];
#else
            wL = qL*qL/hL - ps[1];                                                               // with - P at face 1 on both sides the stress is left out here
#endif
          }
          const double S = hL + hR;
#if LAWG
          const double iS = inv(S), sp = wL + wR; h -= RR*(qR - qL); q += eps - RR*(BR - BL) - 0.5*fr*sp + (src ? 0.0 : mr*iS*(fP[f+1] - fP[f])) + nf;
          if (sh) { const double g = cG*(BL + BR); q -= cy*fmax(g, 0.0)*sp*iS; h += g + nh; sq += g + nh; }
#else
          const double dS = hR - hL; double dD = dS - dhh, sD = S - shh; for (int k = 0; k < NB; k++) { dD -= a1[k]*dG[k]; sD -= a1[k]*sG[k]; }
          const double t = S*(ek*dD + e1*sD) + eK2*dD*dS + (wR - wL);
          h -= RR*(qR - qL); q += S*eps - RR*t - 0.5*fr*(qR + qL) + nf;
          if (sh) { const double g = sD*cG; q += cy*fmin(g, 0.0)*(qR + qL)*inv(S); h += g + nh; sq += g + nh; }
#endif
          if (src) {                                                                             // second state at x = 0, from the new values of the cells 0 and 1 without the stress
#if LAWG
            const double hn1 = ho1 - RR*(fq[2] - qR), pn1 = wo1 + cc[1] - RR*(fb[2] - BR) - 0.5*cc[0]*(wR + fw[2]) + ps[3]; double Rr, un; closure(hn1, pn1, Rr, un); const double qn1 = hn1*un; closure(h, q, Rr, un); const double qn0 = h*un;
#else
            const double h2r = fh[2], q2r = fq[2], S1 = hR + h2r, d1 = h2r - hR; double D1 = d1 - cc[2], D2 = S1 - cc[3]; for (int k = 0; k < NB; k++) { D1 -= a1[k]*cc[8 + 2*k]; D2 -= a1[k]*cc[9 + 2*k]; }
            const double t1 = S1*(cc[4]*D1 + cc[5]*D2) + cc[6]*D1*d1 + ((fw[2] + ps[2]) - (wR + ps[1])), hn1 = ho1 - RR*(q2r - qR), qn1 = wo1 + S1*cc[1] - RR*t1 - 0.5*cc[0]*(q2r + qR) + ps[3], qn0 = q;
#endif
            const double hm = 0.5*(hi + 1.5*h - 0.5*hn1), qm = 0.5*(qi + 1.5*qn0 - 0.5*qn1) + 0.5*RR*w.kr*(ps[1] + 0.5*Pi - 1.5*Pb); H0 = hs0; for (int k = 0; k < NB; k++) H0 += a1[k]*endc[4 + k];
            double h2, q2, P2; waves(hm, qm, K0, m0, E0, Z, w); source(H0, hm, qm, Pi, m0*K0, Z, J, ps[0], w, h2, q2, P2); const double u2 = q2/h2, dq = q2 - qL;
#if LAWG
            const double p2 = p_of(h2, u2); double R2, Rb, uu; closure(h2, p2, R2, uu); closure(hL, wL, Rb, uu); h += RR*dq; q += RR*(VF2*(R2 - Rb) + E0*(h2 - hL)) - 0.5*fr*(p2 - wL) + mr*iS*(ps[1] - P2);
#else
            h += RR*dq; q += RR*(q2*u2 - (wL + ps[1]) + 0.5*K0*(h2 - hL)*(h2 + hL)) - 0.5*fr*dq + eps*(h2 - hL) + RR*(ps[1] - P2);
#endif
            P = P2; uf = fmax(uf, fabs(u2));
          }
          CLOSE if (mine) { um = fmax(um, fabs(u)); low = fmin(low, h); } PUBLISH
        }
        __syncthreads();
      }
      P = fma(CM, P, KK*(h_[f] + h_[f+1])*(u_[f+1] - u_[f])) + ns;                               // stress of the last step
      if (wl || wr) {                                                                            // ---- the read at the ends
        const int c = wr ? M : 1; const double *en = wr ? endc + (4 + NB) : endc, H = h_[c], Q = H*u_[c]; double r0 = en[0], rm = en[0]; for (int k = 0; k < NB; k++) { r0 += p1[(size_t)k*NT + 16]*en[4 + k]; rm += p1[(size_t)k*NT + 17]*en[4 + k]; }
        y = H - r0; Y += 0.25*y; Am += 0.25*(H + (wr ? RR*(Q - J) : -RR*Q) - rm); Bm += 0.25*P;
#if NSTRIP
        double sm = -hsS; for (int k = 0; k < NSTRIP; k++) sm += WS[k]*h_[wr ? M - k : 1 + k]; Sm += 0.25*sm;
#endif
      }
    }
    // ---- record
    double* O = OUT + ((size_t)(ib0 + ib)*NROW*PARTS + blockIdx.x)*NOUT;
    if (wr) { O[0] = y; O[1] = Y; O[5] = h_[M]; O[10] = Am; O[11] = Bm; }
    if (wl) { O[2] = y; O[3] = Y; O[6] = h_[1]; O[12] = Am; O[13] = Bm; }
#if NSTRIP
    if (wr) O[14] = Sm; if (wl) O[15] = Sm;
#endif
    if (f == 0) { if (MIR) { if (c0 <= N/2 - 1 && c0 + M > N/2) O[4] = 0.5*(h_[N/2 - c0] + h_[N/2 + 1 - c0]); } else if (part == 0) O[4] = 1.5*h_[1] - 0.5*h_[2]; }
    if (cell) { AR(0)[f] = um; AR(1)[f] = low; AR(2)[f] = mine ? h : 0.0; }
    __syncthreads();
    if (f < 32) { double m1 = 0.0, m2 = 1e300, m4 = 0.0; for (int n = f; n < M; n += 32) { m1 = fmax(m1, AR(0)[n]); m2 = fmin(m2, AR(1)[n]); m4 += AR(2)[n]; } u_[f + 1] = m1; u_[f + 33] = m2; w_[f + 1] = m4; }
    __syncthreads();
    if (f == 0) { double m1 = 0.0, m2 = 1e300, m4 = 0.0; for (int n = 0; n < 32; n++) { m1 = fmax(m1, u_[n + 1]); m2 = fmin(m2, u_[n + 33]); m4 += w_[n + 1]; } O[7] = m1; O[8] = m2; O[9] = m4*DX;
#if NSTRIP
      ps[0] = m1; ps[1] = m2;
#endif
    }
    __syncthreads();
#if NSTRIP
    if (mine) { if (um == ps[0]) cc[0] = F; if (low == ps[1]) cc[1] = F; }                       // round 3: where the extremes are (mirrored cells do not use ps and cc)
#endif
    if (cell) PUBLISH
    __syncthreads();
#if NSTRIP
    if (f == 0) { O[16] = cc[0]; O[17] = cc[1]; }
    __syncthreads();
#endif
  }
  if (mine) { double *Th = SB + (size_t)R*3*(N+1); Th[F] = h; Th[(N+1) + F] = q; if (sh) QQ[(size_t)R*N + F] += sq*DX; }
  if ((F >= o0 && F < o1) || wr) SB[(size_t)R*3*(N+1) + 2*(N+1) + F] = P;
  ll* XW = XB + (size_t)R*(N + 1 + 2*E) + c0; XW[f] = X; if (f < 2*E) XW[M + 1 + f] = X2; if (src) UF[R] = uf;
}
"""

_LIB = os.path.join(os.path.dirname(torch.__file__), "lib")
_images = {}


def compile_(defs, arch="sm_75", regs=128):
    """cubin of the kernel for these macro values (needs no card)"""
    key = tuple(sorted(defs.items())) + (regs,)
    if key in _images:
        return _images[key]
    with os.add_dll_directory(_LIB):
        rt = ctypes.CDLL(os.path.join(_LIB, "nvrtc64_120_0.dll"))
    prog = ctypes.c_void_p(); src = "".join("#define %s %s\n" % (k, (repr(v) if isinstance(v, float) else str(int(v)))) for k, v in defs.items()) + SRC

    def ok(rc, what):
        if rc:
            n = ctypes.c_size_t(); rt.nvrtcGetProgramLogSize(prog, ctypes.byref(n)); b = ctypes.create_string_buffer(n.value); rt.nvrtcGetProgramLog(prog, b)
            raise RuntimeError("%s: %d\n%s" % (what, rc, b.value.decode(errors="replace")))
    ok(rt.nvrtcCreateProgram(ctypes.byref(prog), src.encode(), b"cell3.cu", 0, None, None), "create")
    opts = [("--gpu-architecture=" + arch).encode(), b"--std=c++17", b"--prec-div=false", b"--maxrregcount=%d" % regs]
    ok(rt.nvrtcCompileProgram(prog, len(opts), (ctypes.c_char_p * len(opts))(*opts)), "compile")
    n = ctypes.c_size_t(); ok(rt.nvrtcGetCUBINSize(prog, ctypes.byref(n)), "size"); b = ctypes.create_string_buffer(n.value); ok(rt.nvrtcGetCUBIN(prog, b), "cubin")
    _images[key] = b.raw; return b.raw


def registers(M):
    """registers per thread that M + 1 threads may use: a multiprocessor has 4 parts of 16,384 registers, a thread group of 32 lives in one of them"""
    warps = int(math.ceil((M + 1) / 32)); return min(128, 16384 // int(math.ceil(warps / 4)) // 32 // 8 * 8)


def layout(tb, parts=None):
    """number of blocks per row, cells per block, doubles of the shared work area; the fewest blocks that fit the 48 kB of shared memory and 1,024 threads"""
    n, E, G = tb.n, tb.E, tb.law == "G"; keep, faces = (4, 5) if G else (3, 4)
    for p in ([parts] if parts else range(1, 9)):
        M = n if p == 1 else min(n, n // p + 1 + 2 * HALO if p > 2 else (n + 1) // 2 + HALO); nwa = max(faces * (M + 2), tb.NB * (M + 2), 3 * (M + 1 + 2 * E)); size = 8 * (keep * (M + 2) + nwa + 2 * (4 + tb.NB) + 8 + 2 * tb.NB + 4 + E + 1)
        if size <= 49152 - 64 and M + 1 <= 1024 and M + 1 >= max(2 * E, 66):
            return p, M, nwa, size
    raise SystemExit("no layout for %d cells in %s blocks" % (n, parts or "up to 8"))


def defines(geo, tb, parts, M, nwa):
    r, dt = tb.dt / geo.dx, tb.dt; S = geo.stack
    return dict(N=tb.n, M=M, PARTS=parts, HALO=HALO, NWA=nwa, E=tb.E, NB=tb.NB, LAWG=int(tb.law == "G"), MIR=int(geo.mirror), SHUNT=int(tb.shunt), NG=len(geo.gates), SCUT=tb.scut, NOUT=len(geo.names()), NSTRIP=geo.nstrip, DT=float(dt), DX=float(geo.dx), RR=float(r), CM=float(1.0 - dt / TEE), KK=float(0.5 * dt * NU0 / TEE / geo.dx),
                NU0=float(NU0), TEE=float(TEE), VF=float(VF), S10SQ=float(C._S10 ** 2), GSS=float(S.gS), GSG=float(S.gG))


class Kernel3:
    def __init__(self, geo, rows, dev="cuda", m=None, nslot=None, tables=None, parts=None, state=None):
        self.T = tb = tables or Tables(geo, rows, m, nslot); self.geo, self.dev = geo, dev; B, n = tb.B, tb.n; self.B, self.n, self.dt = B, n, tb.dt; self.parts, self.M, nwa, self.shared = layout(tb, parts)
        assert self.parts == 1 or not (tb.noise and np.any(tb.Z > 0)), "a cell in several blocks with a noisy series contact is not built"
        assert geo.nstrip <= self.M - HALO or self.parts == 1; self.image = compile_(defines(geo, tb, self.parts, self.M, nwa), regs=registers(self.M))
        torch.zeros(1, device=dev); self.cu = cu = ctypes.WinDLL("nvcuda.dll"); mod, fn, ctx = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p(); cu.cuCtxGetCurrent(ctypes.byref(ctx)); assert ctx.value, "no context"
        self._ok(cu.cuModuleLoadData(ctypes.byref(mod), self.image), "load"); self._ok(cu.cuModuleGetFunction(ctypes.byref(fn), mod, b"go"), "function"); self.mod, self.fn = mod, fn; a = ctypes.c_int(); at = {}
        for k, i in (("maxthreads", 0), ("shared", 1), ("local", 3), ("regs", 4)):
            cu.cuFuncGetAttribute(ctypes.byref(a), i, fn); at[k] = a.value
        self.at = at; T = lambda x, t=torch.float64: torch.tensor(np.ascontiguousarray(x), dtype=t, device=dev)
        rp = np.stack([tb.Z, tb.th, tb.J, 1.0 / tb.tau, tb.kap, tb.cy, tb.G.max(1), np.zeros(B)], 1)
        self.par = [T(x) for x in (tb.L, tb.WG, tb.WGf, geo.f, geo.ff, tb.GP, tb.GV, tb.GPf, tb.GVf, tb.G, rp, tb.w)]; self.WS = [T(geo.ws)] if geo.nstrip else []
        st = tb.first() if state is None else np.array(state, float); self.st = [T(st)]; self.X = [T(tb.lan, torch.int64)]
        if self.parts > 1:
            self.st.append(self.st[0].clone()); self.X.append(self.X[0].clone())
        self.Q, self.uf = T(np.zeros((B, n))), T(np.zeros(B)); self.now = 0

    @staticmethod
    def _ok(rc, what):
        if rc:
            raise RuntimeError("%s failed: error %d of the driver" % (what, rc))

    def begin(self, tend):
        self.nb = nb = int(math.ceil(tend / (BLK * self.dt))); s, (kp, ki, ee) = self.T.times(nb); d = self.dev; self.nt = s.shape[1]
        self.clock = [torch.tensor(s, dtype=torch.float64, device=d)] + [torch.tensor(x, dtype=torch.int32, device=d) for x in (kp, ki)] + [torch.tensor(ee, dtype=torch.float64, device=d)]
        self.out = torch.zeros(nb, self.B * self.parts, len(self.geo.names()), dtype=torch.float64, device=d); self.done = 0

    def advance(self, blocks):
        """one launch (several blocks per row: one record block of 32 steps)"""
        i, o = (self.now, 1 - self.now) if self.parts > 1 else (0, 0); assert self.parts == 1 or blocks == 1
        t = self.clock + self.par + [self.st[i], self.st[o], self.X[i], self.X[o], self.Q, self.uf, self.out] + self.WS
        args = [ctypes.c_int(blocks), ctypes.c_int(self.done), ctypes.c_int(self.T.nl + 1), ctypes.c_int(self.B), ctypes.c_int(self.nt)] + [ctypes.c_uint64(x.data_ptr()) for x in t]
        ptr = (ctypes.c_void_p * len(args))(*[ctypes.cast(ctypes.pointer(a), ctypes.c_void_p) for a in args])
        self._ok(self.cu.cuLaunchKernel(self.fn, self.B * self.parts, 1, 1, self.M + 1, 1, 1, 0, None, ptr, None), "launch"); self.done += blocks; self.now = o

    def run(self, tend, log=None, per_launch=0.12):
        """launches of about per_launch seconds each, so that the screen stays usable"""
        self.begin(tend); tic = time.time(); step, last = 1, time.time()
        while self.done < self.nb:
            k = min(step, self.nb - self.done); t0 = time.time()
            if self.parts == 1:
                self.advance(k)
            else:
                for _ in range(k):
                    self.advance(1)
            torch.cuda.synchronize(); s = time.time() - t0
            if k == step:
                step = int(max(1, min(4 * step, k * per_launch / max(s, 1e-4), 512)))
            if log and time.time() - last > 60:
                log("   %3.0f %%, %.0f s" % (100.0 * self.done / self.nb, time.time() - tic)); last = time.time()
        sec = time.time() - tic; o = self.merge(self.out.cpu().numpy())
        return dict(o, t=(np.arange(self.nb) + 1) * BLK * self.dt, dt=self.dt, x0speed=self.uf.cpu().numpy(), seconds=sec, nsteps=self.nb * BLK, through_contact=self.Q.sum(1).cpu().numpy(), state=self.st[self.now].cpu().numpy())

    def merge(self, x):
        """the record of a row from its blocks"""
        p, n, B = self.parts, self.n, self.B
        if p == 1:
            return {k: x[:, :, i] for i, k in enumerate(self.geo.names())}
        x = x.reshape(len(x), B, p, -1); o = {}; pick = lambda i, w: np.take_along_axis(x[:, :, :, i], w[:, :, None], 2)[:, :, 0]; c = [min(max(k * n // p - HALO, 0), n - self.M) for k in range(p)]; mid = [k for k in range(p) if c[k] <= n // 2 - 1 and c[k] + self.M > n // 2][0] if self.geo.mirror else 0
        for i, k in enumerate(self.geo.names()):
            o[k] = pick(i, x[:, :, :, 7].argmax(2)) if k == "ium" else pick(i, x[:, :, :, 8].argmin(2)) if k == "ilow" else x[:, :, :, i].max(2) if k == "umax" else x[:, :, :, i].min(2) if k == "low" else x[:, :, :, i].sum(2) if k == "charge" else x[:, :, mid, i] if k == "mid" else x[:, :, p - 1 if k in ("yr", "yr_mean", "hr", "ar", "br", "sr") else 0, i]
        return o

    def close(self):
        self.cu.cuModuleUnload(self.mod); self.clock = self.par = self.out = self.st = self.X = self.Q = None; torch.cuda.empty_cache()


if __name__ == "__main__":                                                  # compile only, no card
    q, mi = C.quarter(240), C.mirror(480); mc = (255.0, 50.0, 110.0); mm = C.mirror(C.cells_for(mc), mc); m2 = C.mirror(2 * C.cells_for(mc), mc); clk = [("TL", 1, -0.1), ("TR", 1, 0.1)]
    for g, r in ((q, C.row(dict(Ss=[0.0]), [("T", 1, 0.1)], "P", law="M", W=1.0, seed=1)), (q, C.row(dict(Ss=[0.0]), [("T", 1, 0.1)], "P", W=1.0, seed=1)), (mi, C.row(dict(Si=[0.0]), clk, law="M", gc=0.7, lc=220.0, W=1.0, seed=1)), (mi, C.row(dict(Si=[0.0]), clk, gc=0.7, lc=220.0, W=1.0, seed=1)),
                 (mm, C.row(dict(Si=[0.0]), clk, gc=0.7, lc=220.0, W=1.0, seed=1)), (m2, C.row(dict(Si=[0.0]), clk, gc=0.7, lc=220.0, W=1.0, seed=1))):
        t = time.time(); tb = Tables(g, [r]); p, M, nwa, sh = layout(tb); img = compile_(defines(g, tb, p, M, nwa), regs=registers(M))
        print(g.kind, g.n, "cells, law", tb.law, "blocks per row", p, "cells per block", M, "E", tb.E, "shared bytes", sh, "cubin bytes", len(img), "%.1f s" % (time.time() - t), flush=True)
