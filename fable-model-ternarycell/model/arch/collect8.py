# -*- coding: utf-8 -*-
"""collect8.py: gathers this lane's outputs into result_arch.json and builds the tables of REPORT.md from them (lane arch).
usage: PY_VENV -B -X utf8 collect8.py            (reads out\\*.json, report_text.md; writes result_arch.json, REPORT.md)"""
import hashlib
import json
import os
import time

H = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(H, "out", n), encoding="utf-8"))
W, A, M, C, N, K, T = J("work8.json"), J("arith8.json"), J("machine8.json"), J("check_cloud8.json"), J("netlist8.json"), J("kv8.json"), J("t_unit8.json")
S8, TM = J("slots8.json"), J("t_machine8.json")
E = json.load(open(os.path.join(H, "error_model.json"), encoding="utf-8"))
V = M["versions"]


def table(head, rows):
    s = "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    return s + "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rows)


def sci(x, n=2):
    if x == 0:
        return "0"
    m, e = ("%.*e" % (n - 1, x)).split("e")
    if -2 <= int(e) < 4:
        return "%.*g" % (n + 1, x)
    return "%s × 10^%d" % (m, int(e))

rg = lambda a, b: format(a, ",") if a == b else "%s to %s" % (format(a, ","), format(b, ","))
TAB = {}
# T1 workload
r = [[x["matrix"], "%s × %s" % (format(x["outputs"], ","), format(x["inputs"], ",")), x["per_token"], format(x["macs"], ","), "%.1f" % (x["cells_of_one_matrix"] / 1e6)] for x in W["matrices"]]
r.append(["all", "", "", "**%s**" % format(W["totals"]["ternary_macs_per_token"], ","), ""])
TAB["T1"] = table(["matrix", "outputs × inputs", "per token", "products per token = cells", "cells of one matrix, millions"], r)
# T2 input data
r = [[d["context"], "%.0f kB" % d["prompt_as_token_numbers_kB"], "%.2f MB" % d["activations_distinct_MB"], "%.3f GB" % d["KV_cache_GB_FP16"], "%.3f GB" % d["GDN_state_read_and_written_GB"], "%.3f GB" % d["traffic_streamed_GB"], "%.3f GB" % d["traffic_resident_GB"], "%.0f %%" % (100 * d["share_removed"]), "%.1f G" % d["attention_products_G"]] for d in W["input_data"]["rows"]]
TAB["T2"] = table(["context", "prompt as token numbers", "activations into the matrices, per token", "KV cache read per token", "recurrent state, read and written", "traffic with weights streamed", "traffic with weights held", "share taken away", "products of attention (host)"], r)
# T3 versions
r = []
net = {x["version"]: x for x in N["rows"]}
nm = {"D1": "D1, two thresholds per read", "D2": "D2, sign input, binary reader", "D4": "D4, sign input, binary reader", "D8": "D8, sign input, binary reader", "D16": "D16, sign input, binary reader", "D32": "D32, sign input, binary reader", "A2": "A2, K = 16, binary reader"}
BV = {b["version"]: b for b in A["B_versions"]}
for n in ("D1", "D2", "D4", "D8", "D16", "D16 on/off", "D32", "A2", "A8"):
    v = V[n]; b = BV[n]
    a85, a40 = v["friction"]["0.85"], v["friction"]["0.40"]
    st = lambda f: "–" if f["reads_J_per_token_stage"] is None else "%.1f to %.1f" % tuple(f["reads_J_per_token_stage"])
    r.append([n, v["K"], v["slots_per_activation"], v["levels"] or "not rounded", sci(v["reads_per_token"]), "%.3f; %.3f" % (a85["clock_J_per_token_one_slot_per_read"] * 1e3, a40["clock_J_per_token_one_slot_per_read"] * 1e3) if n != "A8" else "%.4f; %.4f" % (a85["clock_J_per_token_one_slot_per_read"] * 1e3, a40["clock_J_per_token_one_slot_per_read"] * 1e3),
              sci(b["pass_rate"]) if "pass_rate" in b else "noise below %.5f steps per cell" % E["versions"]["A8"]["pass_sigma_cell_steps"],
              rg(*a85["slots_per_read_published_0_2_to_0_5_fF"]) + "; " + rg(*a40["slots_per_read_published_0_2_to_0_5_fF"]), st(a85) + "; " + st(a40), net[nm[n]]["full_adders"] if n in nm else "–"])
