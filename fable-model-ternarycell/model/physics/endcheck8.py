# -*- coding: utf-8 -*-
"""endcheck8.py: last checks of lane physics.  written: endcheck8.out by the call"""
import hashlib
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "physics")
start = time.mktime((2026, 12, 27, 6, 0, 0, 0, 0, -1))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
print("time", time.strftime("%Y-%m-%d %H:%M:%S"))
c = [f for f in os.listdir(os.path.join(HERE, "p7"))]
print("copies of Part VII in p7: %d of %d equal to the originals" % (sum(sha(os.path.join(HERE, "p7", f)) == sha(os.path.join(P7, f)) for f in c), len(c)))
for root in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thirdparty"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "design"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "arch")):
    n = late = pyc = 0
    new = 0
    for d, ds, fs in os.walk(root):
        if os.path.basename(d) == "analogue":                                  # never opened, not even listed
            ds[:] = []
            continue
        ds[:] = [x for x in ds if x != "analogue"]
        pyc += os.path.basename(d) == "__pycache__"
        for f in fs:
            t = os.path.getmtime(os.path.join(d, f))
            n += 1
            late += t > start
            new = max(new, t)
    print("%-55s %6d files, %d changed since 06:00, %d __pycache__ ; newest %s" % (root.replace(os.environ.get("WORK_FOLDER", ".") + "\\", ""), n, late, pyc, time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(new))))
print("__pycache__ in my folder:", sum("__pycache__" in ds for _, ds, _ in os.walk(HERE)))


def bad(x):
    if isinstance(x, float):
        return 0 if math.isfinite(x) else 1
    if isinstance(x, dict):
        return sum(bad(v) for v in x.values())
    if isinstance(x, list):
        return sum(bad(v) for v in x)
    return 0


js = [f for f in sorted(os.listdir(HERE)) if f.endswith(".json")]
b = {f: bad(json.load(open(os.path.join(HERE, f), encoding="utf-8"))) for f in js}
print("%d JSON files read, values that are not finite: %s" % (len(js), {k: v for k, v in b.items() if v} or "none"))
txt = "".join(open(os.path.join(HERE, f), encoding="utf-8", errors="replace").read() for f in os.listdir(HERE) if f.endswith((".md", ".py", ".json", ".out", ".log", ".txt")))
print("names of files of the cloud folder that may not be copied, present here:", [f for f in os.listdir(HERE) if f.lower() in ("handover.md", "working-notes.md")] or "none")
r = open(os.path.join(HERE, "FOR_THE_PAPER.md"), encoding="utf-8").read()
print("FOR_THE_PAPER.md:", r.split("\n")[2][:12])
print("size of the folder: %.1f MB" % (sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(HERE) for f in fs) / 1e6))
