# -*- coding: utf-8 -*-
"""d2_tables.py (lane C, round 3): held answers of the arm A85 at 41 levels lambda = 0, 0.025 ... 1 for the three widths of PLAN3 2.4 (1, 1.2088 and 0.7912 W0), noise-free, third slot, and the answers in the slot after a change of the level:
20 random changes (levels taken from the 41 values, so that the held value is in the table) per width.  One friction time per call.
usage: d2_tables.py <out stem> <friction ps> <cells> [strip]        strip: arm A85S at the clock given as 5th argument, width 1.2088 and 0.7912 and 1"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, width, with_lam, A85, A85S, TAUS, NOM
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
RE = (38.864, 42.864, 46.864)
LAM = np.round(np.arange(41) * 0.025, 6)
WID = (1.0, 1.2088, 0.7912)

if __name__ == "__main__":
    stem, ps, N = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
    strip = len(sys.argv) > 4 and sys.argv[4] == "strip"
    d = dict(A85S, A=float(sys.argv[5])) if strip else dict(A85, A=NOM[ps])
    rng = np.random.default_rng(20261224 + int(round(100 * ps)))
    rows, what = [], []
    for W in WID:
        a = width(d, W)
        for l in LAM:
            rows.append(with_lam(a, l))
            what.append(("held", W, float(l), float(l)))
        k = 0
        while k < 20:
            i, j = rng.integers(0, 41, 2)
            if i == j:
                continue
            rows.append(with_lam(a, [LAM[i], LAM[i], LAM[j]]))
            what.append(("change", W, float(LAM[i]), float(LAM[j])))
            k += 1
    o = run3(rows, N=N, nslot=3, read_slots=(2,), reads=RE, tau=TAUS[ps], dtype=torch.float32, every=2, log=5000)
    Z = (o["Zs"] if strip else o["Z"])[:, 0]
    np.savez_compressed(stem + ".npz", Z=Z, kind=[w[0] for w in what], W=[w[1] for w in what], lam0=[w[2] for w in what], lam=[w[3] for w in what], umax=o["umax"], hmin=o["hmin"], reads=RE, clock=d["A"], ps=ps, N=N, strip=strip)
    for W in WID:
        q = [i for i, w in enumerate(what) if w[0] == "held" and w[1] == W]
        z = Z[q, 1]
        M, th = abs(z[-1] - z[0]) / 2, np.angle(z[-1] - z[0])
        u = ((z - (z[0] + z[-1]) / 2) * np.exp(-1j * th)).real / M
        q2 = [i for i, w in enumerate(what) if w[0] == "change" and w[1] == W]
        dz = np.array([Z[i, 1] - z[int(round(what[i][3] / 0.025))] for i in q2])
        print("%s %.2f ps W %.4f, %d cells: P0 %+.5f %+.5fi P1 %+.5f %+.5fi theta %.2f deg M %.5f; u rises everywhere %s; u at lambda 0.25 0.5 0.75: %.4f %.4f %.4f; speed at most %.4f density at least %.4f; after a change of level: largest |y - held| %.5f, rms along the axis %.5f of M" % (
            "strip" if strip else "wall ", ps, W, N, z[0].real, z[0].imag, z[-1].real, z[-1].imag, np.degrees(th), M, bool((np.diff(u) > 0).all()), u[10], u[20], u[30], o["umax"][q].max(), o["hmin"][q].min(), np.abs(dz).max(), np.sqrt(((dz * np.exp(-1j * th)).real ** 2).mean()) / M), flush=True)
    print("%d rows, %d steps per period, %.0f s, done %s" % (len(rows), o["npp"], o["seconds"], time.strftime("%H:%M:%S")))
