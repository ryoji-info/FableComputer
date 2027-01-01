# -*- coding: utf-8 -*-
"""machine8.py: the machine for Ternary Bonsai 2.5 27B as design arithmetic (lane arch, PLAN8.md, Section 6, points 3 to 5).
Every input stands in INP with its source.  Reads work8.json and arith8.json of this lane.  Own program.
usage: PY_VENV -B -X utf8 machine8.py out\\machine8.json"""
import json
import math
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import unit8 as U

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "out", "work8.json"), encoding="utf-8"))
A = json.load(open(os.path.join(HERE, "out", "arith8.json"), encoding="utf-8"))
OUT = {"made_by": "lane arch, machine8.py", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "label": "design arithmetic (one program)"}
INP = {}


def inp(key, val, unit, src):
    INP[key] = dict(value=val, unit=unit, source=src)
    return val


# ------------------------------------------------------------------------------------------------ inputs
SLOT = inp("slot", 14.49e-12, "s", "Part VII, Section 4.3")
FS = inp("slot_rate", 69e9, "1/s", "Part VII, Section 4.3; Part III, Section 2.2")
AL = inp("arm_length", 0.585, "um", "Part VII, Table 3, as to be built")
AW = inp("arm_width", 0.686, "um", "Part VII, Table 3")
GAP = inp("gap_between_arms", 0.200, "um", "Part VII, Section 3.5 (a drawing, not a result)")
P_ARM = inp("clock_power_per_arm", {"0.85": [16.7e-6, 24.9e-6], "0.40": [23.9e-6, 44.8e-6]}, "W while the clock is on, bit 0 and bit 1", "part7\\model3\\physics\\REPORT.md, P4 table (kinetic check); Part VII, Section 11.2 gives 17 to 25 and 24 to 45 uW")
E_CLK = inp("clock_energy_per_cell_and_slot", {"0.85": 0.48e-15, "0.40": 0.80e-15}, "J, burst on, two arms", "part7\\model3\\physics\\REPORT.md, line 363 (energy of the clock; without the S gates)")
E_SG = inp("energy_of_one_arm_that_changes_its_levels", 0.33e-15, "J", "part7\\model3\\physics\\REPORT.md, line 385")
E_STAGE = inp("stage_of_published_parts", [22e-12, 38e-12], "J per decision, about 1 W for 22 to 38 ps, with a driver that writes a next arm", "Part VII, Section 9.5")
P_STAGE = inp("stage_power", 1.0, "W", "Part VII, Section 9.5 (about 1 W)")
P_COMP = inp("one_comparator", 0.020, "W at the slot rate", "part7\\model3\\physics\\REPORT.md, P3 (1.25 W for 62 comparators of a published flash converter; inferred there)")
E_BIT = inp("memory_energy", 4e-12, "J per bit", "Part III, Section 4.5 (its reference 19, HBM2 class)")
BW = inp("memory_bandwidths", [0.5e12, 1e12, 3e12, 8e12, 20e12], "byte/s", "0.5, 1 and 3 TB/s: Part III, Table T6; 8 and 19.2 to 23.3 TB/s: Part III, Section 3.3 (external there); 20 is a round number between the last two")
LANE = inp("part_III_lane", dict(tok_s=86.26, cells=[8169, 8455], mm2=[0.224, 0.232], W_300K=[0.064, 0.086], fJ_per_MAC=[29, 39], lanes_3TBs=7, area_7_mm2=[1.65, 1.71], W_7=[0.47, 0.64], mJ_per_token_7=[0.9, 2.0], tok_s_3TBs=529.2,
                                 launch_lines_7=704, readout_lines_7=91, launched_bits_per_MAC=3.14, readout_bits_per_MAC=0.406), "", "Part III, Tables T5, T6, T11 and Section 4.5")
GPU = inp("graphics_processors", {"NVIDIA H200": dict(plain=189, mtp=296, mtp_testing=306), "NVIDIA H100": dict(plain=186, mtp=282, mtp_testing=291), "NVIDIA B200": dict(plain=192, mtp=296, mtp_testing=309), "RTX 5090": dict(plain=163, mtp=305, mtp_testing=312), "RTX 4090": dict(plain=112, mtp=204, mtp_testing=204), "Apple M5 Pro (PQ2_0)": dict(plain=30.2, mtp=None, mtp_testing=None)},
          "tokens/s, PTQ1_0, batch 1", "whitepaper, p. 5, Table 5 (plain decoding) and p. 7, Table 6 (with the multi-token head; other prompts and machines, so not to be set against Table 5)")
E_GPU = inp("graphics_processor_energy", 1.95, "J per token, board, RTX 5090, 129.9 tokens/s, plain decoding, the model of September (Bonsai 2)", "Part III, Section 3.1 and Table T3 (external there); the whitepaper of 2.5 gives no energy")
RTH = inp("thermal_resistance", 0.10, "K cm2 / W", "Part III's program digital_lane_bonsai.py, section 5 (dT = power per area * 0.10), with Part I's budget of 55 K")
LINE_LOSS = inp("line_loss_at_1_THz", [1.1, 8.6], "dB per mm", "Part VII, Table 15 (its reference 24)")
CEL = W["totals"]["ternary_macs_per_token"]
STREAM = W["input_data"]["rows"][0]["weights_GB"] * 1e9
STATE = W["input_data"]["rows"][0]["GDN_state_read_and_written_GB"] * 1e9
KVB = W["input_data"]["KV_bytes_per_token_of_context"]
CTX = {"4k": 4096, "32k": 32768, "262k": 262144}
STEPS = W["totals"]["matrix_steps_one_after_another"]
say = lambda *a: print(*a, flush=True)

