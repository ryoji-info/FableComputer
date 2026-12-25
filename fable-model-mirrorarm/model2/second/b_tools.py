# -*- coding: utf-8 -*-
"""Stage B: what the parts B2 and B3 share.  Built on stage A's cell3.py and cell3_gpu.py, which stay as they are: the change of the kernel is made in memory.

Source end of a quarter cell, two more forms beside this code's own (density kept, no stress only while fluid flows in, sharp change once per step):
  CTL = 1    the control of Part V's folder source_end: density kept and no stress at all times, at x = 0 itself.  On the processor: Cell3(..., branch="in").
  WID = w    the change between the two cases fades linearly while the fluid speed at x = 0 is between -w and +w (as in source_end/forms.py).  On the processor: Fade(..., wid=w).
Both 0: the kernel of stage A, with the same text."""
import math, os, sys

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False)
import cell3 as C
import cell3_gpu as G

RAWB = os.path.join(HERE, "b_raw")
OLD = "const bool in = q > 0.0; const double Po = Pi + w.Pl*a; if (in) b = Po/w.den; a -= w.rho*b;\n  hb = h + a + b; qb = q + w.l*a + w.su*b; Pb = in ? 0.0 : Po; }"
NEW = """
#if CTL || FADE
  const double phi = CTL ? 1.0 : fmin(fmax(0.5*(q/(h*WID) + 1.0), 0.0), 1.0); const double Po = Pi + w.Pl*a; b = phi*Po/w.den; a -= w.rho*b;
  hb = h + a + b; qb = q + w.l*a + w.su*b; Pb = (1.0 - phi)*Po; }
#else
  """ + OLD + """
#endif
"""
assert G.SRC.count(OLD) == 1
G.SRC = G.SRC.replace(OLD, NEW)
END = dict(ctl=0, wid=0.0)                                                      # the form of the source end for the kernels that are made next
_defines = G.defines
G.defines = lambda *a: dict(_defines(*a), CTL=int(END["ctl"]), FADE=int(END["wid"] > 0), WID=float(END["wid"] or 1.0))


class Fade(C.Cell3):
    """array version with the fading change"""

    def __init__(self, *a, wid=0.01, **k):
        self.wid = wid; super().__init__(*a, **k)

    def _end(self, H0, hi, qi, Pi, w):
        l, su, Pl, A1, rho, den, _ = w; a = (self.c["mK0"] * (H0 - hi) + self.Z * (self.J - qi) + self.v) / A1; Po = Pi + Pl * a; phi = (0.5 * (qi / (hi * self.wid) + 1.0)).clamp(0.0, 1.0)
        b = phi * Po / den; a = a - rho * b; return hi + a + b, qi + l * a + su * b, (1.0 - phi) * Po


class Periods:
    """a kernel that is run in whole numbers of half carrier periods; every run begins at the clock's time 0, so with voltages that are on at all times runs can follow each other.
    m, the steps per half period, must be a multiple of 32."""

    def __init__(self, geo, rows, m, state=None, ctl=0, wid=0.0):
        assert m % C.BLK == 0; END.update(ctl=ctl, wid=wid); self.k = G.Kernel3(geo, rows, m=m, state=state); self.T, self.m, self.geo = self.k.T, m, geo; END.update(ctl=0, wid=0.0)

    def run(self, halves):
        """advances by this many half periods; the record"""
        o = self.k.run((halves * self.m // C.BLK - 0.5) * C.BLK * self.k.dt); assert o["nsteps"] == halves * self.m; return o

    def get(self):
        return self.k.st[self.k.now].cpu().numpy()

    def put(self, state):
        self.k.st[self.k.now].copy_(torch.tensor(np.ascontiguousarray(state), dtype=torch.float64, device=self.k.dev))

    def close(self):
        self.k.close()


def phasors(o, tab, periods, read="y"):
    """phasors at 1 THz over each whole carrier period of a record: [period][row][right, left]"""
    return np.stack([C.phasor(o, tab, read, n * C.T0, (n + 1) * C.T0, 0) for n in range(periods)])


def line(y):
    """slope per index and largest distance from the line"""
    x = np.arange(len(y)); p = np.polyfit(x, y, 1); return float(p[0]), float(np.abs(y - np.polyval(p, x)).max())


def two_by_two(Z, F, size, first):
    """rate from the 2 x 2 map of the phasor: over a carrier period (Re Z, Im Z) of the wave is multiplied by one real 2 x 2 matrix once only the slowest 1-THz wave is left.  The matrix is the least-squares
    fit over the periods from number `first` on, both starts together; the rate is ln|its largest eigenvalue|, also where the wave is not in step with the pump and its size swings.
    Z, F [period][start]: phasors, factors after the period; returns (rate, angle of the eigenvalue in degrees, rate of the second eigenvalue)"""
    v = lambda z: np.stack([z.real, z.imag]); J = range(Z.shape[1]); a = np.concatenate([v(Z[first - 1:-1, j] * F[first - 1:-1, j]) for j in J], 1) / size; b = np.concatenate([v(Z[first:, j]) for j in J], 1) / size
    e = np.linalg.eigvals(b @ np.linalg.pinv(a, rcond=1e-3)); e = e[np.argsort(-np.abs(e))]; return float(np.log(np.abs(e[0]))), float(np.degrees(np.angle(e[0]))), float(np.log(max(np.abs(e[1]), 1e-30)))