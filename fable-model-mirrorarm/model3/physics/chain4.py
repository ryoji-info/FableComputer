# -*- coding: utf-8 -*-
"""chain4.py (physics check of round 3, second subagent): takes the place of chain3.py, which I stopped at 18:10:19 while it was still waiting (it had started nothing).  The jobs of chain3.py, with the test of the strip that is not held in front,
and split in two lists, so that the lane that is free first takes the next list.
usage: python chain4.py <chain name> <process id to wait for or 0>
  chainH: after chain G ; chainI: after chain F"""
import os
import subprocess
import sys

import chain2 as c
from chain3 import JOBS, join

T = [("t_float_lin", ["t_float_lin.py", "run"])]
short, wide = JOBS[:6], JOBS[6:]                                              # wide: levA/levB 0.85, levA/levB 0.40
LISTS = {"chainH": T + short + wide[:2], "chainI": wide[2:]}

if __name__ == "__main__":
    n, pid = sys.argv[1], int(sys.argv[2])
    c.log(n, "chain4.py waits for process %d" % pid)
    if pid:
        join(pid)
    c.log(n, "chain starts, process %d, threads %s" % (os.getpid(), os.environ.get("OMP_NUM_THREADS")))
    for stem, a in LISTS[n]:
        if os.path.exists(os.path.join(c.HERE, stem + ".json")):
            c.log(n, stem + ": .json exists already, left out")
            continue
        c.log(n, stem + " starts")
        with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
            p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
    c.log(n, "chain ended")
