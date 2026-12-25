# -*- coding: utf-8 -*-
"""Second sitting.  A compact program for closed mirrored pumped cells under law G (right half; even state nonlinear, small odd wave exactly linearised), alone or wired directly to each other in an endless row, made for searches with gradients:
  - the numbers of grid cells in the three stretches are given from outside, so that a small change of a length never moves the grid by a jump;
  - the odd wave is carried in one copy (closed cell) or in two copies a + i b (row of wired cells, step theta from cell to cell) on one even state;
  - growth from the leading Floquet multiplier (gwired2.leading), so waves out of step with the pump give a clean rate too.
Equations, edges, smoothing and joint to the wire: as ghalf.py (law G) and gwired2.py; the test compares the fields with both.
usage: gfast.py test"""
from gtools import *
from gwired2 import Row2, krylov, leading, pick, rows_of

np.seterr(all="ignore")
LEV = ("Si", "So", "T")


def counts_of(length, n, least=3):
    """grid cells in the three stretches, shared out by length (as ghalf.py)"""
    Ls = np.asarray(length, float)
    N3 = np.maximum(least, np.rint(n * Ls / Ls.sum()).astype(int))
    while N3.sum() < n:
        N3[np.argmax(Ls / N3)] += 1
    while N3.sum() > n:
        N3[np.argmin(np.where(N3 > least, Ls / N3, 9e9))] -= 1
    return [int(v) for v in N3]


