# -*- coding: utf-8 -*-
"""Stage B: writes stageB_first.json (result_schema2.md, part 3) and ROWS_B.md from the files of the runs.  Written 24 December 2026.  No graphics processor.  Every number is read or counted again from the stored files.
usage: b_make.py            (prints the tables of REPORT_B.md)"""
import glob
import hashlib
import json
import os
import time

import numpy as np

import b_pump as B
import b_rows as R1
import rows3 as R
from cell3 import HERE, PS, TC
from pump3 import powers

load = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8")) if os.path.exists(os.path.join(HERE, f)) else None
arr = lambda p: np.array([np.nan if x is None else x for x in p[0]], float) + 1j * np.array([np.nan if x is None else x for x in p[1]], float)
CEIL = 0.429; EDGE = "10-nm edge of the stiffness, 80 cells, 400 steps per half period"
ENDS = {"density": "contact law at all times (density kept at R = 0), no stress while fluid flows in; the change spread over +-0.01 of speed", "both": "contact law and no stress at all times (the control form of Part V's package)"}


def two_powers(Z, a=0, b=20):
    """rate per ps of the largest of the two powers per carrier period that fit the phasors of the periods a ... b - 1"""
    z = Z[a:b]
    if not np.isfinite(z).all() or not np.abs(z).all():
        return None
    try:
        p = powers(z, 2); big = max(x[1] * abs(x[0]) ** (len(z) / 2) for x in p); return float(max(np.log(abs(x[0])) / TC / PS for x in p if x[1] * abs(x[0]) ** (len(z) / 2) > 1e-3 * big))
    except Exception:
        return None


def b1():
    R1.result(); sets = load("b_B1.json")["sets"]; held = [x for x in load("b_held.json")["rows"] if x["law"] == "G" and x["R_ohm_um"] == 150 and x["cells"] == 99]; h = {"law": "G", "R_ohm_um": 150, "read_end": 42.864}
    for d in "ND":
        a, b = [x for x in held if x["design"] == d]; p, q = complex(*a["Z"][1]), complex(*b["Z"][1]); h[d] = dict(clock=a["clock"], drift_J=a["drift_J"], sizes=[abs(p), abs(q)], angle_deg=float(np.degrees(np.angle(q / p))), wave_unequal=abs(q - p), umax=[a["umax"], b["umax"]], density_min=min(a["density_min"], b["density_min"]), lost=a["lost"] or b["lost"])
    return sets, h


def b2():
    T, O, G, X = load("b_B2.json"), load("b_onset.json"), load("b_grid2.json"), load("b_beyond.json"); out = {"density": [], "both": []}; odd = []
    key = lambda r: (r["law"], r["friction_ps"], r["source_end"], r["R_ohm_um"])
    for o in O["rows"]:
        rows = sorted([r for r in T["rows"] if key(r) == key(o)], key=lambda r: r["p"]); L = []
        for r in rows:
            run = r["run_from_rest"]; top = r["rates"][0]; s = B.slope_of(r["Z_sine_start"], 20, 40); e = dict(p=r["p"], rate_per_ps=top[0], umax=r["umax"], lost=bool(run["lost"]), rate_from_phasors_periods_20_to_39=s, frequency_THz=top[1], density_min=r["density_min"], umax_run_from_rest=run["umax"], above_0_429=bool((r["umax"] or 9) > CEIL or run["umax"] is None or run["umax"] > CEIL), lost_at=run["lost_at"])
            if r["place_of_the_wave"] != 0:
                e["least_damped_wave_near_1_THz"] = dict(rate_per_ps=r["rate_matrix"], frequency_THz=r["frequency_THz"]); odd.append((key(r), r["p"], top, r["rate_matrix"], r["frequency_THz"]))
            if s is None or abs(s - top[0]) > 0.002:
                e["rate_from_phasors_two_powers"] = two_powers(arr(r["Z_wave_start"]))
            L.append(e)
        note = [ENDS[o["source_end"]], EDGE]; more = {}
        g = [x for x in (G["rows"] if G else []) if key(x) == key(o)]
        if g:
            more["other_grids"] = [dict(case=x["case"], onset_p=x["onset_p"], umax_at_onset=x.get("umax_at_onset"), p=x["p"], rate_per_ps=x["rate_per_ps"]) for x in g]
        x = [x for x in (X["rows"] if X else []) if key(x) == key(o)]
        if x:
            more["above_0_36"] = [dict(cells=v["cells"], followed_to_p=v["rows"][-1][0] if v["rows"] else None, onsets=v["onsets"], rows=[dict(p=w[0], rate_per_ps=w[1], frequency_THz=w[2], umax=w[3], density_min=w[4]) for w in v["rows"]]) for v in x]
        on, uo = o.get("onset_p"), o.get("umax_at_onset"); hi = [v for v in more.get("above_0_36", []) if v["cells"] == 80]
        if on is None and hi:
            v = hi[0]; w = v["rows"]; k = [(a, b) for a, b in zip(w[:-1], w[1:]) if a["rate_per_ps"] < 0 <= b["rate_per_ps"]] if v["onsets"] else []
            if k:
                a, b = k[0]; f = -a["rate_per_ps"] / (b["rate_per_ps"] - a["rate_per_ps"]); on, uo = a["p"] + f * (b["p"] - a["p"]), a["umax"] + f * (b["umax"] - a["umax"]); note.append("the onset lies above the plan's largest pump of 0.36")
            else:
                note.append("no onset up to p %.2f, the last pumped state that was found when the pump was raised in steps of 0.01" % v["followed_to_p"])
        out[o["source_end"]].append(dict(law=o["law"], friction_ps=o["friction_ps"], R_ohm_um=o["R_ohm_um"], source_end=o["source_end"], rows=L, onset_p=on, umax_at_onset=uo, note="; ".join(note), **more))
    return out, odd


