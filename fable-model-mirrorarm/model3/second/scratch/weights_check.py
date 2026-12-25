# read4.Data with arms of two widths: Z = sum of w_i y_i, w_i = W_i / W0 (PLAN3.md, 1.1), against the sum written out by hand, on the TC4 rows (widths 1.2088 and 0.7912, held bits); and lost rows: slots after a loss are left out
import glob, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import arms4 as A, read4 as Q, ladder as R
f = sorted(glob.glob(os.path.join(ROOT, "raw", "tc345_[0-9][0-9].json")))[-1]; X = [dict(r, bits=[int(x) for x in r["lam"]]) for r in A.load(f)["rows"] if r["test"] == "TC4"]; raw = json.load(open(f))["rows"]
pick = lambda w, b, fr: [r for r in X if r["W_over_W0"] == w and r["lam"][0] == b and r["friction_ps"] == fr][0]; big = 0.0
for fr in (0.85, 0.40):
    G = [[pick(1.2088, a, fr), pick(0.7912, b, fr)] for a in (0, 1) for b in (0, 1)]; D = Q.Data(G)
    for g, (a, b) in enumerate(G):
        for e in range(3):
            for k in range(3):
                z = 1.2088 * a["y"][k, e] + 0.7912 * b["y"][k, e]; big = max(big, abs(D.Z[g, e, k] - z))
print("weights", D.w, "largest difference of Z: %.1e" % big, "| levels (number of arms at bit 1)", D.level[:, 0].tolist())
r = dict(pick(1.2088, 0, 0.85), lost_at=58.581193853837874 + 40.0); D = Q.Data([[r, pick(0.7912, 1, 0.85)]]); print("a row lost at 40.0 units of slot 1: slots read at the three read ends", D.ok[0].astype(int).tolist(), "(expected: slot 0 at all three, slot 1 only at 38.864)")
