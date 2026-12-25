# -*- coding: utf-8 -*-
"""chain5.py (physics check of round 3, second subagent): pairs of arms under one strip (p2_pairs.py), one friction time behind each lane.
usage: python chain5.py <chain name> <process id to wait for>      chainJ: 0.85 ps ; chainK: 0.40 ps"""
import os
import subprocess
import sys

import chain2 as c
from chain3 import join

n, pid = sys.argv[1], int(sys.argv[2])
stem, tau = {"chainJ": ("p2_pairs_85", "0.85"), "chainK": ("p2_pairs_40", "0.40")}[n]
c.log(n, "chain5.py waits for process %d" % pid)
join(pid)
c.log(n, stem + " starts")
with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
    p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, "p2_pairs.py"), tau, stem], stdout=f, stderr=subprocess.STDOUT)
c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
