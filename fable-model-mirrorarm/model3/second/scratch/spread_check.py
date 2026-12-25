# is the spread of a set sqrt(n) times the spread of one arm?  per set and kind of row: rms of the projected noise of single arms (all arms of the rows, from the reference rows), of the sum, their ratio over sqrt(n);
# and the correlation of the noise of one arm between two slots that follow each other
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import drive4 as D, ladder as R, read4 as Q
S = D.stored(); print("| set | rows | scale | spread of one arm (chance) | spread of the sum (chance) | sum / (sqrt(n) x one arm) | correlation of following slots |\n|---|---|---|---|---|---|---|")
for name, s in D.SETS.items():
    T = D.frozen(name)
    if T is None:
        continue
    ref = D.Reference(S, s["arm"], s["friction"], s["nominal"]); th = T[R.MAIN]["theta_deg"]; n = len(s["arms"])
    for kind, sc, m in [("tune", 1, 8)] + [(k, c, g) for k, g in s["tests"] for c in (1, 2)]:
        g = D.groups_of(S, name, kind, sc, s["nominal"], m)
        if g is None:
            continue
        X = Q.Data(g); d = R.turn(X.Y[:, :, 1] - ref.y(X.B)[..., 1], th)[:, :, 1:]; ok = np.isfinite(d).all(1, keepdims=True) & np.ones(d.shape, bool); a = math.sqrt((d[ok] ** 2).mean()); v = d.sum(1); v = v[np.isfinite(v)]; b = math.sqrt((v ** 2).mean()); c = np.nanmean(d[..., 1:] * d[..., :-1]) / a ** 2
        print("| %s | %s | %d | %.5f (%.1f %%) | %.5f (%.1f %%) | %.3f | %+.3f |" % (name, kind, sc, a, 100 / math.sqrt(2 * ok.sum()), b, 100 / math.sqrt(2 * v.size), b / a / math.sqrt(n), c))
