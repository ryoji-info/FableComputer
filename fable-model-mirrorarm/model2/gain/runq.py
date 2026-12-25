# -*- coding: utf-8 -*-
"""second sitting: runs commands one after the other and keeps their output.
Every command gets its own log (logs\\<tag>.log); logs\\runs.txt gets one line at the start and one at the end (clock, tag, exit code, seconds, command), so that one can see later whether the run behind a result file ended.
usage: runq.py <queue file>      lines of the queue file:   <tag> | <script and arguments> [| <folder of the script, default this folder>]     lines that start with # are left out
The queue file is read again before every command, so commands can be added or taken out while it runs; a tag that has already run in this queue is not run twice."""
import datetime
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, "logs")
os.makedirs(LOGS, exist_ok=True)
now = lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")


def note(s):
    print(s, flush=True)
    with open(os.path.join(LOGS, "runs.txt"), "a", encoding="utf-8") as f:
        f.write(s + "\n")


done = set()
while True:
    jobs = []
    for line in open(sys.argv[1], encoding="utf-8-sig"):
        p = [q.strip() for q in line.split("|")]
        if len(p) >= 2 and not line.startswith("#") and p[0] not in done:
            jobs.append(p)
    if not jobs:
        break
    tag, cmd, folder = jobs[0][0], jobs[0][1].split(), jobs[0][2] if len(jobs[0]) > 2 else HERE
    done.add(tag)
    t0 = time.time()
    with open(os.path.join(LOGS, tag + ".log"), "w", encoding="utf-8") as f:
        p = subprocess.Popen([sys.executable, "-B", "-X", "utf8", os.path.join(folder, cmd[0])] + cmd[1:], stdout=f, stderr=subprocess.STDOUT, env=env, cwd=folder)
        note("%s  start  %-22s pid %d  %s" % (now(), tag, p.pid, " ".join(cmd)))
        r = p.wait()
    note("%s  end    %-22s exit %d, %.0f s" % (now(), tag, r, time.time() - t0))
note("%s  queue %s is empty" % (now(), os.path.basename(sys.argv[1])))
