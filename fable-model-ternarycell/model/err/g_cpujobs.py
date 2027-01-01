# -*- coding: utf-8 -*-
"""g_cpujobs.py: short jobs of lane err's second sitting that run on the processor with ONE thread beside the card jobs (so that the
lane stays within its 2 threads), and so that they do not each give the card away for a turn.  Second subagent, 27 December 2026, 18:01.
usage: PY_VENV -B -X utf8 g_cpujobs.py <step name> ...      (names as in card\\chain.json; their stdout goes to the step's .out file,
so g_chain.py finds them done and does not run them again on the card)"""
import os, sys, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
PY = "python"
steps = {s["name"]: s for s in json.load(open(os.path.join(CARD, "chain.json"), encoding="utf-8"))["steps"]}
env = dict(os.environ, ERR_DEVICE="cpu", ERR_THREADS="1")
for name in sys.argv[1:]:
    s = steps[name]
    out = os.path.join(CARD, s["out"])
    d = s["done"]
    if os.path.exists(os.path.join(HERE, d["file"])) and d["text"] in open(os.path.join(HERE, d["file"]), encoding="utf-8", errors="replace").read():
        print(name, "already done"); continue
    t0 = time.time()
    with open(out, "a", encoding="utf-8") as f:
        f.write("\n=== %s on the processor (1 thread) at %s\n" % (name, time.strftime("%H:%M:%S"))); f.flush()
        rc = subprocess.call([PY, "-B", "-X", "utf8"] + s["args"], cwd=HERE, stdout=f, stderr=subprocess.STDOUT, env=env)
    print("%s %s: exit %d after %.1f min" % (time.strftime("%H:%M:%S"), name, rc, (time.time() - t0) / 60), flush=True)
