import os; import sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a85 import A85, fluid_linear
t0 = time.time()
for tau in (0.85, 0.40):
    for k in (0.0, 0.40, 0.45, 0.50, 0.55, 0.60, 1.0):
        z = fluid_linear(A85, tau, 200, k)
        print("fluid, weak clock, friction %.2f ps, kappa %.2f: sizes %.3f %.3f, wave for unequal bits per clock %.3f" % (tau, k, abs(z[0]), abs(z[1]), abs(z[1] - z[0])))
print("%.0f s" % (time.time() - t0))
