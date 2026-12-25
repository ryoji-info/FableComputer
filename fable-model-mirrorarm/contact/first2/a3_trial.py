# -*- coding: utf-8 -*-
"""Step A, third test: the ten rows of this morning's trial of the driver (first/tiny: contact 57.2 ohm um, clock 0.140, 17 slots, switching bits, with and without noise) through the worker of
rows2_first.py of this folder, on the processor, against the stored results of this morning (graphics processor).  A regression of the whole path; the counts of these rows are not used.
usage: a3_trial.py run      (processor, 2 threads)
       a3_trial.py read"""
import json, os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TINY = os.path.join(HERE, "..", "first", "tiny"); JF, OF = os.path.join(HERE, "a3_trial.job.json"), os.path.join(HERE, "a3_trial.json")
load = lambda f: json.load(open(f, encoding="utf-8"))
if sys.argv[1] == "run":
    a, b = load(os.path.join(TINY, "tune_0.job.json")), load(os.path.join(TINY, "test_0.job.json")); assert {k: v for k, v in a.items() if k != "rows"} == {k: v for k, v in b.items() if k != "rows"}
    json.dump(dict(a, rows=a["rows"] + b["rows"]), open(JF, "w"), indent=0); env = dict(os.environ, HA_DEVICE="cpu", OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    sys.exit(subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, "rows2_first.py"), "worker", JF, OF], env=env))
new = load(OF); old = {}
for f in ("tune_0.json", "test_0.json"):
    d = load(os.path.join(TINY, f)); print("%s: stored from %s" % (f, d["device"]))
    for i, r in enumerate(d["job"]["rows"]):
        old[r["tag"]] = (r, np.array(d["Zre"][i]) + 1j * np.array(d["Zim"][i]), d["umax"][i], d["slow0"][i], d["slow1"][i])
big = [0.0, 0.0, 0.0]
for i, r in enumerate(new["job"]["rows"]):
    o = old[r["tag"]]; assert o[0] == r; z = np.array(new["Zre"][i]) + 1j * np.array(new["Zim"][i])
    e = [float(np.abs(z - o[1]).max()), abs(new["umax"][i] - o[2]), max(abs(new["slow0"][i] - o[3]), abs(new["slow1"][i] - o[4]))]; big = [max(x, y) for x, y in zip(big, e)]; print("%-28s largest difference: phasor %.1e (of 85), largest speed %.1e, slowest wave %.1e" % (r["tag"], *e))
print("%d rows, %s, %.0f s; largest differences: phasor %.1e, speed %.1e, slowest wave %.1e -> %s" % (len(new["job"]["rows"]), new["device"], new["seconds"], *big, "passed (1e-12)" if max(big) < 1e-12 else "FAILED"))
