# -*- coding: utf-8 -*-
"""Held middle (Part V's rule) in my fast finite-difference program (second sitting).  Right half; the even pumped state draws its current through the node, the odd wave passes it freely.
   node density   h0 = H0 - 2 (R/(169.75 m K)) q0          (one contact for both halves; for the odd wave the two currents cancel: its density at the node is zero)
   momentum on the face at x = 0:   dp0/dt = - 2 (B_0 - B_node)/dx + 2 (m/h0) (P_0 - P_node)/dx - p0/tau,   P_node = 0 (rule 'both': stress 0 while fluid enters; the whole normal force kept while it leaves)  or, 'density', P_node = P_0 while fluid leaves
Everything else as s2_half.py.  form 'P': voltage = a m K W (Part V), 'V': a K_S(1) W."""
from s2_half import *


class HalfMid(Half):
    def __init__(self, c, R, form="P", rule="both", N=63, **kw):
        kw.setdefault("ty", np.float64)
        super().__init__(c, N=N, **kw)
        c = self.c
        dT, dS, dB, l1, l2, l3, T = c.T[:7]
        ty = self.ty
        gS, gG = g_of(1 / (1 / dT + 1 / dS)), g_of(1 / (1 / dT + 1 / (dS + dB)))
        w = WID
        b0, b1 = l1 / LU, (l1 + l2) / LU
        x = (np.arange(N) + 0.5)[:, None] * self.dx
        m = np.sqrt(self.hs)
        if form == "P":
            K = stiff(self.hs, gS) + (stiff(self.hs, gG) - stiff(self.hs, gS)) * (step(x - b0, w) - step(x - b1, w))
            WSi, WSo = step(x + b0) - step(x - b0), step(x - b1) + step(-x - b1)
            sn = m * K * (c[:, 7] * np.cos(np.radians(c[:, 8])) * WSi + c[:, 9] * np.cos(np.radians(c[:, 10])) * WSo)
            cs = m * K * (c[:, 7] * np.sin(np.radians(c[:, 8])) * WSi + c[:, 9] * np.sin(np.radians(c[:, 10])) * WSo)
            self.Vs, self.Vc = sn.astype(ty), cs.astype(ty)
        self.R = np.broadcast_to(np.asarray(R, float), (self.B,)).copy()
        hs0 = self.hs[0]
        self.m0, K0 = np.sqrt(hs0), stiff(hs0, gS)
        self.mK0 = self.m0 * K0
        k = c[:, 7] * (self.mK0 if form == "P" else stiff(1.0, gS))                      # potential at the node: only the inner gate reaches it
        self.V0s, self.V0c = k * np.cos(np.radians(c[:, 8])), k * np.sin(np.radians(c[:, 8]))
        self.E0 = self.mK0 - VF_ ** 2 / (2 * self.m0)
        self.z2 = 2 * self.R / ZU / self.mK0
        self.rule = rule
        self.y[1] = np.zeros((N, self.B), ty)                                              # faces 0 ... N-1
        self.h0 = hs0.copy()

    @staticmethod
    def fun(H, p):
        X2 = p * p / (VF_ ** 2 * H)
        s = np.sqrt(X2 * X2 + 4)
        G2 = 0.5 * (X2 + s)
        G = np.sqrt(G2)
        r = np.sqrt(H)
        u = p / (r * G)
        return u, G, G2, s, r

    def rates(self, y, o, t):
        h, p, P = y
        a, b, c = o
        idx, v2 = self.idx, VF_ ** 2
        env = 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))
        th = self.harm * W0 * t
        sn, cn = env * math.sin(th), env * math.cos(th)
        V0 = sn * self.V0s + cn * self.V0c
        H0 = self.hs[0] + V0 / self.mK0
        h0 = self.h0
        for _ in range(4):
            u0, G0, G20, s0, r0 = self.fun(h0, p[0])
            h0 = np.maximum(h0 - (h0 - H0 + self.z2 * h0 * u0) / (1 + self.z2 * u0 * G20 / s0), 0.02)
        self.h0 = h0
        u0, G0, G20, s0, r0 = self.fun(h0, p[0])
        H = np.concatenate([h0[None], 0.5 * (h[1:] + h[:-1])])
        u, G, G2, s, rH = self.fun(H, p)
        k = v2 * rH * (G - 1)
        rh = np.sqrt(h)
        Bc = v2 * rh + self.E * h + self.c0 - sn * self.Vs - cn * self.Vc + 0.5 * k
        Bc[:-1] += 0.5 * k[1:]
        Bn = v2 * r0 * G0 + self.E0 * h0 - self.m0 * v2 - self.E0 * self.hs[0] - V0
        q = H * u * idx
        P0 = np.where((u0 < 0) & (self.rule == "density"), P[0], 0.0)
        dp = np.empty_like(p)
        dp[1:] = (Bc[:-1] - Bc[1:]) * idx + self.mdx / H[1:] * (P[1:] - P[:-1])
        dp[0] = 2 * (Bn - Bc[0]) * idx + 2 * self.mdx / h0 * (P[0] - P0)
        dp -= p * self.it
        dh = q.copy()
        dh[:-1] -= q[1:]
        du = -u
        du[:-1] += u[1:]
        dP = self.nx * h * du - P / TEE
        Ho = np.concatenate([np.zeros((1, self.B)), 0.5 * (a[1:] + a[:-1])])
        iGs = 1 / (G2 * s)
        uo = 2 / (rH * G) * iGs * b - u / H * iGs * Ho
        qH = u * G2 / s
        qo = (H * uo + u * Ho) * idx
        ko = qH * b + 0.5 * v2 / rH * (2 / (G * s) - 1) * Ho
        Bo = (0.5 * v2 / rh + self.E) * a + 0.5 * ko
        Bo[:-1] += 0.5 * ko[1:]
        db = np.empty_like(b)
        mH = self.mdx / H[1:]
        db[1:] = (Bo[:-1] - Bo[1:]) * idx + mH * (c[1:] - c[:-1]) - mH / H[1:] * Ho[1:] * (P[1:] - P[:-1])
        db[0] = 2 * (ko[0] - Bo[0]) * idx + 2 * self.mdx / h0 * (c[0] - np.where((u0 < 0) & (self.rule == "density"), c[0], 0.0))
        db -= b * self.it
        da = qo.copy()
        da[:-1] -= qo[1:]
        duo = -uo
        duo[:-1] += uo[1:]
        dc = self.nx * (a * du + h * duo) - c / TEE
        self.u = u
        return [dh, dp, dP], [da, db, dc]

    def smooth(self):
        f, (h, p, P), (a, b, c) = self.filt, self.y, self.o
        z = np.zeros((1, self.B), self.ty)
        L = lambda g: np.stack([3 * g[0] - 2 * g[1], 2 * g[0] - g[1]])                      # straight line beyond the node
        h -= f * self.d4(np.concatenate([L(h), h, h[:-3:-1]]))
        q = np.concatenate([p, z])
        p -= f * self.d4(np.concatenate([L(q), q, -q[-2:-4:-1]]))[:-1]
        a -= f * self.d4(np.concatenate([-a[1::-1], a, a[:-3:-1]]))
        q = np.concatenate([b, z])
        b -= f * self.d4(np.concatenate([q[2:0:-1], q, -q[-2:-4:-1]]))[:-1]