class Fast:
    def __init__(self, cells, counts, sm=0.05, dtf=1.0, prec="f8", ramp=4.0, wired=False, npp=None, kw=10.0, second_shape=True):
        """cells: dicts stack, len, lev, pump [(electrode, 2, size, phase)], tau, and for a row zeta, theta, Rc;  counts: one triple per cell, all with the same sum"""
        B = self.B = len(cells)
        self.wired, self.ramp, self.prec = wired, ramp, np.dtype(prec)
        N3 = np.asarray(counts, int).T
        Ls = np.array([c["len"] for c in cells], float).T / LU
        n = self.n = int(N3[:, 0].sum())
        j = np.arange(n)[:, None]
        dx = np.where(j < N3[0], Ls[0] / N3[0], np.where(j < N3[0] + N3[1], Ls[1] / N3[1], Ls[2] / N3[2]))
        xf = np.concatenate([np.zeros((1, B)), np.cumsum(dx, 0)])
        xc = 0.5 * (xf[1:] + xf[:-1])
        b0, b1, L = Ls[0], Ls[0] + Ls[1], Ls.sum(0)
        gS, gG, tS, tG = np.array([G.stack_g(c["stack"]) for c in cells]).T
        cover = {"Si": lambda x: N.stp(x + b0) - N.stp(x - b0), "So": lambda x: N.stp(x - b1) + N.stp(-x - b1), "T": lambda x: np.ones_like(x)}
        lev = {e: np.array([c.get("lev", {}).get(e, 0.0) for c in cells], float) for e in LEV}
        hc, hf = 1 + sum(lev[e] * cover[e](xc) for e in LEV), 1 + sum(lev[e] * cover[e](xf) for e in LEV)
        w = kw / LU / (2 * math.atanh(0.8))
        fg = N.stp(xc - b0, w) - N.stp(xc - b1, w)
        K = G.K_of(hc, gS) + (G.K_of(hc, gG) - G.K_of(hc, gS)) * fg
        mc, KS = np.sqrt(hc), G.K_of(np.ones(B), gS)
        mK = mc * K
        v2 = VF_ ** 2
        Es = mK - v2 / (2 * mc)
        self.w0 = 2 * math.pi * F0
        S, C, amp = np.zeros((n, B)), np.zeros((n, B)), np.zeros(B)
        rt = 1 + (tG / tS - 1) * fg
        for b, c in enumerate(cells):
            for e, k, a, ph in c.get("pump", []):
                assert k == 2
                pot = cover[e](xc)[:, b] * (rt[:, b] if e == "T" else 1.0) * KS[b] * a
                S[:, b] += pot * math.cos(math.radians(ph))
                C[:, b] += pot * math.sin(math.radians(ph))
                amp[b] += abs(a)
        cm = np.sqrt(K * (hc + np.minimum(0.6, 1.5 * amp)) + G.NU0 / G.TEE) + np.minimum(0.35, amp)
        T0 = 1 / F0
        self.npp = npp or int(math.ceil(T0 / min(dtf * float(dx.min()) / G.CSM, dtf * 1.3 * float((dx / cm).min()))))
        self.dt = T0 / self.npp
        tau = np.array([c.get("tau", TAU) for c in cells], float)
        cast = lambda a: np.asarray(a, dtype=self.prec)
        self.S, self.C, self.Es, self.c0, self.idx, self.idxf = cast(S), cast(C), cast(Es), cast(mc * v2 + Es * hc), cast(1 / dx), cast(1 / (0.5 * (dx[1:] + dx[:-1])))
        self.wl, self.wr, self.mfi, self.mf0, self.it = cast(dx[1:] / (dx[1:] + dx[:-1])), cast(dx[:-1] / (dx[1:] + dx[:-1])), cast(np.sqrt(hf[1:-1])), cast(np.sqrt(hf[0])), cast(1 / tau)
        self.nu, self.iT, self.v2 = cast(np.full(B, G.NU0 / G.TEE)), self.prec.type(1 / G.TEE), self.prec.type(v2)
        self.smh, self.smq, self.dxl = cast(sm * G.CSM / 16 / KS / dx), cast(sm * G.CSM / 16 / dx.mean(0)), cast(dx[-1])
        self.w1, self.w2 = np.sqrt(mK * dx), np.sqrt(dx)
        self.h_rest, self.L = hc, L
        if wired:
            zeta, lcon = np.array([c.get("zeta", 1.0) for c in cells]), np.array([c.get("lcon", 13.0) for c in cells]) / LU
            W = N.stp(xc - (L - zeta * (L - b1))) - N.stp(xc - (L - lcon))
            W[-1] = 0.0
            self.covered = (W * dx).sum(0) * LU
            X = np.array([tS[b] * X_of(c["stack"][1], self.covered[b]) for b, c in enumerate(cells)])
            th = np.radians([c.get("theta", 90.0) for c in cells])
            self.X, self.cW, self.bW, self.cs, self.sn = cast(np.maximum(X, 0)), cast((1 - tS) * W), cast((1 - tS) * W * dx), cast(np.cos(th)), cast(np.sin(th))
            self.rc = cast(np.array([c.get("Rc", 57.2) for c in cells]) / ZU)
        m = 2 if wired else 1
        s1, c1 = np.sin(np.pi * xc / (2 * L)) / mK, 0.3 * np.cos(np.pi * xf / (2 * L))
        h1 = [s1, 0.6 * np.sin(1.5 * np.pi * xc / L) / mK][:m]
        p1 = [c1, -0.5 * np.cos(1.5 * np.pi * xf / L)][:m]
        self.y = [cast(hc), cast(np.zeros((n + 1, B))), cast(np.zeros((n, B))), cast(np.stack(h1)), cast(np.stack(p1)), cast(np.zeros((m, n, B)))]
        self.y[4][:, -1] = 0
        self.t, self.dead = 0.0, np.zeros(B, bool)

    def env(self, t):
        return 1.0 if t >= self.ramp else 0.5 * (1 - math.cos(math.pi * t / self.ramp))

    def turn(self, v, sg):
        return np.stack([v[0] * self.cs - sg * v[1] * self.sn, v[1] * self.cs + sg * v[0] * self.sn])

    @staticmethod
    def d4(w, par, wall):
        """fourth differences along the second last axis with mirror values:  par at the middle, wall (+1 cells, -1 faces) at the end"""
        if wall > 0:
            e = np.concatenate([par * w[..., 1:2, :], par * w[..., 0:1, :], w, w[..., -1:, :], w[..., -2:-1, :]], -2)
        else:
            e = np.concatenate([par * w[..., 2:3, :], par * w[..., 1:2, :], w, -w[..., -2:-1, :], -w[..., -3:-2, :]], -2)
        g = e[..., 2:, :] - 2 * e[..., 1:-1, :] + e[..., :-2, :]
        return g[..., 2:, :] - 2 * g[..., 1:-1, :] + g[..., :-2, :]

    def f(self, y, t):
        h, p, P, h1, p1, P1 = y
        v2, wl, wr, idx, idxf, it = self.v2, self.wl, self.wr, self.idx, self.idxf, self.it
        ty = self.prec.type
        E, s_, c_ = self.env(t), math.sin(2 * self.w0 * t), math.cos(2 * self.w0 * t)
        sh = np.sqrt(h)
        ph = v2 * sh + self.Es * h - self.c0 - ty(E * s_) * self.S - ty(E * c_) * self.C
        ph1 = (ty(0.5) * v2 / sh + self.Es) * h1
        if self.wired:
            ph = ph + self.cW * ph[-1]
            ph1 = ph1 + self.cW * self.turn(ph1[:, -1], -1.0)[:, None]
        H, H1 = h[:-1] * wl + h[1:] * wr, h1[:, :-1] * wl + h1[:, 1:] * wr
        pi, p1i = p[1:-1], p1[:, 1:-1]
        iH = 1 / H
        isH = np.sqrt(iH)
        Y = pi * pi * iH / v2
        g2 = ty(0.5) * (Y + np.sqrt(Y * Y + 4))
        Gf, r = np.sqrt(g2), 1 / (g2 * g2)
        c = r / (1 + r)
        u, u1, q, q1 = np.zeros_like(p), np.zeros_like(p1), np.zeros_like(p), np.zeros_like(p1)
        ui = pi * isH / Gf
        u1i = 2 * c * isH / Gf * p1i - c * ui * iH * H1
        u[1:-1], u1[:, 1:-1], q[1:-1], q1[:, 1:-1] = ui, u1i, H * ui, H * u1i + H1 * ui
        shn = sh[0]
        u1[:, 0], q1[:, 0] = p1[:, 0] / shn, p1[:, 0] * shn
        pc, p1c = ty(0.5) * (p[1:] + p[:-1]), ty(0.5) * (p1[:, 1:] + p1[:, :-1])
        PP, PP1 = P, P1
        if self.wired:
            pc[-1], p1c[:, -1] = 0, 0
            PP, PP1 = P.copy(), P1.copy()
            PP[-1], PP1[:, -1] = 0, 0
        Y = pc * pc / (v2 * h)
        g2 = ty(0.5) * (Y + np.sqrt(Y * Y + 4))
        Gc, r = np.sqrt(g2), 1 / (g2 * g2)
        Bc = ph + v2 * sh * (Gc - 1)
        B1 = ph1 + pc / (sh * Gc * (1 + r)) * p1c + v2 / sh * (Gc * r / (1 + r) - ty(0.5)) * h1
        nh = self.nu * h
        gu, gu1 = (u[1:] - u[:-1]) * idx, (u1[:, 1:] - u1[:, :-1]) * idx
        dP, dP1 = nh * gu - self.iT * P, nh * gu1 + self.nu * gu * h1 - self.iT * P1
        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:, :-1] - q1[:, 1:]) * idx
        dp, dp1 = np.zeros_like(p), np.zeros_like(p1)
        k = idxf * self.mfi * iH
        gP = (PP[1:] - PP[:-1]) * k
        dp[1:-1] = (Bc[:-1] - Bc[1:]) * idxf - pi * it + gP
        dp1[:, 1:-1] = (B1[:, :-1] - B1[:, 1:]) * idxf - p1i * it + (PP1[:, 1:] - PP1[:, :-1]) * k - gP * iH * H1
        dp1[:, 0] = -B1[:, 0] * 2 * idx[0] - p1[:, 0] * it + self.mf0 / h[0] * P1[:, 0] * 2 * idx[0]
        dh -= self.smh * self.d4(ph, 1, 1)
        dh1 -= self.smh * self.d4(ph1, -1, 1)
        dp[1:-1] -= self.smq * self.d4(p, -1, -1)[1:-1]
        s = self.smq * self.d4(p1, 1, -1)
        dp1[:, :-1] -= s[:, :-1]
        if self.wired:
            X, dxl = self.X, self.dxl
            Vt = 0.0
            if self.S[-1].any() or self.C[-1].any():
                e = 1e-4
                dE = (self.env(t + e) - self.env(max(t - e, 0.0))) / (t + e - max(t - e, 0.0))
                Vt = ty(dE * s_ + E * 2 * self.w0 * c_) * self.S[-1] + ty(dE * c_ - E * 2 * self.w0 * s_) * self.C[-1]
            Uh, Uhh = ty(0.5) * v2 / sh[-1] + self.Es[-1], ty(-0.25) * v2 / (h[-1] * sh[-1])
            den = dxl + X * Uh
            a = (dh[-1] * dxl + X * Vt + (self.bW * dh).sum(0)) / den
            dh1[:, -1] = (dh1[:, -1] * dxl + self.turn((self.bW * dh1).sum(1), 1.0) - X * Uhh * h1[:, -1] * a) / den
            dh[-1] = a
            dp[-2] -= self.rc * q[-2] * idxf[-1]
            dp1[:, -2] -= self.rc * q1[:, -2] * idxf[-1]
        return dh, dp, dP, dh1, dp1, dP1

    def step(self, y, t):
        dt, ty = self.dt, self.prec.type
        a = self.f(y, t)
        b = self.f([p + ty(0.5 * dt) * k for p, k in zip(y, a)], t + 0.5 * dt)
        c = self.f([p + ty(0.5 * dt) * k for p, k in zip(y, b)], t + 0.5 * dt)
        d = self.f([p + ty(dt) * k for p, k in zip(y, c)], t + dt)
        return [p + ty(dt / 6) * (k1 + 2 * (k2 + k3) + k4) for p, k1, k2, k3, k4 in zip(y, a, b, c, d)]

    def period(self):
        um, hm, y = np.zeros(self.B), np.full(self.B, 9.0), self.y
        for i in range(self.npp):
            if i % 4 == 0:
                H = y[0][:-1] * self.wl + y[0][1:] * self.wr
                um, hm = np.maximum(um, np.abs(u_of(y[1][1:-1], H)).max(0)), np.minimum(hm, y[0].min(0))
            y = self.step(y, self.t + i * self.dt)
            if i % 16 == 15:
                bad = ~((np.abs(y[1]).max(0) < 3.0) & (y[0].min(0) > 1e-3) & np.isfinite(y[3]).all((0, 1)) & np.isfinite(y[1]).all(0))
                if bad.any():
                    self.dead |= bad
                    y[0][:, bad] = self.h_rest[:, bad]
                    for k in (1, 2):
                        y[k][:, bad] = 0
                    for k in (3, 5):
                        y[k][:, :, bad] = 0
                    y[4][:, :-1, bad] = 1e-3
                    self.S[:, bad], self.C[:, bad] = 0, 0
        self.t += self.npp * self.dt
        self.y = y
        return um, hm

    def vec(self):
        a, b = self.y[3].astype(float), self.y[4][:, :-1].astype(float)
        if self.wired:
            a, b = a[0] + 1j * a[1], b[0] + 1j * b[1]
        else:
            a, b = a[0], b[0]
        return np.concatenate([self.w1 * a, self.w2 * b])

    def growth(self, settle=9, K=6, tol=None):
        """one record per cell: rate (log of the leading multiplier per carrier period), turn (degrees per period), residual, largest speed and lowest density of the last period and of the whole run"""
        tol = tol or (1e-7 if self.prec == np.float64 else 1e-3)
        X, g, U, HM, logs = [], [], [], [], []
        for p in range(settle + K):
            if p == settle:
                v = self.vec()
                X = [v / np.linalg.norm(v, axis=0)]
            um, hm = self.period()
            v = self.vec()
            nn = np.linalg.norm(v, axis=0)
            nn = np.where(np.isfinite(nn) & (nn > 0), nn, 1.0)
            for k in (3, 4, 5):
                self.y[k] = self.y[k] / nn.astype(self.prec)
            logs.append(np.log(nn)), U.append(um), HM.append(hm)
            if p >= settle:
                X.append(v / nn)
                g.append(nn)
        U, HM, logs = np.array(U), np.array(HM), np.array(logs)
        out = []
        for i, m in enumerate(leading(X, g, tol)):
            mu, res = pick(m)
            ok = np.isfinite(abs(mu)) and abs(mu) > 0 and not self.dead[i]
            out.append(dict(rate=float(math.log(abs(mu))) if ok else float("nan"), turn=float(np.degrees(np.angle(mu))) if ok else float("nan"), residual=float(res), mean_log=float(logs[-3:, i].mean()), speed=float(U[-1, i]), density=float(HM[-1, i]),
                            speed_run=float(U[:, i].max()), density_run=float(HM[:, i].min()), settled=float(abs(U[-1, i] - U[-2, i])), dead=bool(self.dead[i]), npp=self.npp, second=[float(math.log(max(abs(z), 1e-30))) for z, _ in m[1:3]]))
        return out


