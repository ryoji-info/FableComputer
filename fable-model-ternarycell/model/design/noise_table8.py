# -*- coding: utf-8 -*-
"""noise_table8.py (lane design): thermal noise of one arm (kind P) at the read end 42.864 for the two level sets, clock sizes and lengths that the sets of PLAN8 use, by adj8.py (first order in the noise, no random rows).
Usage: python noise_table8.py <friction time> <cells per half> <out.json> [threads] [full|short]"""
import json
import sys

import numpy as np
import torch

ps, N, out = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
torch.set_num_threads(int(sys.argv[4]) if len(sys.argv) > 4 else 1)
short = len(sys.argv) > 5 and sys.argv[5] == "short"
from adj8 import along, noise8
from leap8 import H, L, row

LV = {"H": H, "L": L}
cases = [(k, g, 0.0) for g in ((1.0, 0.0) if short else (1.0, 0.0, 0.1, 0.25, 0.4, 0.55, 0.75, 0.9)) for k in "HL"]
if not short:
    cases += [(k, 1.0, e) for e in (-0.02, -0.01, 0.01, 0.02) for k in "HL"]
res = []
for eps in sorted({c[2] for c in cases}):
    cs = [c for c in cases if c[2] == eps]
    r = noise8([row(ps, LV[k], [g], eps=e) for k, g, e in cs], N=N, back=25.0)
    print("%.2f ps, %d cells, eps %+.2f: %d arms, %.0f s" % (ps, N, eps, len(cs), r["seconds"]), flush=True)
    for i, (k, g, e) in enumerate(cs):
        res.append(dict(lev=k, g=g, eps=e, y=[float(r["y"][i, 0].real), float(r["y"][i, 0].imag)], C=r["C"][i, 0].tolist()))
one = {(q["lev"], q["g"], q["eps"]): q for q in res}
yH, yL = (complex(*one[(k, 1.0, 0.0)]["y"]) for k in "HL")
th, s = float(np.angle(yH - yL)), float(abs(yH - yL))
for q in res:
    q["along"], q["across"] = along(np.array(q["C"]), th)
    print("   %s g %.2f eps %+.2f: along %.6f across %.6f  (in steps %.5f %.5f)" % (q["lev"], q["g"], q["eps"], q["along"], q["across"], q["along"] / s, q["across"] / s))
json.dump(dict(friction_ps=ps, cells=N, theta=th, step=s, read_end=42.864, noise_scale=1, rows=res), open(out, "w"), indent=1)
