# -*- coding: utf-8 -*-
"""Runs several scripts of this folder one after the other while with_gpu.py holds the graphics processor once; each writes its own log (as this morning's batch.py).
usage (through with_gpu.py): batch2.py <script> [arguments] [+ <script> [arguments] ...]"""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", HA_DEVICE="cuda"); bad = 0; jobs = [[]]
for a in sys.argv[1:]:
    jobs.append([]) if a == "+" else jobs[-1].append(a)
for j in jobs:
    t0 = time.time(); log = os.path.join(HERE, os.path.splitext(j[0])[0] + "_run.log")
    with open(log, "a", encoding="utf-8") as f:
        rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, j[0])] + j[1:], stdout=f, stderr=subprocess.STDOUT, env=env)
    print("%s %s: exit code %d, %.0f s" % (time.strftime("%H:%M:%S"), " ".join(j), rc, time.time() - t0), flush=True); bad += rc != 0
sys.exit(1 if bad else 0)
