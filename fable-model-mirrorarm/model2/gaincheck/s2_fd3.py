# -*- coding: utf-8 -*-
"""fd2.py with a corrected filter (second sitting).  In fd2.py the mirror image of the momentum at the ends was shifted by one face (an error of 1e-3 in a closed cell), and at an end with a load the flow does not vanish, so a mirror image is wrong there in any case.
Here the filter is  y -> y - f D2'(D2 y)  with the second difference D2 taken at the inner points only: it keeps the sum of y, does nothing to a straight line, and can only take energy away, whatever the end is.
usage: s2_fd3.py <group> <N,N,..> <filter,filter,..> [cfl] [head]
groups: main (no pump, x 0.9, 1, 1.05)   tau   edge   len   size   lawM   noload   two   read   R150   as in c2_load.py"""
import json
import os
import sys

from fd2 import *
import fd2 as _fd2


class FD3(FD):
    """second correction: fd2.py kept only half of the dynamic head at an end with a load (the half that belongs to the inner face was missing), so entering fluid got half of its head for free.
    Here the potential of the last cell is complete:  U_wire + R q_out = static part + (k(inner face) + k(end))/2 - (m/h) P.   head: share of the dynamic head that is kept (1: all, as the claim says; 0.5 repeats fd2.py; 0: density kept)"""
    head = 1.0

    def f(self, y, t):
        if not self.loads:
            return super().f(y, t)
        h, v, P, U = y
        dx, B = self.dx, self.B
        Vt = self.V(t)
        hf = 0.5 * (h[1:] + h[:-1])
        M = self.law == "M"
        if M:
            u, q = v / hf, v
            phi = self.mK * (h - self.hs) - Vt
            kin = lambda h_, x, m_: 0.5 * m_ * (x / h_) ** 2
            dkin = lambda h_, x, m_: m_ * x / h_ ** 2
        else:
            u, Bk, Gk, r = lawG(hf, v)
            q = hf * u
            k = Bk - VF_ ** 2 * r
            phi = VF_ ** 2 * (np.sqrt(h) - self.m) + self.Es * (h - self.hs) - Vt
            kin = lambda h_, x, m_: VF_ ** 2 * np.sqrt(h_) * ((1 - (x / h_ / VF_) ** 2) ** -0.25 - 1)
            dkin = lambda h_, x, m_: 0.5 * np.sqrt(h_) * (x / h_) * ((1 - (x / h_ / VF_) ** 2) ** -0.25) ** 5 / h_
        qw = []
        for i, e in ((0, 0), (1, -1)):
            he, me = h[e], self.m[e]
            inner = kin(he, q[e] * he / hf[e], me)                                       # dynamic part at the inner face
            stat = phi[e] - me / he * P[e] - U[i] + self.head * 0.5 * inner
            x = -q[e] if i == 0 else q[e]
            for _ in range(5):
                x = x - (self.zl * x - stat - self.head * 0.5 * kin(he, x, me)) / (self.zl - self.head * 0.5 * dkin(he, x, me))
            qw.append(x[None])
        dU = np.stack([qw[0][0] / self.X, qw[1][0] / self.X])
        qq = np.concatenate([-qw[0], q, qw[1]])
        uu = np.concatenate([-qw[0] / h[:1], u, qw[1] / h[-1:]])
        if M:
            qc = 0.5 * (qq[1:] + qq[:-1])
            T = qc * qc / h - P
            dv = -(T[1:] - T[:-1]) / dx - hf / self.mf * (phi[1:] - phi[:-1]) / dx - v * self.itf
        else:
            kw = [kin(h[e][None], qq[e][None], None) for e in (0, -1)]
            kk = np.concatenate([kw[0], k, kw[1]])
            phi = phi + 0.5 * (kk[1:] + kk[:-1])
            dv = -(phi[1:] - phi[:-1]) / dx + self.mf / hf * (P[1:] - P[:-1]) / dx - v * self.itf
        dh = -(qq[1:] - qq[:-1]) / dx
        dP = self.nup * h * (uu[1:] - uu[:-1]) / dx - P / TEE
        return [dh, dv, dP, dU]

    def step1(self):
        f, self.filt = self.filt, 0.0
        super().step1()
        self.filt = f
        if f:
            for k in (0, 1):
                y = self.y[k]
                s = np.zeros((y.shape[0] + 2, y.shape[1]), y.dtype)
                s[2:-2] = y[2:] - 2 * y[1:-1] + y[:-2]
                self.y[k] = y - f * (s[2:] - 2 * s[1:-1] + s[:-2])


