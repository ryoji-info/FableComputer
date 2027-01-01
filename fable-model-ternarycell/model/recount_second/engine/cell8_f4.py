# -*- coding: utf-8 -*-
"""Part VIII, lane second: the scheme of cell4.py for the graphics card in SINGLE precision (32 bit), for the many rows with noise of the full sizes.  It is written for the one case of Part VIII: law G, mirrored arm with side
contact and strip read, one fast voltage (the clock at 1 THz), thermal noise smoothed over 15 nm; a clock factor per row and slot.

Why: the card has 1/32 as many units for double as for single precision; the double-precision kernel (cell8_gpu.py) takes about 22 s for 34 rows of 17 slots.
What is the same as in cell8_gpu.py: the formulas (Richtmyer's two steps), the grid, the time step, the clock, the levels, the random numbers (601 lanes, xorshift64*, Box and Muller, smoothing) and the times at which they are drawn, so a row
with the same seed is the same row; only the rounding differs (tests_card8.py says by how much).
What is written differently: the variables are scaled as in cell8.Tile,
        cells   h;  w = p / v, v = sqrt(2) v_F;  t = w^2, R = sqrt(t + sqrt(t^2 + h^2)), u' = w/R (u = v u');  b = E1 h + e1 R + b0 = (0.5 r / v_F) B      (0 at rest)
        faces   H2 = 2 h*;  y = p*/v_F;  t = y^2, R2 = sqrt(t + sqrt(t^2 + H2^2));  f = E2 H2 + e2 R2 + f0 - a1 V = (r / v) (B* - a1 V);  q = y H2 / R2
        stress  s = P / (kk v),  kk = dt nu0 / (2 dx tau_ee);    r = dt/dx
and every coefficient that depends on the slow levels is worked out in double precision, only when a level of the row really changes, and then rounded.  Two things keep the rounding small: the sums h and w carry along what
they lose (Kahan), and the stress is changed by - (dt/tau_ee) s, not multiplied by 1 - dt/tau_ee, which 32 bits hold to 1e-5 of dt/tau_ee only.
One row = one block of M + 1 threads; thread f holds face f and cell f.  Two barriers per step.

    k = KernelF(geo, rows, g, nslot);  o = k.run(tend);  k.close()         o: "sr", "sl", "umax", "low" [block of 32 steps][row], "t", "dt" ... as cell8.Tile.run
    run_batch(rows)                                                        as card8.run_batch
Everything on the card runs through common\\with_gpu.py.
Subagent "second, first sitting, taken over" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import ctypes
import math
import os
import time

import numpy as np
import torch

import cell4 as C
import cell4_gpu as G
from cell4 import BLK, KV, NU0, PK, TEE, VF
from cell8 import slot_of_group

SRC = r"""
typedef long long ll; typedef unsigned long long ull;
#define FI __device__ __forceinline__
#define VF2 (VF*VF)
#define SQ2 1.4142135623730951
#define V (SQ2*VF)
#define G2 (2.0*DT/(DX*8.0))
#define NLAN (M + 1 + 2*E)
__constant__ float WK[E + 1] = {WEIGHTS};
__constant__ float WS[NSTRIP] = {STRIPW};
FI double K_of(double h, double m, double g) { const double x = g*m; return (1.0 + x)*(1.0 + x)/((1.0 + 2.0*x)*S10SQ*h); }
FI void normals(ll &X, float &z1, float &z2) {
  ull x = (ull)X; x ^= x >> 12; x ^= x << 25; x ^= x >> 27; X = (ll)x; const ull o = x*2685821657736338717ULL;
  const float u1 = ((float)(unsigned int)(o >> 32) + 0.5f)*2.3283064365386963e-10f, u2 = ((float)(unsigned int)o + 0.5f)*2.3283064365386963e-10f;
  const float r = sqrtf(-2.0f*logf(u1)); float s, c; sincospif(2.0f*u2, &s, &c); z1 = r*c; z2 = r*s; }
#if KAHAN
#define ADD(x, d, c) { const float t_ = (d) - c, n_ = x + t_; c = (n_ - x) - t_; x = n_; }
#else
#define ADD(x, d, c) { x += (d); }
#endif

