# T2, extra: the third program ran the final design with the drift 0.05975 (0.5 x 0.11950), this code runs it with 0.059611 (0.5 x 0.119222).  What does that change?
import os, sys, cmath, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import torch
torch.set_num_threads(2)
import contact_second as C, contact_fast as CF
f2 = 0.05975 / C.JTH
e = CF.FastEngine([C.row(s, 0.060, f) for f in (0.5, f2) for s in (-0.20, 0.40)], dev="cpu", m=1704); r = e.run(3 * C.P.SLOT + 1.0); Z, um, uf = C.read_rows(e, r, 3); z = Z[:, 2, 0]
for i, b in ((0, 0), (1, 1)):
    print("bit %d: drift 0.059611 -> 0.05975 changes the wave (read end 38.864, 240 cells) by %+.2f %% and %+.2f deg, the largest fluid speed by %+.2f %%" % (b, 100 * (abs(z[i + 2]) / abs(z[i]) - 1), math.degrees(cmath.phase(z[i + 2] / z[i])), 100 * (um[i + 2] / um[i] - 1)))
print("wave for unequal bits: %.4f -> %.4f (%+.2f %%)" % (abs(z[1] - z[0]), abs(z[3] - z[2]), 100 * (abs(z[3] - z[2]) / abs(z[1] - z[0]) - 1)))