# ------------------------------------------------------------------------------------------------ 3a. cells and area
cell_sheet = 2 * AL * AW * 1e-8                                                    # cm2
cell_gap = 2 * AL * (AW + GAP) * 1e-8
cell_gap2 = 2 * (AL + GAP) * (AW + GAP) * 1e-8
area = dict(cells=CEL, arms=2 * CEL, held_nodes_inner_gates_only=2 * CEL, held_nodes_with_outer_gates=4 * CEL, bits_per_weight_in_the_gates=2, bits_per_weight_in_the_file=28 * 8 / 128,
            cell_um2=dict(sheet=cell_sheet * 1e8, with_200nm_between_arms=cell_gap * 1e8, with_200nm_both_ways=cell_gap2 * 1e8),
            resident_cm2=dict(sheet=CEL * cell_sheet, with_200nm_between_arms=CEL * cell_gap, with_200nm_both_ways=CEL * cell_gap2),
            wafer_300mm_cm2=math.pi * 15 ** 2, unit_16x16_um2=dict(sheet=256 * cell_sheet * 1e8, with_200nm_between_arms=256 * cell_gap * 1e8, with_200nm_both_ways=256 * cell_gap2 * 1e8),
            note="without readers, burst switches, lines, holding circuits; 200 nm between arms is the drawing's; the same space along the arms is this lane's assumption, because rows need strips and a gap at their ends")
OUT["area"] = area
say("cells %.4g, arms %.4g; sheet %.0f cm2, with 200 nm between arms %.0f, with 200 nm both ways %.0f (300-mm wafer %.0f); unit of 256 cells %.0f / %.0f / %.0f um2" % (
    CEL, 2 * CEL, *area["resident_cm2"].values(), area["wafer_300mm_cm2"], *area["unit_16x16_um2"].values()))

# ------------------------------------------------------------------------------------------------ 3b. versions: reads, clock, readers
DN = json.load(open(os.path.join(HERE, "design_numbers8.json"), encoding="utf-8"))
G_TAB = {ps: (DN["clock_table"][ps]["g"], DN["clock_table"][ps]["u"]) for ps in ("0.85", "0.40")}
INP["clock_size_table"] = dict(value=G_TAB, unit="clock size, read along the axis", source="lane design, predictions8.json, clock_sizes, 200 cells per half (design program, no noise)")
rng = np.random.default_rng(3)
q, _ = U.quantise(rng.standard_t(4, 5120 * 400), "odd")
duty = {}
for ps, (g, u) in G_TAB.items():
    G = lambda x: np.interp(x, u, g)
    dg = np.abs(U.digits(q, "SG2").astype(float)) / 3
    duty[ps] = {"OO1": float(np.mean(U.digits(U.quantise(rng.standard_t(4, 5120 * 400), "q80")[0], "OO1"))), "SG1": 1.0, "SG2": float(np.mean(G(dg) ** 2)), "AN8": float(np.mean(G(np.abs(q) / 255.0) ** 2))}
OUT["clock_duty"] = dict(value=duty, note="mean of (clock size)^2 per slot for Student-t activations in blocks of 32; power taken as the square of the clock size (inferred: a linear load)")
B = {r["version"]: r for r in A["B_versions"]}
VER = {}
for name in ("D1", "D2", "D4", "D8", "D16", "D16 on/off", "D32", "A2 K4", "A2 K8", "A2", "A8"):
    b = B[name]
    K, S = b["K"], b["slots_per_activation"]
    v = dict(K=K, slots_per_activation=S, decoding=b["decoding"], levels=b["levels"], rows=CEL / K, reads_per_token=CEL / K * S, products_per_unit_and_slot=256 / S, tok_s_per_unit=256 / S * FS / CEL, readers_per_unit=256 / K,
             result_bits_per_product=b["adders_left_per_product"], comparators_per_token=(None if b["levels"] is None else CEL / K * S * (b["levels"] - 1)), friction={})
    for ps in ("0.85", "0.40"):
        e1 = CEL * S * E_CLK[ps] * duty[ps][b["code"]]
        n5, n2 = b["published_%s_0.5fF" % ps]["slots_taken"], b["published_%s_0.2fF" % ps]["slots_taken"]
        f = dict(clock_J_per_token_one_slot_per_read=e1, slots_per_read_published_0_2_to_0_5_fF=[n2, n5])
        if n5 < 1000:
            lo = max(E_STAGE[0], P_STAGE * SLOT * n2); hi = max(E_STAGE[1], P_STAGE * SLOT * n5)
            f["reads_J_per_token_stage"] = [v["reads_per_token"] * lo, v["reads_per_token"] * hi]
            f["clock_J_per_token_published"] = [e1 * n2, e1 * n5]
        else:
            f["reads_J_per_token_stage"] = None
        v["friction"][ps] = f
    if b["levels"]:
        v["comparators_only_J_per_token"] = v["comparators_per_token"] * P_COMP * SLOT
    v["break_even_J_per_read"] = STREAM * 8 * E_BIT / v["reads_per_token"]
    VER[name] = v
