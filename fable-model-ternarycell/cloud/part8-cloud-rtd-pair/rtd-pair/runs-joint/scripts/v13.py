import os; import sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
import joint as J
tau = float(sys.argv[1])
A = J.NOMS[tau]
lam = [0.0, 1.0]
arms = [dict(lam=lam, clock=A), dict(lam=lam, clock=A, strip=("load", 0.2)), dict(lam=lam, clock=A, strip=("load_odd", 0.2)), dict(lam=lam, clock=A, strip=("node", 0.2))]
tr = J.run(2, tau, arms, [], 10.6)
t = tr["t"]
S = J.pk(t, tr["S"], 9.6, 10.6); V = J.pk(t, tr["Vs"], 9.6, 10.6) * 1e3
m = (t >= 9.6) & (t < 10.6)
P = tr["Pg"][m].mean(0) * 1e3; Ps = tr["Ps"][m].mean(0) * 1e3; T = tr["Te"][m].mean(0)
print("friction %.2f ps, clock %.3f = %.1f mV, %.0f s; gate half fixed capacitance %.4f fF (own) %.4f (other half)" % (tau, A, 2 * tr["u1"] * J.EF * A * 1e3, tr["seconds"], tr["CgRR"], tr["CgRL"]))
for k, nm in enumerate(("strip held", "0.2 fF as the package", "0.2 fF odd part only", "0.2 fF through the node equation")):
    print("%-34s" % nm + " | ".join("bit %d %.4f at %6.1f, strip %6.2f mV at %6.1f, clock power %.1f uW, strip power %.2f uW, T %.0f K" % (b, abs(S[k, b]), J.deg(S[k, b]), abs(V[k, b]), J.deg(V[k, b]), P[k, b], Ps[k, b], T[k, b]) for b in (0, 1)))
print("wave for unequal bits, strip held: %.4f" % abs(S[0, 1] - S[0, 0]))
