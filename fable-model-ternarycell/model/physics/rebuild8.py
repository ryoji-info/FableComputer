# -*- coding: utf-8 -*-
"""rebuild8.py: runs the reading and writing programs of this lane one after another (PY_VENV); each one's output goes into its .out file.  usage: python rebuild8.py"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("p1_compare8", "p3_scale8", "p2_noise_sum8", "t_noise_form8", "p2_rows_sum8", "p3_reader8", "p67_8", "p4_text8", "p8_components8", "make_report8", "make_paper8"):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, p + ".py")], capture_output=True, text=True, encoding="utf-8")
    open(os.path.join(HERE, p + ".out"), "w", encoding="utf-8").write(r.stdout + r.stderr)
    last = (r.stdout.strip().split("\n") or [""])[-1]
    print("%-16s exit %d  %s" % (p, r.returncode, last if r.returncode == 0 else r.stderr.strip().split("\n")[-1]))
