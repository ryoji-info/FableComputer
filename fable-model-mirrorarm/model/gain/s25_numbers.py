# -*- coding: utf-8 -*-
"""Second sitting, D4: numbers in volts, amperes and watts.
(a) steady pumped state of three cells (cell.py, quarter geometry with 2 R at its source end = right half of a mirrored cell whose middle is held through R): power that friction, viscosity and the contact take (= power that the pump must feed),
    largest flow through the middle, and the voltage u^2/2 that an end which keeps the density adds to the lead's own voltage.
(b) volts per unit of shift, charge and current that an S gate needs, and what an ideal detector gives from a wave of given size.
Voltages by the parallel-plate rule of Part VI, Section 3.4 (0.2725 V per unit shift for 5 nm, 0.1090 V for 2 nm), and with the sheet's own capacitance (Part VI, same section: 238 mV for 0.60 on 5/5/5; Part V there: 23.5 mV for 0.10 on 2/2/2).
usage: s25_numbers.py <m>"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cell import *

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(2)
v0 = LU * 1e-9 / (F0 * 1e-12)                                        # 1 THz = F0 per unit of time, so the unit of time is F0 ps
I0 = E * 1e16 * v0                                                   # A per metre of width at the rest density 1e12 per cm^2
V0 = ZU * 1e-6 * I0                                                  # volts per unit of the model's potential
P0 = V0 * I0                                                         # W per metre of width


class Rec(Run):
    def noise(self):
        self.HH.append(self.h.clone())
        self.QQ.append(self.q.clone())
        self.PP.append(self.P.clone())
        super().noise()


m = int(sys.argv[1])
out = dict(unit_speed=v0, unit_current_mA_per_um=I0 * 1e-3, unit_volt=V0, unit_power_mW_per_um=P0 * 1e-3)
print("units: speed %.4e m/s, current %.4f mA/um, potential %.4f V, power %.4f mW/um" % (v0, I0 * 1e-3, V0, P0 * 1e-3))
f = lambda L, s: tuple(s * v for v in L)
CASES = [("2/2/2, pump 2 THz, p 0.13, middle 20 ohm um", (2, 2, 2), PART5, 20.0, 0.13, 2), ("5/5/5, pump 2 THz, p 0.11, middle 20 ohm um", (5, 5, 5), MAIN, 20.0, 0.11, 2),
         ("2/2/2 x 1.9, pump 1 THz, p 0.22, middle 15 ohm um", (2, 2, 2), f(PART5, 1.9), 15.0, 0.22, 1), ("5/5/5 x 2.0, pump 1 THz, p 0.20, middle 15 ohm um", (5, 5, 5), f(MAIN, 2.0), 15.0, 0.20, 1)]
out["pumped"] = []
for nm, st, ln, R, p, k in CASES:
    c = Rec("quarter", [dict(stack=st, len=ln, form="P", src="both", R=2 * R, dr=[("S1", k, p, 0.0, "cw"), ("S2", k, -p, 0.0, "cw")])], m, envs={"cw": cw(4.0)}, theta=1e-30)
    c.HH, c.QQ, c.PP = [], [], []
    c.go(14)
    n = c.npp
    H, Q, S = (torch.stack(a[-n:]).numpy()[:, :, 0] for a in (c.HH, c.QQ, c.PP))
    dx = c.g.dx[:, 0]
    qc = 0.5 * (Q[:, 1:] + Q[:, :-1])
    u = qc / H
    fric = float((H * u * u / TAU * dx[None]).sum(1).mean())
    uf = np.empty_like(Q)
    uf[:, 1:-1] = 2 * Q[:, 1:-1] / (H[:, 1:] + H[:, :-1])
    uf[:, 0], uf[:, -1] = Q[:, 0] / H[:, 0], 0.0
    visc = float((-S * (uf[:, 1:] - uf[:, :-1])).sum(1).mean())
    cont = float((2 * R / ZU * Q[:, 0] ** 2).mean())
    uin = uf[:, 0]
    work = float((Q[:, 0] * uin ** 2 / 2).mean())
    r = dict(name=nm, stack=st, len=ln, R_middle=R, p=p, pump_THz=k, speed=float(np.abs(u).max()), friction_uW_per_um=fric * P0 * 2, viscosity_uW_per_um=visc * P0 * 2, contact_uW_per_um=cont * P0 * 2,
             flow_middle_peak=float(np.abs(Q[:, 0]).max()), kinetic_voltage_peak_mV=float((uin ** 2 / 2).max() * V0 * 1e3), density_end_mean_power_uW_per_um=work * P0 * 2)
    r["total_uW_per_um"] = r["friction_uW_per_um"] + abs(r["viscosity_uW_per_um"]) + r["contact_uW_per_um"]
    out["pumped"].append(r)
    print("%s: speed %.3f; whole mirrored cell, uW per um of width: friction %.2f, viscosity %.2f, contact %.2f, together %.2f (%.2f uW for 0.686 um); flow through the middle, peak per half %.3f = %.2f mA/um; u^2/2 there, peak %.1f mV" % (
        nm, r["speed"], r["friction_uW_per_um"], r["viscosity_uW_per_um"], r["contact_uW_per_um"], r["total_uW_per_um"], 0.686 * r["total_uW_per_um"], r["flow_middle_peak"], r["flow_middle_peak"] * I0 * 1e-3, r["kinetic_voltage_peak_mV"]), flush=True)
# (b)
plate, own = {2: 0.1090, 5: 0.2725}, {2: 0.235, 5: 0.238 / 0.60}
vv = []
for d, st, ln, pp in ((2, "2/2/2", PART5, (("2-THz pump", 0.13), ("1-THz clock as pump, cell x 1.9", 0.21))), (5, "5/5/5", MAIN, (("2-THz pump", 0.11), ("1-THz clock as pump, cell x 2.0", 0.20), ("bit swing 0.60 (peak to peak)", 0.60)))):
    for what, s in pp:
        vv.append(dict(stack=st, what=what, shift=s, plate_mV=s * plate[d] * 1e3, own_mV=s * own[d] * 1e3))
        print("%s, %s, shift %.2f: %.0f mV by the parallel-plate rule, %.0f mV with the sheet's own capacitance" % (st, what, s, vv[-1]["plate_mV"], vv[-1]["own_mV"]))
C = EPS0 * EPSZ / 5e-9                                                # F per m^2 of an S gate 5 nm from the sheet
W, tb = 0.686e-6, 1.48e-12
det = []
for gate, A in (("inner S gate (both halves, 272 nm)", 2 * 136.056e-9 * W), ("one outer S gate (136 nm)", 136.056e-9 * W)):
    for U in (0.1635, 0.238):
        Cg = C * A
        det.append(dict(gate=gate, C_fF=Cg * 1e15, swing_V=U, current_mA=Cg * U / tb * 1e3, energy_J=Cg * U * U))
        print("%s, width 0.686 um: %.2f fF; swing %.1f mV in 1.48 ps needs %.3f mA (%.2f mA per um of cell width); C U^2 = %.1e J" % (gate, Cg * 1e15, U * 1e3, det[-1]["current_mA"], det[-1]["current_mA"] / 0.686, det[-1]["energy_J"]))
amp = []
for Z in (0.1, 0.195, 0.3, 0.42):
    a = Z * plate[5] * 1e3                                            # mV, amplitude at one end by the parallel-plate rule (0.195 -> 53 mV in Part VI, Section 8)
    one, two = 2 / math.pi * a, 4 / math.pi * a                       # ideal synchronous (switching) detector: mean of |sin|; both ends of a mirrored cell: twice
    amp.append(dict(Z=Z, amplitude_mV=a, dc_one_end_mV=one, dc_both_ends_mV=two, gain_phase_coded=163.5 / (2 * two), gain_wave_or_none=163.5 / two))
    print("wave %.3f: amplitude %.0f mV at one end; ideal synchronous detector: %.0f mV from one end, %.0f mV from both; voltage gain still needed for 163.5 mV: %.1f if the two bits have opposite phases, %.1f if it is wave or no wave" % (Z, a, one, two, 163.5 / (2 * two), 163.5 / two))
out.update(voltages=vv, gate_load=det, detector=amp)
json.dump(out, open(os.path.join(HERE, "s25_numbers.json"), "w"), indent=1)
