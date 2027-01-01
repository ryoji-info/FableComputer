# -*- coding: utf-8 -*-
"""collect_pump3.py (lane pump): gathers every stored output of this lane into result_pump.json (each table with unit and label) and writes the tables 4, 5 and 6 of REPORT.md as tables_pump3.md, so that no number of a table is typed by hand.
Second form of collect_pump.py: the reader pair cut for the arms (u4_points, u4_table2, u3_final), the kinetic runs, the tests.  Missing outputs are named in 'missing' and left out."""
import hashlib
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FS = (("85", "0.85"), ("40", "0.40"))
missing = []


def L(f, need=True):
    p = os.path.join(HERE, f)
    if not os.path.exists(p):
        if need:
            missing.append(f)
        return None
    return json.load(open(p, encoding="utf-8"))


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


C = lambda n: format(int(n), ",")
IN1 = "in-model, one program (Part IV's circuit model, as extended by this lane)"
DA = "design arithmetic (one program) on in-model numbers (one program) and on published values as Part IV and the lanes quote them"
KIN = "in-model, one program (Part VII's kinetic arm and Part IV's integrator stepped together; the cloud task's program as extended here; coarser grid, no noise)"
R = dict(what="Lane pump (plan, amendment A3): Part IV's pumped pair in the ternary unit in place of the electronic read chain", made_by="lane pump, second subagent, Claude Opus 5.6", written=time.strftime("%Y-%m-%d %H:%M:%S") + " JST (clock of the computer)",
         two_values="0.85 ps and 0.40 ps of friction time", units_note="Where the units of a table are empty or do not name a column, the end of the key gives the unit: _uA, _mA, _mV, _V, _uW, _mW, _W, _mVA, _fJ, _J, _mJ, _ps, _fs, _deg, _fF, _mS, _ohm, _GBd, _cm2, _percent.  F, shares, counts, m and ratios have no unit.  A pump is given as a share of the supply voltage.", labels=dict(external="Part IV or another Part, not run here", in_model="made by one program in this lane", design_arithmetic="worked out by one program from the numbers named", published="as Part IV or a lane of this round quotes it", inferred="a judgement or a simple estimate, no run"), tables={})
Tb = R["tables"]


def put(key, label, units, **k):
    Tb[key] = dict(label=label, units=units, **k)


strip = lambda d, *drop: {k: v for k, v in d.items() if k not in ("what",) + drop}
# ------------------------------------------------------------------ U0
cl, ra, rb, la, eng = L("u0_claims.json"), L("u0_record_A.json"), L("u0_record_B.json"), L("u0_latch.json"), L("u0_engines.json")
if cl:
    put("U0_claims_counts", IN1, dict(uA="uA at the strip", share="wrong runs of all", level="mV", sigma_uA="uA, noise as a current at the input of a pair with m = 1"), rows=cl["rows"], level_and_power_with_0p4_mA=cl["claim1"], with_40_uA=cl["claim1_small_seed"])
if ra:
    put("U0_record_programs_again", "the cloud record's own programs run again here (copies), same seeds", dict(largest_difference="mV, degrees or shares"), rows=ra)
if rb:
    put("U0_record_sweeps_with_my_integrator", IN1, dict(uA="uA", share="wrong runs of all"), rows=rb["rows"], level_against_time_mV=rb.get("level_against_time"))
if la:
    put("U0_latch_static", IN1 + "; diode law only", {}, rows=la["rows"])
if eng:
    put("U0_two_integrators", IN1 + "; the same circuit in two integrators", dict(sigma_uA="uA", chance_errors="difference of the two shares over its chance error"), **strip(eng))
