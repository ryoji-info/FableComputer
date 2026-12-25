# -*- coding: utf-8 -*-
"""queue3.py - runs jobs of mine one after the other (one lane). usage: queue3.py <lane name> <pid to wait for, or 0> "<script args>=<log>" ..."""
import datetime
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
lane, pid, jobs = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
log = open(os.path.join(HERE, "queue3_%s.log" % lane), "a", encoding="utf-8")
say = lambda s: (log.write("%s %s\n" % (datetime.datetime.now().strftime("%H:%M:%S"), s)), log.flush())
if pid:
    import ctypes
    h = ctypes.windll.kernel32.OpenProcess(0x00100000, False, pid)              # SYNCHRONIZE: a blocking wait, no loop
    say("waits for process %d" % pid)
    if h:
        ctypes.windll.kernel32.WaitForSingleObject(h, 0xFFFFFFFF)
env = dict(os.environ, OMP_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")
for j in jobs:
    args, out = j.split("=")
    say("start %s" % args)
    with open(os.path.join(HERE, out), "w", encoding="utf-8") as f:
        a = args.split()
        r = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT, env=env)
    say("end   %s, exit code %d" % (args, r.returncode))
say("lane empty")
