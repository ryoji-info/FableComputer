# -*- coding: utf-8 -*-
"""rule 3: compares both packages with the lists made before round 2 (hash, size, relative path), and looks for files under part7\\model that are newer than 24 December 2026, 03:50 JST.  Reads only."""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common")
out = {"time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
for name, root, lst in (("part6", (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "part6_package_before.sha256"), ("part5", (os.environ.get("DUALGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-dualgate")), "part5_package_before.sha256")):
    want = {}
    for line in open(os.path.join(C, lst), encoding="utf-8-sig"):
        p = line.rstrip("\r\n").split(None, 2)
        if len(p) == 3:
            want[p[2].replace("/", "\\").lstrip(".\\") if p[2].startswith((".\\", "./")) else p[2].replace("/", "\\")] = (p[0].lower(), int(p[1]))
    have = {}
    for d, _, files in os.walk(root):
        for f in files:
            q = os.path.join(d, f)
            have[os.path.relpath(q, root)] = q
    missing, new, changed = [k for k in want if k not in have], [k for k in have if k not in want], []
    for k in want:
        if k in have:
            b = open(have[k], "rb").read()
            if len(b) != want[k][1] or hashlib.sha256(b).hexdigest() != want[k][0]:
                changed.append(k)
    out[name] = dict(files_in_list=len(want), files_now=len(have), missing=missing[:10], new=new[:10], changed=changed[:10], n_missing=len(missing), n_new=len(new), n_changed=len(changed))
    print(name, "list", len(want), "now", len(have), "missing", len(missing), "new", len(new), "changed", len(changed), missing[:3], new[:3], changed[:3])
limit = datetime.datetime(2026, 12, 24, 3, 50).timestamp()                             # the PC runs on JST
late, n, last = [], 0, (0, "")
for d, _, files in os.walk(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model")):
    for f in files:
        q = os.path.join(d, f)
        m = os.path.getmtime(q)
        n += 1
        last = max(last, (m, q))
        if m > limit:
            late.append(q)
out["round_1_folder"] = dict(files=n, newer_than_03_50=late, newest=last[1], newest_time=datetime.datetime.fromtimestamp(last[0]).strftime("%Y-%m-%d %H:%M:%S"))
print("part7\\model: %d files, newer than 24 December 03:50: %d; newest %s (%s)" % (n, len(late), last[1], out["round_1_folder"]["newest_time"]))
json.dump(out, open(os.path.join(HERE, "check_packages.json"), "w"), indent=1)