extern "C" __global__ void go(const int nb, const int ib0, const int NL, const int NROW, const float* TS, const int* kp, const int* ki, const double* ee, const int* KG,
    const double* LV, const double* WG, const double* WGF, const double* FG, const double* FGF, const float* DV, const float* VW, const double* GS, const double* RP, const float* GF, float* ST, ll* XS, float* OUT)
{
  __shared__ float4 c_[M + 2], a_[NLAN > M + 2 ? NLAN : M + 2];                                  // cells: h, w, u', b (0 and M + 1: ghosts);  faces: H2, y, f, q, and in between the random numbers
  __shared__ float s_[M + 2], hsL[NSTRIP], hsR[NSTRIP]; float *const x_ = (float*)a_;
  const int f = threadIdx.x, R = blockIdx.x; const bool cell = f < M, wl = f == 0, wr = f == M; const double* rp = RP + (size_t)R*4; const double itau = rp[0], kap = rp[1], th = rp[2], G = cell ? GS[(size_t)R*M + f] : 0.0; const bool sh = G > 0.0, noisy = th > 0.0;
  float* S0 = ST + (size_t)R*5*(M + 1); ll* XR = XS + (size_t)R*NLAN; ll X = XR[f], X2 = f < 2*E ? XR[M + 1 + f] : 0; float h = S0[f], w = S0[(M + 1) + f], P = S0[2*(M + 1) + f], u = 0.0f, b = 0.0f; const float dV = DV[(size_t)R*(M + 1) + f], Vf = VW[(size_t)R*(M + 1) + f];
  int lp = -1, li = -1; double le = -2.0, lev[NG]; bool first = true; for (int g = 0; g < NG; g++) lev[g] = 0.0;
  float E1 = 0, b0 = 0, cfr = 0, cm = 0, cG = 0, gf = 0, gc = 0, gs = 0, E2 = 0, f0 = 0, ch = 0, caf = 0, nf = 0, ns = 0, nh = 0;
#if KAHAN
  float kh = S0[3*(M + 1) + f], kw = S0[4*(M + 1) + f];                                          // what the sums h and w have lost by rounding so far
#endif
#define CLOSE { const float t = w*w, x = fmaf(t, t, h*h), z = fmaf(x, rsqrtf(x), t), i2 = rsqrtf(z); u = w*i2; b = fmaf(E1, h, fmaf(EE, z*i2, b0)); }
#define PUBLISH { c_[f + 1] = make_float4(h, w, u, b); if (wl) c_[0] = make_float4(h, -w, -u, b); if (f == M - 1) c_[M + 1] = make_float4(h, -w, -u, b); }
#define OWN { if (wr) { const float4 g_ = c_[M + 1]; h = g_.x; w = g_.y; u = g_.z; b = g_.w; } }                                      // thread M has no cell: it holds the ghost behind the last one
  for (int ib = 0; ib < nb; ib++) {
    float um = 0.0f, low = 1e30f, Sm = 0.0f;
    for (int j = 0; j < 4; j++) {
      const int i = (ib0 + ib)*4 + j, k0 = kp[i], k1 = ki[i]; const double e0 = ee[i]; const float gk = GF[(size_t)R*(NL - 1) + KG[i]];
      if (k0 != lp || k1 != li || e0 != le) {                                                    // ---- what depends on the slow levels alone, in double precision
        lp = k0; li = k1; le = e0; bool ch_ = first; first = false; for (int g = 0; g < NG; g++) { const double* l = LV + ((size_t)R*NG + g)*NL; const double v = l[k0] + (l[k1] - l[k0])*e0; if (v != lev[g]) ch_ = true; lev[g] = v; }
        if (ch_) {
          double2 *const D = (double2*)a_;
          if (cell) {
            double Hs = 1.0; for (int g = 0; g < NG; g++) Hs += lev[g]*WG[g*M + f]; const double m = sqrt(Hs), a = K_of(Hs, m, GSS), bb = K_of(Hs, m, GSG), K = a + (bb - a)*FG[f], rate = itau + kap*G*VF2/(2.0*m), fr = DT*rate, Es = m*K - VF2/(2.0*m);
            E1 = (float)(0.5*RR/VF*Es); b0 = (float)(0.5*RR/VF*(-VF2*m - Es*Hs)); cfr = (float)(0.5*fr/SQ2); cm = (float)(4.0*RR*KK*m); cG = (float)(-0.5*DT*G*V/RR); if (noisy) { gf = (float)(sqrt(th*G2*rate*m)/V); gc = (float)sqrt(th*G2*G); }
            D[f + 1] = make_double2(Hs, fr); if (f == 0) D[0] = make_double2(Hs, fr); if (f == M - 1) D[M + 1] = make_double2(Hs, fr); if (f < NSTRIP) hsL[f] = (float)Hs; if (f >= M - NSTRIP) hsR[M - 1 - f] = (float)Hs;
          }
          __syncthreads();
          { const double2 l = D[f], r = D[f + 1]; double hf = 1.0; for (int g = 0; g < NG; g++) hf += lev[g]*WGF[g*(M + 1) + f]; const double mf = sqrt(hf), a = K_of(hf, mf, GSS), bb = K_of(hf, mf, GSG), Ef = mf*(a + (bb - a)*FGF[f]) - VF2/(2.0*mf);
            E2 = (float)(RR/(2.0*V)*Ef); f0 = (float)(RR/V*(-VF2*mf - Ef*hf)); ch = (float)(2.0*hf - (l.x + r.x)); caf = (float)((1.0 - 0.25*(l.y + r.y))/SQ2); if (noisy && f > 0 && f < M) gs = (float)(sqrt(th*G2*NU0/(TEE*TEE)*0.5/sqrt(hf))/(KK*V)); }
          __syncthreads();
          if (cell) { CLOSE PUBLISH }
          __syncthreads();
        }
      }
      OWN
      if (noisy) {                                                                               // ---- random increments per step for the next 8 steps
        { float z1, z2, z3, z4; normals(X, z1, z2); normals(X, z3, z4); a_[f] = make_float4(z1, z2, z3, 0.0f); if (f < 2*E) { normals(X2, z1, z2); normals(X2, z3, z4); a_[M + 1 + f] = make_float4(z1, z2, z3, 0.0f); } }
        __syncthreads();
        const float4 z = a_[f + E]; float s1 = WK[0]*z.x, s2 = WK[0]*z.y, s3 = WK[0]*z.z;
#pragma unroll
        for (int k = 1; k <= E; k++) { const float4 p = a_[f + E - k], q = a_[f + E + k]; s1 += WK[k]*(p.x + q.x); s2 += WK[k]*(p.y + q.y); s3 += WK[k]*(p.z + q.z); }
        nf = cell ? gf*rsqrtf(h)*s1 : 0.0f; ns = gs*sqrtf(c_[f].x + h)*s2; nh = gc*s3;
        __syncthreads();
      }
      const float* p1 = TS + (size_t)8*i;
#pragma unroll
      for (int s = 0; s < 8; s++) {
        const float a1 = gk*p1[s]; float FH, y, fb, fq;
        {                                                                                        // ---- phase 1: stress of the step before, faces
          const float4 l = c_[f]; const float A = l.x + h; if (s > 0) P += fmaf(A, u - l.z, fmaf(-DTT, P, ns));
          FH = fmaf(-CD, fmaf(h, u, -l.x*l.z), A) + ch; y = fmaf(caf, l.y + w, fmaf(a1, dV, l.w - b)); const float t = y*y, x = fmaf(t, t, FH*FH), z = fmaf(x, rsqrtf(x), t), i2 = rsqrtf(z);
          fq = y*i2*FH; fb = fmaf(-a1, Vf, fmaf(E2, FH, fmaf(EE, z*i2, f0))); a_[f] = make_float4(FH, y, fb, fq); s_[f] = P;
        }
        __syncthreads();
        if (cell) {                                                                              // ---- phase 2: cells
          const float4 r = a_[f + 1]; const float iS = 1.0f/(FH + r.x), sp = y + r.y; float dh = CQ*(fq - r.w), dw = fmaf(-cfr, sp, fb - r.z) + fmaf(cm*iS, s_[f + 1] - P, nf);
          if (sh) { const float g = cG*(fb + r.z); dw -= 1.41421356f*fmaxf(g, 0.0f)*iS*sp; dh += g + nh; }
          ADD(w, dw, kw) ADD(h, dh, kh)
          CLOSE um = fmaxf(um, fabsf(u)); low = h > 0.0f ? fminf(low, h) : -1.0f; PUBLISH
        }
        __syncthreads();
        OWN
      }
      { const float4 l = c_[f]; P += fmaf(l.x + h, u - l.z, fmaf(-DTT, P, ns)); }                   // stress of the last step
      if (wl) { float x = 0.0f; for (int k = 0; k < NSTRIP; k++) x += WS[k]*(c_[1 + k].x - hsL[k]); Sm += x; }            // ---- the read: mean of h - h_s over the strips
      if (wr) { float x = 0.0f; for (int k = 0; k < NSTRIP; k++) x += WS[k]*(c_[M - k].x - hsR[k]); Sm += x; }
    }
    // ---- record of 32 steps
    float* O = OUT + ((size_t)(ib0 + ib)*NROW + R)*4; if (wr) O[0] = 0.25f*Sm; if (wl) O[1] = 0.25f*Sm;
    if (cell) { s_[f] = um; x_[f] = low; }
    __syncthreads();
    if (f < 32) { float m1 = 0.0f, m2 = 1e30f; for (int n = f; n < M; n += 32) { m1 = fmaxf(m1, s_[n]); m2 = fminf(m2, x_[n]); } x_[1200 + f] = m1; x_[1232 + f] = m2; }
    __syncthreads();
    if (wl) { float m1 = 0.0f, m2 = 1e30f; for (int n = 0; n < 32; n++) { m1 = fmaxf(m1, x_[1200 + n]); m2 = fminf(m2, x_[1232 + n]); } O[2] = m1*(float)V; O[3] = m2; }
    __syncthreads();
  }
#if KAHAN
  S0[3*(M + 1) + f] = kh; S0[4*(M + 1) + f] = kw;
#endif
  if (cell) { S0[f] = h; S0[(M + 1) + f] = w; } S0[2*(M + 1) + f] = P; XR[f] = X; if (f < 2*E) XR[M + 1 + f] = X2;
}
"""

_images = {}; KAHAN = 1; f32 = lambda x: "%.9ef" % float(np.float32(x))


def compile_(defs, weights, strips, arch="sm_75", regs=96):
    key = (tuple(sorted(defs.items())), tuple(weights), tuple(strips), regs)
    if key in _images:
        return _images[key]
    lib = G._LIB
    with os.add_dll_directory(lib):
        rt = ctypes.CDLL(os.path.join(lib, "nvrtc64_120_0.dll"))
    prog = ctypes.c_void_p(); src = "".join("#define %s %s\n" % (k, v if isinstance(v, str) else repr(v) if isinstance(v, float) else str(int(v))) for k, v in defs.items()) + "#define WEIGHTS %s\n#define STRIPW %s\n" % (", ".join(map(f32, weights)), ", ".join(map(f32, strips))) + SRC

    def ok(rc, what):
        if rc:
            n = ctypes.c_size_t(); rt.nvrtcGetProgramLogSize(prog, ctypes.byref(n)); b = ctypes.create_string_buffer(n.value); rt.nvrtcGetProgramLog(prog, b); raise RuntimeError("%s: %d\n%s" % (what, rc, b.value.decode(errors="replace")))
    ok(rt.nvrtcCreateProgram(ctypes.byref(prog), src.encode(), b"cell8_f4.cu", 0, None, None), "create")
    opts = [("--gpu-architecture=" + arch).encode(), b"--std=c++17", b"--prec-div=false", b"--prec-sqrt=false", b"--ftz=true", b"--maxrregcount=%d" % regs]
    ok(rt.nvrtcCompileProgram(prog, len(opts), (ctypes.c_char_p * len(opts))(*opts)), "compile")
    n = ctypes.c_size_t(); ok(rt.nvrtcGetCUBINSize(prog, ctypes.byref(n)), "size"); b = ctypes.create_string_buffer(n.value); ok(rt.nvrtcGetCUBIN(prog, b), "cubin"); _images[key] = b.raw; return b.raw


def defines(geo, tb):
    r, dt = tb.dt / geo.dx, tb.dt; S = geo.stack; kk = 0.5 * dt * KV / geo.dx
    return dict(M=tb.n, E=tb.E, NG=len(geo.gates), NSTRIP=geo.nstrip, KAHAN=KAHAN, DT=float(dt), DX=float(geo.dx), RR=float(r), KK=float(kk), NU0=float(NU0), TEE=float(TEE), VF=float(VF), S10SQ=float(C._S10 ** 2), GSS=float(S.gS), GSG=float(S.gG),
                DTT=f32(dt / TEE), CD=f32(r * math.sqrt(2.0) * VF), CQ=f32(r * VF / math.sqrt(2.0)), EE=f32(0.5 * r * VF))


class KernelF:
    def __init__(self, geo, rows, g, nslot, m=None, dev="cuda"):
        self.T = tb = C.Tables(geo, rows, m, nslot); self.geo, self.dev = geo, dev; self.B, self.M, self.dt = tb.B, tb.n, tb.dt; assert geo.mirror and geo.nstrip and tb.law == "G" and tb.use == [0] and tb.shunt and not np.any(tb.J) and not np.any(tb.GP) and np.all(tb.cy == 1.0)
        if not tb.noise:                                                        # the weights are needed for the text only
            tb.w = C.weights(15.0, geo.dx); tb.E = len(tb.w) - 1; tb.lan = np.ones((tb.B, tb.n + 1 + 2 * tb.E), np.int64)
        g = np.asarray(g, float); assert g.shape == (self.B, tb.nl); self.image = compile_(defines(geo, tb), tb.w, geo.ws); torch.zeros(1, device=dev)
        self.cu = cu = ctypes.WinDLL("nvcuda.dll"); mod, fn, ctx = ctypes.c_void_p(), ctypes.c_void_p(), ctypes.c_void_p(); cu.cuCtxGetCurrent(ctypes.byref(ctx)); assert ctx.value, "no context"
        self._ok(cu.cuModuleLoadData(ctypes.byref(mod), self.image), "load"); self._ok(cu.cuModuleGetFunction(ctypes.byref(fn), mod, b"go"), "function"); self.mod, self.fn = mod, fn; a = ctypes.c_int(); self.at = {}
        for k, i in (("maxthreads", 0), ("shared", 1), ("local", 3), ("regs", 4)):
            cu.cuFuncGetAttribute(ctypes.byref(a), i, fn); self.at[k] = a.value
        T = lambda x, t=torch.float64: torch.tensor(np.ascontiguousarray(x), dtype=t, device=dev); f4 = torch.float32; r = tb.dt / geo.dx; v = math.sqrt(2.0) * VF; kk = 0.5 * tb.dt * KV / geo.dx; Vc, Vf = tb.GV[0], tb.GVf[0]; B, n = tb.B, tb.n
        dV = np.zeros((B, n + 1)); dV[:, 1:-1] = (0.5 * r / VF) * (Vc[:, 1:] - Vc[:, :-1]); rp = np.stack([1.0 / tb.tau, tb.kap, tb.th, np.zeros(B)], 1)
        self.par = [T(tb.L), T(tb.WG), T(tb.WGf), T(geo.f), T(geo.ff), T(dV, f4), T((r / v) * Vf, f4), T(tb.G), T(rp), T(g, f4)]
        st = tb.first().copy(); st[:, 1] /= v; st[:, 2] /= kk * v; st = np.concatenate([st, np.zeros((B, 2, n + 1))], 1); self.st, self.X = T(st, f4), T(tb.lan, torch.int64)

    _ok = staticmethod(G.Kernel3._ok)

    def begin(self, tend):
        self.nb = nb = int(math.ceil(tend / (BLK * self.dt))); s, (kp, ki, ee) = self.T.times(nb); T = lambda x, t: torch.tensor(np.ascontiguousarray(x), dtype=t, device=self.dev); i4 = torch.int32
        self.clock = [T(s[0][1::2][:nb * BLK], torch.float32), T(kp, i4), T(ki, i4), T(ee, torch.float64), T(slot_of_group(nb * (BLK // PK), self.dt, self.T.nl), i4)]; self.out = torch.zeros(nb, self.B, 4, dtype=torch.float32, device=self.dev); self.done = 0

    def advance(self, blocks):
        t = self.clock + self.par + [self.st, self.X, self.out]; args = [ctypes.c_int(blocks), ctypes.c_int(self.done), ctypes.c_int(self.T.nl + 1), ctypes.c_int(self.B)] + [ctypes.c_uint64(x.data_ptr()) for x in t]
        ptr = (ctypes.c_void_p * len(args))(*[ctypes.cast(ctypes.pointer(a), ctypes.c_void_p) for a in args]); self._ok(self.cu.cuLaunchKernel(self.fn, self.B, 1, 1, self.M + 1, 1, 1, 0, None, ptr, None), "launch"); self.done += blocks

    def run(self, tend, log=None, per_launch=0.12):
        self.begin(tend); tic = last = time.time(); step = 1
        while self.done < self.nb:
            k = min(step, self.nb - self.done); t0 = time.time(); self.advance(k); torch.cuda.synchronize(); s = time.time() - t0
            if k == step:
                step = int(max(1, min(4 * step, k * per_launch / max(s, 1e-4), 2048)))
            if log and time.time() - last > 60:
                log("   %3.0f %%, %.0f s" % (100.0 * self.done / self.nb, time.time() - tic)); last = time.time()
        sec = time.time() - tic; x = self.out.cpu().numpy().astype(float); return dict(sr=x[:, :, 0], sl=x[:, :, 1], umax=x[:, :, 2], low=x[:, :, 3], t=(np.arange(self.nb) + 1) * BLK * self.dt, dt=self.dt, seconds=sec, nsteps=self.nb * BLK)

    def state(self):
        """[row][h, p, P] as cell4_gpu.Kernel3's"""
        v = math.sqrt(2.0) * VF; kk = 0.5 * self.dt * KV / self.geo.dx; s = self.st.cpu().numpy().astype(float)[:, :3]; s[:, 1] *= v; s[:, 2] *= kk * v; return s

    def close(self):
        self.cu.cuModuleUnload(self.mod); self.clock = self.par = self.out = self.st = self.X = None; torch.cuda.empty_cache()


