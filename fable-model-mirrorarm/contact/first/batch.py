# -*- coding: utf-8 -*-
"""Runs several scripts of this folder one after the other while with_gpu.py holds the graphics processor once; each writes its own log.
usage (through with_gpu.py): batch.py <name> [<name> ...]      names: below.  A script that fails does not stop the next one."""
import os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
JOBS = dict(gpu=(["t_gpu.py", "cuda"], "t_gpu_cuda.log"), t1=(["t1_regression.py", "cuda", "copy"], "t1_regression_cuda.log"), small=(["small_signal.py", "run"], "small_signal_run.log"),
            rest=(["step2_rest.py", "run"], "step2_rest.log"), held=(["step1_held.py", "run"], "step1_held_run.log"), time=(["t_time.py", "cuda"], "t_time_cuda.log"))
env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", HA_DEVICE="cuda"); bad = 0
for n in sys.argv[1:]:
    cmd, log = JOBS[n]; t0 = time.time()
    with open(os.path.join(HERE, log), "w", encoding="utf-8") as f:
        rc = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, cmd[0])] + cmd[1:], stdout=f, stderr=subprocess.STDOUT, env=env)
    print("%s %s: exit code %d, %.0f s" % (time.strftime("%H:%M:%S"), n, rc, time.time() - t0), flush=True); bad += rc != 0
sys.exit(1 if bad else 0)
