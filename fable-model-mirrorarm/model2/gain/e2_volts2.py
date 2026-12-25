# -*- coding: utf-8 -*-
"""E2(iii) and (iv): the stage in volts, amperes and picoseconds (replaces e2_volts.py, whose third way of counting used the model's wave stiffness for a slow step of a gate).
Two ways of counting volts:
 plate:  the parallel-plate rule of Part VI, Section 3.4: e n0 d / eps = 0.2725 V per unit of density for 5 nm, for the wave at the end and for the step of a gate alike (so Part VI, Section 8, turns 0.195 into 53 mV)
 own:    with the sheet's own capacitance: the step of an S gate x 1.46 (Part VI, Section 3.4); the wave as the potential that a wire at the wall sees, m K V0 per unit of density there (the model's own stiffness for a 1-THz wave)
Detector: an ideal switching detector in step with the clock gives 2/pi of the amplitude; it reads both ends (difference of the two ends = twice the odd wave).  10 dB lost before the stage: a factor sqrt(10) in voltage.
usage: e2_volts2.py <graded file> <clock> <read end> <out name> <read noise> [<g> ...]"""
from e2_tools import *

d = [r for r in json.load(open(os.path.join(HERE, sys.argv[1]))) if abs(r["clock"] - float(sys.argv[2])) < 1e-9 and abs(r["read_end"] - float(sys.argv[3])) < 1e-6][0]
sig, gs = float(sys.argv[5]), [float(v) for v in sys.argv[6:]] or [1.0]
A = ARMS[d["arm"]]
Y, M = np.array([complex(*z) for z in d["Y"]]), d["M"]
PLATE = E * 1e16 * A["stack"][1] * 1e-9 / (EPS0 * EPSZ)                                 # V per unit of density
gS = G.stack_g(A["stack"])[0]
lv = [A["lev"], A["lev1"]]
hw = [1 + l.get("So", 0.0) + l.get("T", 0.0) for l in lv]                               # rest density at the wall for the two bits
own = [math.sqrt(h) * float(G.K_of(h, gS)) * V0 for h in hw]
L10 = math.sqrt(10)
print("%s, %.2f ps, clock %.3f, read end %.3f: M %.4f; volts per unit of density: plate %.4f, wave at the wall with the sheet's own stiffness %.4f (bit 0) and %.4f (bit 1)" % (d["arm"], d["tau_ps"], d["clock"], d["read_end"], M, PLATE, *own))
out = dict(arm=d["arm"], tau_ps=d["tau_ps"], clock=d["clock"], read_end=d["read_end"], M=M, read_noise=sig, plate_V_per_unit=PLATE, own_wave_V_per_unit=own, step_factor_own=1.46, wave=[], gates=[], time=[])
for b, z in ((0, Y[0]), (1, Y[-1])):
    out["wave"].append(dict(bit=b, size=abs(z), phase_deg=math.degrees(np.angle(z)), per_end_mV_plate=abs(z) * PLATE * 1e3, per_end_mV_own=abs(z) * own[b] * 1e3))
    print("  bit %d: wave %.3f at %.0f deg: %.0f mV per end (plate), %.0f mV (own); twice that between the ends" % (b, abs(z), out["wave"][-1]["phase_deg"], abs(z) * PLATE * 1e3, abs(z) * own[b] * 1e3))
base = 2 / math.pi * 2 * 1e3
mo = 0.5 * sum(own)
det = dict(plate=base * 2 * M * PLATE, own=base * 2 * M * mo)
out["detector_mV_between_the_bits"] = det
out["read_noise_after_detector_mV"] = dict(plate=base * sig * PLATE, own=base * sig * mo)
print("  after an ideal detector on both ends the two bits differ by %.0f mV (plate), %.0f mV (own); the arm's thermal noise there: %.2f mV, %.2f mV" % (det["plate"], det["own"], base * sig * PLATE, base * sig * mo))
W = W_UM * 1e-6
for e, name, n in (("Si", "inner S gate", 1), ("So", "two outer S gates", 2)):
    a = lv[1].get(e, 0.0) - lv[0].get(e, 0.0)
    if a == 0:
        continue
    C = EPS0 * EPSZ * (A["len"][0] * 2 if e == "Si" else A["len"][2]) * 1e-9 * W / (A["stack"][1] * 1e-9) * n
    st = dict(plate=a * PLATE * 1e3, own=a * PLATE * 1.46e3)
    g = dict(gate=name, step_shift=a, step_mV=st, capacitance_fF=C * 1e15, current_mA_in_1p48_ps=dict((k, C * abs(v) * 1e-3 / 1.48e-12 * 1e3) for k, v in st.items()), energy_J=dict((k, C * (v * 1e-3) ** 2) for k, v in st.items()), voltage_gain=[])
    print("  %s: step from bit 0 to bit 1 %+.2f = %+.0f mV (plate), %+.0f mV (own); %.2f fF, %.2f mA (%.2f mA) in 1.48 ps, %.1e J (%.1e J)" % (name, a, st["plate"], st["own"], C * 1e15, *g["current_mA_in_1p48_ps"].values(), *g["energy_J"].values()))
    for q in gs:
        v = [q * abs(st[k]) / det[k] for k in ("plate", "own")]
        g["voltage_gain"].append(dict(g=q, ideal=dict(plate=v[0], own=v[1]), with_10_dB_loss=dict(plate=v[0] * L10, own=v[1] * L10)))
        print("     g %.2f: voltage gain %.1f (plate) / %.1f (own) after an ideal detector; %.1f / %.1f with 10 dB lost before the stage" % (q, *v, v[0] * L10, v[1] * L10))
    out["gates"].append(g)
TU = 0.24735
for r in READS:
    out["time"].append(dict(read_end=r, ps_after_slot_start=r * TU, to_edge_start_ps=(51.0 - r) * TU, to_edge_middle_ps=(54.0 - r) * TU, to_edge_end_ps=(57.0 - r) * TU, to_next_slot_ps=(58.58 - r) * TU))
dump(out, "e2_volts2_%s.json" % sys.argv[4])
