# -*- coding: utf-8 -*-
"""Starts common/with_gpu.py at the moment at which the graphics processor is free.  with_gpu.py looks at the lock only every 20 s; a job that is started just when the lock is
released gets it at once, so waiting jobs can wait for hours.  This starter watches the lock file (reading only) and starts with_gpu.py when the file is gone; the lock is taken,
written and removed by with_gpu.py alone, and only one job runs at a time as before.
usage: gpu_go.py <tag> <command ...>       (the same as with_gpu.py)"""
import importlib.util, json, os, subprocess, sys, time
COMMON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common"); WG = os.path.join(COMMON, "with_gpu.py")
spec = importlib.util.spec_from_file_location("with_gpu", WG); W = importlib.util.module_from_spec(spec); spec.loader.exec_module(W)
tag, cmd = sys.argv[1], sys.argv[2:]; t0 = time.time()


def holder():
    try:
        return json.load(open(W.LOCK, encoding="utf-8"))
    except Exception:
        return None


while True:
    if os.path.exists(W.LOCK):
        h = holder()
        if h is None or W.alive(h.get("pid", -1)):
            time.sleep(0.2); continue
    waited = time.time() - t0; mine = False
    p = subprocess.Popen([sys.executable, "-B", "-X", "utf8", WG, tag] + cmd)
    for _ in range(40):
        time.sleep(0.25); h = holder()
        if p.poll() is not None or h and h.get("tag") == tag:
            mine = True
        if mine or h:
            break
    if mine:
        print("gpu_go: %s started after %.0f s" % (tag, waited), flush=True); sys.exit(p.wait())
    p.kill(); p.wait()                                   # another job was faster; this with_gpu.py only waits and holds nothing
