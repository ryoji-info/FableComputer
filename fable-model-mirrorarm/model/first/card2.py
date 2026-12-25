# -*- coding: utf-8 -*-
"""Second sitting: card.py with the read of the plan's added part A (cell2.py), with random numbers that may belong to the nodes of a coarser grid (NINT), and with five records per time.
Made from card.py by make_card2.py, which lists every change.  The step itself is unchanged.

The step of msim.py (the first code: MacCormack, quarter cell or mirrored arm, forms P and V, side contact, thermal noise) as one program for the graphics processor.
One group of threads per row, one thread per grid node; 800 steps (one carrier period) per start.  Same equations, same order of the two stages, same random numbers as msim.py; the results agree
to rounding (test 6).  The program text below is compiled at the start by NVIDIA's run-time compiler that comes with torch (nvrtc) and started through the driver (nvcuda), both by ctypes.
Only for processes started through common\\with_gpu.py.

run(job, ...) returns the dict of msim.run."""
import ctypes as ct
import glob
import math
import os
import time

import numpy as np

import cell2 as M2
import cellmodel as M_
from cellmodel import NU0, TAU, TEE, ZU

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

__device__ __noinline__ void closeend(double hp, double qp, double Pp, double H0, double K, double m, double Zs, int press, double k, double* ho, double* qo, double* Po) {
  const double u = qp / hp, c2 = K * hp, v0 = sqrt(c2 + k); double t = v0 + u; if (t < 0.05) t = 0.05;
  const double lf = u + v0 - u * k / (2 * v0 * t), D = c2 + k - u * u; double s = k / D; s = (k - 2 * s * s * u * u + s * s * s * u * u) / D;
  const double ls = s * u, Pl = c2 - (lf - u) * (lf - u), Ps = c2 - (u - ls) * (u - ls), z = Zs / (m * K), r = H0 - hp - z * qp;
  if (qp > 0) {
    const double pr = Pl / Ps, a = (r + Pp / Ps * (1 + z * ls)) / (1 - pr + z * (lf - ls * pr)), b = -(Pp + Pl * a) / Ps, q = qp + lf * a + ls * b;
    *ho = H0 - z * q; *qo = q; *Po = 0.0;
  } else {
    double x = r / (1 + z * lf);
    if (press) for (int i = 0; i < 4; i++) { const double Hc = H0 - z * (qp + lf * x); x = x - (0.5 * K * (hp + x) * (hp + x) - Pp - Pl * x - 0.5 * K * Hc * Hc) / (K * (hp + x) - Pl + K * Hc * z * lf); }
    const double q = qp + lf * x;
    *ho = press ? hp + x : H0 - z * q; *qo = q; *Po = Pp + Pl * x;
  }
}

