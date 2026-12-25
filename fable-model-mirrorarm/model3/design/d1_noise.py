# -*- coding: utf-8 -*-
"""d1_noise.py (lane C, round 3): pairs of 17 slots (order of Part VI's Appendix C, rows A and B) with the thermal noise of plan 2's 1.4 for A85S and A85 at given clocks, both friction times in one batch, read by the ladder read of PLAN3 1.1.
usage: d1_noise.py <out stem> <cells> <pairs per case> <noise scale> <seed> <case> [<case> ...]     case = A85S:<friction>:<clock> or A85:<friction>:<clock>
Each case has one noise-free pair and the given number of pairs with noise.  Saves the reads of every row at three read ends."""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core3 import *            # noqa
from core3 import run3, ladder, theta_of, A85, A85S, TAUS
import rules
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "1")))
RE = (38.864, 42.864, 46.864)

if __name__ == "__main__":
    stem, N, np_, sc, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    cases = []
    for c in sys.argv[6:]:
        n, ps, A = c.split(":")
        cases.append((n, float(ps), float(A)))
    rows, th = [], []
    for n, ps, A in cases:
        d = dict(A85S if n == "A85S" else A85, A=A, tau=TAUS[ps])
        for k in range(1 + np_):
            for w in (0, 1):
                rows.append(rules.rows_of(d, w))
                th.append(theta_of(sc if k else 0.0))
    o = run3(rows, N=N, nslot=17, reads=RE, dtype=torch.float32, theta=np.array(th), seed=seed, hold=2, every=4, log=10000)
    level, res, per = rules.AB.sum(1), [], 2 * (1 + np_)
    for i, (n, ps, A) in enumerate(cases):
        s = slice(i * per, (i + 1) * per)
        Z = (o["Zs"] if n == "A85S" else o["Z"])[s]
        V = Z[0::2, 1:] + Z[1::2, 1:]
        rec = dict(arm=n, friction_ps=ps, clock=A, cells_per_half=N, noise_scale=sc, pairs=np_, rows_lost=int(np.isfinite(o["dead"][s]).sum()), speed_noise_free=float(o["umax"][s][:2].max()), density_min_noise_free=float(o["hmin"][s][:2].min()),
                   speed_with_noise=float(o["umax"][s][2:].max()), density_min_with_noise=float(o["hmin"][s][2:].min()), read_ends=[])
        for j, r in enumerate(RE):
            L = ladder(V[0, :, j], level)
            v = (V[1:, :, j] * np.exp(-1j * L["theta"])).real
            sp = float(np.sqrt(np.nanmean((v - L["v"][None]) ** 2)))
            dec = (v[..., None] > L["c"]).sum(-1)
            rec["read_ends"].append(dict(read_end=r, theta_deg=float(np.degrees(L["theta"])), margins=[float(x) for x in L["m"]], spread=sp, F=[float(x / sp) for x in L["m"]], F_min=float(L["m"].min() / sp), wrong_level=int((dec != level).sum()), slots=int(v.size)))
            e = rec["read_ends"][-1]
            print("%-4s %.2f ps clock %.3f noise %g read end %.1f: margins %s spread %.5f F %s wrong levels %d of %d" % (n, ps, A, sc, r, " ".join("%.4f" % x for x in e["margins"]), sp, " ".join("%.2f" % x for x in e["F"]), e["wrong_level"], e["slots"]), flush=True)
        print("     rows lost %d; speed %.3f (noise-free %.3f), lowest density %.3f (%.3f)" % (rec["rows_lost"], rec["speed_with_noise"], rec["speed_noise_free"], rec["density_min_with_noise"], rec["density_min_noise_free"]), flush=True)
        res.append(rec)
    np.savez_compressed(stem + ".npz", Z=o["Z"].astype(np.complex64), Zs=o["Zs"].astype(np.complex64), umax=o["umax"], hmin=o["hmin"], dead=o["dead"], theta=np.array(th))
    json.dump(dict(made_by="d1_noise.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), argv=sys.argv[1:], noise_held_over_steps=2, steps_per_period=o["npp"], seconds=o["seconds"], results=res), open(stem + ".json", "w", encoding="utf-8"), indent=1)
    print("%d rows, %d steps per period, %.0f s, done %s" % (len(rows), o["npp"], o["seconds"], time.strftime("%H:%M:%S")))
