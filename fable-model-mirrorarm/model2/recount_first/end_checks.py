# -*- coding: utf-8 -*-
"""end_checks.py - rule 3: both packages against the lists of hashes made before round 2; no file of round 1's folder newer than 24 December 2026, 03:50 JST;
no __pycache__ in the packages, round 1's folder, the first code's folder and my own folder. Reads only."""
import datetime
import hashlib
import os

W = os.environ.get("WORK_FOLDER", ".")
JST = datetime.timezone(datetime.timedelta(hours=9))
good = True


def walk(root):
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            yield os.path.relpath(p, root).replace("\\", "/"), p


for part, root, lst in (("Part VI's package", r"part6\package\fable-model-driftgate", "part6_package_before.sha256"), ("Part V's package", r"part5\package\fable-model-dualgate", "part5_package_before.sha256")):
    want = {}
    for line in open(os.path.join(W, "part7", "model2", "common", lst), encoding="utf-8-sig"):
        if line.strip():
            h, size, rel = line.strip().split(None, 2)
            want[rel.replace("\\", "/")] = (h.lower(), int(size))
    have = {}
    for rel, p in walk(os.path.join(W, root)):
        with open(p, "rb") as fh:
            b = fh.read()
        have[rel] = (hashlib.sha256(b).hexdigest(), len(b))
    changed = sorted(k for k in want if k in have and have[k] != want[k])
    missing, new = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    print("%s: %d files in the list, %d on disk; changed %s, missing %s, new %s" % (part, len(want), len(have), changed, missing, new))
    good &= not (changed or missing or new)
limit = datetime.datetime(2026, 12, 24, 3, 50, tzinfo=JST).timestamp()
t = sorted((os.path.getmtime(p), rel) for rel, p in walk(os.path.join(W, "part7", "model")))
late = [r for m, r in t if m > limit]
print("round 1's folder: %d files, newest %s (%s); later than 03:50 JST: %s" % (len(t), datetime.datetime.fromtimestamp(t[-1][0], JST).strftime("%Y-%m-%d %H:%M:%S"), t[-1][1], late))
good &= not late
for r in (r"part7\model", r"part7\model2\first", r"part7\model2\recount_first", r"part6\package\fable-model-driftgate", r"part5\package\fable-model-dualgate"):
    n = [d for d, _, _ in os.walk(os.path.join(W, r)) if os.path.basename(d) == "__pycache__"]
    print("__pycache__ under %s: %d" % (r, len(n)))
    good &= not n
print("all as before:", good, datetime.datetime.now(JST).strftime("%Y-%m-%d %H:%M:%S"))
