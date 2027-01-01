# -*- coding: utf-8 -*-
"""p5_hold8.py (lane physics, Part VIII): holding a weight on the inner S gate.  ARITHMETIC on Part VII's Table 4 / outer_components3.json, on the design lane's tolerances (q_d_exact.json, q_d_budget.json) and on published devices.
 1. charge between the two levels, electrons per mV, noise of a level that is set through a switch (kT/C)
 2. leak through 5 nm of hBN: direct tunnelling (WKB, trapezoidal barrier) and Fowler-Nordheim at the largest field of the design, for barrier 2.5 to 3.3 eV and tunnelling mass 0.26 to 0.5 (published fits: 3.07 eV, source 14; 3.3 eV with 0.26, source 15);
    how small a leak would have to be for a level to stay within 2, 5, 10 mV for 1 s, 1 h, 1 year, against what a measurement can see
 3. holders: capacitor with a silicon or an oxide-semiconductor transistor, a latch between two rails, a floating gate, a ferroelectric gate: how long, how exact, area, energy
written: p5_hold8.json ; printed: p5_hold8.out"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OC = json.load(open(os.path.join(HERE, "p7", "outer_components3.json")))
S = OC["S_gates"]
E, H, HB, M0, KB, EPS0 = 1.602176634e-19, 6.62607015e-34, 1.054571817e-34, 9.1093837e-31, 1.380649e-23, 8.8541878128e-12
out = dict(what=__doc__.split("\n")[0])
inn, ou = S["inner"], S["outer_each"]
b = inn["as_to_be_built"]
print("inner S gate as stored in Part VII:", json.dumps(inn)[:600])
print("outer S gate:", json.dumps(ou)[:500])
A_in, A_out = 365e-9 * 686e-9, 65e-9 * 686e-9                                  # m2
step = inn["step_bit0_to_bit1_mV"] * 1e-3
Q = 1.25e-15
C = Q / step
out["inner"] = dict(area_um2=A_in * 1e12, step_mV=step * 1e3, charge_fC=Q * 1e15, electrons=Q / E, capacitance_fF=C * 1e15, electrons_per_mV=C * 1e-3 / E, kT_over_C_noise_mV=math.sqrt(KB * 353 / C) * 1e3, energy_CV2_fJ=C * step ** 2 * 1e15)
o = out["inner"]
print("\n1. inner S gate: %.3f um2, %.2f fF, step %.0f mV, %.2f fC = %.0f electrons between the levels ; %.0f electrons per mV ; a level set through a switch carries sqrt(kT/C) = %.2f mV of noise at 353 K ; C V^2 of a full step %.2f fJ" % (o["area_um2"], o["capacitance_fF"], o["step_mV"], o["charge_fC"], o["electrons"], o["electrons_per_mV"], o["kT_over_C_noise_mV"], o["energy_CV2_fJ"]))
print("   tolerance (lane design, a row of 16): 1 mV on every inner gate at random = 0.0057 | 0.0081 steps ; the thermal noise 0.0572 | 0.0804 is reached at 10 mV ; a common droop of 1 % of the swing (4.6 mV) takes 0.9 | 1.3 % of the step = 0.14 | 0.21 steps at a count of 16 ; trim of the longer arm: shifts of 38 to 46 mV rms per 1 % of scatter")

print("\n2. tunnelling through 5 nm of hBN between the inner S gate and the sheet")
d = 5e-9
V_top = {"bit 1, to the sheet": 0.617, "bit 0, to the sheet": 0.158}
F = S["largest_field_in_the_hBN_MV_per_cm"] * 1e8                              # V/m
print("   largest field %.2f MV/cm = %.0f mV over 5 nm (S gate and back gate at different voltages) ; breakdown published at 7.9 MV/cm (source 14)" % (F / 1e8, F * d * 1e3))


def wkb(phi, m, V):
    """current density (A/m2) by Simmons' formula for a trapezoidal barrier at low voltage V < phi (mean barrier phi - V/2)"""
    ms = m * M0
    pb = (phi - V / 2) * E
    k = 2 * d * math.sqrt(2 * ms) / HB                                        # exponent factor
    J0 = E / (2 * math.pi * H * d ** 2)
    f = lambda p: p * math.exp(-k * math.sqrt(p))
    return J0 * (f(pb) - f(pb + E * V))


def fn(phi, m, F):
    ms = m * M0
    a = E ** 3 * M0 / (8 * math.pi * H * ms * phi * E)
    bb = 8 * math.pi * math.sqrt(2 * ms) * (phi * E) ** 1.5 / (3 * E * H)
    return a * F * F * math.exp(-bb / F)