OUT["versions"] = VER
import reader8 as RD
wide = {}
for n_ in ("D1", "D2", "D4", "D8", "D16", "D32"):
    need = (0.5 if B[n_]["decoding"] == "plain" else 1.0) / B[n_]["F_needed"]
    wide[n_] = {ps: {"%.1f fF" % l: RD.slots(B[n_]["K"], l, ps, need)[1] for l in (0.2, 0.5, 2.0, 6.0)} for ps in ("0.85", "0.40")}
OUT["slots_per_read_against_load"] = dict(value=wide, note="reader of published parts (reader8.py), fixed noise of 0.75 mV behind 9.25 dB, both strips; error power of the reads = that of the 8-bit blocks")
from statistics import NormalDist
OUT["one_wrong_read"] = {n_: dict(reads_per_token=VER[n_]["reads_per_token"], F_for_one_wrong_read_per_token=NormalDist().inv_cdf(1 - 0.5 / VER[n_]["reads_per_token"]), F_for_one_per_1000_tokens=NormalDist().inv_cdf(1 - 0.5e-3 / VER[n_]["reads_per_token"]), wrong_reads_per_token_at_the_pass_line=VER[n_]["reads_per_token"] * B[n_]["pass_rate"],
                                 wrong_reads_per_token_hot_arms={ps: VER[n_]["reads_per_token"] * math.erfc((0.5 if B[n_]["decoding"] == "plain" else 1.0) * U.CODES[B[n_]["code"]]["unit"] / (RD.SIGMA_HOT[ps] * math.sqrt(B[n_]["K"])) / math.sqrt(2)) for ps in ("0.85", "0.40")}) for n_ in ("D1", "D4", "D8", "D16", "D16 on/off", "D32", "A2")}
for n_, x_ in OUT["one_wrong_read"].items():
    say("one wrong read per token: %-10s F %.2f; per 1,000 tokens F %.2f; at the pass line %.3g wrong per token; hot arms' own noise (normal estimate) %.1e / %.1e per token" % (n_, x_["F_for_one_wrong_read_per_token"], x_["F_for_one_per_1000_tokens"], x_["wrong_reads_per_token_at_the_pass_line"], *x_["wrong_reads_per_token_hot_arms"].values()))
a8r = {ps: (RD.noise(16, 0.5, ps)[0] / RD.noise(16, 0.5, ps)[1]) ** 2 for ps in ("0.85", "0.40")}
OUT["A8_with_published_reader"] = dict(slots_for_reader_noise_equal_to_the_arms_own=a8r, error_dB_then={ps: 42.5 - 20 * math.log10(RD.SIGMA_HOT[ps] * math.sqrt(2) / U.allowed_sigma_AN8()) for ps in a8r}, reads_J_per_token={ps: CEL / 16 * a8r[ps] * P_STAGE * SLOT for ps in a8r})
SPEC = {}
for ps in ("0.85", "0.40"):
    for n_ in ("D4", "D16"):
        need = 1.0 / B[n_]["F_needed"]
        sar = RD.noise(B[n_]["K"], 0.5, ps)[1]
        L = RD.level(B[n_]["K"], 0.5, ps)
        SPEC["%s, %s ps" % (n_, ps)] = dict(level_mV_per_count=L, reader_noise_allowed_counts=math.sqrt(need ** 2 - sar ** 2), reader_noise_allowed_mV_on_a_strip=math.sqrt(need ** 2 - sar ** 2) * L, published_mV=RD.SRX, less_noise_needed_factor=RD.SRX / (math.sqrt(need ** 2 - sar ** 2) * L),
                                             energy_allowed_pJ_per_read=VER[n_]["break_even_J_per_read"] * 1e12, area_per_row_um2=B[n_]["K"] * cell_gap * 1e8)
OUT["what_a_reader_must_do_in_one_slot"] = dict(value=SPEC, note="0.5 fF of load; energy: at which the reads use up the memory energy that held weights save (4 pJ per bit); area: the row's own, with 200 nm between arms")
say("\nversion        rows      reads/token  unit tok/s  bits left/product | clock mJ/token 0.85 / 0.40 | slots per read, published | stage J/token 0.85 ; 0.40 | comparators only | break-even pJ/read")
for n, v in VER.items():
    a, b_ = v["friction"]["0.85"], v["friction"]["0.40"]
    fmt = lambda f: "-" if f["reads_J_per_token_stage"] is None else "%.2f to %.2f" % tuple(f["reads_J_per_token_stage"])
    say("%-12s %9.3g %9.3g %8.1f %8.2f | %.4f / %.4f | %s ; %s | %s ; %s | %s | %.2f" % (n, v["rows"], v["reads_per_token"], v["tok_s_per_unit"], v["result_bits_per_product"], a["clock_J_per_token_one_slot_per_read"] * 1e3, b_["clock_J_per_token_one_slot_per_read"] * 1e3,
        a["slots_per_read_published_0_2_to_0_5_fF"], b_["slots_per_read_published_0_2_to_0_5_fF"], fmt(a), fmt(b_), "-" if "comparators_only_J_per_token" not in v else "%.3f J" % v["comparators_only_J_per_token"], v["break_even_J_per_read"] * 1e12))

