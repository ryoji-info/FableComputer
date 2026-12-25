# -*- coding: utf-8 -*-
"""C2, second sitting: rounded designs around the best of a search, each at two clocks, rows of two slots with a switch between them (0 to 1 and 1 to 0), carried by a straight line to the clock at which the
largest speed is 0.355 (lane C).  usage: near.py <w|r> <out.json> <cells per half>"""
import json, os, sys, time
import numpy as np
import torch
torch.set_num_threads(int(os.environ.get("LANE_THREADS", "1")))
from des import *            # noqa

which, N = sys.argv[1], int(sys.argv[3])
UT = 0.350
if which == "w":
    B = dict(Si=[-0.5, 1.0], So=[0.9, 0.1], len=[260.0, 60.0, 110.0], lc=300.0, ck=0.0)
    V = [("base", {}), ("gap 50", dict(len=[260, 50, 110])), ("gap 70", dict(len=[260, 70, 110])), ("a 250", dict(len=[250, 60, 110])), ("a 270", dict(len=[270, 60, 110])), ("o 100", dict(len=[260, 60, 100])), ("o 120", dict(len=[260, 60, 120])),
         ("lc 250", dict(lc=250)), ("lc 350", dict(lc=350)), ("So 1.0/0.1", dict(So=[1.0, 0.1])), ("So 1.0/0.2", dict(So=[1.0, 0.2])), ("So 0.9/0.0", dict(So=[0.9, 0.0])), ("So 0.8/0.1", dict(So=[0.8, 0.1])), ("So 0/0", dict(So=[0.0, 0.0])),
         ("So clock -0.15", dict(ck=-0.15)), ("So clock -0.30", dict(ck=-0.30)), ("So clock +0.15", dict(ck=0.15)), ("250 50 120 1/.15", dict(len=[250, 50, 120], So=[1.0, 0.15])), ("255 50 115 1/.15", dict(len=[255, 50, 115], So=[1.0, 0.15])),
         ("g20 first", dict(len=[260.7, 49.2, 115.7], So=[0.96, 0.16], ck=-0.27, lc=296)), ("g20 second", dict(len=[260.1, 48.1, 119.4], So=[1.0, 0.13], ck=-0.13, lc=302)), ("main gap 250 85 85", dict(len=[250, 85.3, 85])),
         ("main gap 230 85 100", dict(len=[230, 85.3, 100])), ("Si -0.45", dict(Si=[-0.45, 1.0])), ("255 50 115 lc 260", dict(len=[255, 50, 115], So=[1.0, 0.15], lc=260))]
    AA = (0.170, 0.195)
else:
    B = dict(Si=[-0.3, 0.5], So=[0.5, 0.0], len=[240.0, 60.0, 105.0], lc=250.0, ck=0.0)
    V = [("base", {}), ("gap 50", dict(len=[240, 50, 105])), ("gap 45", dict(len=[240, 45, 105])), ("gap 70", dict(len=[240, 70, 105])), ("a 250", dict(len=[250, 60, 105])), ("a 230", dict(len=[230, 60, 105])), ("o 115", dict(len=[240, 60, 115])), ("o 95", dict(len=[240, 60, 95])),
         ("lc 200", dict(lc=200)), ("lc 300", dict(lc=300)), ("So .5/.05", dict(So=[0.5, 0.05])), ("So .5/-.05", dict(So=[0.5, -0.05])), ("So .5/.1", dict(So=[0.5, 0.1])), ("So 0/0", dict(So=[0.0, 0.0])), ("So clock -0.15", dict(ck=-0.15)), ("So clock +0.15", dict(ck=0.15)),
         ("256 42 116", dict(len=[256, 42, 116], So=[0.5, 0.04], lc=255)), ("247 45 107", dict(len=[247, 45, 107], So=[0.49, -0.02], lc=186)), ("250 50 110 lc 230", dict(len=[250, 50, 110], So=[0.5, 0.05], lc=230)), ("250 45 110 lc 200", dict(len=[250, 45, 110], lc=200)),
         ("main gap 235 85 95", dict(len=[235, 85.3, 95])), ("main gap 220 85 105", dict(len=[220, 85.3, 105])), ("245 50 105 lc 200", dict(len=[245, 50, 105], lc=200)), ("Si -0.3/0.4 So .5/.1", dict(Si=[-0.3, 0.4], So=[0.5, 0.1]))]
    AA = (0.165, 0.185)
ds = []
for n, v in V:
    p = dict(B, **v)
    for A in [round(a * (1 - 0.6 * p["ck"]), 3) for a in AA]:
        ds.append(dict(A=A, clock=dict(T=1.0, **({"So": p["ck"]} if p["ck"] else {})), Si=p["Si"], So=p["So"], len=[float(x) for x in p["len"]], lc=float(p["lc"]), gc=round(g_contact(p["lc"]), 4), form="V"))
t0 = time.time()
r, o = evaluate_switch(ds, N=N, dt_factor=1.5, every=2)
q0A = [(ds[2 * i]["A"], ds[2 * i + 1]["A"]) for i in range(len(V))]
out = []
for i, (n, v) in enumerate(V):
    q = r[2 * i:2 * i + 2]
    u = [x["u"] for x in q]
    f = (UT - u[0]) / (u[1] - u[0])
    A = q0A[i][0] + f * (q0A[i][1] - q0A[i][0])
    D = q[0]["D"] + f * (q[1]["D"] - q[0]["D"])
    out.append(dict(name=n, design=ds[2 * i], results=q, A2=ds[2 * i + 1]["A"], A_at=A, D_at=D, DoS_at=D / q[0]["sig"]))
out.sort(key=lambda x: -x["DoS_at"])
for x in out:
    q, d = x["results"], x["design"]
    print("%-22s len %5.1f %5.1f %5.1f lc %3.0f So %+.2f/%+.2f So clock %+.2f | at u %.3f: A %.3f D %.4f D/sig %.2f | A %.3f D %.4f u %.3f (bit0 %.3f bit1 %.3f) | A %.3f D %.4f u %.3f (%.3f %.3f) | sig %.5f hmin %.2f 2f end %.3f %.3f" % (
        x["name"], *d["len"], d["lc"], *d["So"], d["clock"].get("So", 0), UT, x["A_at"], x["D_at"], x["DoS_at"], x["design"]["A"], q[0]["D"], q[0]["u"], q[0]["u0"], q[0]["u1"], x["A2"], q[1]["D"], q[1]["u"], q[1]["u0"], q[1]["u1"], q[0]["sig"], q[1]["hmin"], q[0]["h2"][1], q[0]["h2"][3]), flush=True)
print("%d cells per half, %d steps per period, %.0f s" % (N, o["npp"], time.time() - t0))
json.dump(dict(cells=N, speed_target=UT, rows=out), open(sys.argv[2], "w"), indent=1)