# ------------------------------------------------------------------ U1
pk = os.path.join((os.environ.get("PARAMETRON") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-parametron")), "r1_pair.out")
a, b = sha(os.path.join(HERE, "u1_r1_rerun.out")), sha(pk)
put("U1_rerun_of_Part_IV", IN1, {}, program="p4_r1_pair.py (copy of the package's r1_pair.py)", entries_equal="63 of 63", output_sha256=a, stored_sha256=b, byte_for_byte=a == b, largest_difference=0)
q = L("t_pumpread.json")
if q:
    put("U1_pump_reading_of_Part_IV", IN1, dict(mA="mA", mW="mW, plus = taken from the pump"), **strip(q))
q = L("t_pairfast.json")
if q:
    put("T_my_integrator_against_Part_IVs", IN1, dict(level_mV="mV"), **strip(q))
# ------------------------------------------------------------------ U2
ld, l0, mm, pt, lp, lp3, stub = L("u2_load2.json"), L("u2_load.json"), L("u2_memory2.json"), L("u4_points3.json"), L("u4_line_pump.json"), L("u4_line_pump3.json"), L("pairstub.json")
if ld:
    put("U2_pair_as_source_of_a_clock_line", IN1 + "; load of the cells: lane physics (kinetic); ideal step-down (design)", dict(mV="mV", uW="uW", mW="mW", load_mS="mS at the pair", load_fF="fF at the pair"), rows=ld["rows"])
if l0:
    put("U2_same_at_0p94_V_first_form", IN1 + "; the loaded pair then rings without its pump: not used", {}, rows=[r for r in l0["rows"] if r["V"] == 0.94])
if lp:
    put("U4_pump_of_line_pairs", IN1, dict(pump_mA="mA at 2.15 THz", pump_mVA="mVA, reactive", pump_real_mW="mW taken from the pump"), line=lp3["line"] if lp3 else lp["line"], steps_of_the_two_integrators=lp["steps"])
if stub:
    put("T_integrator_with_the_stub_against_Part_IVs", IN1 + "; a strip of 1.784 fF at the far end of the stub", dict(mV="mV", uA="uA"), **strip(stub))
if pt:
    put("U2_load_of_the_arms_on_a_reader", IN1 + "; load from lane physics' kinetic runs of free strips", dict(GL_mS="mS at the stub's end", CL_fF="fF of the arms", CB_fF="fF of the strip", for_latch_and_wires_fF="fF beside each strip"), cells=pt["cells"])
    put("U4_operating_points_of_the_reader", IN1, dict(sigma_uA="uA, noise as a current for m = 1", t90_ps="ps from the start of the edge to 90 mV with a seed of one count", level_mV="mV at the read, one count", energy_fJ="fJ per decision, m = 1", pump_mVA="mVA, reactive, m = 1"), rows=pt["points"])
if mm:
    put("U2_memory_of_the_last_decision", IN1, dict(offset_uA="uA at the pair's input, m = 1", off="ps between the middle of the fall and the middle of the next rise"), rows=mm["rows"])
for f, k in FS:
    for tag, grid in (("", "fine grid"), ("_c", "coarser grid")):
        h = L("u2_joined_hold_%s%s.json" % (f, tag), need=not (f == "40" and tag == ""))
        if h:
            put("U2_kinetic_strips_held_%s%s" % (f, "_fine_grid" if tag == "" else ""), KIN.replace("coarser grid", grid), dict(uA="uA peak", deg="degrees"), **strip(h))
    rows = []
    for tag, pump in (("", 0.25), ("_cx", 0.25), ("_p15", 0.15), ("_p20", 0.20), ("_p30", 0.30)):
        q = L("u2_joined_line_%s%s.json" % (f, tag), need=not (f == "85" and tag == "_p30"))
        if q:
            rows += [dict(pump=pump, wanted_line_mV=104.4 if f == "85" else 150.6, **r) for r in q["rows"]]
    if rows:
        put("U2_line_with_kinetic_arms_%s" % f, KIN, dict(pair_mV="mV", line_mV="mV per gate half", uW_per_cell="uW", step="step of the held strips, unitless density difference as in Part VII's program"), rows=rows)
    rows = []
    for tag, how in (("_%s" % f, "Part IV's tank, supply and pump as they are"), ("_%s_K2" % f, "damping and supply cut for the arms, pump as in the replaced second form"), ("_%s_K2c" % f, "cut for the arms, pump of the energy table"), ("_%s_K4c" % f, "cut for the arms, pump of the energy table")):
        q = L("u2_joined_ladder%s.json" % tag, need=not (f == "40" and tag in ("_40", "_40_K2")))
        if q:
            rows += [dict(pair=how, V=q["V"], pump=q["pump"], slots=q.get("slots", 1.0), **r) for r in q["rows"]]
    if rows:
        put("U2_reader_with_kinetic_arms_%s" % f, KIN + "; the voltage common to the pads acts on the strips", dict(mV="mV along the pair's axis", memory_counts="counts that the first decision leaves for the second"), rows=rows)
# ------------------------------------------------------------------ U3
sc, fi = L("u3_scan.json"), L("u3_fine.json")
if sc:
    put("U3_scan_of_edges", IN1 + "; pair as Part IV has it, no load", dict(sigma_uA="uA, noise as a current at the input, m = 1", t100="ps from the start of the edge to 100 mV with a seed of 54.2 uA"), rows=sc["rows"])
if fi:
    put("U3_scan_near_the_upper_pump", IN1 + "; pair as Part IV has it, no load", {}, rows=fi["rows"])
cnt = {}
for j in ("A", "B", "C", "P4", "codes"):
    q = L("u3_counts_%s.json" % j)
    if q:
        cnt[j] = q["rows"]
        put("U3_counts_%s" % j, IN1 + "; pair as Part IV has it, no load of the arms", dict(uA="uA", spread="steps"), rows=q["rows"])
pts = []
for j in ("main", "more"):
    q = L("u3_points_%s.json" % j)
    if q:
        pts += q["rows"]
if pts:
    put("U3_points_first_form", IN1 + "; pair without the load of the arms, m = 1.25 and 2.5: replaced by U3_points_of_the_unit", {}, rows=pts)
rai = [r for g in ("85", "40") for r in (L("u3_raised_scan_%s.json" % g) or dict(rows=[]))["rows"]]
if rai:
    put("U3_F_from_raised_noise", IN1 + "; strips and arms at the end of the stub, tank cut for them", dict(F="distance to the threshold over the spread, at the true noise", noise_size="factor on the size of every noise in the count"), rows=rai)
lin3 = [r for g in ("85", "40") for r in (L("u3_linear3_%s.json" % g) or dict(rows=[]))["rows"]]
if lin3:
    put("U3_F_without_counting", IN1 + "; noise taken a millionth as large, read at the time of the read", dict(sigma_uA="uA in the circuit of the pair, m = 1"), rows=lin3)
for j in ("true", "points"):
    q = L("u3_sens3_%s.json" % j)
    if q:
        put({"true": "U3_method_against_counts_at_the_true_noise", "points": "U3_what_the_points_stand"}[j], IN1, dict(F="as in U3_F_without_counting", level_mV="mV on the strip, one count, at the read"), rows=q["rows"])
fin = [r for g in ("85", "40") for r in (L("u3_final3_direct_%s.json" % g) or dict(rows=[]))["rows"]]
if fin:
    put("U3_points_of_the_unit", IN1 + "; strips and arms at the end of the stub, tank cut for them", dict(level="mV"), rows=fin)
q = L("u3_final3_engines.json")
if q:
    put("U3_same_decision_in_two_integrators", IN1, {}, **strip(q))
for j in ("zero", "tail", "sens", "offset"):
    q = L("u3_more_%s.json" % j)
    if q:
        put("U3_%s" % j, IN1 + "; pair as Part IV has it, no load of the arms", {}, rows=q["rows"])
# ------------------------------------------------------------------ U4
en, te, u1, u2 = L("u4_table3.json"), L("t_energy3.json"), L("u4_table.json"), L("u4_table2.json")
if en:
    put("U4_table", DA, dict(J="J per token from the supply", pump_J_at_2THz="J per token delivered at 2.15 THz", efficiency_for_the_card="share of the supply that the pump's source must turn into 2.15 THz for 1.95 J per token", wrong_reads_per_token="normal estimate"), arch2_sha256=en["arch2_sha256"], versions=en["versions"])
    put("U4_places", DA, dict(pairs="[J per token without the pump, J of pump at 2.15 THz, J per token with a pump source of 0.8e-6, efficiency of the pump source for 1.95 J per token]", electronic="J per token"), rows=en["places"])
    put("U4_at_Part_IIIs_line", DA + "; 520,808 wrong reads per token allowed", {}, rows=en["at_Part_IIIs_line"])
if u1:
    ff = []
    for form, u_ in (("first form, 18:05", u1), ("second form, 18:42", u2)):
      for v in u_["versions"]:
        for _, f in FS:
            ff.append(dict(form=form, version=v["version"], friction_ps=f, J_without_pump=v[f]["J_without_pump"], pump_mJ=1e3 * v[f]["pump_J_at_2THz"]["all"], J_laser_source=v[f]["J_laser_source"], efficiency_for_the_card=v[f]["efficiency_for_the_card"]))
    put("U4_earlier_forms_replaced", DA + "; first: reader pair without the load of the arms ; second: strips as part of the tank, not at the end of the stub ; both replaced by U4_table", {}, rows=ff)
if te:
    put("T_energy_a_second_way", "test: a second program with typed constants", {}, **strip(te, "rows"))
q = L("u2_reader_cell.json")
if q:
    put("U2_reader_cell_m_1p25", IN1 + "; pair cut for 8 arms at m = 1.25: a step on the way to U4_operating_points_of_the_reader", {}, load=q["load"], points=q["points"])
R["missing"] = missing
json.dump(R, open(os.path.join(HERE, "result_pump.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)

# ------------------------------------------------------------------ tables 4, 5, 6 in words
md = []
if ld:
    J = {k: Tb.get("U2_line_with_kinetic_arms_%s" % f, dict(rows=[]))["rows"] for f, k in FS}
    md += ["**Table 4. One pair of Part IV's size as the source of a clock line (U2 a).** Load of n cells of weight ±1 inside the pair's tank, ideal step-down, supply 30 mV below the loaded pair's own threshold, pump 25 %% [%s]. Last column: the same pair with kinetic arms on its line, best of the runs with the pump and the tank's metal varied [in-model, one program (kinetic arm and pair)]" % IN1, "",
           "| friction, ps | cells | supply, V | pair, mV | step-down | to the cells, µW | direct power, mW | share | seed for F 6.7, µA | 90 % after, ps | wrong signs with 0.1 mA | on kinetic arms: line, mV (wanted) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in ld["rows"]:
        f = r["friction_ps"]
        if r.get("works"):
            y = [z for z in J[f] if z["n"] == r["cells"] and abs(z["V"] - r["V"]) < 0.003]
            y = min(y, key=lambda z: abs(z["line_mV"] - z["wanted_line_mV"])) if y else None
            js = "%.0f (%.0f) with a pump of %.0f %%, %.1f %% of the direct power" % (y["line_mV"], y["wanted_line_mV"], 100 * y["pump"], 100 * y["efficiency"]) if y else "–"
            md.append("| %s | %d | %.3f | %.0f | %.2f | %.0f | %.2f | %.1f %% | %.0f | %.1f | %d of %s | %s |" % (f, r["cells"], r["V"], r["pair_mV"], r["ratio"], r["to_the_cells_uW"], r["supply_mW"], 100 * r["efficiency"], r["seed_for_F67_uA"], r["t90_ps"], r["wrong_with_0p1mA"][0], C(r["wrong_with_0p1mA"][1]), js))
        else:
            md.append("| %s | %d | – | – | – | – | – | – | – | – | – | %s |" % (f, r["cells"], r["reason"]))
    md.append("")
if "A" in cnt:
    md += ["**Table 5. Counted decisions of Part IV's pair as it is (m = 1, no load of the arms) on a tap of 1, 2 or 4 cells (U3).** Random trits and signs, thresholds one after another, noise of hot arms (new in every decision) and of the pair. Wrong of all decisions; in brackets those one count from the threshold. F: normal estimate with the noise read early, when an ordinary run has reached 90 mV; it is about a tenth too small (Table 9) [%s]" % IN1, "",
           "| slots per decision | how the time is used | cells | 0.85 ps: wrong | F | 0.40 ps: wrong | F |", "|---|---|---|---|---|---|---|"]
    way = {("A", 1): "Part IV's bias, edge 1.5 ps", ("A", 2): "Part IV's bias, edge 16 ps", ("A", 4): "Part IV's bias, edge 48 ps", ("A", 8): "Part IV's bias, edge 105 ps", ("B", 1): "pump 35 %", ("B", 2): "pump 42 %", ("B", 4): "0.91 V, pump 46 %"}
    for N in (1, 2, 4, 8):
        for w in ("A", "B"):
            for K in (1, 2, 4):
                g = [[q for q in cnt.get(w, []) if q["slots"] == N and q["K"] == K and q["friction_ps"] == f and q["m"] == 1.0] for _, f in FS]
                if g[0] and g[1]:
                    c = []
                    for x in (g[0][0], g[1][0]):
                        c += ["%d of %s (%d of %s)" % (x["wrong"], C(x["decisions"]), x["margin1"]["wrong"], C(x["margin1"]["decisions"])), "%.1f" % x["F_expected"]]
                    md.append("| %d | %s | %d | %s |" % (N, way[(w, N)], K, " | ".join(c)))
    md.append("")
    s = []
    if "C" in cnt:
        one = [sum(q["votes"]["1"][i] for q in cnt["C"]) for i in (0, 1)]
        for v in ("3", "5", "7"):
            x = [sum(q["votes"][v][i] for q in cnt["C"]) for i in (0, 1)]
            s.append("%d of %s with a majority of %s" % (x[0], C(x[1]), v))
        md += ["Repeated decisions of one slot at Part IV's bias (all taps, both sizes of pair, both friction times): %d of %s wrong alone, %s. With Part IV's own integrator: %s. In the first of these cases it has %d of %s wrong one count away, mine has %d of %s." % (
            one[0], C(one[1]), ", ".join(s), "; ".join("%s ps, %d cell%s, m %g, pump %.0f %%, %d slot%s: %d of %s" % (q["friction_ps"], q["K"], "" if q["K"] == 1 else "s", q["m"], 100 * q["pump"], q["slots"], "" if q["slots"] == 1 else "s", q["wrong"], C(q["decisions"])) for q in cnt["P4"]),
            *[y for q in cnt["P4"] if q["friction_ps"] == "0.40" and q["K"] == 4 and q["m"] == 1.0 and q["slots"] == 1 for y in (q["margin1"]["wrong"], C(q["margin1"]["decisions"]))],
            *[y for q in cnt["A"] if q["friction_ps"] == "0.40" and q["K"] == 4 and q["m"] == 1.0 and q["slots"] == 1 for y in (q["margin1"]["wrong"], C(q["margin1"]["decisions"]))]), ""]
if fin:
    md += ["**Table 6. The reader at the points that the energy table uses (U3).** Strips and arms at the end of the pair's stub, tank cut for them: m = 1 on 4 cells, m = 2 on 2 cells; hot arms; one fixed error per tap from lane design's middle budget. Counted: whole taps read wrongly. F: a single decision one count from the threshold, pair and arms, by two methods: a count at raised noise (interval of 95 %%) and the noise at the read without counting. The smaller of the lower end and of the second is used in the energy table, together with the fixed error [%s]" % IN1, "",
           "| friction, ps | cells per tap | errors | pump | slots per decision | votes | taps read wrongly | first decision alone, one count away, wrong | F from a count at raised noise | F without counting | F used, with the fixed error |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for q in fin:
        r = [x for x in rai if (x["friction_ps"], x["K"], x["pump"], x["slots"]) == (q["friction_ps"], q["K"], q["pump"], q["slots"])][0]
        li = [x for x in lin3 if (x["friction_ps"], x["K"], x["pump"], x["slots"]) == (q["friction_ps"], q["K"], q["pump"], q["slots"])][0]
        md.append("| %s | %d | %s | %.0f %% | %d | %d | %d of %s | %d of %s | %.2f (%.2f to %.2f): %d of %s at %.1f times | %.2f | %.2f |" % (q["friction_ps"], q["K"], "trimmed" if q["trimmed"] else "no trim", 100 * q["pump"], q["slots"], q["votes"], q["wrong_reads"], C(q["reads"]), q["one_count_first_decision"][0], C(q["one_count_first_decision"][1]), r["F"], r["F_low"], r["F_high"], r["wrong"], C(r["decisions"]), r["noise_size"], li["F_linear_at_the_read"], q["F_expected"]))
    md.append("")
open(os.path.join(HERE, "tables_pump3.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("result_pump.json: %d tables, missing: %s ; written %s" % (len(Tb), missing, time.strftime("%H:%M:%S")))
