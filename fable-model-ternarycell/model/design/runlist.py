# -*- coding: utf-8 -*-
"""runlist.py (lane design): runs the lines of a list file, at most n at the same time, one processor thread each, and writes start, end and exit code of each to <list>.log.
A line: <output file> | <arguments for python>.  The output file gets what the program prints.  A line whose output file exists and ends with the word given as the third field ("done" mark in <output file>.ok) is not run again.
Usage: python runlist.py <list file> <n>"""
import os
import subprocess
import sys
import time

lst, n = sys.argv[1], int(sys.argv[2])
env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
jobs = [l.strip() for l in open(lst, encoding="utf-8") if l.strip() and not l.startswith("#")]
log = open(lst + ".log", "a", encoding="utf-8")
run = []


def say(s):
    log.write(time.strftime("%H:%M:%S ") + s + "\n")
    log.flush()


while jobs or run:
    while jobs and len(run) < n:
        out, cmd = [q.strip() for q in jobs.pop(0).split("|", 1)]
        if os.path.exists(out + ".ok"):
            say("already done: " + out)
            continue
        f = open(out, "w", encoding="utf-8")
        p = subprocess.Popen([sys.executable, "-B", "-X", "utf8"] + cmd.split(), stdout=f, stderr=subprocess.STDOUT, env=env)
        say("start %d: %s" % (p.pid, cmd))
        run.append((p, out, f, time.time(), cmd))
    # wait for the first one that ends
    while True:
        ended = [r for r in run if r[0].poll() is not None]
        if ended or not run:
            break
        try:
            run[0][0].wait(timeout=2)
        except subprocess.TimeoutExpired:
            pass
    for r in ended:
        r[2].close()
        run.remove(r)
        say("end %d, exit code %d, %.0f s: %s" % (r[0].pid, r[0].returncode, time.time() - r[3], r[4]))
        if r[0].returncode == 0:
            open(r[1] + ".ok", "w").write(time.strftime("%Y-%m-%d %H:%M:%S"))
say("list done")
