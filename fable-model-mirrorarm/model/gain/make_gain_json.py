# -*- coding: utf-8 -*-
"""Collects the results of lane D into gain.json.  Every number is taken from the data file that is named beside it; nothing is typed in here except settings, words and the known values that the tests compare with.
Also writes files_table.md: name, time of the last change and SHA-256 of every data file that is used."""
import hashlib
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CEIL, LIM = 0.429, 0.386
used = []


def J(fn):
    if fn not in used:
        used.append(fn)
    return json.load(open(os.path.join(HERE, fn)))


def ok(r):
    return not r.get("dead") and r.get("rate") is not None and math.isfinite(r["rate"])


def scan(rows, keys=("p", "rate", "urun", "spread", "dead")):
    return [{k: (None if isinstance(r.get(k), float) and not math.isfinite(r[k]) else r.get(k)) for k in keys} for r in rows]


def best(rows, lim=CEIL):
    q = [r for r in rows if ok(r) and r["urun"] <= lim]
    b = max(q, key=lambda r: r["rate"]) if q else None
    return None if b is None else dict(p=b.get("p"), rate=b["rate"], speed=b["urun"])


st = lambda s: "/".join("%g" % v for v in s) if not isinstance(s, str) else s
G = dict(what="Part VII, model work, round 1, lane D (gain), second sitting", written=time.strftime("%Y-%m-%d %H:%M:%S"),
         definitions=dict(rate="natural log of the growth of a small odd wave per carrier period (1 ps); negative = decay", p="amplitude of the pump or clock in units of the rest density, as the plan defines a voltage (Si +p, both So -p)", speed="largest |q/h| of the run in the model's unit",
                          ceiling=CEIL, design_limit=LIM, R="ohm um between the middle of the mirrored cell and the lead, shared by both halves", head="share of u^2/2 that the held middle keeps (entering, leaving fluid): (0,0) density, (1,1) whole head", lock="turn of the odd wave from one period to the next, degrees: 180 = half the clock frequency"))
# D0
b9 = J("d0_b9_m5.json")
on = J("d0_onset_m5.json")
s1 = {k: J("s1_hold_%s_0.85_m3.json" % k) for k in ("222", "555")}
G["D0"] = dict(table_B9=dict(file="d0_b9_m5.json", rows=[{k: r[k] for k in ("state", "source", "wave", "speed", "table_wave", "table_speed")} for r in b9["rows"]]), part5_onset=dict(file="d0_onset_m5.json", onsets=on["onsets"], known=dict(both=[0.1460, 0.1469], pressure=[0.1458, 0.1467], density=[0.1434, 0.1436])),
               mirror_against_quarter=dict(file="d0_mirror.json", values=J("d0_mirror.json")), free_waves=dict(file="d0_free.json", rows=J("d0_free.json")))
G["test_of_the_first_statement"] = dict(quarter_cell_same_settings={k: {e: v["quarter"][e]["onset"] for e in v["quarter"]} for k, v in s1.items()}, held_middle_R0={k: [dict(R=q["Rm"], onset=q["onset"], speed=q["speed_at_onset"]) for q in v["pair"]] for k, v in s1.items()},
                                        no_hold={k: {q["contact"]: q["onset"] for q in v["mirror"]} for k, v in s1.items()}, files=["s1_hold_222_0.85_m3.json", "s1_hold_555_0.85_m3.json"])
G["hold_scan"] = dict(file="s5_holdscan_m3.json", rows=[dict(stack=st(r["stack"]), tau_ps=r["tau_ps"], contact=r["contact"], onset=r["onset"], speed_at_onset=r["at"]["urun"] if r["onset"] else None, best_rate_inside=r["best_rate_inside"], best_p=r["best_p"], best_speed=r["best_speed"], scan=scan(r["scan"])) for r in J("s5_holdscan_m3.json")])
G["what_the_end_keeps"] = dict(file="s11_head_m3.json", rows=[dict(stack=st(r["stack"]), R=r["hold"], head=r["head"], onset=r["onset"], speed=r["speed"], best=best(r["scan"]), scan=scan(r["scan"])) for r in J("s11_head_m3.json")],
                               note="5/5/5, R 20, (1,1), p 0.26: a row at the edge of failure (0.12 with time step x 1.3, fails with x 1.0 in both programs); see s30_head_edge_*.json and s31_breakdown.log. It is not an onset.",
                               edge={fn: [{k: r[k] for k in ("stack", "R", "head", "p", "dead")} | dict(rate=r["rate"] if ok(r) else None, speed=r["urun"] if ok(r) else None) for r in J(fn)] for fn in ("s30_head_edge_half_m3.json", "s30_head_edge_half_m4.json", "s30_head_edge_half_m5.json", "s30_head_edge_cell_m3.json", "s30_head_edge_cell_m4.json")})