TAB["T3"] = table(["version", "cells per read K", "slots per activation", "levels of a read", "reads per token", "clock energy of the arms, mJ per token", "wrong reads allowed", "slots per read with published parts", "energy of the reads with Part VII's stage, J per token", "full adders left per 32 products"], r)
# T4 held, between, swapped
ar = M["area"]; tr = {x["context"]: x for x in M["traffic"]}; ib = {(x["context"], x["tokens_per_loading"]): x for x in M["in_between_reuse"]["rows"]}
su = M["swapped_unit"]
row = lambda n, a, b, c: [n, a, b, c]
u32, u4 = tr["32k"]["tok_s"]["3 TB/s"], tr["4k"]["tok_s"]["3 TB/s"]
i16 = ib[("32k", 16)]
r = [row("cells (arms)", "25.6 × 10^9 (51.2 × 10^9)", "%s (%s) in %d units" % (format(i16["units_D16"] * 256, ","), format(i16["units_D16"] * 512, ","), i16["units_D16"]), "%s (%s) in %d units" % (format(u32["units_of_256_D16_swapped"] * 256, ","), format(u32["units_of_256_D16_swapped"] * 512, ","), u32["units_of_256_D16_swapped"])),
     row("held gate nodes", "51 × 10^9 (inner S gates alone), 102 × 10^9 (outer ones too)", "%s" % format(i16["units_D16"] * 512, ","), "%s" % format(u32["units_of_256_D16_swapped"] * 512, ",")),
     row("sheet alone; with 200 nm between arms; with 200 nm both ways", "%.0f; %.0f; %.0f cm²" % tuple(ar["resident_cm2"].values()), "%.4f mm² (second value)" % i16["sheet_mm2"], "%.4f mm² (second value)" % ib[("32k", 1)]["sheet_mm2"]),
     row("rows of 16, each with a read", "1.6 × 10^9, idle but for 8 slots of a token", "%d" % (i16["units_D16"] * 16), "%d" % (u32["units_of_256_D16_swapped"] * 16)),
     row("a weight stays for", "always", "%.2f ns" % i16["a_weight_stays_ns"], "%.0f ps, 8 slots" % su["time_a_weight_stays_ps"]),
     row("gate data of a unit", "none", "%.2f Tbit/s" % (su["gate_data_Tbit_s"] / 16), "%.2f Tbit/s on 512 nodes" % su["gate_data_Tbit_s"]),
     row("traffic per token at 4 k; 32 k; 262 k", "%.2f; %.2f; %.2f GB" % tuple(tr[k]["traffic_resident_GB"] for k in tr), "%.2f GB at 32 k" % i16["traffic_GB_per_token"], "%.2f; %.2f; %.2f GB" % tuple(tr[k]["traffic_swapped_GB"] for k in tr)),
     row("energy of that traffic at 4 pJ per bit", "%.3f; %.3f; %.3f J" % tuple(tr[k]["memory_J_resident"] for k in tr), "%.3f J" % (i16["traffic_GB_per_token"] * 8 * 4e-3), "%.3f; %.3f; %.3f J" % tuple(tr[k]["memory_J_swapped"] for k in tr)),
     row("tokens per second at 3 TB/s, 4 k; 32 k; 262 k (bounds)", "%.0f; %.0f; %.0f" % tuple(tr[k]["tok_s"]["3 TB/s"]["resident"] for k in tr), "%.0f in all, %.0f per stream (32 k)" % (i16["tok_s_all_streams_3TBs"], i16["tok_s_per_stream"]), "%.0f; %.0f; %.0f" % tuple(tr[k]["tok_s"]["3 TB/s"]["swapped"] for k in tr)),
     row("what bounds them", "memory (KV cache and state)", "memory", "memory (weights first)"),
     row("1-THz power while a matrix runs", "%.1f; %.1f kW if FFN gate and up are clocked at once; %.2f W on the mean at 1,219 tokens/s (0.85 ps)" % (M["clock_power"]["value"]["0.85"]["FFN_gate_and_up_kW"], M["clock_power"]["value"]["0.40"]["FFN_gate_and_up_kW"], M["tiers"]["heat"][0]["W_at_1219_tok_s"]), "%.0f; %.0f mW" % (i16["units_D16"] * M["clock_power"]["value"]["0.85"]["unit_of_256_mW"], i16["units_D16"] * M["clock_power"]["value"]["0.40"]["unit_of_256_mW"]), "%.0f; %.0f mW" % (u32["units_of_256_D16_swapped"] * M["clock_power"]["value"]["0.85"]["unit_of_256_mW"], u32["units_of_256_D16_swapped"] * M["clock_power"]["value"]["0.40"]["unit_of_256_mW"]))]
