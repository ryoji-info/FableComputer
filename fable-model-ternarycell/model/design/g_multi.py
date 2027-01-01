# -*- coding: utf-8 -*-
"""g_multi.py (lane design, second sitting): several parts of g_run.py one after the other under one turn on the card.   Usage (through with_gpu.py): python g_multi.py "<part and arguments>" "<part and arguments>" ..."""
import os
import subprocess
import sys

code = 0
for a in sys.argv[1:]:
    print("== g_run.py " + a, flush=True)
    code = subprocess.call([sys.executable, "-B", "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "g_run.py")] + a.split()) or code
sys.exit(code)