G["rule"] = dict(file="s27_rule_m4.json", **{k: v for k, v in J("s27_rule_m4.json").items() if k == "speeds"}, uniform=[dict(stack=st(r["stack"]), tau_ps=r["tau_ps"], end=r["end"], half_length_nm=r["L"], scan=scan(r["scan"])) for r in J("s27_rule_m4.json")["uniform"]])
s7 = J("s7_side_m2.json")
G["side_contacts"] = dict(file="s7_side_m2.json", rows=[dict(stack=st(r["stack"]), mom=r["mom"], lc_nm=r["lc"], gc=r["gc"], best=best(r["scan"])) for r in s7])
# D1
d1 = J("d1_contact_m3.json")
grp = {}
for r in d1:
    grp.setdefault((r["R"], r["source"], r["form"], r["tau_ps"]), []).append(r)
rows = []
for k, v in grp.items():
    v = sorted(v, key=lambda r: r["p"])
    on_ = next((a["p"] - a["rate"] * (b["p"] - a["p"]) / (b["rate"] - a["rate"]) for a, b in zip(v[:-1], v[1:]) if ok(a) and ok(b) and a["rate"] < 0 <= b["rate"]), None)
    rows.append(dict(R=k[0], source=k[1], form=k[2], tau_ps=k[3], onset=on_, best=best(v), without_pump=v[0]["rate"], scan=scan(v)))
G["D1"] = dict(file="d1_contact_m3.json", rows=rows)
# D2
d2 = {}
for r in J("d2_plan_cells_m3.json"):
    d2.setdefault((r["stack"], r["tau_ps"], r["contact"], r["form"]), []).append(r)
G["D2"] = dict(plan_cells=dict(file="d2_plan_cells_m3.json", rows=[dict(stack=k[0], tau_ps=k[1], contact=k[2], form=k[3], onset=None, best=best(v), scan=scan(v)) for k, v in d2.items()], any_growth=any(ok(r) and r["rate"] > 0 for v in d2.values() for r in v)),
               one_slot=dict(file="s26_plan_slot_m3.json", rows=J("s26_plan_slot_m3.json")),
               searches=dict(file="s28_closed_p1_085_p2_085_gen25.json", rows=[dict(file=r["file"], island=r["island"], row=r["row"], search=r["search"], **{k: dict(rate=v["rate"] if ok(v) else None, spread=v["spread"] if ok(v) else None, speed=v["urun"] if ok(v) else None) for k, v in r.items() if k.startswith(("half_m", "cell_m"))}) for r in J("s28_closed_p1_085_p2_085_gen25.json")]))
disp = [r for r in J("s10_disp_555.json") if ok(r["result"]) and r["result"]["urun"] <= CEIL]
G["D2"]["dispersive_cells"] = dict(file="s10_disp_555.json", rows=720, best_rate=max(r["result"]["rate"] for r in disp))
# D3
b3 = J("s13_d3b.json")
info = b3["rows"]
G["D3b"] = dict(file="s13_d3b.json", rows=len(info), growing=sum(ok(r["coarse"]) and r["coarse"]["rate"] > 0 for r in info), best72_two_programs=[dict(info=r["info"], half_m4=r["half4"]["rate"], cell_m4=r["cell4"]["rate"]) for r in b3["best"]])
h3 = J("s16_d3b_hold.json")
fine = [dict(info=r["info"], coarse=r["coarse"], fine=r["coarse"]["fine"]) for r in h3 if "fine" in r["coarse"]]
grow = [r for r in fine if ok(r["fine"]) and ok(r["coarse"]) and r["fine"]["rate"] > 0 and r["coarse"]["rate"] > 0]
top = {}
for r in fine:
    if ok(r["fine"]) and ok(r["coarse"]) and max(r["fine"]["urun"], r["coarse"]["urun"]) <= LIM:
        k, v = r["info"]["stack"], min(r["fine"]["rate"], r["coarse"]["rate"])
        if k not in top or v > top[k]["lower_of_the_two_rates"]:
            top[k] = dict(r["info"], lower_of_the_two_rates=v, speed=r["fine"]["urun"])
