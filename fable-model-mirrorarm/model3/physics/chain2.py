# -*- coding: utf-8 -*-
"""chain2.py (physics check of round 3, second subagent, 24 December 2026): runs jobs one after the other, writes what each prints to <stem>.out and a line per start and end to <chain>.log.
A job whose .json exists already is left out (nothing is overwritten).
usage: python chain2.py <chain name>      the lists are below"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
R = lambda stem, *a: (stem, ["r1.py", stem] + list(a))
F = lambda stem, tau: (stem, ["p2_float.py", tau, stem])

CHAINS = {
    # strips that are not held: 64 rows each
    "chainF": [F("p2_float_85", "0.85"), F("p2_float_40", "0.40")],
    # first a repetition of a stored run of the subagent before me (test of what is taken over), then the runs that were still missing
    "chainG": [
        R("rep_a85_076_85_p1", "arm=A85", "tau=0.85", "tc=2.5", "lam=0,1"),
        R("runs_a85s_076_40_p1_tenth", "arm=A85S", "tau=0.40", "tc=2.25,2.5,2.75", "clock=0.36375,0.375,0.38625"),
        R("levs_076_85_p1", "arm=A85S", "tau=0.85", "tc=2.5", "lam=9"),
        R("levs_076_40_p1", "arm=A85S", "tau=0.40", "tc=2.5", "lam=9"),
        R("lev_076_85_p1_tenth", "arm=A85", "tau=0.85", "tc=2.25,2.75", "lam=9"),
        R("lev_076_40_p1_tenth", "arm=A85", "tau=0.40", "tc=2.25,2.75", "lam=9"),
        R("lev_076_85_p0", "arm=A85", "tau=0.85", "tc=2.5", "lam=9", "power=0"),
        R("lev_076_40_p0", "arm=A85", "tau=0.40", "tc=2.5", "lam=9", "power=0"),
        R("runs_a85_100_85_p1", "arm=A85", "tau=0.85", "tc=2.5", "s=1.0"),
        R("runs_a85_100_40_p1", "arm=A85", "tau=0.40", "tc=2.5", "s=1.0"),
        R("lev_076_85_p1_fine", "arm=A85", "tau=0.85", "tc=2.5", "lam=0,0.25,0.5,0.75,1", "dx=3.5", "dt=0.004", "dp=0.2"),
        R("lev_076_40_p1_fine", "arm=A85", "tau=0.40", "tc=2.5", "lam=0,0.25,0.5,0.75,1", "dx=3.5", "dt=0.004", "dp=0.2"),
    ],
}


def log(name, s):
    with open(os.path.join(HERE, name + ".log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + s + "\n")


if __name__ == "__main__":
    name = sys.argv[1]
    log(name, "chain starts, process %d, threads %s" % (os.getpid(), os.environ.get("OMP_NUM_THREADS")))
    for stem, a in CHAINS[name]:
        if os.path.exists(os.path.join(HERE, stem + ".json")):
            log(name, stem + ": .json exists already, left out")
            continue
        log(name, stem + " starts")
        with open(os.path.join(HERE, stem + ".out"), "w", encoding="utf-8") as f:
            p = subprocess.run([PY, "-B", "-X", "utf8", os.path.join(HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        log(name, "%s ended, exit code %d, .json %s" % (stem, p.returncode, "written" if os.path.exists(os.path.join(HERE, stem + ".json")) else "MISSING"))
    log(name, "chain ended")