# ---------------------------------------------------------------- arm rows (as card8.run_batch)
def run_batch(rows, tend=None):
    torch.set_num_threads(1); torch.set_grad_enabled(False)
    import arms8 as A, card8 as K, cell8 as E8
    r0 = rows[0]; n = len(r0["g"]); assert len({(r["eps"], len(r["g"])) for r in rows}) == 1; geo = E8.geometry(r0["eps"]); t0 = time.time()
    k = KernelF(geo, [E8.model_row(A.levels(r), r["clock"], r["kind"], A.TAU[r["friction_ps"]], None if r["noise_scale"] == 0 else A.W0_UM / r["noise_scale"] ** 2, r["seed"], r["eps"]) for r in rows], [r["g"] for r in rows], n)
    o = k.run((n - 1) * C.SLOT + A.ENDS[-1] + 0.1 if tend is None else tend, lambda s: A.say(s)); y, um, lo, tl = K.outputs(o, n); out = K.finish(rows, y, um, lo, tl, o)
    info = dict(rows=len(rows), cells=geo.n, dx_nm=geo.dx * C.LU, m=k.T.m, m_needed=k.T.m_need, dt=k.dt, nsteps=int(o["nsteps"]), seconds=round(time.time() - t0, 1), seconds_on_card=round(o["seconds"], 2), precision="f4", eps=r0["eps"], extremes_every=1, noise="none" if not k.T.noise else "601 lanes (cell8_f4.KernelF)", engine="cell8_f4.KernelF", registers=k.at["regs"], shared=k.at["shared"]); k.close(); return K.named(out, info), info


def engine():
    import card8 as K
    return K.engine("cell8_f4.KernelF", ("cell8_f4.py", "cell4_gpu.py", "cell8.py", "cell4.py"))


if __name__ == "__main__":                                                      # compile only, no card
    import cell8 as E8
    for eps in (0.0, 0.02, -0.02):
        geo = E8.geometry(eps); tb = C.Tables(geo, [E8.model_row(dict(Si=[1.0], SoL=[0.2], SoR=[0.2]), 0.26, k, 3.4359, 0.686, 1, eps) for k in "PN"]); t = time.time(); b = compile_(defines(geo, tb), tb.w, geo.ws); print("eps %+.2f: %d cells, E %d, strip %d cells, machine code %d bytes, %.1f s" % (eps, geo.n, tb.E, geo.nstrip, len(b), time.time() - t), flush=True)
