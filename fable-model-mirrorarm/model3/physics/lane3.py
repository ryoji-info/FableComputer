# -*- coding: utf-8 -*-
"""lane3.py (physics check of round 3, second subagent): both lanes in a better order (the wide and the narrow arm last).  Takes the place of chain4.py/chainH, chain5.py/chainJ and lane2.py, whose own processes I stopped; the job that was running in each lane goes on, and the new lane waits for it.
A job whose .json exists already is left out.
usage: python lane3.py one|two <process id of the job that is still running>      log: lane3_one.log, lane3_two.log"""
import os
import subprocess
import sys

import chain2 as c
from chain3 import JOBS, join

R = c.R
S = {q[0]: q for q in JOBS}
LISTS = {
    "one": [S["runs_a85s_086_85_iso"], S["runs_a85s_082_40_iso"], S["runs_a85s_080_85_p1"], S["runs_a85s_072_85_p1"], S["runs_a85s_072_40_p1"], S["runs_a85s_068_40_p1"], ("p2_pairs_85", ["p2_pairs.py", "0.85", "p2_pairs_85"]), ("p1_steady", ["p1_steady.py", "p1_steady"]),
            S["levA_076_85_p1"], S["levB_076_85_p1"]],
    "two": [R("runs_a85s_076_40_p1_slow", "arm=A85S", "tau=0.40", "tc=10,20", "lam=0,1"), R("runs_a85s_076_85_p1_rare", "arm=A85S", "tau=0.85", "tc=2.5,5,10", "lam=0,1", "tee=0.166018"), R("runs_a85s_076_40_p1_rare", "arm=A85S", "tau=0.40", "tc=2.5,5,10", "lam=0,1", "tee=0.166018"),
            ("p1_memory", ["p1_memory.py", "p1_memory"]), ("p2_pairs_40", ["p2_pairs.py", "0.40", "p2_pairs_40"]), S["levA_076_40_p1"], S["levB_076_40_p1"]],
}
if __name__ == "__main__":
    n, pid = "lane3_" + sys.argv[1], int(sys.argv[2])
    c.log(n, "waits for process %d ; list: %s" % (pid, ", ".join(q[0] for q in LISTS[sys.argv[1]])))
    if pid:
        join(pid)
    for stem, a in LISTS[sys.argv[1]]:
        if os.path.exists(os.path.join(c.HERE, stem + ".json")):
            c.log(n, stem + ": .json exists already, left out")
            continue
        c.log(n, stem + " starts")
        with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
            p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
    c.log(n, "lane ended")
