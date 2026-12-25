# -*- coding: utf-8 -*-
"""Compares the two packages with the lists made before the work (common\\part5_package_before.sha256, part6_package_before.sha256: hash, size, relative path) and says what differs.  Reads only."""
import hashlib
import os
import time

C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common")
for lst, root in (("part5_package_before.sha256", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate"))), ("part6_package_before.sha256", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")))):
    want = {}
    for line in open(os.path.join(C, lst), encoding="utf-8-sig"):
        if line.strip():
            h, size, rel = line.split(None, 2)
            want[rel.strip().replace("\\", "/").lstrip("./")] = (h.upper(), int(size))
    have = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            have[os.path.relpath(p, root).replace("\\", "/")] = p
    bad = [r for r in want if r in have and (os.path.getsize(have[r]) != want[r][1] or hashlib.sha256(open(have[r], "rb").read()).hexdigest().upper() != want[r][0])]
    miss, extra = [r for r in want if r not in have], [r for r in have if r not in want]
    print("%s %s: %d files in the list, %d in the package; changed %d, missing %d, new %d %s" % (time.strftime("%H:%M:%S"), os.path.basename(root), len(want), len(have), len(bad), len(miss), len(extra), (bad + miss + extra)[:10]))