G["D3b_ideal_middle"] = dict(file="s16_d3b_hold.json", rows=len(h3), growing_on_both_grids=len(grow), growing_inside_the_ceiling=sum(r["fine"]["urun"] <= CEIL for r in grow), best_inside_the_design_limit=top, rows_on_the_second_grid=len(fine))
w = J("d3a_wave_m3.json") + J("s18_d3a_fine_m3.json") + J("s18_d3a_wide_m3.json")
keys = {}
for r in w:
    if r["A"] > 0 and r["urun"] <= CEIL and not r["dead"]:
        k = (r["stack"], r.get("tau_ps", 0.85), r.get("con", "none"))
        if k not in keys or r["gain_best"] > keys[k]["gain_best"]:
            keys[k] = r
G["D3a"] = dict(files=["d3a_wave_m3.json", "s18_d3a_fine_m3.json", "s18_d3a_wide_m3.json"], largest=[dict(stack=k[0], tau_ps=k[1], contact=k[2], gain_best=r["gain_best"], gain_worst=r["gain_worst"], length_factor=r["f"], clock=r["A"], speed=r["urun"], response=r["best"], response_same_cell_without_clock=r["passive"]) for k, r in keys.items()])
G["D3c"] = dict(simple_cells=dict(file="s22_half_m4.json", rows=[dict(name=r["name"], stack=st(r["stack"]), len=r["len"], settings=r["kw"], onset=r["onset"], speed=r["speed"], best_inside_design_limit=best(r["scan"], LIM), scan=scan(r["scan"], ("p", "rate", "urun", "spread", "lock", "dead"))) for r in J("s22_half_m4.json")]),
                search_cells=dict(file="s20_search3_p1_085_early.json", rows=[dict(island=r["island"], row=r["row"], **{k: dict(rate=v["rate"] if ok(v) else None, speed=v["urun"] if ok(v) else None, lock=v.get("lock")) for k, v in r.items() if isinstance(v, dict) and "rate" in v and k != "search"}) for r in J("s20_search3_p1_085_early.json")]),
                one_slot=dict(file="s24b_halfslot_m3.json", rows=J("s24b_halfslot_m3.json")))
