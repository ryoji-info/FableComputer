# -*- coding: utf-8 -*-
"""u2_ladders3.py (lane pump): starts the kinetic ladder runs (u2_joined.py, stage ladder) at the points that the energy table uses (u4_energy3.json, trimmed), with the cell of u4_points3.json: supply, pump, damping resistor, the arms' part of the capacitance taken out of the tank, the seed's best phase.
usage: PY_VENV u2_ladders3.py <friction> <cells per tap> ; the kinetic program runs in PY_SYS on one thread, on the coarser grid ; written by it: u2_joined_ladder_<friction>_K<cells>c.json"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SYS = "python"
f, K = sys.argv[1], int(sys.argv[2])
o = [q for q in json.load(open(os.path.join(HERE, "u4_energy3.json")))["chosen"] if q["friction_ps"] == f and q["cells_per_tap"] == K and q["trimmed"]][0]
P = json.load(open(os.path.join(HERE, "u4_points3.json")))
c = P["cells"]["%s, %d cells" % (f, K)]
q = [r for r in P["points"] if r["friction_ps"] == f and r["K"] == K and r["pump"] == o["pump"] and r["slots"] == o["slots_per_decision"]][0]
a = ["hold=_c", "evens=1", "km=%d:%g" % (K, c["m"]), "V=%.4f" % c["V"], "pump=%.3f" % o["pump"], "rlx=%.4f" % (c["RL_ohm"] / 9.2949), "carm=%.4f" % (c["CL_fF"] / c["m"] / (2 * K)), "slots=%d" % o["slots_per_decision"], "phi0=%.2f" % ((q["phi0_deg"] + 180.0) % 180.0), "tag=_K%dc" % K]
print(f, K, a, flush=True)
env = dict(os.environ, FC_DX="7.3", FC_DP="0.3333333333", FC_THREADS="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
with open(os.path.join(HERE, "u2_joined_ladder_%s_K%dc.out" % (f[2:], K)), "w", encoding="utf-8") as g:
    r = subprocess.run([SYS, "-B", "-X", "utf8", os.path.join(HERE, "u2_joined.py"), "ladder", f] + a, stdout=g, stderr=subprocess.STDOUT, cwd=HERE, env=env)
print("return code", r.returncode)
