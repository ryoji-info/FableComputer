# -*- coding: utf-8 -*-
"""mk_choice.py (lane C, round 2): writes design_choice2.json once, under a temporary name and then renamed.  Every number of the arms is taken from the rows files named below (noise-free pairs of 17 slots, 100 cells per half, float64) and from lin2.py (400 cells, up to 40 THz).
usage: mk_choice.py <check|write>"""
import hashlib, json, math, os, sys, time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from core2 import *            # noqa
from core2 import arm, held
from lin2 import Lin
from opt2_eval import tau_of
OUT = os.path.join(H, "design_choice2.json")

LEN, LC, GC = (240.0, 60.0, 85.0), 160.0, 0.5279
SI, SO = (-0.20, 1.00), (1.00, 0.20)
CL85, NOM85, CL40, NOM40 = [0.125, 0.145, 0.165, 0.185, 0.200], 0.185, [0.165, 0.195, 0.225, 0.255, 0.275], 0.255
KNOWN = {"M220-G-85": 0.140, "MC2-G-85": 0.190, "MC2-G-40": 0.270}


def res(stem):
    return {(r["set"], round(r["clock"], 4)): r for r in json.load(open(os.path.join(H, stem + ".json")))["results"]}


assert abs(round(169.75 * 2 * LC / 1000 / (150 * 0.686), 4) - GC) < 1e-9
C, K = res("q_cand"), res("q_known_G")


def expected(name, clock, ps, d, table):
    r = table[(name, round(clock, 4))]
    e = r["read_ends"][1]
    n = [float(Lin(held(d, b), 400, tau=tau_of(ps)).noise((15.0,), 40.0)[0]) for b in (0, 1)]
    ok = r["speed_noise_free"] <= 0.36 and r["density_min_noise_free"] >= 0.45 and min(e["margin"].values()) > 0
    return dict(read_end=e["read_end"], wave_unequal=round(e["wave_unequal"], 4), umax=round(r["speed_noise_free"], 4), density_min=round(r["density_min_noise_free"], 4), noise_read_1um=round(math.sqrt((n[0] ** 2 + n[1] ** 2) / 2), 6), noise_read_1um_bit0=round(n[0], 6), noise_read_1um_bit1=round(n[1], 6),
                size_bit0=round(e["size0"], 4), size_bit1=round(e["size1"], 4), angle_deg=round(e["angle_deg"], 2), smallest_margin=round(min(e["margin"].values()), 4), admissible=bool(ok))


def table(name, clocks, T):
    out = []
    for A in clocks:
        r = T[(name, round(A, 4))]
        e = r["read_ends"][1]
        out.append(dict(clock=A, wave_unequal=round(e["wave_unequal"], 4), umax=round(r["speed_noise_free"], 4), density_min=round(r["density_min_noise_free"], 4), outputs_right=bool(min(e["margin"].values()) > 0 and not r["lost_noise_free"]), admissible=bool(min(e["margin"].values()) > 0 and not r["lost_noise_free"] and r["speed_noise_free"] <= 0.36 and r["density_min_noise_free"] >= 0.45)))
    return out


