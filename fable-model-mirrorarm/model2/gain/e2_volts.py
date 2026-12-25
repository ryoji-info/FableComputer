# -*- coding: utf-8 -*-
"""E2(iii) and (iv): the stage in volts, amperes and picoseconds.
Two ways of counting volts:
 plate: parallel-plate rule of Part VI, Section 3.4: e n0 d / eps = 0.2725 V per unit of density for 5 nm, for the wave at the end and for the step of a gate alike (this is how Part VI, Section 8, turns 0.195 into 53 mV); the step also x 1.46 (with the sheet's own capacitance, Part VI)
 own:   the model's own electrostatics: the sheet's potential at the wall is m K V0 per unit of density there (small-signal), and an S gate of the stack needs a K_S(1)/(1 - t_S) V0 for a shift a (it works against the top gate and the sheet's own stiffness)
Detector: an ideal switching detector in step with the clock gives 2/pi of the amplitude; it reads both ends (difference of the two ends = twice the odd wave).
usage: e2_volts.py <graded file> <clock> <read end> <out name> <smallest g values s=0,1,(3)> ..."""
from e2_tools import *

d = [r for r in json.load(open(os.path.join(HERE, sys.argv[1]))) if abs(r["clock"] - float(sys.argv[2])) < 1e-9 and abs(r["read_end"] - float(sys.argv[3])) < 1e-6][0]
gs = [float(v) for v in sys.argv[5:]]
import e2_map
A = e2_map.arm_from_file(d["arm"])
Y = np.array([complex(*z) for z in d["Y"]])
M, ax = d["M"], complex(*d["axis"])
PLATE = E * 1e16 * A["stack"][1] * 1e-9 / (EPS0 * EPSZ)                                 # V per unit of density
gS, _, tS, _ = G.stack_g(A["stack"])
KS = float(G.K_of(1.0, gS))
OWN = KS / (1 - tS) * V0                                                               # V on an S gate per unit shift
W = W_UM * 1e-6
lv = [A["lev"], A["lev1"]]
hw = [1 + l.get("So", 0.0) + l.get("T", 0.0) for l in lv]                               # rest density at the wall for the two bits
mK = [math.sqrt(h) * float(G.K_of(h, gS)) * V0 for h in hw]
out = dict(arm=d["arm"], tau_ps=d["tau_ps"], clock=d["clock"], read_end=d["read_end"], M=M, plate_V_per_unit=PLATE, own_gate_V_per_unit=OWN, own_wall_V_per_unit=mK, wave=[])
print("%s, %.2f ps, clock %.3f, read end %.3f; M %.4f; volts per unit density: plate %.4f, S gate with the model's own electrostatics %.4f, sheet at the wall %.4f (bit 0), %.4f (bit 1)" % (d["arm"], d["tau_ps"], d["clock"], d["read_end"], M, PLATE, OWN, *mK))
for b, z in ((0, Y[0]), (1, Y[-1])):
    out["wave"].append(dict(bit=b, size=abs(z), phase=math.degrees(np.angle(z)), one_end_mV_plate=abs(z) * PLATE * 1e3, between_ends_mV_plate=2 * abs(z) * PLATE * 1e3, one_end_mV_own=abs(z) * mK[b] * 1e3))
    o = out["wave"][-1]
    print("  bit %d: wave %.4f at %.1f deg: %.1f mV per end, %.1f mV between the ends (plate); %.1f mV per end (own)" % (b, o["size"], o["phase"], o["one_end_mV_plate"], o["between_ends_mV_plate"], o["one_end_mV_own"]))
det = 2 / math.pi * 2 * 2 * M * PLATE * 1e3                                             # mV between the two bits after the ideal detector, both ends
dow = 2 / math.pi * 2 * 2 * M * 0.5 * sum(mK) * 1e3
out["detector_step_mV_plate"], out["detector_step_mV_own"] = det, dow
print("  ideal switching detector on both ends, at the best phase: the two bits differ by %.1f mV (plate), %.1f mV (own)" % (det, dow))
out["gates"] = []
for e, name, n in (("Si", "inner S gate", 1), ("So", "outer S gates", 2)):
    a = abs(lv[1].get(e, 0.0) - lv[0].get(e, 0.0))
    if a == 0:
        continue
    L = A["len"][0] * 2 if e == "Si" else A["len"][2]
    C = EPS0 * EPSZ * L * 1e-9 * W / (A["stack"][1] * 1e-9) * n
    g = dict(gate=name, step_shift=a, step_mV_plate=a * PLATE * 1e3, step_mV_sheet=a * PLATE * 1e3 * 1.46, step_mV_own=a * OWN * 1e3, capacitance_fF=C * 1e15, gain=[])
    for q in [1.0] + gs:
        v = [q * g["step_mV_plate"] / det, q * g["step_mV_sheet"] / det, q * g["step_mV_own"] / dow]
        g["gain"].append(dict(g=q, voltage_gain_plate=v[0], voltage_gain_sheet=v[1], voltage_gain_own=v[2], with_10_dB_loss=[x * math.sqrt(10) for x in v]))
    g["current_mA_in_1.48_ps"] = C * a * PLATE * 1.46 / 1.48e-12 * 1e3
    g["energy_J"] = C * (a * PLATE * 1.46) ** 2
    out["gates"].append(g)
    print("  %s: step %.2f = %.0f mV (plate), %.0f mV (x 1.46), %.0f mV (own); %.2f fF; %.3f mA in 1.48 ps, %.1e J per switching (x 1.46)" % (name, a, g["step_mV_plate"], g["step_mV_sheet"], g["step_mV_own"], g["capacitance_fF"], g["current_mA_in_1.48_ps"], g["energy_J"]))
    for q in g["gain"]:
        print("     normalised gain g %.2f: voltage gain %.1f (plate), %.1f (x 1.46), %.1f (own); with 10 dB lost before the stage %.1f, %.1f, %.1f" % (q["g"], q["voltage_gain_plate"], q["voltage_gain_sheet"], q["voltage_gain_own"], *q["with_10_dB_loss"]))
TU = 0.24735                                                                            # ps per time unit
out["time"] = []
for r in READS:
    out["time"].append(dict(read_end=r, to_edge_start_ps=(51.0 - r) * TU, to_edge_middle_ps=(54.0 - r) * TU, to_next_clock_ps=(58.58 - r) * TU))
    print("  read end %.3f (the read period of 1 ps ends %.2f ps after the start of the slot): %.2f ps to the start of the level's edge, %.2f to its middle, %.2f to the next slot" % (r, r * TU, *list(out["time"][-1].values())[1:]))
dump(out, "e2_volts_%s.json" % sys.argv[4])
