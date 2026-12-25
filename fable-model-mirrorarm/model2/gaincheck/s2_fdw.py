# -*- coding: utf-8 -*-
"""Whole cell with a load at each end, law G, finite differences with a momentum of its own at the two end faces (second sitting).  For runs with thermal noise.
Why: in s2_fd3.py the flow into the wire follows from an algebraic equation (whole head kept, no inertia); it has no solution when the speed at the end comes near 0.36.  Here the last half cell has its inertia:
    dp_end/dt = - (2/dx) (U + z q_end - B_last) - (2/dx)(m/h) P_last - p_end/tau        (outside: head U + z q_end, no stress)
which goes to the same condition when dx goes to zero.  The resistance's noise is a random voltage in that equation.
Noise as in the plan's 1.4 (force, stress; 15 nm; 353 K); width 0.686 um.
usage: s2_fdw.py test                                                       gain without noise against s2_fd3.py; equipartition at rest
       s2_fdw.py noise <cells> <v> <rows> <scale,..> [tau factor] [seed]    rows with input at the best phase and rows without input"""
import json
import os
import sys

from arm2 import theta
from fd2 import *
from tdg2 import DR_LOADED, LOADED, X_of, driven, phasor

HERE = os.path.dirname(os.path.abspath(__file__))


class FDW(FD):
    def __init__(self, rows, W=None, seed=0, **kw):
        super().__init__(rows, **kw)
        N, B = self.N, self.B
        self.y[1] = np.zeros((2 * N + 1, B))
        self.ma = np.concatenate([self.m[:1], self.mf, self.m[-1:]])
        self.noise = W is not None
        if self.noise:
            th = theta(W)
            L, sg = float(self.L[0]), 15.0 / LU
            nr = int(math.ceil((2 * L + 8 * sg) / (sg / 2)))
            hr = (2 * L + 8 * sg) / nr
            xr = -L - 4 * sg + (np.arange(nr) + 0.5) * hr
            ker = lambda x: np.exp(-0.5 * ((x[:, None] - xr[None]) / sg) ** 2) / (sg * math.sqrt(2 * math.pi)) * math.sqrt(hr)
            xa = np.concatenate([[-L], self.xf[:, 0], [L]])
            self.Mf, self.Mc, self.nr = ker(xa), ker(self.xc[:, 0]), nr
            self.rng = np.random.default_rng([12, seed])
            dt = self.dt
            self.aq = np.sqrt(2 * th * self.it * self.ma / dt)
            self.aP = np.sqrt(2 * th * self.nup * TEE / self.m / dt) / TEE
            self.aU = np.sqrt(2 * th * self.zl / dt)
            self.th = th

    def f(self, y, t):
        h, p, P, U = y
        dx = self.dx
        Hf = np.concatenate([h[:1], 0.5 * (h[1:] + h[:-1]), h[-1:]])
        u, Bk, Gk, r = lawG(Hf, p)
        q = Hf * u
        k = Bk - VF_ ** 2 * r
        B_ = VF_ ** 2 * (np.sqrt(h) - self.m) + self.Es * (h - self.hs) - self.V(t) + 0.5 * (k[1:] + k[:-1])
        nU = self.nU if self.noise else np.zeros_like(U)
        Be = np.concatenate([(U[0] - self.zl * q[0] + nU[0])[None], B_, (U[1] + self.zl * q[-1] + nU[1])[None]])
        Pe = np.concatenate([0 * P[:1], P, 0 * P[:1]])
        g = np.full((len(p), 1), 1.0)
        g[0], g[-1] = 2.0, 2.0
        dp = g / dx * (-(Be[1:] - Be[:-1]) + self.ma / Hf * (Pe[1:] - Pe[:-1])) - p * self.it
        dh = -(q[1:] - q[:-1]) / dx
        dP = self.nup * h * (u[1:] - u[:-1]) / dx - P / TEE
        if self.noise:
            dp = dp + self.nq / np.sqrt(Hf)
            dP = dP + self.nP * np.sqrt(h)
        return [dh, dp, dP, np.stack([-q[0], q[-1]]) / self.X]

    def step1(self):
        if self.noise:
            g = self.rng.standard_normal
            self.nq = self.aq * (self.Mf @ g((self.nr, self.B)))
            self.nP = self.aP * (self.Mc @ g((self.nr, self.B)))
            self.nU = self.aU * g((2, self.B))
        f, self.filt = self.filt, 0.0
        super().step1()
        self.filt = f
        if f:
            for j in (0, 1):
                y = self.y[j]
                s = np.zeros((y.shape[0] + 2, y.shape[1]))
                s[2:-2] = y[2:] - 2 * y[1:-1] + y[:-2]
                self.y[j] = y - f * (s[2:] - 2 * s[1:-1] + s[:-2])

    def speed(self):
        h, p = self.y[0], self.y[1]
        return np.abs(lawG(np.concatenate([h[:1], 0.5 * (h[1:] + h[:-1]), h[-1:]]), p)[0])


LD = dict(X=X_of(7.9, 94.3), R=57.2)
gS, gG, tS, tG = stack(LOADED["stack"])
FAC = (1 - tS) / stiff(1.0, gS)


def rows_of(s, v, phs, ft=1.0, R=57.2):
    p = driven(dict(LOADED, load=dict(LD, R=R), tau=TAU * ft), DR_LOADED, s, "win")
    return [dict(p, dr=list(p["dr"]) + [("SoR", 1, v, ph, "win"), ("SoL", 1, -v, ph, "win")]) for ph in phs]


