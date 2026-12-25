# -*- coding: utf-8 -*-
"""mk_near.py (lane C, round 2): input lists of variants for near2.py.   usage: mk_near.py <1|2|...>"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
w = sys.argv[1]
if w == "1":
    # x = [a, g, o, lc, i0, i1, o0, o1]
    def fam(ps, A0):
        B = [255.0, 50.0, 110.0, 250.0, -0.20, 1.0, 0.80, 0.20] if ps > 0.6 else [255.0, 50.0, 110.0, 250.0, -0.25, 1.0, 0.95, 0.20]
        L = [("MC2 levels", [255.0, 50.0, 110.0, 250.0, -0.30, 0.50, 0.50, 0.05]), ("MC3 levels", [255.0, 50.0, 110.0, 250.0, -0.30, 1.0, 1.0, 0.10]), ("base", B)]

        def v(name, **k):
            x = list(B)
            for i, q in k.items():
                x["a g o lc i0 i1 o0 o1".split().index(i)] = q
            L.append((name, x))
        for a in (235.0, 245.0, 265.0):
            v("a %g" % a, a=a)
        for g, o in ((40.0, 110.0), (50.0, 95.0), (50.0, 100.0), (60.0, 90.0), (70.0, 75.0), (80.0, 60.0), (60.0, 100.0), (50.0, 120.0)):
            v("g %g o %g" % (g, o), g=g, o=o)
        for lc in (150.0, 200.0, 300.0):
            v("lc %g" % lc, lc=lc)
        for q in (-0.30, -0.15):
            v("i0 %g" % q, i0=q)
        for q in (0.65, 1.0):
            v("o0 %g" % q, o0=q)
        for q in (0.10, 0.15, 0.30):
            v("o1 %g" % q, o1=q)
        v("a 245 g 60 o 80 lc 220", a=245.0, g=60.0, o=80.0, lc=220.0)
        v("a 245 g 50 o 100 lc 250", a=245.0, g=50.0, o=100.0, lc=250.0)
        v("a 235 g 50 o 110 lc 240", a=235.0, g=50.0, o=110.0, lc=240.0)
        v("i1 0.8", i1=0.8)
        return [dict(name=n, friction_ps=ps, x=x, A0=A0, w=0.08) for n, x in L]
    json.dump(fam(0.85, 0.185), open(os.path.join(H, "near2_a85_in.json"), "w"), indent=0)
    json.dump(fam(0.40, 0.265), open(os.path.join(H, "near2_a40_in.json"), "w"), indent=0)
    print(len(fam(0.85, 0.185)), "designs each")
