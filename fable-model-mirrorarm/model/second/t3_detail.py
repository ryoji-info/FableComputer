# -*- coding: utf-8 -*-
"""Second sitting, test 3 in detail: the mirrored arm at the clock 0.002 (raw2\\t3.npz, card) against the quarter cell with the ideal source end in three forms:
density kept while fluid flows out (the contact test's main form), pressure kept (both raw2\\t12.npz, card), and "in both ways": density given and no stress in both directions of
the flow, which is what the odd wave of a mirrored arm has at x = 0 (h - h_ref odd, u even, stress odd); this one runs here on the processor.  Writes t3_detail.json."""
import os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell2b as B, cell2 as M, stage1b as S

m, tm = S.load("t3"); d, tb = S.load("t12"); i = 84 + 4
e = B.Cell2B(M.quarter(240), [S.q_row(b, 0.002, "P", 0.0) for b in (0, 1)], branch="in"); o = e.run(S.T3, None); tq = e.T; M.log("processor run %.0f s" % o["seconds"])
out = []
for n in ("part6", "plan"):
    zm = B.reads(m, tm, 3, names=(n,), slots=(2,))[n][:, 2]; zq = B.reads(d, tb, 3, names=(n,), slots=(2,))[n][:, 2, :, 0]; zo = B.reads(o, tq, 3, names=(n,), slots=(2,))[n][:, 2, :, 0]
    for b in (0, 1):
        a = 0.5 * (zm[b, :, 0] - zm[b, :, 1])
        for f, x in (("density", zq[i + b]), ("pressure", zq[i + 2 + b]), ("in both ways", zo[b])):
            r = dict(read=n, bit=b, form=f, size_arm=(abs(a) / 0.002).tolist(), size_quarter=(abs(x) / 0.002).tolist(), size_ratio_minus_1=(abs(a) / abs(x) - 1).tolist(), angle_deg=np.degrees(np.angle(a / x)).tolist(), phasor_difference=(abs(a - x) / abs(x)).tolist()); out.append(r)
            print("%-5s bit %d %-12s sizes (read end 42.864) %.4f %.4f; per read end: size - 1 (%%) %s; angle (deg) %s; phasor (%%) %s" % (n, b, f, abs(a[1]) / 0.002, abs(x[1]) / 0.002, np.round(100 * np.array(r["size_ratio_minus_1"]), 3), np.round(r["angle_deg"], 3), np.round(100 * np.array(r["phasor_difference"]), 3)))
M.save(os.path.join(HERE, "t3_detail.json"), out)
