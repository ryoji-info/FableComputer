# lane check: the last numbers of arch that the other programs left out: cached keys on one held level (closed forms), cached values in trits, memory areas of the
# tiers (Table 13), lines, refresh. Inputs from arch's report; its programs had been read when this was written (10:56).
import json, math, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
K, M = A["cached_keys"], A["machine"]; T = M["tiers"]; rows = []
def cmp(what, mine, theirs, tol=0.02, absolute=None):
    ok = abs(mine - theirs) <= (absolute if absolute is not None else tol * max(abs(mine), abs(theirs)))
    rows.append(dict(what=what, mine=mine, arch=theirs, agrees=bool(ok))); print(("  ok   " if ok else "DIFFERS"), what, "%.4g" % mine, "%.4g" % theirs)
q, k = K["sizes"]["query_rms_of_full_scale"], K["sizes"]["key_rms_of_full_scale"]; D = 256
for r in K["B"]:
    s = r["noise_steps"]; sig = D * (q * k) ** 2
    if "one slot" in r["how"]: db = 10 * math.log10(sig / (D * s * s))                       # score = sum x y, noise of 256 cells
    else: db = 10 * math.log10(sig * 255 ** 2 / (sum(4 ** m for m in range(8)) * D * s * s))   # eight planes with places 2^m
    cmp(f"cached key as one level, {r['friction_ps']} ps, {r['how']}, dB", db, r["dB"], absolute=0.3)
macs = 25598361600
for r in M["KV_on_units"]["rows"]:
    n = {"4k": 4096, "32k": 32768, "262k": 262144}[r["context"]]; c = {"8 bits in 6 trits": 6, "4 bits in 3 trits": 3, "one cell, 16 held levels": 1}[r["form"]]
    values = 16 * 2 * 4 * 256 * n; prod = 2 * 24 * 256 * n * 16
    cmp(f"KV in the gates {r['context']} {r['form']}: cells, 10^9", values * c / 1e9, r["cells_G"]); cmp("   reads per token", prod * 8 * c / 16, r["reads_per_token"])
    cmp("   sheet, cm2", values * c * 2 * 0.585 * 0.886 * 1e-8, r["area_cm2"]); cmp("   times the reads of the weights", prod * 8 * c / 16 / (macs / 2), r["over_the_reads_of_the_weights"])
for n, name in ((32768, "32k"), (262144, "262k")):
    b = 2 * 4 * 256 * 2 * n; cmp(f"cache beside an attention block {name}, MB", b / 1e6, T["memory_in_the_stack"]["KV"][name]["KV_per_attention_block_MB"]); cmp("   its area at 0.315 Gbit per mm2, mm2", b * 8 / 0.315e9, T["memory_in_the_stack"]["KV"][name]["mm2"])
cmp("area of the weights as memory, mm2", 5.668531648e9 * 8 / 0.315e9, T["memory_in_the_stack"]["weights_die_mm2"])
side = T["side_mm"]; cmp("flight across a tier, ps", side * 1e-3 / 1.5e8 * 1e12, T["flight_across_ps"]); cmp("flight per token, ns", 257 * side * 1e-3 / 1.5e8 * 1e9, T["flight_per_token_ns"])
cmp("rows that a line of 1 dB passes, most", 1 / 1.1 * 1000 / 0.785, T["rows_a_1_dB_line_may_pass"][0]); cmp("the same, least", 1 / 8.6 * 1000 / 0.785, T["rows_a_1_dB_line_may_pass"][1])
cmp("lines over an edge in 8 slots at 69 Gbit/s", 2 * 17408 * 16 / (8 * 14.49e-12) / 69e9, T["edge_lines"]["lines_at_69_Gbit_s_in_8_slots"])
bits = (5120 * 2 + 6144 + 17408) * 8 + (5120 * 2 + 16384 + 2 * 17408) * 16; cmp("bits over the two edges of a tier per token", bits, T["values_over_the_two_edges_GDN_block"]["bits_per_token"])
cmp("refresh every 64 ms, GB/s", 5.668531648 / 0.064, next(r["refresh_GB_per_s"] for r in M["refresh_of_held_weights"]["rows"] if r["hold_time_s"] == 0.064))
json.dump(dict(made_by="lane check, c1_more.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (a second program)", rows=rows, agree=sum(r["agrees"] for r in rows), of=len(rows)), open(os.path.join(HERE, "out", "c1_more.json"), "w", encoding="utf-8"), indent=1)
print(sum(r["agrees"] for r in rows), "of", len(rows), "agree")
