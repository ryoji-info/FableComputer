# lane check, part (1a): the workload counts, from Part III's text and package output and from the whitepaper's text.
# Written before any program of lane arch was opened. numpy not needed. Run with PY_VENV -B -X utf8.
import json, re, time, hashlib, os

P3 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thirdparty", "part3_text.txt")
WP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "thirdparty", "bonsai_text", "whitepaper.txt")
OUT3 = os.path.join((os.environ.get("TERNARY") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-ternary")), "digital_lane_bonsai.out")
PRG3 = os.path.join((os.environ.get("TERNARY") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-ternary")), "digital_lane_bonsai.py")
HERE = os.path.dirname(os.path.abspath(__file__))

t3 = open(P3, encoding="utf-8").read()
wp = open(WP, encoding="utf-8").read()
o3 = open(OUT3, encoding="utf-8").read()
p3 = open(PRG3, encoding="utf-8").read()
num = lambda s: int(s.replace(",", ""))

res = {"made_by": "lane check, c1_workload.py", "time": time.strftime("%Y-%m-%d %H:%M:%S"),
       "label": "design arithmetic (a second program); inputs external (Part III) and published work (whitepaper)"}
tests = []
def test(name, ok, detail):
    tests.append({"name": name, "passed": bool(ok), "detail": detail})
    print(("pass " if ok else "FAIL ") + name + ": " + detail)

# ---- the rows of Table T4, read from the text
rows = []
for line in t3.splitlines():
    m = re.match(r"^\s*(GDN|Attention|FFN|LM)\b(.*?)\|\s*([\d,]+)\s*×\s*([\d,]+)\s*\|\s*(\d+)\s*\|\s*([\d,]+)\s*$", line)
    if m:
        rows.append(dict(name=(m.group(1) + m.group(2)).strip(), out=num(m.group(3)), inp=num(m.group(4)),
                         count=int(m.group(5)), macs=num(m.group(6))))
test("Table T4 has 11 rows", len(rows) == 11, f"{len(rows)} rows: " + "; ".join(r["name"] for r in rows))
for r in rows:
    if r["out"] * r["inp"] * r["count"] != r["macs"]:
        test("row product " + r["name"], False, str(r))
macs = sum(r["macs"] for r in rows)
macs2 = sum(r["out"] * r["inp"] * r["count"] for r in rows)
tot_text = num(re.search(r"^Total \|  \|  \| ([\d,]+)", t3, re.M).group(1))
tot_out = num(re.search(r"ternary MACs/token = ([\d,]+)", o3).group(1))
test("sum of the rows = the text's total = the listing's total", macs == macs2 == tot_text == tot_out,
     f"{macs:,} / {macs2:,} / {tot_text:,} / {tot_out:,}")

# ---- what one token asks
by = {r["name"]: r for r in rows}
D, FF, V = 5120, 17408, 248320
blocks32 = sum(r["out"] * r["count"] * (r["inp"] // 32) for r in rows)
scales128 = sum(r["out"] * r["count"] * (r["inp"] // 128) for r in rows)
assert all(r["inp"] % 128 == 0 for r in rows)
outputs = sum(r["out"] * r["count"] for r in rows)
inputs_copy = sum(r["inp"] * r["count"] for r in rows)
# different input vectors: qkv and gate of a GDN block share x; q+gate, k, v of an attention block share x; gate and up of the MLP share x
groups = [("GDN attn_qkv", "GDN attn_gate"), ("GDN ssm_out",), ("Attention q + gate", "Attention k", "Attention v"), ("Attention o",),
          ("FFN gate", "FFN up"), ("FFN down",), ("LM head",)]
inputs_diff = 0
for g in groups:
    assert len({(by[n]["inp"], by[n]["count"]) for n in g}) == 1
    inputs_diff += by[g[0]]["inp"] * by[g[0]]["count"]
steps = sum(by[g[0]]["count"] for g in groups)     # matrix steps one after another (matrices of one input together)
backbone = macs - by["LM head"]["macs"]
gdn_block = sum(by[n]["out"] * by[n]["inp"] for n in ("GDN attn_qkv", "GDN attn_gate", "GDN ssm_out"))
att_block = sum(by[n]["out"] * by[n]["inp"] for n in ("Attention q + gate", "Attention k", "Attention v", "Attention o"))
ffn_block = sum(by[n]["out"] * by[n]["inp"] for n in ("FFN gate", "FFN up", "FFN down"))
res["workload"] = dict(products=macs, block_sums_of_32=blocks32, group_scales_of_128=scales128, outputs=outputs,
                       input_values_all_copies=inputs_copy, input_values_different=inputs_diff, matrix_steps=steps,
                       backbone_products=backbone, cells_block_linear=gdn_block + ffn_block, cells_block_full_attention=att_block + ffn_block,
                       head_cells=by["LM head"]["macs"])
print(json.dumps(res["workload"], indent=1))
test("block sums and scales as in Part III", blocks32 == 799_948_800 and scales128 == 199_987_200, f"{blocks32:,}; {scales128:,}")
emb = V * D
test("weights with the embedding = Part III's 26,869,760,000", macs + emb == 26_869_760_000, f"{macs + emb:,}")

# ---- file sizes and what streams (Part III's program: PTQ1 and PQ2 bytes)
ptq1 = int(re.search(r"PTQ1, PQ2 = ([\d_]+), ([\d_]+)", p3).group(1).replace("_", ""))
pq2 = int(re.search(r"PTQ1, PQ2 = ([\d_]+), ([\d_]+)", p3).group(2).replace("_", ""))
test("(PQ2 - PTQ1)/6*128 = weights", (pq2 - ptq1) / 6 * 128 == macs + emb, f"{(pq2 - ptq1) / 6 * 128:,.0f}")
stream = ptq1 - emb * 28 / 128 + D * 28 / 128
pure = macs * 28 / 128
other = ptq1 - (macs + emb) * 28 / 128
test("stream of Part III 5.669 GB", abs(stream / 1e9 - 5.669) < 5e-4, f"{stream/1e9:.6f} GB; of it ternary weights with scales {pure/1e9:.6f} GB; other tensors and header {other/1e6:.1f} MB")
res["stream"] = dict(ptq1_bytes=ptq1, stream_GB=stream / 1e9, ternary_only_GB=pure / 1e9, other_MB=other / 1e6)

# ---- whitepaper: sizes, bits, file
m = re.search(r"([\d.]+)B language \(64 blocks\) \+ ([\d.]+)B vision tower \(27 blocks\) \+ ([\d.]+)B\s+embedding/lm-head = ([\d.]+)B total", wp)
lang, vis, eh, total = map(float, m.groups())
print("whitepaper p. 3:", lang, vis, eh, total)
res["whitepaper"] = dict(language_B=lang, vision_B=vis, embedding_head_B=eh, total_B=total)
hp = 26.2e6    # Part III, Table T3: higher-precision parameters of the language model
test("whitepaper: 64 blocks 24.35 B", abs((backbone + hp) / 1e9 - lang) < 0.006, f"backbone {backbone/1e9:.4f} B ternary + {hp/1e6:.1f} M higher precision = {(backbone+hp)/1e9:.4f} B")
test("whitepaper: embedding and head 2.54 B", abs(2 * emb / 1e9 - eh) < 0.006, f"{2*emb/1e9:.4f} B")
test("whitepaper: 26.9 B language-model parameters (p. 8)", "26.9B language-model parameters" in wp and abs((macs + emb) / 1e9 - 26.9) < 0.05, f"{(macs+emb)/1e9:.3f} B")
bits = 5.93e9 * 8 / 26.9e9
test("whitepaper: 5.93 GB is 1.76 bits per weight", abs(bits - 1.76) < 0.006, f"5.93e9*8/26.9e9 = {bits:.4f}")
res["whitepaper"]["stream_if_5_93_GB_file"] = (5.93e9 - emb * 28 / 128 + D * 28 / 128) / 1e9
print("weights streamed per token if the file of 2.5 has 5.93 GB: %.3f GB (Part III's file: %.3f)" % (res["whitepaper"]["stream_if_5_93_GB_file"], stream / 1e9))
# words that a claim of lane arch says are absent from the whitepaper
for w in ("vocab", "zero", "int8", "8-bit", "activation", "Joule", "joule", "watt", "Watt", "J per token", "energy", "power", "5120", "5,120", "17408", "17,408", "KV cache", "FP16", "10240", "sparsity", "hidden"):
    hits = [i for i in range(len(wp)) if wp.startswith(w, i)]
    if hits:
        i = hits[0]
        page = wp[:i].count("=== page")
        print(f"   whitepaper contains '{w}' {len(hits)} times, first on page {page}: ...{wp[max(0,i-60):i+60]!r}")
    else:
        print(f"   whitepaper does not contain '{w}'")

# ---- KV cache, recurrent state, attention products
att_blocks, kv_heads, q_heads, hd = 16, 4, 24, 256
ctx = {"4k": 4096, "32k": 32768, "262k": 262144}
gdn_rw = 2 * (48 * 48 * 128 * 128 * 4 + 48 * 10240 * 3 * 4)
rec_products = 48 * 48 * 128 * 128 * 4        # Part III: about 151 M FP32 products
state_values = 48 * 48 * 128 * 128
res["traffic"] = []
for name, n in ctx.items():
    kv_bytes = att_blocks * 2 * kv_heads * hd * 2 * n           # keys and values, FP16
    att = att_blocks * q_heads * hd * 2 * n                     # scores and weighted sums
    tr_s = stream + gdn_rw + kv_bytes
    tr_r = gdn_rw + kv_bytes
    res["traffic"].append(dict(context=name, tokens=n, kv_GB=kv_bytes / 1e9, state_GB=gdn_rw / 1e9, swapped_GB=tr_s / 1e9, held_GB=tr_r / 1e9,
                               share_taken_away=stream / tr_s, attention_products_G=att / 1e9,
                               tok_s_3TBs_swapped=3e12 / tr_s, tok_s_3TBs_held=3e12 / tr_r,
                               J_swapped_4pJ=tr_s * 8 * 4e-12, J_held_4pJ=tr_r * 8 * 4e-12, J_saved=stream * 8 * 4e-12,
                               prompt_bytes_18_bit=n * 18 / 8))
    r = res["traffic"][-1]
    print(f"{name}: KV {r['kv_GB']:.3f} GB, swapped {r['swapped_GB']:.3f}, held {r['held_GB']:.3f}, away {100*r['share_taken_away']:.1f} %, attention {r['attention_products_G']:.2f} G, "
          f"tok/s {r['tok_s_3TBs_swapped']:.1f} / {r['tok_s_3TBs_held']:.1f}, J {r['J_swapped_4pJ']:.3f} / {r['J_held_4pJ']:.3f}, prompt {r['prompt_bytes_18_bit']/1e3:.1f} kB")
res["state"] = dict(rw_MB=gdn_rw / 1e6, state_values_M=state_values / 1e6, recurrence_products_M=rec_products / 1e6)
print("state", res["state"], "tok/s for the weights alone at 3 TB/s:", 3e12 / stream)
test("Part III: 529 tok/s, state 314 MB, KV 2.147 GB at 32 k", abs(3e12 / stream - 529.2) < 0.1 and abs(gdn_rw / 1e6 - 314) < 0.5 and abs(res["traffic"][1]["kv_GB"] - 2.147) < 1e-3,
     f"{3e12/stream:.1f}; {gdn_rw/1e6:.1f}; {res['traffic'][1]['kv_GB']:.4f}")
# Hadamard: blocks of 1,024; fast transform additions n log2 n
def fwht(vec):  # vec = length, in blocks of 1024 (5,120 = 5 blocks; 6,144 = 6; 17,408 = 17)
    return vec * 10
once = sum(fwht(by[g[0]]["inp"]) * by[g[0]]["count"] for g in groups)
copy = sum(fwht(r["inp"]) * r["count"] for r in rows)
dense = sum(by[g[0]]["inp"] * 1024 * by[g[0]]["count"] for g in groups)
res["hadamard"] = dict(additions_M_inputs_once=once / 1e6, additions_M_every_copy=copy / 1e6, products_G_if_done_by_units=dense / 1e9)
print("Hadamard:", res["hadamard"], "(Part III: 21.7 to 29.1 M additions)")
res["tests"] = tests
res["sources"] = {k: hashlib.sha256(open(f, "rb").read()).hexdigest().upper() for k, f in dict(part3_text=P3, whitepaper=WP, part3_out=OUT3, part3_program=PRG3).items()}
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(res, open(os.path.join(HERE, "out", "c1_workload.json"), "w", encoding="utf-8"), indent=1)
print(sum(t["passed"] for t in tests), "of", len(tests), "tests passed")
