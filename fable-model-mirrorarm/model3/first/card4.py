# -*- coding: utf-8 -*-
"""The step of sim4.py as one program for the graphics processor: laws M and G.  Made by make4.py from round 2's card3.py on 24 December 2026: new are the strip read (STRIP, NW, NY) and the stop after a chunk (after).  Round 2's head: (one group of threads per row, one thread per grid node, 800 steps per start;
compiled at the start by nvrtc from torch's folder, started through nvcuda, both by ctypes).  Same equations, same order of the two stages, same random numbers as sim4.py (tests T7 and TC5).
Only for processes started through common\\with_gpu.py.          run(job, ...) returns the dict of sim4.run.

Compile-time switches: LAWG law; MIR geometry; FLUX end nodes; SHUNT side contact; CARRY what leaving and entering fluid carries; NOISE; NX numbers of the smoothing beyond each end (0 = none); HARM fast voltages with a
phase or at 2 THz; DRIFT a drift in the quarter cell; REST levels that move.  Per row: form, end, Z_s, J, 1/tau, kappa v_F^2/2, profiles."""
import ctypes as ct
import glob
import os
import time

import numpy as np

import cell4 as M
from cell4 import NU0, TEE, VF, VF2, ZU

SRC = r"""
typedef unsigned int u32;
#define JC (MIR ? (NN-1)/2 : 0)

__device__ __forceinline__ void philox(u32 c0, u32 c1, u32 k0, u32 k1, u32* r) {
  u32 x0 = c0, x1 = c1, x2 = 0u, x3 = 0u;
  for (int i = 0; i < 10; i++) {
    const u32 h0 = __umulhi(0xD2511F53u, x0), l0 = 0xD2511F53u * x0, h1 = __umulhi(0xCD9E8D57u, x2), l1 = 0xCD9E8D57u * x2;
    const u32 y0 = h1 ^ x1 ^ k0, y2 = h0 ^ x3 ^ k1;
    x0 = y0; x1 = l1; x2 = y2; x3 = l0; k0 += 0x9E3779B9u; k1 += 0xBB67AE85u;
  }
  r[0] = x0; r[1] = x1; r[2] = x2; r[3] = x3;
}

__device__ __forceinline__ double normal(u32 r, const double* zt) {
  const u32 v = r & 0x7fffffffu; double z;
  if (v < 64u) z = zt[2 * v];
  else { const int e = 31 - __clz(v); const u32 seg = (v >> (e - 6)) & 63u, rem = v & ((1u << (e - 6)) - 1u); const int id = (e - 5) * 64 + (int)seg; z = zt[2 * id] + zt[2 * id + 1] * (double)rem; }
  return (r >> 31) ? z : -z;
}

__device__ __forceinline__ double gfac(double u) { const double b = u * (1.0 / VF_); return 1.0 / sqrt(sqrt(1.0 - b * b)); }     // (1 - b^2)^(-1/4)
__device__ __forceinline__ double p_of(double u, double h) { return sqrt(h) * u * gfac(u); }
__device__ __forceinline__ double u_of(double p, double h, double* shG) {           // speed; shG = sqrt(h) G
  const double s = sqrt(h), X = p / (VF_ * s), X2 = X * X; *shG = s * sqrt(0.5 * (X2 + sqrt(X2 * X2 + 4.0))); return p / *shG;
}

__device__ __noinline__ void closeend(double hp, double qp, double Pp, double H0, double K, double m, double Es, double Zs, double J, int press, double* ho, double* qo, double* Po) {
  const double k = K0_, u = qp / hp, z = Zs / (m * K), r = H0 - hp - z * (qp - J); double lf, ls, Pl, Ps;
  if (LAWG) {
    const double b2 = u * u / VF2_, e = 1.0 - 0.5 * b2, rr = (1.0 - b2) / e, G = gfac(u), sh = sqrt(hp), a = 0.5 * u / e, Ap = sh * rr / G, Bh = VF2_ * G * rr / (2 * sh) + Es, kk = Ap * k * m / hp, cc = Ap * Bh + kk;
    lf = a + sqrt(cc); ls = kk * u / (cc - a * a);
    for (int i = 0; i < 3; i++) {
      lf -= (lf * (lf - a) * (lf - a) - cc * lf + kk * u) / ((lf - a) * (lf - a) + 2 * lf * (lf - a) - cc);
      ls -= (ls * (ls - a) * (ls - a) - cc * ls + kk * u) / ((ls - a) * (ls - a) + 2 * ls * (ls - a) - cc);
    }
    Pl = hp / m * (Bh - (lf - a) * (lf - a) / Ap); Ps = hp / m * (Bh - (ls - a) * (ls - a) / Ap);
  } else {
    const double c2 = K * hp, v0 = sqrt(c2 + k); double t = v0 + u; if (t < 0.05) t = 0.05;
    lf = u + v0 - u * k / (2 * v0 * t); const double D = c2 + k - u * u; double s = k / D; s = (k - 2 * s * s * u * u + s * s * s * u * u) / D;
    ls = s * u; Pl = c2 - (lf - u) * (lf - u); Ps = c2 - (u - ls) * (u - ls);
  }
  if (qp > 0) {
    const double pr = Pl / Ps, a = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)), b = -(Pp + Pl * a) / Ps, q = qp + lf * a + ls * b;
    *ho = H0 - z * (q - J); *qo = q; *Po = 0.0;
  } else {
    double x = r / (1 + z * lf);
    if (press) for (int i = 0; i < 4; i++) { const double Hc = H0 - z * (qp + lf * x - J); x = x - (0.5 * K * (hp + x) * (hp + x) - Pp - Pl * x - 0.5 * K * Hc * Hc) / (K * (hp + x) - Pl + K * Hc * z * lf); }
    const double q = qp + lf * x;
    *ho = press ? hp + x : H0 - z * (q - J); *qo = q; *Po = Pp + Pl * x;
  }
}

extern "C" __global__ void steps(const double* GE, const double* RP, const double* RX, const double* LV, const u32* SD, const double* TB, const int* KB, const double* ZT, const double* GW, double* ST, double* Y, double* OUT, int nt, u32 n0) {
  const int b = blockIdx.x, j = threadIdx.x;
  __shared__ double sm[(DRIFT ? 10 : STRIP ? 9 : 8) * NN];
  double *sd = sm + (STRIP ? 8 : 0) * NN;                    // h - h_s of the nodes, for the mean over the strip (no drift in a cell with a strip)
  double *aq = sm, *aA = sm + NN, *aC = sm + 2 * NN, *au = sm + 3 * NN, *bq = sm + 4 * NN, *bA = sm + 5 * NN, *bC = sm + 6 * NN, *bu = sm + 7 * NN, *ah = sm + (DRIFT ? 8 : 0) * NN, *bh = sm + (DRIFT ? 9 : 0) * NN;
  const double fg = GE[j], w0 = GE[NN + j], w1 = GE[2 * NN + j], w2 = GE[3 * NN + j], w3 = GE[4 * NN + j];
  const double* rp = RP + 7 * b; const int fV = rp[0] > 0.5, press = rp[1] > 0.5; const double Zs = rp[2], aV = rp[3], J = rp[4], itau = rp[5], kf = rp[6];
  const double* rx = RX + (size_t)b * 8 * NN + j; const double R0 = rx[0], R1 = rx[NN], R2 = rx[2 * NN], R3 = rx[3 * NN], Gc = rx[4 * NN], aF = rx[5 * NN], aP = rx[6 * NN], aI = rx[7 * NN], kG = kf * Gc;
  const u32 k0 = SD[2 * b], k1 = SD[2 * b + 1];
  const double* lv = LV + (size_t)b * 4 * NSL;
  double* st = ST + (size_t)b * 3 * NN + j;
  const double dt = DT_, lam = DT_ / DX_, idx = 1.0 / DX_, itee = 1.0 / TEE_, nu0 = NU0_;
  const int wall = (j == NN - 1) || (MIR && j == 0), src = (!MIR && j == 0), last = (j == NN - 1);
  const int rr = last ? NN - 2 : j + 1, ll = (j == 0) ? 1 : j - 1; const double sr = last ? -1.0 : 1.0, sl = (j == 0) ? -1.0 : 1.0;
  double h = st[0], w = st[NN], P = st[2 * NN];
  double hs, m, im, mK, K, Es, ws, V;
#define LEVEL(i) { const int kk = KB[i], k2 = kk + 1 < NSL ? kk + 1 : NSL - 1; const double t = TB[5 * (i) + 4]; const double* A = lv + 4 * kk; const double* B = lv + 4 * k2; \
    hs = 1.0 + (A[0] + t * (B[0] - A[0])) * w0 + (A[1] + t * (B[1] - A[1])) * w1 + (A[2] + t * (B[2] - A[2])) * w2 + (A[3] + t * (B[3] - A[3])) * w3; \
    m = sqrt(hs); im = 1.0 / m; const double g1 = GS_ * m, g2 = GG_ * m, s1 = (1 + g1) * (1 + g1) / (1 + 2 * g1) * CS_, s2 = (1 + g2) * (1 + g2) / (1 + 2 * g2) * CG_; \
    K = (s1 + (s2 - s1) * fg) / hs; mK = m * K; Es = mK - 0.5 * VF2_ * im; ws = !DRIFT ? 0.0 : LAWG ? p_of(J / hs, hs) : J / hs; }
#define VOLT(i) { V = TB[5 * (i)] * R0; if (HARM) V += TB[5 * (i) + 1] * R1 + TB[5 * (i) + 2] * R2 + TB[5 * (i) + 3] * R3; if (!fV) V *= mK; }
#define PARTS(h_, w_, P_, q_, u_, A_, C_) { if (LAWG) { double g; u_ = u_of(w_, h_, &g); q_ = (h_) * u_; A_ = VF2_ * (g - m) + Es * ((h_) - hs) - V; C_ = P_; } else { u_ = (w_) / (h_); q_ = w_; A_ = (w_) * u_ - (P_); C_ = mK * ((h_) - hs) - V; } }
  // ghost values beyond the drain end with a drift: q = 2 J - q, h and P of the node inside
#define DRAIN(Q, A, C, U, H, qg, Ag, Cg, ug) { const double hN = H[NN - 2]; qg = 2 * J - Q[NN - 2]; ug = qg / hN; Cg = C[NN - 2]; Ag = LAWG ? A[NN - 2] + VF2_ * sqrt(hN) * (gfac(ug) - gfac(U[NN - 2])) : A[NN - 2] + (qg * qg - Q[NN - 2] * Q[NN - 2]) / hN; }
#define RATES(h_, w_, P_, q_, u_, A_, C_, dq, dA, dC, du, rh, rw, rP, S_) { const double ph = LAWG ? A_ : C_, c = LAWG ? m / (h_) : -(h_) * im; S_ = SHUNT ? -Gc * ph : 0.0; \
    rh = -(dq) * idx + S_; rw = -(dA) * idx + c * (dC) * idx - (w_) * itau; rP = itee * (nu0 * (h_) * (du) * idx - (P_)); \
    if (DRIFT) rw += (LAWG ? ws : (h_) * ws) * itau; \
    if (SHUNT) { rw -= kG * im * (w_); if (CARRY) { if (LAWG) { if (S_ > 0) rw -= S_ * (w_) / (h_); } else if (S_ < 0) rw += u_ * S_; } } }
  LEVEL(0) VOLT(0)
  double um = 0, hmin = 9.0, acc = 0, fF = 0, fP = 0, fI = 0, vn = 0, tdead = 0;
  for (int i = 0; i < nt; i++) {
    const u32 n = n0 + (u32)i; const int fwd = !(n & 1u);
    if (NOISE && (n % HOLD) == 0) {
      u32 r[4]; double z0, z1, z2; const u32 blk = n / HOLD;
      philox(blk, (u32)j, k0, k1, r);
      if (NX == 0) { z0 = normal(r[0], ZT); z1 = normal(r[1], ZT); z2 = normal(r[2], ZT); if (src) vn = aV * normal(r[3], ZT); }
      else {                                                 // raw numbers on NN + 2 NX places in the shared memory (three fields of at most 2 NN), then the weights
        double *z = sm; z[j] = normal(r[0], ZT); z[2 * NN + j] = normal(r[1], ZT); z[4 * NN + j] = normal(r[2], ZT);
        if (j < 2 * NX) { philox(blk, (u32)(NN + j), k0, k1, r); z[NN + j] = normal(r[0], ZT); z[3 * NN + j] = normal(r[1], ZT); z[5 * NN + j] = normal(r[2], ZT); }
        if (src) { philox(blk, (u32)NX, k0, k1, r); vn = aV * normal(r[3], ZT); }
        __syncthreads();
        const double* c = sm + j + NX; z0 = GW[0] * c[0]; z1 = GW[0] * c[2 * NN]; z2 = GW[0] * c[4 * NN];
        for (int k = 1; k <= NX; k++) { const double g = GW[k]; z0 += g * (c[-k] + c[k]); z1 += g * (c[2 * NN - k] + c[2 * NN + k]); if (SHUNT) z2 += g * (c[4 * NN - k] + c[4 * NN + k]); }
        __syncthreads();
      }
      const double hm = h * im; fF = z0 * aF * sqrt((itau + kG * im) * hm); if (LAWG) fF /= hm; fP = z1 * aP * sqrt(hm); fI = z2 * aI;
    }
    double q, u, A, C; PARTS(h, w, P, q, u, A, C)
    aq[j] = q; aA[j] = A; aC[j] = C; au[j] = u; if (DRIFT) ah[j] = h;
    { const double x = fabs(u); if (x > um) um = x; if (h < hmin) hmin = h; if (tdead == 0 && (!(h > 1e-6) || !(x < 1e9))) tdead = (double)n + 1; }
    if ((i % DEC) == 0 && (last || j == 0 || j == JC)) { double* y = Y + NY * ((size_t)b * NREC + i / DEC); const double e = mK * (h - hs) - V; if (last) { y[0] = e - im * P; y[2] = e / mK; } if (j == 0) { y[1] = e - im * P; y[3] = e / mK; } if (j == JC) y[4] = h; }
    if (STRIP && (i % DEC) == 0) sd[j] = h - hs;
    __syncthreads();
    if (STRIP && (i % DEC) == 0 && (last || j == 0)) { double s = 0; for (int k = 0; k < NW; k++) s += GW[NX + 1 + k] * sd[last ? NN - 1 - k : k]; Y[NY * ((size_t)b * NREC + i / DEC) + (last ? 5 : 6)] = s; }
    double dq, dA, dC, du, rh, rw, rP, S0, S1; const double qnb = wall ? aq[j == 0 ? 1 : NN - 2] : 0.0;
    if (DRIFT && last && fwd) { double a, c, d, e; DRAIN(aq, aA, aC, au, ah, a, c, d, e) dq = a - q; dA = c - A; dC = d - C; du = e - u; }
    else if (fwd) { dq = sr * aq[rr] - q; dA = aA[rr] - A; dC = aC[rr] - C; du = sr * au[rr] - u; }
    else { dq = q - sl * aq[ll]; dA = A - aA[ll]; dC = C - aC[ll]; du = u - sl * au[ll]; }
    RATES(h, w, P, q, u, A, C, dq, dA, dC, du, rh, rw, rP, S0)
    double hst = h + dt * (rh + fI), wst = w + dt * (rw + fF), Pst = P + dt * (rP + fP);
    double hp = 0, wp = 0, Pp = 0;
    if (src) { double s; const double e = aq[1] - q, f = aA[1] - A, g = aC[1] - C, l = au[1] - u; RATES(h, w, P, q, u, A, C, e, f, g, l, rh, rw, rP, s) hp = h + dt * rh; wp = w + dt * (rw + fF); Pp = P + dt * rP; }
    if (KB[i + 1] != KB[i] || TB[5 * i + 9] != TB[5 * i + 4]) LEVEL(i + 1)
    VOLT(i + 1)
    const double H0 = src ? hs + (V + vn) / mK : 0.0;
    if (src) { double g; const double qp = LAWG ? hp * u_of(wp, hp, &g) : wp; double qn; closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hst, &qn, &Pst); wst = LAWG ? p_of(qn / hst, hst) : qn; }
    if (wall) wst = !DRIFT ? 0.0 : LAWG ? p_of(J / hst, hst) : J;
    double qs, us, As, Cs; PARTS(hst, wst, Pst, qs, us, As, Cs)
    bq[j] = qs; bA[j] = As; bC[j] = Cs; bu[j] = us; if (DRIFT) bh[j] = hst;
    __syncthreads();
    if (DRIFT && last && !fwd) { double a, c, d, e; DRAIN(bq, bA, bC, bu, bh, a, c, d, e) dq = a - qs; dA = c - As; dC = d - Cs; du = e - us; }
    else if (!fwd) { dq = sr * bq[rr] - qs; dA = bA[rr] - As; dC = bC[rr] - Cs; du = sr * bu[rr] - us; }
    else { dq = qs - sl * bq[ll]; dA = As - bA[ll]; dC = Cs - bC[ll]; du = us - sl * bu[ll]; }
    RATES(hst, wst, Pst, qs, us, As, Cs, dq, dA, dC, du, rh, rw, rP, S1)
    double hn = 0.5 * (h + hst + dt * rh) + 0.5 * dt * fI, wn = 0.5 * (w + wst + dt * rw) + 0.5 * dt * fF, Pn = 0.5 * (P + Pst + dt * rP) + 0.5 * dt * fP;
    if (SHUNT && !wall) acc += 0.5 * dt * (S0 + S1) + dt * fI;
    if (src) {
      double s, g; const double e = bq[1] - qs, f = bA[1] - As, d = bC[1] - Cs, l = bu[1] - us; RATES(hst, wst, Pst, qs, us, As, Cs, e, f, d, l, rh, rw, rP, s)
      hp = 0.5 * (h + hst + dt * rh); wp = 0.5 * (w + wst + dt * rw) + 0.5 * dt * fF; Pp = 0.5 * (P + Pst + dt * rP);
      const double qp = LAWG ? hp * u_of(wp, hp, &g) : wp; double qn; closeend(hp, qp, Pp, H0, K, m, Es, Zs, J, press, &hn, &qn, &Pn); wn = LAWG ? p_of(qn / hn, hn) : qn;
    }
    if (wall) { if (FLUX) { if (j == 0) hn = h - lam * (fwd ? qnb : bq[1]); else hn = h + lam * (fwd ? bq[NN - 2] : qnb); } wn = !DRIFT ? 0.0 : LAWG ? p_of(J / hn, hn) : J; }
    h = hn; w = wn; P = Pn;
  }
  st[0] = h; st[NN] = w; st[2 * NN] = P;
  __syncthreads();
  aq[j] = um; aA[j] = hmin; aC[j] = acc; au[j] = tdead;
  __syncthreads();
  if (j == 0) {
    double a = 0, d = 9.0, e = 0, t = 0;
    for (int l = 0; l < NN; l++) { if (aq[l] > a) a = aq[l]; if (aA[l] < d) d = aA[l]; e += aC[l]; if (au[l] > 0 && (t == 0 || au[l] < t)) t = au[l]; }
    double* o = OUT + 4 * b; o[0] = a; o[1] = d; o[2] = e * DX_; o[3] = t;
  }
}
"""


