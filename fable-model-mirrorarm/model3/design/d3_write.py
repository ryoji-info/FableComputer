# -*- coding: utf-8 -*-
"""d3_write.py (lane C, round 3): predictions3.json from the rows of this program.
usage: d3_write.py <json name> <loop json ...>      reads d3_pool_read.json, d3_modes_read.json, d3_ana_read.json (d3_read.py), d1_*.json, analogue_reference.json and the loop files named"""
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

H = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8"))
pool, modes, ana, ref = J("d3_pool_read.json"), J("d3_modes_read.json")["results"], J("d3_ana_read.json"), J("analogue_reference.json")
loops = [J(n) for n in sys.argv[2:]]
strip = J("strip_choice.json")
pairs = {0.85: J("d1_pairs_85.json")["results"], 0.40: J("d1_pairs_40.json")["results"]}
a85 = {ps: [r for r in pairs[ps] if r["arm"] == "A85"][0]["read_ends"][1] for ps in pairs}
CODE_WAVE = {0.85: dict(first=0.6169, second=0.6123), 0.40: dict(first=0.4221, second=0.4186)}      # round 2's reports of the two codes, wave for unequal bits of A85 at the nominal clocks
Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
R = lambda v, n=4: [round(float(q), n) for q in np.ravel(v)]


tiny = lambda x: 0.0 if x < 1e-9 else float("%.2g" % x)


def poisson_range(a, b):
    """95 percent range of a Poisson count whose mean lies between a and b: lower end from the smaller mean, upper end from the larger one"""
    def cum(m):
        p, c, out_ = math.exp(-m), 0.0, []
        for k in range(int(m + 12 * math.sqrt(m) + 20)):
            c += p
            out_.append(c)
            p *= m / (k + 1)
        return out_
    lo, hi = cum(min(a, b)), cum(max(a, b))
    return [next(k for k, c in enumerate(lo) if c > 0.025), next(k for k, c in enumerate(hi) if c >= 0.975)]


def expected(q, n, sc, extra=0.0, weights=None):
    """chance of a wrong level per slot from a Gaussian with the measured spread; levels weighted as for random bits.  extra: rms of the stage's random number"""
    s = math.hypot(q["noise"][str(sc)]["spread"], extra)
    F = [m / s for m in q["margins"]]
    w = [math.comb(n, k) / 2 ** n for k in range(n + 1)] if weights is None else weights
    up = [Q(F[k]) if k < n else 0.0 for k in range(n + 1)]
    dn = [Q(F[k - 1]) if k > 0 else 0.0 for k in range(n + 1)]
    return sum(a * (b + c) for a, b, c in zip(w, up, dn)), F


SEEN = {}                                                 # counts of the loop runs, summed over files
for L in loops:
    for r in L["results"]:
        t_ = SEEN.setdefault((L["job"] == "ser", r["friction_ps"], r["noise_scale"], r["s_stage"], "hold_96" if L["job"] == "hold96" else r["kind"]), {})
        for k, v in r.items():
            if k not in ("friction_ps", "noise_scale", "s_stage", "kind"):
                t_[k] = v if k not in t_ else (min(t_[k], v) if k.startswith("smallest") else t_[k] + v)
