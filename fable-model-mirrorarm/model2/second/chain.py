# -*- coding: utf-8 -*-
"""Runs several commands one after the other within one hold of the card and stops at the first one that fails.
usage (through with_gpu.py): chain.py <limit in s> <script> [arguments] / <script> [arguments] / ...        LEFT in an argument = seconds left of the limit; ">file" as the last argument: standard output into logs\\file as well"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time(); limit = float(sys.argv[1]); jobs, cur = [], []
for a in sys.argv[2:] + ["/"]:
    if a == "/":
        jobs += [cur] if cur else []; cur = []
    else:
        cur.append(a)
for j in jobs:
    out = j.pop()[1:] if j[-1].startswith(">") else None; left = limit - (time.time() - t0); j = [x.replace("LEFT", "%d" % left) for x in j]; print(time.strftime("[%H:%M:%S]"), "chain: %s (%.0f s left)" % (" ".join(j), left), flush=True)
    p = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, j[0])] + j[1:], stdout=subprocess.PIPE if out else None, encoding="utf-8")
    if out:
        open(os.path.join(HERE, "logs", out), "w", encoding="utf-8").write(p.stdout); print(p.stdout, flush=True)
    if p.returncode:
        print(time.strftime("[%H:%M:%S]"), "chain: stopped, exit code %d" % p.returncode, flush=True); sys.exit(p.returncode)
print(time.strftime("[%H:%M:%S]"), "chain: done, %.0f s" % (time.time() - t0), flush=True)
