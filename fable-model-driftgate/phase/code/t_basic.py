import sys, os, time, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
c = P.G0()
print("G0", c["st_nm"], c["L_nm"], c["K"], c["fund_check"], "vS", c["vS"])
print("Kpoly err", P.Kpoly(c["C"][0])[1], P.Kpoly(c["C"][1])[1])
t0 = time.time()
gi = P.GI()
L = P.Lin(gi, 0.10, visc=False); L.steady(); print("GI inv J=0.1", L.eig(), L.res, L.m, time.time() - t0)
t0 = time.time()
L = P.Lin(gi, 0.10, visc=True); L.steady(); print("GI vis J=0.1", L.eig(), L.res, L.m, time.time() - t0)
L = P.Lin(c, 0.05, visc=True); L.steady(); print("G0 vis J=0.05", L.eig(), L.res, L.m, time.time() - t0)
