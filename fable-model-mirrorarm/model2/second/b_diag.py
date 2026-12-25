# -*- coding: utf-8 -*-
"""Stage B, check of B2: is the pumped state steady, and if not, what disturbs it?

From rest, the pump comes on over 20 carrier periods; then it stays, nothing is taken out and nothing is multiplied.  After every half carrier period (one pump period) the state X_k is kept.
d_k = X_(k+1) - X_k is zero for a state that repeats itself with the pump.  Per half period: size of d (largest density change), where it is along the cell, and the ratio r = <d_(k+1), d_k> / <d_k, d_k>
(-1: changes its sign from pump period to pump period, like a 1-THz wave; +1: drifts; between: something else).  And per carrier period the 1-, 3- and 5-THz phasors of the read cell at the drain.
usage (through with_gpu.py):  b_diag.py run <name> ...      names: see SETS
without the card:             b_diag.py show <name> ..."""
import math, os, sys, time

import numpy as np

from b_tools import C, HERE, Periods, RAWB
import b_pump as P

PS = (0.16, 0.20, 0.24, 0.26, 0.28, 0.30)
SETS = {}                                                                       # name: (law, end, wid, R, tau, cells, pumps, periods after the pump is on, start wave)
for L in "MG":
    for n_ in (240, 480):
        SETS["%s_%d" % (L, n_)] = (L, "density", 0.0, 0.0, "85", n_, PS, 60, 0.0)
        SETS["%s_c%d" % (L, n_)] = (L, "control", 0.0, 0.0, "85", n_, PS, 60, 0.0)
SETS["G_960"] = ("G", "density", 0.0, 0.0, "85", 960, (0.24, 0.28), 30, 0.0)
SETS["G_c960"] = ("G", "control", 0.0, 0.0, "85", 960, (0.24, 0.28), 30, 0.0)
for n_ in (240, 480):
    SETS["M20_%d" % n_] = ("M", "density", 0.0, 20.0, "85", n_, (0.24, 0.26, 0.27, 0.28, 0.30, 0.32), 60, 0.0)
    SETS["M40_%d" % n_] = ("M", "density", 0.0, 0.0, "40", n_, (0.24, 0.26, 0.27, 0.28, 0.30, 0.32), 60, 0.0)


def harmonic(o, j, key="yr_mean"):
    t, f = C.mean_time(o["t"], o["dt"], False, j); return 2j * (o[key] * np.exp(-1j * j * C.W0 * t)[:, None]).mean(0) / f


def go(name):
    law, end, wid, R, tau, cells, ps, after, seed = SETS[name]; g = P.geometry(cells, 10); n = g.n; m = P.M_ * cells // 240; N = len(ps); cases = [P.case(p, R, tau) for p in ps]; kw = dict(ctl=int(end == "control"), wid=wid); tic = time.time()
    r = P.rows(cases, law, "slow"); s = C.Tables(g, r, m).first(); s[:, 0, :n] += seed * np.sin(0.5 * math.pi * g.x / (n * g.dx)); k = Periods(g, r, m, state=s, **kw); o = k.run(2 * P.SLOW + 2); X = k.get(); on = C.lost_at(o); k.close()
    k = Periods(g, P.rows(cases, law, "on"), m, state=X, **kw); K = 2 * after; last = 14; D, ratio, where, um = np.zeros((K, N)), np.zeros((K, N)), np.zeros((K, N)), np.zeros((K, N)); H = np.zeros((after, N, 3), complex); d0 = None; keep = []; rec = []
    for i in range(K):
        o = k.run(1); Y = k.get(); d = (Y - X)[:, 0, :n]; a = np.abs(d); D[i], where[i] = a.max(1), g.x[a.argmax(1)] * C.LU; um[i] = o["umax"].max(0)
        with np.errstate(all="ignore"):
            ratio[i] = np.nan if d0 is None else (d * d0).sum(1) / (d0 * d0).sum(1)
        d0, X = d, Y; rec.append(o)
        if i % 2 == 1:
            z = dict(t=np.concatenate([rec[-2]["t"], rec[-1]["t"] + m * k.k.dt]), dt=k.k.dt, yr_mean=np.concatenate([rec[-2]["yr_mean"], rec[-1]["yr_mean"]])); H[i // 2] = np.stack([harmonic(z, j) for j in (1, 3, 5)], 1); rec = []
        if i >= K - last:
            keep.append(Y.copy())
    k.close(); np.savez(os.path.join(RAWB, "b2diag_%s.npz" % name), law=law, end=end, wid=wid, R=R, tau=tau, cells=n, m=m, p=ps, D=D, ratio=ratio, where=where, umax=um, H=H, states=np.array(keep), x=g.x, on_lost=on, finished=time.strftime("%Y-%m-%d %H:%M:%S")); C.log("diag %s: %d rows on %d cells, %.0f s" % (name, N, n, time.time() - tic))


def show(name):
    d = dict(np.load(os.path.join(RAWB, "b2diag_%s.npz" % name))); D = d["D"]; K = len(D); at = [k for k in (1, 11, 21, 41, 61, 81, 101, K - 1) if k < K]
    print("\n### %s: law %s, %s, R %g, 0.%s ps, %d cells; finished %s\n\n| p | change from one pump period to the next (largest density change) after %s pump periods | its growth per ps (last third) | ratio r of two following changes | where the change is largest (nm from the source) | 1-, 3-, 5-THz phasor at the drain, last period | largest speed | lost while the pump came on |\n|---|---|---|---|---|---|---|---|" % (name, d["law"], d["end"], d["R"], d["tau"], d["cells"], d["finished"], ", ".join(str(a + 1) for a in at)))
    for i, p in enumerate(d["p"]):
        q = slice(2 * K // 3, K); ok = np.isfinite(D[q, i]).all() and (D[q, i] > 0).all(); rate = 2 * np.polyfit(np.arange(K)[q], np.log(D[q, i]), 1)[0] if ok else np.nan
        print("| %g | %s | %+.3f | %s | %s | %s | %.3f | %s |" % (p, ", ".join("%.1e" % D[a, i] for a in at), rate, ", ".join("%+.2f" % v for v in d["ratio"][-4:, i]), ", ".join("%.0f" % v for v in d["where"][-4:, i]), ", ".join("%.4f" % abs(v) for v in d["H"][-1, i]), d["umax"][-4:, i].max(), "no" if not np.isfinite(d["on_lost"][i]) else "at %.0f" % d["on_lost"][i]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    for t in a[1:]:
        dict(run=go, show=show)[a[0]](t)