# ------------------------------------------------------------------------------------------------ 3c. power while a matrix runs, time of the array
pw = {}
for ps in ("0.85", "0.40"):
    pc = sum(P_ARM[ps])
    pw[ps] = dict(per_cell_uW=pc * 1e6, line_of_16_mW=16 * pc * 1e3, unit_of_256_mW=256 * pc * 1e3, FFN_gate_kW=17408 * 5120 * pc / 1e3, FFN_gate_and_up_kW=2 * 17408 * 5120 * pc / 1e3, GDN_qkv_and_gate_kW=16384 * 5120 * pc / 1e3, LM_head_kW=248320 * 5120 * pc / 1e3, all_cells_MW=CEL * pc / 1e6)
OUT["clock_power"] = dict(value=pw, note="1-THz power at the gates while the clock is on (11.59 of 14.49 ps), a burst in every slot, a whole matrix at once; bursts on or off take half on the mean. Nothing for the source, the switches or the lines.")
t_array = {n: STEPS * v["slots_per_activation"] * SLOT for n, v in VER.items()}
OUT["array_time_per_token_s"] = dict(value=t_array, steps=STEPS, note="all rows of a matrix clocked at once, one slot per read, nothing for the electronics between two matrix steps")
say("\n1-THz power while a matrix runs: FFN gate and up together %.1f kW (0.85 ps), %.1f kW (0.40 ps); LM head %.0f and %.0f kW; array time per token %.1f ns (8 slots), %d steps" % (pw["0.85"]["FFN_gate_and_up_kW"], pw["0.40"]["FFN_gate_and_up_kW"], pw["0.85"]["LM_head_kW"], pw["0.40"]["LM_head_kW"], t_array["D16"] * 1e9, STEPS))

# ------------------------------------------------------------------------------------------------ 3d. traffic, tokens per second, energy of the traffic
tr = []
for k, T in CTX.items():
    rest = STATE + KVB * T + KVB
    full = STREAM + rest
    r = dict(context=k, traffic_swapped_GB=full / 1e9, traffic_resident_GB=rest / 1e9, memory_J_swapped=full * 8 * E_BIT, memory_J_resident=rest * 8 * E_BIT, tok_s={})
    for b in BW:
        r["tok_s"]["%g TB/s" % (b / 1e12)] = dict(weights_only=b / STREAM, swapped=b / full, resident=b / rest, units_of_256_D16_swapped=math.ceil(b / full / VER["D16"]["tok_s_per_unit"]), units_weights_only=math.ceil(b / STREAM / VER["D16"]["tok_s_per_unit"]),
                                                    reads_per_s_resident_D16=b / rest * VER["D16"]["reads_per_token"], readers_busy_resident_D16=b / rest * VER["D16"]["reads_per_token"] / FS)
    tr.append(r)
    say("%-5s traffic %.3f GB -> %.3f GB; memory energy %.3f -> %.3f J; tokens/s at 3 TB/s: weights only %.0f, swapped %.0f (%d units), resident %.0f (%.0f readers busy at the slot rate)" % (
        k, full / 1e9, rest / 1e9, full * 8 * E_BIT, rest * 8 * E_BIT, 3e12 / STREAM, 3e12 / full, r["tok_s"]["3 TB/s"]["units_of_256_D16_swapped"], 3e12 / rest, r["tok_s"]["3 TB/s"]["readers_busy_resident_D16"]))
OUT["traffic"] = tr
OUT["swapped_unit"] = dict(cells=256, lines=16, rows=16, tok_s=VER["D16"]["tok_s_per_unit"], products_per_slot=32, weight_stream_TB_s=VER["D16"]["tok_s_per_unit"] * STREAM / 1e12, gate_nodes=512, gate_node_rate_Gbit_s=FS / 8 / 1e9, gate_data_Tbit_s=512 * FS / 8 / 1e12,
                           time_a_weight_stays_ps=8 * SLOT * 1e12, S_gate_J_per_token=CEL * 2 * 0.5 * E_SG, bursts_lines=16, readers=16, readout_bits_per_product=16 * 5 / 32, launched_bits_per_product=(16 + 512 / 8) / 32,
                           note="S gates: half of the arms change at a swap (random trits)")
s = OUT["swapped_unit"]
say("swapped unit: %.2f tokens/s, %.3f TB/s of weights, %.2f Tbit/s of gate data on 512 nodes at %.2f Gbit/s, S gates %.1f uJ per token; bits per product launched %.2f, read out %.2f (Part III: 3.14 and 0.41)" % (s["tok_s"], s["weight_stream_TB_s"], s["gate_data_Tbit_s"], s["gate_node_rate_Gbit_s"], s["S_gate_J_per_token"] * 1e6, s["launched_bits_per_product"], s["readout_bits_per_product"]))

# ------------------------------------------------------------------------------------------------ 3e. in between
ib = []
for k in ("4k", "32k"):
    rest = STATE + KVB * CTX[k] + KVB
    for nB in (1, 2, 4, 8, 16, 64, 256):
        t = 3e12 / (STREAM / nB + rest)
        ib.append(dict(context=k, tokens_per_loading=nB, traffic_GB_per_token=(STREAM / nB + rest) / 1e9, tok_s_all_streams_3TBs=t, tok_s_per_stream=t / nB, share_of_resident_bound=t / (3e12 / rest), units_D16=math.ceil(t / VER["D16"]["tok_s_per_unit"]),
                       sheet_mm2=math.ceil(t / VER["D16"]["tok_s_per_unit"]) * 256 * cell_gap * 100, KV_and_state_held_GB=nB * (KVB * CTX[k] + STATE / 2) / 1e9, a_weight_stays_ns=8 * nB * SLOT * 1e9))
