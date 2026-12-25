# -*- coding: utf-8 -*-
"""E1(c): search for a closed mirrored cell with a far top gate that amplifies the odd wave under law G (second program as the judge, 10-nm edges).
Free: three lengths (20 to 450 nm at 1 THz), the stack (every gate at least 5 nm from the sheet: top gate 5 to 80, S gates 5 to 15, further depth of the metal under the gap 2 to 120 nm), the uniform rest density (0.6 to 2.2), optionally levels on Si and So,
      and one to three 2-THz voltages (Si, So, T) with their phases.
Score:  mode rate:  growth rate per carrier period of a small odd wave under the steady pump (two grids, the worse counts), minus 0.5 x spread
        mode load:  voltage of the wire at the end per input voltage in one slot (its own outer S gate as the load behind 57.2 ohm um), read end 38.864
        minus 20 x (largest speed of the whole run - ulim), minus 5 x (0.30 - lowest density).
As e1c_search2.py, with the series resistance between the sheet and the wire of the load as an option (Rc=57.2 ohm um).
E1(a), addition: as e1c_search3.py, for a mirrored cell whose middle is held through R ohm um (hold=57.2; one contact for both halves, the odd wave passes the middle freely) or has a side contact of the plan's 1.2 (gc=<conductance per unit area in model units> lc=<length, nm>); every S gate at least dmin nm from the sheet.
usage: e1c_search4.py <tag> <mode rate|load> <friction ps> <generations> <seed> <population> <island> [...] [ulim=0.36] [f=1.0] [law=G] [start=<file>] [sig=0.15] [minutes=40] [Rc=57.2] [hold=57.2] [gc= lc=] [from=part5]
island: electrodes joined by +, with 'lev' for free levels on Si and So, for example  Si  So  Si+So  Si+So+T:lev ;  a number after # makes a second island of the same kind"""
from gtools import *

np.seterr(all="ignore")


class Cma:
    """evolution strategy with covariance adaptation (own class of round 1, search2.py)"""

    def __init__(self, n, lam, x0, sig, rng):
        self.n, self.lam, self.m, self.sig, self.rng = n, lam, x0.copy(), sig, rng
        mu = lam // 2
        w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
        self.w, self.mu = w / w.sum(), mu
        self.me = 1 / (self.w ** 2).sum()
        self.cs, self.ds = (self.me + 2) / (n + self.me + 5), 1 + 2 * max(0, math.sqrt((self.me - 1) / (n + 1)) - 1) + (self.me + 2) / (n + self.me + 5)
        self.cc = (4 + self.me / n) / (n + 4 + 2 * self.me / n)
        self.c1 = 2 / ((n + 1.3) ** 2 + self.me)
        self.cm = min(1 - self.c1, 2 * (self.me - 2 + 1 / self.me) / ((n + 2) ** 2 + self.me))
        self.ps, self.pc, self.C, self.g = np.zeros(n), np.zeros(n), np.eye(n), 0
        self.chi = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))

    def ask(self):
        d, B = np.linalg.eigh(self.C)
        self.B, self.d = B, np.sqrt(np.maximum(d, 1e-14))
        self.y = (self.rng.standard_normal((self.lam, self.n)) * self.d) @ B.T
        return self.m + self.sig * self.y

    def tell(self, f):
        o = np.argsort(-f)[:self.mu]
        yw = self.w @ self.y[o]
        self.m = self.m + self.sig * yw
        self.g += 1
        self.ps = (1 - self.cs) * self.ps + math.sqrt(self.cs * (2 - self.cs) * self.me) * self.B @ ((self.B.T @ yw) / self.d)
        hs = np.linalg.norm(self.ps) / math.sqrt(1 - (1 - self.cs) ** (2 * self.g)) < (1.4 + 2 / (self.n + 1)) * self.chi
        self.pc = (1 - self.cc) * self.pc + hs * math.sqrt(self.cc * (2 - self.cc) * self.me) * yw
        self.C = (1 - self.c1 - self.cm) * self.C + self.c1 * (np.outer(self.pc, self.pc) + (1 - hs) * self.cc * (2 - self.cc) * self.C) + self.cm * (self.y[o].T * self.w) @ self.y[o]
        self.sig = min(0.5, self.sig * math.exp((self.cs / self.ds) * (np.linalg.norm(self.ps) / self.chi - 1)))


def fold(v):
    return np.abs((np.asarray(v) + 1) % 2 - 1)


