# -*- coding: utf-8 -*-
"""Second sitting.  An endless row of equal closed pumped cells that are wired directly to each other, law G, in the SECOND program (ghalf.py: right half of one cell, even state nonlinear, small odd wave exactly linearised).
Same physics as e1c_wired.py (first program, rings of whole cells), written anew for the half cell:
  The wire at the right (left) end of a cell is the right (left) outer S gate of the next cell, behind Rc ohm um.  Potential on the sheet of the next cell under that gate  + (1 - tS) U W(x);
  charge of the wire  tS X U - (1 - tS) int W (h_next - rest) dx.  The gate covers the part zeta of the outer stretch, without the last lcon = 13 nm.
  All pumps run in step, so the even state is the same in every cell.  The odd wave of cell n is  Re[ (a + i b) exp(i n theta) ]:  every row is run as two copies (a, b).
  A crossed wire (right end on the left gate) is the same as theta + 180 degrees.  A ring of two cells with one crossed link holds theta = +90 and -90 degrees.
Growth: the leading Floquet multipliers of the odd wave from the states at the ends of K periods (Krylov space), after the even state has settled.  So a wave that is not in step with the pump gives a clean rate too.
usage:  gwired2.py test
        gwired2.py scan <out> <cells file> <key> [scales=0,0.5,1] [zeta=1,0.5] [theta=90] [n=84] [sm=0.05] [tps=0.85] [Rc=57.2] [settle=20] [K=10]"""
from gtools import *

np.seterr(all="ignore")


def leading(X, g, tol):
    """X: list of K+1 states [features, rows], each of size 1;  g: list of K factors, T x_k = g_k x_(k+1).  Returns for every row the multipliers (sorted by size) that have a small residual"""
    A = np.stack(X[:-1], 2).transpose(1, 0, 2).astype(complex)                          # [rows, features, K]
    Y = (np.stack(X[1:], 2) * np.stack(g, 1)[None]).transpose(1, 0, 2).astype(complex)
    out = []
    for a, y in zip(A, Y):
        if not (np.isfinite(a).all() and np.isfinite(y).all()):
            out.append([])
            continue
        U, s, Vh = np.linalg.svd(a, full_matrices=False)
        r = max(1, int((s > tol * s[0]).sum()))
        B = y @ Vh[:r].conj().T / s[:r]
        mu, w = np.linalg.eig(U[:, :r].conj().T @ B)
        res = np.linalg.norm(B @ w - (U[:, :r] @ w) * mu, axis=0) / np.linalg.norm(w, axis=0)
        o = np.argsort(-abs(mu))
        out.append([(complex(mu[i]), float(res[i])) for i in o])
    return out


def pick(m, limit=0.03):
    """largest multiplier with a residual below the limit (relative to it), else the one with the smallest residual"""
    if not m:
        return complex("nan"), float("nan")
    good = [x for x in m if x[1] < limit * max(abs(x[0]), 0.05)]
    return good[0] if good else min(m, key=lambda x: x[1])


def krylov(c, settle=9, K=7, tol=None, pair=None):
    """runs the program c (Half or Row2) and returns one record per row (per pair of rows for Row2)"""
    pair = getattr(c, "pair", False) if pair is None else pair
    tol = tol or (1e-7 if c.dt_ == np.float64 else 1e-3)
    w1, w2 = np.sqrt(c.mK * c.dx), np.sqrt(c.dx)
    join = (lambda v: v[:, 0::2] + 1j * v[:, 1::2]) if pair else (lambda v: v)
    vec = lambda: join(np.concatenate([w1 * c.y[3], w2 * c.y[4][:-1]]).astype(float))
    B = c.B // 2 if pair else c.B
    um, hm, last, X, g, logs = np.zeros(B), np.full(B, 9.0), None, [], [], []
    for p in range(settle + K):
        if p == settle:
            X = [vec()]
            X[0] = X[0] / np.linalg.norm(X[0], axis=0)
        _, u, h, _ = c.period(rec=False, scale_back=False)
        v = vec()
        nn = np.linalg.norm(v, axis=0)
        f = np.repeat(nn, 2) if pair else nn
        f = np.where(np.isfinite(f) & (f > 0), f, 1.0).astype(c.dt_)
        for k in (3, 4, 5):
            c.y[k] = c.y[k] / f
        logs.append(np.log(np.maximum(nn, 1e-300)))
        if p >= settle:
            X.append(v / nn)
            g.append(nn)
        u, h = (np.maximum(u[0::2], u[1::2]), np.minimum(h[0::2], h[1::2])) if pair else (u, h)
        um, hm, last = np.maximum(um, u), np.minimum(hm, h), u
    out = []
    dead = c.dead.reshape(B, 2).any(1) if pair else c.dead
    for i, m in enumerate(leading(X, g, tol)):
        mu, res = pick(m)
        out.append(dict(rate=float("nan") if dead[i] else float(math.log(abs(mu))) if np.isfinite(abs(mu)) and abs(mu) > 0 else float("nan"), turn=float(np.degrees(np.angle(mu))), residual=float(res), mean_log=float(np.mean([l[i] for l in logs[-3:]])),
                        speed=float(um[i]), last_speed=float(last[i]), hmin=float(hm[i]), dead=bool(dead[i]), npp=int(c.npp), multipliers=[[z.real, z.imag, r] for z, r in m[:4]]))
    return out


