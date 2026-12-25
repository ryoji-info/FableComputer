# -*- coding: utf-8 -*-
"""Stage B, check of B2: WHICH disturbance is it that grows?  On the card, from the pumped states S that b_pump.py stored.

b_pump.py holds the size of the wave by its 1-THz phasor at the drain end.  If a disturbance that has little 1 THz at the drain grows faster (for example a 3-THz wave: it also changes its sign after half a
carrier period), the factors blow it up, and the row breaks or the rate jumps.  Here the size is the largest density change anywhere in the cell, of the part that changes its sign after half a carrier period:
    D = half difference of the rows S + D and S - D;  after a whole carrier period W = (D(end) - D(half a period before)) / 2, the part that changes its sign; V = (D(end) + D(half a period before)) / 2, the rest.
    Every period: record |W|, |V|, the phasors at 1, 3 and 5 THz of the read cell at the drain; then D is multiplied so that |W| = a0, and every fifth period V is taken out.
    Rate = slope of ln|W| without the factors over the last half of the periods (one period is 1 ps).
usage (through with_gpu.py):  b_shape.py run <batch>[:<a0>] ...
without the card:             b_shape.py show <batch>[:<a0>] ..."""
import math, os, sys, time

import numpy as np

from b_tools import C, HERE, Periods, RAWB
import b_pump as P

PERIODS = 60


def harmonic(o, j, key="yr_mean"):
    t, f = C.mean_time(o["t"], o["dt"], False, j); return 2j * (o[key] * np.exp(-1j * j * C.W0 * t)[:, None]).mean(0) / f


def go(tag):
    b, a0 = (tag.split(":") + ["0.005"])[:2]; a0 = float(a0); d = P.load(b); law, end, wid = str(d["law"]), str(d["end"]), float(d["wid"]); g = P.geometry(int(d["cells"]), float(d["k_edge"])); n, m = g.n, int(d["m"]); I = np.flatnonzero(~d["lost"] & (d["p"] > 0)); N = len(I); S = d["S"][I]; cases = [P.case(d["p"][i], d["R"][i], str(d["tau"][i])) for i in I]; tic = time.time()
    x = g.x / (n * g.dx); D = np.zeros((N, 3, n + 1)); D[:, 0, :n] = a0 * np.sin(0.5 * math.pi * x) + 0.2 * a0 * np.sin(1.5 * math.pi * x); D[:, 1, :n] = 0.3 * a0 * np.cos(0.5 * math.pi * x)
    put = lambda D: np.stack([S + D, S - D], 1).reshape(2 * N, 3, n + 1); diff = lambda X: 0.5 * (X.reshape(N, 2, 3, n + 1)[:, 0] - X.reshape(N, 2, 3, n + 1)[:, 1]); k = Periods(g, P.rows(cases, law, "on", 2), m, state=put(D), ctl=int(end == "control"), wid=wid)
    W, V, H, L, lnf = np.zeros((PERIODS, N)), np.zeros((PERIODS, N)), np.zeros((PERIODS, N, 3), complex), np.zeros((PERIODS, N)), np.zeros(N); shape = np.zeros((N, 3, n + 1))
    for i in range(PERIODS):
        o1 = k.run(1); A = diff(k.get()); o2 = k.run(1); B = diff(k.get()); w, v = 0.5 * (B - A), 0.5 * (B + A); W[i], V[i] = np.abs(w[:, 0, :n]).max(1), np.abs(v[:, 0, :n]).max(1)
        o = dict(t=np.concatenate([o1["t"], o2["t"] + m * k.k.dt]), dt=k.k.dt, yr_mean=np.concatenate([o1["yr_mean"], o2["yr_mean"]])); z = np.stack([harmonic(o, j) for j in (1, 3, 5)], 1).reshape(N, 2, 3); H[i] = 0.5 * (z[:, 0] - z[:, 1])
        with np.errstate(all="ignore"):
            L[i] = np.log(W[i]) + lnf; f = a0 / W[i]
        f = np.where(np.isfinite(f), f, 1.0); lnf = lnf - np.log(f); shape = w * f[:, None, None]; k.put(put(shape if i % 5 == 4 else B * f[:, None, None]))
    k.close(); f = os.path.join(RAWB, "b2shape_%s_%g.npz" % (b, a0)); np.savez(f, batch=b, law=law, end=end, wid=wid, cells=n, p=d["p"][I], R=d["R"][I], tau=d["tau"][I], a0=a0, W=W, V=V, H=H, L=L, shape=shape, x=g.x, map_rate=[np.nan if r is None else r["map"] for r in np.array(P.rates(d), dtype=object)[I]], finished=time.strftime("%Y-%m-%d %H:%M:%S")); C.log("shape %s: %d cases, %d periods, %.0f s" % (tag, N, PERIODS, time.time() - tic))


def show(tag):
    b, a0 = (tag.split(":") + ["0.005"])[:2]; d = dict(np.load(os.path.join(RAWB, "b2shape_%s_%g.npz" % (b, float(a0))))); L, W, H, V = d["L"], d["W"], d["H"], d["V"]; T = len(L); h = T // 2
    print("\n### batch %s, law %s, %s, change over %g, %d cells, largest density change %g, %d periods; finished %s\n\n| R | friction (ps) | p | rate per ps of the disturbance (periods %d to %d); scatter | rate of the table (2 x 2 map of the 1-THz phasor) | phasors at the drain at 1, 3, 5 THz over the largest density change | rest over the disturbance | nodes of its density |\n|---|---|---|---|---|---|---|---|" % (b, d["law"], d["end"], d["wid"], d["cells"], d["a0"], T, d["finished"], h + 1, T))
    for i in range(len(d["p"])):
        ok = np.isfinite(L[h:, i]).all(); q = np.polyfit(np.arange(h, T), L[h:, i], 1) if ok else (np.nan, np.nan); sc = np.abs(L[h:, i] - np.polyval(q, np.arange(h, T))).max() if ok else np.nan; s = d["shape"][i, 0, :-1]; big = np.abs(s) > 0.05 * np.abs(s).max() if np.isfinite(s).all() else np.zeros(len(s), bool); sg = np.sign(s[big])
        print("| %g | 0.%s | %g | %+.4f; %.3f | %+.4f | %s | %.0e | %d |" % (d["R"][i], d["tau"][i], d["p"][i], q[0], sc, d["map_rate"][i], ", ".join("%.3f" % (abs(H[-1, i, j]) / W[-1, i]) for j in range(3)), V[-1, i] / W[-1, i], int((sg[1:] != sg[:-1]).sum())))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    for t in a[1:]:
        dict(run=go, show=show)[a[0]](t)
