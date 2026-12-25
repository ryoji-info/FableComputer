# -*- coding: utf-8 -*-
"""Is Part VI's package unchanged?  Compares every file with common/package_before.sha256 (each line: hash, size, relative path).  Reads only.  Also: are the frozen files of this morning unchanged since my copies were made,
and is any __pycache__ folder there?
usage: python check_package.py"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"); ok = True
want = {}
for ln in open(os.path.join(HERE, "..", "common", "package_before.sha256"), encoding="utf-8-sig"):
    if ln.strip():
        h, s, p = ln.rstrip("\r\n").split(None, 2); want[p.strip().replace("\\", "/")] = (h.lower(), int(s))
have = {}; pyc = []
for dp, dn, fs in os.walk(PKG):
    pyc += [os.path.join(dp, x) for x in dn if x == "__pycache__"]
    for f in fs:
        p = os.path.join(dp, f); b = open(p, "rb").read(); have[os.path.relpath(p, PKG).replace("\\", "/")] = (hashlib.sha256(b).hexdigest(), len(b))
miss, new, diff = sorted(set(want) - set(have)), sorted(set(have) - set(want)), sorted(p for p in want if p in have and want[p] != have[p])
print("package: %d files in the list, %d files there; missing %d, new %d, changed %d; __pycache__ folders: %d" % (len(want), len(have), len(miss), len(new), len(diff), len(pyc))); ok &= not (miss or new or diff or pyc)
for t, x in (("missing", miss), ("new", new), ("changed", diff), ("__pycache__", pyc)):
    for p in x[:20]:
        print("  %s: %s" % (t, p))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
for f, h in (("contact_second.py", "e1e2a4433fe30297912f977a58df457d5c3d7740d8e833e5b453aec25c76a6cd"), ("contact_fast.py", "2e65173cd90e66c77e15b698cc7d624938d5482086e8a5818e4e160311762158")):
    a, b = sha(os.path.join(HERE, f)), sha(os.path.join(HERE, "..", "second", f)); x = a == b == h; ok &= x; print("%s: copy, this morning's file and the hash of 12:03 are the same: %s" % (f, "yes" if x else "NO"))
own = [os.path.join(dp, x) for dp, dn, _ in os.walk(HERE) for x in dn if x == "__pycache__"]; print("__pycache__ folders in my own folder: %d" % len(own)); ok &= not own
print("passed" if ok else "FAILED"); sys.exit(0 if ok else 1)