class Row2(N.Half):
    pair = True

    def __init__(self, rows, n=42, m=3, prec="f8", coupled=True, **k):
        two = [dict(r) for r in rows for _ in (0, 1)]
        k["law"] = "G"
        super().__init__(two, m, n=n, prec=prec, **k)
        tS = np.array([G.stack_g(r["stack"])[2] for r in two])
        zeta, lcon = np.array([r.get("zeta", 1.0) for r in two]), np.array([r.get("lcon", 13.0) for r in two]) / LU
        L, b1, xc, dx = self.L.astype(float), self.b1.astype(float), self.xc.astype(float), self.dx.astype(float)
        W = N.stp(xc - (L - zeta * (L - b1))) - N.stp(xc - (L - lcon))
        W[-1] = 0.0
        self.covered = (W * dx).sum(0) * LU
        X = np.array([tS[b] * X_of(r["stack"][1], self.covered[b]) for b, r in enumerate(two)]) if coupled else self.X.astype(float)
        cW = (1 - tS) * W if coupled else 0.0 * W
        th = np.radians([r.get("theta", 90.0) for r in rows])
        cast = lambda a: np.asarray(a, dtype=self.dt_)
        self.X, self.cW, self.bW, self.cs, self.sn = cast(np.maximum(X, 0.0)), cast(cW), cast(cW * dx), cast(np.cos(th)), cast(np.sin(th))
        self.loaded, self.rc = True, cast(np.array([r.get("Rc", 57.2) for r in two]) / ZU)
        h1, p1 = self.y[3], self.y[4]                                                   # the second copy starts with another shape, so that all waves are in
        h1[:, 1::2] = cast(0.6 * np.sin(1.5 * np.pi * xc / L) / self.mK)[:, 1::2]
        p1[:, 1::2] = cast(-0.5 * np.cos(1.5 * np.pi * self.xf.astype(float) / L))[:, 1::2]
        p1[-1] = 0.0

    def turn(self, v, sg):
        """(a + i b) exp(i sg theta)"""
        o, a, b = np.empty_like(v), v[0::2], v[1::2]
        o[0::2], o[1::2] = a * self.cs - sg * b * self.sn, b * self.cs + sg * a * self.sn
        return o

    def fG(self, y, t):
        """ghalf.py's rates of law G for a closed cell, with the wires"""
        h, p, P, h1, p1, P1 = y
        v2, wl, wr, idx, idxf, it, i0 = VF_ ** 2, self.wl, self.wr, self.idx, self.idxf, self.itf, self.i0
        E = self.env(t)
        sh = np.sqrt(h)
        ph = v2 * sh + self.Es * h - self.c0
        Vt = 0.0
        for (k, c), (pot, _) in self.ch.items():
            s_, c_ = math.sin(k * self.w0 * t), math.cos(k * self.w0 * t)
            ph -= E * (s_ if c == "s" else c_) * pot
            e = 1e-4
            dE = (self.env(t + e) - self.env(max(t - e, 0.0))) / (t + e - max(t - e, 0.0))
            Vt = Vt + (dE * (s_ if c == "s" else c_) + E * k * self.w0 * (c_ if c == "s" else -s_)) * pot[-1]
        ph1 = (0.5 * v2 / sh + self.Es) * h1
        ph += self.cW * ph[-1]                                                         # the wire of the cell before drives this cell's outer gate (nothing over the last grid cell, so ph[-1] is the wire's own potential)
        ph1 += self.cW * self.turn(ph1[-1].copy(), -1.0)
        H, H1 = h[:-1] * wl + h[1:] * wr, h1[:-1] * wl + h1[1:] * wr
        pi, p1i = p[1:-1], p1[1:-1]
        sH = np.sqrt(H)
        Y = pi * pi / (v2 * H)
        g2 = 0.5 * (Y + np.sqrt(Y * Y + 4))
        Gf, r = np.sqrt(g2), 1 / (g2 * g2)
        c = r / (1 + r)
        u, u1, q, q1 = np.zeros_like(p), np.zeros_like(p), np.zeros_like(p), np.zeros_like(p)
        u[1:-1] = pi / (sH * Gf)
        u1[1:-1] = 2 * c / (Gf * sH) * p1i - c * u[1:-1] / H * H1
        q[1:-1], q1[1:-1] = H * u[1:-1], H * u1[1:-1] + H1 * u[1:-1]
        hn = h[0]                                                                      # middle: p = 0, the odd wave passes
        shn = np.sqrt(hn)
        u[0], u1[0] = p[0] / shn, p1[0] / shn
        q[0], q1[0] = hn * u[0], hn * u1[0]
        pc, p1c = 0.5 * (p[1:] + p[:-1]), 0.5 * (p1[1:] + p1[:-1])
        pc[-1], p1c[-1] = 0.0, 0.0                                                     # the last grid cell is the joint to the wire: fluid at rest there
        Y = pc * pc / (v2 * h)
        g2 = 0.5 * (Y + np.sqrt(Y * Y + 4))
        Gc, r = np.sqrt(g2), 1 / (g2 * g2)
        Bc = ph + v2 * sh * (Gc - 1)
        B1 = ph1 + pc / (sh * Gc) / (1 + r) * p1c + v2 / sh * (Gc * r / (1 + r) - 0.5) * h1
        gu, gu1 = (u[1:] - u[:-1]) * idx, (u1[1:] - u1[:-1]) * idx
        dP = self.nu * h * gu - self.iT * P
        dP1 = self.nu * (h * gu1 + h1 * gu) - self.iT * P1
        dh, dh1 = (q[:-1] - q[1:]) * idx, (q1[:-1] - q1[1:]) * idx
        dp, dp1 = np.zeros_like(p), np.zeros_like(p)
        PP, PP1 = P.copy(), P1.copy()
        PP[-1], PP1[-1] = 0.0, 0.0
        gP, gP1 = (PP[1:] - PP[:-1]) * idxf * self.mfi / H, (PP1[1:] - PP1[:-1]) * idxf * self.mfi / H
        dp[1:-1] = (Bc[:-1] - Bc[1:]) * idxf - pi * it[1:-1] + gP
        dp1[1:-1] = (B1[:-1] - B1[1:]) * idxf - p1i * it[1:-1] + gP1 - gP * H1 / H
        dp1[0] = (0.5 * u[0] * p1[0] - B1[0]) * i0 - p1[0] * it[0] + self.mf0 / hn * P1[0] * i0
        self.smooth(((ph, dh, 1.0), (ph1, dh1, -1.0)), ((p, dp, self.par0), (p1, dp1, 1.0)))
        X, dxl = self.X, self.dx[-1]
        Uh = 0.5 * v2 / np.sqrt(h[-1]) + self.Es[-1]
        Uhh = -0.25 * v2 / h[-1] ** 1.5
        den = dxl + X * Uh
        a = (dh[-1] * dxl + X * Vt + (self.bW * dh).sum(0)) / den
        dh1[-1] = (dh1[-1] * dxl + self.turn((self.bW * dh1).sum(0), 1.0) - X * Uhh * h1[-1] * a) / den
        dh[-1] = a
        dp[-2] -= self.rc * q[-2] * idxf[-1]
        dp1[-2] -= self.rc * q1[-2] * idxf[-1]
        return [dh, dp, dP, dh1, dp1, dP1]


