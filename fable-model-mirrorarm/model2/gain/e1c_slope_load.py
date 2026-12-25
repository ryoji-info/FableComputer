# -*- coding: utf-8 -*-
"""Second sitting.  E1(c) again: uphill search (e1c_slope.py) for the ONE-SLOT GAIN WITH THE NEXT GATE AS LOAD of a closed pumped cell under law G.
Judge: gslot below, the half-cell program gfast.py with a capacitor to ground as large as the cell's own outer S gate behind Rc ohm um at the end (as ghalf.py's load), an odd 1-THz input on the outer S gates (two copies: input phases 0 and 90 degrees),
pump and input in the plan's window from rest;  output: the capacitor's odd voltage over the period that ends at 38.864, as the shift that it makes on the next S gate, per unit of the input's shift.
Merit: log of the gain at the best input phase;  largest speed of the whole slot at most ulim, lowest density at least hlim.
usage: e1c_slope_load.py test
       e1c_slope_load.py <out> <kinds, comma> [the options of e1c_slope.py]   (rate then stands for ln(gain));   Rc=57.2 is the resistance between sheet and load"""
import e1c_slope as S
from e1c_slope import *

ARG = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
RC, TEND = float(ARG.get("Rc", 57.2)), float(ARG.get("tend", 38.864))


class Slot(Fast):
    def __init__(self, cells, counts, sm=0.05, dtf=1.0, prec="f8", npp=None, Rc=RC):
        super().__init__([dict(c, zeta=1.0, theta=0.0, Rc=Rc) for c in cells], counts, sm=sm, dtf=dtf, prec=prec, wired=True, npp=npp)
        cast = lambda a: np.asarray(a, dtype=self.prec)
        self.X = cast(np.array([X_of(c["stack"][1], c["len"][2]) for c in cells]))
        self.cW, self.bW = 0 * self.cW, 0 * self.bW
        n = self.n
        j = np.arange(n)[:, None]
        N3, Ls = np.asarray(counts, int).T, np.array([c["len"] for c in cells], float).T / LU
        dx = np.where(j < N3[0], Ls[0] / N3[0], np.where(j < N3[0] + N3[1], Ls[1] / N3[1], Ls[2] / N3[2]))
        xc = np.cumsum(dx, 0) - 0.5 * dx
        b1 = Ls[0] + Ls[1]
        st = np.array([G.stack_g(c["stack"]) for c in cells]).T
        self.KS1 = np.asarray(G.K_of(np.ones(self.B), st[0]))
        self.fac = (1 - st[2]) / self.KS1
        self.D = cast((N.stp(xc - b1) + N.stp(-xc - b1)) * self.KS1)
        for k in (3, 4, 5):
            self.y[k] = 0 * self.y[k]

    def env(self, t):
        return window(t, 1)

    def drive(self, t):
        w = window(t, 1)
        return w * math.sin(self.w0 * t), w * math.cos(self.w0 * t)

    def f(self, y, t):
        """adds the odd input voltage D sin / cos to the rates of gfast.py;  it enters only through  phi1 -> phi1 - D"""
        r = super().f(y, t)
        ty, dh1, dp1 = self.prec.type, r[3], r[4]
        e = 1e-4
        t0, t1 = max(t - e, 0.0), t + e
        a, b0, b1 = self.drive(t), self.drive(t0), self.drive(t1)
        s = self.smh * self.d4(self.D, -1, 1)
        den = self.dxl + self.X * (ty(0.5) * self.v2 / np.sqrt(y[0][-1]) + self.Es[-1])
        dD, D0 = (self.D[1:] - self.D[:-1]) * self.idxf, self.D[0] * 2 * self.idx[0]
        for k in (0, 1):
            A, At = ty(a[k]), ty((b1[k] - b0[k]) / (t1 - t0))
            dp1[k, 1:-1] += A * dD
            dp1[k, 0] += A * D0
            dh1[k, :-1] += A * s[:-1]
            dh1[k, -1] += (A * s[-1] * self.dxl + self.X * At * self.D[-1]) / den
        return r

    def slot(self, tend=TEND):
        """-> list of dicts: gain, worst, speed, density, dead"""
        T0, y = 1 / F0, self.y
        um, hm, ts, U = np.zeros(self.B), np.full(self.B, 9.0), [], []
        nst = int(round((tend + 0.02) / self.dt))
        for i in range(nst):
            t = i * self.dt
            if t > tend - T0 - 0.1:
                a = self.drive(t)
                ts.append(t)
                U.append(((0.5 * float(self.v2) / np.sqrt(y[0][-1]) + self.Es[-1]) * y[3][:, -1] - np.array(a)[:, None] * self.D[-1]).astype(float))
            if i % 4 == 0:
                H = y[0][:-1] * self.wl + y[0][1:] * self.wr
                um, hm = np.fmax(um, np.abs(u_of(y[1][1:-1], H)).max(0)), np.fmin(hm, y[0].min(0))
            y = self.step(y, t)
        ts, U = np.array(ts), np.array(U)
        s = (ts > tend - T0 + 1e-9) & (ts <= tend + 1e-9)
        Z = 2j * (U[s] * np.exp(-1j * self.w0 * ts[s])[:, None, None]).mean(0)
        out = []
        for b in range(self.B):
            ok = bool(np.isfinite(Z[:, b]).all() and np.isfinite(y[1][:, b]).all())
            g = np.linalg.svd(np.array([[Z[0, b].real, Z[1, b].real], [Z[0, b].imag, Z[1, b].imag]]), compute_uv=False) * self.fac[b] if ok else (np.nan, np.nan)
            out.append(dict(gain=float(g[0]), worst=float(g[1]), speed=float(um[b]), density=float(hm[b]), dead=not ok, npp=self.npp))
        return out


