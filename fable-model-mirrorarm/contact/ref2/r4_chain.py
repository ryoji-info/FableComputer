# -*- coding: utf-8 -*-
"""R4: from the physics check's simpler line to Part VI's cell, one change at a time (reference subagent, second part, 23 December 2026).  Linear, 1 THz, no drift.

 D = |answer of bit 1 - answer of bit 0| per unit clock;  R(bit) = R x (0.80 or 1.40)^(-a).
 chain A (from the simpler line to the cell)
   A0  the simpler line: three uniform stretches, sharp steps, voltage and current continuous; the clock is a voltage m K(0) a in series with the contact, nothing else; read: the density at the drain
   A1  read h - h_ref: the gate's own swing at the drain is taken off (the same number for both bits)
   A2  the clock acts through the top gate everywhere: the forces of the clock where m K jumps are added, at b0 (edge of the bit gate) and at b1 (other end of the gap)
   A3  the density step 10 nm wide, viscous stress in full (energy-true form), contact holds density and stress
   A4  the viscous force as Part VI writes it
   A5  the reading of the stress at the wall that the density form has ('half') = lin_cell.py = what the three programs do with a small wave
 chain B (from the cell back, one change each time, always from A5): the clock at the source end only; no gap (one K everywhere); no drain-side stretch; edge 2.5, 5, 20 and 40 nm; no viscosity; no friction; the read
 parts: the answer of the cell as a sum: source end + force at b0 + force at b1 - gate's own swing
Writes r4_chain.json."""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lin_cell as LC
import lin_swing as LS

S1 = 1j * LC.W0
RS, AS = (0.0, 57.2, 100.0, 150.0, 200.0), (0.0, 0.26, 0.5)
DEN, LEV = (0.80, 1.40), (-0.20, 0.40)
out = dict(note="R4, chain of changes; meaning: r4_chain.py", contacts=RS, exponents=AS, rows=[])


# ------------------------------------------------ the simpler line, written again (sharp steps; time factor exp(+i w t) here, exp(-i w t) in p4_noise.py)
class Line:
    def __init__(self, n1, gap=True, last=True):
        self.n = (n1, 1.0, 1.0)
        g = (LC.G_S, LC.G_G if gap else LC.G_S, LC.G_S)
        self.len = (LC.LS, LC.LG, LC.LS if last else 1e-12)
        self.m = [math.sqrt(n) for n in self.n]
        self.K = [float(LC.K_of(n, q)) for n, q in zip(self.n, g)]
        self.mK = [a * b for a, b in zip(self.m, self.K)]

    def mat(self, i, s):
        z = self.m[i] / self.n[i] * (s + 1 / LC.TAU)
        y = s / (self.m[i] / self.n[i] * (self.K[i] * self.n[i] + s * LC.NU0 / (1 + s * LC.TEE)))
        g, Zc = np.sqrt(z * y), np.sqrt(z / y)
        L = self.len[i]
        return np.array([[np.cosh(g * L), Zc * np.sinh(g * L)], [np.sinh(g * L) / Zc, np.cosh(g * L)]])

    def parts(self, s, Zs):
        """density at the drain per unit clock from the source end, from the force at b0 and from the force at b1.  V = potential + stress term of the density counted from the REST density h_s:
        the clock is then a jump m K a of the asked potential: at the source end, and by the jump of m K at b0 and b1"""
        M = [self.mat(i, s) for i in range(3)]
        T = M[0] @ M[1] @ M[2]
        # (V, q) at x = 0+ = T (V_L, 0);  V(0) = E - Zs q(0)
        VL = 1 / (T[0, 0] + Zs * T[1, 0])
        ps = self.mK[0] * VL
        # a voltage e at a joint: V just right of it = V just left + e.  With (V, q)_left = A (V, q)_L - A' (e, 0)
        o = []
        for A, e in ((M[0], self.mK[1] - self.mK[0]), (M[0] @ M[1], self.mK[2] - self.mK[1])):
            o.append((A[0, 0] + Zs * A[1, 0]) * e * VL)
        # V at the drain end is the potential of the density that the gate moves: V = (m K + (m/h) nu^ s) h' for the part that the wave carries; the read divides by m K of the drain end as p1_bits.py does
        return ps / self.mK[2], o[0] / self.mK[2], o[1] / self.mK[2]


def pack(name, f, note=""):
    """f(bit, Zs) -> answer; prints and stores sizes, angle, D and the effect of the exponent"""
    row = dict(name=name, note=note, D={}, size0={}, size1={}, angle_deg={})
    for R in RS:
        for a in AS:
            z = [complex(f(b, R * DEN[b] ** -a / LC.ZU)) for b in (0, 1)]
            k = "%g|%.2f" % (R, a)
            row["D"][k], row["size0"][k], row["size1"][k], row["angle_deg"][k] = abs(z[1] - z[0]), abs(z[0]), abs(z[1]), float(np.degrees(np.angle(z[1] / z[0])))
    out["rows"].append(row)
    D = row["D"]
    print("%-66s| R 0: %.3f | 57.2: %.3f %.3f %+5.1f deg D %.4f; %.2f %.2f | 100: D %.4f; %.2f %.2f | 150: %.3f %.3f %+5.1f D %.4f; %.2f %.2f | 200: D %.4f; %.2f %.2f" % (
        name, D["0|0.00"], row["size0"]["57.2|0.00"], row["size1"]["57.2|0.00"], row["angle_deg"]["57.2|0.00"], D["57.2|0.00"], D["57.2|0.26"] / D["57.2|0.00"], D["57.2|0.50"] / D["57.2|0.00"],
        D["100|0.00"], D["100|0.26"] / D["100|0.00"], D["100|0.50"] / D["100|0.00"], row["size0"]["150|0.00"], row["size1"]["150|0.00"], row["angle_deg"]["150|0.00"], D["150|0.00"],
        D["150|0.26"] / D["150|0.00"], D["150|0.50"] / D["150|0.00"], D["200|0.00"], D["200|0.26"] / D["200|0.00"], D["200|0.50"] / D["200|0.00"]), flush=True)
    return row


