# -*- coding: utf-8 -*-
"""g_multi.py: several steps of card\\chain.json in ONE job on the card (one hold of the lock), so that short steps do not each give the
card away for a turn; the card is shared by three lanes from 18:18 JST.  Second subagent of lane err's second sitting, 18:22.
usage (inside with_gpu.py): PY_VENV -B -X utf8 g_multi.py <budget minutes> <step name> ...
Every named step that is not done runs as a subprocess with the step's arguments (stdout to the step's .out file); a training gets
minutes=<what is left of the budget>; no step starts when less than 1.5 minutes are left.  Prints MULTI DONE when all are done."""
import os, sys, json, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
PY = "python"
budget = float(sys.argv[1]); names = sys.argv[2:]
steps = {s["name"]: s for s in json.load(open(os.path.join(CARD, "chain.json"), encoding="utf-8"))["steps"]}
t0 = time.time()


def done(s):
    d = s["done"]; p = os.path.join(HERE, d["file"])
    return os.path.exists(p) and d["text"] in open(p, encoding="utf-8", errors="replace").read()


for n in names:
    s = steps[n]
    if done(s):
        continue
    left = budget - (time.time() - t0) / 60
    if left < 1.5:
        break
    args = list(s["args"])
    if args[0] == "g_train.py":
        args.append("minutes=%.2f" % (left - 0.3))
    elif args[0] in ("g_eval.py", "g_d3all.py", "g_g5.py", "g_g1b2.py"):
        i = 2 if args[0] == "g_eval.py" else 1
        args[i] = "%.2f" % (left - 0.3)
    env = dict(os.environ, ERR_DEVICE="cpu") if s.get("cpu") else None
    with open(os.path.join(CARD, s["out"]), "a", encoding="utf-8") as f:
        f.write("\n=== %s inside g_multi at %s (%.1f min left)\n" % (n, time.strftime("%H:%M:%S"), left)); f.flush()
        rc = subprocess.call([PY, "-B", "-X", "utf8"] + args, cwd=HERE, stdout=f, stderr=subprocess.STDOUT, env=env)
    print("%s %s: exit %d, done %s" % (time.strftime("%H:%M:%S"), n, rc, done(s)), flush=True)
    if not done(s):
        break
print("MULTI DONE" if all(done(steps[n]) for n in names) else "multi: not all done", time.strftime("%H:%M:%S"), flush=True)
