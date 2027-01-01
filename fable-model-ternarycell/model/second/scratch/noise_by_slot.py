# -*- coding: utf-8 -*-
"""An addition: the noise of one cell on the read axis in slots with a burst (g = 1 or -1) and without (g = 0), per engine; test rows of the R sets, noise scale 1 and 2.  The deviation is taken from the mean outputs of the noise-free
tuning rows (reader8.about_model).  -> logs\\noise_by_slot.md"""
import glob, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP)
import numpy as np
import drive8 as D, reader8 as R, arms8 as A
P = ["### Noise of one cell on the read axis, by slots with and without a burst (test rows; an addition)\n", "| set | noise scale | engine | slots with a burst: reads, spread (steps) | slots without: reads, spread | spread of sum y_P + y_N in units of y: with, without |", "|---|---|---|---|---|---|"]
for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"):
    c = D.frozen(n); a = {k: complex(*v) for k, v in c["a"].items()}
    for part in ("test1", "test2"):
        X = R.Set(D.files(n, part)); m = np.zeros(X.state.shape, complex)
        for i, k in enumerate("PN"):
            for s in "HL":
                m[:, :, i][X.state[:, :, i] == s] = a[k + s]
        d = R.turn((X.z[..., A.MAIN] - m.sum(2) * X.g)[:, :, 1:], c)[0]; g = X.g[:, :, 1:]; dev = np.repeat(X.device[:, :, :1], 16, 2)
        for e in dict.fromkeys(dev.ravel()):
            out = []
            for on in (True, False):
                q = d[(dev == e) & ((g != 0) == on) & np.isfinite(d)]; out.append((q.size, float(np.sqrt((q ** 2).mean())) if q.size else None))
            f = lambda x: "-" if x[1] is None else "%d, %.5f (%.5f)" % (x[0], x[1], x[1] / math.sqrt(2 * x[0])); P.append("| %s | %s | %s | %s | %s | %s |" % (n, part[-1], e, f(out[0]), f(out[1]), ", ".join("-" if x[1] is None else "%.5f" % (x[1] * c["step"]) for x in out)))
t = "\n".join(P); open(os.path.join(TOP, "logs", "noise_by_slot.md"), "w", encoding="utf-8").write(t + "\n"); print(t)
