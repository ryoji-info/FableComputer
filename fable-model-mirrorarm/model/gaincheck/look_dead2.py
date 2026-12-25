import sys
import warnings
warnings.filterwarnings("ignore")
from tdg import *
SET = 20.0
env = {"slots": lambda t: window((t - SET) % SLOT) if t >= SET else 0.0}
ph = math.degrees(W0 * (150.0 - SET)) % 360
for ne, p, sd in (((4, 3, 4), 4, 1.0), ((8, 5, 8), 3, 1.0), ((12, 8, 12), 2, 1.0), ((24, 15, 24), 1, 1.0), ((5, 4, 5), 5, 1.0), ((8, 6, 8), 4, 1.0)):
    rows, nm = [], []
    for sig, J, A in ((-0.2, 0.05975, 0.06), (-0.2, 0.0, 0.14)):
        for src in ("density", "both"):
            rows.append(dict(geom="quarter", stack=(5, 5, 5), len=MAIN, lev={"S1": sig}, form="P", dr=[("T", 1, A, ph, "slots")], src=src, J=J))
            nm.append("J %.3f %s" % (J, src))
    d = DG(rows, ne=ne, p=p, sdiss=sd, envs=env)
    um = np.zeros(d.B)
    while d.t < SET + 40:
        if d.n % 8 == 0:
            d.check()
            um = np.maximum(um, np.abs(d.q / d.h).max((0, 1)))
        d.step1()
    print(ne, p, "npp", d.npp, "; ".join("%s: %s %.3f" % (nm[b], "ok" if np.isnan(d.dead[b]) else "DIED at %.2f" % (d.dead[b] - SET), um[b]) for b in range(d.B)), flush=True)
