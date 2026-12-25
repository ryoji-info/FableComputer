# -*- coding: utf-8 -*-
"""Phasors of failed rows whose read period ends after the failure: where they are and what they hold."""
import collections, math
import numpy as np
import rowsio as IO

rows = IO.load_all(); F = [r for r in rows if r["failed"]]; c = collections.Counter(); inside = collections.Counter(); T0 = 1 / 0.247350; big = []; n = 0
for r in F:
    kf = int(r["failed_at"] // IO.SLOT); z = IO.arm_output(r)
    for k in range(17):
        for j, e in enumerate(IO.ENDS):
            end = k * IO.SLOT + e
            if np.isfinite(z[k, j]) and end > r["failed_at"]:
                begins = end - T0
                c[(k - kf, "failure before the read period" if r["failed_at"] <= begins else "failure inside the read period")] += 1; big.append(abs(z[k, j])); n += 1
                if n <= 12:
                    print(r["set"], r["scale"], r["pair"], r["arm"], "failed at %.3f (slot %d + %.3f)" % (r["failed_at"], kf, r["failed_at"] - kf * IO.SLOT), "slot %d end %.3f: |Z| = %.4f" % (k, e, abs(z[k, j])))
print("(slots after the slot of the failure, kind): number", dict(c)); b = np.array(big); print("sizes: median %.3f, largest %.3g, zero: %d" % (np.median(b), b.max(), (b == 0).sum()))
# how long do finite phasors go on after the failure
d = [max(((k * IO.SLOT + e) - r["failed_at"] for k in range(17) for j, e in enumerate(IO.ENDS) if np.isfinite(IO.arm_output(r)[k, j])), default=None) for r in F]; d = [x for x in d if x is not None]
print("rows with a phasor that ends after the failure: %d; the latest ends %.2f units after it" % (sum(x > 0 for x in d), max(d)))
for r in F[:3]:
    z = IO.arm_output(r); print(r["set"], r["pair"], r["arm"], r["failed_at"]); print(np.round(np.abs(z), 3))