def test():
    t0 = time.time()
    s = json.load(open(os.path.join(HERE, "cells_wired_start.json"), encoding="utf-8"))
    c = json.load(open(os.path.join(HERE, "cells_final.json"), encoding="utf-8"))
    closed = [dict(RUN_B, tau=TAU), dict(c["closed"], tau=TAU), dict(CELL_W, tau=TAU), dict({k: v for k, v in s["Si"].items() if k != "zeta"}, tau=TAU)]
    cn = [counts_of(q["len"], 42) for q in closed]
    a = N.Half([row_of(q) for q in closed], n=42, sm=0.05, law="G", ramp=4.0)
    b = Fast(closed, cn, sm=0.05, npp=a.npp)
    for _ in range(3):
        a.period(rec=False, scale_back=False), b.period()
    d = [float(np.abs(x - z.reshape(x.shape)).max()) for x, z in zip(a.y, b.y)]
    print("1. closed cells (run B, closed law-G cell, cell W, best cell of R85b), 3 periods, against ghalf.py: fields differ by %s | %d steps per period, %.0f s" % (" ".join("%.1e" % v for v in d), a.npp, time.time() - t0), flush=True)
    wired = [dict(s["Si"], tau=TAU, theta=90.0), dict(s["T"], tau=TAU, theta=30.0), dict(c["loaded"], tau=TAU, zeta=0.5, theta=0.0), dict(c["loaded"], tau=TAU, zeta=1.0, theta=180.0)]
    a = Row2([rows_of(q) for q in wired], n=42, sm=0.05, ramp=4.0)
    b = Fast(wired, [counts_of(q["len"], 42) for q in wired], sm=0.05, npp=a.npp, wired=True)
    for _ in range(3):
        a.period(rec=False, scale_back=False), b.period()
    e = []
    for x, z in zip(a.y, b.y):
        e.append(float(np.abs(x[:, 0::2] - z).max()) if z.ndim == 2 else max(float(np.abs(x[:, 0::2] - z[0]).max()), float(np.abs(x[:, 1::2] - z[1]).max())))
    print("2. rows of wired cells, 3 periods, against gwired2.py: fields differ by %s | %d steps per period, %.0f s" % (" ".join("%.1e" % v for v in e), a.npp, time.time() - t0), flush=True)
    r = Fast(closed, cn, sm=0.05).growth(20, 10)
    g = grow2([row_of(q) for q in closed], nper=60, last=45, ramp=4.0, n=42, sm=0.05, law="G")
    for nm, x, z in zip(("run B", "closed law-G cell", "cell W", "best cell of R85b"), r, g):
        print("3. %-20s multiplier: %+.4f per period, turn %.1f deg, residual %.0e, speed %.3f | mean of 45 periods in ghalf.py: %+.4f (spread %.2f, turn %.1f deg, speed %.3f)" % (nm, x["rate"], x["turn"], x["residual"], x["speed"], z["rate"], z["spread"], z["lock"], z["u"]), flush=True)
    t1 = time.time()
    many = [dict(q, len=tuple(v * f for v in q["len"])) for f in np.linspace(0.95, 1.05, 32) for q in closed]
    for pr in ("f8", "f4"):
        t1 = time.time()
        k = Fast(many, cn * 32, sm=0.05, prec=pr)
        k.period()
        print("4. time: %d rows, 42 cells, %s: %.1f s per period of %d steps" % (len(many), pr, time.time() - t1, k.npp), flush=True)
    dump(dict(closed=d, wired=e, multipliers=r, means=[{k: v for k, v in z.items() if k != "growth"} for z in g]), "gfast_test.json")


if __name__ == "__main__":
    test()
