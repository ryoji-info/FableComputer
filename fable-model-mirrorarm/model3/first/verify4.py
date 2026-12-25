# -*- coding: utf-8 -*-
"""End checks of round 3 (rule 3), after the pattern of round 2's verify.py: both packages against the lists of hashes made before the round; no file of round 1's folder changed after 24 December 2026, 03:50 JST;
no file of round 2's folder first\\ changed since this task began (11:38 JST); no __pycache__ in the folders that this task read.  Of the rounds' folders only names and times are listed; no file there is opened.  Written 24 December 2026."""
import hashlib
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__)); COMMON = os.path.normpath(os.path.join(HERE, "..", "common")); ok = True
P6, P5 = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate"))
for name, root in (("part6", P6), ("part5", P5)):
    want = {}
    for line in open(os.path.join(COMMON, name + "_package_before.sha256"), encoding="utf-8-sig"):
        if line.strip():
            h, size, rel = line.strip().split(None, 2); want[rel.replace("/", "\\")] = (h.lower(), int(size))
    have = {os.path.relpath(os.path.join(d, f), root): os.path.join(d, f) for d, _, files in os.walk(root) for f in files}
    miss, new, bad = sorted(set(want) - set(have)), sorted(set(have) - set(want)), []
    for rel in sorted(set(want) & set(have)):
        b = open(have[rel], "rb").read()
        if len(b) != want[rel][1] or hashlib.sha256(b).hexdigest() != want[rel][0]:
            bad.append(rel)
    ok &= not (miss or new or bad); print("%s package: %d files in the list, %d on disk; changed %s, missing %s, new %s" % (name, len(want), len(have), bad, miss, new))
for what, root, lim in (("round 1's folder", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model"), (3, 50)), ("round 2's folder first\\", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model2", "first"), (11, 38))):
    limit = time.mktime((2026, 12, 24, *lim, 0, 0, 0, -1)); late, n, last, cache, todo = [], 0, 0.0, [], [root]
    while todo:
        for e in os.scandir(todo.pop()):
            if e.is_dir(follow_symlinks=False):
                todo.append(e.path); cache += [e.path] if e.name == "__pycache__" else []
            else:
                m = e.stat().st_mtime; n += 1; last = max(last, m); late += [(e.path, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(m)))] if m > limit else []
    ok &= not late; print("%s: %d files, newest %s; changed after %02d:%02d of 24 December: %s; __pycache__ folders: %d" % (what, n, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last)), *lim, late, len(cache)))
for root in (HERE, P6, P5):
    c = [d for d, _, _ in os.walk(root) if os.path.basename(d) == "__pycache__"]; ok &= not c; print("__pycache__ under %s: %d" % (root, len(c)))
print("all as before:" if ok else "NOT as before:", ok, time.strftime("%Y-%m-%d %H:%M:%S"))