TAB["T4"] = table(["item (rows of 16, 8 slots, one slot per read)", "held", "in between: 16 tokens per loading, 32 k", "swapped for every token, 32 k"], r)
# T5 reuse
r = [[x["tokens_per_loading"], "%.2f" % x["traffic_GB_per_token"], "%.0f" % x["tok_s_all_streams_3TBs"], "%.0f %%" % (100 * x["share_of_resident_bound"]), "%.0f" % x["tok_s_per_stream"], x["units_D16"], "%.0f" % x["KV_and_state_held_GB"]] for x in M["in_between_reuse"]["rows"] if x["context"] == "32k"]
TAB["T5"] = table(["tokens per loading", "traffic, GB per token", "tokens/s, all streams", "share of the held version", "tokens/s per stream", "units", "caches and states kept, GB"], r)
# T6 comparison
en = {(x["weights"], x["version"], x["friction_ps"]): x for x in M["energy_per_token_32k"]["rows"]}
g = M["inputs"]["graphics_processors"]["value"]
r = [["Part III: 7 lanes, weights streamed", "external (Part III, Tables T5, T6)", "529 for the weights alone; 369 with state and KV cache at 32 k (this lane)", "8.13", "0.0009 to 0.0020 J for the lanes + 0.260 J for the memory", "exact as a netlist; 42.5 dB of the 8-bit blocks stay", "1.65 to 1.71 mm² of cells that nobody has built"]]
for w_, v, txt in (("resident", "D4", "digital, held"), ("swapped", "D4", "digital, swapped"), ("resident", "D16", "digital, held"), ("swapped", "D16", "digital, swapped")):
    a, b = en[(w_, v, 0.85)], en[(w_, v, 0.40)]
    t = u32["resident" if w_ == "resident" else "swapped"]
    r.append(["this Part, %s, rows of %d" % (txt, V[v]["K"]), "design arithmetic", "%.0f (bound)" % t, "%.2f" % tr["32k"]["traffic_resident_GB" if w_ == "resident" else "traffic_swapped_GB"],
              "%.3f J with an ideal reader; %.1f to %.1f J (0.85 ps), %.1f to %.1f J (0.40 ps) with Part VII's stage" % (a["ideal_reader_J"], *a["stage_J"], *b["stage_J"]), "exact while no read is wrong", "265 cm²" if w_ == "resident" else "0.0013 mm² (5 units)"])
CC = {(c["friction_ps"], c["eps_rms_percent"], c["version"]): c for c in A["C_drawn"]}
f2 = lambda ps, n: "exact" if CC[(ps, 0.0, n)]["error_dB"] is None else "%.0f dB" % CC[(ps, 0.0, n)]["error_dB"]
for w_, txt in (("resident", "held"), ("swapped", "swapped")):
    t = u32["resident" if w_ == "resident" else "swapped"]
    mj = tr["32k"]["memory_J_resident" if w_ == "resident" else "memory_J_swapped"]
    r.append(["this Part, analogue, two bits per slot (A2), %s" % txt, "design arithmetic", "%.0f (bound)" % t, "%.2f" % tr["32k"]["traffic_resident_GB" if w_ == "resident" else "traffic_swapped_GB"], "%.3f J with an ideal reader; reads with the stage %.0f to %.0f J" % (mj + V["A2"]["friction"]["0.85"]["clock_J_per_token_one_slot_per_read"], V["A2"]["friction"]["0.85"]["reads_J_per_token_stage"][0], V["A2"]["friction"]["0.40"]["reads_J_per_token_stage"][1]),
              "%s (0.85 ps), %s (0.40 ps), hot arms, equal arms" % (f2(0.85, "A2"), f2(0.40, "A2")), "265 cm²" if w_ == "resident" else "0.0008 mm² (3 units)"])
    r.append(["this Part, analogue, one slot per activation (A8), %s" % txt, "design arithmetic", "%.0f (bound)" % t, "%.2f" % tr["32k"]["traffic_resident_GB" if w_ == "resident" else "traffic_swapped_GB"], "%.3f J with an ideal reader; reads with the stage %.1f J at %.0f to %.0f dB" % (mj, M["A8_with_published_reader"]["reads_J_per_token"]["0.85"], M["A8_with_published_reader"]["error_dB_then"]["0.40"], M["A8_with_published_reader"]["error_dB_then"]["0.85"]),
              "%s (0.85 ps), %s (0.40 ps), hot arms, equal arms" % (f2(0.85, "A8"), f2(0.40, "A8")), "265 cm²" if w_ == "resident" else "0.0003 mm² (1 unit)"])
