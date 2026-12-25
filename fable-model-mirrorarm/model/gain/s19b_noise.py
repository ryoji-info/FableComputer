# -*- coding: utf-8 -*-
"""Second sitting: s19_noise.py again with the plan's wall read (PLAN.md, part A) and without random stress within 15 nm of x = 0.
    V(t) = m K (h - h_ref) - (m/h) P at the wall of the read end,   Z = phasor of V at the carrier over one period / (m (K + nu^ s)),   nu^ = nu0/(1 + s tau_ee), s = i w0
(a) quarter cell at rest, R = 0, W = 1 um, level 0: rms per quadrature, known 0.008232 (within 3 % plus chance of the sample)
(b) the ideal pumped cell of cand.py in one slot with thermal noise of a cell 0.686 um wide.
usage: s19b_noise.py <m> <stack 222|555> <R> <p,p,..> [only_a]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cand import *


class Wall:
    """mixin: records density and stress at the wall x = L at the start of every step (rows with noise only)"""

    def prepare(self):
        self.hw, self.pw = [], []
        x = torch.tensor(self.g.xc) * LU
        self.aP = torch.where(x < 15.0, torch.zeros_like(self.aP), self.aP)

    def noise(self):
        self.hw.append((1.5 * self.h[-1] - 0.5 * self.h[-2]).clone())
        self.pw.append((1.5 * self.P[-1] - 0.5 * self.P[-2]).clone())
        super().noise()

    def read(self, ts):
        """V/(m (K + nu^ s)) as a time signal is not real; returns V/m and the complex divisor"""
        h, P = torch.stack(self.hw).numpy(), torch.stack(self.pw).numpy()
        sw = sum(np.array([self.amp(key, t) for t in ts])[:, None] * v[1][None] for key, v in self.end_swing) if self.end_swing else 0.0
        K = self.g.K[-1]
        s = 1j * self.w0
        return K[None] * (h - self.g.hsf[-1][None] - sw) - P / h, K + self.g.nu0 / (1 + s * TEE) * s


class RunW(Wall, Run):
    pass


class PairW(Wall, PairLR):
    pass


if __name__ == "__main__":
    m, st, R = int(sys.argv[1]), {"222": (2, 2, 2), "555": (5, 5, 5)}[sys.argv[2]], float(sys.argv[3])
    ln, t = PART5 if st == (2, 2, 2) else MAIN, time.time()
    B, n0, n1 = 64, 8, 20
    c = RunW("quarter", [dict(stack=(5, 5, 5), len=MAIN, form="P", src="both", R=0.0)] * B, m, theta=THETA1, seed=5)
    c.prepare()
    c.go(n0 + n1)
    ts = np.arange((n0 + n1) * c.npp) * c.dt
    V, div = c.read(ts)
    z = np.array([2j * (V[k * c.npp:(k + 1) * c.npp] * np.exp(-1j * c.w0 * ts[k * c.npp:(k + 1) * c.npp])[:, None]).mean(0) / div for k in range(n0, n0 + n1)])
    s = np.sqrt(np.mean(np.abs(z) ** 2) / 2)
    print("(a) at rest, 5/5/5, W 1 um, %d cells: rms per quadrature of the plan's wall read %.5f (known 0.008232), ratio %.3f; %d reads of %d rows | %.0f s" % (21 * m, s, s / 0.008232, z.size, B, time.time() - t), flush=True)
    if "only_a" in sys.argv:
        sys.exit()
    PH = [22.5 * i for i in range(8)]
    out = dict(stack=st, R=R, rest_rms=float(s), points=[])
    for p in [float(v) for v in sys.argv[4].split(",")]:
        Z, Zt, u, h, dead = slot([rows_of(st, ln, R, p, 0.01, ph) for ph in PH], m)
        k = int(np.argmax(np.abs(Z[0])))
        ph, axis = PH[k], Z[0, k] / abs(Z[0, k])
        print("(b) %s R %.0f p %.2f: best phase %.1f deg, |Z| %.3f at input 0.01, speed %.3f, without noise" % (st, R, p, ph, abs(Z[0, k]), u[k]), flush=True)
        pt = dict(p=p, phase=ph, clean=float(abs(Z[0, k])), rows=[])
        out["points"].append(pt)
        NB = 128
        for v in (0.0, 0.005, 0.01, 0.02, 0.03):
            rows = [rows_of(st, ln, R, p, v, ph) for _ in range(NB)]
            for w in rows:
                w["drL"], w["dr"] = w["dr"] + [("S2", 1, -v, ph, "win")], w["dr"] + [("S2", 1, v, ph, "win")]
            c = PairW(rows, m, envs={"win": lambda t: window(t, 1)}, theta=THETA1 / 0.686, seed=100 + int(1e4 * v))
            c.prepare()
            r = c.go(10)
            ts = np.arange(10 * c.npp) * c.dt
            V, div = c.read(ts)
            d = ~(np.isnan(r["dead"][:NB]) & np.isnan(r["dead"][NB:]))
            y = 0.5 * (V[:, :NB] - V[:, NB:])
            zz = phasor(ts, y, READS[0]) / div[:NB]
            a = (zz * np.conj(axis)).real[~d]
            um = np.maximum(r["umax"][:, :NB], r["umax"][:, NB:]).max(0)[~d]
            pt["rows"].append(dict(v=v, mean=float(a.mean()), std=float(a.std()), wrong=int((a < 0).sum()), n=int((~d).sum()), dead=int(d.sum()), speed=float(np.median(um)), size=float(np.abs(a).mean())))
            print("    input %.3f: output on the amplified axis mean %+.3f, spread %.3f, mean size %.3f, wrong sign %d of %d, failed rows %d, median of the largest speed %.3f | %.0f s" % (v, a.mean(), a.std(), np.abs(a).mean(), (a < 0).sum(), (~d).sum(), d.sum(), np.median(um), time.time() - t), flush=True)
            json.dump(out, open(os.path.join(HERE, "s19b_noise_%s_R%.0f_m%d.json" % (sys.argv[2], R, m)), "w"), indent=0)
