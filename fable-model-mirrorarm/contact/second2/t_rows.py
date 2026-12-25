# -*- coding: utf-8 -*-
"""Two tests of finished rows with noise.
    python t_rows.py cpu       runs ten rows of the plan (17 slots, switching bits, thermal noise, all kinds of contact) on the PROCESSOR with the reference engine (engine2.Ref2) -> raw/cpu_rows.json
    python t_rows.py compare   those rows against the same rows from the graphics card with the faster engine (rows/*.json)
    python t_rows.py stored    the rows without a contact in rows/*.json against the package's own rows with the same seeds and the density kept at the source end (control/source_rows/second.json, second_next.json)
Subagent "second2", 23 December 2026 (Claude Opus 5.6)."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drive2 as D2

PICK = [("N_65_law0.5", 0.400, 1, "A"), ("N_65_law0.5", 0.400, 1, "B"), ("D_65_law0.5", 0.260, 1, "A"), ("D_65_law0.5", 0.260, 1, "B"), ("N_150_law0.26", 0.400, 1, "A"), ("N_150_law0.26", 0.140, 1, "B"), ("D_150", 0.320, 1, "A"), ("N_20", 0.400, 1, "B"), ("N_57.2", 0.320, 1, "A"), ("N_0", 0.140, 1, "A")]
FN = os.path.join(HERE, "raw", "cpu_rows.json")
cz = lambda r: (lambda z: z[..., 0] + 1j * z[..., 1])(np.array(r["Z"], float))


def cpu():
    import torch
    torch.set_num_threads(2)
    import engine2 as E
    C = E.C; rows = []; t0 = time.time()
    for n, c, p, a in PICK:
        st = D2.SETS[n]; rows += [r for r in D2.tuning_rows(st) if (r["clock"], r["scale"], r["pair"], r["arm"]) == (c, 1, p, a)]
    assert len(rows) == len(PICK)
    e = E.Ref2([C.row(0, r["clock"], D2.PL["designs"][r["design"]]["bias_of_threshold"], levels=[D2.LEV[b] for b in D2.BITS[r["arm"]]], noise=r["noise"], seed=r["seed"], R=r["R"], Rlaw=float(r["law"])) for r in rows], dev="cpu", ncell=240, m=1751)
    res = e.run(17 * C.P.SLOT + 1.0, log=C.log); x = E.read(e, res, 17)
    json.dump(dict(device="cpu", engine="engine2.Ref2 (contact_second.py)", seconds=time.time() - t0, finished=time.strftime("%Y-%m-%d %H:%M:%S"), rows=[dict(r, **y) for r, y in zip(rows, x)]), open(FN, "w")); C.log("stored", len(rows), "rows, %.0f s" % (time.time() - t0))


def compare():
    S = {}
    for f in D2.files():
        for r in D2.load(D2.OUT, f)["rows"]:
            S[D2.key(r)] = r
    ok = True; worst = [0.0, 0.0]
    for r in D2.load(FN)["rows"]:
        g = S[D2.key(r)]; assert D2.full(g) == D2.full(r); d = np.abs(cz(r) - cz(g)).max(); u = abs(r["umax"] - g["umax"]); l = abs(r["density_min"] - g["density_min"]); worst = [max(worst[0], d), max(worst[1], u)]; ok &= d < 1e-6 and u < 1e-6 and l < 1e-6
        print("  %-14s clock %.3f, pair %d, arm %s: processor with the reference engine against the card with the faster engine: drain wave %.1e, fluid speed %.1e, smallest density %.1e (size of the wave up to %.3f)" % (r["set"], r["clock"], r["pair"], r["arm"], d, u, l, np.abs(cz(r)).max()))
    print("largest differences: drain wave %.1e, fluid speed %.1e: %s" % (*worst, "passed (limit 1e-6)" if ok else "FAILED")); return ok


def stored():
    P = {}; name = dict(D_tune=("D_0", 0.060, "tune"), D_test=("D_0", 0.060, "test"), C_tune=("N_0", 0.140, "tune"), C_test=("N_0", 0.140, "test"), N_tune=("N_0", 0.120, "tune"), N_test=("N_0", 0.120, "test"))
    for f in ("second.json", "second_next.json"):
        for r in D2.load(D2.PKG, "control", "source_rows", f)["rows"]:
            k, c, w = name[r["group"]]; P[k, c, w, r["mult"], r["row"], r["arm"]] = r
    worst = {}; n = {}; both = 0; mine = {}; ok = True
    for f in D2.files():
        for r in D2.load(D2.OUT, f)["rows"]:
            if r["R"] == 0 and r["what"] != "less":
                mine[D2.key(r)] = r
                q = P[D2.key(r)]; assert q["seed"] == r["seed"] and abs(q["noise"] - r["noise"]) < 1e-15; g = (r["set"], r["clock"], r["what"]); d = np.abs(cz(r) - cz(q)); w = worst.setdefault(g, [0.0, 0.0, 0.0]); n[g] = n.get(g, 0) + 1
                w[0] = max(w[0], d[1:, :2].max()); w[1] = max(w[1], d.max()); w[2] = max(w[2], abs(r["umax"] - q["umax"])); both += 1
    for g in sorted(n):
        print("  %s, clock %.3f, %s: %d rows, largest difference of the drain wave %.1e at the read ends 38.864 and 42.864 (slots 1 to 16), %.1e anywhere; of the fluid speed %.1e" % (*g, n[g], *worst[g]))
    # what the noise adds to the wave (noisy minus noise-free, slots 1 to 16, read ends 38.864 and 42.864): the same seeds and the same noise size must give nearly the same, although the drain end differs
    for g in sorted(n):
        a = []; b = []
        for k, r in mine.items():
            if k[:3] == g and r["scale"]:
                nf = k[:2] + ("tune", 0, 0, k[5]); a.append((cz(r) - cz(mine[nf]))[1:, :2] / r["scale"]); b.append((cz(P[k]) - cz(P[nf]))[1:, :2] / r["scale"])
        a, b = np.array(a).ravel(), np.array(b).ravel(); w = np.sqrt(np.mean(np.abs(a) ** 2)); v = np.sqrt(np.mean(np.abs(a - b) ** 2)); c = abs(np.vdot(a, b)) / np.sqrt(np.vdot(a, a).real * np.vdot(b, b).real); ok &= c > 0.99
        print("  %s, clock %.3f, %s: what the noise adds, per unit of the plain noise: root mean square %.5f here, difference from the package's rows %.5f (%.1f %%), correlation %.5f" % (*g, w, v, 100 * v / w, c))
    print("rows without a contact compared with the package's: %d.  The package's rows have the density kept at x = 0, but the published drain end (half a grid cell outside) and the state at x = 0 from the start of the step; here both are corrected (this morning's T1 and T2).  %s" % (both, "passed (correlation of the noise parts above 0.99)" if ok and both else "FAILED")); return ok and both > 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("cpu", "compare", "stored"):
        sys.exit(__doc__)
    sys.exit(0 if dict(cpu=lambda: cpu() is None, compare=compare, stored=stored)[a[0]]() else 1)
