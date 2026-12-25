# -*- coding: utf-8 -*-
"""E1(c), addition: closed pumped cells wired directly to each other, law G (or M), first program.  Does a row of cells without a stage between them keep its wave?
Port of round 1's chain2.py onto gtools.LoadRun:  the wire at the right (left) end of a cell is the right (left) outer S gate of the next cell, behind Rc ohm um, with the exact electrostatics of the stack, in both directions:
    potential on the sheet of the next cell under that gate  + (1 - tS) U W(x),       charge of the wire = tS X U - (1 - tS) int W (h_next - rest) dx
The input gate covers the part zeta of the outer stretch, without the last lcon nm (13: the place of the cell's own contact).  cross = True: the right wire drives the left gate and the left wire the right one.
A ring of two cells with one crossed link holds just the waves of an endless chain that step by +90 or -90 degrees from cell to cell; a ring of four without a crossed link holds the steps 0, 90, 180, 270.
usage:  e1c_wired.py test                                                              law M, sharp step, against chain2.py itself (frozen folder of round 1), and the energy without losses (both laws)
        e1c_wired.py scan <out> <cells file> <key> [scales=0,0.5,0.8,1] [zeta=1,0.5] [N=2] [twist=1] [m=24,15,8] [nper=30] [last=8] [sm=0.2] [tps=0.85] [Rc=57.2] [len=1]
        e1c_wired.py search <out> <generations> <population> <electrode> [<electrode> ...] [ulim=0.36] [tps=0.85] [seed=1] [minutes=25] [start=<cells file>:<key>]"""
import os; from gtools import *


