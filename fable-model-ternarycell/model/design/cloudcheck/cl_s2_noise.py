# Copy of part8\cloud\part8-cloud-model\model\s2_noise.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line, and the module name (cl_tern3 in place of tern3)
# -*- coding: utf-8 -*-
"""s2_noise.py: single arms with thermal noise and a gated clock (tern3.py), for the ternary cell and rows of cells.  Strip-read arm, 100 cells per half, one friction time per call.
Rows: 8 gate sequences (burst present or absent in each slot) x 2 held level sets (Part VII's bit 1 = H, bit 0 = L): 16 rows without noise, and R copies of each with thermal noise of the fluid at 353 K
(Part VII's noise at the given scale, held over two time steps as in the package's leap.py).  Slot 0 starts from rest and is not used.
Usage: python3 s2_noise.py <path to model3/design> <friction time> <out.npz> [threads] [copies] [noise scale] [seed]"""
import sys
import time

import numpy as np
import torch

sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import cl_tern3 as tern3
from cl_tern3 import HI, LO

ps = float(sys.argv[2])
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 2)
R = int(sys.argv[5]) if len(sys.argv) > 5 else 15
scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
ns = tern3.load(sys.argv[1])
S = 7
SEQ = np.array([[1, 1, 1, 1, 1, 1, 1], [1, 0, 1, 0, 1, 0, 1], [0, 1, 0, 1, 0, 1, 0], [1, 1, 0, 0, 1, 1, 0], [0, 0, 1, 1, 0, 0, 1], [1, 0, 0, 1, 1, 1, 0], [0, 1, 1, 0, 1, 0, 0], [0, 0, 0, 1, 0, 1, 1]])
rows, gate, lev, seq, noisy = [], [], [], [], []
for c in range(R + 1):
    for q in range(len(SEQ)):
        for b, lv in enumerate((LO, HI)):
            rows.append(tern3.row(ns, ps, *lv, nslot=S))
            gate.append(SEQ[q]); lev.append(b); seq.append(q); noisy.append(c > 0)
th = ns["theta_of"](scale) * np.array(noisy, float)
t = time.time()
r = ns["run3"](rows, N=100, nslot=S, gate=np.array(gate), theta=th, seed=seed, hold=2, log=10000)
y = tern3.out(r)
np.savez(sys.argv[3], y=y, gate=np.array(gate), lev=np.array(lev), seq=np.array(seq), noisy=np.array(noisy), umax=r["umax"], hmin=r["hmin"], dead=r["dead"], ps=ps, scale=scale, seed=seed, clock=tern3.CLOCK[True][ps])
print("%.2f ps, noise scale %g: %d rows, %d slots, %.0f s; lost rows %d; largest speed %.3f, lowest density %.3f" % (ps, scale, len(rows), S, time.time() - t, int(np.isfinite(r["dead"]).sum()), r["umax"].max(), r["hmin"].min()), flush=True)
print("done")
