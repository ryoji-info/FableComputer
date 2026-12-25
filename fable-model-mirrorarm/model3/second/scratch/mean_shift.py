# does the noise move the mean output of an arm?  mean of (y with noise - y of the same slot without noise) over all test slots of a set, per bit and noise scale, on the read axis and across it, with its error; and what it does to the read of n arms
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import drive4 as D, ladder as R, read4 as Q
S = D.stored(); P = {}
for name, s in D.SETS.items():
    T = D.frozen(name)[R.MAIN]; ref = D.Reference(S, s["arm"], s["friction"], s["nominal"])
    for kind, m in s["tests"]:
        for sc in (1, 2):
            X = Q.Data(D.groups_of(S, name, kind, sc, s["nominal"], m)); d = ((X.Y[:, :, 1] - ref.y(X.B)[..., 1]) * np.exp(-1j * math.radians(T["theta_deg"])))[:, :, 1:]; b = X.B[:, :, 1:]; k = (s["arm"], s["friction"], sc); P.setdefault(k, []).append((d[b == 0], d[b == 1]))
print("| arm | friction (ps) | noise scale | slots of single arms | mean shift on the axis, bit 0; bit 1 (error) | across the axis, bit 0; bit 1 | rms on the axis, bit 0; bit 1 |\n|---|---|---|---|---|---|---|")
for (arm, f, sc), v in sorted(P.items(), key=lambda x: (x[0][0], -x[0][1], x[0][2])):
    a, b = (np.concatenate([x[i] for x in v]) for i in (0, 1)); e = lambda z: z.std() / math.sqrt(z.size)
    print("| %s | %.2f | %d | %d | %+.5f; %+.5f (%.5f) | %+.5f; %+.5f | %.5f; %.5f |" % (arm, f, sc, a.size + b.size, a.real.mean(), b.real.mean(), e(b.real), a.imag.mean(), b.imag.mean(), a.real.std(), b.real.std()))