LO = np.log([20.0, 20.0, 20.0, 5.0, 5.0, 2.0, 0.6])
HI = np.log([450.0, 450.0, 450.0, 80.0, 15.0, 120.0, 2.2])


def spec(isl):
    a = isl.split("#")[0].split(":")
    el = a[0].split("+")
    lev = "lev" in a[1:]
    return dict(name=isl, el=el, lev=lev, n=7 + (2 if lev else 0) + 2 * len(el) - 1)      # the first voltage has phase 0


MIDDLE = {}                                                                            # row keys of the contact in the middle


def decode(s, x, tau, fb):
    v = np.exp(LO + (HI - LO) * fold(x[:7]))
    i = 7
    lev = {"T": float(v[6] - 1)}
    if s["lev"]:
        lev["Si"], lev["So"] = [float(q) for q in 1.4 * (fold(x[i:i + 2]) - 0.5)]
        i += 2
        lo = min(v[6] + lev["Si"], v[6] + lev["So"])
        if lo < 0.45:
            for k in ("Si", "So"):
                lev[k] = max(lev[k], 0.45 - v[6])
    pump = [(s["el"][0], 2, float(fold(x[i])), 0.0)]
    i += 1
    for e in s["el"][1:]:
        a, b = x[i] - 0.5, x[i + 1] - 0.5
        i += 2
        pump.append((e, 2, float(min(1.0, math.hypot(a, b))), float(math.degrees(math.atan2(b, a))) % 360.0))
    return dict(stack=tuple(float(q) for q in v[3:6]), len=tuple(float(q) / fb for q in v[:3]), lev=lev, tau=tau, pump=pump, **MIDDLE)


def encode(s, cell, fb):
    ln, st = np.array(cell["len"]) * fb, np.array(cell["stack"])
    x = list((np.log(np.r_[ln, st, 1 + cell["lev"].get("T", 0.0)]) - LO) / (HI - LO))
    if s["lev"]:
        x += [cell["lev"].get("Si", 0.0) / 1.4 + 0.5, cell["lev"].get("So", 0.0) / 1.4 + 0.5]
    d = {e: (a, ph) for e, _, a, ph in cell["pump"]}
    turn = d.get(s["el"][0], (0, 0))[1]
    x.append(d.get(s["el"][0], (0.05, 0))[0])
    for e in s["el"][1:]:
        a, ph = d.get(e, (0.03, 0.0))
        x += [0.5 + a * math.cos(math.radians(ph - turn)), 0.5 + a * math.sin(math.radians(ph - turn))]
    return np.clip(np.array(x), 0.02, 0.98) if False else np.array(x)


POOL = None                                                                            # two worker processes (one job, two cores)


def judge(cells, mode, n, sm, fb, law, prec="f4", dtf=1.5, nper=11, last=3, Rc=57.2):
    if POOL is not None and len(cells) >= 8:                                           # rows sorted by the time step that they need, in batches for the two workers
        need = N.Half([row_of(c) for c in cells], n=n, sm=sm, f0=F0 * fb, dt_factor=dtf, law=law).npp_rows
        o, r = np.argsort(-need), [None] * len(cells)
        parts = np.array_split(o, 4 if len(cells) >= 240 else 2)                       # few large batches: small arrays cost nearly as much time as large ones
        for part, fu in [(p, POOL.submit(judge, [cells[i] for i in p], mode, n, sm, fb, law, prec, dtf, nper, last, Rc)) for p in parts]:
            for i, q in zip(part, fu.result()):
                r[i] = q
        return r
    if mode == "rate":
        return grow2([row_of(c) for c in cells], nper=nper, last=last, ramp=4.0, dt_factor=dtf, f0=F0 * fb, block=256, n=n, prec=prec, sm=sm, law=law)
    o = []
    for r in slot2(cells, (1.0,), n=n, sm=sm, load=1.0 if mode == "load" else 0.0, Rc=Rc, law=law, prec=prec, dt_factor=dtf):
        o.append(dict(r[0], rate=r[0]["gain"], spread=0.0, urun=r[0]["speed"], hminrun=r[0]["hmin"]))
    return o

HARD = 1.0                                                                             # factor on the penalties (4 in mode load: under law G no speed can pass 0.429, so a weak penalty lets the search sit at the Fermi velocity)


