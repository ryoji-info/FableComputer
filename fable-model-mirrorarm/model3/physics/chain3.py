# -*- coding: utf-8 -*-
"""chain3.py (physics check of round 3, second subagent): further runs, one after the other, after chain G has ended (same lane; chain2.py's functions).  Waits for the line "chain ended" of chainG.log by the process id of chain G (no polling: it joins that process).
A. the heat's cost of A85S: electrons held at 353 K, lengths cut for cold electrons (x 0.86 at 0.85 ps, x 0.82 at 0.40 ps, as round 2 did for A85)
B. is 0.76 also the right factor for A85S: x 0.80 and 0.72 (0.85 ps), x 0.72 and 0.68 (0.40 ps), hot, 2.5 ps of cooling
C. Part II's unit: the wide and the narrow arm (1.2088 and 0.7912 times 686 nm), nine levels, cooling 1, 2.5, 5 ps
usage: python chain3.py <process id of chain G or 0>"""
import ctypes
import os
import subprocess
import sys

import chain2 as c

R = c.R
WA, WB = "829.24", "542.76"
JOBS = [
    R("runs_a85s_086_85_iso", "arm=A85S", "tau=0.85", "tc=0", "lam=0,1", "s=0.86"),
    R("runs_a85s_082_40_iso", "arm=A85S", "tau=0.40", "tc=0", "lam=0,1", "s=0.82"),
    R("runs_a85s_080_85_p1", "arm=A85S", "tau=0.85", "tc=2.5", "lam=0,1", "s=0.80"),
    R("runs_a85s_072_85_p1", "arm=A85S", "tau=0.85", "tc=2.5", "lam=0,1", "s=0.72"),
    R("runs_a85s_072_40_p1", "arm=A85S", "tau=0.40", "tc=2.5", "lam=0,1", "s=0.72"),
    R("runs_a85s_068_40_p1", "arm=A85S", "tau=0.40", "tc=2.5", "lam=0,1", "s=0.68"),
    R("levA_076_85_p1", "arm=A85", "tau=0.85", "tc=1,2.5,5", "lam=9", "W=" + WA),
    R("levB_076_85_p1", "arm=A85", "tau=0.85", "tc=1,2.5,5", "lam=9", "W=" + WB),
    R("levA_076_40_p1", "arm=A85", "tau=0.40", "tc=1,2.5,5", "lam=9", "W=" + WA),
    R("levB_076_40_p1", "arm=A85", "tau=0.40", "tc=1,2.5,5", "lam=9", "W=" + WB),
]


def join(pid):
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x00100000, False, pid)                                # SYNCHRONIZE
    if h:
        k.WaitForSingleObject(h, 0xFFFFFFFF)
        k.CloseHandle(h)


if __name__ == "__main__":
    n = "chainH"
    c.log(n, "chain waits for process " + sys.argv[1])
    join(int(sys.argv[1]))
    c.log(n, "chain starts, process %d, threads %s" % (os.getpid(), os.environ.get("OMP_NUM_THREADS")))
    for stem, a in JOBS:
        if os.path.exists(os.path.join(c.HERE, stem + ".json")):
            c.log(n, stem + ": .json exists already, left out")
            continue
        c.log(n, stem + " starts")
        with open(os.path.join(c.HERE, stem + ".out"), "w", encoding="utf-8") as f:
            p = subprocess.run([c.PY, "-B", "-X", "utf8", os.path.join(c.HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        c.log(n, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(c.HERE, stem + ".json")) else "MISSING"))
    c.log(n, "chain ended")
