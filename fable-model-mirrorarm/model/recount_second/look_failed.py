# -*- coding: utf-8 -*-
"""What is stored for rows that failed: when they failed, which phasors exist, and whether the phasors that exist end before the failure."""
import collections, json, os
import rowsio as IO

rows = IO.load_all()
F = [r for r in rows if r["failed"]]; print("%d rows, %d failed" % (len(rows), len(F)))
print("not failed but with a missing phasor:", sum(any(e[0] is None for s in r["Z"] for e in s) for r in rows if not r["failed"]))
print("not failed but failed_at given:", sum(r["failed_at"] is not None for r in rows if not r["failed"]), "  failed without a time:", sum(r["failed_at"] is None for r in F))
c = collections.Counter((r["set"], r["what"], r["scale"], r["clock"]) for r in F)
for k, v in sorted(c.items(), key=str):
    print("  ", v, k)
early = late = 0; slots = collections.Counter(); low = []
for r in F:
    k0 = r["failed_at"] / IO.SLOT; slots[int(k0)] += 1
    for k, s in enumerate(r["Z"]):
        for j, e in enumerate(s):
            fin, before = e[0] is not None, k * IO.SLOT + IO.ENDS[j] <= r["failed_at"]
            if fin and not before:
                late += 1
            if before and not fin:
                early += 1
print("phasors that exist although their read period ends after the failure: %d;  phasors missing although their read period ends before it: %d" % (late, early))
print("slot of the failure:", dict(sorted(slots.items())))
w = collections.Counter()
for r in F:
    x = r["failed_at"] - int(r["failed_at"] / IO.SLOT) * IO.SLOT; w[int(x // 4) * 4] += 1
print("time of the failure inside its slot, in bins of 4 units:", dict(sorted(w.items())))
print("umax of failed rows: smallest %.3f, largest %.3f" % (min(r["umax"] for r in F), max(r["umax"] for r in F)))
print("keys of a failed row that are None:", {k for r in F for k, v in r.items() if v is None})
r = F[0]; print({k: v for k, v in r.items() if not isinstance(v, (list, dict))}); print(r["umax_slots"])