def run(args):
    cells, counts, kw, settle, K = args
    o = Slot(cells, counts, sm=kw["sm"], prec=kw["prec"]).slot()
    return [((math.log(r["gain"]) if r["gain"] > 0 else -9.0) if not r["dead"] else -9.0, r["speed"] if not r["dead"] else 0.6, r["density"] if not r["dead"] else 0.0, dict(r, turn=0.0)) for r in o]


S.run = run                                                                            # improve() of e1c_slope.py calls it through its own module; every worker process runs this line too


def test():
    t0 = time.time()
    c = json.load(open(os.path.join(HERE, "cells_final.json"), encoding="utf-8"))
    cells = [dict(c["loaded"], tau=TAU), dict(CELL_W, tau=TAU), dict(RUN_B, tau=TAU)]
    for n in (42, 63):
        a = slot2(cells, (1.0,), n=n, sm=0.05, load=1.0, tend=TEND, law="G")
        b = Slot(cells, [counts_of(q["len"], n) for q in cells], sm=0.05).slot()
        for nm, x, y in zip(("loaded law-G cell", "cell W", "run B"), a, b):
            print("%-18s %d cells: ghalf.py %.4f / %.4f, speed %.4f, density %.3f | here %.4f / %.4f, speed %.4f, density %.3f | %d steps per period, %.0f s" % (nm, n, x[0]["gain"], x[0]["worst"], x[0]["speed"], x[0]["hmin"], y["gain"], y["worst"], y["speed"], y["density"], y["npp"], time.time() - t0), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        test()
        sys.exit()
    opt = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    out, kinds = sys.argv[1], sys.argv[2].split(",")
    o = dict(rounds=int(opt.get("rounds", 24)), ulim=float(opt.get("ulim", 0.36)), hlim=float(opt.get("hlim", 0.30)), tps=float(opt.get("tps", 0.85)), n=int(opt.get("n", 42)), wired=0, minutes=float(opt.get("minutes", 12)), dmin=float(opt.get("dmin", 5)),
             Rc=RC, sm=float(opt.get("sm", 0.05)), prec=opt.get("prec", "f8"), settle=0, K=0)
    rng, t0 = np.random.default_rng(int(opt.get("seed", 1))), time.time()
    KK, X = [], []
    old = []
    for f in opt.get("from", "e1c_L85c.json,e1c_L85b.json").split(","):
        d = json.load(open(os.path.join(HERE, f), encoding="utf-8"))
        old += [(b.get("kind", b.get("island", b.get("electrode", ""))), b["cell"]) for b in d["best"]]
    for k in kinds:
        s = spec(k, 0)
        st = int(opt.get("starts", 2))
        same = [c for kk, c in old if kk == k] or [c for kk, c in old if kk.split("+")[0] == s["el"][0]] or [old[0][1]]
        xs = [encode(s, c, o["dmin"]) for c in same[:st]]
        while len(xs) < st:
            xs.append(encode(s, same[0], o["dmin"]) + 0.05 * rng.standard_normal(s["n"]))
        for x in xs:
            x[:7] = np.clip(x[:7], 0.0, 1.0)
            KK.append(k), X.append(x)
    half = [list(range(0, len(KK), 2)), list(range(1, len(KK), 2))]
    jobs = [("w%d" % i, [KK[j] for j in h], [X[j] for j in h], o) for i, h in enumerate(half) if h]
    print("%d starts: %s" % (len(KK), ", ".join(KK)), flush=True)
    with ProcessPoolExecutor(2) as pool:
        res = list(pool.map(improve, jobs))
    best = sorted([b for r in res for b in r["best"]], key=lambda b: -(b["rate"] - 15 * max(0, b["speed"] - o["ulim"]) - 4 * max(0, o["hlim"] - b["density"])))
    for b in best:
        b["gain"] = math.exp(b["rate"])
    dump(dict(tag=out, options=o, kinds=kinds, seconds=time.time() - t0, best=best, histories=[r["history"] for r in res]), "e1c_slopeload_%s.json" % out)
    for b in best:
        c = b["cell"]
        print("%-10s gain %.3f, worst phase %.2f, speed %.3f, density %.2f | stack %s, half lengths %s, lev %s, %s" % (b["kind"], b["gain"], b["record"]["worst"], b["speed"], b["density"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), {k: round(v, 2) for k, v in c["lev"].items()},
              " ".join("%s %.3f@%.0f" % (p[0], p[2], p[3]) for p in c["pump"])), flush=True)
    print("%.0f s" % (time.time() - t0))
