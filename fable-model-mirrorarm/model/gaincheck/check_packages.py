# -*- coding: utf-8 -*-
"""Compare the two read-only packages with the lists made before the work (hash, size, relative path)."""
import hashlib
import os
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common")
for pk, lst in (((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "part6_package_before.sha256"), ((os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), "part5_package_before.sha256")):
    want = {}
    for line in open(os.path.join(C, lst), encoding="utf-8-sig"):
        line = line.strip()
        if line:
            a, b, c = line.split(None, 2)
            want[c.replace("\\", "/").lstrip("./")] = (a.lower(), int(b))
    have = {}
    for r, _, fs in os.walk(pk):
        for f in fs:
            q = os.path.join(r, f)
            have[os.path.relpath(q, pk).replace("\\", "/")] = (hashlib.sha256(open(q, "rb").read()).hexdigest(), os.path.getsize(q))
    miss = [k for k in want if k not in have]
    new = [k for k in have if k not in want]
    dif = [k for k in want if k in have and have[k] != want[k]]
    print(lst, "files in the list", len(want), "in the folder", len(have), "missing", len(miss), "new", len(new), "changed", len(dif), (miss + new + dif)[:5])
