# -*- coding: utf-8 -*-
"""second sitting: as runq.py, but several runners can share one list.  A job is taken by creating logs\\<tag>.claim, so no job runs twice.  At most two runners are started (rule 5).
usage: runq2.py <list file> [<process id to wait for before the first job>]
lines of the list:  <tag> | <script and arguments> [| <folder>] [| after <tag>]     (after: only when that job has ended with exit 0)"""
import ctypes
import datetime
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, "logs")
now = lambda: datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", PYTHONDONTWRITEBYTECODE="1")


def note(s):
    print(s, flush=True)
    with open(os.path.join(LOGS, "runs.txt"), "a", encoding="utf-8") as f:
        f.write(s + "\n")


if len(sys.argv) > 2:                                                                  # wait (without polling) for the end of another process of mine
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x00100000, False, int(sys.argv[2]))
    if h:
        k.WaitForSingleObject(h, 0xFFFFFFFF)
        k.CloseHandle(h)

while True:
    job = None
    for line in open(sys.argv[1], encoding="utf-8-sig"):
        p = [q.strip() for q in line.split("|")]
        if len(p) < 2 or line.startswith("#") or os.path.exists(os.path.join(LOGS, p[0] + ".claim")):
            continue
        need = [q[6:].strip() for q in p[2:] if q.startswith("after ")]
        if any(not os.path.exists(os.path.join(LOGS, n + ".done")) for n in need):
            continue
        try:
            with open(os.path.join(LOGS, p[0] + ".claim"), "x") as f:
                f.write(now())
        except FileExistsError:
            continue
        job = p
        break
    if job is None:
        break
    folder = next((q for q in job[2:] if not q.startswith("after ")), HERE)
    cmd, t0 = job[1].split(), time.time()
    with open(os.path.join(LOGS, job[0] + ".log"), "w", encoding="utf-8") as f:
        p = subprocess.Popen([sys.executable, "-B", "-X", "utf8", os.path.join(folder, cmd[0])] + cmd[1:], stdout=f, stderr=subprocess.STDOUT, env=env, cwd=folder)
        note("%s  start  %-22s pid %d  %s" % (now(), job[0], p.pid, " ".join(cmd)))
        r = p.wait()
    note("%s  end    %-22s exit %d, %.0f s" % (now(), job[0], r, time.time() - t0))
    if r == 0:
        open(os.path.join(LOGS, job[0] + ".done"), "w").close()
note("%s  a runner of %s has no more work" % (now(), os.path.basename(sys.argv[1])))