def b3():
    out = []
    for f, name in (("run_B", "run_B"), ("cell_W", "cell_W"), ("law_G_closed", "law_G_cell"), ("law_G_loaded", "law_G_cell_loaded_without_its_load")):
        d = load("b_B3_%s.json" % f)
        if not d:
            continue
        for l in d["laws"]:
            rates = []
            for r in l["rates"]:
                rates.append(dict(scale=r["scale"], rate_per_ps=r.get("rate_matrix"), umax=r["umax"], frequency_THz=r.get("frequency_THz"), in_step_with_the_pump=r.get("in_step_with_the_pump"), rate_from_phasors_periods_20_to_39=B.slope_of(r["Z_sine_start"], 20, 40), rate_from_phasors_two_powers=two_powers(arr(r["Z_wave_start"])), density_min=r["density_min"], umax_run_from_rest=r["run_from_rest"]["umax"], density_min_run_from_rest=r["run_from_rest"]["density_min"], lost=r["run_from_rest"]["lost"]))
            slot = [{k: s[k] for k in ("scale", "gain_largest", "gain_smallest", "umax", "response", "density_min", "input_a", "lost")} for s in l["one_slot"]]; out.append(dict(cell=name, name_in_the_file=f, law=l["law"], cells=d["cells"], npp=d["npp"], rates=rates, one_slot=slot))
        d = load("b_B3_%s_fine.json" % f)
        for l in (d["laws"] if d else []):
            e = [e for e in out if e["name_in_the_file"] == f and e["law"] == l["law"]][0]; e["twice_the_cells"] = dict(cells=d["cells"], npp=d["npp"], rates=[dict(scale=r["scale"], rate_per_ps=r.get("rate_matrix"), umax=r["umax"]) for r in l["rates"]], one_slot=[{k: s[k] for k in ("scale", "gain_largest", "gain_smallest", "umax")} for s in l["one_slot"]])
    d, g = load("b_B3_law_G_loaded_with_load.json"), load("b_load_rates.json")
    if d:
        for l in d["laws_with_load"]:
            rt = [dict(scale=r["scale"], rate_per_ps=r["rate_per_ps"], umax=r["umax"], frequency_THz=r["frequency_THz"], rate_from_phasors_periods_20_to_39=r.get("slope_periods_20_to_39") if r["scale"] else None, rate_from_phasors_periods_40_to_59=r.get("slope_periods_40_to_59") if r["scale"] else None, density_min=r["density_min"], lost=bool(r.get("lost", False))) for r in (g["rows"] if g else []) if r["law"] == l["law"]]
            slot = [{k: s[k] for k in ("scale", "gain_largest", "gain_smallest", "umax", "response", "density_min", "input_a", "lost")} for s in l["one_slot_with_load"] + l["one_slot_with_load_input_0_01"]]
            out.append(dict(cell="law_G_cell_loaded", name_in_the_file="law_G_loaded", law=l["law"], cells=d["cells"], npp=d["npp"], note="each end of the sheet carries the wire of cells_law_G.json: a capacitor X = %g behind %g ohm um; output = odd part of the wires' potential x (1 - t_S)/K_S(1); without a pump the followed wave falls to the level of rounding before period 20, so no slope is given there" % (d["X"], d["R_ohm_um"]), rates=rt, one_slot=slot))
    d = load("b_small.json")
    if d:
        for e in out:
            x = [x for x in d["rows"] if x["cell"] == e["name_in_the_file"]]
            if x and e["cell"] != "law_G_cell_loaded":
                e["one_slot_with_input_0_002"] = [{k: s[k] for k in ("scale", "input_a", "gain_largest", "gain_smallest", "umax", "density_min", "response")} for s in x[0]["one_slot"] if s["law"] == e["law"] and s["input_a"] == 0.002]
    return out