def slot3(cells, **kw):
    """fd2.fd_slot with FD3"""
    old, _fd2.FD = _fd2.FD, FD3
    try:
        return _fd2.fd_slot(cells, **kw)
    finally:
        _fd2.FD = old


def rates3(rows, **kw):
    old, _fd2.FD = _fd2.FD, FD3
    try:
        return _fd2.fd_rates(rows, **kw)
    finally:
        _fd2.FD = old


if __name__ == "__main__":
    from tdg2 import DR_LOADED, LOADED, X_of, driven
    HERE = os.path.dirname(os.path.abspath(__file__))
    grp, NN, FF = sys.argv[1], [int(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3].split(",")]
    cfl = float(sys.argv[4]) if len(sys.argv) > 4 else 0.9
    FD3.head = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    LD = dict(X=X_of(7.9, 94.3), R=57.2)
    base = dict(LOADED, load=LD)
    cell = lambda s=1.0, **kw: driven(dict(base, **kw), DR_LOADED, s, "win")
    if grp == "main":
        jobs = [("no pump", cell(0.0)), ("x 0.9", cell(0.9)), ("x 1.0", cell(1.0)), ("x 1.05", cell(1.05))]
    elif grp == "key":
        jobs = [("x 0.9", cell(0.9)), ("x 1.0", cell(1.0))]
    elif grp == "tau":
        jobs = []
        for n, t in (("0.40 ps", 1.6169), ("0.60 ps", TAU * 0.6 / 0.85), ("1.00 ps", TAU / 0.85)):
            jobs += [("no pump, " + n, cell(0.0, tau=t)), ("x 1.0, " + n, cell(1.0, tau=t))]
        jobs += [("no pump, 150 ohm um", cell(0.0, load=dict(LD, R=150.0))), ("x 1.0, 150 ohm um", cell(1.0, load=dict(LD, R=150.0)))]
    elif grp == "edge":
        jobs = [("%s, edge %g nm" % (n, k), cell(s, kw=k)) for k in (5.0, 20.0) for n, s in (("no pump", 0.0), ("x 1.0", 1.0))]
    elif grp == "len":
        l = LOADED["len"]
        jobs = []
        for n, f in (("gate +2 %", (1.02, 1, 1)), ("gate -2 %", (0.98, 1, 1)), ("gap +2 %", (1, 1.02, 1)), ("gap -2 %", (1, 0.98, 1)), ("outer +2 %", (1, 1, 1.02)), ("outer -2 %", (1, 1, 0.98)), ("all +2 %", (1.02,) * 3), ("all -2 %", (0.98,) * 3)):
            ln = tuple(a * b for a, b in zip(l, f))
            jobs.append((n, cell(1.0, len=ln, load=dict(X=X_of(7.9, ln[2]), R=57.2))))
    elif grp == "lawM":
        jobs = [("law M, no pump", cell(0.0, law="M")), ("law M, x 0.8", cell(0.8, law="M")), ("law M, x 1.0", cell(1.0, law="M"))]
    elif grp == "noload":
        jobs = [("without the load, no pump", driven(LOADED, DR_LOADED, 0.0, "win")), ("without the load, x 1.0", driven(LOADED, DR_LOADED, 1.0, "win"))]
    elif grp == "two":
        c2 = dict(stack=(80.0, 8.4, 76.2), len=(152.2, 177.9, 80.5), lev={"T": -0.145}, form="V", load=dict(X=X_of(8.4, 80.5), R=57.2))
        jobs = [("two voltages x %.2f" % s, driven(c2, (("Si", 2, 0.155, 0.0), ("So", 2, 0.399, 307.0)), s, "win")) for s in (0.0, 0.95, 1.0)]
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
    res = []
    for N in NN:
        for f in FF:
            tic = time.time()
            print("N %d per half, filter %g" % (N, f), flush=True)
            o = slot3(jobs, N=N, filt=f, cfl=cfl)
            res += o
            print("   %d steps per period, %.0f s" % (o[0]["npp"], time.time() - tic), flush=True)
            json.dump(res, open(os.path.join(HERE, "s2_fd3_%s_head%g.json" % (grp, FD3.head)), "w"), indent=1, default=float)
