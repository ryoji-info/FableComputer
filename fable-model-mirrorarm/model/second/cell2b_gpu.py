# -*- coding: utf-8 -*-
"""Second sitting.  The kernel of cell2_gpu.py (first sitting, not changed) with the longer record of cell2b.py.  The kernel's text is taken from cell2_gpu.SRC and the places below are
replaced in memory; each must occur exactly once.  Nothing of the time step is touched.

    k = Kernel2B(geo, rows, m=1751, nslot=None);  res = k.run(tend)        the same result as cell2b.Cell2B(...).run(tend)
Everything on the card runs through common/with_gpu.py."""
import ctypes
import math
import time

import numpy as np
import torch

import cell2_gpu as G
from cell2 import BLK
from cell2b import NAMES, NRING, TablesB, nsub

_REP = [
    # one more array (partial sums of u for the 40-fs average) and a wider record
    ("double* ST, ll* XX, double* QQ, double* WS, double* OUT)", "double* ST, ll* XX, double* QQ, double* WS, double* RB, double* OUT)"),
    ("  __syncthreads();\n  int lp = -1, li = -1; double le = -2.0;\n",
     "  __syncthreads();\n  double* const rb = RB + ((size_t)R*N + f)*(NRING + 1); double S40 = cell ? rb[NRING] : 0.0, usum = 0.0; int nu = 0, ri = (int)(((ll)ib0*32/NSUB) % NRING);\n  int lp = -1, li = -1; double le = -2.0;\n"),
    ("    double um = 0.0, low = 1e300, Y = 0.0, W = 0.0, y = 0.0;\n", "    double um = 0.0, low = 1e300, Y = 0.0, W = 0.0, y = 0.0, Am = 0.0, Bm = 0.0, u40 = 0.0;\n"),
    ("          u = q*inv(h); um = fmax(um, fabs(u)); low = fmin(low, h); PUBLISH\n",
     "          u = q*inv(h); um = fmax(um, fabs(u)); low = fmin(low, h); PUBLISH\n          usum += u; if (++nu == NSUB) { S40 += usum - rb[ri]; rb[ri] = usum; usum = 0.0; nu = 0; if (++ri == NRING) ri = 0; u40 = fmax(u40, fabs(S40)); }\n"),
    ("Pw = (al - nu*v)/TEE; Gw = al + nu*k*v; W += 0.25*(v - rm);\n", "Pw = (al - nu*v)/TEE; Gw = al + nu*k*v; W += 0.25*(v - rm); Am += 0.25*(H + (f == N ? RR : -RR)*Q - rm); Bm += 0.25*P;\n"),
    ("*13;\n", "*NOUT;\n"),
    ("O[4] = W; O[7] = h_[N]; }", "O[4] = W; O[7] = h_[N]; O[13] = Am; O[14] = Bm; }"),
    ("O[8] = h_[1]; }", "O[8] = h_[1]; O[15] = Am; O[16] = Bm; }"),
    ("c_[f] = us; d_[f] = h; }", "c_[f] = us; d_[f] = h; fq_[f] = u40; }"),
    ("double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0; for (int n = f;", "double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0, m5 = 0.0; for (int n = f;"),
    ("m3 = fmax(m3, c_[n]); m4 += d_[n]; }", "m3 = fmax(m3, c_[n]); m4 += d_[n]; m5 = fmax(m5, fq_[n]); }"),
    ("fh_[f + 96] = m4; }", "fh_[f + 96] = m4; fh_[f + 128] = m5; }"),
    ("double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0; for (int n = 0;", "double m1 = 0.0, m2 = 1e300, m3 = 0.0, m4 = 0.0, m5 = 0.0; for (int n = 0;"),
    ("m4 += fh_[n + 96]; }", "m4 += fh_[n + 96]; m5 = fmax(m5, fh_[n + 128]); }"),
    ("O[12] = m4*DX; }", "O[12] = m4*DX; O[17] = m5/(NRING*NSUB); }"),
    ("  if (cell) { Sh[f] = h; Sq[f] = q;", "  if (cell) { rb[NRING] = S40; Sh[f] = h; Sq[f] = q;"),
]
SRC = G.SRC
for _a, _b in _REP:
    assert SRC.count(_a) == 1, (SRC.count(_a), _a)
    SRC = SRC.replace(_a, _b)