def go(c, tend=38.864):
    um, ts, ys = np.zeros(c.B), [], []
    ue = np.zeros(c.B)
    while c.t <= tend + c.dt:
        if c.t > tend - T0 - 3 * c.dt:
            ts.append(c.t), ys.append(0.5 * (c.y[3][1] - c.y[3][0]))
        if c.n % 4 == 0:
            s = c.speed()
            um, ue = np.maximum(um, s.max(0)), np.maximum(ue, np.maximum(s[0], s[-1]))
        if c.n % 16 == 0:
            c.check()
        c.step1()
    c.uend = ue
    return phasor(np.array(ts), np.array(ys), tend) * FAC, um


def svd(z, v):
    M = np.array([[z[0].real, z[1].real], [z[0].imag, z[1].imag]]) / v
    return np.linalg.svd(M)


if __name__ == "__main__":
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
    if sys.argv[1] == "test":
        for N in (100, 200):
            tic = time.time()
            for s in (0.0, 0.9, 1.0):
                c = FDW(rows_of(s, 0.002, (0.0, 90.0)), N=N, filt=0.004)
                z, um = go(c)
                S = svd(z, 0.002)[1]
                print("   %d cells, x %.1f: gain %.3f / %.3f, largest speed %.3f, at the ends %.3f | %.0f s, %d steps" % (N, s, *S, um.max(), c.uend.max(), time.time() - tic, c.npp), flush=True)
        c = FDW(rows_of(0.0, 0.0, (0.0,)) * 24, W=0.686, N=40, filt=0.0, seed=1)
        a = []
        for i in range(16 * c.npp):
            c.step1()
            if i > 3 * c.npp and i % 8 == 0:
                a.append(c.y[3].copy())
        print("   noise at rest: <U^2> X / theta = %.3f (equipartition: 1; about 0.95 expected with the smoothed noise), lost rows %d" % ((np.array(a) ** 2).mean() * c.X[0] / c.th, int((~np.isnan(c.dead)).sum())))
    elif sys.argv[1] == "size":                                                      # output against the size of the input, best phase of the small input
        N = int(sys.argv[2])
        res = {}
        for s in (1.0, 0.8, 0.7):
            z, um = go(FDW(rows_of(s, 0.002, (0.0, 90.0)), N=N, filt=0.004))
            U, S, Vt = svd(z, 0.002)
            ph = math.degrees(math.atan2(Vt[0, 1], Vt[0, 0]))
            vs = (0.002, 0.01, 0.03, 0.06, 0.10, 0.15, 0.20)
            c = FDW([rows_of(s, v, (ph,))[0] for v in vs], N=N, filt=0.004)
            z, um = go(c)
            print("   x %.1f: " % s + "; ".join("input %g: %.4f, x%.2f (speed %.3f%s)" % (v, abs(a), abs(a) / v, q, "" if np.isnan(l) else ", LOST") for v, a, q, l in zip(vs, z, um, c.dead)), flush=True)
            res["%g" % s] = dict(input=vs, out=[float(abs(a)) for a in z], speed=[float(q) for q in um], lost=[bool(~np.isnan(l)) for l in c.dead])
        json.dump(res, open(os.path.join(HERE, "s2_fdw_size_N%d.json" % N), "w"), indent=1)
    else:
        N, v, B, scales = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), [float(a) for a in sys.argv[5].split(",")]
        ft = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
        seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
        res = []
        for s in scales:
            tic = time.time()
            z, um = go(FDW(rows_of(s, 0.002, (0.0, 90.0), ft), N=N, filt=0.004))
            U, S, Vt = svd(z, 0.002)
            ph = math.degrees(math.atan2(Vt[0, 1], Vt[0, 0]))
            d = U[0, 0] + 1j * U[1, 0]
            c = FDW(rows_of(s, v, (ph,), ft) * B + rows_of(s, 0.0, (ph,), ft) * B, W=0.686, N=N, filt=0.004, seed=seed)
            z, um2 = go(c)
            ok = np.isnan(c.dead)
            x = (z * np.conj(d)).real
            y = (z * np.conj(1j * d)).real
            a, b = x[:B][ok[:B]], x[B:][ok[B:]]
            print("pump x %.2f: gain %.3f / %.3f without noise (speed %.3f) | with noise, input %.3f: output %.4f +- %.4f (gain %.2f), wrong sign %d of %d, lowest %.4f | without input %+.4f +- %.4f, other quadrature +- %.4f | largest speed %.3f (median %.3f), lost rows %d of %d | %.0f s" % (
                s, S[0], S[1], um.max(), v, a.mean(), a.std(), a.mean() / v, (a <= 0).sum(), len(a), a.min(), b.mean(), b.std(), y[B:][ok[B:]].std(), um2.max(), np.median(um2), (~ok).sum(), len(ok), time.time() - tic), flush=True)
            res.append(dict(scale=s, N=N, v=v, rows=B, tau_factor=ft, gain=[float(S[0]), float(S[1])], phase=ph, out=float(a.mean()), out_std=float(a.std()), wrong=int((a <= 0).sum()), n=len(a), rest_std=float(b.std()), rest_std_other=float(y[B:][ok[B:]].std()), speed=float(um2.max()), speed_median=float(np.median(um2)), lost=int((~ok).sum())))
            json.dump(res, open(os.path.join(HERE, "s2_fdw_noise_N%d_v%g_t%g.json" % (N, v, ft)), "w"), indent=1)