OUT["in_between_reuse"] = dict(rows=ib, note="tokens per loading: sequences served at once, or neighbouring tokens of one prompt, or the positions of one pass of the multi-token head (4)")
pr = []
for f_ in (0, 0.25, 0.5, 0.75, 1.0):
    rest = STATE + KVB * CTX["32k"] + KVB
    t = 3e12 / (STREAM * (1 - f_) + rest)
    pr.append(dict(share_resident=f_, cm2_with_200nm_between_arms=f_ * CEL * cell_gap, traffic_GB_32k=(STREAM * (1 - f_) + rest) / 1e9, tok_s_3TBs_32k=t))
OUT["in_between_partly_resident"] = pr
for r in ib:
    if r["context"] == "32k":
        say("in between, 32 k, 3 TB/s: %4d tokens per loading: %.2f GB per token, %5.0f tokens/s in all (%.0f %% of resident), %5.0f per stream, %2d units, %.4f mm2, caches %.0f GB" % (r["tokens_per_loading"], r["traffic_GB_per_token"], r["tok_s_all_streams_3TBs"], 100 * r["share_of_resident_bound"], r["tok_s_per_stream"], r["units_D16"], r["sheet_mm2"], r["KV_and_state_held_GB"]))
hold = []
for tau in (1e-3, 1e-2, 6.4e-2, 1, 60, 3600):
    hold.append(dict(hold_time_s=tau, refresh_GB_per_s=STREAM / tau / 1e9, over_the_traffic_saved_at_1219_tok_s=STREAM / tau / (STREAM * 1219)))
OUT["refresh_of_held_weights"] = dict(rows=hold, note="a held level that fades has to be written again from a memory; at 1,219 tokens/s the held weights save 6.9 TB/s of traffic")
say("refresh: " + "; ".join("%g s: %.3g GB/s" % (h["hold_time_s"], h["refresh_GB_per_s"]) for h in hold))

# ------------------------------------------------------------------------------------------------ KV cache on units
kv = []
for k, T in CTX.items():
    for form, cells in (("8 bits in 6 trits", 6), ("4 bits in 3 trits", 3), ("one cell, 16 held levels", 1)):
        reads = W["input_data"]["rows"][list(CTX).index(k)]["attention_products_G"] * 1e9 * 8 * cells / 16
        kv.append(dict(context=k, form=form, cells_G=16 * 2048 * T * cells / 1e9, area_cm2=16 * 2048 * T * cells * cell_gap, reads_per_token=reads, over_the_reads_of_the_weights=reads / VER["D16"]["reads_per_token"]))
OUT["KV_on_units"] = dict(rows=kv, traffic_bits_saved_per_cell=dict(weight=28 * 8 / 128, KV_FP16_in_6_trits=16 / 6, KV_4_bit_in_3_trits=4 / 3), note="rows of 16, 8-bit queries and attention weights in 8 slots; the softmax and the sums stay with the host")
for r in kv:
    say("KV on units %-5s %-26s: %.2f G cells, %.0f cm2, reads %.3g per token (%.1f times the weights')" % (r["context"], r["form"], r["cells_G"], r["area_cm2"], r["reads_per_token"], r["over_the_reads_of_the_weights"]))

# ------------------------------------------------------------------------------------------------ 4. tiers
g, a_, lm = W["cells_per_block"]["GDN_block"], W["cells_per_block"]["attention_block"], W["cells_per_block"]["LM_head"]
tier = dict(one_block_per_tier=True, tiers_for_blocks=64, tiers_for_LM_head=math.ceil(lm / g), cells_per_tier=dict(GDN=g, attention=a_), cm2_per_tier=dict(sheet=g * cell_sheet, with_200nm_between_arms=g * cell_gap, with_200nm_both_ways=g * cell_gap2),
            side_mm=math.sqrt(g * cell_gap * 100), readers_per_tier_K16=g / 16, burst_switches_per_tier_16_rows=g / 16)