for k in ("NVIDIA H200", "NVIDIA H100", "RTX 5090", "RTX 4090"):
    x = g[k]
    r.append([k, "published work (whitepaper, p. 5; p. 7)", "%s plain; %s with the multi-token head, %s with kernels in testing (measured)" % (x["plain"], x["mtp"], x["mtp_testing"]), "not stated", ("1.95 J, whole board, the model of September (Part III, 3.1, external)" if k == "RTX 5090" else "not stated"), "the model's own runtime", "–"])
TAB["T6"] = table(["machine", "label", "tokens per second, one stream (units: 3 TB/s, 32 k)", "memory traffic, GB per token", "energy per token", "error of the arithmetic", "area of the arithmetic"], r)
# T7 left for the electronics
r = [["direct tree (Part III's lane)", "–", 256, 248, "100 %"]]
for n in ("D1", "D2", "D4", "D8", "D16", "D32", "A2"):
    x = net[nm[n]]
    r.append([n, x["reads"], x["bits_into_the_tree"], x["full_adders"], "%.0f %%" % (100 * x["share_of_the_direct_tree"])])
r.append(["D2 to D32 with a flash reader", "128 to 8", 256, 248, "100 %"])
TAB["T7"] = table(["version", "reads per 32 products", "bits handed over", "full adders", "share of the direct tree"], r)
# T8 slots against load
x = M["slots_per_read_against_load"]["value"]
r = []
for n in ("D1", "D2", "D4", "D8", "D16", "D32"):
    k = V[n]["K"]
    r.append([n, k] + ["%d (%.2f)" % (x[n]["0.85"][l], x[n]["0.85"][l] / k) for l in ("0.5 fF", "2.0 fF", "6.0 fF")] + ["%d (%.2f)" % (x[n]["0.40"][l], x[n]["0.40"][l] / k) for l in ("0.5 fF", "2.0 fF", "6.0 fF")])
TAB["T8"] = table(["version", "K", "0.85 ps, 0.5 fF", "2 fF", "6 fF", "0.40 ps, 0.5 fF", "2 fF", "6 fF"], r)
# T9 errors with unequal arms
r = []
for ps in (0.85, 0.40):
    for ep in (0.0, 0.5, 1.0, 2.0):
        c = lambda n: CC[(ps, ep, n)]
        cell = lambda n: ("exact" if c(n)["error_dB"] is None else "%.0f dB" % c(n)["error_dB"]) + ("" if c(n)["wrong"] in (None, 0) else " (%s)" % sci(c(n)["wrong"], 1))
        r.append(["%.2f" % ps, "%.1f %%" % ep] + [cell(n) for n in ("D1", "D8", "D16", "D16 on/off", "D32", "A2 K4", "A2", "A8")])
TAB["T9"] = table(["friction time, ps", "length error of the arms (rms), no trim", "D1", "D8", "D16", "D16 on/off", "D32", "A2, rows of 4", "A2", "A8"], r)
# T10 cloud record
r = [[c["what"], c["here"] if not isinstance(c["here"], float) else "%.4g" % c["here"], c["record"], c["note"]] for c in C["rows"] if c["same"] is not True]
TAB["T10"] = table(["number of the cloud record", "here", "record", "why"], r)
# T11 reader
r = []
for k_, x in M["what_a_reader_must_do_in_one_slot"]["value"].items():
    r.append([k_, "%.2f mV" % x["level_mV_per_count"], "%.2f mV" % x["reader_noise_allowed_mV_on_a_strip"], "%.2f mV" % x["published_mV"], "%.1f times less" % x["less_noise_needed_factor"], "%.1f pJ" % x["energy_allowed_pJ_per_read"], "%.1f µm²" % x["area_per_row_um2"]])
TAB["T11"] = table(["row", "one count on a strip", "noise allowed on a strip", "noise of Part VII's parts", "needed", "energy per read at which the saving of held weights is used up", "area of a row"], r)
# T12 KV on units
r = [[x["context"], x["form"], "%.2f" % x["cells_G"], "%.0f" % x["area_cm2"], sci(x["reads_per_token"]), "%.1f" % x["over_the_reads_of_the_weights"]] for x in M["KV_on_units"]["rows"]]
TAB["T12"] = table(["context", "form of a cached value", "cells, 10^9", "sheet with gaps, cm²", "reads per token", "times the reads of the weights"], r)

