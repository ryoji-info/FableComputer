# -*- coding: utf-8 -*-
"""End checks (rule 3): both packages against the lists of hashes made before the round; no file of round 1's folder changed after 24 December 2026, 03:50 JST; no __pycache__ in the folders that this task read.
For round 1's folder only names and times of files are listed (os.scandir); no file there is opened.  Written 24 December 2026.   writes verify.log through the caller"""
import hashlib
import os
import time

C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"); ok = True
for name, root in (("part6", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))), ("part5", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")))):
    want = {}
    for line in open(os.path.join(C, name + "_package_before.sha256"), encoding="utf-8-sig"):
        if line.strip():
            h, size, rel = line.strip().split(None, 2); want[rel.replace("/", "\\")] = (h.lower(), int(size))
    have = {}
    for d, _, files in os.walk(root):
        for f in files:
            p = os.path.join(d, f); have[os.path.relpath(p, root)] = p
    miss, new = sorted(set(want) - set(have)), sorted(set(have) - set(want)); bad = []
    for rel in sorted(set(want) & set(have)):
        b = open(have[rel], "rb").read()
        if len(b) != want[rel][1] or hashlib.sha256(b).hexdigest() != want[rel][0]:
            bad.append(rel)
    ok &= not (miss or new or bad); print("%s package: %d files in the list, %d on disk; changed %s, missing %s, new %s" % (name, len(want), len(have), bad, miss, new))

limit = time.mktime((2026, 12, 24, 3, 50, 0, 0, 0, -1)); late, n, last, cache = [], 0, 0.0, []
todo = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model")]
while todo:
    for e in os.scandir(todo.pop()):
        if e.is_dir(follow_symlinks=False):
            todo.append(e.path)
            if e.name == "__pycache__":
                cache.append(e.path)
        else:
            m = e.stat().st_mtime; n += 1; last = max(last, m)
            if m > limit:
                late.append((e.path, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(m))))
ok &= not late; print("round 1's folder: %d files, newest %s; changed after 03:50: %s; __pycache__ folders: %d" % (n, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last)), late, len(cache)))
for root in (os.path.dirname(os.path.abspath(__file__)), (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate"))):
    c = [d for d, _, _ in os.walk(root) if os.path.basename(d) == "__pycache__"]; ok &= not c; print("__pycache__ under %s: %d" % (root, len(c)))
print("all as before:" if ok else "NOT as before:", ok, time.strftime("%Y-%m-%d %H:%M:%S"))
