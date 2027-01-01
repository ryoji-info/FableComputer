# -*- coding: utf-8 -*-
"""work8.py: what one token of Ternary Bonsai 2.5 27B asks (lane arch, PLAN8.md, Section 6, point 1).
Own program; numpy not needed.  Label: design arithmetic (one program) on external facts; every input names its source.
usage: PY_VENV -B -X utf8 work8.py out\\work8.json"""
import json
import math
import os
import re
import sys
import time

P3TXT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "part6", "sources", "parts", "Fable-Computer-Part-III.txt")
P3OUT = os.path.join((os.environ.get("TERNARY") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-ternary")), "digital_lane_bonsai.out")
R = {"made_by": "lane arch, work8.py", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "label": "design arithmetic (one program) on external facts"}

# ---------------------------------------------------------------- the matrices (Part III, Table T4 and Table T3: external there)
D, F, V = 5120, 17408, 248320
M = [("GDN attn_qkv", 10240, D, 48, "x"), ("GDN attn_gate", 6144, D, 48, "x"), ("GDN ssm_out", D, 6144, 48, "y"),
     ("Attention q + gate", 12288, D, 16, "x"), ("Attention k", 1024, D, 16, "x"), ("Attention v", 1024, D, 16, "x"), ("Attention o", D, 6144, 16, "y"),
     ("FFN gate", F, D, 64, "z"), ("FFN up", F, D, 64, "z"), ("FFN down", D, F, 64, "u"), ("LM head", V, D, 1, "h")]
rows = []
for name, no, ni, c, src in M:
    rows.append(dict(matrix=name, outputs=no, inputs=ni, per_token=c, macs=no * ni * c, cells_of_one_matrix=no * ni, input_vector=src))
macs = sum(r["macs"] for r in rows)
blocks = sum(r["macs"] for r in rows if r["matrix"] != "LM head")
ins = sum(r["inputs"] * r["per_token"] for r in rows)
outs = sum(r["outputs"] * r["per_token"] for r in rows)
distinct = 48 * (D + 6144) + 16 * (D + 6144) + 64 * (D + F) + D
R["matrices"] = rows
R["totals"] = dict(ternary_macs_per_token=macs, ternary_macs_in_the_64_blocks=blocks, ternary_macs_LM_head=V * D, weight_groups_of_128=macs // 128, activation_blocks_times_rows=macs // 32,
                   input_values_per_matrix_use=ins, input_values_distinct=distinct, output_values=outs, matrix_steps_one_after_another=4 * 64 + 1)
gdn_block = 10240 * D + 6144 * D + D * 6144 + 3 * F * D
att_block = 12288 * D + 2 * 1024 * D + D * 6144 + 3 * F * D
R["cells_per_block"] = dict(GDN_block=gdn_block, attention_block=att_block, mean=blocks / 64, LM_head=V * D, LM_head_in_blocks=V * D / (blocks / 64))

# ---------------------------------------------------------------- checks against Part III's text and program
txt = open(P3TXT, encoding="utf-8").read().replace("\u00a0", " ")          # the text has non-breaking spaces in its tables
out = open(P3OUT, encoding="utf-8").read()
chk = []


def check(name, ok, detail):
    chk.append(dict(name=name, passed=bool(ok), detail=detail))
    print(("ok     " if ok else "FAILED ") + name + " | " + detail)


t4 = {}
for line in txt.splitlines():
    p = [x.strip() for x in line.split("|")]
    if len(p) == 4 and re.fullmatch(r"[\d,]+ × [\d,]+", p[1]) and re.fullmatch(r"[\d,]+", p[3]):
        a, b = [int(x.replace(",", "")) for x in p[1].split("×")]
        t4[p[0]] = (a, b, int(p[2]), int(p[3].replace(",", "")))
same = all(t4.get(r["matrix"], None) == (r["outputs"], r["inputs"], r["per_token"], r["macs"]) for r in rows)
check("Part III, Table T4: 11 matrices, shapes, counts and products", same and len(t4) == 11, "%d rows read from the text, all equal: %s" % (len(t4), same))
check("ternary products per token", "25,598,361,600" in out and macs == 25598361600, "%d; Part III prints 25,598,361,600" % macs)
tern_all = blocks + 2 * V * D
check("ternary weights with the embedding table", "26,869,760,000" in out and tern_all == 26869760000, "%d; Part III: 26,869,760,000 = (PQ2_0 - PTQ1_0 file bytes) / 6 * 128" % tern_all)
check("weight groups and block sums", macs // 128 == 199987200 and macs // 32 == 799948800, "%d and %d (Part III: 199,987,200 and 799,948,800)" % (macs // 128, macs // 32))
stream = 5946648928 - V * D * 28 / 128 + D * 28 / 128
dense = macs * 28 / 128
check("weights streamed per token", abs(stream / 1e9 - 5.669) < 5e-4, "%.4f GB (Part III 5.669); the ternary weights alone at 28 bytes per 128: %.4f GB; the rest, %.1f MB, is higher precision and file overhead" % (stream / 1e9, dense / 1e9, (stream - dense) / 1e6))
gdn_rw = 2 * (48 * 48 * 128 * 128 * 4 + 48 * 10240 * 3 * 4)
check("GDN state, read and written per token", abs(gdn_rw / 1e6 - 314) < 1, "%.1f MB (Part III 314 MB)" % (gdn_rw / 1e6))
kv_tok = 16 * 2 * 4 * 256 * 2
check("KV cache at 32 k in FP16", abs(kv_tok * 32768 / 1e9 - 2.147) < 1e-3, "%d bytes per token of context, %.3f GB at 32,768 tokens (Part III 2.147)" % (kv_tok, kv_tok * 32768 / 1e9))
att = lambda T: 2 * 24 * 256 * T * 16
check("attention products at 4 k", abs(att(4096) / 1e9 - 0.81) < 0.01, "%.3f G (Part III 0.81 G)" % (att(4096) / 1e9))
fw = (10 * distinct, 10 * ins)
check("Hadamard additions", abs(fw[0] / 1e6 - 21.7) < 0.06 and abs(fw[1] / 1e6 - 29.1) < 0.06, "%.2f to %.2f M per token = 10 per value, for %d distinct or %d values (Part III 21.7 to 29.1 M)" % (fw[0] / 1e6, fw[1] / 1e6, distinct, ins))
# the whitepaper's own numbers (page 3, Table 1; page 8, note on bits per weight)
lang = blocks + 26.2e6
check("whitepaper p. 3: 24.35 B in 64 blocks, 2.54 B embedding and LM head", abs(lang / 1e9 - 24.35) < 0.01 and abs(2 * V * D / 1e9 - 2.54) < 0.005,
      "shapes of Bonsai 2 give %.3f B (with Part III's 26.2 M of higher precision) and %.3f B" % (lang / 1e9, 2 * V * D / 1e9))
check("whitepaper p. 8: 1.76 bits = file over 26.9 B parameters", abs(5.93e9 * 8 / 26.9e9 - 1.76) < 0.005, "5.93 GB * 8 / 26.9e9 = %.3f; here %.3f B parameters" % (5.93 * 8 / 26.9, (lang + 2 * V * D) / 1e9))
R["checks"] = chk

# ---------------------------------------------------------------- the input data per token
CTX = {"4k": 4096, "32k": 32768, "262k": 262144}
data = []
for k, T in CTX.items():
    data.append(dict(context=k, tokens=T, prompt_as_token_numbers_kB=T * math.log2(V) / 8e3, KV_cache_GB_FP16=kv_tok * T / 1e9, GDN_state_read_and_written_GB=gdn_rw / 1e9, weights_GB=stream / 1e9,
                     activations_into_the_matrices_MB=ins / 1e6, activations_distinct_MB=distinct / 1e6, outputs_16_bit_MB=outs * 2 / 1e6,
                     traffic_streamed_GB=(stream + gdn_rw + kv_tok * T + kv_tok) / 1e9, traffic_resident_GB=(gdn_rw + kv_tok * T + kv_tok) / 1e9,
                     share_removed=stream / (stream + gdn_rw + kv_tok * T + kv_tok), attention_products_G=att(T) / 1e9, attention_over_ternary=att(T) / macs))
R["input_data"] = dict(rows=data, KV_bytes_per_token_of_context=kv_tok, KV_values_per_token=16 * 2 * 1024,
                       note="KV cache in FP16 is Part III's assumption; the whitepaper (p. 8) names caches below 4 bits as a next step and does not say which precision its runs used")
for d in data:
    print("%-5s KV %.3f GB, streamed %.3f GB, resident %.3f GB, share removed %.0f %%, attention %.2f G products (%.2f of the ternary ones), prompt %.1f kB" % (
        d["context"], d["KV_cache_GB_FP16"], d["traffic_streamed_GB"], d["traffic_resident_GB"], 100 * d["share_removed"], d["attention_products_G"], d["attention_over_ternary"], d["prompt_as_token_numbers_kB"]))

# ---------------------------------------------------------------- cached keys and values in the gates
kv = []
_S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_numbers8.json"), encoding="utf-8"))["sigma"]
SIG = {"0.85": (_S["0.85"]["cold_burst_on"], 0.5 / 24), "0.40": (_S["0.40"]["cold_burst_on"], 0.5 / 16)}           # noise of one cell in steps: lane design, predictions8.json (cold); Part VII 11.3 (hot)
for ps, (sc, sh) in SIG.items():
    for nm, s in (("cold arms", sc), ("hot arms", sh)):
        # levels of a held value spread evenly over -1 ... +1 step, told apart one by one with F = 5 (6e-7) in a single read of a single cell, ideal reader
        kv.append(dict(friction_ps=float(ps), arms=nm, noise_steps=s, levels_apart_at_F5_one_cell=2 / (10 * s) + 1, bits=math.log2(2 / (10 * s) + 1)))
forms = [("8-bit value as 8 binary cells (one bit each)", 8, 2), ("8-bit value as 6 trits (3^5 = 243 is below 256)", 6, 3), ("4-bit value as 4 binary cells", 4, 2), ("4-bit value as 3 trits (27 levels)", 3, 3),
         ("one cell with 16 held levels (4 bits)", 1, 16), ("one cell with 256 held levels (8 bits)", 1, 256)]
kvc = []
for nm, cells, lev in forms:
    kvc.append(dict(form=nm, cells_per_value=cells, held_levels_per_cell=lev, cells_G={k: 16 * 2 * 1024 * T * cells / 1e9 for k, T in CTX.items()}, over_the_weights_cells={k: 16 * 2 * 1024 * T * cells / macs for k, T in CTX.items()}))
R["KV_in_the_gates"] = dict(levels_that_noise_allows=kv, forms=kvc, writes_per_new_token_values=16 * 2 * 1024, products_per_token={k: att(T) for k, T in CTX.items()},
                            query_heads_per_KV_head=24 // 4,
                            note="Keys: a cached key is a row of 256 cells with the query on the clock lines, one output per cached token. Values: one clock line per cached token carries its attention weight, 256 outputs per head. "
                                 "Six query heads share one key-value head, so the same cells are read six times or are held six times.")
for r in kvc:
    print("%-52s cells G: " % r["form"] + ", ".join("%s %.2f (%.2f of the weights')" % (k, r["cells_G"][k], r["over_the_weights_cells"][k]) for k in CTX))
for r in kv:
    print("%.2f ps %-9s: %.0f levels (%.1f bits) can be told apart in one cell and one read at F = 5" % (r["friction_ps"], r["arms"], r["levels_apart_at_F5_one_cell"], r["bits"]))

# ---------------------------------------------------------------- what stays with a host
R["host_per_token"] = dict(hadamard_additions_M=[fw[0] / 1e6, fw[1] / 1e6], values_to_quantise=distinct, block_maxima_of_32=distinct // 32, GDN_recurrence_products_M=151,
                           GDN_state_values_M=48 * 48 * 128 * 128 / 1e6, attention_products_G={k: att(T) / 1e9 for k, T in CTX.items()}, KV_values_written=16 * 2 * 1024,
                           group_scale_products_if_scaled_per_group_and_block=macs // 32, softmax_over=V,
                           source="Part III, Section 4.1 and digital_lane_bonsai.out, section 5 (21.7 to 29.1 M additions, 151 M products of the recurrence, 0.81 G at 4 k)")
# Hadamard on units: the matrix has only +1 and -1
R["hadamard_on_units"] = dict(products_per_token_G=distinct * 1024 / 1e9, over_the_ternary=distinct * 1024 / macs, cells_of_one_1024_square=1024 * 1024,
                              note="A Hadamard matrix is a held matrix of +1 and -1, so units could apply it, but with 1,024 products per value in place of 10 additions, and its result needs more than 8 bits before it is quantised again. It stays with the host.")
print("Hadamard on units: %.2f G products per token (%.0f %% of the ternary ones) in place of %.1f M additions" % (distinct * 1024 / 1e9, 100 * distinct * 1024 / macs, fw[0] / 1e6))

# ---------------------------------------------------------------- the multi-token head (whitepaper p. 7, Table 6)
mtp = {"H200": (194, 296, 306), "H100": (184, 282, 291), "B200": (191, 296, 309), "A100": (105, 171, 175), "RTX PRO 6000": (158, 277, 283), "RTX 5090": (174, 305, 312), "RTX 4090": (111, 204, 204)}
R["MTP"] = dict(table6_decode_tokens_per_s={k: dict(off=a, on=b, on_with_kernels_in_testing=c, ratio=b / a) for k, (a, b, c) in mtp.items()}, drafted_per_pass=3, positions_checked_per_pass=4,
                what_it_changes="one pass over the weights checks 3 drafted tokens and gives 1 more: the weights, the KV cache and the state are read once per pass, so the traffic per token falls by the tokens kept per pass (at least the measured 1.5 to 1.8); the ternary products per token rise by 4 / (tokens kept per pass)",
                not_stated="the size of the head and the share of guesses that are kept are not in the extract")
print("MTP: ratio on/off %.2f to %.2f on the NVIDIA cards of Table 6" % (min(b / a for a, b, c in mtp.values()), max(b / a for a, b, c in mtp.values())))
print("steps one after another per token: %d; cells per block %.1f M (GDN) and %.1f M (attention); LM head = %.2f blocks" % (R["totals"]["matrix_steps_one_after_another"], gdn_block / 1e6, att_block / 1e6, R["cells_per_block"]["LM_head_in_blocks"]))
print("inputs %d (distinct %d), outputs %d" % (ins, distinct, outs))
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