# T14 whole budget
r = []
for x in E["whole_budget"]["rows"]:
    cell = lambda n: ("exact" if x[n]["error_dB"] is None else "%.0f dB" % x[n]["error_dB"]) + ("" if x[n]["wrong_reads"] in (None, 0) else " (%s)" % sci(x[n]["wrong_reads"], 1))
    r.append(["%.2f" % x["friction_ps"], x["tolerances"], x["trim"], "%.3f" % x["fixed_part_row_of_16_steps"]] + [cell(n) for n in ("D8", "D16", "D16-SG-plain", "D32", "A2", "A8")])
TAB["T14"] = table(["friction time, ps", "tolerances", "trim", "fixed error of a row of 16, steps", "D8", "D16", "D16 without the parity", "D32", "A2", "A8"], r)
# T13 tiers
t_ = M["tiers"]; h_ = {x["what"]: x for x in t_["heat"]}; mm = t_["memory_in_the_stack"]
TAB["T13"] = table(["item", "number"], [
    ["tiers, one block of the model per tier", "64, and %d more for the output head" % t_["tiers_for_LM_head"]],
    ["cells of a tier", "%.1f million (block with linear attention), %.1f million (block with full attention)" % (t_["cells_per_tier"]["GDN"] / 1e6, t_["cells_per_tier"]["attention"] / 1e6)],
    ["area of a tier: sheet; with 200 nm between arms; with 200 nm both ways", "%.2f; %.2f; %.2f cm² (side %.0f mm for the second)" % (*t_["cm2_per_tier"].values(), t_["side_mm"])],
    ["matrix steps of a block", "4, one after another: out, back, out, back (S to E, E to S, S to E, E to S)"],
    ["rows of 16 in a tier = readers", "%.1f million, 28 µm long each" % (t_["readers_per_tier_K16"] / 1e6)],
    ["burst switches in a tier", "%.1f million at 16 rows per line; %.1f to %.1f million if a line runs as far as 1 dB of loss allows (%.2f to %.2f mm, %.0f to %s rows)" % (t_["readers_per_tier_K16"] / 1e6, t_["readers_per_tier_K16"] * 16 / t_["rows_a_1_dB_line_may_pass"][0] / 1e6, t_["readers_per_tier_K16"] * 16 / t_["rows_a_1_dB_line_may_pass"][1] / 1e6, t_["longest_line_for_1_dB_mm"][1], t_["longest_line_for_1_dB_mm"][0], t_["rows_a_1_dB_line_may_pass"][1], format(round(t_["rows_a_1_dB_line_may_pass"][0]), ","))],
    ["loss of a 1-THz line across a tier", "%.0f to %.0f dB (1.1 to 8.6 dB per mm)" % tuple(t_["line_loss_across_a_tier_dB"])],
    ["what climbs from tier to tier", "5,120 values per block, %.2f MB per token at 16 bits" % t_["between_tiers"]["MB_per_token_16bit"]],
    ["what crosses the two edges inside one tier", "%.2f Mbit per token and block; all blocks together %.1f MB of sums" % (t_["values_over_the_two_edges_GDN_block"]["bits_per_token"] / 1e6, t_["all_outputs_MB_per_token_16bit"])],
    ["lines over an edge (34,816 sums of 16 bits)", "%s at 69 Gbit/s if a matrix step takes 8 slots; %.1f at 69 Gbit/s, or %.0f at 1 Gbit/s, at 1,219 tokens/s" % (format(round(t_["edge_lines"]["lines_at_69_Gbit_s_in_8_slots"]), ","), t_["edge_lines"]["lines_at_69_Gbit_s_at_1219_tok_s"], t_["edge_lines"]["lines_at_1_Gbit_s_at_1219_tok_s"])],
    ["flight of a signal across a tier", "%.0f ps, %.0f ns for the 257 crossings of a token (at half the speed of light, assumed)" % (t_["flight_across_ps"], t_["flight_per_token_ns"])],
    ["cache beside an attention block", "%.0f MB at 32 k, %s MB at 262 k; %.1f and %.1f mm² of memory at 0.315 Gbit per mm² (not checked)" % (mm["KV"]["32k"]["KV_per_attention_block_MB"], format(round(mm["KV"]["262k"]["KV_per_attention_block_MB"]), ","), mm["KV"]["32k"]["mm2"], mm["KV"]["262k"]["mm2"])],
    ["cache and state against the activations that climb", "%s times as many bytes per token (32 k)" % format(round(mm["over_the_activations"]), ",")],
    ["heat at 1,219 tokens/s, arms' clock alone", "%.2f W, %.2f W per cm² of the stack" % (h_["arms' clock alone, D16, 0.85 ps"]["W_at_1219_tok_s"], h_["arms' clock alone, D16, 0.85 ps"]["W_per_cm2_stack"])],
    ["the same with the reads of Part VII's stage, rows of 4, 0.85 ps", "%s W; %.1f W per cm² laid out flat, %.0f W per cm² in the stack (%.0f K of the 55 K that Part I allows, before the stack's own resistance)" % (format(round(h_["reads with the stage, D4, 0.85 ps, lower end"]["W_at_1219_tok_s"]), ","), h_["reads with the stage, D4, 0.85 ps, lower end"]["W_per_cm2_flat"], h_["reads with the stage, D4, 0.85 ps, lower end"]["W_per_cm2_stack"], h_["reads with the stage, D4, 0.85 ps, lower end"]["rise_K_stack"])]])

sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest().upper()
R = dict(what="Result file of lane arch, Part VIII, model work, round 1 (PLAN8.md, Section 6)", made_by="lane arch (one subagent, Claude Opus 5.6); programs unit8.py, work8.py, arith8.py, machine8.py, netlist8.py, kv8.py, reader8.py, check_cloud8.py, slots8.py, take_design8.py, t_machine8.py, collect8.py",
         time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program) unless a key says otherwise; inputs from Part III and Part VII external or in-model as named; whitepaper: published work",
         python="3.11.6 (PY_VENV)", libraries=dict(numpy="2.4.6"), device="processor, 2 threads", tests=T["tests"] + W["checks"] + [dict(name="Part III's lane netlist from this lane's reduction", passed=N["part_III_check"]["passed"], detail=json.dumps(N["part_III_check"])), dict(name="all adder netlists exact", passed=N["all_exact"], detail="%d netlists, %d blocks each" % (len(N["rows"]), N["blocks"])),
                                                                                             dict(name="cloud record's unit cases", passed=all(c["agree"] for c in A["A_cloud_cases"]), detail="%d cases" % len(A["A_cloud_cases"])), dict(name="slots per read against drawn dot products", passed=S8["normal_estimate_agrees"], detail="drawn errors on the expected side of the line in %d of %d rows" % (S8["drawn_as_expected"], len(S8["rows"]))), dict(name="machine numbers a second way", passed=TM["passed"] == TM["checks"], detail="%d of %d" % (TM["passed"], TM["checks"])), dict(name="scores of cached keys held as trits", passed=K["A"]["exact"], detail="%d scores" % K["A"]["scores"])],
         error_model=dict(file="error_model.json", sha256=sha(os.path.join(H, "error_model.json")), state=E["state"]),
         workload=W, unit_arithmetic=A, machine=M, netlist=N, cached_keys=K, slots_per_read_drawn=S8, numbers_taken_from_lane_design=json.load(open(os.path.join(H, "design_numbers8.json"), encoding="utf-8")), check_of_the_cloud_record=C)
for t in R["tests"]:
    t["passed"] = bool(t["passed"])
s = json.dumps(R, indent=1, allow_nan=False)
open(os.path.join(H, "result_arch.json"), "w", encoding="utf-8").write(s)
print("result_arch.json", len(s), "characters;", sum(t["passed"] for t in R["tests"]), "of", len(R["tests"]), "tests passed")
p = os.path.join(H, "report_text.md")
if os.path.exists(p):
    txt = open(p, encoding="utf-8").read()
    TAB["TIME"] = time.strftime("%H:%M")
    TAB["STATE_OTHER"] = open(os.path.join(H, "state_other.txt"), encoding="utf-8").read().strip()
    for k_, v_ in TAB.items():
        txt = txt.replace("{{%s}}" % k_, v_)
    assert "{{" not in txt, "a table is missing"
    open(os.path.join(H, "REPORT.md"), "w", encoding="utf-8").write(txt)
    print("REPORT.md", len(txt.split()), "words")
open(os.path.join(H, "out", "tables8.md"), "w", encoding="utf-8").write("\n\n".join("%s\n\n%s" % (k_, v_) for k_, v_ in TAB.items()))
