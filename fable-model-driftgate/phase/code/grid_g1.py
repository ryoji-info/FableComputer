# Grid check of the main cell G1 (viscous): threshold, regenerative gain, and the source-gate answer at +-0.1, at 240 and 480 cells.
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P
out = {}
for nc in (240, 480):
    c = P.G1()
    Jt, br, _ = P.threshold(c, True, ncell=nc, Jlo=0.10, Jhi=0.14)
    J7 = 0.7 * Jt
    L0 = P.Lin(c, 0.0, visc=True, ncell=nc); L0.steady(); zp = L0.resp()
    L7 = P.Lin(c, J7, visc=True, ncell=nc); L7.steady(); z7 = L7.resp()
    r = dict(J_th=Jt, regen_dB=20 * math.log10(abs(z7) / abs(zp)), G7=abs(z7))
    for s in (-0.1, 0.1):
        Ls = P.Lin(c, J7, s, 0.0, visc=True, ncell=nc); Ls.steady(); z = Ls.resp()
        r["src%+.1f" % s] = [20 * math.log10(abs(z) / abs(z7)), math.degrees(np.angle(z / z7))]
    out[nc] = r
    print(nc, r, flush=True)
P.save_json(os.path.join(HERE, "..", "runs", "grid_g1.json"), out)