A = arm(len_=LEN, lc=LC, gc=GC, Si=SI, So=SO)
lv = {"bit0": {"Si": SI[0], "SoL": SO[0], "SoR": SO[0]}, "bit1": {"Si": SI[1], "SoL": SO[1], "SoR": SO[1]}}
common = {"geometry": "mirror", "stack_nm": [5, 5, 5], "lengths_nm": {"inner_S": LEN[0], "gap": LEN[1], "outer_S": LEN[2]}, "contact": {"l_c_nm": LC, "g_c": GC}, "levels": lv, "clock": {"form": "V", "electrodes": {"TL": -1.0, "TR": 1.0}}}
T85, T40 = table("P-85", CL85, C), table("P-40", CL40, C)
MC = dict(MC2)
J = {
    "status": "READY", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "law": "G", "kappa": 0.45, "A40_is_A85": True,
    "arms": [
        dict({"name": "A85", "friction_ps": 0.85}, **common, clocks=CL85, nominal_clock=NOM85, clocks_at_040=CL40, nominal_clock_at_040=NOM40,
             why="Among the arms that keep the speed at 0.36 or less and the density at 0.45 or more under law G with the new contact, this one has the largest wave for unequal bits over the linear noise of the read, within the 1 percent by which rounded neighbours differ: 1.9 times MC2 at 0.85 ps and 1.6 times at 0.40 ps. Its two bits put the arm's own odd wave at 0.88 and 1.08 THz (0.85 ps), on both sides of the clock's 1 THz, so the outputs have nearly the same size and differ by 57 degrees.",
             expected=expected("P-85", NOM85, 0.85, A, C), expected_at_040=expected("P-40", NOM40, 0.40, A, C), noise_free_rows=T85, noise_free_rows_at_040=T40),
        dict({"name": "A40", "friction_ps": 0.40}, **common, clocks=CL40, nominal_clock=NOM40,
             why="The same arm as A85 (A40_is_A85 is true). It loses about 1 percent of wave over noise against the best arm found for 0.40 ps, and the plan asks for one arm where the loss is under 10 percent.",
             expected=expected("P-40", NOM40, 0.40, A, C), noise_free_rows=T40)],
    "nominal_clocks": KNOWN,
    "expected_of_the_known_arms": {
        "M220-G-85": expected("M220-G-85", KNOWN["M220-G-85"], 0.85, dict(M220), K), "MC2-G-85": expected("MC2-G-85", KNOWN["MC2-G-85"], 0.85, MC, K), "MC2-G-40": expected("MC2-G-40", KNOWN["MC2-G-40"], 0.40, MC, K)},
    "noise_free_rows_of_the_known_arms": {n: table(n, sorted(a for s, a in K if s == n), K) for n in KNOWN},
    "notes": [
        "One program (lane C's own, core2.py and lin2.py). No number here is a two-code result.",
        "A40 is A85: the sets A40-G-40 and A85-G-40 are then the same rows. One run is enough for both.",
        "Lengths are per half of the mirrored arm, as in plan2_values.json. l_c is the whole length of the contact, centred on the middle of the arm.",
        "expected: noise-free pair of two rows of 17 slots with switching bits (Part VI, Appendix C, rows A and B), law G, kappa 0.45, 10-nm edges, 100 cells per half, read period ending 42.864; umax and density_min are the extremes over all cells and every second time step of both rows.",
        "noise_read_1um: linear noise of the odd read at rest per quadrature, W = 1 um, smoothed with sigma 15 nm, 400 cells per half, up to 40 THz; root mean square of the two bits. For W = 0.686 um divide by sqrt(0.686).",
        "The last clock of each list is outside the limits (speed 0.36 or density 0.45), the one before it is the nominal clock.",
        "Speed 0.36 and density 0.45 are reached at almost the same clock (0.85 ps: about 0.193 and 0.196).",
        "MC2 at its nominal clocks (0.190 at 0.85 ps, 0.270 at 0.40 ps) is only 0.003 above the density limit in this program. A code that finds it just below the limit will choose one step lower by its own rule; the comparison at the nominal clock stays as it is."],
}
for a in J["arms"]:
    t = a["noise_free_rows"]
    assert [x["admissible"] for x in t] == [True] * 4 + [False], (a["name"], t)
    assert a["expected"]["admissible"]
for n, v in J["expected_of_the_known_arms"].items():
    assert v["admissible"], n
text = json.dumps(J, indent=1, allow_nan=False)
if sys.argv[1] == "write":
    assert not os.path.exists(OUT), "written once only"
    with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    json.load(open(OUT + ".tmp"))
    os.replace(OUT + ".tmp", OUT)
    print("written", J["time"], hashlib.sha256(open(OUT, "rb").read()).hexdigest().upper())
else:
    print(text)