out["tunnelling"] = []
for phi in (2.5, 3.07, 3.3):
    for m in (0.26, 0.5):
        J = wkb(phi, m, 0.46)
        J2 = fn(phi, m, F)
        t = Q / (J * A_in) if J > 0 else float("inf")
        out["tunnelling"].append(dict(barrier_eV=phi, mass=m, direct_A_per_cm2_at_0p46_V=J * 1e-4, FN_A_per_cm2_at_largest_field=J2 * 1e-4, seconds_until_5_mV_lost=5e-3 / step * Q / (J * A_in) if J > 0 else None))
        print("   barrier %.2f eV, mass %.2f: direct %.1e A/cm2 at 0.46 V, Fowler-Nordheim at the largest field %.1e A/cm2 ; 5 mV are lost after %.1e s (%.1e years)" % (phi, m, J * 1e-4, J2 * 1e-4, 5e-3 / step * t, 5e-3 / step * t / 3.156e7))
print("   so with the published fits (0.26 masses) even ideal hBN of 5 nm loses 5 mV of a level that nothing drives within 12 s to 1.6 hours; with a mass of 0.5 it would hold for years.  The masses of the fits decide it; defects and edges come on top.  For a level that is driven (a latch) all of this is nothing.")
print("   a leak that would lose 2 / 5 / 10 mV:")
out["allowed_leak"] = []
for nm, tt in (("1 us", 1e-6), ("1 ms", 1e-3), ("1 s", 1.0), ("1 hour", 3600.0), ("1 day", 86400.0), ("1 year", 3.156e7), ("10 years", 3.156e8)):
    I = [C * v * 1e-3 / tt for v in (2, 5, 10)]
    out["allowed_leak"].append(dict(time=nm, ampere=I, A_per_cm2=[i / (A_in * 1e4) for i in I]))
    print("      in %-8s: %s A = %s A/cm2 of the gate" % (nm, " / ".join("%.1e" % i for i in I), " / ".join("%.1e" % (i / (A_in * 1e4)) for i in I)))
print("   a current of 0.1 pA through 10 um2 of hBN, about the smallest that a usual measurement sees (own estimate), is 1e-6 A/cm2: a level would be known to stay within 5 mV for %.0f ms only" % (C * 5e-3 / (1e-6 * A_in * 1e4) * 1e3))
out["what_1e-6_A_per_cm2_proves_ms"] = C * 5e-3 / (1e-6 * A_in * 1e4) * 1e3

print("\n3. what could hold a level")
hold = []


def row(nm, leak, note, exact, area, energy, V=5e-3):
    t = C * V / leak if leak else None
    e = dict(holder=nm, leak_A=leak, holds_5_mV_for_s=t, note=note, exactness=exact, area_um2=area, energy_fJ=energy)
    hold.append(e)
    print("   %-52s leak %s ; 5 mV for %s ; %s ; %s ; area %s um2 ; %s fJ" % (nm, "%.1e A" % leak if leak else "-", "-" if t is None else ("%.1e s" % t), exact, note, area, energy))


row("capacitor = the gate itself, silicon transistor 1 nA", 1e-9, "logic transistor, off current about 1 nA at 85 C (estimate)", "analogue, kT/C 1.3 mV", "one transistor", "0.6")
row("the same, 10 fA (a transistor made for memories)", 1e-14, "10 fA (estimate; memories are refreshed every 64 ms with cells of 10 fF)", "analogue, kT/C 1.3 mV", "one transistor", "0.6")
row("the same, oxide semiconductor, 0.1 um wide", 1.35e-22 * 0.1, "135 yA/um at 85 C (source 17)", "analogue, kT/C 1.3 mV", "one transistor above the arm", "0.6")
row("latch of six transistors between two rails", None, "no limit while the supply is on ; about 2 pA per cell at 0.5 V in 65 nm (source 27): 2 latches per cell of 25.6e9 cells take 51 mW", "two levels, as exact as the two rails (IR drop below 1 mV with static gates) ; no trim per cell", "0.02 (published cells 0.0175 to 0.021, source 21)", "about 0.6 + the latch")
row("floating gate", None, "10 to 13 % (hBN and SiO2, source 23) or 70 % (HfO2, source 24) of the charge lost in 10 years, extrapolated", "analogue, 1 % shown in tuning, 4 to 7 % on a chip (source 25)", "the gate itself", "programming at several volt")
row("ferroelectric gate", None, "10 years extrapolated for two states", "levels scatter by tens to hundreds of mV (source 26)", "the gate itself", "a few")
out["holders"] = hold
bits = math.log2(200 / 5)
print("\ntrim: the longer arm of each cell needs a level of its own.  Shifts within about +-100 mV (2.5 times the rms of 38 to 46 mV), exact to 5 mV: %.1f bits per cell.  A latch between two common rails cannot give it; a second small gate or the arm's own back gate with a slow analogue holder could (not calculated)." % bits)
out["trim_bits"] = bits
json.dump(out, open(os.path.join(HERE, "p5_hold8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
