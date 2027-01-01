# the retimed pair alone: Part IV's own input, and the first part's counts again at 1.000 THz
import os; import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np, math
import joint as J
job = sys.argv[1]
if job == "own":
    for th in (45.0,):
        P = [dict(m=1.0, V=0.94, pump=0.25, theta=math.radians(th), ton=8.0, edge=3.0, seed=np.array([0.4, -0.4, 0.04, -0.04]), seed_ph=0.0, seed_t0=0.0, seed_t1=11.59, seed_tau=0.5)]
        tr = J.run(4, 0.85, [], P, 24.0)
        t = tr["t"]
        for w0 in (8, 10, 12, 14, 16, 18, 20, 22):
            z = J.phasor(t, tr["Vp"][:, 0], w0, w0 + 1.0)
            print("%2d-%2d ps: " % (w0, w0 + 1) + "  ".join("%6.1f mV at %6.1f" % (abs(v) * 1e3, J.deg(v)) for v in z) + "   supply %.2f mA" % tr["Isup"][(t >= w0) & (t < w0 + 1), 0, 0].mean())
elif job == "scan":
    # which phase of the input does the pair follow best?  noise-free growth from a small input at 8 phases
    ph = np.arange(0, 180, 22.5)
    P = [dict(m=1.0, V=0.94, pump=0.25, theta=math.radians(45.0), ton=8.0, edge=3.0, seed=0.02, seed_ph=ph, seed_t0=0.0, seed_t1=11.59, seed_tau=0.5)]
    tr = J.run(len(ph), 0.85, [], P, 20.0)
    t = tr["t"]
    for w0 in (10, 12, 13, 14, 16, 19):
        z = J.phasor(t, tr["Vp"][:, 0], w0, w0 + 1.0)
        print("%2d-%2d ps: " % (w0, w0 + 1) + "  ".join("%6.1f@%4.0f" % (abs(v) * 1e3, J.deg(v)) for v in z))