sets = []
for ps, tag in ((0.85, "85"), (0.40, "40")):
    clk = {0.85: 0.185, 0.40: 0.255}[ps]
    A, S = pool["%.2f" % ps], pool["A85S %.2f" % ps]
    e200 = a85[ps]
    M200 = abs(complex(*e200["P1"]) - complex(*e200["P0"])) / 2
    for name, n, q, arm in (("C0-" + tag, 2, A["n2"], "A85"), ("HS-" + tag, 2, S["n2"], "A85S"), ("G3-" + tag, 3, A["n3"], "A85"), ("G7-" + tag, 7, A["n7"], "A85"), ("ACC-" + tag, 2, A["n2"], "A85"), ("SER-" + tag, 3, A["n3"], "A85")):
        outs = {"C0": ["SUM", "CARRY", "OR"], "HS": ["SUM", "CARRY", "OR"], "G3": ["MAJ", "SUM", "CARRY"], "G7": ["bit0", "bit1", "bit2"], "ACC": ["update"], "SER": ["sum bit", "carry"]}[name.split("-")[0]]
        rec = dict(name=name, arm=arm, friction_ps=ps, clock=clk if arm == "A85" else strip["%.2f" % ps]["nominal_clock"], arms=n, outputs=outs, read_end=q["read_end"], F_min_at_the_other_read_ends_scale_1={k: round(v, 2) for k, v in q["F_at_the_other_read_ends"].items()}, theta_deg=q["theta_deg"],
                   thresholds=R(q["thresholds"]), margins=R(q["margins"]), spread=round(q["noise"]["1"]["spread"], 5), F=R(q["noise"]["1"]["F"], 2), F_min=round(q["noise"]["1"]["F_min"], 2), spread_scale_2=round(q["noise"]["2"]["spread"], 5), F_min_scale_2=round(q["noise"]["2"]["F_min"], 2),
                   from_rows=dict(cells_per_half=100, arm_rows_with_noise_per_scale=q["noise"]["1"]["arm_rows"], independent_groups_per_scale=q["noise"]["1"]["independent_groups"], slots=q["noise"]["1"]["slots"], wrong_levels_seen=dict(scale_1=q["noise"]["1"]["wrong_level_per_deal"], scale_2=q["noise"]["2"]["wrong_level_per_deal"])),
                   works=True, tests=[])
        if arm == "A85":
            rec["smallest_margin_expected_in_the_codes"] = {c: round(min(q["margins"]) * w / pool["wave_100"]["%.2f" % ps], 4) for c, w in CODE_WAVE[ps].items()}
            rec["smallest_margin_on_200_cells"] = round(min(q["margins"]) * 2 * M200 / pool["wave_100"]["%.2f" % ps], 4)
        else:
            rec["smallest_margin_on_200_cells"] = strip["%.2f" % ps]["expected"]["margin"]
            rec["smallest_margin_expected_in_the_codes"] = {c: round(strip["%.2f" % ps]["expected"]["margin"] * w / (2 * M200), 4) for c, w in CODE_WAVE[ps].items()}
        sl = {("A85", 0.85): 0.005166, ("A85S", 0.85): 0.005194, ("A85", 0.40): 0.005136, ("A85S", 0.40): 0.005109}[(arm, ps)] / math.sqrt(0.686)          # lin3.log: linear noise of one arm of W0
        rec["spread_from_the_linear_noise"] = dict(scale_1=round(sl * math.sqrt(n), 5), scale_2=round(2 * sl * math.sqrt(n), 5))
        rec["F_min_expected_in_the_codes"] = {c: dict(scale_1=round(v / (sl * math.sqrt(n)), 1), scale_2=round(v / (2 * sl * math.sqrt(n)), 1)) for c, v in rec["smallest_margin_expected_in_the_codes"].items()}
        kinds = {"C0": [("random", 1024, None)], "HS": [("random", 1024, None)], "G3": [("random", 1024, None), ("program_mode_1", 512, None), ("program_mode_2", 512, None)], "G7": [("random", 1024, None)],
                 "ACC": [(k, s, st) for st in (0, 1) for k, s in (("toggle", 32 * 24), ("hold", 16 * 24))] + [("hold_96", 4 * 96, 1)], "SER": [("words", 64 * 16, 0), ("words", 64 * 16, 1)]}[name.split("-")[0]]
        for kind, slots, st in kinds:
            for sc in (1, 2):
                p, F = expected(q, n, sc, extra=(st or 0) * q["noise"]["1"]["spread"])
                t = dict(kind=kind, noise_scale=sc, s_stage=st, slots_planned=slots, wrong_level_expected=tiny(p * slots), wrong={o: tiny(p * slots) for o in outs}, F_with_the_stage=round(min(F), 2) if st is not None else None, rows_lost=0)
                if kind.startswith("program"):
                    m_ = [r for r in modes if r["friction_ps"] == ps and r["mode"] == int(kind[-1]) and r["noise_scale"] == sc][0]
                    t["seen_in_own_rows"] = {k: m_[k] for k in ("groups", "slots", "wrong_level", "wrong_MAJ", "wrong_AND", "wrong_OR", "first_slots_after_a_change", "F_min", "lowest_right")}
                if name.startswith(("ACC", "SER")):
                    k_ = (name.startswith("SER"), ps, sc, st, kind)
                    if k_ in SEEN:
                        t["seen_in_own_rows"] = SEEN[k_]
                    if name.startswith("ACC"):
                        t["wrong_updates_expected"] = t["wrong_level_expected"]
                    else:
                        t["wrong_words_expected"] = tiny(p * slots)
                rec["tests"].append(t)
        sets.append(rec)

an = dict(tables="analogue_reference.json (200 cells per half); the rows with noise below use tables of their own grid (100 cells per half)", Q1=[], Q2=[], Q3=[], spread=ana["arms"])
for r in ana["Q1"]:
    if r["noise_scale"] == 0:
        an["Q1"].append(dict(friction_ps=r["friction_ps"], noise_scale=0, reads_seen=r["reads"], largest_deviation_of_u_from_x=r["largest_deviation_in_M"], rms_deviation=r["spread_in_M"], thresholds=[dict(r=t, x_star=t, width=0.0) for t in (-0.6667, -0.3333, 0.0, 0.3333, 0.6667)]))
        continue
    an["Q1"].append(dict(friction_ps=r["friction_ps"], noise_scale=r["noise_scale"], reads_planned={1: 2048, 2: 1024}[r["noise_scale"]], reads_seen=r["reads"], spread_in_M=r["spread_in_M"], mean_shift_in_M=r["mean_shift_in_M"],
                         thresholds=[dict(r=t["r"], x_star=round(t["r"] - r["mean_shift_in_M"], 4), width=round(t["width_from_spread_near"], 4), width_from_the_linear_noise=[q["width_scale_%d" % r["noise_scale"]] for w_ in ref["Q1"] if w_["friction_ps"] == r["friction_ps"] for q in w_["thresholds"] if abs(q["r"] - t["r"]) < 1e-3][0],
                                          fit_of_the_shares=dict(x_star=round(t["x_star_fit"], 4), width=round(t["width_fit"], 4))) for t in r["thresholds"]],
                         how="x_star = r minus the mean of u - x over all own reads; width = standard deviation of u - x in the reads within 0.17 of the threshold. The fit of an error function to the share above the threshold is given beside it; with x in steps of 0.1 and a width of 0.02 to 0.03 only one value of x lies on the slope, so at noise scale 1 the shares do not fix the width (the fit can come out anywhere between 0 and about 0.05): take the standard deviation of u",
                         per_x=[dict(x=round(q["x"], 2), reads=q["reads"], mean_u=round(q["mean_u"], 4), std_u=round(q["std_u"], 4)) for q in r["per_x"]]))
