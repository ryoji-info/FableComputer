# -*- coding: utf-8 -*-
"""Second sitting (23 December 2026, evening): the set-up of cellmodel.py with the read of the plan's added part A.  Used by msim2.py (processor) and card2.py (graphics processor).
Geometries, electrodes, forms P and V, side contact, tables in time and the generator of random numbers are those of cellmodel.py, unchanged.  New here:

The read (plan, part A).  At the wall of a read end, with m, K, h_s of the rest state at that end:
      V(t) = m K (h - h_ref) - (m/h_s) P ,        Z = phasor of V at the carrier / [m (K + nu^ s)] ,   nu^ = nu0/(1 + s tau_ee), s = i w0
Records per time: V right, V left, y right, y left (y = h - h_ref, Part VI's read), h at x = 0 (mirror) or at the source end (quarter).

Random stress: none on a node that is a wall; quarter cell: none on the nodes within 15 nm of x = 0 (clear_nm).

nint: the random numbers belong to nodes of a coarser grid, every nint-th node; between them the random force, stress rate and current are interpolated linearly (their sum over the cell stays the same).
nint = 1: every node has its own.  With nint = 2 on twice the grid cells both grids see the same noise, number by number."""
import math

import numpy as np

import cellmodel as M
from cellmodel import C, E, G, HOLD, LU, NU0, SLOT, TAU, TEE, THETA1, TR5, TSET, W0, ZU, Geo, Reader, draw, slot_reads       # noqa: F401  (used by the modules that import this one)

SC = 1j * W0
NUH = NU0 / (1 + SC * TEE)                      # nu^ at the carrier
CLEAR = 15.0                                    # nm


