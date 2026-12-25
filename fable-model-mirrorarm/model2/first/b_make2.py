# -*- coding: utf-8 -*-
"""Stage B: writes stageB_first.json (result_schema2.md, part 3) and ROWS_B.md with everything that exists at the end.  Written 24 December 2026 by the third subagent; the parts B1, B2, B3 are read and counted by b_make.py (not changed).
No graphics processor.  usage: b_make2.py            prints the added tables of REPORT_B.md (the tables of b_make.py: b_make.log)"""
import hashlib
import json
import os
import time

import b_make as K
from b_make import HERE, load

r4 = lambda x, n=4: None if x is None else round(float(x), n)
ORDER = {"density": 0, "both": 1}


def consv():
    """law M with the pressure force written so that it keeps the momentum (h between two nodes = their mean): b_consv.json, b_consv_b1.json"""
    c, b = load("b_consv.json"), load("b_consv_b1.json"); note = "law M; the density in front of the potential's gradient is the mean of the two nodes of the difference, in place of the density of the node itself; everything else as in the main tables"
    two = [dict(law="M", friction_ps=r["friction_ps"], R_ohm_um=r["R_ohm_um"], source_end=r["source_end"], cells=r["cells"], npp=r["npp"], rows=[dict(p=p, rate_per_ps=a, umax=u, lost=a is None) for p, a, u in zip(r["p"], r["rate_per_ps"], r["umax"])], onset_p=(r["onset_p"] or [None])[0], umax_at_onset=(r["umax_at_onset"] or [None])[0]) for r in c["B2"]]
    three = [dict(cell=r["cell"], law="M", cells=r["cells"], npp=r["npp"], rates=r["rates"], one_slot=r["one_slot"]) for r in c["B3"]]
    one = [dict(name=s["set"], law="M", noise_free=s["noise_free"], clock=s["clock"], test=s["test"]) for s in b["sets"]]
    return dict(what=note, card_against_processor=c["test_card_against_processor"], B1=one, B2=two, B3=three)


def second2():
    out = K.second("b_indep2.json")
    for f in ("b_indep2g_G.json", "b_indep2g_M.json"):
        for r in (load(f) or {"rows": []})["rows"]:
            out.append({k: r[k] for k in r if k != "Z"})
    return out


def fourier():
    return [{k: r[k] for k in r if k != "Z"} for f in ("b_spec.json",) for r in load(f)["rows"]]


def weak():
    a, b = load("b_weak.json"), load("b_weak_cpu.json"); return dict(this_lane=a["closed"], second_program=[{k: r[k] for k in r if k != "Z"} for r in b["rows"]])


def again():
    out = {}
    for f in ("b_again_count.json", "b_again_cpu_M.json", "b_again_cpu_G.json", "b_again_card.json"):
        d = load(f)
        if d:
            out[f[8:-5]] = dict(what=d["what"], time=d["time"], rows=[{k: r[k] for k in r if k != "Z"} for r in d["rows"]])
    return out


def wire():
    out = {}
    for k in ("slots", "rates"):
        d = load("b_wire_%s.json" % k)
        if d:
            out[k] = [{a: r[a] for a in r if a != "Z"} for r in d["runs"]]
    d = load("b_wire2.json")
    if d:
        out["other_treatments_of_the_wall"] = d["runs"]
    return out


MORE = """
## Files that came last

- `b_consv.json`, `b_consv_b1.json`: law M with the pressure force written so that it keeps the momentum (REPORT_B.md, section 9). `b_consv.json`: `B3` = per cell and grid the rates and the one-slot gains, `B2` = per row of the table the lists `p`, `rate_per_ps`, `umax` and the onset; the rates are from the matrix of one pump period, no phasors are stored. `b_consv_b1.json`: noise-free pairs and the counts of P6N-M and P6D-M; its row files are in `b_rows_consv\\` in the layout of `b_rows\\`, with the same seeds. They are not part of the sets of the plan: **the recount leaves `b_rows_consv\\` out**.
- `b_cons.json`: run B's cell under law M with both forms of the force, with phasors `Z` per carrier period.
- `b_spec.json`: run B's cell under law M with a third scheme (Fourier series in x), with `Z`.
- `b_end5.json`: law G, Part V's cell: largest outflow at the source end over the critical outflow, for pumps up to the end of the pumped states.
- `b_indep2g_G.json`, `b_indep2g_M.json`: the second program for the rows of B2 that `b_indep2.json` does not have. `rate_per_ps` is the slope over the periods 20 to 39, `rate_two_powers` a fit of two powers per period to the periods 4 to 39 for waves that are not in step with the pump.
- `b_onset_second.json`: the onsets of the second program from `b_indep2.json`, `b_indep2g_G.json` and `b_indep2g_M.json`. `b_where.json`: where in the sheet its largest step of the density lies.
- `b_wire_slots.json`, `b_wire_rates.json`: the loaded cell under law G with the second program, by the letter of lane D's file. `b_wire2.json`: the same with other treatments of the wall; `variant` says which.
- `b_check_held.json`: the held states of `b_held.json` at three read ends, and against Part VI's Table B12.
- `b_again_*.json`: tests repeated by the third subagent: `count` = B1 counted again from the row files, `cpu_M`, `cpu_G` = rows of B1 run again on the processor, `card` = known onset and rates at full voltages run again.
- `b_old_stageB_first_0707.json`, `b_old_ROWS_B_0707.md`, `b_old_REPORT_B_0708.md`: these files as the second subagent left them.
"""