v_S = dict(in_8bit=5120 * 2, out_16bit=5120 * 2); v_E = dict(out_16bit=16384 + 2 * 17408, in_8bit=6144 + 17408)
bits_tier = (v_S["in_8bit"] + v_E["in_8bit"]) * 8 + (v_S["out_16bit"] + v_E["out_16bit"]) * 16
hop = 5120 * 16
tier["values_over_the_two_edges_GDN_block"] = dict(edge_S=v_S, edge_E=v_E, bits_per_token=bits_tier)
tier["between_tiers"] = dict(values_per_hop=5120, hops=64, MB_per_token_16bit=64 * hop / 8e6)
tier["all_outputs_MB_per_token_16bit"] = W["totals"]["output_values"] * 2 / 1e6
side = tier["side_mm"]
tier["line_loss_across_a_tier_dB"] = [x * side for x in LINE_LOSS]
tier["longest_line_for_1_dB_mm"] = [1 / x for x in LINE_LOSS]
tier["rows_a_1_dB_line_may_pass"] = [1 / x * 1000 / (AL + GAP) for x in LINE_LOSS]
tier["cells_a_1_dB_strip_may_hold"] = [1 / x * 1000 / (2 * (AW + GAP)) for x in LINE_LOSS]
v_sig = 1.5e8
tier["flight_across_ps"] = side * 1e-3 / v_sig * 1e12
tier["flight_per_token_ns"] = STEPS * side * 1e-3 / v_sig * 1e9
INP["speed_on_a_wire"] = dict(value=v_sig, unit="m/s", source="assumption of this lane: half the speed of light")
tier["heat"] = []
for nm, e in (("arms' clock alone, D16, 0.85 ps", VER["D16"]["friction"]["0.85"]["clock_J_per_token_one_slot_per_read"]), ("reads with the stage, D4, 0.85 ps, lower end", VER["D4"]["friction"]["0.85"]["reads_J_per_token_stage"][0]), ("reads with the stage, D16, 0.85 ps, lower end", VER["D16"]["friction"]["0.85"]["reads_J_per_token_stage"][0]),
              ("comparators alone, D16", VER["D16"]["comparators_only_J_per_token"])):
    P = e * 1219
    tier["heat"].append(dict(what=nm, J_per_token=e, W_at_1219_tok_s=P, W_per_cm2_flat=P / (CEL * cell_gap), W_per_cm2_stack=P / (g * cell_gap), rise_K_flat=P / (CEL * cell_gap) * RTH, rise_K_stack=P / (g * cell_gap) * RTH))
OUT["tiers"] = tier
say("\ntiers: %d + %d for the LM head; %.1f M cells, %.2f cm2 (side %.1f mm); between tiers %.2f MB per token, all outputs %.1f MB; line loss across a tier %.0f to %.0f dB; a line of 1 dB passes %.0f to %.0f rows" % (
    64, tier["tiers_for_LM_head"], g / 1e6, tier["cm2_per_tier"]["with_200nm_between_arms"], side, tier["between_tiers"]["MB_per_token_16bit"], tier["all_outputs_MB_per_token_16bit"], *tier["line_loss_across_a_tier_dB"], tier["rows_a_1_dB_line_may_pass"][1], tier["rows_a_1_dB_line_may_pass"][0]))
say("flight across a tier %.0f ps, per token %.0f ns" % (tier["flight_across_ps"], tier["flight_per_token_ns"]))
for h in tier["heat"]:
    say("heat at 1,219 tokens/s: %-46s %.4g W; flat %.3g W/cm2 (%.2g K), stack %.3g W/cm2 (%.2g K of the 55 K budget, before the stack's own resistance)" % (h["what"], h["W_at_1219_tok_s"], h["W_per_cm2_flat"], h["rise_K_flat"], h["W_per_cm2_stack"], h["rise_K_stack"]))

# lines over the edges, at the array's own pace and at the pace of a token rate
steps_edge = [("x to q, k, v, gate (S)", 5120 * 8), ("q, k, v, gate out (E)", 16384 * 16), ("y to ssm_out (E)", 6144 * 8), ("ssm_out out (S)", 5120 * 16), ("z to FFN gate, up (S)", 5120 * 8), ("FFN gate, up out (E)", 34816 * 16), ("u to FFN down (E)", 17408 * 8), ("FFN down out (S)", 5120 * 16)]
big = max(b for _, b in steps_edge)
tier["edge_lines"] = dict(largest_transfer_bits=big, what="FFN gate and up, 34,816 sums of 16 bits over one edge", lines_at_69_Gbit_s_in_8_slots=big / (8 * SLOT) / FS, rate_Tbit_s_in_8_slots=big / (8 * SLOT) / 1e12,
                          time_per_matrix_step_at_1219_tok_s_us=1e6 / 1219 / STEPS, lines_at_69_Gbit_s_at_1219_tok_s=big * STEPS * 1219 / FS, lines_at_1_Gbit_s_at_1219_tok_s=big * STEPS * 1219 / 1e9, steps_bits=dict(steps_edge))
say("edge lines: largest transfer %d bits; in 8 slots %.0f lines at 69 Gbit/s; at 1,219 tokens/s %.1f us per matrix step, %.1f lines at 69 Gbit/s or %.0f at 1 Gbit/s" % (big, tier["edge_lines"]["lines_at_69_Gbit_s_in_8_slots"], tier["edge_lines"]["time_per_matrix_step_at_1219_tok_s_us"], tier["edge_lines"]["lines_at_69_Gbit_s_at_1219_tok_s"], tier["edge_lines"]["lines_at_1_Gbit_s_at_1219_tok_s"]))
# two orders of the tiers
pair = dict(out_steps_cells_GDN=16384 * 5120 + 2 * 17408 * 5120, back_steps_cells_GDN=5120 * 6144 + 5120 * 17408)
pair["cm2_out"] = pair["out_steps_cells_GDN"] * cell_gap; pair["cm2_back"] = pair["back_steps_cells_GDN"] * cell_gap
tier["one_direction_per_tier"] = dict(pair, tiers=128 + 2 * math.ceil(lm / (2 * pair["out_steps_cells_GDN"])), note="every block has four matrix steps that go out, back, out, back; with one direction per tier a block takes two tiers of unequal size")
say("one direction per tier: out steps %.1f M cells (%.2f cm2), back steps %.1f M cells (%.2f cm2)" % (pair["out_steps_cells_GDN"] / 1e6, pair["cm2_out"], pair["back_steps_cells_GDN"] / 1e6, pair["cm2_back"]))
# memory in the stack
DENS = inp("DRAM_density", 0.315, "Gbit per mm2", "the cloud record's note on a published die (Semiconductor Engineering, 22 July 2021, after TechInsights); not checked here, no network")
mem = {}
for k, T in CTX.items():
    b = 2048 * 2 * T
    mem[k] = dict(KV_per_attention_block_MB=b / 1e6, mm2=b * 8 / (DENS * 1e9), share_of_a_tier=b * 8 / (DENS * 1e9) / (g * cell_gap * 100), bandwidth_beside_each_attention_block_TB_s_at_1219=KVB * T * 1219 / 1e12)
