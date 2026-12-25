# -*- coding: utf-8 -*-
"""Do the copies in ref2 repeat stored numbers of this morning?  (reference subagent, second part, 23 December 2026)
 1. lin_cell.py (copy): entries of ref/lin_ref.json, all nine contacts, three levels, drifts 0 (three readings), 0.5 and 0.7 of 0.1195.
 2. third_fast.py (copy, with one more output): held states of ref/held_ref.json, 200 cells, same number of steps per period as the stored run (2391 without, 2276 with drift): phasors and largest speeds.
usage: copies_check.py lin | held"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REF = os.path.join(HERE, "..", "ref")
which = sys.argv[1]
if which == "lin":
    import lin_cell as LC
    ref = json.load(open(os.path.join(REF, "lin_ref.json"), encoding="utf-8"))
    assert os.path.dirname(os.path.abspath(LC.__file__)) == HERE
    worst = 0.0
    n = 0
    for f in (0.0, 0.5, 0.7):
        for s in (0.0, -0.20, 0.40):
            c = LC.Cell(s, f * LC.JTH)
            for fo in (("dens", "half", "pres") if f == 0 else ("two conditions",)):
                y = c.answer(1j * LC.W0, np.array(LC.CONTACTS) / LC.ZU, fo if f == 0 else "dens")[0][:, 0]
                z = np.array([complex(*v) for v in ref["answer"]["%.1f|%s|%+.2f" % (f, fo, s)]])
                worst = max(worst, float(np.abs(y / z - 1).max()))
                n += len(z)
    print("lin_cell.py (copy) against ref/lin_ref.json: %d complex answers, largest relative distance %.1e" % (n, worst))
    json.dump(dict(entries=n, largest_relative_distance=worst), open(os.path.join(HERE, "copies_check_lin.json"), "w"), indent=1)
else:
    import torch
    torch.set_num_threads(2)
    import third_fast
    assert os.path.dirname(os.path.abspath(third_fast.__file__)) == HERE
    st = {(x["design"], x["cells"], x["form"], x["R"], x["clock"]): x for x in json.load(open(os.path.join(REF, "held_ref.json"), encoding="utf-8"))["states"]}
    out = []
    for des, J, npp, start, cases in (("N", 0.0, 2391, None, (("density", 0, 0.14), ("density", 57.2, 0.14), ("density", 150, 0.40), ("R_rest", 57.2, 0.32), ("pressure", 57.2, 0.14))),
                                      ("D", 0.05975, 2276, 90.0, (("density", 0, 0.06), ("density", 57.2, 0.26), ("density", 150, 0.32), ("R_rest", 57.2, 0.06)))):
        rows = [dict(J=J, A=a, R=R, sig=s, form=f) for f, R, a in cases for s in (-0.20, 0.40)]
        r = third_fast.run(rows, 200, dt_factor=0.75, t_start=start, npp=npp)
        for i, (f, R, a) in enumerate(cases):
            x = st[des, 200, f, R, a]
            z = r["Z"][2 * i:2 * i + 2, 0]                              # [bit, read end]
            zs = np.array([np.array(x["size%d" % b]) * np.exp(1j * np.radians(x["phase%d_deg" % b])) for b in (0, 1)])
            off = float(np.abs(z / zs - 1).max())
            us = [float(r["umax"][2 * i + b] / x["speed%d" % b] - 1) for b in (0, 1)]
            out.append(dict(design=des, form=f, R=R, clock=a, off_phasor=off, off_speed=max(abs(u) for u in us), unequal_here=abs(z[1, 1] - z[0, 1]), unequal_stored=x["unequal"][1], speed_cells_read_slot=r["ucell_read"][2 * i:2 * i + 2].tolist(), speed_run=[x["speed0"], x["speed1"]]))
            print("%s %-8s R %5.1f clock %.3f: phasors at five read ends within %.1e, speeds within %.1e; unequal bits %.6f (stored %.6f); speed in the cells over the read slot %.4f %.4f (run, faces: %.4f %.4f)" % (
                des, f, R, a, off, out[-1]["off_speed"], out[-1]["unequal_here"], x["unequal"][1], *r["ucell_read"][2 * i:2 * i + 2], x["speed0"], x["speed1"]), flush=True)
        print("   %.0f s" % r["seconds"], flush=True)
    json.dump(out, open(os.path.join(HERE, "copies_check_held.json"), "w"), indent=1)
