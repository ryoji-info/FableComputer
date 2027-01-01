# -*- coding: utf-8 -*-
"""chain8.py <list.txt>: runs the lines of a list one after another, one thread each (lane physics).
A line:  <log name> | <program> <arguments ...>     (paths relative to this folder; '#' starts a comment)
A line whose <log name>.ok exists is skipped, so a chain can be started again after a cut-off.  Lines that are added to the list while the chain runs are taken too."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = "python"
env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
lst = os.path.join(HERE, sys.argv[1])
done = set()
while True:
    todo = [l.strip() for l in open(lst, encoding="utf-8-sig") if l.strip() and not l.strip().startswith("#")]
    todo = [l for l in todo if l not in done]
    if not todo:
        break
    line = todo[0]
    done.add(line)
    name, cmd = [v.strip() for v in line.split("|", 1)]
    ok = os.path.join(HERE, name + ".ok")
    if os.path.exists(ok):
        continue
    args = cmd.split()
    t0 = time.strftime("%H:%M:%S")
    with open(os.path.join(HERE, name + ".log"), "w", encoding="utf-8") as f:
        r = subprocess.run([PY, "-B", "-X", "utf8", os.path.join(HERE, args[0])] + args[1:], stdout=f, stderr=subprocess.STDOUT, env=env, cwd=HERE)
    msg = "%s exit %d start %s end %s" % (name, r.returncode, t0, time.strftime("%H:%M:%S"))
    print(msg, flush=True)
    open(lst + ".log", "a", encoding="utf-8").write(msg + "\n")
    if r.returncode == 0:
        open(ok, "w").write(msg)
