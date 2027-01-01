# -*- coding: utf-8 -*-
"""g_chain.py: runs the card jobs of lane err's second sitting one after another, each through common\\with_gpu.py (one job of this lane
at a time, as rule 15 asks).  Second subagent of the sitting, 27 December 2026.

usage: PY_VENV -B -X utf8 g_chain.py            (reads card\\chain.json before every job, so the plan can be changed while it runs)
chain.json: {"steps": [{"name": ..., "tag": "err_...", "args": [program, arguments ...], "done": {"file": ..., "text": ...}, "tries": n}, ...]}
A step is done when its "done" file (relative to this folder) holds its "text"; a step that is not done after its job is started again
(a job of a training or of a driver stops after a few minutes and goes on from its store), up to "tries" jobs (default 12).
Writes card\\chain.log.  No job of its own runs on the processor beyond the job's own threads (2)."""
import os, sys, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
PY = "python"
WG = os.path.join(HERE, "..", "common", "with_gpu.py")
LOG = os.path.join(CARD, "chain.log")


def say(t):
    line = "%s %s" % (time.strftime("%H:%M:%S"), t)
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def done(s):
    d = s["done"]                                     # every step names a file and a text that mark it as done
    p = os.path.join(HERE, d["file"])
    return os.path.exists(p) and d["text"] in open(p, encoding="utf-8", errors="replace").read()


tries = {}
say("chain start, pid %d" % os.getpid())
while True:
    steps = json.load(open(os.path.join(CARD, "chain.json"), encoding="utf-8"))["steps"]
    nxt = None
    for s in steps:
        if s.get("skip"):
            continue
        if done(s):
            continue
        if tries.get(s["name"], 0) >= s.get("tries", 12):
            continue
        nxt = s; break
    if nxt is None:
        say("chain end: nothing left to run"); break
    tries[nxt["name"]] = tries.get(nxt["name"], 0) + 1
    out = os.path.join(CARD, nxt.get("out", nxt["name"] + ".out"))
    say("start %s (try %d): %s" % (nxt["name"], tries[nxt["name"]], " ".join(nxt["args"])))
    t0 = time.time()
    with open(out, "a", encoding="utf-8") as f:
        f.write("\n=== %s try %d at %s\n" % (nxt["name"], tries[nxt["name"]], time.strftime("%H:%M:%S"))); f.flush()
        pre = [] if nxt.get("cpu") else [PY, "-B", "-X", "utf8", WG, nxt["tag"]]          # "cpu": a short job on the processor, no lock
        env = dict(os.environ, **nxt.get("env", {}))
        if nxt.get("cpu"):
            env["ERR_DEVICE"] = "cpu"
        rc = subprocess.call(pre + [PY, "-B", "-X", "utf8"] + nxt["args"], cwd=HERE, stdout=f, stderr=subprocess.STDOUT, env=env)
    say("end %s: exit %d after %.1f min; done: %s" % (nxt["name"], rc, (time.time() - t0) / 60, done(nxt)))
    if rc != 0:
        tries[nxt["name"]] = tries.get(nxt["name"], 0) + 3          # a failing job is not tried many times
