# -*- coding: utf-8 -*-
"""Recount of the first code (Part VIII, round 1): SHA-256 of every stored row file, so that the recount refers to a fixed state.
usage: manifest.py <output json> [<older manifest to compare with>]
Reads only first\\rows\\ and first\\ROWS8.md."""
import hashlib
import json
import os
import sys
import time

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
ROWS = os.path.join(FIRST, "rows")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


files = {}
for dp, dn, fn in os.walk(ROWS):
    for f in sorted(fn):
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, ROWS).replace("\\", "/")
        files[rel] = dict(sha256=sha(p), bytes=os.path.getsize(p), written=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p))))
allh = hashlib.sha256("\n".join("%s %s" % (k, files[k]["sha256"]) for k in sorted(files)).encode()).hexdigest()
out = dict(what="SHA-256 of the first code's stored row files", made_by="recount_first", time=time.strftime("%Y-%m-%d %H:%M:%S"),
           rows_folder=ROWS, number_of_files=len(files), sha256_of_the_sorted_list=allh, rows8_md_sha256=sha(os.path.join(FIRST, "ROWS8.md")),
           plan_sha256=sha(os.path.join(os.path.dirname(FIRST), "PLAN8.md")), files={k: files[k] for k in sorted(files)})
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), indent=0, ensure_ascii=False)
print(out["time"], "files", len(files), "bytes", sum(v["bytes"] for v in files.values()), "list sha256", allh)
print("ROWS8.md", out["rows8_md_sha256"])
print("PLAN8.md", out["plan_sha256"])
if len(sys.argv) > 2:
    old = json.load(open(sys.argv[2], encoding="utf-8"))
    a, b = old["files"], files
    print("against", sys.argv[2], ": new", sorted(set(b) - set(a)), "gone", sorted(set(a) - set(b)), "changed", [k for k in a if k in b and a[k]["sha256"] != b[k]["sha256"]])