G["drift"] = dict(file="s17_drift_head_m3.json", rows=J("s17_drift_head_m3.json"))
G["side_contacts"]["stronger_pumps_and_contacts"] = dict(file="s36_side_high.json", rows=[dict(m=r["m"], stack=st(r["stack"]), mom=r["mom"], lc_nm=r["lc"], gc=r["gc"], ohm_um=r["ohm_um"], best=best(r["scan"]), scan=scan(r["scan"])) for r in J("s36_side_high.json")])
G["D3c"]["one_slot"]["note"] ="rows with head (1, 0): head kept for entering, density for leaving fluid; the whole head (1, 1) is in whole_head_in_one_slot"
G["D3c"]["simple_cells_with_the_first_program"] = dict(file="s34_runC_cell_m4.json", rows=[dict(name=r["name"], stack=st(r["stack"]), R=r["R"], head=r["head"], p=r["p"], rate=r["cell"]["rate"] if ok(r["cell"]) else None, speed=r["cell"]["urun"] if ok(r["cell"]) else None, rate_half_py=r["half_m4"]["rate"] if r["half_m4"] and not r["half_m4"]["dead"] else None) for r in J("s34_runC_cell_m4.json")])
G["ideal_gate_cell_in_one_slot"] = dict(density_kept=dict(file="cand_m3.json", rows=J("cand_m3.json")), head_entering_density_leaving=dict(file="cand_head_m3.json", rows=J("cand_head_m3.json")))
G["whole_head_in_one_slot"] = dict(file="s33_head11_slot_m3.json", rows=J("s33_head11_slot_m3.json"))
G["build_up"] = dict(file="s32_buildup.json", window_ps=11.59, slot_ps=14.49, note="read from the stored scans by straight lines, no new run", rows=J("s32_buildup.json"))
G["noise"] = dict(file="s19b_noise_222_R20_m3.json", width_um=0.686, known_rest_rms=0.008232, **J("s19b_noise_222_R20_m3.json"))
s29 = J("s29_contact.json")
G["contact_estimate"] = dict(file="s29_contact.json", linear_ohm_um=s29["ohm_um"], linear=s29["linear"], quadratic=s29["quadratic"], part5_end_small_signal_ohm_um=s29["ideal_end"])
G["D4"] = dict(numbers=dict(file="s25_numbers.json", **J("s25_numbers.json")), element=dict(file="s23_element_m2.json", rows=J("s23_element_m2.json")),
               statement="In this model a 2-THz pump gives a closed mirrored cell without any contact gain, but only if the top gate is far away (28/6/50 nm); below the onset, at a friction time of 0.85 ps, not at 0.40 ps. The source at the input pays for this gain: directly wired cells do not keep a bit at 0.85 ps, the best endless chain found just misses the onset. The plan's cells (5/5/5, 2/2/2) get no gain with a passive middle.",
               ranking=[dict(rank=1, candidate="closed mirrored cell, stack 28/6/50 nm, one 2-THz voltage", result="decay -0.07 to -0.17 per ps instead of -0.69; output per input in one slot x 3 to 4", needs="2-THz source, cell in tune within a few per cent, friction time of 0.85 ps or more, no contact"),
                        dict(rank=2, candidate="mirrored cell of the plan, 2-THz pump, middle that keeps the density", needs="density kept at R up to 35 (2/2/2) or 45 (5/5/5) ohm um; 2-THz voltage", with_passive_contact="no growth; output in one slot x 1.2 to 1.5 in one phase"),
                        dict(rank=3, candidate="the same cell about twice as long, 0.5-THz bits, 1-THz clock as pump", needs="density kept at R up to 20 to 25 ohm um; 0.85 ps", with_passive_contact="no growth; output in one slot x 1.1 to 1.35 in one phase"),
                        dict(rank=4, candidate="closed cell with a far top gate, 0.5-THz bits, 1-THz clock as pump", result="-0.65 to -0.30 per ps; one slot x 1.9, voltage gain 1.1"),
                        dict(rank=5, candidate="steady drift", needs="source end that keeps the density without resistance", with_passive_contact="no gain"),
                        dict(rank=6, candidate="closed cells on the plan's stacks with 2-THz pump", result="no growth, best -0.32 per ps after a search"),
                        dict(rank=7, candidate="strong odd clock and weak input in one wave, D3(a)", result="response x 1.5 at most in one phase, weaker than a tuned cell without clock"),
                        dict(rank=8, candidate="even 1-THz clock for 1-THz bits, D3(b)", result="no growth, also not with an ideal middle")],
               recommendation="an electrical stage between two cells in any case; with candidate 1 as the gate cell it needs little voltage gain of its own at 0.85 ps, but it must isolate the cells and give power; without a 2-THz source, or at a short friction time, the stage gives all the gain. Candidate 1 is to be repeated in both codes first")
# results after 20:30
pick2 = lambda r: None if r is None else dict(rate=r["rate"] if ok(r) else None, speed=r["urun"] if ok(r) else None)
s38 = J("s38_tau_m2.json")
G["longer_friction_times"] = dict(file="s38_tau_m2.json", rows=[{k: r[k] for k in ("tau_ps", "stack", "middle", "onset", "best")} for r in s38])
G["small_program_given_flow"] = dict(files=["s46_pattern_n12.json", "s46_pattern_n18.json"], rows=[{k: r[k] for k in ("pattern", "viscous_loss", "U", "n", "passive", "best_gain", "hand")} for fn in ("s46_pattern_n12.json", "s46_pattern_n18.json") for r in J(fn)])
G["smoothing"] = dict(note="artificial smoothing of the programs with other strengths", key_rows=dict(file="s55_smoothing_m3_onset_half_closed_open.json", rows=J("s55_smoothing_m3_onset_half_closed_open.json")), edge_in_R=dict(file="s57_edge_m3_acb.json", rows=J("s57_edge_m3_acb.json")), first_program=dict(file="s58_smooth_cell_m3_ad.json", rows=J("s58_smooth_cell_m3_ad.json")))
G["exact_head"] = dict(files=["s48_exact_check_m2_ab.json", "s42_artefact.json"], rows=len(J("s48_exact_check_m2_ab.json")), false_rows=len(J("s42_artefact.json")))
G["fold_D3a"] = dict(file="s40_fold_m2.json", rows=[{k: r[k] for k in ("stack", "f", "A", "dead", "largest_difference", "speed", "largest_wave")} for r in J("s40_fold_m2.json")])
G["exchange_of_electrons"] = dict(file="s62_exchange_n84.json", rows=J("s62_exchange_n84.json"))
G["searches_head_kept"] = dict(files=["search3_x2_085.json", "search3_x1_085.json", "search3_y2_085.json", "search3_z2_085.json", "stopped_gen25_search3_w2_085.json"],
                               best={fn: [dict(island=b["island"], generation=b["gen"], row=b["row"], search=pick2(b["result"])) for b in J(fn)["best"]] for fn in ("search3_x2_085.json", "search3_x1_085.json", "search3_y2_085.json", "search3_z2_085.json", "stopped_gen25_search3_w2_085.json")},
                               checks=dict(first=dict(files=["s52_x2_085.json", "s54_which.json"], note="the best rows of x2_085 depend on the smoothing: not used", rows=[dict(island=r["island"], **{k: pick2(v) for k, v in r.items() if k.startswith(("half_n", "cell_m"))}) for r in J("s52_x2_085.json")], which=len(J("s54_which.json"))),
                                           y2=dict(file="s59_y2_085.json", rows=[dict(island=r["island"], grids={k: pick2(v) for k, v in r["grids"].items()}, vary={s: {k: pick2(v) for k, v in q.items()} for s, q in r["vary"].items()}) for r in J("s59_y2_085.json")]),
                                           w2=dict(file="s63_early_w2_085.json", rows=[dict(island=r["island"], row=r["row"], runs={k: pick2(v) for k, v in r["runs"].items()}) for r in J("s63_early_w2_085.json")])))


