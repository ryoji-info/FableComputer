# -*- coding: utf-8 -*-
"""t_machine8.py: the main numbers of machine8.json worked out a second time, by other steps and from typed constants (lane arch).
No import of this lane's programs.  usage: PY_VENV -B -X utf8 t_machine8.py out\\machine8.json out\\t_machine8.json"""
import json
import math
import sys

m = json.load(open(sys.argv[1], encoding="utf-8"))
res = []


def ck(name, got, want, tol=0.01):
    ok = abs(got - want) <= tol * abs(want)
    res.append(dict(name=name, passed=bool(ok), detail="file %.6g, second way %.6g" % (got, want)))
    print("ok    " if ok else "FAILED", name, "| file %.6g, second way %.6g" % (got, want))


# cells from the blocks: per block with linear attention 5120 * (10240 + 6144 + 6144 + 3 * 17408), with full attention 5120 * (12288 + 2048 + 6144 + 3 * 17408)
g = 5120 * (10240 + 6144 + 6144 + 3 * 17408)
f = 5120 * (12288 + 2048 + 6144 + 3 * 17408)
cells = 48 * g + 16 * f + 5120 * 248320
ck("cells", m["area"]["cells"], cells, 0)
# area: arms side by side, 1 cm2 = 1e8 um2
ck("sheet, cm2", m["area"]["resident_cm2"]["sheet"], cells * 0.80262 / 1e8, 1e-4)
ck("sheet with 200 nm between arms", m["area"]["resident_cm2"]["with_200nm_between_arms"], cells * 1.03662 / 1e8, 1e-4)
ck("sheet with 200 nm both ways", m["area"]["resident_cm2"]["with_200nm_both_ways"], cells * 2 * 0.785 * 0.886 / 1e8, 1e-6)
# reads: per token 8 per 16 cells = half a read per cell
ck("reads per token, rows of 16", m["versions"]["D16"]["reads_per_token"], cells / 2, 1e-9)
ck("reads per token, single cells", m["versions"]["D1"]["reads_per_token"], cells * 8, 1e-9)
ck("reads per token, A8", m["versions"]["A8"]["reads_per_token"], cells / 16, 1e-9)
# rate of a unit: 32 products per 14.49 ps
ck("tokens/s of a unit", m["versions"]["D16"]["tok_s_per_unit"], 32 / 14.4928e-12 / cells, 1e-3)
# clock energy, sign input: arms' power times burst length times slots
for ps, a, b in (("0.85", 16.7e-6, 24.9e-6), ("0.40", 23.9e-6, 44.8e-6)):
    ck("clock energy per token, sign input, %s ps" % ps, m["versions"]["D16"]["friction"][ps]["clock_J_per_token_one_slot_per_read"], cells * 8 * (a + b) * 11.59e-12, 0.012)
# traffic at 32 k: weights 28 bytes per 128 for the blocks and the head, plus what the file holds beside the ternary weights and the embedding
ternary = cells * 28 / 128
rest_of_file = 5946648928 - (cells + 248320 * 5120) * 28 / 128
w = ternary + rest_of_file + 5120 * 28 / 128
state = 2 * 48 * (48 * 128 * 128 * 4 + 10240 * 12)
kv = 16 * 2 * 1024 * 2
for k, T in (("4k", 4096), ("32k", 32768), ("262k", 262144)):
    t = next(x for x in m["traffic"] if x["context"] == k)
    ck("traffic, held, %s" % k, t["traffic_resident_GB"], (state + kv * (T + 1)) / 1e9, 1e-9)
    ck("traffic, swapped, %s" % k, t["traffic_swapped_GB"], (w + state + kv * (T + 1)) / 1e9, 1e-9)
    ck("tokens/s at 3 TB/s, held, %s" % k, t["tok_s"]["3 TB/s"]["resident"], 3e12 / (state + kv * (T + 1)), 1e-9)
t = next(x for x in m["traffic"] if x["context"] == "32k")
ck("bandwidth at which swapped weights reach 1,219 tokens/s, TB/s", t["traffic_swapped_GB"] * t["tok_s"]["3 TB/s"]["resident"] / 1e3, 3 * t["traffic_swapped_GB"] / t["traffic_resident_GB"], 1e-9)
# in between, 16 tokens
b = next(x for x in m["in_between_reuse"]["rows"] if x["context"] == "32k" and x["tokens_per_loading"] == 16)
ck("in between, 16 tokens, tokens/s", b["tok_s_all_streams_3TBs"], 3e12 / (w / 16 + state + kv * 32769), 1e-9)
# reads with the stage: rows of 4, 2 slots of 1 W
ck("reads with the stage, D4, 0.85 ps, lower end", m["versions"]["D4"]["friction"]["0.85"]["reads_J_per_token_stage"][0], cells * 2 * 2 * 14.49e-12, 1e-3)
ck("reads with the stage, D1, 0.85 ps, lower end", m["versions"]["D1"]["friction"]["0.85"]["reads_J_per_token_stage"][0], cells * 8 * 22e-12, 1e-9)
ck("comparators alone, rows of 16", m["versions"]["D16"]["comparators_only_J_per_token"], cells * 8 * 0.02 * 14.49e-12, 1e-9)
ck("break-even of a read of 16, pJ", m["versions"]["D16"]["break_even_J_per_read"] * 1e12, w * 8 * 4 / (cells / 2), 1e-9)
# slots per read, rows of 16, 0.85 ps, 0.5 fF: from the strip voltage of one arm, by hand
lev = 68.6 * 0.1865 * (1 - 0.18 / (1 + 0.5 / 5.968)) / 6.468
srx = 0.75 * 10 ** (9.25 / 20) / math.sqrt(2) / lev
ck("slots of a read of 16, 0.85 ps, 0.5 fF", m["slots_per_read_against_load"]["value"]["D16"]["0.85"]["0.5 fF"], math.ceil((srx ** 2 + (4 * 0.5 / 24) ** 2) * 4.1035 ** 2), 0)
# tiers
ck("cells of a tier", m["tiers"]["cells_per_tier"]["GDN"], g, 0)
ck("side of a tier, mm", m["tiers"]["side_mm"], math.sqrt(g * 1.03662e-6), 1e-4)
ck("climbing per token, MB", m["tiers"]["between_tiers"]["MB_per_token_16bit"], 64 * 5120 * 2 / 1e6, 1e-9)
ck("lines over an edge in 8 slots", m["tiers"]["edge_lines"]["lines_at_69_Gbit_s_in_8_slots"], 34816 * 16 / 8, 0.001)
ck("prompt: units for 3,000 tokens/s", m["prompt"]["units_for_3000_tok_s"], math.ceil(3000 * (cells - 5120 * 248320) / (32 * 69e9)), 0)
n = sum(r["passed"] for r in res)
print("%d of %d passed" % (n, len(res)))
json.dump(dict(made_by="lane arch, t_machine8.py", passed=n, checks=len(res), tests=res), open(sys.argv[2], "w", encoding="utf-8"), indent=1)