class Job(M.Job):
    def __init__(self, geo, rows, npp=400, nslots=17, dec=2, Tset=TSET, hold=HOLD, wall=None, nint=1, clear_nm=CLEAR, stress_at_wall=False, parts=(1, 1, 1, 1)):
        super().__init__(geo, rows, npp=npp, nslots=nslots, dec=dec, Tset=Tset, hold=hold, wall=wall)
        g = geo; assert g.N % nint == 0
        self.nint, self.clear_nm = nint, clear_nm
        Th, dxb = hold * self.dt, nint * g.dx
        i = np.arange(0, g.NN, nint) + 1                              # nodes of the scheme that own random numbers
        dxj = np.full(len(i), dxb)
        if not g.mirror:
            dxj[0] = dxb / 2
        self.aF[:] = 0.0; self.aP[:] = 0.0; self.aI[:] = 0.0
        self.aF[:, i] = np.sqrt(2 * self.th[:, None] / (TAU * dxj[None] * Th))
        self.aP[:, i] = np.sqrt(2 * self.th * NU0 / (TEE ** 2 * dxb * Th))[:, None]
        self.aI[:, i] = np.sqrt(2 * self.th[:, None] * self.Gc[:, i] / (dxb * Th))
        if not stress_at_wall:
            self.aP[:, g.NN] = 0.0                                    # the wall at x = L
            if g.mirror:
                self.aP[:, 1] = 0.0
            else:
                self.aP[:, 1:-1][:, g.x[1:-1] * LU < clear_nm - 1e-9] = 0.0
        for a, p in zip((self.aF, self.aP, self.aI, self.aV), parts):         # parts: factors on force, stress, current of the side contact, voltage of the series contact (only for looks at one source alone)
            a *= p
        self.den = self.divisor()

    def wall_level(self, end):
        """(m, K, h_s) of the rest state per (row, slot) at the end "right" (x = L) or "left" (x = -L, or the source end)"""
        g = self.geo; k = g.NN if end == "right" else 1
        hs = 1.0 + self.LV @ self.WS[:, k]
        return np.sqrt(hs), g.K0[k] * G.kfac(hs, g.g0[k]), hs

    def divisor(self):
        """m (K + nu^ s) per (row, slot) for the two ends"""
        out = {}
        for e in ("right", "left"):
            m, K, _ = self.wall_level(e); out[e] = m * (K + NUH * SC)
        return out

    def noise_weights(self):
        """for the processor: (index of the lower and of the upper owner node, weight of the upper one) per real node"""
        j = np.arange(self.geo.NN); lo = j // self.nint; w = (j % self.nint) / self.nint
        return lo, np.minimum(lo + 1, self.geo.N // self.nint), w


def finish(job, R):
    """phasors from a reader whose records are (V right, V left, y right, y left, h at the centre): dict with
    Z the arm's output with the read of part A (row, read end, slot); Zr, Zl the two ends; Y, Yr, Yl the same with Part VI's read; Zc the 1-THz phasor of h at the centre"""
    with np.errstate(all="ignore"):
        A = np.moveaxis(R.Z().reshape(len(TR5), job.nslots, job.B, 5), 2, 0)
        Zr, Zl = A[..., 0] / job.den["right"][:, None], A[..., 1] / job.den["left"][:, None]
    Yr, Yl = A[..., 2], A[..., 3]; o = lambda r, l: (r - l) / 2 if job.geo.mirror else r
    return dict(Z=o(Zr, Zl), Zr=Zr, Zl=Zl, Y=o(Yr, Yl), Yr=Yr, Yl=Yl, Zc=A[..., 4])


def swing_at_walls(job):
    """phasor of the clock's swing of h_ref at the two ends per (row, slot), held window; form V: divided by m K of the rest state there.  Z(part A) - Y = this x nu^ s/(K + nu^ s) for a wave without noise"""
    g = job.geo; out = {}
    for e, k in (("right", g.NN), ("left", 1)):
        m, K, hs = job.wall_level(e); out[e] = job.R12[:, 0, k][:, None] * np.where(job.formV[:, None], 1 / (m * K), 1.0)
        out[e + "_share"] = NUH * SC / (K + NUH * SC); out[e + "_hs"] = hs
    return out


def clock_phasor(job):
    """phasor of E(t) sin(w0 t) per (read end, slot), read as the records are: 1 while the clock is held (read ends 38.864 and 42.864), smaller at 46.864 (the window closes from 42.864 to 46.864), 0 after it"""
    R = Reader(slot_reads(job.nslots, job.Tset), shape=(1,)); n = np.arange(0, job.nsteps, job.dec); R.add(n * job.dt, job.tables(0, job.nsteps)[0][::job.dec][:, None])
    return R.Z().reshape(len(TR5), job.nslots)


def expected_difference(job):
    """what the read of part A gives beyond Part VI's y in a wave without noise: the clock's swing of h_ref at the wall x nu^ s/(K + nu^ s); (row, read end, slot), for the arm's output"""
    w = swing_at_walls(job); c = clock_phasor(job)[None]; e = lambda k: (w[k] * w[k + "_share"])[:, None] * c
    return (e("right") - e("left")) / 2 if job.geo.mirror else e("right")


if __name__ == "__main__":
    for kind in ("quarter", "mirror"):
        for k in (1, 2):
            g = Geo(kind, N=k * Geo(kind).N); row = dict(noise=1.0, seed=1, gc=0.7258 if kind == "mirror" else 0.0, lc=220.0, R=150.0 if kind == "quarter" else 0.0)
            for n in (1, 2)[:k]:
                j = Job(g, [row], npp=400 * k, hold=8 * k, nint=n); lo, up, w = j.noise_weights()
                full = lambda a: (1 - w) * a[0, 1:-1][lo * n] + w * a[0, 1:-1][up * n]
                print("%-7s N %d nint %d: nodes without random stress: %s; sum over the nodes of (strength^2 x dx) for force, stress, current: %.6e %.6e %.6e" % (
                    kind, g.N, n, np.nonzero(full(j.aP) == 0)[0].tolist(), *[float((a[0, 1:-1][::n] ** 2).sum() * n * g.dx) for a in (j.aF, j.aP, j.aI)]))
    q = Job(Geo("quarter"), [dict(lv0={"S1": -0.2, "S2": 0.3}, lv1={"S1": 0.4}, bits=[0, 1] + [0] * 15)])
    print("divisor at the drain end, level +0.3 and 0: %s; nu^ s = %s; share nu^ s/(K + nu^ s) at level 0: %s, size %.4f" % (np.round(q.den["right"][0, :2], 5), np.round(NUH * SC, 6), np.round(swing_at_walls(q)["right_share"][0, 1], 5), abs(swing_at_walls(q)["right_share"][0, 1])))
