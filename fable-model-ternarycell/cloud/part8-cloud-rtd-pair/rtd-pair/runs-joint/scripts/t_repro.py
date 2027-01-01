# reproduction of the stored row "strip held" of p2_float_85 / _40 (kin3.Arm3, unchanged), and timing on this machine
import sys, time
sys.path.insert(0, sys.argv[1])
sys.dont_write_bytecode = True
import numpy as np, torch
torch.set_num_threads(4)
from kin3 import NOMS, Arm3, deg
tau = float(sys.argv[2]); T_end = float(sys.argv[3]) if len(sys.argv) > 3 else 10.6
rows = [dict(lam=float(b), A=NOMS[tau]) for b in (0, 1)]
a = Arm3(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=2.5)
o = a.run3(T_end=T_end)
S = o["S"][:, -1]
print("friction %.2f ps, clock %.3f: strip held: bit 0 %.4f at %.1f deg, bit 1 %.4f at %.1f deg, wave for unequal bits %.4f ; power %.1f %.1f uW ; %.0f s for %d rows, %d steps; N %d, dx %.2f" % (
    tau, NOMS[tau], abs(S[0]), deg(S[0]), abs(S[1]), deg(S[1]), abs(S[1] - S[0]), o["P"][0, -1] * 1e6, o["P"][1, -1] * 1e6, o["seconds"], len(rows), int(T_end / 0.005), a.N, a.dx))
print("per period |S| bit0:", " ".join("%.3f" % abs(x) for x in o["S"][0]))