for k in ("Q2", "Q3"):
    for r in ana[k]:
        c = [c for c in ref["cases"] if c["set"] == (k if k == "Q2" else k + " " + r["grid"]) and c["friction_ps"] == r["friction_ps"] and c["w"] == r["w"] and c["sign_B"] == r["sign_B"] and c["variant"] == r["variant"]][0]
        e2 = c["wrong_points_without_noise"] if r["noise_scale"] == 0 else c["expected_wrong_reads"]["scale_%d" % r["noise_scale"]]["wrong"]
        assert isinstance(e2, (int, float)), e2
        q = dict(r, expected_wrong_from_the_200_cell_tables=e2, range_95=[int(e2)] * 2 if r["noise_scale"] == 0 else poisson_range(r["expected_wrong_gauss"], e2))
        if k == "Q2":
            q["expected_right"] = round(r["planned_reads"] - r["expected_wrong_gauss"], 1)
        elif r["grid"] == "5x5" and r["noise_scale"] == 1:
            q["first_8_per_point_expected_wrong"] = dict(reads=200, wrong=round(r["expected_wrong_gauss"] / 5, 2), from_the_200_cell_tables=round(e2 / 5, 2))
        an[k].append(q)
out = dict(status="READY", code="design", made_by="design (lane C)", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", stored_before="any count of the two codes of round 3: the folders first, second, recount_first, recount_second of round 3 were not opened, and the plan says that they are filled later",
           program="leap.py (one-dimensional fluid of plan 2's section 1, law G, contact with exchange, noise smoothed over 15 nm; leapfrog, 100 cells of 3.85 nm per half, 32 bit); tests in REPORT.md",
           how=dict(margins="from noise-free rows of this program on 100 cells per half; the two codes' grids give waves that are 1 to 2 percent smaller, see smallest_margin_expected_in_the_codes (scaled with the waves that round 2 reports for each code)",
                    spread="root mean square of v with noise minus v of the same slot without noise, own rows", wrong="number of wrong outputs in the planned slots from a Gaussian with the measured spread; for all sets of 2.0 to 2.3 the plain reading is: 0 wrong expected",
                    analogue="expected_wrong_gauss: planned reads times the chance from a Gaussian of the measured spread around the held value; expected_wrong_all_pairs: planned reads times the share of wrong pairs among all pairs of own arm reads at the two inputs; seen: pairs that use every read once",
                    small_numbers="an expected number below 1e-9 is written as 0.0 (Gaussian of the measured spread; how the tails go so far out is not known from any run)",
                    chance="a count with a small expected number m comes out as a Poisson number: 0 to about m + 2 sqrt(m) is no surprise. range_95 of the analogue counts: 95 percent range of a Poisson number whose mean lies between expected_wrong_gauss (100 cells) and expected_wrong_from_the_200_cell_tables (analogue_reference.json, linear noise); without noise: the number of wrong points of the 200-cell tables",
                    grids="near a symbol's edge the counts depend on the table to 0.01 in u; a code with another grid must use its own table, and its counts of the uncorrected variant can differ by whole points"),
           sets=sets, analogue=an)


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


p = os.path.join(H, sys.argv[1])
assert not os.path.exists(p), "written once"
json.dump(clean(out), open(p + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
os.rename(p + ".tmp", p)
print(p, os.path.getsize(p), "sha256", hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
for s in sets:
    print("%-7s n %d read end %.3f margin %.4f spread %.5f F %.1f / %.1f; %s" % (s["name"], s["arms"], s["read_end"], min(s["margins"]), s["spread"], s["F_min"], s["F_min_scale_2"], "; ".join("%s x%d%s: %.1g of %d%s" % (t["kind"], t["noise_scale"], "" if t["s_stage"] is None else " s%d" % t["s_stage"], t["wrong_level_expected"], t["slots_planned"], ", seen %s" % json.dumps({k: v for k, v in t["seen_in_own_rows"].items() if k.startswith(("wrong", "slots"))}) if "seen_in_own_rows" in t else "") for t in s["tests"])))
