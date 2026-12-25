# -*- coding: utf-8 -*-
"""Runs several scripts one after the other in one turn on the graphics processor (start only through common\\with_gpu.py).
usage: batch2.py "log1.log: script1.py arg arg" "log2.log: script2.py arg" ...     each script's output goes into its log; a script that fails does not stop the others.
A step whose text starts with "choose:" is run on the processor side only (the card waits); used for rows2.py choose between two run steps."""
import os
import subprocess
import sys
import time

H = os.path.dirname(os.path.abspath(__file__)); bad = 0
for step in sys.argv[1:]:
    log, cmd = step.split(":", 1); t = time.time()
    with open(os.path.join(H, log.strip()), "a", encoding="utf-8") as f:
        f.write("======== %s   %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), cmd.strip())); f.flush()
        a = cmd.split(); rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(H, a[0])] + a[1:], stdout=f, stderr=subprocess.STDOUT)
        f.write("======== exit code %d, %.0f s\n" % (rc, time.time() - t))
    print("%s   %-60s exit code %d, %.0f s" % (time.strftime("%H:%M:%S"), cmd.strip(), rc, time.time() - t), flush=True); bad += rc != 0
sys.exit(bad)