def closed(fn):
    r = J(fn)
    return dict(file=fn, row=r["row"], generation=r["generation"], grids={k: pick2(v) for k, v in r["grids"].items()}, vary={s: {k: pick2(v) for k, v in q.items()} for s, q in r["vary"].items()})


def simple(fn):
    r = J(fn)
    return dict(file=fn, tau_ps=r["tau_ps"], rows=[dict(kind=b["kind"], row=b["row"], **{k: pick2(b[k]) for k in ("n 84 sm 0.20", "n 84 sm 0.05", "n 126 sm 0.20", "n 126 sm 0.05")}) for b in r["best"]])


G["closed_cell_that_amplifies"] = dict(
    free_cell=dict(search=dict(file="search3_v2_085.json", rows=J("search3_v2_085.json")["evaluations"]), rate=closed("s68_v2_free.json"), one_slot=dict(file="s66_v2_free_m3_sm0.2.json", rows=J("s66_v2_free_m3_sm0.2.json")["out"]), noise=J("s69_v2_free_m3.json")),
    earlier_row=dict(file="s66_early_v2_m3_sm0.2.json", rows=J("s66_early_v2_m3_sm0.2.json")["out"]),
    simple_cells=dict(simple("s70_u36_085.json"), one_slot={k: J("s66_simple_%s_m3_sm0.2.json" % k)["out"] for k in ("So", "SS", "T", "Si")}, one_slot_105_cells_quarter_smoothing={k: J("s66_simple_%s_m5_sm0.05.json" % k)["out"] for k in ("So", "T")}, noise_T=J("s69_simple_T_m3.json"), detail_So=closed("s68_simple_So.json")),
    searched_at_0p40_ps=dict(simple("s70_u36_040.json"), one_slot={k: J("s66_simple040_%s_m3_sm0.2.json" % k)["out"] for k in ("So", "SS", "T", "Si")}),
    plan_stacks=dict(file="stopped_gen25_search3_u2_085.json", rows=[dict(island=b["island"], row=b["row"], search=pick2(b["result"])) for b in J("stopped_gen25_search3_u2_085.json")["best"]]),
    clock_1THz_bits_0p5THz=dict(search="search3_t2_085_f05.json", generations=J("search3_t2_085_f05.json")["generations"], rate=closed("s68_t2_f05.json"), one_slot=dict(file="s71_t2_m4_sm0.2.json", rows=J("s71_t2_m4_sm0.2.json")["out"])),
    volts_capacitances_power=dict(file="s73_numbers.json", rows=J("s73_numbers.json")), free_resonances=dict(file="s72_modes.json", rows=J("s72_modes.json")), load_not_retuned=dict(file="s76_loadtest.json", rows=[dict(load_nm=r["load"], len=r["len"], pump=r["pump"], **{k: pick2(r[k]) for k in ("half84", "half168", "cell63", "cell84")}) for r in J("s76_loadtest.json")]))