class Kernel2B(G.Kernel2):
    def __init__(self, geo, rows, dev="cuda", m=1751, nslot=None, tables=None):
        tb = tables or TablesB(geo, rows, m, nslot); keep_src, keep_c = G.SRC, G.compile_
        more = dict(NOUT=len(NAMES), NRING=NRING, NSUB=nsub(tb.dt)); G.SRC = SRC; G.compile_ = lambda defs, **k: keep_c(dict(defs, **more), **k)
        try:
            super().__init__(geo, rows, dev, m, nslot, tables=tb)
        finally:
            G.SRC, G.compile_ = keep_src, keep_c
        self.ring = torch.zeros(self.B * self.n * (NRING + 1), dtype=torch.float64, device=dev)

    def begin(self, tend):
        super().begin(tend)
        self.out = torch.zeros(self.nb, self.B, len(NAMES), dtype=torch.float64, device=self.dev)

    def advance(self, blocks):
        """one launch"""
        t = self.clock + self.par + [self.st, self.X, self.Q, self.ws, self.ring, self.out]
        args = [ctypes.c_int(blocks), ctypes.c_int(self.done), ctypes.c_int(self.T.nl + 1), ctypes.c_int(self.B)] + [ctypes.c_uint64(x.data_ptr()) for x in t]
        ptr = (ctypes.c_void_p * len(args))(*[ctypes.cast(ctypes.pointer(a), ctypes.c_void_p) for a in args])
        self._ok(self.cu.cuLaunchKernel(self.fn, self.B, 1, 1, self.n + 1, 1, 1, 0, None, ptr, None), "launch"); self.done += blocks

    def run(self, tend, log=None, per_launch=0.12):
        self.begin(tend); tic = time.time(); step, last = 1, time.time()
        while self.done < self.nb:
            k = min(step, self.nb - self.done); t0 = time.time(); self.advance(k); torch.cuda.synchronize(); s = time.time() - t0
            if k == step:
                step = int(max(1, min(4 * step, k * per_launch / max(s, 1e-4), 512)))
            if log and time.time() - last > 60:
                log("   %3.0f %%, %.0f s" % (100.0 * self.done / self.nb, time.time() - tic)); last = time.time()
        fin = (torch.isfinite(self.st[:, 0]).all(1) & torch.isfinite(self.st[:, 1]).all(1)).cpu().numpy(); sec = time.time() - tic
        out = self.out.cpu().numpy(); o = {k: out[:, :, i] for i, k in enumerate(NAMES)}
        return dict(o, t=(np.arange(self.nb) + 1) * BLK * self.dt, dt=self.dt, finite=fin, x0speed=self.ws[:, 4].cpu().numpy(), seconds=sec, nsteps=self.nb * BLK, through_contact=self.Q.sum(1).cpu().numpy(),
                    state=[self.st[:, 0, :-1].cpu().numpy(), self.st[:, 1, :-1].cpu().numpy(), self.st[:, 2].cpu().numpy()])

    def close(self):
        self.ring = None; super().close()


if __name__ == "__main__":                                                  # compile only, no card
    import cell2 as M
    for g, two, sh in ((M.quarter(), 0, 0), (M.mirror(), 0, 1), (M.mirror(), 1, 1)):
        t = time.time(); keep = G.SRC; G.SRC = SRC
        img = G.compile_(dict(N=g.n, MIR=int(g.mirror), TWO=two, SHUNT=sh, NG=len(g.sgates), SCUT=0 if g.mirror else 10, NAV=33, DT=1.1e-3, DX=2.5e-3, RR=0.44, FR=3e-4, CM=0.99, KK=0.01, NU0=0.015, TEE=0.33, TAU=3.4, NOUT=len(NAMES), NRING=NRING, NSUB=4))
        G.SRC = keep; print(g.kind, "two", two, "shunt", sh, "cubin bytes", len(img), "%.1f s" % (time.time() - t))