class Wired(LoadRun):
    def __init__(self, geom, rows, *a, **k):
        super().__init__(geom, rows, *a, **k)
        g, T, M = self.g, self.T, self.law == "M"
        link = [(b, r["to"]) for b, r in enumerate(rows) if r.get("to") is not None]
        s, d = [b for b, _ in link], [j for _, j in link]
        self.src, self.dst = torch.tensor(s), torch.tensor(d)
        tS = np.array([G.stack_g(r.get("stack", (5, 5, 5)))[2] for r in rows])
        inner = np.array([g.L[j] - rows[j].get("zeta", 1.0) * (g.L[j] - g.b1[j]) for j in d])[None]
        outer = np.array([g.L[j] - rows[j].get("lcon", 13.0) / LU for j in d])[None]
        x, st = g.xc[:, d], G.step
        WR, WL = st(x - inner) - st(x - outer), st(-x - inner) - st(-x - outer)
        WR[-1], WL[0] = 0.0, 0.0
        WR[: self.n // 2], WL[self.n // 2:] = 0.0, 0.0
        self.covered = (WR * g.dx[:, d]).sum(0) * LU
        X = np.zeros(self.B)
        for i, (b, j) in enumerate(link):
            X[b] = tS[j] * X_of(rows[j]["stack"][1], self.covered[i])
            if rows[b].get("cross"):
                WR[:, i], WL[:, i] = WL[:, i].copy(), WR[:, i].copy()
        self.X, self.on = T(X), torch.tensor(X > 0)
        self.ffl = self.X * self.mKl / (self.dxl + self.X * self.mKl)
        c = (1 - tS[d])[None]
        div = g.mK[:, d] if M else 1.0
        self.cR, self.cL = T(c * WR / div), T(c * WL / div)
        self.bR, self.bL = T(c * WR * g.dx[:, d]), T(c * WL * g.dx[:, d])
        self.hs00, self.c00 = self.hs.clone(), self.c0.clone()

    def rates(self, h, q, P, t, out):
        M, src, dst = self.law == "M", self.src, self.dst
        self.hs, self.c0 = self.hs00, self.c00
        U = self.wires(h, t)
        if h is self.h:
            self.rec_t.append(t)
            self.U.append((U[1].clone(), U[0].clone()))
        w = self.cR * U[1][src] + self.cL * U[0][src]
        if M:
            self.hs = self.hs00.clone()
            self.hs[:, dst] -= w
        else:
            self.c0 = self.c00.clone()
            self.c0[:, dst] += w
        f, sl, z = self.ffl, self.slope(t), torch.zeros(self.B, dtype=self.prec)
        if M:
            q[0], q[-1] = f[0] * q[1], f[1] * q[-2]
        G.Run.rates(self, h, q, P, t, out)
        dh, dq, dP = out
        add = torch.zeros((2, self.B), dtype=self.prec)
        if isinstance(sl, torch.Tensor):
            add += self.X * sl
        add[1][src] += (self.bR * dh[:, dst]).sum(0)
        add[0][src] += (self.bL * dh[:, dst]).sum(0)
        if M:
            w = (1 - f) / self.dxl
            dh[0] = (dh[0] * self.dxl[0] - f[0] * q[1] + add[0]) * w[0]
            dh[-1] = (dh[-1] * self.dxl[1] + f[1] * q[-2] + add[1]) * w[1]
            for i, face, fx, sg in ((0, 1, 0, -1.0), (-1, -2, -1, 1.0)):
                qi, e = q[face], 0 if i == 0 else 1
                old = P[i] - (0.5 * (1 + f[e]) * qi) ** 2 / h[i]
                new = -0.5 * qi * qi / h[i]
                dq[face] += torch.where(self.on, sg * (new - old) * self.idxf[fx] - self.Hi[fx] * (-self.imf[fx]) * self.rcl * qi * self.idxf[fx], z)
            q[0], q[-1] = 0.0, 0.0
            dq[0], dq[-1] = 0.0, 0.0
            return
        he = h[[0, -1]]
        Uh = 0.5 * VF_ ** 2 / torch.sqrt(he) + self.Es[[0, -1]]
        new = (dh[[0, -1]] * self.dxl + add) / (self.dxl + self.X * Uh)
        dh[0], dh[-1] = torch.where(self.on, new[0], dh[0]), torch.where(self.on, new[1], dh[-1])
        for i, face, fx, sg in ((0, 1, 0, 1.0), (-1, -2, -1, -1.0)):
            dq[face] += torch.where(self.on, (sg * self.mfi[fx] / self.Hi[fx] * P[i] - self.rcl * self.qf[face]) * self.idxf[fx], z)


def ring_rows(c, N=2, twist=True, scale=1.0, seed0=3, Rc=57.2, zeta=1.0, lcon=13.0, tau=None, step=0.0):
    """rows of one ring: N equal cells, all pumps in step (or the pump phase moves on by 'step' degrees from cell to cell); twist: the last link is crossed"""
    rng = np.random.default_rng(seed0)
    sd = [1.0] if N == 1 else list(rng.normal(size=N))
    return [dict(stack=tuple(c["stack"]), len=tuple(c["len"]), lev=c["lev"], form="V", tau=c.get("tau", TAU) if tau is None else tau, Rc=c.get("Rc", Rc), zeta=c.get("zeta", zeta), lcon=lcon, seed=1e-4 * sd[i], to=i, cross=bool(twist and i == N - 1),
                 dr=[(p[0], p[1], p[2] * scale, p[3] + step * i, "cw") for p in c["pump"]]) for i in range(N)]


def ring_rates(rings, m=(20, 13, 7), nper=24, last=8, sm=0.2, ramp=4.0, law=None, kw=None, npp=None, dt_factor=1.0, prec=None):
    """rings: list of lists of rows.  growth of the whole odd wave of every ring per carrier period (mean of the last periods), its spread, the highest speed, the lowest density"""
    R, first = [], []
    for rr in rings:
        base = len(R)
        first.append(base)
        R += [dict(r, to=base + (i + 1) % len(rr)) for i, r in enumerate(rr)]
    old, oldp, G.SMOOTH = G.SMOOTH, G.PREC, sm
    if prec is not None:
        G.PREC = prec
    try:
        k = Wired("mirror", R, m, envs={"cw": cw(ramp)}, law=law, kw=kw, npp=npp, dt_factor=dt_factor)
    finally:
        G.SMOOTH, G.PREC = old, oldp
    dx, logs = torch.tensor(k.g.dx, dtype=k.prec), []
    size = [len(rr) for rr in rings]

    def hook(per, Z, umax):
        ho, qo = 0.5 * (k.h - k.h.flip(0)), 0.5 * (k.q + k.q.flip(0))
        e = (dx * (k.mK * ho ** 2 + (0.5 * (qo[1:] + qo[:-1])) ** 2)).sum(0).numpy().astype(float)
        logs.append([0.5 * math.log(max(1e-300, e[a:a + n].sum())) for a, n in zip(first, size)])
        return False

    r = k.go(nper, stop=hook)
    L, out = np.array(logs), []
    for i, (a, n) in enumerate(zip(first, size)):
        g = np.diff(L[-last - 1:, i])
        dead = bool((~np.isnan(r["dead"][a:a + n])).any())
        out.append(dict(rate=float(g.mean()) if not dead else float("nan"), spread=float(np.ptp(g)), speed=float(r["umax"][:, a:a + n].max()), last_speed=float(r["umax"][-1, a:a + n].max()), hmin=float(r["hmin"][:, a:a + n].min()), dead=dead, covered=float(k.covered[a]), npp=k.npp))
    return out


def energy(k):
    """energy of a ring without losses, law G: fluid, field and wires (law M: as in chain2.py's test)"""
    h, q, dx = k.h, k.q, torch.tensor(k.g.dx, dtype=k.prec)
    dxf = torch.tensor(np.concatenate([k.g.dx[:1] / 2, k.g.dxf, k.g.dx[-1:] / 2]), dtype=k.prec)
    he, base = h[[0, -1]], k.c00
    H = torch.zeros((k.n + 1, k.B), dtype=k.prec)
    k.face_h(h, H[1:-1])
    H[0], H[-1] = h[0], h[-1]
    v2 = VF_ ** 2
    if k.law == "M":
        U = k.mKl * (he - k.hs00[[0, -1]])
        kin = (dxf[1:-1] * q[1:-1] ** 2 / (2 * H[1:-1]) * torch.tensor(k.g.mf[1:-1], dtype=k.prec)).sum(0)
        pot = (dx * 0.5 * k.mK * (h - k.hs00) ** 2).sum(0)
    else:
        # W(H, p) - W(H, 0) = v^2 H^(3/2) int_0 ... : integral of u(p', H) H dp' (Gauss points)
        xg, wg = np.polynomial.legendre.leggauss(12)
        p = q[1:-1]
        kin = sum(0.5 * w * p * H[1:-1] * u_of(p * 0.5 * (1 + x), H[1:-1]) for x, w in zip(xg, wg))
        kin = (dxf[1:-1] * kin).sum(0)
        pot = (dx * (v2 * (2 / 3) * (h ** 1.5 - k.hs00 ** 1.5) + 0.5 * k.Es * (h ** 2 - k.hs00 ** 2) + base * (h - k.hs00))).sum(0)
        U = v2 * torch.sqrt(he) + k.Es[[0, -1]] * he + base[[0, -1]]
    return float(kin.sum() + pot.sum() + (0.5 * k.X * U ** 2).sum())


def test():
    import importlib
    OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "gain")
    sys.path.insert(0, OLD)
    import chain2 as C2
    sys.path.remove(OLD)
    c = dict(stack=(28.0, 6.0, 50.0), len=(337.0, 184.3, 61.8), lev={"T": 0.2707}, tau=TAU, Rc=57.2, zeta=0.475, pump=[("T", 0.1347, 0.0)])
    mine = dict(c, pump=[("T", 2, 0.1347, 0.0)])
    m = (20, 13, 7)
    rr = C2.ring_rows(c, 2, True)
    for i, r in enumerate(rr):
        r["to"] = (i + 1) % 2
    a = C2.Chain2("mirror", [dict(r) for r in rr], m, envs={"cw": cw(4.0)})
    b = Wired("mirror", [dict(r) for r in rr], m, envs={"cw": cw(4.0)}, law="M", kw=0.0, npp=a.npp)
    for n in (1, 5):
        a.go(n), b.go(n)
        d = max(float((x - y).abs().max()) for x, y in zip((a.h, a.q, a.P), (b.h, b.q, b.P)))
        print("law M, ring of two, one crossed link, against chain2.py after %d periods: fields differ by %.1e (largest change of the density %.2f), %d steps per period" % (n if n == 1 else 6, d, float((a.h - a.hs0).abs().max()), a.npp), flush=True)
    x = C2.ring_rates([c], nper=20, last=6)[0]
    y = ring_rates([ring_rows(mine, 2, True)], m=m, nper=20, last=6, law="M", kw=0.0, npp=a.npp)[0]
    print("rate per period, law M: chain2.py %+.5f (speed %.4f), here %+.5f (speed %.4f)" % (x["rate"], x["speed"], y["rate"], y["speed"]), flush=True)
    for law in ("M", "G"):                                                             # energy without losses
        rows = [dict(r, tau=1e12, nu0=1e-9, Rc=0.0, dr=[], seed=s) for r, s in zip(ring_rows(mine, 2, True), (0.02, -0.013))]
        rows = [dict(r, to=(i + 1) % 2) for i, r in enumerate(rows)]
        old, G.SMOOTH = G.SMOOTH, 0.0
        k = Wired("mirror", rows, m, law=law)
        G.SMOOTH = old
        e, one = [energy(k)], []
        dx = torch.tensor(k.g.dx)
        for _ in range(20):
            k.go(1)
            e.append(energy(k))
            one.append((dx * k.mK * (k.h - k.hs00) ** 2).sum(0).numpy())
        print("law %s, no losses, no pump, 20 periods: energy of the ring / start from %.4f to %.4f; density part of cell 1 over that of both between %.2f and %.2f" % (law, min(e) / e[0], max(e) / e[0], min(o[0] / o.sum() for o in one), max(o[0] / o.sum() for o in one)), flush=True)