print("per variant: D without a contact | at 57.2, 100, 150, 200 ohm um: (size bit 0, size bit 1, angle of bit 1 against bit 0) D with one R for both bits; D(a = 0.26)/D(0) and D(a = 0.5)/D(0)")
print("chain A")
ln = [Line(n) for n in DEN]
pack("A0 the simpler line (clock at the source end, density read)", lambda b, Zs: ln[b].parts(S1, Zs)[0])
pack("A1 read h - h_ref", lambda b, Zs: ln[b].parts(S1, Zs)[0] - 1)
pack("A1' as A1, with the clock's force at b0 only", lambda b, Zs: sum(ln[b].parts(S1, Zs)[:2]) - 1)
pack("A1'' as A1, with the clock's force at b1 only", lambda b, Zs: ln[b].parts(S1, Zs)[0] + ln[b].parts(S1, Zs)[2] - 1)
pack("A2 clock through the top gate everywhere (forces at b0 and b1)", lambda b, Zs: sum(ln[b].parts(S1, Zs)) - 1)
cp = [LS.CellW(s, 0.0, ("uniform", "end", "to gap"), passive_stress=True) for s in LEV]
cm = [LS.CellW(s, 0.0, ("uniform", "end", "to gap")) for s in LEV]
pack("A3 step 10 nm wide, viscous stress in full (energy-true form)", lambda b, Zs: cp[b].clock(S1, Zs, "pres")[0][0, 0])
pack("A4 viscous force as Part VI writes it", lambda b, Zs: cm[b].clock(S1, Zs, "pres")[0][0, 0])
pack("A5 stress at the wall as the density form has it = the cell", lambda b, Zs: cm[b].clock(S1, Zs, "half")[0][0, 0])

print("chain B: always one change from the cell (A5)")
pack("B1 the clock at the source end only, density read", lambda b, Zs: cm[b].clock(S1, Zs, "half")[0][0, 1] + cm[b].wL[1])
pack("B2 the read: density at the drain instead of h - h_ref", lambda b, Zs: cm[b].clock(S1, Zs, "half")[0][0, 0] + 1)
pack("B3 no force of the clock at b1", lambda b, Zs: cm[b].clock(S1, Zs, "half")[0][0, 2] + cm[b].wL[2] - 1)


def changed(**kw):
    """two cells with some constants of lin_cell.py changed while they are built and solved"""
    old = {k: getattr(LC, k) for k in kw}
    for k, v in kw.items():
        setattr(LC, k, v)
    try:
        cs = [LS.CellW(s, 0.0, ("uniform", "end")) for s in LEV]
        tab = {}
        for b in (0, 1):
            for R in RS:
                for a in AS:
                    Zs = R * DEN[b] ** -a / LC.ZU
                    y = cs[b].clock(S1, Zs, "half")[0][0]
                    tab[b, round(Zs, 12)] = (y[0], y[1] + cs[b].wL[1])
    finally:
        for k, v in old.items():
            setattr(LC, k, v)
    return tab


for name, kw in (("B4 no gap: the stiffness of the S stretches everywhere", dict(G_G=LC.G_S)),
                 ("B5 edge of the bit gate 2.5 nm", dict(WE=LC.WE / 4)), ("B6 edge 5 nm", dict(WE=LC.WE / 2)), ("B7 edge 20 nm", dict(WE=LC.WE * 2)), ("B8 edge 40 nm", dict(WE=LC.WE * 4)),
                 ("B9 no viscosity (nu0 / 1000)", dict(NU0=LC.NU0 / 1000)), ("B10 friction time 100 times longer", dict(TAU=LC.TAU * 100))):
    t = changed(**kw)
    pack(name + ", clock through the gate", lambda b, Zs: t[b, round(Zs, 12)][0])
    pack("      the same, clock at the source end only", lambda b, Zs: t[b, round(Zs, 12)][1])

print("the answer of the cell (A5) as a sum of parts, per unit clock: bit 1 minus bit 0 (complex number, size)")
out["parts"] = []
for R in RS:
    for a in AS:
        if R == 0 and a > 0:
            continue
        p = []
        for b in (0, 1):
            y = cm[b].clock(S1, R * DEN[b] ** -a / LC.ZU, "half")[0][0] + cm[b].wL
            p.append((y[1], y[2] - y[1], y[0] - y[2]))                 # source end, force at b0, force at b1
        d = [complex(p[1][k] - p[0][k]) for k in range(3)]
        out["parts"].append(dict(R=R, a=a, bit0=[[v.real, v.imag] for v in p[0]], bit1=[[v.real, v.imag] for v in p[1]], difference=[[v.real, v.imag] for v in d]))
        print("   R %5.1f a %.2f: source end %+.4f%+.4fi (%.4f) | force at b0 %+.4f%+.4fi (%.4f) | force at b1 %+.4f%+.4fi (%.4f) | sum %+.4f%+.4fi (%.4f)" % (
            R, a, *sum(([v.real, v.imag, abs(v)] for v in d + [sum(d)]), [])))
json.dump(out, open(os.path.join(HERE, "r4_chain.json"), "w"), indent=1)