def pv(p, stack=(2, 2, 2), ln=PART5):
    return list(stack) + list(ln) + [0.0, p, 0.0, p, 180.0, 0.0, 0.0]


if __name__ == "__main__":
    # usage: s2_mid.py <R,R,..> <p,p,..> <N,N,..> [filt] [rule] [nset] [stack] [form]
    RR, PP, NN = [[float(v) for v in a.split(",")] for a in sys.argv[1:4]]
    filt = float(sys.argv[4]) if len(sys.argv) > 4 else 0.004
    rule = sys.argv[5] if len(sys.argv) > 5 else "both"
    nset = int(sys.argv[6]) if len(sys.argv) > 6 else 24
    stack_ = tuple(float(v) for v in sys.argv[7].split(",")) if len(sys.argv) > 7 else (2, 2, 2)
    form = sys.argv[8] if len(sys.argv) > 8 else "P"
    import json
    import os
    print(time.strftime("%Y-%m-%d %H:%M:%S"), " ".join(sys.argv[1:]), flush=True)
    res = []
    for N in NN:
        for R in RR:
            tic = time.time()
            A = HalfMid([pv(p, stack_) for p in PP], R, form=form, rule=rule, N=int(N), filt=filt, ramp=6.0)
            r = A.run(nset, 8)
            i = [k for k in range(len(PP) - 1) if r["rate"][k] < 0 <= r["rate"][k + 1]]
            on = PP[i[0]] - r["rate"][i[0]] * (PP[i[0] + 1] - PP[i[0]]) / (r["rate"][i[0] + 1] - r["rate"][i[0]]) if i else None
            print("R %5.1f, %3d cells, filter %g, rule %s: %s | onset %s | %.0f s, %d steps" % (R, N, filt, rule, "  ".join("p%.3f %+.4f (u %.3f, h %.2f%s%s)" % (p, a, u, h, "" if abs(t) < 1 else ", turn %.0f" % t, " LOST" if d else "") for p, a, u, h, t, d in zip(PP, r["rate"], r["speed"], r["hmin"], r["turn"], r["dead"])), on, time.time() - tic, A.npp), flush=True)
            res.append(dict(R=R, N=N, filt=filt, rule=rule, p=PP, stack=stack_, form=form, npp=A.npp, onset=on, **{k: [None if v != v else float(v) for v in np.asarray(r[k], float)] for k in r}))
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s2_mid_%s.json" % time.strftime("%H%M%S")), "w"), indent=1)