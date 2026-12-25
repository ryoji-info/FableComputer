# -*- coding: utf-8 -*-
"""chain6.py (physics check of round 3, second subagent): what the heat of one slot leaves for the next (p1_memory.py), behind another chain.
usage: python chain6.py chainM <process id to wait for>"""
import os
import subprocess
import sys

import chain2 as c
from chain3 import join

n, pid = sys.argv[1], int(sys.argv[2])
stem, a = {"chainM": ("p1_memory", ["p1_memory.py", "p1_memory"])}[n]
c.log(n, "chain6.py waits for process %d" % pid)
join(pid)
c.log(n, stem + " starts")
with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
    p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
