# -*- coding: utf-8 -*-
"""Runs every listing of this folder in the order in which they need each other, and compares what each prints with its stored log.
usage: check_all.py            needs numpy, not PyTorch
       check_all.py --write    writes the logs, tables.md and ends.md again
The listings write recount.json, count_part5.json, ends_count.json, sum_levels.json and errors_by_input.json again.  Afterwards  python unpack.py --check  in the working copy tells
whether they are the stored files byte for byte."""
import os
import subprocess
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
ORDER = ("count_conditions", "regression", "recount", "count_part5", "ends_count", "sum_levels", "sum_levels_check", "errors_by_input", "paper_tables", "paper_numbers")
write = sys.argv[1:] == ["--write"]
bad = 0


def run(*a):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, a[0])] + list(a[1:]), cwd=HERE, capture_output=True, text=True, encoding="utf-8",
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode:
        print(r.stdout[-2000:] + r.stderr[-2000:])
    return r.returncode, r.stdout


for name in ORDER:
    t0 = time.time(); fn = os.path.join(HERE, name + ".log")
    if write and name in ("paper_tables", "ends_count"):
        bad += run(name + ".py", "--write")[0] != 0
    rc, text = run(name + ".py")
    if write:
        open(fn, "w", encoding="utf-8", newline="\n").write(text); same = "written"
    else:
        same = "equal to its log" if text == open(fn, encoding="utf-8", newline="").read() else "DIFFERENT from its log"; bad += same[0] == "D"
    bad += rc != 0
    print("%-20s %5.1f s  %s%s | %s" % (name, time.time() - t0, same, "" if rc == 0 else ", STOPPED", text.strip().split("\n")[-1][:110]))
print("%d listings, %d with a problem" % (len(ORDER), bad))
sys.exit(1 if bad else 0)
