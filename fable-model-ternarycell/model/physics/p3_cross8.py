# -*- coding: utf-8 -*-
"""p3_cross8.py (lane physics, Part VIII): how much of a neighbour row's count a strip picks up.  FIELD CALCULATION (Part VII's p5_strip.capacitance, copy in p7, grid 1 nm; 2 nm for the wide cases).
Two arms end to end: the right end of row A at x = 0, the left end of row B at x = gap.  Strips 46 nm over the last piece of each sheet, 5 nm past its end; back gate runs through; hBN between and 20 nm above the sheet, air above; with heads: hBN up to the top.
Voltage of strip B per volt of strip A when both sheets under the strips keep their charge (the wave) and strip B is loaded: x = - C_AB / (C_BB + load).
A row r reads (V_R - V_L)/2 of its two strips; the right strip lies beside the left strip of row r + 1, the left one beside the right strip of row r - 1, with opposite signs: error = x (c(r+1) + c(r-1)) / 2 ; rms = x sqrt(K / 3) steps for random rows of K cells.
written: p3_cross8.json ; printed: p3_cross8.out"""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "p7"))
import p5_strip as p5

W, SP = 0.686e-6, 0.2e-6
out = []


def case(gap, head=None, shield=None, d=1.0, over=160):
    l1, slit, t = 46, 8, 10
    Lx = l1 + slit + over
    c = [("bottom", -Lx, gap + Lx, -15, -10), ("SoA", -65, 0, -6, -5), ("SoB", gap, gap + 65, -6, -5), ("SiA", -Lx, -111, -6, -5), ("SiB", gap + 111, gap + Lx, -6, -5),
         ("shA", -l1, 0, 0, 0), ("shB", gap, gap + l1, 0, 0), ("restA", -Lx, -l1 - 1, 0, 0), ("restB", gap + l1 + 1, gap + Lx, 0, 0),
         ("stA", -l1, 5, 5, 5 + t), ("stB", gap - 5, gap + l1, 5, 5 + t), ("ckA", -Lx, -l1 - slit, 5, 5 + t), ("ckB", gap + l1 + slit, gap + Lx, 5, 5 + t)]
    top = 160
    if head:
        w, zb, th, shift = head                                                # shift: how far the head's middle is moved from the strip's middle over the own arm
        ca, cb = -20 - shift, gap + 20 + shift
        c += [("stemA", -l1, 5, 15, zb), ("headA", ca - w // 2, ca + w // 2, zb, zb + th), ("stemB", gap - 5, gap + l1, 15, zb), ("headB", cb - w // 2, cb + w // 2, zb, zb + th)]
        top = 380
    if shield:                                                                 # a grounded wall between the rows, from the back gate up to the height given
        c += [("wall", gap // 2 - 10, gap // 2 + 10, -10, shield)]
    na, A = p5.capacitance(c, -Lx, gap + Lx, -60, top, d=d, eps_air_above=20.0 if not head else None)
    i = {n: k for k, n in enumerate(na)}
    A = A.copy()
    for s in "AB":
        for part in ("stem", "head"):
            if part + s in i:
                A[i["st" + s], :] += A[i[part + s], :]
                A[:, i["st" + s]] += A[:, i[part + s]]
    a, b, ha, hb = i["stA"], i["stB"], i["shA"], i["shB"]
    # eliminate the two sheet pieces (their charge is given: no change)
    keep = [a, b]
    M = A[np.ix_(keep, keep)] - A[np.ix_(keep, [ha, hb])] @ np.linalg.solve(A[np.ix_([ha, hb], [ha, hb])], A[np.ix_([ha, hb], keep)])
    return M[0, 1], M[1, 1]


t0 = time.time()
for nm, gap, kw in (("plain strips", 200, {}), ("plain strips", 100, {}), ("heads 200 x 100 nm in the middle of the strip", 200, dict(head=(200, 55, 100, 0), d=2.0)), ("heads 200 x 100 nm in the middle of the strip", 400, dict(head=(200, 55, 100, 0), d=2.0)),
                    ("heads 200 x 100 nm moved 76 nm over the own arm", 200, dict(head=(200, 55, 100, 76), d=2.0)), ("the same with a grounded wall 200 nm high", 200, dict(head=(200, 55, 100, 76), d=2.0, shield=200))):
    cab, cbb = case(gap, **kw)
    own = W * cbb
    e = dict(case=nm, gap_nm=gap, C_between_fF_per_um=abs(cab) * 1e9, C_own_fF_per_um=cbb * 1e9, share={}, rms_error_steps={})
    for CL in (0.0, 0.5):                                                       # load per tap of 4 cells (8 arms)
        x = abs(cab) * W * 8 / (cbb * W * 8 + CL * 1e-15)
        e["share"]["%.1f fF per 4 cells" % CL] = x
        e["rms_error_steps"]["%.1f fF per 4 cells" % CL] = {"K 4": x * math.sqrt(4 / 3), "K 16": x * math.sqrt(16 / 3)}
    out.append(e)
    x = e["share"]["0.0 fF per 4 cells"]
    print("%-52s rows %d nm apart: between the strips %.4f fF/um, own %.3f fF/um ; a strip shows %.2f %% of its neighbour's voltage ; error of a count, rms: row of 4 %.3f, row of 16 %.3f steps" % (nm, gap, e["C_between_fF_per_um"], e["C_own_fF_per_um"], 100 * x, x * math.sqrt(4 / 3), x * math.sqrt(16 / 3)), flush=True)
json.dump(out, open(os.path.join(HERE, "p3_cross8.json"), "w"), indent=1)
print("time %.0f s, written %s" % (time.time() - t0, time.strftime("%Y-%m-%d %H:%M:%S")))
