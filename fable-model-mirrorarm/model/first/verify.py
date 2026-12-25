# -*- coding: utf-8 -*-
"""usage: verify.py packages      compares both packages with the lists common\\part6_package_before.sha256 and part5_package_before.sha256 (hash, size, relative path)
          verify.py mine <file ...>   SHA-256, size and time of files of this folder"""
import hashlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.join(HERE, "..", "common")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


if sys.argv[1] == "packages":
    for lst, root in (("part6_package_before.sha256", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))), ("part5_package_before.sha256", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")))):
        want = {}
        for line in open(os.path.join(COMMON, lst), encoding="utf-8-sig"):
            if line.strip():
                h, size, rel = line.strip().split(None, 2); want[rel.replace("\\", "/")] = (h.lower(), int(size))
        have = {}
        for d, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(d, f); have[os.path.relpath(p, root).replace("\\", "/")] = p
        diff = [r for r in want if r in have and (sha(have[r]) != want[r][0] or os.path.getsize(have[r]) != want[r][1])]
        print("%s: %d files in the list, %d in the folder; missing %s; new %s; changed %s: %s" % (lst, len(want), len(have), sorted(set(want) - set(have)), sorted(set(have) - set(want)), diff, "unchanged" if not diff and set(want) == set(have) else "CHANGED"))
else:
    for a in sys.argv[2:]:
        p = a if os.path.isabs(a) else os.path.join(HERE, a); print("%s  %9d  %s  %s" % (sha(p), os.path.getsize(p), time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))), os.path.relpath(p, HERE)))
