# -*- coding: utf-8 -*-
"""second sitting: make_gain2.py with the new result files.  Puts the results of lane D, round 2, into one file: gain2.json (numbers of every table of REPORT.md, exact settings of the three most important runs, tests, sha-256 of every result file and program)"""
import datetime
import glob
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(n):
    p = os.path.join(HERE, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def trim(o, depth=0):
    """searches: only the best cells;  numbers to 6 digits;  long lists out"""
    if isinstance(o, dict):
        return {k: trim(v, depth + 1) for k, v in o.items() if k not in ("history", "x", "switching", "by_arm", "raw", "ts")}
    if isinstance(o, list):
        return [trim(v, depth + 1) for v in o] if len(o) <= 400 else "left out: %d values, see the file" % len(o)
    if isinstance(o, float):
        return float("%.6g" % o) if o == o and abs(o) != float("inf") else None
    return o


GROUPS = {
    "E0_tests": ["t0_bridge.json", "t1_half_bridge.json", "t2_linear.json", "t3_round1.json", "t4_second.json", "t5_noise_u48.json", "dt_test.json", "gfast_test.json", "gwired2_test.json"],
    "E1a_part5_cell": ["e1a_part5_G.json", "e1a_fine_R0_m3.json"] + sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1a_grid_*.json")) + glob.glob(os.path.join(HERE, "e1a_peak_*.json"))),
    "E1a_held_middle_against_a_real_contact": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1a_side_*.json"))) + ["cells_part5.json"],
    "E1b_run_B": ["e1b_runB.json", "e1_rates_B.json"],
    "E1c_search": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1c_*.json"))),
    "E1c_checks": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1_slots_*.json")) + glob.glob(os.path.join(HERE, "e1_check_*.json")) + glob.glob(os.path.join(HERE, "e1_big_*.json")) + glob.glob(os.path.join(HERE, "e1_big2_*.json"))) + ["e1_rates_closedG.json"],
    "E1c_second_sitting_checks_of_the_best_cells": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "check_best_*.json")) + glob.glob(os.path.join(HERE, "law_compare_*.json")) if not p.endswith("check_best_A85.json")) + ["estimate_gain.json"],
    "E1c_second_sitting_checks_of_the_loaded_cells": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "check_loaded_*.json"))),
    "E1c_rows_of_wired_cells_second_program": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "gwired2_*.json")) + glob.glob(os.path.join(HERE, "check_wired_*.json")) if not p.endswith("_test.json")),
    "E1d_cell_W": ["e1_rates_W.json", "e1_rates_W2.json"],
    "E1e_half_frequency": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1_rates_H*.json"))),
    "E1_other_rates": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e1_rates_R*.json")) + glob.glob(os.path.join(HERE, "e1_rates_G*.json"))),
    "E2_i_slope": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e2_graded_*.json"))),
    "E2_ii_noise_and_row": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e2_map_*.json")) + glob.glob(os.path.join(HERE, "e2_chain_*.json")) + glob.glob(os.path.join(HERE, "e2_row_*.json"))),
    "E2_iii_iv_volts_time": sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "e2_volts2_*.json")) + glob.glob(os.path.join(HERE, "e2_reads_*.json"))),
}
out = {
    "status": "final",
    "written": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + " JST",
    "by": "lane D (gain), round 2",
    "units": "length 576.62 nm, time 0.24735 ps (carrier frequency 0.24735 = 1 THz), density 1e12 per cm2, potential 0.6340 V, impedance 169.75 ohm um; rates per carrier period unless the name says per_ps (at 1 THz the two are equal, at 0.5 THz a period is 2 ps)",
    "warnings": ["e1c_H57G.json: cells whose middle is held through 57.2 ohm um by the rule of Part V. Their growth is made by that rule; with a contact that follows the momentum they decay (e1a_side_H57G_SiSo.json).",
                 "e1b_runB.json: the rates of run B under law G with a pump are means over five periods of a wave that is not in step with the pump; they are not growth rates. Use e1_rates_B.json.",
                 "e1c_wired_G85.json and e2_row_A85_more.json belong to runs of the first sitting that were cut off; they are not used. The finished row is e2_row_A85_more2.json. check_best_A85.json belongs to a check that I stopped; it is not used either.",
                 "e1c_wired_loaded.json (first sitting): means over eight late periods of a wave that had sunk to the rounding error; not growth rates. Use gwired2_loaded.json.",
                 "e1c_R85b.json, e1c_G85a.json, e1c_R60.json, e1c_R40.json (first sitting): these rate searches had not converged. Use e1c_slope_*.json, e1c_cma_*.json and check_best_*.json.",
                 "e1c_slopeload_L85.json, e1c_cmaload_L85.json, e1c_cmaload_L85b.json: searches on 42 cells per half. Their gains (4 to 7) are overstated: on finer grids the same cells run faster than allowed. Use check_loaded_L85.json and check_loaded_L85f.json.",
                 "e1c_survey_S1.json: its list of the best cells holds cells beyond the speed limit (merit with a penalty); the rates inside the limits are in best_inside_the_limits.",
                 "e1c_L85a.json: its fourth island is a false cell at the Fermi velocity (penalties too weak).",
                 "e1a_part5_G.json, held through 57.2 ohm um, p 0.30 and more: false growth of the second program with the smoothing 0.2 at steep fronts. Use e1a_grid_R57.2.json."],
    "three_most_important_runs": load("three_runs.json"),
    "cells_law_G": load("cells_law_G.json"),
    "answers": load("answers.json"),
    "check_of_the_packages": load("check_packages.json"),
}
used = []
for g, names in GROUPS.items():
    out[g] = {}
    for n in names:
        d = load(n)
        if d is not None:
            out[g][n] = trim(d)
            used.append(n)
out["sha256"] = {os.path.basename(p): sha(p) for p in sorted(glob.glob(os.path.join(HERE, "*.json")) + glob.glob(os.path.join(HERE, "*.py"))) if os.path.basename(p) != "gain2.json"}
p = os.path.join(HERE, "gain2.json")
json.dump(out, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(out["written"], sha(p), "%.0f kB" % (os.path.getsize(p) / 1024), "| files used:", len(used))
