# -*- coding: utf-8 -*-
"""R4, a closer look at what the clock pushes, and where (reference subagent, second part, 23 December 2026).  Light.

The clock enters Part VI's equation as the gradient of  m K x (swing of the rest density).  So it pushes at the source end with m K(0) x swing, and at every place where m K x swing changes.
All pushes here in units of m K over an S gate at density 1.
(1) the pushes of each form of the clock, for bit 0, bit 1 and level 0
(2) the clock at the source end only, in three forms: the same swing of the DENSITY for both bits (the physics check's line), the static factors 0.966 / 1.049, and the same VOLTAGE for both bits (same push): one change at a time
(3) Part VI's clock split: which part of the difference between the bits comes from the pushes being different and which from the cell answering differently to the same push.
Writes r4_pushes.json."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS

S1 = 1j * LC.W0
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)
MK = lambda n, g: float(LC.K_of(n, g)) * np.sqrt(n) / LS.MKS             # m K at density n (m goes as the square root of the density)
k0, k1, kg = MK(0.8, LC.G_S), MK(1.4, LC.G_S), MK(1.0, LC.G_G)
print("m K over an S gate at density 0.8, 1, 1.4 and in the gap: %.4f 1 %.4f %.4f" % (k0, k1, kg))
print("(1) pushes: source end | edge of the bit gate b0 (step of m K x swing) | drain end of the gap b1")
for name, f in (("Part VI (same swing of the density at every point)", lambda k: (k, kg - k, 1 - kg)), ("one voltage on the top gate", lambda k: (1.0, 4 / 3 - 1, 1 - 4 / 3)), ("source end only, same swing of the density", lambda k: (k, 0.0, 0.0)),
                ("source end only, same voltage", lambda k: (1.0, 0.0, 0.0))):
    print("   %-52s bit 0 %+.3f %+.3f %+.3f | level 0 %+.3f %+.3f %+.3f | bit 1 %+.3f %+.3f %+.3f" % (name, *f(k0), *f(1.0), *f(k1)))

cell = [LS.CellW(s, 0.0, ("uniform", "end", "to gap", "voltage")) for s in LEV]
Rs = (57.2, 65.0, 100.0, 150.0, 200.0)


def parts(b, R, a):
    """drain density per unit PUSH from the source end, from b0, from b1 (complex), and the swing of the read"""
    y = cell[b].clock(S1, R * DEN[b] ** -a / LC.ZU, "half")[0][0]
    k = (k0, k1)[b]
    end = y[1] + cell[b].wL[1]                                           # source end, same swing of the density
    g2 = y[2] + cell[b].wL[2]                                            # 'to gap': source end + push at b0, density read
    un = y[0] + 1.0                                                      # everything, density read
    return end / k, (g2 - end) / (kg - k), (un - g2) / (1 - kg), y[3]


out = dict(note="meaning: r4_pushes.py", stiffness=dict(bit0=k0, bit1=k1, gap=kg), rows=[])
print("(2) clock at the source end only, density read: wave for unequal bits per unit clock (a = 0.26 and 0.5 over one R in the same form)")
F = {"same swing of the density": (k0, k1), "static factors 0.966 / 1.049": (k0 * LS.Q0, k1 * LS.Q1), "same voltage": (1.0, 1.0)}
for name, f in F.items():
    t = []
    for R in Rs:
        d = [abs(parts(1, R, a)[0] * f[1] - parts(0, R, a)[0] * f[0]) for a in (0.0, 0.26, 0.5)]
        out["rows"].append(dict(part=2, form=name, R=R, one_R=d[0], ratio_026=d[1] / d[0], ratio_050=d[2] / d[0]))
        t.append("%g: %.4f (%.2f, %.2f)" % (R, d[0], d[1] / d[0], d[2] / d[0]))
    print("   %-30s " % name + " | ".join(t))
print("(3) Part VI's clock, wave for unequal bits (a = 0, 0.26, 0.5): all pushes as they are | pushes at b0 made equal (0.194 for both) | push at the source end made equal (1 for both) | both made equal")
for R in Rs:
    v = []
    for case in range(4):
        d = []
        for a in (0.0, 0.26, 0.5):
            z = []
            for b in (0, 1):
                p, k = parts(b, R, a), (k0, k1)[b]
                z.append(p[0] * (1.0 if case in (2, 3) else k) + p[1] * ((kg - 1) if case in (1, 3) else (kg - k)) + p[2] * (1 - kg))
            d.append(abs(z[1] - z[0]))
        v.append("%.4f (%.2f, %.2f)" % (d[0], d[1] / d[0], d[2] / d[0]))
        out["rows"].append(dict(part=3, case=case, R=R, one_R=d[0], ratio_026=d[1] / d[0], ratio_050=d[2] / d[0]))
    print("   R %5.1f: " % R + " | ".join(v))
    chk = [abs(parts(1, R, a)[3] - parts(0, R, a)[3]) for a in (0.0, 0.5)]
    z = [[parts(b, R, a)[0] + parts(b, R, a)[1] / 3 - parts(b, R, a)[2] / 3 for b in (0, 1)] for a in (0.0, 0.5)]
    print("            pushes 1, 1/3, -1/3 put together from the parts, over the form 'one voltage' of lin_swing.py: %.3f (a = 0), %.3f (a = 0.5)" % (abs(z[0][1] - z[0][0]) / chk[0], abs(z[1][1] - z[1][0]) / chk[1]))
print("   (the two need not be equal: the step of the density is 10 nm wide, so with Part VI's clock the push at the edge is spread over it, and with one voltage it sits at the edge of the gate)")

print("(4) the clock on the source contact, in the three descriptions: the same swing of the density asked for by both bits (physics check) against the same VOLTAGE for both bits; D(one R), a = 0.26 and 0.5 over it")
import contextlib                                                         # noqa: E402
import io                                                                 # noqa: E402
sys.path.insert(0, os.path.join(HERE, "phys"))
with contextlib.redirect_stdout(io.StringIO()):
    from p1_table import F_of
    from p1_cell import CELL
    from p4_noise import Line
gb = CELL[0][1]
kf = lambda n: np.sqrt(n) * F_of(n, 353.0)
stat = [kf(n) / (1 + gb * kf(n)) / (kf(1.0) / (1 + gb * kf(1.0))) for n in DEN]
dyn = [Line(1.0).mK(0) / Line(n).mK(0) for n in DEN]
print("   factor of the swing for the same voltage, bit 0 / bit 1: kinetic cell (density at rest, 353 K) %.4f / %.4f; simpler line (its stiffness) %.4f / %.4f" % (*stat, *dyn))
K = {(r["R"], r["a"]): r["sizes"] for r in json.load(open(os.path.join(HERE, "kin_gate.json"), encoding="utf-8"))["rows"]}
out["same_voltage_factor"] = dict(kinetic=stat, line=dyn)
for nm, fac in (("kinetic", stat), ("line 1", dyn)):
    for R in (80.0, 100.0, 114.1, 150.0, 200.0):
        t = []
        for f in ((1.0, 1.0), fac):
            d = []
            for a in (0.0, 0.26, 0.5):
                s = K[R, a][nm + "|lead"]
                d.append(abs(s[1] * f[1] * np.exp(1j * np.radians(s[2])) - s[0] * f[0]))
            t.append("%.4f (%.2f, %.2f)" % (d[0], d[1] / d[0], d[2] / d[0]))
            out["rows"].append(dict(part=4, model=nm, same="density" if f == (1.0, 1.0) else "voltage", R=R, one_R=d[0], ratio_026=d[1] / d[0], ratio_050=d[2] / d[0]))
        print("   %-8s R %5.1f: same density %s | same voltage %s" % (nm, R, *t))
json.dump(out, open(os.path.join(HERE, "r4_pushes.json"), "w"), indent=1)