if __name__ == "__main__":
    sets, held = K.b1(); two, odd = K.b2(); three = K.b3(); f = os.path.join(HERE, "stageB_first.json"); kn = load("b_known.json"); cv = consv(); hd = load("b_check_held.json")
    d = dict(code="first", stage="B", time=time.strftime("%Y-%m-%d %H:%M:%S"), B1=sets + [dict(held_150_ohm_um=held)], B2=two["density"], B3=three,
             B1_held_states=hd["states"], B1_against_Part_VI_Table_B12=hd["against_table_B12"], B2_with_both_conditions_at_all_times=two["both"], B2_known_case=[{k: r[k] for k in ("form", "cells", "npp", "onset", "part_V_package")} for r in kn["rows"]],
             B2_second_program=second2(), B2_second_program_onsets=load("b_onset_second.json"), B2_second_program_place_of_the_largest_step=(load("b_where.json") or {}).get("rows"), B2_ends_of_the_pumped_states_law_G=load("b_end5.json")["rows"], B3_second_program=K.second("b_indep.json"), B3_loaded_cell_second_program=wire(), B3_third_scheme=fourier(), B3_weaker_pumps=weak(), law_M_with_a_force_that_keeps_the_momentum=cv, tests_repeated=again(),
             notes=["B2 holds the source end of this study (contact law; density kept at R = 0). The known onset 0.1463 belongs to the form with both conditions at all times and to the pressure form: B2_with_both_conditions_at_all_times and B2_known_case.",
                    "rate_per_ps in B2: the least damped small disturbance (matrix of one pump period); at R = 150 it is a relaxation without oscillation. umax: the pumped state without a wave; umax_run_from_rest: with the wave that has grown from 0.002 in 79 carrier periods. lost: the run from rest.",
                    "Under law M Part VI's first code writes the pressure force as h of the node times the gradient of the potential. In the steep fronts of the closed pumped cells this does not keep the momentum and lowers the rates by 0.015 to 0.03 per ps. The main keys B1, B2, B3 hold the code as it is; law_M_with_a_force_that_keeps_the_momentum holds the same runs with the other form."])
    json.dump(d, open(f, "w", encoding="utf-8"), indent=1, allow_nan=False); K.rows_md(sets); p = os.path.join(HERE, "ROWS_B.md"); s = open(p, encoding="utf-8").read(); a = "`b_B1.json`, `stageB_first.json`: the driver's counts."; assert s.count(a) == 1 and s.count("Written by `b_make.py`") == 1
    s = s.replace("Written by `b_make.py`", "Written by `b_make2.py`").replace(a, MORE.strip("\n") + "\n\n" + a); open(p, "w", encoding="utf-8").write(s)
    print("\nstageB_first.json: %d bytes, SHA-256 %s, %s" % (os.path.getsize(f), hashlib.sha256(open(f, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))); json.load(open(f, encoding="utf-8"))
    print("\nSpeeds of every row of B2 (largest speed of the pumped state)")
    for form in ("density", "both"):
        print("\n%s\n| law, ps, R | " % form + " | ".join("%.2f" % x["p"] for x in two[form][0]["rows"][1:]) + " |")
        for e in two[form]:
            print("| %s %.2f, %g | " % (e["law"], e["friction_ps"], e["R_ohm_um"]) + " | ".join("%.3f%s" % (x["umax"], " (lost)" if x["lost"] else " (%.3f)" % x["umax_run_from_rest"] if x["umax_run_from_rest"] > 0.429 else "") for x in e["rows"][1:]) + " |")
    print("\nB2, law M, force that keeps the momentum\n| friction, end, R, cells | onset (speed) |")
    for e in cv["B2"]:
        print("| %.2f, %s, %g, %d | %s |" % (e["friction_ps"], e["source_end"], e["R_ohm_um"], e["cells"], "%.4f (%.3f)" % (e["onset_p"], e["umax_at_onset"]) if e["onset_p"] else "none; best %.2f" % max(x["rate_per_ps"] for x in e["rows"] if x["rate_per_ps"] is not None)))
    print("\nB3, law M, force that keeps the momentum")
    for e in cv["B3"]:
        print(e["cell"], e["cells"], "rates", [(x["scale"], r4(x["rate_per_ps"]), r4(x["umax"], 3)) for x in e["rates"]], "gains", [(x["scale"], r4(x["gain_largest"], 2), r4(x["gain_smallest"], 2)) for x in e["one_slot"]])
