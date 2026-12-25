# -*- coding: utf-8 -*-
"""opt2.py (lane C, round 2): search for a mirrored arm under law G with the contact of PLAN2 1.2 and the edges of 1.3.
Measure: D / noise at the largest admissible clock.  D = wave for unequal bits after a change of the bit (rows of two slots, 0 then 1 and 1 then 0), noise = linear noise of the read with the smoothing, root mean square of the two bits, W = 1 um.
Admissible: largest speed at most 0.36, lowest density at least 0.45 over both slots.  Every design is run at two clocks around the last best one; the largest admissible clock comes from straight lines through the two.
CMA-ES, few lines, as round 1's opt.py.   usage: opt2.py <tag> <friction ps> <gens> <pop> <cells> <seed> [json of start / bounds / fix]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core2 import *            # noqa
from core2 import switch, arm
from lin2 import Lin, held
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
HERE = os.path.dirname(os.path.abspath(__file__))
tag, ps, gens, lam, N, seed = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
cfg = json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}
tau = TAU if abs(ps - 0.85) < 1e-9 else 1.6169 if abs(ps - 0.40) < 1e-9 else ps / F0
names = ["a", "g", "o", "lc", "i0", "i1", "o0", "o1"]
LO = dict(a=80, g=40, o=50, lc=50, i0=-0.30, i1=-0.30, o0=-0.30, o1=-0.30)
HI = dict(a=360, g=170, o=260, lc=400, i0=1.0, i1=1.0, o0=1.0, o1=1.0)
SC = dict(a=25, g=20, o=20, lc=40, i0=0.15, i1=0.15, o0=0.15, o1=0.15)
start = dict(a=255, g=50, o=110, lc=250, i0=-0.30, i1=0.9, o0=0.9, o1=0.05)
start.update(cfg.get("start", {}))
LO.update(cfg.get("lo", {}))
HI.update(cfg.get("hi", {}))
UL, HL = 0.36, 0.45


def noise(d, cells=60, X=8.0):
    v = [Lin(held(d, b), cells, tau=tau).noise((15.0,), X)[0] for b in (0, 1)]
    return math.sqrt((v[0] ** 2 + v[1] ** 2) / 2)


def evaluate(ds, A0, N, dtype=torch.float32, w=0.14, start_t=0.0):
    """ds: designs; two clocks each around A0 [design]"""
    A = np.stack([A0 * (1 - w), A0 * (1 + w)])
    q = switch([dict(d, A=float(a)) for c in range(2) for d, a in zip(ds, A[c])], N=N, law="G", tau=tau, dtype=dtype, start=start_t)
    n = len(ds)
    D, u, h = [q[k].reshape(2, n, -1) for k in ("D", "u", "h")]
    D, u, h = D[:, :, 1], u[:, :, 0], h[:, :, 0]
    out = []
    for i, d in enumerate(ds):
        if not np.isfinite(D[:, i]).all():
            out.append(None)
            continue
        sl = lambda v: (v[1, i] - v[0, i]) / (A[1, i] - A[0, i])
        Au = A[1, i] + (UL - u[1, i]) / max(sl(u), 1e-3)
        Ah = A[1, i] + (HL - h[1, i]) / min(sl(h), -1e-3)
        As = min(Au, Ah)
        lim = "speed" if Au < Ah else "density"
        Ac = float(np.clip(As, A[0, i] * 0.75, A[1, i] * 1.25))               # not far outside the two clocks
        Dc = D[1, i] + sl(D) * (Ac - A[1, i])
        if Ac > A[1, i]:                                                        # D saturates: half of the slope outside
            Dc = D[1, i] + 0.6 * sl(D) * (Ac - A[1, i])
        if As < A[0, i] * 0.75:
            Dc = -1.0
        s = noise(d)
        out.append(dict(clock=Ac, D=float(Dc), noise=s, score=float(Dc / s), limit=lim, D2=D[:, i].tolist(), u2=u[:, i].tolist(), h2=h[:, i].tolist(), A2=A[:, i].tolist()))
    return out


def design(x):
    p = dict(zip(names, x))
    return arm(len_=(p["a"], p["g"], p["o"]), lc=min(p["lc"], 2 * p["a"]), Si=(p["i0"], p["i1"]), So=(p["o0"], p["o1"]))


if __name__ == "__main__":
    n = len(names)
    lo, hi, sc = [np.array([D[k] for k in names], float) for D in (LO, HI, SC)]
    m = np.array([start[k] for k in names], float)
    rng = np.random.default_rng(seed)
    mu = lam // 2
    w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
    w /= w.sum()
    mueff = 1 / (w ** 2).sum()
    cc, cs = (4 + mueff / n) / (n + 4 + 2 * mueff / n), (mueff + 2) / (n + mueff + 5)
    c1 = 2 / ((n + 1.3) ** 2 + mueff)
    cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff))
    damps = 1 + 2 * max(0, np.sqrt((mueff - 1) / (n + 1)) - 1) + cs
    pcv, psv, C, sig = np.zeros(n), np.zeros(n), np.eye(n), cfg.get("sig", 0.6)
    chiN = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n ** 2))
    A0 = cfg.get("A0", 0.19)
    best, hist, t0 = None, open(os.path.join(HERE, "opt2_%s.jsonl" % tag), "w"), time.time()
    for g in range(gens):
        D2, Bm = np.linalg.eigh(C)
        D2 = np.sqrt(np.maximum(D2, 1e-14))
        y = (Bm * D2) @ rng.standard_normal((n, lam))
        x = m[:, None] + sig * sc[:, None] * y
        xr = np.clip(x, lo[:, None], hi[:, None])
        pen = (((x - xr) / sc[:, None]) ** 2).sum(0)
        ds = [design(xr[:, i]) for i in range(lam)]
        r = evaluate(ds, np.full(lam, A0), N)
        f = np.full(lam, -1e3)
        for i, q in enumerate(r):
            if q is None:
                continue
            f[i] = q["score"] - 2 * pen[i]
            hist.write(json.dumps(dict(gen=g, x=[round(float(v), 3) for v in xr[:, i]], **q)) + "\n")
            if best is None or q["score"] > best[1]["score"]:
                best = (xr[:, i].copy(), q)
        hist.flush()
        od = np.argsort(-f)
        ok = [r[i]["clock"] for i in od[:mu] if r[i] is not None]
        A0 = float(np.clip(np.median(ok) / 1.05, 0.08, 0.5)) if ok else A0
        ys = y[:, od[:mu]]
        yw = ys @ w
        m = m + sig * sc * yw
        psv = (1 - cs) * psv + np.sqrt(cs * (2 - cs) * mueff) * (Bm @ ((Bm.T @ yw) / D2))
        hs = np.linalg.norm(psv) / np.sqrt(1 - (1 - cs) ** (2 * (g + 1))) / chiN < 1.4 + 2 / (n + 1)
        pcv = (1 - cc) * pcv + hs * np.sqrt(cc * (2 - cc) * mueff) * yw
        C = (1 - c1 - cmu) * C + c1 * (np.outer(pcv, pcv) + (1 - hs) * cc * (2 - cc) * C) + cmu * (ys * w) @ ys.T
        sig *= np.exp((cs / damps) * (np.linalg.norm(psv) / chiN - 1))
        q = r[od[0]]
        print("%s gen %2d sigma %.2f %.0f s | mean %s | best of it %.1f (clock %.3f, D %.3f, noise %.5f, %s) | best so far %.1f at %s clock %.3f D %.3f %s" % (
            tag, g + 1, sig, time.time() - t0, " ".join("%s %.4g" % (k, v) for k, v in zip(names, np.clip(m, lo, hi))), q["score"], q["clock"], q["D"], q["noise"], q["limit"], best[1]["score"], " ".join("%.4g" % v for v in best[0]), best[1]["clock"], best[1]["D"], best[1]["limit"]), flush=True)
    json.dump(dict(tag=tag, friction_ps=ps, cells=N, mean=dict(zip(names, np.clip(m, lo, hi).tolist())), best=dict(x=dict(zip(names, best[0].tolist())), **best[1]), seconds=time.time() - t0), open(os.path.join(HERE, "opt2_%s.json" % tag), "w"), indent=1)
    print("done", time.strftime("%H:%M:%S"))
