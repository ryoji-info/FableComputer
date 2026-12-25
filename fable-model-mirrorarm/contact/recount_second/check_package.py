# -*- coding: utf-8 -*-
"""Part VI's package against common/package_before.sha256 (hash, size, relative path); nothing is written there."""
import hashlib, os, sys, time
PKG = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "package_before.sha256"); HERE = os.path.dirname(os.path.abspath(__file__))
want = {}
for line in open(LIST, encoding="utf-8-sig"):
    if line.strip():
        h, n, p = line.rstrip("\r\n").split(None, 2); want[p.replace("\\", "/")] = (h.lower(), int(n))
have = {}; caches = []
for d, dirs, files in os.walk(PKG):
    caches += [os.path.join(d, x) for x in dirs if x == "__pycache__"]
    for f in files:
        q = os.path.join(d, f); have[os.path.relpath(q, PKG).replace("\\", "/")] = (hashlib.sha256(open(q, "rb").read()).hexdigest(), os.path.getsize(q))
print("list: %d files; package now: %d files; checked %s" % (len(want), len(have), time.strftime("%Y-%m-%d %H:%M:%S")))
print("missing:", sorted(set(want) - set(have))[:10], "new:", sorted(set(have) - set(want))[:10])
print("changed:", sorted(p for p in want if p in have and want[p] != have[p])[:10])
print("folders __pycache__ in the package:", len(caches), "; in my folder:", sum("__pycache__" in dirs for _, dirs, _ in os.walk(HERE)))
ok = want == have and not caches
print("RESULT:", "the package is unchanged" if ok else "THE PACKAGE DIFFERS")
sys.exit(0 if ok else 1)