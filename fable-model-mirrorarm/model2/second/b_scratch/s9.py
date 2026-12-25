import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L
g = C.quarter(240, (109.967, 68.936, 109.967), stack=(2.0, 2.0, 2.0), k_edge=10)
print("Part V's quarter cell without pump, 240 cells, 10-nm edges, 0.85 ps, law M: slowest free disturbances, rate per ps @ frequency in THz")
for R in (0.0, 20.0, 57.2, 100.0, 150.0):
    for br in ("in", "out"):
        s = L.Lin(g, C.row(dict(Ss=[0.0]), law="M", R=R, tau=C.TAUS["85"]), m=1760, branch=br).modes(); s = s[s.imag > -1e-9][:7]; print("R %5.1f, end %-3s: %s" % (R, br, "; ".join("%.3f @ %.3f" % (x.real / C.F0, x.imag / C.W0) for x in s)), flush=True)
