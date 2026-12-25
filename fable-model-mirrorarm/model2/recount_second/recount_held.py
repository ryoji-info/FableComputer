# -*- coding: utf-8 -*-
"""Part B1, held states with a series contact, from the stored phasors second\\b_raw\\b1_held_<law>.npz (layout: second\\b_held.py, functions held_rows and run:
rows = R in (0, 20, 57.2, 150) x (N 0.120, D 0.060, N at 0.060, N at 0.140) x bit (0, 1); three slots, the third one read; y[row][slot][read end]).
The schema does not name the read end.  Taken: the read end of the set itself in recount_B1.json; all five are printed.  -> recount_held.json"""
import json, os
import numpy as np
import rowfiles as F, hread as H

RR = (0.0, 20.0, 57.2, 150.0); HELD = ("N", "D", "N at the clock of D", "N at 0.140"); own = {s["name"]: s["clocks"][0]["read_end"] for s in json.load(open(os.path.join(F.HERE, "recount_B1.json"), encoding="utf-8"))["sets"]}; out = {}
for law in "MG":
    d = np.load(os.path.join(F.SECOND, "b_raw", "b1_held_%s.npz" % law)); y = d["y"]; print("\nlaw %s   file finished %s   shape %s   lost %d   shapes: %s" % (law, d["finished"], y.shape, np.isfinite(d["lost"]).sum(), {k: d[k].shape for k in d.files}))
    for i, R in enumerate(RR):
        for h, name in enumerate(HELD):
            k0 = 2 * (len(HELD) * i + h); z = y[[k0, k0 + 1], 2]; e = {}
            for j, x in enumerate(H.ENDS):
                q = z[1, j] * np.conj(z[0, j]); e[str(x)] = dict(sizes=[float(abs(z[0, j])), float(abs(z[1, j]))], angle_deg=float(np.degrees(np.angle(q))), wave_unequal=float(abs(z[1, j] - z[0, j])))
            x = own["P6%s-%s" % (name[0], law)]; out["%s %s R=%g" % (law, name, R)] = dict(read_end=x, **e[str(x)], all_read_ends=e, umax=[float(v) for v in d["umax"][[k0, k0 + 1]]], density_min=[float(v) for v in d["low"][[k0, k0 + 1]]])
            print("  R %5.1f  %-20s" % (R, name), "  ".join("%s: %.4f %.4f %6.2f %.4f" % (a, *v["sizes"], v["angle_deg"], v["wave_unequal"]) for a, v in e.items()), "  u %.4f %.4f  h %.4f %.4f" % (*d["umax"][[k0, k0 + 1]], *d["low"][[k0, k0 + 1]]))
json.dump(out, open(os.path.join(F.HERE, "recount_held.json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print("\nrecount_held.json", F.sha(os.path.join(F.HERE, "recount_held.json")))
