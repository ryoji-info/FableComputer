# -*- coding: utf-8 -*-
"""Is Part VI's package unchanged?  Compares every file with common/package_before.sha256 (hash, size, relative path) and looks for files that were not there before.  Reads only.
Subagent "gap", 23 December 2026."""
import hashlib, os, time
PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "package_before.sha256")
want = {}
for l in open(LIST, encoding="utf-8-sig"):
    l = l.rstrip("\n").rstrip("\r")
    if l.strip() and not l.startswith("#"):
        h, n, p = l.split(None, 2); want[p.strip().replace("\\", "/")] = (h.lower(), int(n))
have = {}
for d, _, fs in os.walk(PKG):
    for f in fs:
        p = os.path.join(d, f); have[os.path.relpath(p, PKG).replace("\\", "/")] = p
strip = lambda p: p[2:] if p.startswith("./") else p
want = {strip(k): v for k, v in want.items()}
missing = sorted(set(want) - set(have)); new = sorted(set(have) - set(want)); changed = []
for k in sorted(set(want) & set(have)):
    b = open(have[k], "rb").read()
    if hashlib.sha256(b).hexdigest() != want[k][0] or len(b) != want[k][1]:
        changed.append(k)
print(time.strftime("%H:%M:%S"), "files in the list %d, in the folder %d; missing %d, new %d, changed %d" % (len(want), len(have), len(missing), len(new), len(changed)))
print("missing", missing[:5], "new", new[:5], "changed", changed[:5]); print("__pycache__ folders:", [d for d, _, _ in os.walk(PKG) if d.endswith("__pycache__")])
