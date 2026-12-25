# -*- coding: utf-8 -*-
"""C2: writes design_choice.json (lane C, second sitting), from seq_4w.json and seq_4r.json (rows of 17 slots, 100 cells per half) and the linear noise of lin.py."""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lin
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
ds = []
WHY = {"MC1": "Levels between -0.50 and +1.00 on any S gate. A large change of the density under the inner S gate turns the phase of the odd wave, the outer S gates change the other way, so that less charge has to pass the contact and the wave for unequal bits per noise is the largest found at a fluid speed of at most 0.36; the clock stays on the two top-gate halves only, because a second fast voltage on the outer S gates gained 1 % at most.",
       "MC2": "The same arm (same lengths, same contact, same clock electrodes) with levels between -0.30 and +0.50, the range that Part VI mapped; best found in that range within 1 %."}
for name, f in (("MC1", "seq_4w.json"), ("MC2", "seq_4r.json")):
    R = json.load(open(os.path.join(H, f)))
    d0 = R["rows"][0]["design"]
    sg = [lin.sigma("mirror", d0["Si"][b], d0["So"][b], tuple(d0["len"]), d0["gc"], d0["lc"]) for b in (0, 1)]
    s = math.sqrt((sg[0] ** 2 + sg[1] ** 2) / 2)
    by = []
    for r in R["rows"]:
        q = r["reads"]["y"]
        by.append(dict(clock=r["design"]["A"], wave_unequal=round(q["D"][1], 4), size0=round(abs(complex(*q["Z0"][1])), 4), size1=round(abs(complex(*q["Z1"][1])), 4), umax=round(r["umax"], 4),
                       margin={k: round(q["margins"][1][k], 4) for k in ("SUM", "CARRY", "OR")}, outputs_right=bool(min(q["margins"][1].values()) > 0), wave_unequal_over_noise_1um=round(q["D"][1] / s, 1)))
    best = [b for b in by if b["umax"] <= 0.36][-1]
    ds.append(dict(name=name, geometry="mirror", lengths_nm=dict(inner_S=d0["len"][0], gap=d0["len"][1], outer_S=d0["len"][2]), contact=dict(l_c_nm=d0["lc"], g_c=d0["gc"]),
                   levels=dict(bit0=dict(Si=d0["Si"][0], SoL=d0["So"][0], SoR=d0["So"][0]), bit1=dict(Si=d0["Si"][1], SoL=d0["So"][1], SoR=d0["So"][1])),
                   clock=dict(form="V", electrodes=dict(TL=-1.0, TR=1.0)), clocks=[b["clock"] for b in by], why=WHY[name],
                   expected=dict(at_clock=best["clock"], wave_unequal=best["wave_unequal"], umax=best["umax"], noise_read_1um=round(s, 6), noise_read_1um_bit0=round(sg[0], 6), noise_read_1um_bit1=round(sg[1], 6)), expected_by_clock=by))
    print(name, sg, s, best)
nh = lin.NU0 * 1j * lin.W0 / (1 + 1j * lin.W0 * lin.TEE)
fac = {}
for lev in (1.0, 0.5, 0.1, 0.05):
    h = 1 + lev
    m, K = math.sqrt(h), float(lin.K_of(h, lin.G_S))
    c = (m * K + nh / m) / (m * (K + nh))
    fac["%+.2f" % lev] = [round(abs(c), 4), round(math.degrees(math.atan2(c.imag, c.real)), 2)]
out = dict(status="READY", time=time.strftime("%Y-%m-%d %H:%M:%S"), made_by="lane C, second sitting, one program (mir2.py), 100 grid cells per half, no noise; noise: linear, lin.py", designs=ds,
           notes=["Lengths are those of one half, the arm is mirror-symmetric: outer S, gap, inner S, inner S, gap, outer S; half length 415.0 nm. Si is one electrode under both inner stretches (510 nm).",
                  "R_c = 150 ohm um, W = 0.686 um; g_c = 169.75 x 2 l_c / (R_c W).",
                  "expected: wave for unequal bits and largest |q/h| over the whole noise-free pair of 17 slots with switching bits, read y at the read end 42.864. On 200 cells per half the wave comes out about 3 % smaller and the speed 1 to 2 % smaller; on 50 cells the speed is up to 15 % too large: use at least 100 cells per half.",
                  "The last clock of each list is meant to lie above the speed limit 0.36, the one before it below.",
                  "Read of the plan's part A at an end whose outer S gate is shifted (rest density h_s not 1): the density that belongs to V = m K (h - h_ref) - (m/h_s) P is V / (m K + (m/h_s) nu^ s). The plan's divisor m (K + nu^ s) is the same only at h_s = 1. With the plan's divisor the read of these two designs differs from Part VI's y by up to 6 % of the wave (a fixed factor per bit level, given here as y-like over plan's read: size, angle in degrees); with the exact one by the grid error only."],
           factor_exact_over_plan_read=fac)
fn = os.path.join(H, "design_choice.json")
assert not os.path.exists(fn)
json.dump(out, open(fn + ".tmp", "w", encoding="utf-8"), indent=1)
os.replace(fn + ".tmp", fn)
print(json.dumps(out, indent=1)[:6000])