extern "C" __global__ void steps(const double* GE, const double* RP, const double* RX, const double* LV, const u32* SD, const double* TB, const int* KB, const double* ZT, double* ST, double* Y, double* OUT, int nt, u32 n0) {
  const int b = blockIdx.x, j = threadIdx.x;
  __shared__ double aq[NN], af[NN], ap[NN], au[NN], bq[NN], bf[NN], bp[NN], bu[NN];
  const double K0 = GE[j], g0 = GE[NN + j], W0 = GE[2 * NN + j], W1 = GE[3 * NN + j], W2 = GE[4 * NN + j];
  const double s1 = (1 + g0) / sqrt(1 + 2 * g0);
  const double* rp = RP + 4 * b; const int fV = rp[0] > 0.5, press = rp[1] > 0.5; const double Zs = rp[2], aV = rp[3];
  const double* rx = RX + (size_t)b * 6 * NN + j; const double R1 = rx[0], R2 = rx[NN], Gc = rx[2 * NN]; const double* rb = rx - j;
  const int i0 = j / NINT, i1 = (i0 + 1) * NINT <= NN - 1 ? i0 + 1 : i0, fr = j % NINT; const double w1 = (double)fr / NINT, w0 = 1.0 - w1;
  const double aF = rb[3 * NN + i0 * NINT], aP = rb[4 * NN + i0 * NINT], aI = rb[5 * NN + i0 * NINT], bF = rb[3 * NN + i1 * NINT], bP = rb[4 * NN + i1 * NINT], bI = rb[5 * NN + i1 * NINT];
  const u32 k0 = SD[2 * b], k1 = SD[2 * b + 1];
  const double* lv = LV + (size_t)b * 3 * NSL;
  double* st = ST + (size_t)b * 3 * NN + j;
  const int noisy = NOISE;
  const double dt = DT_, lam = DT_ / DX_, idx = 1.0 / DX_, itau = 1.0 / TAU_, itee = 1.0 / TEE_, nu0 = NU0_;
  const int wall = (j == NN - 1) || (MIR && j == 0), src = (!MIR && j == 0);
  const int rr = (j == NN - 1) ? NN - 2 : j + 1, ll = (j == 0) ? 1 : j - 1; const double sr = (j == NN - 1) ? -1.0 : 1.0, sl = (j == 0) ? -1.0 : 1.0;
  double h = st[0], q = st[NN], P = st[2 * NN];
  double hs, m, mK, im, g, K;
#define LEVEL(i) { const int kk = KB[i], k2 = kk + 1 < NSL ? kk + 1 : NSL - 1; const double w = TB[3 * (i) + 2]; const double* A = lv + 3 * kk; const double* B = lv + 3 * k2; \
    hs = 1.0 + (A[0] + w * (B[0] - A[0])) * W0 + (A[1] + w * (B[1] - A[1])) * W1 + (A[2] + w * (B[2] - A[2])) * W2; \
    m = sqrt(hs); const double gg = g0 * m, s = (1 + gg) / sqrt(1 + 2 * gg); K = K0 * ((s / s1) * (s / s1) / hs); mK = m * K; im = 1.0 / m; g = fV ? 1.0 / mK : 1.0; }
  LEVEL(0)
  double href = hs + (TB[0] * R1 + TB[1] * R2) * g;
  double um = 0, um5 = 0, hmin = 9.0, acc = 0, sq = 0, sh = 0, Fq = 0, FP = 0, FI = 0, vn = 0; double tdead = 0;
  for (int i = 0; i < nt; i++) {
    const u32 n = n0 + (u32)i; const int fwd = !(n & 1u);
    if (noisy && ((n % HOLD) == 0 || i == 0)) {
      u32 r[4]; philox(n / HOLD, (u32)i0, k0, k1, r);
      const double a = sqrt(h * im);
      Fq = aF * a * normal(r[0], ZT); FP = aP * a * normal(r[1], ZT); if (aI > 0) FI = aI * normal(r[2], ZT); if (src) vn = aV * normal(r[3], ZT);
      if (fr) { philox(n / HOLD, (u32)i1, k0, k1, r); Fq = w0 * Fq + w1 * bF * a * normal(r[0], ZT); FP = w0 * FP + w1 * bP * a * normal(r[1], ZT); FI = w0 * FI + w1 * (bI > 0 ? bI * normal(r[2], ZT) : 0.0); }
    }
    const double phi = mK * (h - href), u = q / h, f2 = q * u - P;
    aq[j] = q; af[j] = f2; ap[j] = phi; au[j] = u;
    { const double x = fabs(u); if (x > um) um = x; if (h < hmin) hmin = h; if (tdead == 0 && (!(h > 1e-6) || !(x < 1e9))) tdead = (double)n + 1; }
    if ((i % DEC) == 0) { double* y = Y + 5 * ((size_t)b * NREC + i / DEC); const double v = phi - im * P; if (j == NN - 1) { y[0] = v; y[2] = h - href; } if (j == 0) { y[1] = v; y[3] = h - href; } if (j == JC) y[4] = h; }
    __syncthreads();
    sq += q; sh += h;                                       // mean speed over NMEAN steps at every node
    if (((n + 1u) % NMEAN) == 0u) { const double x = fabs(sq / sh); if (x > um5) um5 = x; sq = 0; sh = 0; }
    double dq, df, dp, du; const double qnb = wall ? aq[j == 0 ? 1 : NN - 2] : 0.0;
    if (fwd) { dq = sr * aq[rr] - q; df = af[rr] - f2; dp = ap[rr] - phi; du = sr * au[rr] - u; }
    else { dq = q - sl * aq[ll]; df = f2 - af[ll]; dp = phi - ap[ll]; du = u - sl * au[ll]; }
    double hst = h - lam * dq, qst = q - lam * df - lam * (h * im) * dp - dt * q * itau, Pst = P + dt * itee * (nu0 * h * du * idx - P);
    if (SHUNT) hst -= dt * Gc * phi;
    if (noisy) { hst += dt * FI; qst += dt * Fq; Pst += dt * FP; }
    if (wall) qst = 0.0;
    double hp = 0, qp = 0, Pp = 0;
    if (src) {
      hp = h - lam * (aq[1] - q); qp = q - lam * (af[1] - f2) - lam * (h * im) * (ap[1] - phi) - dt * q * itau + dt * Fq; Pp = P + dt * itee * (nu0 * h * (au[1] - u) * idx - P);
    }
    if (KB[i + 1] != KB[i] || TB[3 * i + 5] != TB[3 * i + 2]) LEVEL(i + 1)
    const double href1 = hs + (TB[3 * i + 3] * R1 + TB[3 * i + 4] * R2) * g, H0 = src ? href1 + vn / mK : 0.0;
    if (src) closeend(hp, qp, Pp, H0, K, m, Zs, press, nu0 * itee, &hst, &qst, &Pst);
    const double phis = mK * (hst - href1), us = qst / hst, f2s = qst * us - Pst;
    bq[j] = qst; bf[j] = f2s; bp[j] = phis; bu[j] = us;
    __syncthreads();
    if (!fwd) { dq = sr * bq[rr] - qst; df = bf[rr] - f2s; dp = bp[rr] - phis; du = sr * bu[rr] - us; }
    else { dq = qst - sl * bq[ll]; df = f2s - bf[ll]; dp = phis - bp[ll]; du = us - sl * bu[ll]; }
    double hn = 0.5 * (h + hst - lam * dq), qn = 0.5 * (q + qst - lam * df - lam * (hst * im) * dp - dt * qst * itau), Pn = 0.5 * (P + Pst + dt * itee * (nu0 * hst * du * idx - Pst));
    if (SHUNT) { hn -= 0.5 * dt * Gc * phis; if (!wall) acc += -0.5 * dt * Gc * (phi + phis) + dt * FI; }
    if (noisy) { hn += 0.5 * dt * FI; qn += 0.5 * dt * Fq; Pn += 0.5 * dt * FP; }
    if (src) {
      hp = 0.5 * (h + hst - lam * (bq[1] - qst));
      qp = 0.5 * (q + qst - lam * (bf[1] - f2s) - lam * (hst * im) * (bp[1] - phis) - dt * qst * itau) + 0.5 * dt * Fq;
      Pp = 0.5 * (P + Pst + dt * itee * (nu0 * hst * (bu[1] - us) * idx - Pst));
      closeend(hp, qp, Pp, H0, K, m, Zs, press, nu0 * itee, &hn, &qn, &Pn);
    }
    if (wall) { qn = 0.0; if (FLUX) { if (j == 0) hn = h - lam * (fwd ? qnb : bq[1]); else hn = h + lam * (fwd ? bq[NN - 2] : qnb); } }
    h = hn; q = qn; P = Pn; href = href1;
  }
  st[0] = h; st[NN] = q; st[2 * NN] = P;
  { const double x = fabs(q / h); if (x > um) um = x; if (h < hmin) hmin = h; }
  __syncthreads();
  aq[j] = um; af[j] = um5; ap[j] = hmin; au[j] = acc; bq[j] = tdead;
  __syncthreads();
  if (j == 0) {
    double a = 0, c = 0, d = 9.0, e = 0, t = 0;
    for (int l = 0; l < NN; l++) { if (aq[l] > a) a = aq[l]; if (af[l] > c) c = af[l]; if (ap[l] < d) d = ap[l]; e += au[l]; if (bq[l] > 0 && (t == 0 || bq[l] < t)) t = bq[l]; }
    double* o = OUT + 5 * b; o[0] = a; o[1] = c; o[2] = d; o[3] = e * DX_; o[4] = t;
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
        self.torch = torch
        tl = os.path.join(os.path.dirname(torch.__file__), "lib")
        if Program.lib is None:
            os.add_dll_directory(tl)
            Program.lib = ct.CDLL(sorted(glob.glob(os.path.join(tl, "nvrtc64_*.dll")))[0]); Program.cu = ct.WinDLL("nvcuda.dll")
        R, self.cu = Program.lib, Program.cu
        prog = ct.c_void_p(); src = SRC.encode()
        _check(R.nvrtcCreateProgram(ct.byref(prog), src, b"steps.cu", 0, None, None), "nvrtcCreateProgram")
        opt = ["--gpu-architecture=sm_75", "--std=c++14", "-fmad=" + ("true" if fmad else "false")] + ["-D%s=%s" % kv for kv in defs.items()]
        if defs["NN"] > 384:                                          # long rows (finer grids): the threads of one group must fit into the registers of one processor of the card (4 x 16,384)
            opt.append("--maxrregcount=%d" % (16384 // (32 * -(-defs["NN"] // 128)) // 8 * 8))
        arr = (ct.c_char_p * len(opt))(*[o.encode() for o in opt])
        rc = R.nvrtcCompileProgram(prog, len(opt), arr)
        n = ct.c_size_t(); R.nvrtcGetProgramLogSize(prog, ct.byref(n)); log = ct.create_string_buffer(n.value + 1); R.nvrtcGetProgramLog(prog, log)
        self.log = log.value.decode(errors="replace")
        if rc:
            raise RuntimeError("nvrtc: code %d\n%s" % (rc, self.log))
        _check(R.nvrtcGetCUBINSize(prog, ct.byref(n)), "nvrtcGetCUBINSize"); self.bin = ct.create_string_buffer(n.value)
        _check(R.nvrtcGetCUBIN(prog, self.bin), "nvrtcGetCUBIN"); R.nvrtcDestroyProgram(ct.byref(prog))
        self.f = None

    def load(self):
        self.torch.zeros(1, device="cuda")                            # the context of torch is made and current
        mod = ct.c_void_p(); self.f = ct.c_void_p()
        _check(self.cu.cuModuleLoadData(ct.byref(mod), self.bin), "cuModuleLoadData"); _check(self.cu.cuModuleGetFunction(ct.byref(self.f), mod, b"steps"), "cuModuleGetFunction")

    def start(self, groups, threads, args):
        vals = [ct.c_void_p(a.data_ptr()) if hasattr(a, "data_ptr") else a for a in args]
        ptr = (ct.c_void_p * len(vals))(*[ct.cast(ct.pointer(v), ct.c_void_p) for v in vals])
        s = ct.c_void_p(self.torch.cuda.current_stream().cuda_stream)
        _check(self.cu.cuLaunchKernel(self.f, groups, 1, 1, threads, 1, 1, 0, s, ptr, None), "cuLaunchKernel")


def defines(job, nrec):
    g = job.geo; r = lambda v: repr(float(v))
    return dict(NN=g.NN, MIR=int(g.mirror), FLUX=int(job.wall == "flux"), HOLD="%du" % job.hold, NMEAN="%du" % job.nmean,DEC=job.dec, NREC=nrec, NINT=job.nint, NSL=job.nslots, NOISE=int(job.has_noise), SHUNT=int(bool(job.gc.any())),
                DT_=r(job.dt), DX_=r(g.dx), TAU_=r(TAU), TEE_=r(TEE), NU0_=r(NU0))


def run(job, keep=False, nsteps=None, chunk=800, fmad=True, state=None, n0=0, log=None):
    """all rows of the job on the graphics processor; state (B, 3, NN) and n0: go on from there; returns the dict of msim.run (Z etc.), with charge_in, speed and lowest density per chunk"""
    import torch
    g, B, nr = job.geo, job.B, (chunk + job.dec - 1) // job.dec
    pr = Program(defines(job, nr), fmad); pr.load()
    dev = lambda v, t=torch.float64: torch.tensor(np.ascontiguousarray(v), dtype=t, device="cuda")
    r = slice(1, -1)
    GE = dev(np.stack([g.K0[r], g.g0[r], job.WS[0][r], job.WS[1][r], job.WS[2][r]]))
    RP = dev(np.stack([job.formV.astype(float), job.press.astype(float), job.R / ZU, job.aV], 1))
    RX = dev(np.stack([job.R12[:, 0], job.R12[:, 1], job.Gc, job.aF, job.aP, job.aI], 1)[:, :, r])
    LV = dev(job.LV)
    SD = torch.tensor(np.stack([job.seed & np.uint64(0xFFFFFFFF), job.seed >> np.uint64(32)], 1).astype(np.uint32).view(np.int32).copy(), device="cuda")
    ZT = dev(M_.ZT)
    if state is None:
        lev = job.levels(n0); h0 = 1.0 + lev @ job.WS[:, r]
        state = np.zeros((B, 3, g.NN)); state[:, 0] = h0
    ST = dev(state); Y = torch.zeros((B, nr, 5), dtype=torch.float64, device="cuda"); OUT = torch.zeros((B, 5), dtype=torch.float64, device="cuda")
    R = M_.Reader(M_.slot_reads(job.nslots, job.Tset), shape=(B, 5))
    nsteps = job.nsteps if nsteps is None else nsteps
    done, rec, um, um5, hm, qin, first = 0, [], [], [], [], np.zeros(B), np.zeros(B)
    torch.cuda.synchronize(); t0 = time.time()
    while done < nsteps:
        nt = min(chunk, nsteps - done); n = n0 + done
        c1, c2, k, w = job.tables(n, nt + 1)
        TB, KB = dev(np.stack([c1, c2, w], 1)), dev(k, torch.int32)
        pr.start(B, g.NN, [GE, RP, RX, LV, SD, TB, KB, ZT, ST, Y, OUT, ct.c_int(nt), ct.c_uint(n)])
        o = OUT.cpu().numpy(); tt = (n + np.arange(0, nt, job.dec)) * job.dt
        um.append(o[:, 0].copy()); um5.append(o[:, 1].copy()); hm.append(o[:, 2].copy()); qin += o[:, 3]; first = np.where((first == 0) & (o[:, 4] > 0), o[:, 4], first)
        if keep or ((R.t1 > tt[0] - 1e-6) & (R.t1 - R.T < tt[-1] + 1e-6)).any():
            y = Y.cpu().numpy()[:, :len(tt)].transpose(1, 0, 2)
            R.add(tt, y)
            if keep:
                rec.append((tt, y.copy()))
        done += nt
        if log and (done // chunk) % log == 0:
            print("   %d of %d steps, %.0f s" % (done, nsteps, time.time() - t0), flush=True)
    sec = time.time() - t0
    dead = first > 0
    Z = M2.finish(job, R)
    um, um5, hm = np.array(um), np.array(um5), np.array(hm)
    return dict(Z, umax=um.max(0), umean=um5.max(0), hmin=hm.min(0), dead=dead, dead_t=np.where(dead, first * job.dt, np.nan), seconds=sec, rec=rec,
                um=um, umean_c=um5, hm=hm, qin=qin, state=ST.cpu().numpy(), log=pr.log)


if __name__ == "__main__":                                           # compiles only (no graphics processor needed)
    for kind in ("quarter", "mirror"):
        g = M_.Geo(kind); job = M2.Job(g, [dict(tag="x", noise=1.0, seed=1, gc=0.1 if kind == "mirror" else 0.0, lc=50.0)])
        t = time.time(); p = Program(defines(job, 400)); print(kind, "compiled in %.1f s, %d bytes" % (time.time() - t, len(p.bin)), p.log.strip()[:2000])
