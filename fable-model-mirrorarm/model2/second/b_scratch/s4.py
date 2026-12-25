import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np, torch
torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C, lin3 as L
G = lambda ke: C.quarter(240, (109.967, 68.936, 109.967), stack=(2.0, 2.0, 2.0), k_edge=ke)
print("free 1-THz wave without pump: rate per ps, frequency in THz; quarter cell of Part V, m 1760")
for ke in (0, 10):
    for law in "MG":
        for tau in ("85", "40"):
            for R in (0.0, 20.0, 57.2, 150.0):
                if R and tau == "40": continue
                v = []
                for br in ("in", "out"):
                    s = L.Lin(G(ke), C.row(dict(Ss=[0.0]), law=law, R=R, tau=C.TAUS[tau]), m=1760, branch=br).modes()
                    w = s.imag / C.W0; k = np.where((w > 0.3) & (w < 2.0))[0][:2]; v.append(" ".join("%.4f @ %.3f" % (s[i].real / C.F0, w[i]) for i in k))
                print("edge %2d law %s tau %s R %5.1f: in: %s | out: %s" % (ke, law, tau, R, v[0], v[1]), flush=True)
