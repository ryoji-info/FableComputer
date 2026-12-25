# -*- coding: utf-8 -*-
"""Several scripts of this folder one after the other inside ONE hold of the card (one with_gpu.py call): jobs4.py "tests4.py run noise" "loop4.py" "drive4.py go 300 tune:HS-85"
Stops at the first one that fails.  Every script runs as a process of its own with -B -X utf8."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
for c in sys.argv[1:]:
    a = c.split(); t = time.time(); print(time.strftime("[%H:%M:%S]"), "start:", c, flush=True); rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, a[0])] + a[1:]); print(time.strftime("[%H:%M:%S]"), "end: %s, exit code %d, %.0f s" % (c, rc, time.time() - t), flush=True)
    if rc:
        sys.exit(rc)