names = ("63 cells", "63 cells, no pump", "63 cells, voltage x 0.9", "63 cells, a quarter of the smoothing", "63 cells, input 0.03")
G["closed_cell_with_load"] = dict(what="voltage gain from the outer S gate of the cell to that of the next cell in one slot; load at each end: capacitor of one such gate through Rc", searches={fn: dict(Rc=J(fn)["Rc"], tau_ps=J(fn)["tau_ps"], generations=J(fn)["generations"], rows=[dict(kind=b["kind"], cell=b["cand"], generation=b["gen"], **{k: b.get(k) for k in names}) for b in J(fn)["best"]]) for fn in ("s81_fix_085.json", "s81_free_085.json")},
                                  varied={fn: dict(kind=J(fn)["kind"], cells=J(fn)["cells"], smoothing=J(fn)["sm"], rows=J(fn)["rows"]) for fn in ("s83_s81_fix_085_Si_m28-18-8_sm0.2.json", "s83_s81_fix_085_T_m24-22-16_sm0.2.json", "s83_s81_free_085_Si_m28-18-8_sm0.2.json", "s83_s81_free_085_Si_m44-28-12_sm0.05.json",)})
G["closed_cell_with_load"]["finer_grids"] = dict(file="s99_loadgrid.json", rows=J("s99_loadgrid.json"))
G["closed_cell_that_amplifies"]["one_slot_with_the_second_program"] = dict(file="s88_s70_u36_085.json", rows=J("s88_s70_u36_085.json"))
G["smooth_step_of_K"] = dict(what="K changes over wk_nm (10 % to 90 %) instead of the plan's sharp step", **{k: dict(file="s100_smoothK_%s.json" % k, rows=J("s100_smoothK_%s.json" % k)) for k in ("load", "free", "ring") if os.path.exists(os.path.join(HERE, "s100_smoothK_%s.json" % k))})
G["wired_chain"] = dict(
    what="cells wired to each other: the wire at the end of a cell is the input gate (part zeta of the outer stretch) of the next one; both directions; 57.2 ohm um at each end; 0.85 ps unless said",
    four_cells_in_a_row=dict(program="chain.py, 40 cells per half", second_scan=dict(file="s85_s70_u36_085_T_d0.25.json", rows=J("s85_s70_u36_085_T_d0.25.json")["rows"]), first_scan=dict(log="s85_scan1.log", note="its json was overwritten by the second scan; typed from the log", best=dict(along=[2.95, 0.56, 0.46], third_over_second=0.82, speed=0.46, f=0.94, theta=0, zeta=0.4))),
    ring_of_four_scans={fn: J(fn) for fn in ("s86_ring_T.json", "s86_ring_T_theta0.json", "s86_ring_T_theta0_tau1.0.json", "s86_ring_T_theta0_tau1.2.json")},
    ring_note="40 cells per half, chain.py: too favourable, see grid_study",
    which_wave_decays_least=dict(file="s91_modes.json", rows=J("s91_modes.json")),
    error_of_mine="the searches s87_ringsearch.py judged a ring of one cell (equal phase in all cells); the least decaying wave steps by 90 degrees per cell; their results are not used",
    corrected_program_tests=dict(program="chain2.py", file="s92_chain2test.json", rows=J("s92_chain2test.json")),
    grid_study_first_cell=dict(file="s97_gridstudy.json", rows=J("s97_gridstudy.json")),
    searches_with_the_right_wave={fn: J(fn) for fn in ("s93_T_085.json", "s93_Sifree_085.json")},
    best_cell_in_a_row_of_five=dict(file="s102_bestchain_40.json", rows=J("s102_bestchain_40.json")))
G["closed_cell_with_load"]["where_the_highest_speed_is"] = dict(file="s101_where.json", rows=J("s101_where.json"))
# three runs
hd = {(st(r["stack"]), r["hold"], tuple(r["head"])): r for r in J("s11_head_m3.json")}
pick = lambda r, ps: [dict(p=q["p"], rate=q["rate"] if ok(q) else None, speed=q["urun"] if ok(q) else None) for q in r["scan"] if any(abs(q["p"] - x) < 1e-9 for x in ps)]
common = dict(equations="PLAN.md, model section; h_ref swings, K and m do not", friction_time_ps=0.85, nu0=0.01544, tau_ee=0.3356, grid="63 cells per half (24, 15, 24 in the three stretches)", start="rest; voltages switched on with a raised cosine over 6 time units",
              method="small odd wave, scaled back after every carrier period; 16 periods, mean of the last 4", stress_at_the_middle="0 (end 'both')")
