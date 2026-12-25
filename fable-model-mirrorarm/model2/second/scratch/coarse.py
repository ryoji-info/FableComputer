import os; import sys, math, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chk_linear.py"), encoding="utf-8").read().split("S = D.sets()")[0]; exec(src.replace("__file__", repr(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "chk_linear.py"))))
S = D.sets()
for n in ("M220-G-85", "MC2-G-85", "A85-G-85", "A40-G-40"):
    st = S[n]; ex = []
    for bit in (0, 1):
        a, b = direct(st, bit, 2000), direct(st, bit, 4000); ex.append(b + (b - a) / 3)
    w0 = abs(ex[1] - ex[0]); print(n, "exact %.4f" % w0, {k: "%+.2f %%" % (100 * (abs(direct(st, 1, k) - direct(st, 0, k)) / w0 - 1)) for k in (100, 200, 400, 800)})
