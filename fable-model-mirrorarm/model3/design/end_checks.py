# -*- coding: utf-8 -*-
"""end_checks.py (lane C, round 3): rule 3 of the brief.  Compares both packages with their stored hashes (hash, size, relative path), looks for __pycache__ folders and for files of round 1 that are later than 24 December 2026, 03:50 JST,
compares the six programs taken over with round 2's originals, and prints the hashes of the result files of this folder.  Reads only; prints."""
import datetime
import hashlib
import json
import math
import os
import time

W = os.environ.get("WORK_FOLDER", ".")
H = os.path.dirname(os.path.abspath(__file__))
PK = {"part6": (W + r"\part6\package\fable-model-driftgate", W + r"\part7\model3\common\part6_package_before.sha256"),
      "part5": (W + r"\part5\package\fable-model-dualgate", W + r"\part7\model3\common\part5_package_before.sha256")}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def walk(root):
    for d, ds, fs in os.walk(root):
        for f in fs:
            yield os.path.join(d, f)


print("end checks", time.strftime("%Y-%m-%d %H:%M:%S"))
for k, (root, lst) in PK.items():
    want = {}
    for ln in open(lst, encoding="utf-8-sig"):
        ln = ln.rstrip("\r\n")
        if not ln.strip():
            continue
        h, rest = ln.split(None, 1)
        size, rel = rest.strip().split(None, 1)
        want[rel.strip().replace("/", "\\").lstrip(".\\") if rel.strip().startswith(".\\") else rel.strip().replace("/", "\\")] = (h.lower(), int(size))
    have = {os.path.relpath(p, root): p for p in walk(root)}
    miss, new = sorted(set(want) - set(have)), sorted(set(have) - set(want))
    diff = [r for r in want if r in have and (os.path.getsize(have[r]) != want[r][1] or sha(have[r]) != want[r][0])]
    pc = [d for d, ds, fs in os.walk(root) for x in ds if x == "__pycache__"]
    print("%s package: %d files listed, %d found; missing %d, new %d, changed %d; __pycache__ folders %d" % (k, len(want), len(have), len(miss), len(new), len(diff), len(pc)), miss[:3], new[:3], diff[:3])
limit = datetime.datetime(2026, 12, 24, 3, 50).timestamp()
late = [p for p in walk(W + r"\part7\model") if os.path.getmtime(p) > limit]
n = sum(1 for _ in walk(W + r"\part7\model"))
print("round 1 (part7\\model): %d files, %d with a modification time after 24 December 2026 03:50 JST" % (n, len(late)), late[:3])
for r in (W + r"\part7\model", W + r"\part7\contact", H):
    print("__pycache__ folders under", r, ":", sum(1 for d, ds, fs in os.walk(r) for x in ds if x == "__pycache__"))
R2 = W + r"\part7\model2\design"
print("programs taken over equal to round 2's:", {f: sha(os.path.join(H, f)) == sha(os.path.join(R2, f)) for f in ("par.py", "rules.py", "lin.py", "core.py", "core2.py", "lin2.py")})


def bad(o):
    if isinstance(o, dict):
        return any(bad(v) for v in o.values())
    if isinstance(o, list):
        return any(bad(v) for v in o)
    return isinstance(o, float) and not math.isfinite(o)


for f in ("strip_choice.json", "analogue_reference.json", "predictions3_early.json", "predictions3.json", "predictions3_strip.json", "one_read_limits.json", "improvement.json"):
    p = os.path.join(H, f)
    if os.path.exists(p):
        o = json.load(open(p, encoding="utf-8"))
        print(f, sha(p), time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))), "status", o.get("status"), "has NaN or Infinity:", bad(o), os.path.getsize(p), "bytes")
print("names in model3:", sorted(os.listdir(W + r"\part7\model3")))
print("done", time.strftime("%H:%M:%S"))