tier["memory_in_the_stack"] = dict(KV=mem, state_per_GDN_block_MB=STATE / 2 / 48 / 1e6, flow_over_the_tiers_GB_per_token_32k=(STATE + KVB * 32768) / 1e9, over_the_activations=(STATE + KVB * 32768) / (64 * 5120 * 2),
                                   weights_die_mm2=STREAM * 8 / (DENS * 1e9), note="a cache beside each attention block keeps the traffic inside a tier, but one token uses the 16 caches one after another, so each of them needs the whole bandwidth")
say("memory in the stack: KV per attention block %.0f MB at 32 k (%.1f mm2, %.1f %% of a tier), %.0f MB at 262 k (%.1f mm2); state per GDN block %.2f MB; caches and state are %.0f times what climbs from tier to tier; weights %.0f mm2 of memory" % (
    mem["32k"]["KV_per_attention_block_MB"], mem["32k"]["mm2"], 100 * mem["32k"]["share_of_a_tier"], mem["262k"]["KV_per_attention_block_MB"], mem["262k"]["mm2"], tier["memory_in_the_stack"]["state_per_GDN_block_MB"], tier["memory_in_the_stack"]["over_the_activations"], tier["memory_in_the_stack"]["weights_die_mm2"]))

# ------------------------------------------------------------------------------------------------ prompts, multi-token head, bound against measured
blk = W["totals"]["ternary_macs_in_the_64_blocks"]
OUT["prompt"] = dict(products_per_prompt_token=blk, units_for_3000_tok_s=math.ceil(3000 * blk / (32 * FS)), units_for_4300_tok_s=math.ceil(4300 * blk / (32 * FS)), weights_GB_per_token_at_2048_per_loading=STREAM / 2048 / 1e9,
                     published_prefill_tok_s=dict(lowest_H200_PTQ1_0=2962, highest_RTX_PRO_6000_PTQ1_0=4283), source="whitepaper, p. 5, Table 5",
                     note="the tokens of a prompt share one loading of the weights, so swapped weights lose nothing there; no output head for a prompt token but the last")
say("prompt: %d to %d units keep up with 3,000 to 4,300 tokens/s; weights %.1f MB per token when 2,048 tokens share a loading" % (OUT["prompt"]["units_for_3000_tok_s"], OUT["prompt"]["units_for_4300_tok_s"], STREAM / 2048 / 1e6))
r32 = STATE + KVB * CTX["32k"] + KVB
OUT["multi_token_head"] = dict(measured_ratio=[1.53, 1.84], swapped_tok_s_3TBs_32k=[3e12 / (STREAM + r32) * f for f in (1.53, 1.84)], resident_tok_s_3TBs_32k=[3e12 / r32 * f for f in (1.53, 1.84)],
                               note="if the tokens kept per pass equal the measured gain in speed (inferred; the share of kept guesses is not stated); weights, caches and state are read once per pass of four positions; the products per kept token rise by 2.2 to 2.6")
BH = inp("H100_memory_bandwidth", 3.35e12, "byte/s", "Part III, Section 3.3 (external there)")
OUT["bound_against_measured"] = dict(H100_bound_tok_s=BH / (STREAM + STATE), H100_measured_plain=186, share=186 / (BH / (STREAM + STATE)), note="short context; the units' tokens per second in this file are bounds of the same kind, not measured rates")
say("multi-token head: swapped %.0f to %.0f, resident %.0f to %.0f tokens/s; H100: 186 measured of a bound of %.0f (%.0f %%)" % (*OUT["multi_token_head"]["swapped_tok_s_3TBs_32k"], *OUT["multi_token_head"]["resident_tok_s_3TBs_32k"], BH / (STREAM + STATE), 100 * OUT["bound_against_measured"]["share"]))

# ------------------------------------------------------------------------------------------------ what is left for the electronics, per activation block of 32
el = []
for n in ("D1", "D2", "D4", "D8", "D16", "D32", "A2"):
    v = VER[n]
    reads = 32 // v["K"] * v["slots_per_activation"]
    b_bin = math.ceil(math.log2(v["levels"])) * reads
    b_flash = (v["levels"] - 1) * reads
    el.append(dict(version=n, reads=reads, bits_from_a_converter_with_binary_output=b_bin, full_adders=b_bin - 13, over_direct=(b_bin - 13) / 243, bits_from_a_flash_reader=b_flash))
OUT["left_for_the_electronics_per_block_of_32"] = dict(rows=el, direct=dict(bits=256, full_adders=243, part_III_netlist=248), rule="a full adder takes one bit away: adders = bits that arrive - 13 bits of the sum (Part III's block sum has 13 bits)",
                                                       note="with the sign input and the parity a flash reader has K thresholds, so it hands over one bit per bit product: 256 per block, as many as the select stage of a direct adder tree")
