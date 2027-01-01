# -*- coding: utf-8 -*-
"""venv_check.py (lane design): the programs that need only numpy and scipy once more, with the Python that runs this file (meant for PY_VENV), in the subfolder venv_check\\, and a comparison of every number with the lane's results made by PY_SYS.
Nothing outside venv_check\\ and venv_check.txt is written; predictions8.json stays as stored."""
import json
import os
import shutil
import subprocess
import sys
import time

import numpy
import scipy

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "venv_check")
os.makedirs(D, exist_ok=True)
inp = ["free8_85_100.npz", "free8_40_100.npz", "free8_85_200.npz", "free8_40_200.npz", "noise8_85_100.json", "noise8_40_100.json", "noise8_85_200.json", "noise8_40_200.json", "p7codes.json", "q_d_85.npz", "q_d_40.npz"] + [
    "q_b_%s_%s.json" % (k, q) for k in ("slot", "nslot", "read", "p7") for q in ("85", "40")]
prog = ["sets8.py", "read8.py", "table8.py", "predict8.py", "q_d_read.py", "q_efg.py", "q_b_read.py", "q_d_budget.py", "q_a8_read.py"]
for f in inp + prog:
    shutil.copyfile(os.path.join(HERE, f), os.path.join(D, f))
t = time.time()
for a in (["table8.py"], ["predict8.py", "predictions8.json"], ["q_d_read.py"], ["q_efg.py"], ["q_b_read.py"], ["q_d_budget.py"], ["q_a8_read.py"]):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(D, a[0])] + a[1:], capture_output=True, text=True, encoding="utf-8")
    print("%s: exit code %d, %.0f s%s" % (a[0], r.returncode, time.time() - t, "" if r.returncode == 0 else "\n" + r.stderr[-800:]), flush=True)
worst = {}


def cmp(a, b, path, f):
    if isinstance(a, dict):
        for k in a:
            if k in b:
                cmp(a[k], b[k], path + "/" + str(k), f)
            elif k not in ("own_rows",):
                worst[f][2].append(path + "/" + str(k))
    elif isinstance(a, list):
        for i, (x, y) in enumerate(zip(a, b)):
            cmp(x, y, path + "/%d" % i, f)
    elif isinstance(a, (int, float)) and not isinstance(a, bool) and isinstance(b, (int, float)):
        worst[f][0] += 1
        d = abs(a - b) / max(abs(a), abs(b), 1e-6)
        if d > worst[f][1]:
            worst[f][1] = d
            worst[f][3] = path


files = ["tables8.json", "predictions8.json", "q_d_exact.json", "q_efg.json", "q_b.json", "q_d_budget.json", "q_a8_read.json"]
for f in files:
    worst[f] = [0, 0.0, [], ""]
    cmp(json.load(open(os.path.join(HERE, f), encoding="utf-8")), json.load(open(os.path.join(D, f), encoding="utf-8")), "", f)
    print("%s: %d numbers, largest relative difference %.1e at %s; keys missing %s" % (f, worst[f][0], worst[f][1], worst[f][3], worst[f][2][:5]))
s = "Python %s, numpy %s, scipy %s: %d numbers of %d files agree with a largest relative difference of %.1e." % (sys.version.split()[0], numpy.__version__, scipy.__version__, sum(v[0] for v in worst.values()), len(files), max(v[1] for v in worst.values()))
print(s)
open(os.path.join(HERE, "venv_check.txt"), "w", encoding="utf-8").write(s)
