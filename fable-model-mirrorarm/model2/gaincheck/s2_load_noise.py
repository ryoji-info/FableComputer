# -*- coding: utf-8 -*-
"""Claim 2 with thermal noise (second sitting): lane D's loaded cell under law G in my finite differences, one slot from rest, with
  the noise of the plan's 1.4 in the sheet (force of the friction, stress of the viscosity; smoothed with 15 nm; 353 K; width 0.686 um) and the noise of the two resistances between sheet and load (57.2 ohm um; 2 theta z).
Rows: B rows with the input v at its best phase, B rows without input.  Output: odd part of the wires' potential in units of the shift that the next gate asks for, projected on the direction of the noise-free output.
usage: s2_load_noise.py <cells per half> <filter> <v> <rows> <scale of the pump,...> [tau factor] [R] [seed]"""
import json
import os
import sys

from arm2 import theta
from s2_fd3 import *
from tdg2 import DR_LOADED, LOADED, X_of, driven, phasor, response

HERE = os.path.dirname(os.path.abspath(__file__))


class FDNoise(FD3):
    """corrected finite differences (s2_fd3.py) with thermal noise; all rows have the same geometry"""

    def __init__(self, rows, W=0.686, seed=0, **kw):
        super().__init__(rows, **kw)
        th = theta(W)
        L, sg = float(self.L[0]), 15.0 / LU
        nr = int(math.ceil((2 * L + 8 * sg) / (sg / 2)))
        hr = (2 * L + 8 * sg) / nr
        xr = -L - 4 * sg + (np.arange(nr) + 0.5) * hr
        ker = lambda x: np.exp(-0.5 * ((x[:, None] - xr[None]) / sg) ** 2) / (sg * math.sqrt(2 * math.pi)) * math.sqrt(hr)
        self.Mf, self.Mc, self.nr = ker(self.xf[:, 0]), ker(self.xc[:, 0]), nr
        self.rng = np.random.default_rng([11, seed])
        dt = self.dt
        self.aq = np.sqrt(2 * th * self.itf * self.mf / dt)                            # times 1/sqrt(h) in law G
        self.aP = np.sqrt(2 * th * self.nup * TEE / self.m / dt) / TEE                 # times sqrt(h)
        self.aU = np.sqrt(2 * th * self.zl / dt)
        self.nU = None
        g = np.exp(-0.5 * ((self.xc + self.L) / sg) ** 2)                               # the random current of a resistance is spread over the last 15 nm (plan 1.4: no random field on a shorter length)
        self.wl = g / (g.sum(0) * self.dx)
        self.wr = self.wl[::-1]

    def f(self, y, t):
        o = super().f(y, t)
        h = y[0]
        if self.nU is not None:                                                       # noise of the resistances: a random current -nU/z out of the sheet into the wire (charge only; as a voltage in front of the end face it would drive single steps over the Fermi velocity)
            q = -self.nU / self.zl
            o[0] = o[0] - self.wl * q[0] - self.wr * q[1]
            o[3] = o[3] + q / self.X
        hf = 0.5 * (h[1:] + h[:-1])
        o[1] = o[1] + self.nq / np.sqrt(hf)
        o[2] = o[2] + self.nP * np.sqrt(h)
        return o

    def step1(self):
        g = self.rng.standard_normal
        self.nq = self.aq * (self.Mf @ g((self.nr, self.B)))
        self.nP = self.aP * (self.Mc @ g((self.nr, self.B)))
        self.nU = self.aU * g((2, self.B))
        super().step1()


if __name__ == "__main__":
    N, filt, v, B = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    scales = [float(a) for a in sys.argv[5].split(",")]
    ft = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
    R = float(sys.argv[7]) if len(sys.argv) > 7 else 57.2
    seed = int(sys.argv[8]) if len(sys.argv) > 8 else 1
    tend = 38.864
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
    LD = dict(X=X_of(7.9, 94.3), R=R)
    base = dict(LOADED, load=LD, tau=TAU * ft)
    gS, gG, tS, tG = stack(LOADED["stack"])
    fac = (1 - tS) / stiff(1.0, gS)
    res = []

    def go(c):
        um, ts, ys = np.zeros(c.B), [], []
        while c.t <= tend + c.dt:
            if c.t > tend - T0 - 3 * c.dt:
                ts.append(c.t), ys.append(0.5 * (c.y[3][1] - c.y[3][0]))
            if c.n % 4 == 0:
                um = np.maximum(um, c.speed().max(0))
            if c.n % 16 == 0:
                c.check()
            c.step1()
        return phasor(np.array(ts), np.array(ys), tend) * fac, um

    for s in scales:
        tic = time.time()
        pump = driven(base, DR_LOADED, s, "win")
        inp = lambda ph, a: dict(pump, dr=list(pump["dr"]) + [("SoR", 1, a, ph, "win"), ("SoL", 1, -a, ph, "win")])
        z, um = go(FD3([inp(0.0, 0.002), inp(90.0, 0.002)], N=N, filt=filt))
        M = np.array([[z[0].real, z[1].real], [z[0].imag, z[1].imag]]) / 0.002
        U, S, Vt = np.linalg.svd(M)
        ph = math.degrees(math.atan2(Vt[0, 1], Vt[0, 0]))                              # input v sin(w t + ph) = v (cos ph sin + sin ph cos)
        d = U[0, 0] + 1j * U[1, 0]
        c = FDNoise([inp(ph, v)] * B + [inp(ph, 0.0)] * B, seed=seed, N=N, filt=filt)
        z, um2 = go(c)
        ok = np.isnan(c.dead)
        x = (z * np.conj(d)).real
        a, b = x[:B][ok[:B]], x[B:][ok[B:]]
        q = (z * np.conj(1j * d)).real[B:][ok[B:]]
        print("pump x %.2f: gain %.3f / %.3f without noise (speed %.3f), best phase %.1f deg | with noise, input %.3f: output %.4f +- %.4f (gain %.2f), wrong sign %d of %d, lowest %.4f | without input %+.4f +- %.4f, other quadrature +- %.4f | largest speed %.3f (median %.3f), lost %d | %.0f s, %d steps" % (
            s, S[0], S[1], um.max(), ph, v, a.mean(), a.std(), a.mean() / v, (a <= 0).sum(), len(a), a.min(), b.mean(), b.std(), q.std(), um2.max(), np.median(um2), (~ok).sum(), time.time() - tic, c.npp), flush=True)
        res.append(dict(scale=s, N=N, filt=filt, v=v, rows=B, tau_factor=ft, R=R, gain=[float(S[0]), float(S[1])], phase=ph, out=float(a.mean()), out_std=float(a.std()), wrong=int((a <= 0).sum()), n=len(a), rest_std=float(b.std()), rest_std_other=float(q.std()), speed=float(um2.max()), speed_median=float(np.median(um2)), lost=int((~ok).sum()), seconds=time.time() - tic))
        json.dump(res, open(os.path.join(HERE, "s2_load_noise_N%d_v%g_t%g_R%g.json" % (N, v, ft, R)), "w"), indent=1)
