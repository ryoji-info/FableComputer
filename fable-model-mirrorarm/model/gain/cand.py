# -*- coding: utf-8 -*-
"""Second sitting: the ideal candidate in one slot.  Mirrored pumped cell whose middle is held by an ideal density-keeping contact through R ohm um (shared by both halves), 2-THz pump on Si (+p) and both outer S gates (-p), form P or V,
and a weak odd 1-THz input on the outer S gates (SoR +v, SoL -v, same form), pump and input inside the plan's window (on for 11.59 periods of a slot of 14.49), from rest.
Two quarter cells of cell.py that meet at a node (as in mid.py), each half with its own voltages.
Output: Z = odd part of the two ends (density minus what the gates ask for), phasor over one period that ends at the plan's read ends 38.864 and 42.864.
  gain = |Z| / v;  passive gain = the same without pump;  opposite inputs: |Z(+v) + Z(-v)| / |Z(+v) - Z(-v)|
usage: cand.py <m> [head]   (head: the middle keeps the head in place of the density)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mid import *

torch.set_num_threads(2)


class PairLR(Pair):
    """rows: dr (right half) and drL (left half), electrodes S1, S2, T of the quarter cell; head as in s12_headcheck.py"""

    def __init__(self, rows, m=3, dt_factor=1.0, envs=None, f0=F0, theta=None, seed=0, common=None):
        self.nb = len(rows)
        Rm = np.array([r.get("Rm", 0.0) for r in rows], float) / ZU
        two = [dict(r, R=0.0) for r in rows] + [dict(r, R=0.0, dr=r.get("drL", r["dr"]), seed=-r.get("seed", 0.0)) for r in rows]
        g = Grid("quarter", two, m)
        dxm = float(g.dx.min())
        npp = int(math.ceil((1 / f0) / min(dt_factor * dxm / CSM, 1.8 * dxm / (4 * max(Rm.max(), 1e-9) * 1.35))))
        Run.__init__(self, "quarter", two, m, f0=f0, dt_factor=dt_factor, envs=envs, npp=npp, theta=theta, seed=seed, common=common)
        self.zm = torch.tensor(np.r_[Rm, Rm]) / self.mK0
        self.swap = torch.tensor(np.r_[np.arange(self.nb, 2 * self.nb), np.arange(self.nb)])
        hd = np.array([r.get("head", (0.0, 0.0)) for r in two], float)
        self.ci, self.co = torch.tensor(hd[:, 0]), torch.tensor(hd[:, 1])
        self.anyhead = bool(hd.any())

    def source(self, h, q, P, t):
        h0, P0, H0 = Pair.source(self, h, q, P, t)
        if self.anyhead:
            chi, a = torch.where(q[0] > 0, self.ci, self.co), h0
            for _ in range(3):
                h0 = a - 0.5 * chi * (q[0] / h0) ** 2 / self.K0
        return h0, P0, H0


def phasor(ts, y, tend):
    T0, w0 = 1 / F0, 2 * math.pi * F0
    k = (ts >= tend - T0) & (ts < tend)
    return 2j * (y[k] * np.exp(-1j * w0 * ts[k])[:, None]).mean(0)


READS = (38.864, 42.864)


def rows_of(st, ln, R, p, v, ph, form="P", env="win", **kw):
    pm = [("S1", 2, p, 0.0, env), ("S2", 2, -p, 0.0, env)] if form == "P" else []
    return dict(stack=st, len=ln, form=form, src="both", Rm=R, dr=pm, v=v, ph=ph, p=p, **kw)


def slot(rows, m, dt_factor=1.0, nper=12):
    """the input has the form of the row (P or V).  On an S gate the two forms give the same potential over the stretch and differ only at its 10-nm edge, where K steps"""
    for r in rows:
        r["drL"] = r["dr"] + [("S2", 1, -r["v"], r["ph"], "win")]
        r["dr"] = r["dr"] + [("S2", 1, r["v"], r["ph"], "win")]
    c = PairLR(rows, m, dt_factor=dt_factor, envs={"win": lambda t: window(t, 1), "cw": cw(4.0)})
    r = c.go(nper, keep=True)
    B = len(rows)
    y = 0.5 * (r["raw"]["R"][:, :B] - r["raw"]["R"][:, B:])
    e = 0.5 * (r["raw"]["R"][:, :B] + r["raw"]["R"][:, B:])
    u, h = np.maximum(r["umax"][:, :B], r["umax"][:, B:]), np.minimum(r["hmin"][:, :B], r["hmin"][:, B:])
    dead = ~(np.isnan(r["dead"][:B]) & np.isnan(r["dead"][B:]))
    env = np.array([[abs(phasor(r["ts"], y, (k + 1) / F0)[i]) for k in range(nper)] for i in range(0)])
    Zt = np.array([phasor(r["ts"], y, (k + 1) / F0) for k in range(nper)])                 # odd wave at the end of every period
    return np.array([phasor(r["ts"], y, t) for t in READS]), Zt, u.max(0), h.min(0), dead


if __name__ == "__main__":
    m = int(sys.argv[1])
    head = (1.0, 0.0) if "head" in sys.argv[2:] else (0.0, 0.0)
    PH = [22.5 * i for i in range(8)]
    res = []
    for st, ln, PP in (((2, 2, 2), PART5, [0.0, 0.14, 0.16, 0.19, 0.22, 0.26]), ((5, 5, 5), MAIN, [0.0, 0.11, 0.13, 0.15, 0.18, 0.21])):
        for R in (0.0, 20.0):
            rows = [rows_of(st, ln, R, p, v, ph, head=head) for p in PP for v in (0.01, -0.01, 0.03, -0.03) for ph in PH]
            Z, Zt, u, h, dead = slot(rows, m)
            Z = Z.reshape(2, len(PP), 4, 8)
            u, h, dead = u.reshape(len(PP), 4, 8), h.reshape(len(PP), 4, 8), dead.reshape(len(PP), 4, 8)
            for i, p in enumerate(PP):
                g1, g3 = np.abs(Z[0, i, 0]) / 0.01, np.abs(Z[0, i, 2]) / 0.03
                p1 = np.abs(Z[0, 0, 0]).mean() / 0.01
                as1 = (np.abs(Z[0, i, 0] + Z[0, i, 1]) / np.abs(Z[0, i, 0] - Z[0, i, 1])).max()
                as3 = (np.abs(Z[0, i, 2] + Z[0, i, 3]) / np.abs(Z[0, i, 2] - Z[0, i, 3])).max()
                res.append(dict(stack=st, R=R, p=p, head=head, gain_001=[float(x) for x in g1], gain_003=[float(x) for x in g3], late_001=[float(x) for x in np.abs(Z[1, i, 0]) / 0.01], asym_001=float(as1), asym_003=float(as3), u=float(u[i].max()), hmin=float(h[i].min()), dead=int(dead[i].sum()),
                                Z_003=[[float(z.real), float(z.imag)] for z in Z[0, i, 2]]))
                print("%s R %2.0f p %.2f: |Z|/v at v 0.01: best %.2f worst %.2f (without pump %.2f), later read end %.2f; at v 0.03: best %.2f worst %.2f, largest |Z| %.3f; sum/difference of opposite inputs %.4f, %.4f; speed %.3f hmin %.2f%s" % (
                    st, R, p, g1.max(), g1.min(), p1, np.abs(Z[1, i, 0]).max() / 0.01, g3.max(), g3.min(), np.abs(Z[0, i, 2]).max(), as1, as3, u[i].max(), h[i].min(), " DEAD %d" % dead[i].sum() if dead[i].any() else ""), flush=True)
    json.dump(res, open(os.path.join(HERE, "cand_%sm%d.json" % ("head_" if head[0] else "", m)), "w"), indent=0)