for e in el:
    say("left for the electronics, block of 32: %-4s %3d reads, %3d bits, %3d adders (%.0f %% of a direct tree), flash reader %d bits" % (e["version"], e["reads"], e["bits_from_a_converter_with_binary_output"], e["full_adders"], 100 * e["over_direct"], e["bits_from_a_flash_reader"]))

# ------------------------------------------------------------------------------------------------ energy per token at 32 k, summed
su = []
for w_ in ("resident", "swapped"):
    mj = (r32 + (STREAM if w_ == "swapped" else 0)) * 8 * E_BIT
    for n in ("D1", "D4", "D8", "D16"):
        for ps in ("0.85", "0.40"):
            f = VER[n]["friction"][ps]
            gates = OUT["swapped_unit"]["S_gate_J_per_token"] if w_ == "swapped" else 0
            su.append(dict(weights=w_, version=n, friction_ps=float(ps), memory_J=mj, ideal_reader_J=mj + f["clock_J_per_token_one_slot_per_read"] + gates, comparators_only_J=mj + f["clock_J_per_token_one_slot_per_read"] + gates + VER[n]["comparators_only_J_per_token"],
                           stage_J=[mj + gates + f["clock_J_per_token_published"][i] + f["reads_J_per_token_stage"][i] for i in (0, 1)]))
OUT["energy_per_token_32k"] = dict(rows=su, against=dict(graphics_card_J=E_GPU, what="RTX 5090, whole board, the model of September, plain decoding"), not_priced="host (Hadamard, norms, attention, recurrence, sums), 1-THz source and its losses, burst switches, lines, amplifier in 'comparators only', holding of the weights")
for r in su:
    say("energy per token at 32 k: %-8s %-3s %.2f ps: ideal reader %.3f J, comparators only %.3f J, Part VII's stage %.2f to %.2f J (graphics card 1.95 J)" % (r["weights"], r["version"], r["friction_ps"], r["ideal_reader_J"], r["comparators_only_J"], *r["stage_J"]))

# ------------------------------------------------------------------------------------------------ 5. comparison
rows = []
rest32 = STATE + KVB * CTX["32k"] + KVB
P3 = LANE
rows.append(dict(machine="Part III: 7 lanes, 3 TB/s, weights streamed", label="external (Part III, Tables T5 and T6)", tok_s="529 (weights alone); 369 with the state and the KV cache at 32 k (this lane's arithmetic)", memory_GB_per_token_32k=(STREAM + rest32) / 1e9, area="1.65 to 1.71 mm2 of cells",
                 arithmetic_J_per_token="0.0009 to 0.0020", memory_J_per_token_32k=(STREAM + rest32) * 8 * E_BIT, note="cells with gain that nobody has built; interfaces and clock not priced"))
for n in ("D1", "D4", "D16", "A2", "A8"):
    for w_ in ("resident", "swapped"):
        v = VER[n]
        t = 3e12 / (rest32 + (STREAM if w_ == "swapped" else 0))
        rows.append(dict(machine="this Part, %s, %s" % (n, w_), label="design arithmetic (one program)", tok_s=t, memory_GB_per_token_32k=(rest32 + (STREAM if w_ == "swapped" else 0)) / 1e9, memory_J_per_token_32k=(rest32 + (STREAM if w_ == "swapped" else 0)) * 8 * E_BIT,
                         area_cm2=(CEL * cell_gap if w_ == "resident" else math.ceil(t / v["tok_s_per_unit"]) * 256 * cell_gap), units=(CEL / 256 if w_ == "resident" else math.ceil(t / v["tok_s_per_unit"])), readers=(v["rows"] if w_ == "resident" else math.ceil(t / v["tok_s_per_unit"]) * v["readers_per_unit"]),
                         clock_J_per_token={p: v["friction"][p]["clock_J_per_token_one_slot_per_read"] for p in ("0.85", "0.40")}, reads_J_per_token_stage={p: v["friction"][p]["reads_J_per_token_stage"] for p in ("0.85", "0.40")}, comparators_only_J=v.get("comparators_only_J_per_token")))
for n, g_ in GPU.items():
    rows.append(dict(machine=n, label="published work (whitepaper, p. 5 and p. 7)", tok_s=g_))
OUT["comparison"] = rows
OUT["A8_uniform_inputs"] = {ps: {k: 10 * math.log10((2 / 3) * (1 / 3) / sg ** 2) for k, sg in (("cold arms", DN["sigma"][ps]["cold_sizes"]), ("hot arms", RD.SIGMA_HOT[ps]))} for ps in ("0.85", "0.40")}
OUT["graphics_card_energy_if_power_is_the_same"] = dict(board_W=E_GPU * 129.9, plain_J=E_GPU * 129.9 / 163, with_multi_token_head_J=E_GPU * 129.9 / 312, label="inferred: Part III's 1.95 J at 129.9 tokens/s (September's model), the whitepaper's rates of 163 (p. 5) and 312 tokens/s (p. 7, kernels in testing)")
say("A8, uniform inputs, dB:", OUT["A8_uniform_inputs"]); say("graphics card if its power is the same:", OUT["graphics_card_energy_if_power_is_the_same"])
OUT["inputs"] = INP
json.dump(OUT, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