def score(r, ulim, hlim=0.30):
    if r["dead"] or not np.isfinite(r["rate"]) or r["rate"] > 50:
        return -30.0
    return r["rate"] - 0.5 * r["spread"] - HARD * (20 * max(0.0, r["urun"] - ulim) + 5 * max(0.0, hlim - r["hminrun"]))


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    POOL = ProcessPoolExecutor(2)
    tag, mode, tps, GEN, seed, lam = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    opt = dict(a.split("=") for a in sys.argv[7:] if "=" in a)
    isl = [spec(a) for a in sys.argv[7:] if "=" not in a]
    ulim, fb, law, minutes = float(opt.get("ulim", 0.36)), float(opt.get("f", 1.0)), opt.get("law", "G"), float(opt.get("minutes", 40))
    tau, rng, tic = TAU * tps / 0.85, np.random.default_rng(seed), time.time()
    HARD = 1.0 if mode == "rate" else 6.0
    RC = float(opt.get("Rc", 57.2))
    if "hold" in opt:
        MIDDLE["hold"] = float(opt["hold"])
    if "gc" in opt:
        MIDDLE.update(gc=float(opt["gc"]), lc=float(opt["lc"]))
    n1, n2 = (42, 60)
    es, best = [], []
    old = json.load(open(os.path.join(HERE, opt["start"]))) if "start" in opt else None
    for j, s in enumerate(isl):
        x0, sig = rng.uniform(0.2, 0.8, s["n"]), float(opt.get("sig", 0.18))
        if "#" not in s["name"]:                                                       # first island of a kind starts at run B's cell (or the given file), the others at random
            seedcell = dict(RUN_B, pump=[(e, 2, 0.30 if e in ("Si", "So") else 0.05, 0.0) for e in s["el"]])
            if opt.get("from") == "part5":
                seedcell = dict(stack=(5.5, 5.5, 5.5), len=PART5, lev={"T": 0.05}, pump=[(e, 2, {"Si": 0.35, "So": 0.35}.get(e, 0.05), {"Si": 0.0, "So": 180.0}.get(e, 0.0)) for e in s["el"]])
            if old:
                o = [b for b in old["best"] if b["island"] == s["name"]]
                seedcell = o[0]["cell"] if o else old["best"][0]["cell"]
            x0 = encode(s, seedcell, fb if old else 1.0)
            sig = min(sig, 0.12)
        es.append(Cma(s["n"], lam, x0, sig, rng))
        best.append(dict(island=s["name"], score=-99.0))
    hist = []
    for g in range(GEN):
        X = [e.ask() for e in es]
        cells = [decode(s, x, tau, fb) for s, xs in zip(isl, X) for x in xs]
        o = judge(cells, mode, n1, 0.2, fb, law, Rc=RC)
        f = np.array([score(r, ulim) for r in o])
        ii = np.argsort(-f)[:len(cells) // 3]                                          # the best third once more on a finer grid with a quarter of the smoothing; the worse counts
        for i, r in zip(ii, judge([cells[i] for i in ii], mode, n2, 0.05, fb, law, Rc=RC)):
            if score(r, ulim) < f[i]:
                o[i] = r
        for j, (s, e, b) in enumerate(zip(isl, es, best)):
            f = np.array([score(r, ulim) for r in o[j * lam:(j + 1) * lam]])
            e.tell(f)
            k = int(np.argmax(f))
            if f[k] > b["score"]:
                b.update(score=float(f[k]), cell=cells[j * lam + k], result=o[j * lam + k], x=[float(v) for v in X[j][k]], gen=g + 1)
        hist.append([b["score"] for b in best])
        stop = (time.time() - tic) / 60 > minutes
        if g % 5 == 0 or g == GEN - 1 or stop:
            print("gen %d, %.0f s: %s" % (g + 1, time.time() - tic, "  ".join("%s %+.3f" % (b["island"], b["score"]) for b in best)), flush=True)
            json.dump(dict(tag=tag, mode=mode, law=law, Rc=RC, middle=MIDDLE, tau_ps=tps, ulim=ulim, f_THz=fb, seed=seed, population=lam, generations=g + 1, evaluations=(g + 1) * len(cells), history=hist, best=best), open(os.path.join(HERE, "e1c_%s.json" % tag), "w"), indent=1, default=float)
        if stop:
            break
    for b in best:
        r, c = b["result"], b["cell"]
        print("%s: score %+.4f, result %+.4f, speed %.3f, density %.2f | stack %s, len %s, lev %s | %s" % (b["island"], b["score"], r["rate"], r["urun"], r["hminrun"], "/".join("%.1f" % v for v in c["stack"]), "/".join("%.0f" % v for v in c["len"]), {k: round(v, 2) for k, v in c["lev"].items()},
              " ".join("%s %.3f@%.0f" % (e, a, p) for e, _, a, p in c["pump"])))
