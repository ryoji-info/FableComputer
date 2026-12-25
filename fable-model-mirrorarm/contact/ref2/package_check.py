# -*- coding: utf-8 -*-
"""Part VI's package against the list made before the contact test (reference subagent, second part, 23 December 2026).  Reads only."""
import hashlib
import os
import time

PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
LST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "package_before.sha256")
want = {}
for line in open(LST, encoding="utf-8-sig"):
    if line.strip():
        h, size, path = line.strip().split(None, 2)
        want[path.replace("\\", "/").lstrip("*./")] = (h.lower(), int(size))
have = {}
for d, _, files in os.walk(PKG):
    for f in files:
        p = os.path.join(d, f)
        have[os.path.relpath(p, PKG).replace("\\", "/")] = (hashlib.sha256(open(p, "rb").read()).hexdigest(), os.path.getsize(p))
bad = [p for p in want if p in have and have[p] != want[p]]
print("%s: %d files in the list, %d in the package; changed %d, missing %d, new %d" % (time.strftime("%H:%M:%S"), len(want), len(have), len(bad), len(set(want) - set(have)), len(set(have) - set(want))))
print("changed:", bad[:10], "missing:", sorted(set(want) - set(have))[:10], "new:", sorted(set(have) - set(want))[:10])