def _check(code, what):
    if code != 0:
        raise RuntimeError("%s failed with code %d" % (what, code))


class Program:
    """compiles SRC for one set of constants (nvrtc) and loads it (nvcuda)"""
    lib = None

    def __init__(self, defs, fmad=True):
        import torch
        self.torch = torch; tl = os.path.join(os.path.dirname(torch.__file__), "lib")
        if Program.lib is None:
            os.add_dll_directory(tl); Program.lib = ct.CDLL(sorted(glob.glob(os.path.join(tl, "nvrtc64_*.dll")))[0]); Program.cu = ct.WinDLL("nvcuda.dll")
        R, self.cu = Program.lib, Program.cu; prog = ct.c_void_p()
        _check(R.nvrtcCreateProgram(ct.byref(prog), SRC.encode(), b"steps4.cu", 0, None, None), "nvrtcCreateProgram")
        opt = ["--gpu-architecture=sm_75", "--std=c++14", "-fmad=" + ("true" if fmad else "false")] + ["-D%s=%s" % kv for kv in defs.items()]
        if defs["NN"] > 256:                                          # the threads of one group must fit into the registers of one processor of the card (4 x 16,384)
            opt.append("--maxrregcount=%d" % (16384 // (32 * -(-defs["NN"] // 128)) // 8 * 8))
        arr = (ct.c_char_p * len(opt))(*[o.encode() for o in opt]); rc = R.nvrtcCompileProgram(prog, len(opt), arr)
        n = ct.c_size_t(); R.nvrtcGetProgramLogSize(prog, ct.byref(n)); log = ct.create_string_buffer(n.value + 1); R.nvrtcGetProgramLog(prog, log); self.log = log.value.decode(errors="replace")
        if rc:
            raise RuntimeError("nvrtc: code %d\n%s" % (rc, self.log))
        _check(R.nvrtcGetCUBINSize(prog, ct.byref(n)), "nvrtcGetCUBINSize"); self.bin = ct.create_string_buffer(n.value)
        _check(R.nvrtcGetCUBIN(prog, self.bin), "nvrtcGetCUBIN"); R.nvrtcDestroyProgram(ct.byref(prog)); self.f = None

    def load(self):
        self.torch.zeros(1, device="cuda"); mod = ct.c_void_p(); self.f = ct.c_void_p()          # the context of torch is made and current
        _check(self.cu.cuModuleLoadData(ct.byref(mod), self.bin), "cuModuleLoadData"); _check(self.cu.cuModuleGetFunction(ct.byref(self.f), mod, b"steps"), "cuModuleGetFunction")

    def start(self, groups, threads, args):
        vals = [ct.c_void_p(a.data_ptr()) if hasattr(a, "data_ptr") else a for a in args]
        ptr = (ct.c_void_p * len(vals))(*[ct.cast(ct.pointer(v), ct.c_void_p) for v in vals]); s = ct.c_void_p(self.torch.cuda.current_stream().cuda_stream)
        _check(self.cu.cuLaunchKernel(self.f, groups, 1, 1, threads, 1, 1, 0, s, ptr, None), "cuLaunchKernel")


def defines(job, nrec):
    g = job.cell; r = lambda v: repr(float(v))
    return dict(LAWG=int(job.law == "G"), NN=g.NN, MIR=int(g.mirror), FLUX=int(job.wall == "flux"), HOLD="%du" % job.hold, DEC=job.dec, NREC=nrec, NSL=job.nslots, NOISE=int(job.has_noise), NX=job.NX, SHUNT=int(bool(job.gc.any())),
                CARRY=int(job.carry), NY=job.NY, STRIP=int(job.NY == 7), NW=len(g.sw), HARM=int(job.harm), DRIFT=int(bool(job.J.any())), DT_=r(job.dt), DX_=r(g.dx), TEE_=r(TEE), NU0_=r(NU0), K0_=r(NU0 / TEE), VF_=r(VF), VF2_=r(VF2), GS_=r(g.gS), GG_=r(g.gG), CS_=r(g.cS), CG_=r(g.cG))


def run(job, keep=False, nsteps=None, chunk=800, state=None, n0=0, log=None, two=True, after=None):
    """all rows of the job on the graphics processor; state (B, 3, NN) and n0: go on from there; two: read also at 2 THz.  Returns the dict of sim3.run, with um and hm: largest speed and lowest density per chunk"""
    import torch
    g, B = job.cell, job.B; chunk = max(chunk, job.hold) // (2 * job.hold) * (2 * job.hold) or 2 * job.hold; assert chunk % job.dec == 0 and n0 % job.hold == 0; nr = chunk // job.dec
    pr = Program(defines(job, nr)); pr.load(); dev = lambda v, t=torch.float64: torch.tensor(np.ascontiguousarray(v), dtype=t, device="cuda")
    GE = dev(np.concatenate([g.f[None], job.WL])); RP = dev(np.stack([job.formV.astype(float), job.press.astype(float), job.R / ZU, job.aV, job.J, 1 / job.tau, job.kappa * VF2 / 2], 1))
    RX = dev(np.concatenate([job.RV, np.stack([job.Gc, job.aF, job.aP, job.aI], 1)], 1)); LV = dev(job.LV); ZT = dev(M.ZT); GW = dev(np.concatenate([job.gw, g.sw])); assert not (job.NY == 7 and job.J.any())
    SD = torch.tensor(np.stack([job.seed & np.uint64(0xFFFFFFFF), job.seed >> np.uint64(32)], 1).astype(np.uint32).view(np.int32).copy(), device="cuda")
    ST = dev(job.start(n0) if state is None else state); Y = torch.zeros((B, nr, job.NY), dtype=torch.float64, device="cuda"); OUT = torch.zeros((B, 4), dtype=torch.float64, device="cuda")
    R, R2 = M.Reader(job.reads, shape=(B, job.NY)), M.Reader(job.reads, 2 * M.W0, (B, job.NY)); nsteps = job.nsteps if nsteps is None else nsteps; done, rec, um, hm, qin, first = 0, [], [], [], np.zeros(B), np.zeros(B)
    torch.cuda.synchronize(); t0 = time.time()
    while done < nsteps:
        nt = min(chunk, nsteps - done); n = n0 + done; T, k, w = job.tables(n, nt + 1)
        pr.start(B, g.NN, [GE, RP, RX, LV, SD, dev(np.concatenate([T, w[:, None]], 1)), dev(k, torch.int32), ZT, GW, ST, Y, OUT, ct.c_int(nt), ct.c_uint(n)])
        o = OUT.cpu().numpy(); tt = (n + np.arange(0, nt, job.dec)) * job.dt; um.append(o[:, 0].copy()); hm.append(o[:, 1].copy()); qin += o[:, 2]; first = np.where((first == 0) & (o[:, 3] > 0), o[:, 3], first)
        if keep or R.wants(tt[0], tt[-1]):
            y = Y.cpu().numpy()[:, :len(tt)].transpose(1, 0, 2); R.add(tt, y)
            if two:
                R2.add(tt, y)
            if keep:
                rec.append((tt, y.copy()))
        done += nt
        if after is not None and after(n0 + done, R):                 # the levels in job.LV were changed
            LV = dev(job.LV)
        if log and (done // chunk) % log == 0:
            print("   %d of %d steps, %.0f s" % (done, nsteps, time.time() - t0), flush=True)
    sec = time.time() - t0; um, hm = np.array(um), np.array(hm); out = M.finish(job, R); d2 = {}
    if two:
        d2 = M.finish(job, R2, 2 * M.W0); d2 = {k: d2[k] for k in ("Z", "E", "Y", "EY")}
    return dict(out, two=d2, umax=um.max(0), hmin=hm.min(0), dead=first > 0, dead_t=np.where(first > 0, (first - 1) * job.dt, np.nan), seconds=sec, rec=rec, um=um, hm=hm, qin=qin, state=ST.cpu().numpy(), log=pr.log)


if __name__ == "__main__":                                           # compiles only (no graphics processor needed)
    for law in "MG":
        for kind in ("quarter", "mirror"):
            c = M.Cell(kind); mir = kind == "mirror"; job = M.Job(c, [dict(form="V", fast={"T": 0.1}, noise=1.0, seed=1, gc=0.1 if mir else 0.0, lc=50.0 if mir else 0.0, J=0.0 if mir else 0.05, kappa=0.45)], law)
            t = time.time(); p = Program(defines(job, 400)); print(law, kind, "compiled in %.1f s, %d bytes" % (time.time() - t, len(p.bin)), p.log.strip()[:3000])
