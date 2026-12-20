# How exact must the phase reference be without the drift current?  Reads the stored rows of the control again (no model run).
# The phasors of both ports are turned by an angle phi against the frozen axes and thresholds, as in check/phase_reference.py for
# the final design; an error of the reference and an extra phase that both arms share act in the same way.  Printed for the clock
# that each code chose: the waves of the sum port along and across the CARRY axis; the angles at which each output first goes
# wrong without noise; and, for each noise level of the test rows, the range of angles in which no output was wrong.
# Orchestrating session, 20 December 2026.   usage: python read_phase.py        (numpy only)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import run_control as RC
R = RC.R
NAMES = ("SUM", "CARRY", "OR")


def levels(ax, ZD, ZP):
    """smallest level of SUM, CARRY, OR over the counted slots, in units of the margin (positive = right)"""
    v = R.proj(ax, ZD, ZP)
    s = [np.where(R.MNE, 1, -1) * (np.abs(v[0]) - ax["c_S"]) / ax["m_S"], np.where(R.M11, 1, -1) * (v[1] - ax["c_C"]) / ax["m_C"],
         np.where(R.MANY, 1, -1) * (v[2] - ax["c_O"]) / ax["m_O"]]
    return [float(x.min()) for x in s]


turn = lambda Z, phi: Z * np.exp(1j * np.deg2rad(phi))
for code in ("first", "second"):
    load = RC.load_first if code == "first" else RC.load_second
    if not os.path.exists(os.path.join(RC.F if code == "first" else RC.S, "tune.json")):
        continue
    D, res = RC.tune_table(code); ch = RC.pick(res); g = "C%d" % (RC.CLOCKS.index(ch["clock"]) + 1); j, ax = ch["j"], ch["axes"]
    ZD, ZP = R.ports(D[g + "_A_nf"]["Z"], D[g + "_B_nf"]["Z"], j)
    one = np.array([ZP[1:][(R.a + R.b) == k].mean() * np.exp(-1j * np.deg2rad(ax["th_C"])) for k in (0, 1, 2)])
    print("== %s code, no drift, clock %.3f: SUM axis %.2f, CARRY/OR axis %.1f, margins %.4f/%.4f/%.4f" % (code, ch["clock"], ax["th_S"], ax["th_C"], ax["m_S"], ax["m_C"], ax["m_O"]))
    print("   sum port for none / one / two ones: sizes", np.round(np.abs(one), 3), " along the CARRY axis", np.round(one.real, 3), " across it", np.round(one.imag, 3))
    for q in range(3):
        lim = []
        for sgn in (-1, 1):
            phi = 0.0
            while phi < 180 and levels(ax, turn(ZD, sgn * phi), turn(ZP, sgn * phi))[q] > 0:
                phi += 0.05
            lim.append("%+.1f" % (sgn * phi) if phi < 180 else "never")
        print("   %-5s first wrong without noise at %s degrees" % (NAMES[q], " and ".join(lim)))
    sets = [("thermal, tuning rows", [(D["%s_A_n1_%d" % (g, k)]["Z"], D["%s_B_n1_%d" % (g, k)]["Z"]) for k in (range(8) if code == "first" else range(1, 9))])]
    if os.path.exists(os.path.join(RC.F if code == "first" else RC.S, "test.json")):
        T = load("test")
        for mult in (1, 2, 3):
            ks = sorted(int(t.split("_")[-1]) for t in T if t.startswith("T_A_n%d_" % mult))
            sets.append(("%d x thermal, test rows" % mult, [(T["T_A_n%d_%d" % (mult, k)]["Z"], T["T_B_n%d_%d" % (mult, k)]["Z"]) for k in ks]))
    for lab, prs in sets:
        rr = [R.ports(x, y, j) for x, y in prs]; lim = []
        bad = lambda phi: sum(R.count(ax, (turn(ZD, phi), turn(ZP, phi)), [(turn(x, phi), turn(y, phi)) for x, y in rr])["wrong"])
        if bad(0.0):
            print("   %-26s %5d slots: wrong outputs already at 0 degrees" % (lab, 16 * len(rr))); continue
        for sgn in (-1, 1):
            k = 0
            while k < 80 and bad(sgn * 0.25 * k) == 0:
                k += 1
            lim.append(sgn * 0.25 * (k - 1))
        print("   %-26s %5d slots: no wrong output from %+.2f to %+.2f degrees (steps of 0.25)" % (lab, 16 * len(rr), *lim))
