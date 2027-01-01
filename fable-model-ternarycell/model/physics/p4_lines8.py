# -*- coding: utf-8 -*-
"""p4_lines8.py (lane physics, Part VIII): the clock line of a column of ternary cells at 1 THz, the power it takes, what one source feeds, and what a matrix 5 mm wide loses.  ARITHMETIC on Part VII's kinetic runs (load of an arm on its clock line, change of its output with the clock) and on published lines.
Column: R cells (rows), one cell every 0.785 um (585 nm of arm and 200 nm of space).  Two lines of opposite sign; each cell hangs one gate half of its P arm and one of its N arm on each line, so its load on a line is Y_X + Y_Y (level sets X, Y of the two arms).
   +1 and -1: Y_H + Y_L ; zero-high 2 Y_H ; zero-low 2 Y_L.  So the load of a line depends on the weights of its column.
Line: r = metal resistance per um, l = inductance per um, its own capacitance is small beside the arms' (left in).  Fed at one end or at the middle, open far end(s), stiff source (0 ohm) or 10 ohm, or a matched end.
Read: all cells of ONE row sit at the same place of their lines.  What is the same for all columns (attenuation, mean phase) scales or turns the whole row and is taken into its threshold and reference; what differs from column to column (random weights) is an error of the count.
   cell of column j in row r reads S_j = f(|v_j|) e^{i arg v_j}, with the output's change with the clock from Part VII's runs (clock 3 % up and down).
Error: rms over random weights and signs of Re(sum t q (S_j - mean)) for a row of 16, in steps.
written: p4_lines8.json ; printed: p4_lines8.out"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
P7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part7", "model3", "physics")                        # read only
L = lambda f: json.load(open(os.path.join(P7, f + ".json")))
c = lambda z: complex(*z)
w = 2 * math.pi * 1e12
rng = np.random.default_rng(20261227)
PITCH = 0.585 + 0.2                                                            # um from row to row
out = dict(what=__doc__.split("\n")[0], friction={})


def data(tau):
    t2 = {0.85: "85", 0.40: "40"}[tau]
    r = {q["lam"]: q for q in L("runs_a85s_076_%s_p1" % t2)["rows"] if abs(q["tc"] - 2.5) < 1e-9}
    P = [c(r[b]["S"][-1]) for b in (0.0, 1.0)]
    Y = [np.conj(c(r[b]["I"]) / r[b]["V"]) for b in (0.0, 1.0)]                # engineers' sign: +i for a capacitor
    A0, s = r[0.0]["A"], []
    for b in (0.0, 1.0):
        q = {round(v["A"] / A0, 3): c(v["S"][-1]) for v in L("runs_a85s_076_%s_p1_tenth" % t2)["rows"] if abs(v["tc"] - 2.5) < 1e-9 and v["lam"] == b}
        s.append((q[1.03] - q[0.97]) / 0.06)
    return P, Y, s, r[0.0]["V"], [r[b]["P"][-1] for b in (0.0, 1.0)]


def line(Yc, r, l, feed, Z0=0.0, end=None, own=0.06):
    """voltages at the cells of a column (first index: column), for a source of 1 V behind Z0; Yc [columns, cells] in S; ladder network with the cell at the middle of its piece"""
    n, R = Yc.shape
    z = (r + 1j * w * l * 1e-12) * PITCH
    y0 = 1j * w * own * 1e-15 * PITCH
    V = np.zeros((n, R), complex)
    Yin = np.zeros((n,), complex)

    def ladder(Y, yend):
        """fed at the left; returns voltage ratios to the feed point and the input admittance"""
        m = Y.shape[1]
        ya = np.zeros((n, m + 1), complex)
        ya[:, m] = yend
        zs = np.full(m, z)
        zs[0] = z / 2
        for k in range(m - 1, -1, -1):
            yk = Y[:, k] + y0 + ya[:, k + 1]                                    # at cell k: its load and what follows
            ya[:, k] = 1 / (zs[k] + 1 / yk)
        v = np.ones(n, complex)
        vs = np.zeros((n, m), complex)
        for k in range(m):
            yk = Y[:, k] + y0 + ya[:, k + 1]
            v = v * (1 / yk) / (zs[k] + 1 / yk)
            vs[:, k] = v
        return vs, ya[:, 0]
    ye = 0.0 if end is None else 1 / end
    if feed == "end":
        V, Yin = ladder(Yc, ye)
    else:
        h = R // 2
        a, ya = ladder(Yc[:, :h][:, ::-1], ye)
        b, yb = ladder(Yc[:, h:], ye)
        V = np.concatenate([a[:, ::-1], b], 1)
        Yin = ya + yb
    k = 1 / (1 + Z0 * Yin)
    return V * k[:, None], Yin


LINES = [("0.8 um wide, 0.2 um thick, 0.25 um above its ground", 0.25, 0.24), ("the same, ground 1 um away", 0.25, 0.45), ("ideal metal and no inductance", 0.0, 0.0)]
for tau in (0.85, 0.40):
    P, Y, s, Vh, Pw = data(tau)
    st = P[1] - P[0]
    ax = np.exp(-1j * np.angle(st)) / abs(st)
    e = dict(load_ohm_per_half={"L": [(1 / Y[0]).real, (1 / Y[0]).imag], "H": [(1 / Y[1]).real, (1 / Y[1]).imag]}, gate_voltage_mV=Vh * 1e3, power_uW={"L": Pw[0] * 1e6, "H": Pw[1] * 1e6})
    print("=== %.2f ps: load of an arm on one line: L %.0f %+.0fi, H %.0f %+.0fi ohm (series; - capacitive) ; %.1f mV on each half ; power of an arm %.1f, %.1f uW" % (tau, (1 / Y[0]).real, (1 / Y[0]).imag, (1 / Y[1]).real, (1 / Y[1]).imag, Vh * 1e3, Pw[0] * 1e6, Pw[1] * 1e6))
    Yc = Y[0] + Y[1]
    print("   a cell of weight +-1 on one line: %.2f %+.2fi mS ; 16 cells: %.1f ohm in size, %.1f mA peak on each line ; clock power of 16 cells while the burst is on: %.2f mW (zero cells half and half: the same)" % (Yc.real * 1e3, Yc.imag * 1e3, 1 / abs(16 * Yc), 16 * abs(Yc) * Vh * 1e3, 16 * (Pw[0] + Pw[1]) * 1e3))
    e["cell_admittance_mS"] = [Yc.real * 1e3, Yc.imag * 1e3]
    e["power_of_16_cells_mW"] = 16 * (Pw[0] + Pw[1]) * 1e3
    e["current_of_16_cells_mA_peak"] = 16 * abs(Yc) * Vh * 1e3
    e["lines"] = []
    for nm, r, l in LINES:
        if l:
            g = np.sqrt((r + 1j * w * l * 1e-12) * (Yc / PITCH + 1j * w * 0.06e-15))
            print("   line %s (%.2f ohm/um, %.2f pH/um): attenuation %.3f, phase %.3f rad per um: a quarter wave is %.1f um = %.0f rows ; wave impedance %.1f ohm" % (nm, r, l, g.real, g.imag, math.pi / 2 / g.imag, math.pi / 2 / g.imag / PITCH, abs(np.sqrt((r + 1j * w * l * 1e-12) / (Yc / PITCH)))))
        for R in (1, 2, 4, 8, 16):
            for feed in ("end", "middle"):
                if feed == "middle" and R < 4:
                    continue
                for Z0 in (0.0, 10.0):
                    # many columns with random weights ; zero cells: at random high or low ; or balanced: in turn (as in a row by row alternation)
                    res = {}
                    for bal in ("random", "in turn"):
                        n = 4000
                        t = rng.integers(-1, 2, (n, R))
                        hi = rng.integers(0, 2, (n, R)).astype(bool)
                        if bal == "in turn":
                            cnt = np.cumsum(t == 0, 1)
                            hi = (cnt % 2) == 1
                        Yk = np.where(t != 0, Y[0] + Y[1], np.where(hi, 2 * Y[1], 2 * Y[0]))
                        V, Yin = line(Yk, r, l, feed, Z0)
                        m = V.mean(0)                                          # mean clock of every row
                        q = V / m                                              # clock of a cell against its row's mean: size and phase
                        mag, ph = np.abs(q), np.angle(q)
                        # output of a +1 cell with clock q:  S = (P1 + s1 (|q| - 1)) - (P0 + s0 (|q| - 1)) , turned by arg q
                        S = (st + (s[1] - s[0]) * (mag - 1)) * np.exp(1j * ph)
                        err = ((S - S.mean(0)) * ax).real                       # per cell, steps
                        rmsrow = np.sqrt(2 / 3 * 16 * (err ** 2).mean(0))       # row of 16 columns, random weights and signs
                        res[bal] = dict(size_rms=float(mag.std(0).max()), phase_rms_deg=float(np.degrees(ph.std(0).max())), rms_row_of_16_steps_worst_row=float(rmsrow.max()), rms_row_of_16_steps_mean=float(np.sqrt((rmsrow ** 2).mean())))
                    m = np.abs(V.mean(0))
                    f = dict(line=nm, rows=R, feed=feed, source_ohm=Z0, clock_smallest_over_largest=float(m.min() / m.max()), phase_spread_deg=float(np.degrees(np.ptp(np.unwrap(np.angle(V.mean(0)))))), zero_cells=res)
                    e["lines"].append(f)
                    if Z0 == 0.0 or R in (1, 4, 16):
                        print("      %2d rows, fed at the %-6s, source %2.0f ohm: clock along the column %.2f (smallest over largest), %.0f deg ; random weights: size %.1f %%, phase %.1f deg ; error of a row of 16 columns: zero cells at random %.3f, in turn %.3f steps (worst row)" % (
                            R, feed, Z0, f["clock_smallest_over_largest"], f["phase_spread_deg"], 100 * res["random"]["size_rms"], res["random"]["phase_rms_deg"], res["random"]["rms_row_of_16_steps_worst_row"], res["in turn"]["rms_row_of_16_steps_worst_row"]))
    out["friction"]["%.2f" % tau] = e

print("\nwhat one source feeds (power that the cells take while the burst is on, nothing lost on the way):")
SRC = [("Schottky multiplier chain, 1 THz (P7-2-10)", 2.0), ("tunnelling diode, 0.86 THz, 2025 (source 8)", 0.23), ("tunnelling diode, 1 THz, one (P7-2-11)", 0.02), ("InP amplifier, 0.85 THz (source 12)", 0.6), ("photodiode, 1.04 THz (P7-2-14)", 0.0109)]
out["sources"] = []
for nm, p in SRC:
    q = {t: p * 1e3 / (out["friction"][t]["power_uW"]["L"] + out["friction"][t]["power_uW"]["H"]) for t in ("0.85", "0.40")}
    out["sources"].append(dict(source=nm, mW=p, cells=q))
    print("   %-48s %.4f mW: %.1f | %.1f cells ; lines of 16 cells: %.1f | %.1f" % (nm, p, q["0.85"], q["0.40"], q["0.85"] / 16, q["0.40"] / 16))
print("\nlosses on the way:")
ls = []
for nm, a in (("published line at 1 THz, best (single wire, 1.1 dB/mm)", 1.1), ("published line, worst (coplanar, 8.6 dB/mm)", 8.6)):
    ls.append(dict(line=nm, dB_per_mm=a, dB_5mm=5 * a))
    print("   %s: 5 mm %.1f dB, 0.1 mm %.2f dB" % (nm, 5 * a, 0.1 * a))
for wd, th, h in ((1.0, 0.2, 0.25), (1.0, 0.5, 1.0), (5.0, 1.0, 5.0)):
    rr = 4e-8 / (wd * 1e-6 * min(th, 0.15) * 1e-6) * 1e-6                       # ohm per um ; current within about two skin depths (75 nm at 1 THz)
    u = wd / h
    Za = 60 * math.log(8 / u + u / 4) if u <= 1 else 376.7 / (u + 1.393 + 0.667 * math.log(u + 1.444))
    Zc = Za / math.sqrt(2.2)
    a = rr * 1e3 / (2 * Zc) * 8.686
    ls.append(dict(line="own estimate: strip %g um wide, %g um thick, %g um above a ground plane" % (wd, th, h), ohm=Zc, ohm_per_um=rr, dB_per_mm=a, dB_5mm=5 * a))
    print("   own estimate, strip %.1f um wide, %.1f um thick, %.2f um above a ground plane: %.0f ohm, %.2f ohm/um, %.0f dB/mm (metal only): 5 mm %.0f dB, 28 um %.2f dB" % (wd, th, h, Zc, rr, a, 5 * a, 0.028 * a))
out["losses"] = ls
json.dump(out, open(os.path.join(HERE, "p4_lines8.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