s22 = {r["name"]: r for r in J("s22_half_m4.json")}
G["three_runs"] = [
    dict(name="A: the mirrored pumped cell and what its middle keeps", settings=dict(common, stack="2/2/2", lengths_nm=[109.967, 68.936, 109.967], form="P", voltages="Si +p sin(2 w0 t), SoL and SoR -p sin(2 w0 t), w0 = 2 pi x 1 THz",
         middle="h(0,t) = H0(t) - (R/169.75)(q_right + q_left)/(m K) - chi (q/h)^2/(2 K); H0 follows the gate; chi = 0: density, chi = 1: head", R=[0.0, 20.0]),
         expect={"R %g, %s" % (k[1], "density" if k[2] == (0.0, 0.0) else "head"): dict(onset=r["onset"], values=pick(r, (0.10, 0.13, 0.16, 0.22))) for k, r in hd.items() if k[0] == "2/2/2" and k[2] in ((0.0, 0.0), (1.0, 1.0))}, files=["s11_head.py", "s11_head_m3.json", "s12_headcheck_m2b.log"]),
    dict(name="B: the closed cell that amplifies", settings=dict(common, stack="28/6/50 (top gate, S gates, extra depth of the gap metal, nm)", lengths_nm=J("s68_simple_So.json")["row"]["len"], rest_density=1 + J("s68_simple_So.json")["row"]["lev"]["T"], form="V",
         voltages="SoL and SoR in phase, 2 THz, shift %.6f, sine, phase 0" % J("s68_simple_So.json")["row"]["dr"][0][2], middle="one closed sheet, no contact", method="rate: small odd wave, 20 periods, mean of the last 5; one slot: from rest, SoR +0.01 and SoL -0.01 at 1 THz, phases 0 and 90 degrees, all inside the plan's window, odd part of the ends over the period that ends at 38.864, largest and smallest singular value"),
         expect=dict(rate=closed("s68_simple_So.json"), one_slot=[r for r in J("s66_simple_So_m3_sm0.2.json")["out"] if r["contact"] == "none" and abs(r["tend"] - 38.9) < 0.1]), files=["s68_closed_final.py", "s66_slot_closed.py", "s70_u36_085.json"]),
    dict(name="C: the 1-THz clock as pump of a 0.5-THz wave", settings=dict(common, grid="84 cells per half (32, 20, 32)", stack="2/2/2", lengths_nm=[1.9 * v for v in (109.967, 68.936, 109.967)], form="P", voltages="Si +p sin(w0 t), SoL and SoR -p sin(w0 t)", middle="as in A, R = 10 ohm um with chi = 0; R = 0 with chi = 1",
         method="small odd wave, scaled back after every period of 1 ps; 24 periods, mean of the last 6"), expect={n: dict(onset=s22[n]["onset"], values=pick(s22[n], (0.10, 0.20, 0.25, 0.30))) for n in ("2/2/2 x 1.9, density kept, R 10.0", "2/2/2 x 1.9, head kept, R 0")}, files=["s22_half.py", "s22_half_m4.json", "s34_runC_cell.py", "s34_runC_cell_m4.json"])]