if __name__ == "__main__":
    t0 = time.time()
    mode = sys.argv[1]
    opt = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    pos = [a for a in sys.argv[2:] if "=" not in a]
    fl = lambda k, d: [float(v) for v in opt.get(k, d).split(",")]
    tps, Rc = float(opt.get("tps", 0.85)), float(opt.get("Rc", 57.2))
    if mode == "test":
        test()
    if mode == "scan":
        name, cfile, key = pos
        d = json.load(open(os.path.join(HERE, cfile), encoding="utf-8"))
        c = [b["cell"] for b in d["best"] if b["island"] == key][0] if "best" in d else d[key].get("cell", d[key])
        c = {k: v for k, v in c.items() if k in ("stack", "len", "lev", "pump")}
        m, N, tw = tuple(int(v) for v in opt.get("m", "24,15,8").split(",")), int(opt.get("N", 2)), opt.get("twist", "1") == "1"
        out = dict(cell=c, tps=tps, Rc=Rc, N=N, twist=tw, m=m, runs=[])
        cases = [(s, z, f) for z in fl("zeta", "1,0.5") for f in fl("len", "1") for s in fl("scales", "0,0.5,0.8,1")]
        rings = [ring_rows(dict(c, len=(c["len"][0] * f, c["len"][1] * f, c["len"][2])), N, tw, s, Rc=Rc, zeta=z, tau=TAU * tps / 0.85) for s, z, f in cases]
        for (s, z, f), r in zip(cases, ring_rates(rings, m, int(opt.get("nper", 30)), int(opt.get("last", 8)), float(opt.get("sm", 0.2)))):
            out["runs"].append(dict(scale=s, zeta=z, inner_lengths=f, **r))
            print("zeta %.2f, inner lengths x %.2f, voltage x %.2f: %+.3f per ps (spread %.3f), speed %.3f, density %.2f%s, gate %.0f nm | %.0f s" % (z, f, s, r["rate"], r["spread"], r["speed"], r["hmin"], " LOST" if r["dead"] else "", r["covered"], time.time() - t0), flush=True)
        dump(out, "e1c_wired_%s.json" % name)
    if mode == "search":
        from e1c_search import Cma, fold
        name, GEN, lam, el = pos[0], int(pos[1]), int(pos[2]), pos[3:]
        ulim, tau = float(opt.get("ulim", 0.36)), TAU * tps / 0.85
        rng = np.random.default_rng(int(opt.get("seed", 1)))
        LO, HI = np.log([20, 20, 20, 5.0, 5.0, 2.0, 0.6, 0.15]), np.log([450, 450, 450, 80.0, 15.0, 120.0, 2.2, 1.0])       # lengths, stack, density, zeta

        def decode(e, x):
            v = np.exp(LO + (HI - LO) * fold(x[:8]))
            return dict(stack=tuple(float(q) for q in v[3:6]), len=tuple(float(q) for q in v[:3]), lev={"T": float(v[6] - 1)}, tau=tau, Rc=Rc, zeta=float(v[7]), pump=[(e.split("#")[0], 2, float(fold(x[8])), 0.0)])

        d = json.load(open(os.path.join(HERE, opt.get("start", "cells_wired_start.json")), encoding="utf-8"))          # one start per electrode, with zeta
        x0 = lambda c: np.r_[(np.log(np.r_[c["len"], c["stack"], 1 + c["lev"].get("T", 0.0), c["zeta"]]) - LO) / (HI - LO), c["pump"][0][2]]
        es, best = [Cma(9, lam, x0(d[e.split("#")[0]]), float(opt.get("sig", 0.06)), rng) for e in el], [dict(electrode=e, score=-99.0) for e in el]

        def score(r):
            return -30.0 if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 50 else r["rate"] - 0.5 * r["spread"] - 20 * max(0.0, r["speed"] - ulim) - 5 * max(0.0, 0.30 - r["hmin"])

        def judge(cells, m, sm, nper=14, last=4):
            """in one batch (many small arrays cost more than one large one), or in as many as the option batches says, sorted by the shortest grid cell"""
            o, r = np.argsort([min(k["len"][0] / m[0], k["len"][1] / m[1], k["len"][2] / m[2]) for k in cells]), [None] * len(cells)
            for part in np.array_split(o, int(opt.get("batches", 1))):
                if len(part):
                    for i, q in zip(part, ring_rates([ring_rows(cells[i], 2, True) for i in part], m, nper, last, sm, prec=torch.float64)):
                        r[i] = q
            return r

        hist = []
        for g in range(GEN):
            X = [e.ask() for e in es]
            if g == 0:                                                                 # the start itself is one of the first cells
                for x, e, o in zip(X, el, es):
                    x[0], o.y[0] = x0(d[e.split("#")[0]]), 0.0
            cells = [decode(e, x) for e, xs in zip(el, X) for x in xs]
            o = judge(cells, (16, 10, 5), 0.2)
            s = np.array([score(r) for r in o])
            for j, b in enumerate(best):
                part = s[j * lam:(j + 1) * lam]
                es[j].tell(part)
                k = int(np.argmax(part))
                if part[k] > b["score"]:
                    b.update(score=float(part[k]), cell=cells[j * lam + k], result=o[j * lam + k], gen=g + 1)
            hist.append([b["score"] for b in best])
            stop = (time.time() - t0) / 60 > float(opt.get("minutes", 25))
            if g % 3 == 0 or g == GEN - 1 or stop:
                print("gen %d, %.0f s: %s" % (g + 1, time.time() - t0, "  ".join("%s %+.3f (rate %+.3f, speed %.3f, density %.2f)" % (b["electrode"], b["score"], b["result"]["rate"], b["result"]["speed"], b["result"]["hmin"]) for b in best)), flush=True)
                dump(dict(tps=tps, Rc=Rc, ulim=ulim, population=lam, generations=g + 1, history=hist, best=best), "e1c_wired_%s.json" % name)
            if stop:
                break
        for b in best:
            c = b["cell"]
            print("%s: stack %s nm, half lengths %s nm, density %.3f, zeta %.2f, voltage %.3f" % (b["electrode"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), 1 + c["lev"]["T"], c["zeta"], c["pump"][0][2]), flush=True)
            b["checks"] = {}
            tests = [("no pump", dict(scale=0.0), {}), ("voltage x 0.9", dict(scale=0.9), {}), ("voltage x 1.1", dict(scale=1.1), {}), ("ring of four, no crossed link", dict(N=4, twist=False), {}), ("63 cells", {}, dict(m=(24, 15, 24))), ("63 cells, smoothing 0.05", {}, dict(m=(24, 15, 24), sm=0.05)), ("105 cells, smoothing 0.05", {}, dict(m=(40, 25, 40), sm=0.05))]
            for what, a, k in tests:
                q = dict(m=(24, 15, 12), nper=30, last=8)
                q.update(k)
                r = ring_rates([ring_rows(c, **a)], **q)[0]
                b["checks"][what] = r
                print("   %-32s %+.3f per ps (spread %.3f), speed %.3f, density %.2f%s | %.0f s" % (what, r["rate"], r["spread"], r["speed"], r["hmin"], " LOST" if r["dead"] else "", time.time() - t0), flush=True)
                dump(dict(tps=tps, Rc=Rc, ulim=ulim, population=lam, generations=len(hist), history=hist, best=best), "e1c_wired_%s.json" % name)