def rows_of(c, scale=1.0, zeta=1.0, theta=90.0, tps=0.85, Rc=57.2):
    r = row_of(c, scale, "cw", tps)
    r.update(zeta=c.get("zeta", zeta), theta=c.get("theta", theta), Rc=c.get("Rc", Rc))
    return r


def test():
    c = json.load(open(os.path.join(HERE, "cells_final.json"), encoding="utf-8"))["loaded"]
    t0 = time.time()
    # 1. without the coupling and with the plate capacitor: ghalf.py's own load
    r = dict(row_of(c, 1.0, "cw", 0.85), X=X_of(c["stack"][1], c["len"][2]), Rc=57.2)
    a = N.Half([r, r], n=63, law="G", ramp=4.0)
    b = Row2([r], n=63, coupled=False, ramp=4.0, npp=a.npp)
    a.y = [v.copy() for v in b.y]
    a.par0 = b.par0
    for _ in range(3):
        a.period(rec=False, scale_back=False), b.period(rec=False, scale_back=False)
    d = [float(np.abs(x - y).max()) for x, y in zip(a.y, b.y)]
    print("1. no coupling, plate capacitor: against ghalf.py's own load after 3 periods: fields differ by %s (sizes %s) | %.0f s" % (" ".join("%.1e" % v for v in d), " ".join("%.2f" % np.abs(v).max() for v in a.y), time.time() - t0), flush=True)
    # 2. against the rings of the first program
    from e1c_wired import ring_rates, ring_rows
    s = json.load(open(os.path.join(HERE, "cells_wired_start.json"), encoding="utf-8"))
    cases = [("start Si", s["Si"], 1.0, None), ("start Si, no pump", s["Si"], 0.0, None), ("start T", s["T"], 1.0, None), ("loaded cell, zeta 1", c, 1.0, 1.0), ("loaded cell, zeta 0.5", c, 1.0, 0.5), ("loaded cell, zeta 0.5, no pump", c, 0.0, 0.5)]
    from gfast import counts_of
    x = []
    for _, q, sc, z in cases:                                                          # grid shared out by the lengths (the first form of this test had 24 cells on the outer stretch of 26 nm and did not end within 12 minutes)
        x += ring_rates([ring_rows(dict({k: v for k, v in q.items() if k in ("stack", "len", "lev", "pump")}, zeta=q.get("zeta", z)), 2, True, sc, tau=TAU)], tuple(counts_of(q["len"], 63)), 60, 40, 0.05, law="G")
        print("   first program: %s %+.4f, %.0f s" % (_, x[-1]["rate"], time.time() - t0), flush=True)
    R = [rows_of(dict(q, **({} if "zeta" in q else {"zeta": z})), sc) for _, q, sc, z in cases]
    y = krylov(Row2(R, n=63, sm=0.05, ramp=4.0), settle=24, K=12)
    out = []
    for (nm, _, _, _), u, v in zip(cases, x, y):
        out.append(dict(case=nm, ring_of_the_first_program=u, half_cell_of_the_second=v))
        print("2. %-32s ring of two, first program (63 cells, mean of 70 periods) %+.4f (spread %.2f, speed %.3f, density %.2f) | half cell, second program (63 cells, multipliers) %+.4f, turn %.1f deg, residual %.0e, speed %.3f, density %.2f" % (nm, u["rate"], u["spread"], u["last_speed"], u["hmin"], v["rate"], v["turn"], v["residual"], v["last_speed"], v["hmin"]), flush=True)
    dump(dict(against_ghalf_load=d, against_the_ring=out), "gwired2_test.json")
    print("%.0f s" % (time.time() - t0))