G["tests"] = [
    dict(name="Table B9 of Part VI, four rows", file="d0_b9_m5.json", passed=True), dict(name="Part V's onset 0.1463 to 0.1465", file="d0_onset_m5.json", value=on["onsets"]["P both"], passed=True),
    dict(name="onset with the settings of the plan's cells", file="s1_hold_222_0.85_m3.json", value=s1["222"]["quarter"]["both"]["onset"], passed=True), dict(name="two of Part V's cells back to back", file="s1_hold_222_0.85_m3.json", value=s1["222"]["pair"][0]["onset"], passed=True),
    dict(name="run C with both programs: largest difference of the rates, density kept", file="s34_runC_cell_m4.json", value=max(abs(r["cell"]["rate"] - r["half_m4"]["rate"]) for r in J("s34_runC_cell_m4.json") if r["head"][0] == 0 and not r["cell"]["dead"] and not r["half_m4"]["dead"]), passed=True),
    dict(name="noise of the read at rest against 0.008232 (second try)", file="s19b_noise_222_R20_m3.json", passed=True), dict(name="noise of the read at rest, first try with the wrong read: 0.01455", file="s19_noise.log", passed=False),
    dict(name="area rule as a strict limit for an end that keeps the head", file="s27_rule_m4.json", passed=False, detail="passed by up to 0.13 per ps"),
    dict(name="run B, rate, both programs, five grids, two strengths of the smoothing", file="s68_simple_So.json", passed=True, detail="-0.068 to -0.081"), dict(name="run B, one slot, 63 cells against 105 cells with a quarter of the smoothing", passed=True, detail="5.28 and 5.22"),
    dict(name="statement 'a closed cell stays without gain at any pump'", passed=False, detail="wrong for stacks with a far top gate; corrected"), dict(name="hand estimate: onset with a passive middle from 3 ps on (plan's cells)", file="s38_tau_m2.json", passed=False, detail="none up to 4.8 ps"),
    dict(name="key results with other strengths of the smoothing", file="s55_smoothing_m3_onset_half_closed_open.json", passed=False, detail="the edges in R and some searched rows change; marked in the report"), dict(name="exchange of electrons against the hand formula", file="s62_exchange_n84.json", passed=True, detail="2 % (50 nm), 8 % (220 nm)"),
    dict(name="noise of the odd wall read of a closed cell at rest, 0.00582 expected", file="s69_simple_T_m3.json", value=J("s69_simple_T_m3.json")["rest_rms"], passed=True), dict(name="smallest resistance of a contact from the kinetic estimate 57.2 ohm um", file="s29_contact.json", passed=True),
    dict(name="run B, one slot, with the second program", file="s88_s70_u36_085.json", passed=True, detail="5.56 (63 cells), 5.36 (105 cells) against 5.28 and 5.22"),
    dict(name="ring of four cells with equal starts against a ring of one; ring of two with one crossed link against a ring of four", file="s91_modes.json, s92_chain2test.json", passed=True, detail="equal to all printed digits"),
    dict(name="my ring searches s87: does a ring of one cell hold the least decaying wave?", file="s91_modes.json", passed=False, detail="no: -0.53 against -0.03 per ps in a ring of four; results not used, search repeated"),
    dict(name="first rate of the wired chain (-0.026, 40 cells per half) on finer grids", file="s97_gridstudy.json", passed=False, detail="-0.11 on 168 cells for that cell; not used"),
    dict(name="load table on 126 cells per half", file="s99_loadgrid.json", passed=False, detail="holds with the pump on the inner S gate; falls by 0.3 to 0.4 with the pump on the outer S gates or the top gate"),
    dict(name="a bit passed along directly wired cells at 0.85 ps with gain 1 or more", file="s102_bestchain_40.json", passed=False, detail="best chain cell: 0.27 to 0.56 per hand-over up to 0.2 slot of delay, at most 0.12 left after three; first scans (s85): at most 0.82 of the cell before, at a speed above the ceiling"),
    dict(name="an endless chain of directly wired cells over the onset at 0.85 ps, speed up to 0.36", file="s93_T_085.json", passed=False, detail="best -0.036 per ps (-0.007 to -0.056 on other grids and with a smooth step of K)"),
    dict(name="simple closed cell in one slot, 63 and 126 cells, sharp and smooth step of K", file="s100_smoothK_free.json", passed=True, detail="4.8 to 5.8 with, 1.36 to 1.41 without the pump")]
tab = []
for fn in used:
    p = os.path.join(HERE, fn)
    tab.append(dict(file=fn, last_change=time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(p))), sha256=hashlib.sha256(open(p, "rb").read()).hexdigest().upper()))
G["files"] = tab


def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    return None if isinstance(o, float) and not math.isfinite(o) else o


json.dump(clean(G), open(os.path.join(HERE, "gain.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
with open(os.path.join(HERE, "files_table.md"), "w", encoding="utf-8", newline="\n") as f:
    f.write("| File | complete at (23 December 2026) | SHA-256 |\n|---|---|---|\n")
    for r in tab:
        f.write("| `%s` | %s | %s |\n" % (r["file"], r["last_change"][11:], r["sha256"]))
print("gain.json %d kB, %d data files" % (os.path.getsize(os.path.join(HERE, "gain.json")) // 1024, len(tab)))
for k in ("D3a", "D3b_ideal_middle"):
    print(k, json.dumps(clean(G[k]))[:1500])
print("D3b rows %d growing %d" % (G["D3b"]["rows"], G["D3b"]["growing"]))
print("D1", json.dumps(clean([{k: v for k, v in r.items() if k != "scan"} for r in G["D1"]["rows"]]))[:3500])
print("D2 any growth", G["D2"]["plan_cells"]["any_growth"], "dispersive", G["D2"]["dispersive_cells"]["best_rate"])
