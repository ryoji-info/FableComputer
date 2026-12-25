# -*- coding: utf-8 -*-
"""Stage B, part B1: the noise-free pairs of P6N-M and P6D-M beside the contact test's stored rows of this code with every end right (contact\\second2, sets N_0 and D_0): what each change does.
usage: b_diff.py      -> b_diff.json"""
import json, os, time

import numpy as np

import b_held as H
from b_tools import C, HERE, RAWB

ROWS = os.path.join(HERE, "b_rows"); b = np.array(H.B_BITS); c_ = lambda z: np.array(z, float)[..., 0] + 1j * np.array(z, float)[..., 1]


def of(z):
    """sizes, angle, wave for unequal bits of an arm-B row at the five read ends"""
    return [H.two(z[1:, e][b[1:] == 0].mean(), z[1:, e][b[1:] == 1].mean()) for e in range(5)]


o = H.old(); f = os.path.join(RAWB, "b1_step17.npz"); s17 = np.load(f) if os.path.exists(f) else None; K = H.step_rows(o)[0]; out = []
for name, law, st, clk in (("P6N-M", "M", "N_0", 0.12), ("P6D-M", "M", "D_0", 0.06), ("P6N-G", "G", None, 0.12), ("P6D-G", "G", None, 0.06)):
    r = [x for x in json.load(open(os.path.join(ROWS, "tune_%s_01.json" % name)))["rows"] if x["scale"] == 0]; B, A = [x for x in r if x["arm"] == "B"][0], [x for x in r if x["arm"] == "A"][0]; L = []
    if st:
        q = o[st, clk, "B"]; qa = o[st, clk, "A"]; L.append(("contact test's stored rows: K as a step, drift %.6f, Part VI's y" % q["J"], of(c_(q["Z"])), max(q["umax"], qa["umax"]), min(q["density_min"], qa["density_min"])))
        if s17 is not None:
            i = K.index((st, clk, "B")); L.append(("the same settings, this program", of(s17["part6"][i]), float(s17["umax"][i - 1:i + 1].max()), float(s17["low"][i - 1:i + 1].min())))
    L.append(("%s: 10-nm edges of K, drift of the plan, Part VI's y" % name, of(c_(B["Z_part6"])), max(A["umax"], B["umax"]), min(A["density_min"], B["density_min"]))); L.append(("%s: the same rows, read of 1.5" % name, of(c_(B["Z"])), max(A["umax"], B["umax"]), min(A["density_min"], B["density_min"])))
    print("\n**%s** (mean over the slots 1 to 16 of arm B)\n\n| rows | wave for unequal bits at the read ends 38.864 / 42.864 / 46.864 / 50.864 / 54.864 | sizes bit 0, bit 1 and angle at 42.864 | largest speed | lowest density |\n|---|---|---|---|---|" % name)
    for lab, v, um, lo in L:
        print("| %s | %s | %.4f, %.4f, %.2f | %.4f | %.4f |" % (lab, " / ".join("%.4f" % x["wave_unequal"] for x in v), v[1]["size0"], v[1]["size1"], v[1]["angle_deg"], um, lo)); out.append(dict(set=name, rows=lab, read_ends=C.RT, values=v, umax=um, density_min=lo))
C.save(os.path.join(HERE, "b_diff.json"), dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out))
