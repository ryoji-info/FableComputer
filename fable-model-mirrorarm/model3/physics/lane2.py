# -*- coding: utf-8 -*-
"""lane2.py (physics check of round 3, second subagent): the rest of my second lane as one list; takes the place of the queues chainI, chainK and chainM (stopped while they were waiting, nothing had started).
usage: python lane2.py <process id to wait for>      log: lane2.log"""
import os
import subprocess
import sys

import chain2 as c
from chain3 import JOBS, join

R = c.R
LIST = [
    R("runs_a85s_076_85_p1_slow", "arm=A85S", "tau=0.85", "tc=10,20", "lam=0,1"), R("runs_a85s_076_40_p1_slow", "arm=A85S", "tau=0.40", "tc=10,20", "lam=0,1"),                      # slower cooling (source 47)
    R("runs_a85s_076_85_p1_rare", "arm=A85S", "tau=0.85", "tc=2.5,5,10", "lam=0,1", "tee=0.166018"), R("runs_a85s_076_40_p1_rare", "arm=A85S", "tau=0.40", "tc=2.5,5,10", "lam=0,1", "tee=0.166018"),   # collisions half as frequent
    ("p1_memory", ["p1_memory.py", "p1_memory"]),
] + JOBS[8:] + [("p2_pairs_40", ["p2_pairs.py", "0.40", "p2_pairs_40"])]
if __name__ == "__main__":
    n, pid = "lane2", int(sys.argv[1])
    c.log(n, "waits for process %d ; list: %s" % (pid, ", ".join(q[0] for q in LIST)))
    join(pid)
    for stem, a in LIST:
        c.log(n, stem + " starts")
        with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
            p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
    c.log(n, "lane ended")