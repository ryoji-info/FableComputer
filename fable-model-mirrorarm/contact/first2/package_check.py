# -*- coding: utf-8 -*-
"""Compares Part VI's package with common/package_before.sha256 (each line: hash, size, relative path); reads only."""
import hashlib, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); want = {}
for ln in open(os.path.join(HERE, "..", "common", "package_before.sha256"), encoding="utf-8-sig"):
    if ln.strip():
        h, n, p = ln.split(None, 2); want[p.strip().replace("\\", "/").lstrip("./")] = (h.lower(), int(n))
have = {}
for d, _, fs in os.walk(PACK):
    for f in fs:
        p = os.path.join(d, f); b = open(p, "rb").read(); have[os.path.relpath(p, PACK).replace("\\", "/")] = (hashlib.sha256(b).hexdigest(), len(b))
new, gone, other = sorted(set(have) - set(want)), sorted(set(want) - set(have)), sorted(p for p in want if p in have and have[p] != want[p])
print("%s  package against package_before.sha256: %d files in the list, %d in the package; new %d, missing %d, changed %d; folders named __pycache__: %d -> %s" % (
    time.strftime("%Y-%m-%d %H:%M:%S"), len(want), len(have), len(new), len(gone), len(other), sum("__pycache__" in dn for _, dn, _ in os.walk(PACK)), "unchanged" if not (new or gone or other) else "NOT THE SAME"))
for name, v in (("new", new), ("missing", gone), ("changed", other)):
    for p in v[:20]:
        print("  %s: %s" % (name, p))
