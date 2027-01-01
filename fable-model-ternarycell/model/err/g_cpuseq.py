# -*- coding: utf-8 -*-
"""g_cpuseq.py: one processor job after another, each with ONE thread, beside the card jobs of lane err's second sitting (second
subagent, 27 December 2026, 18:16).  Each line of SEQ is (out file in card\\, program and arguments); stdout goes to the out file,
so that g_chain.py finds the matching step done.  usage: PY_VENV -B -X utf8 g_cpuseq.py"""
import os, time, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
PY = "python"
SEQ = [("eval_f8x512_base.out", ["g_eval.py", "f8x512", "30", "base"]),
       ("eval_ternary_dead.out", ["g_eval.py", "ternary", "30", "dead"]),
       ("g1b_fast.out", ["g_g1b2.py", "200", "fast"]),
       ("g1b_d16.out", ["g_g1b2.py", "200", "d16"]),
       ("g1b_all.out", ["g_g1b2.py", "200", "all"])]
env = dict(os.environ, ERR_DEVICE="cpu", ERR_THREADS="1")
for out, args in SEQ:
    t0 = time.time()
    with open(os.path.join(CARD, out), "a", encoding="utf-8") as f:
        f.write("\n=== %s on the processor (1 thread) at %s\n" % (" ".join(args), time.strftime("%H:%M:%S"))); f.flush()
        rc = subprocess.call([PY, "-B", "-X", "utf8"] + args, cwd=HERE, stdout=f, stderr=subprocess.STDOUT, env=env)
    print("%s %s: exit %d after %.1f min" % (time.strftime("%H:%M:%S"), " ".join(args), rc, (time.time() - t0) / 60), flush=True)
