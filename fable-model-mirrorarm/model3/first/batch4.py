# -*- coding: utf-8 -*-
"""Several commands of this folder in one hold of the graphics processor.  usage (through with_gpu.py): batch3.py script args -- script args ...    Each command's output goes to the same output.  Stops at the first that fails.
The clock is looked at before each command: none is started when the batch has run for more than 12 minutes."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); t0 = time.time(); c = [[]]
for a in sys.argv[1:]:
    if a == "--":
        c.append([])
    else:
        c[-1].append(a)
for x in c:
    if time.time() - t0 > 720:
        print("not started, the batch has run for %.0f s: %s" % (time.time() - t0, " ".join(x)), flush=True); sys.exit(3)
    print(">>>", " ".join(x), time.strftime("%H:%M:%S"), flush=True); r = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, x[0])] + x[1:])
    if r:
        print("ended with code %d" % r, flush=True); sys.exit(r)
print("batch: %.0f s" % (time.time() - t0))