def second(f):
    d = load(f); out = []
    for r in (d["rows"] if d else []):
        if "scales" in r:
            x = r["rate"]; out.append(dict({k: r[k] for k in ("cell", "law", "cells", "steps_per_period", "filter", "scales")}, rate_per_ps=[B.num(a) for a in x["rate_per_ps"]], umax=[B.num(a) for a in x["umax"]], one_slot=r["one_slot"]))
        else:
            out.append({k: r[k] for k in r if k != "Z"})
    return out


def rows_md(sets):
    o = ["# Rows of the first code, round 2, stage B", "", "Written by `b_make.py`, 24 December 2026, %s JST. For the recount: this page and the files named here are enough." % time.strftime("%H:%M"), "",
         "## B1: row files in `b_rows\\`", "", "The layout is stage A's (`ROWS.md`, \"Layout of a row file\"), with these differences:", "",
         "- `job` also has `geometry` (\"quarter\"), `design` (\"N\" or \"D\") and `drift_J`. The cell runs from the source end x = 0 to the drain x = L. The output is read at x = L.",
         "- `Z` is **the output of the arm by the read of the plan's 1.5** at x = L. `Zright` is the same. `Zleft` is what the same formula gives at the source end; it is not an output. `Y` is Part VI's y at x = L, `Z1` round 1's read.",
         "- `second_harmonic_even_at_42_864` holds the size of the 2-THz part of y at x = L.", "- A row's `fast` is {\"T\": clock} in form P; its levels are `lv0` and `lv1` on S1 (the source-side S gate); `J` is the drift, `R` 0, `end` \"density\".",
         "- Tags: `<set>_c<clock>_<A or B>_<mark>`: `nf` without noise; `t1_k` tuning pair k; `n1_k` test pair k; `ft1_k`, `fn1_k` tuning and test pairs on twice the cells.",
         "- Seeds: 3,200,000,000 + 10,000,000 set (P6N-M 0, P6N-G 1, P6D-M 2, P6D-G 3) + 1,000,000 kind (tuning 0, test 1, twice the cells 2 and 3) + 500 arm (B) + pair. The rows of `half_<set>.json` have the seeds of the set's tuning and test rows: the same noise, half the time step. `finehalf_P6N-G.json` has the seeds of `fine_P6N-G.json`: the same noise on twice the cells, half the time step.",
         "- Frozen for the test rows of a set: axes, thresholds and read end from `tune_<set>.json`. For `half_`, `fine_` and `finehalf_` files: from the tuning rows in the same file.", "", "| file | set | rows | cells | steps per half period | noise scales | seeds | rows lost |", "|---|---|---|---|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(R1.ROWS, "*.json"))):
        if os.path.basename(f).startswith("bridge"):
            continue
        d = R.load(f); r = d["job"]["rows"]; s = [x["seed"] for x in r if x["noise_scale"]]; o.append("| `b_rows\\%s` | %s | %d | %d | %d | %s | %s to %s | %d |" % (os.path.basename(f), d["job"]["set"], len(r), d["job"]["cells"], d["job"]["steps_per_half_period"], ", ".join("%g" % n for n in sorted({x["noise_scale"] for x in r})), format(min(s), ","), format(max(s), ","), sum(d["lost"])))
    o += ["", "`b_rows\\bridge_B1.json`: numbers of noise-free pairs with one change of the model at a time (no phasors). `b_held.json`: held states; `Z` is a list of [re, im] at the read ends 38.864, 42.864, 46.864, 50.864, 54.864 of the third slot. `b_finehalf.json`: counts of `finehalf_P6N-G.json`. `b_lost3.json`: the last steps of five rows with the speed at the source end beside the critical speed of law G.", "",
          "## B2: `b_B2.json`", "", "`rows` is a list. Each row: `law`, `friction_ps`, `R_ohm_um`, `source_end` (\"density\": the contact law of this study; \"both\": the control form), `p`.", "",
          "- `Z_sine_start` = [list of re, list of im], 40 numbers each: phasor at 1 THz of a small wave on the pumped state, over the carrier periods 0 to 39 (each 1/0.247350 time units = %.4f ps long), y = Im(Z exp(i w0 t)) with y = h - h_ref at x = L, per unit of the start wave sin(pi x / 2 L). `Z_wave_start`: the same for a start with the wave of the matrix. The factors taken out on the way are already multiplied in." % (TC * PS),
          "- **The rate per ps is the slope of ln|Z| against the time over the periods 20 to 39** (`rate_from_phasors_periods_20_to_39` in `stageB_first.json`). Where the wave is not in step with the pump (`in_step_with_the_pump` false), |Z| swings; then two powers per period (z and its conjugate) are fitted to the periods 0 to 19 of `Z_wave_start` (`rate_from_phasors_two_powers`).",
          "- `rates`: the eight least damped small disturbances from the matrix of one pump period, each [rate per ps, frequency in THz between 0 and 1 (known up to its sign and whole multiples of 2 THz)]. `rate_matrix`, `frequency_THz`: the least damped one that is nearer to 1 THz than to 0 or 2 THz.",
          "- `umax`, `density_min`: of the pumped state without a wave, over one carrier period, every node and time step.",
          "- `run_from_rest`: pump switched on over 6 units, start wave 0.002: `Z` per carrier period (79), `umax_per_period`, `umax`, `density_min`, `lost`, `lost_at`.", "",
          "`b_onset.json`: refinement of the onsets (rates from the matrix). `b_known.json`: the known case in Part V's way of measuring; `Z` per pump, 79 carrier periods; rate = slope of ln|Z| over the periods named in `periods`. `b_grid2.json`: other grids. `b_beyond.json`: pumps above 0.36. `b_size.json`: start waves of different size, `Z` for 150 carrier periods.", "",
          "## B3: `b_B3_<cell>.json`", "", "Cells `run_B`, `cell_W`, `law_G_closed` (the cell of `..\\gain\\cells_law_G.json`). `laws` is a list of two (law M, law G). In each:", "",
          "- `rates`: one entry per scale of the pump, laid out as the rows of B2. The phasors are those of the odd part of y, (right end less left end)/2; start wave sin(pi x / 2 L).",
          "- `one_slot`: one entry per scale. `Y` = three rows (no input; input of phase 0; input of phase 90 degrees), each [list of re, list of im] with 14 numbers: phasor of the odd part of y over the carrier period that ends at `read_ends_after_the_start_of_the_slot`; number `read_index` = 9 ends at 38.864. `Y_right`, `Y_left`: the two ends. Response = (Y of the row with input less Y of the row without) / `input_a` at the index 9; gains = singular values of the 2 x 2 matrix [[re d0, re d90], [im d0, im d90]].", "",
          "`b_B3_law_G_loaded_with_load.json`: the file's second cell with its load at both ends (`laws_with_load`, law G first). `one_slot_with_load`: input 0.002; `one_slot_with_load_input_0_01`: the plan's input; `one_slot_closed_ends`: the same cell with closed ends, output y. In the first two `Y` is the phasor of the odd part of the wires' potential times `factor` = (1 - t_S)/K_S(1), so that the gain is that of a shift on an S gate. The rest as above. `b_load_rates.json`: its growth rates.",
          "`b_small.json`: one-slot responses with the inputs 0.002 and 0.01. `b_sens.json`: run B's cell with one value changed at a time. `b_charge.json`: charge of the pumped states. `b_load_test.json`, `b_linload.json`: tests of the load. `b_odd.json`: two odd values of B2. `b_visc.json`: the changes of round 1's checker. `b_free.json`: free waves of the closed cells from the linear equations.", "", "## The second program (written for a check of B2 and B3 only)", "", "`b_indep2.json` (Part V's cell) and `b_indep.json` (the closed cells): growth rates and one-slot gains from a second program of another kind, by several grids and strengths of its filter. `Z` = [list of re, list of im] per carrier period, 40 periods; rate = slope of ln|Z| over the periods 20 to 39. `b_weak.json`, `b_weak_cpu.json`: rates of run B's cell at weaker pumps by both programs, and the largest step of the density from node to node of the pumped states. `b_profile_card.npz`, `b_profile_cpu_*.npz`: pumped states at eight phases.", "",
          "`b_B1.json`, `stageB_first.json`: the driver's counts. The recount should open them last."]
    open(os.path.join(HERE, "ROWS_B.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")


if __name__ == "__main__":
    sets, held = b1(); two, odd = b2(); three = b3(); f = os.path.join(HERE, "stageB_first.json"); K = load("b_known.json")
    d = dict(code="first", stage="B", time=time.strftime("%Y-%m-%d %H:%M:%S"), B1=sets + [dict(held_150_ohm_um=held)], B2=two["density"], B3=three, B2_with_both_conditions_at_all_times=two["both"], B2_second_program=second("b_indep2.json"), B3_second_program=second("b_indep.json"),
             B2_known_case=[{k: r[k] for k in ("form", "cells", "npp", "onset", "part_V_package")} for r in K["rows"]], notes=["B2 holds the source end of this study (contact law; density kept at R = 0). The known onset 0.1463 belongs to the form with both conditions at all times and to the pressure form: B2_with_both_conditions_at_all_times and B2_known_case.",
             "rate_per_ps in B2: the least damped small disturbance (matrix of one pump period); at R = 150 it is a relaxation without oscillation. umax: the pumped state without a wave; umax_run_from_rest: with the wave that has grown from 0.002 in 79 carrier periods. lost: the run from rest."])
    json.dump(d, open(f, "w", encoding="utf-8"), indent=1, allow_nan=False); rows_md(sets); print("\nstageB_first.json: %d bytes, SHA-256 %s, %s" % (os.path.getsize(f), hashlib.sha256(open(f, "rb").read()).hexdigest(), time.strftime("%H:%M:%S")))
    print("\nB2, rows whose least damped disturbance is not a wave near 1 THz:"); [print("  ", *x) for x in odd]
    for form in ("density", "both"):
        print("\nB2, %s\n| law | friction | R | " % form + " | ".join("p %.2f" % x["p"] for x in two[form][0]["rows"]) + " | onset (speed) |")
        for e in two[form]:
            print("| %s | %.2f | %g | " % (e["law"], e["friction_ps"], e["R_ohm_um"]) + " | ".join("%+.3f (%.3f%s)" % (x["rate_per_ps"], x["umax"], ", grown: lost" if x["lost"] else ", grown: %.3f" % x["umax_run_from_rest"] if x["above_0_429"] else "") for x in e["rows"]) + " | %s |" % ("%.4f (%.4f)" % (e["onset_p"], e["umax_at_onset"]) if e["onset_p"] else "none"))
            bad = [(x["p"], x["rate_per_ps"], x["rate_from_phasors_periods_20_to_39"], x.get("rate_from_phasors_two_powers")) for x in e["rows"] if x["rate_from_phasors_periods_20_to_39"] is None or abs(x["rate_from_phasors_periods_20_to_39"] - x["rate_per_ps"]) > 0.002]
            if bad:
                print("      matrix and phasors differ by more than 0.002:", "; ".join("p %.2f: %.4f, slope %s, two powers %s" % (a, b, "-" if c is None else "%.4f" % c, "-" if g is None else "%.4f" % g) for a, b, c, g in bad))
    q = lambda x, n=4: None if x is None else round(x, n)
    print("\nB3"); [print(e["cell"], e["law"], "rates", [(r["scale"], q(r["rate_per_ps"]), q(r["rate_from_phasors_periods_20_to_39"]), q(r.get("rate_from_phasors_two_powers")), q(r["umax"])) for r in e["rates"]], "gains", [(s["scale"], s["input_a"], q(s["gain_largest"], 3), q(s["gain_smallest"], 3), q(s["umax"])) for s in e["one_slot"]]) for e in three]