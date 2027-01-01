# -*- coding: utf-8 -*-
"""Part VIII, lane second: Part VII's kernel for the graphics card (cell4_gpu.py, unchanged copy of round 3) with a clock factor per row and slot (PLAN8.md, 1.1).  Double precision.

The kernel's text is that of cell4_gpu.py with the replacements of CHANGES, each of which must occur the given number of times:
  - two more arguments: GF [row][slot], the clock factors, and KG [group of 8 steps], the slot whose factor acts in the group (cell8.slot_of_group: the factor of a slot acts from the first group of 8 steps that begins in the slot;
    the burst is zero at the border of two slots);
  - the time function of the clock in the middle of a step, and the two that the reads at the wall use, times the factor.
With every factor 1 the numbers are those of cell4_gpu.py.  Kind N is a row with exchanged clock halves (cell8.model_row), an arm of another length a geometry of its own (cell8.geometry): one batch holds arms of one length; kinds,
levels, friction times, factors, noise scales and seeds may differ from row to row.
The random numbers are Part VII's (601 lanes per row, xorshift64*), so a row has the digits of cell8.Tile with lanes = 601, to rounding; the rows with noise that were made on the processor with noise8.Tile are other draws of the same noise.

    k = Kernel8(geo, rows, g, nslot);  o = k.run(tend);  k.close()             o: the records of cell4_gpu.Kernel3.run ("sr", "sl", "umax", "low", "t", "dt" ...)
Everything on the card runs through common\\with_gpu.py.
Subagent "second, first sitting, taken over" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import ctypes

import numpy as np
import torch

import cell4 as C
import cell4_gpu as G
from cell8 import slot_of_group

CHANGES = [("""    , const double* WS
#endif
    )
{""", """    , const double* WS
#endif
    , const double* GF, const int* KG)
{""", 1),
           ("const int k0 = kp[i], k1 = ki[i]; const double e0 = ee[i];", "const int k0 = kp[i], k1 = ki[i]; const double e0 = ee[i], gk = GF[(size_t)R*(NL - 1) + KG[i]];", 1),
           ("a1[k] = p1[(size_t)k*NT + 2*s + 1];", "a1[k] = gk*p1[(size_t)k*NT + 2*s + 1];", 1),
           ("r0 += p1[(size_t)k*NT + 16]*en[4 + k]; rm += p1[(size_t)k*NT + 17]*en[4 + k];", "r0 += gk*p1[(size_t)k*NT + 16]*en[4 + k]; rm += gk*p1[(size_t)k*NT + 17]*en[4 + k];", 1)]
SRC8 = G.SRC
for _a, _b, _n in CHANGES:
    assert SRC8.count(_a) == _n, "the kernel's text has changed: " + _a[:40]
    SRC8 = SRC8.replace(_a, _b)
_images = {}; _compile = G.compile_


def compile8(defs, regs):
    """as cell4_gpu.compile_, for the text SRC8"""
    key = tuple(sorted(defs.items())) + (regs,)
    if key not in _images:
        old = G.SRC; keep = dict(G._images)
        try:
            G.SRC = SRC8; G._images.clear(); _images[key] = _compile(defs, regs=regs)
        finally:
            G.SRC = old; G._images.clear(); G._images.update(keep)
    return _images[key]


class Kernel8(G.Kernel3):
    def __init__(self, geo, rows, g, nslot, m=None):
        try:                                                                    # the constructor of Kernel3 with the changed text
            G.compile_ = lambda defs, arch="sm_75", regs=128: compile8(defs, regs)
            super().__init__(geo, rows, m=m, nslot=nslot)
        finally:
            G.compile_ = _compile
        g = np.asarray(g, float); assert geo.mirror and self.parts == 1 and g.shape == (self.B, self.T.nl), (g.shape, self.B, self.T.nl)
        self.gf = torch.tensor(np.ascontiguousarray(g), dtype=torch.float64, device=self.dev)

    def begin(self, tend):
        super().begin(tend); self.kg = torch.tensor(slot_of_group(self.nb * (C.BLK // C.PK), self.dt, self.T.nl), dtype=torch.int32, device=self.dev)

    def advance(self, blocks):
        t = self.clock + self.par + [self.st[0], self.st[0], self.X[0], self.X[0], self.Q, self.uf, self.out] + self.WS + [self.gf, self.kg]
        args = [ctypes.c_int(blocks), ctypes.c_int(self.done), ctypes.c_int(self.T.nl + 1), ctypes.c_int(self.B), ctypes.c_int(self.nt)] + [ctypes.c_uint64(x.data_ptr()) for x in t]
        ptr = (ctypes.c_void_p * len(args))(*[ctypes.cast(ctypes.pointer(a), ctypes.c_void_p) for a in args])
        self._ok(self.cu.cuLaunchKernel(self.fn, self.B, 1, 1, self.M + 1, 1, 1, 0, None, ptr, None), "launch"); self.done += blocks

    def close(self):
        super().close(); self.gf = self.kg = None; torch.cuda.empty_cache()


if __name__ == "__main__":                                                  # compile only, no card needed
    import time
    import cell8 as E
    for eps in (0.0, 0.02, -0.02):
        geo = E.geometry(eps); r = [E.model_row(dict(Si=[1.0], SoL=[0.2], SoR=[0.2]), 0.26, k, 3.4359, 0.686, 1, eps) for k in "PN"]; tb = C.Tables(geo, r); p, M, nwa, sh = G.layout(tb); t = time.time(); d = G.defines(geo, tb, p, M, nwa); a = G.compile_(d, regs=G.registers(M)); b = compile8(d, G.registers(M))
        print("eps %+.2f: %d cells, %d blocks per row, %d threads, E %d, m needed %d, shared bytes %d, registers %d, machine code %d bytes (Part VII's %d), %.1f s" % (eps, geo.n, p, M + 1, tb.E, tb.m_need, sh, G.registers(M), len(b), len(a), time.time() - t), flush=True)
