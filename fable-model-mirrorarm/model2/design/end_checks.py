# -*- coding: utf-8 -*-
"""end_checks.py (lane C, round 2): the two packages against the lists of hashes (hash, size, relative path), __pycache__ folders, and files of round 1's folder newer than 24 December 2026, 03:50 JST.  Reads only."""
import datetime, hashlib, os, re, time
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common")
for name, root, lst in (("Part VI's package", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "part6_package_before.sha256"), ("Part V's package", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), "part5_package_before.sha256")):
    want = {}
    for l in open(os.path.join(C, lst), encoding="utf-8-sig"):
        l = l.rstrip("\r\n")
        if not l.strip():
            continue
        m = re.match(r"^\s*([0-9A-Fa-f]{64})[\s,;]+(\d+)[\s,;]+(.+?)\s*$", l)
        assert m, l
        want[m.group(3).replace("/", "\\").lower().lstrip(".\\")] = (m.group(1).lower(), int(m.group(2)))
    have, pyc = {}, 0
    for d, ds, fs in os.walk(root):
        pyc += sum(x == "__pycache__" for x in ds)
        for f in fs:
            p = os.path.join(d, f)
            have[os.path.relpath(p, root).lower()] = p
    miss, extra, diff = [k for k in want if k not in have], [k for k in have if k not in want], []
    for k in want:
        if k in have:
            b = open(have[k], "rb").read()
            if len(b) != want[k][1] or hashlib.sha256(b).hexdigest() != want[k][0]:
                diff.append(k)
    print("%s: %d files in the list, %d in the folder, missing %d, extra %d, changed %d, __pycache__ folders %d %s" % (name, len(want), len(have), len(miss), len(extra), len(diff), pyc, (miss + extra + diff)[:5]))
lim = datetime.datetime(2026, 12, 24, 3, 50).timestamp()
new, n, last, pyc = [], 0, (0, ""), 0
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model")
for d, ds, fs in os.walk(R):
    pyc += sum(x == "__pycache__" for x in ds)
    for f in fs:
        p = os.path.join(d, f)
        t = os.path.getmtime(p)
        n += 1
        last = max(last, (t, p))
        if t > lim:
            new.append(p)
print("round 1's folder: %d files, newer than 03:50 JST on 24 December: %d %s; newest: %s %s; __pycache__ folders %d" % (n, len(new), new[:5], time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(last[0])), os.path.relpath(last[1], R), pyc))
own = os.path.dirname(os.path.abspath(__file__))
print("own folder: __pycache__ folders %d, .tmp files %d" % (sum(x == "__pycache__" for _, ds, _ in os.walk(own) for x in ds), sum(f.endswith(".tmp") for _, _, fs in os.walk(own) for f in fs)))
print("time zone", time.strftime("%Z %z"), time.strftime("%Y-%m-%d %H:%M:%S"))