if __name__ == "__main__":
    opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    pos = [a for a in sys.argv[2:] if "=" not in a]
    fl = lambda k, d: [float(v) for v in opt.get(k, d).split(",")]
    if sys.argv[1] == "test":
        test()
    else:
        t0 = time.time()
        d = json.load(open(os.path.join(HERE, pos[1]), encoding="utf-8"))
        c = [b["cell"] for b in d["best"] if b.get("island", b.get("electrode")) == pos[2]][0] if "best" in d else d[pos[2]].get("cell", d[pos[2]])
        S, Zt, TH = fl("scales", "0,0.5,1"), fl("zeta", "%g" % c.get("zeta", 1.0)), fl("theta", "%g" % c.get("theta", 90.0))
        cases = [(z, th, s) for z in Zt for th in TH for s in S]
        R = [rows_of(dict(c, zeta=z, theta=th), s, tps=float(opt.get("tps", 0.85)), Rc=float(opt.get("Rc", 57.2))) for z, th, s in cases]
        o = krylov(Row2(R, n=int(opt.get("n", 84)), sm=float(opt.get("sm", 0.05)), ramp=4.0), int(opt.get("settle", 20)), int(opt.get("K", 10)))
        for (z, th, s), r in zip(cases, o):
            print("zeta %.2f, step %5.1f deg, voltage x %.2f: %+.4f per ps, turn %+6.1f deg per period, residual %.0e, speed %.3f, density %.2f%s" % (z, th, s, r["rate"], r["turn"], r["residual"], r["last_speed"], r["hmin"], " LOST" if r["dead"] else ""), flush=True)
        dump(dict(cell=c, options=opt, runs=[dict(zeta=z, theta=th, scale=s, **r) for (z, th, s), r in zip(cases, o)]), "gwired2_%s.json" % pos[0])
        print("%.0f s" % (time.time() - t0))
