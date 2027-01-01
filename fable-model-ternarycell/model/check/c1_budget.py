# lane check, part (1c): the budgets of lane arch again, from the sources, with closed forms of my own.
# Sources: Part III (Tables T4 to T6, Sections 4.5, 4.6, 5.1), Part VII (Sections 3.1 to 3.5, 9.5, 11; Table 15, 16) and its physics report
# (part7\model3\physics\REPORT.md, P3 and P4 tables), the whitepaper (pp. 5 to 8). Written before any program of lane arch was opened;
# the numbers of lane arch are read from result_arch.json only, to be compared.
import json, math, os, time
from statistics import NormalDist
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
W = json.load(open(os.path.join(HERE, "out", "c1_workload.json"), encoding="utf-8"))
nd = NormalDist()
Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
Finv = lambda p: -nd.inv_cdf(p / 2)          # F with 2 Q(F) = p
rows = []
def cmp(what, mine, theirs, tol=0.005, source=""):
    ok = theirs is not None and (mine == theirs or abs(mine - theirs) <= tol * max(abs(mine), abs(theirs)))
    rows.append(dict(what=what, mine=mine, arch=theirs, ratio=(mine / theirs if theirs else None), agrees=bool(ok), source=source))
    print(("  ok   " if ok else "DIFFERS") + f" {what}: mine {mine:.6g}, arch {theirs if theirs is None else format(theirs, '.6g')}")

M = A["machine"]
macs = W["workload"]["products"]
T = 14.49e-12                                  # s, Part VII, Section 4.3
Trate = 1 / T
on = 11.59e-12                                 # s, clock on (Part VII, Section 4.3)
# ---------------------------------------------------------------- area (Part VII, Table 3, as to be built; 200 nm of the drawing)
L, w, gap = 0.585, 0.686, 0.2                  # um
for key, l_, w_ in (("sheet", L, w), ("with_200nm_between_arms", L, w + gap), ("with_200nm_both_ways", L + gap, w + gap)):
    cell = 2 * l_ * w_
    cmp("area of a cell, um2, " + key, cell, M["area"]["cell_um2"][key], source="Part VII, Table 3, Section 3.5")
    cmp("area of all cells, cm2, " + key, cell * macs * 1e-8, M["area"]["resident_cm2"][key])
cmp("area of a row of 16, um2", 16 * 2 * L * (w + gap), M["what_a_reader_must_do_in_one_slot"]["value"]["D16, 0.85 ps"]["area_per_row_um2"])
cmp("held nodes with outer gates", 4 * macs, M["area"]["held_nodes_with_outer_gates"])
# ---------------------------------------------------------------- clock energy (Part VII physics report: power of the arms while the clock is on)
P_arm = {"0.85": (16.7e-6, 24.9e-6), "0.40": (23.9e-6, 44.8e-6)}
E_cell = {f: sum(P_arm[f]) * on for f in P_arm}          # one arm at bit 0 and one at bit 1; zero cells have two equal arms: the same mean
for f in P_arm:
    cmp(f"clock energy of a cell and slot, J, {f} ps", E_cell[f], M["inputs"]["clock_energy_per_cell_and_slot"]["value"][f], tol=0.02, source="Part VII physics report, lines 338, 339 and 363")
E_src = {"0.85": 0.48e-15, "0.40": 0.80e-15}
VERS = {"D1": (1, 8, 0.5), "D2": (2, 8, 1), "D4": (4, 8, 1), "D8": (8, 8, 1), "D16": (16, 8, 1), "D16 on/off": (16, 8, 0.5), "D32": (32, 8, 1), "A2": (16, 4, None), "A8": (16, 1, None)}
for v, (K, S, duty) in VERS.items():
    cmp(f"reads per token {v}", macs * S / K, M["versions"][v]["reads_per_token"])
    if duty:
        for f in E_src:
            cmp(f"clock energy per token {v} {f} ps, J", macs * S * duty * E_src[f], M["versions"][v]["friction"][f]["clock_J_per_token_one_slot_per_read"], tol=0.01)
# ---------------------------------------------------------------- pass rates: error power of the reads = error power of the 8-bit blocks
z = 1 / 3
def place2(code):
    return sum(4 ** m for m in range(8)) if code != "sizes4" else sum(16 ** k for k in range(4))
def pass_rate(K, code, valid_step):
    # rounding: Q8_0 step 1 -> variance 1/12 per value; odd form step 2 -> 4/12
    var_block = 32 * (1 - z) * (1 / 12 if code == "onoff" else 4 / 12)
    per_block = (32 // K) * valid_step ** 2 * place2(code)
    return var_block / per_block
PR = {"D1": pass_rate(1, "onoff", 1), "D2": pass_rate(2, "sign", 2), "D4": pass_rate(4, "sign", 2), "D8": pass_rate(8, "sign", 2), "D16": pass_rate(16, "sign", 2),
      "D16 on/off": pass_rate(16, "onoff", 1), "D32": pass_rate(32, "sign", 2), "A2": pass_rate(16, "sizes4", 2)}
EM = json.load(open(os.path.join(HERE, "..", "arch", "error_model.json"), encoding="utf-8"))
em_key = {"D1": "D1", "D8": "D8", "D16": "D16", "D16 on/off": "D16-OO", "D32": "D32", "A2": "A2"}
for v, k in em_key.items():
    cmp(f"pass rate {v}", PR[v], EM["versions"][k]["pass_rate"], tol=0.002, source="Part III, Section 5.1 and 5.2: error power equal to that of the 8-bit blocks")
sig8 = math.sqrt(32 * (1 - z) * (4 / 12) / (32 * 255 ** 2))
cmp("pass sigma of A8, steps per cell", sig8, EM["versions"]["A8"]["pass_sigma_cell_steps"], tol=0.002)
# ---------------------------------------------------------------- F for one wrong read per token, and wrong reads with hot arms
Fhot = {"0.85": 24.0, "0.40": 16.0}            # Part VII, Section 11.3 (two hot arms, plain margin of half a step)
for v in ("D1", "D4", "D8", "D16", "D16 on/off", "D32", "A2"):
    K, S, _ = VERS[v]
    nreads = macs * S / K
    cmp(f"F for one wrong read per token {v}", Finv(1 / nreads), M["one_wrong_read"][v]["F_for_one_wrong_read_per_token"], tol=0.001)
    cmp(f"wrong reads per token at the pass line {v}", PR[v] * nreads, M["one_wrong_read"][v]["wrong_reads_per_token_at_the_pass_line"], tol=0.002)
    for f in Fhot:
        F = Fhot[f] / math.sqrt(K) * (1 if v in ("D1", "D16 on/off") else 2) / (3 if v == "A2" else 1)
        mine = 2 * Q(F) * nreads
        cmp(f"wrong reads per token, hot arms {v} {f} ps", mine, M["one_wrong_read"][v]["wrong_reads_per_token_hot_arms"][f], tol=0.03)
# ---------------------------------------------------------------- the reader of published parts, rebuilt from Part VII
# strip: every arm has capacitance C; level of one count = V1 * C / (n C + C_L) with n arms on the strip (Part VII: a strip shows the mean)
V1 = {"0.85": 68.6e-3, "0.40": 46.3e-3}        # difference of the bits of one arm, no load (physics report, line 343)
def strip_mV(f, n, CL, C=0.1865):
    return V1[f] * 1e3 * C / (n * C + CL)
# check of C against the report's own levels (lines 343 and 359)
chk = [("0.85", 1, 0.2, 33.1), ("0.85", 1, 0.5, 18.6), ("0.85", 2, 0.2, 22.3), ("0.85", 2, 0.5, 14.7), ("0.85", 3, 0.2, 16.8), ("0.85", 3, 0.5, 12.1), ("0.85", 2, 1.0, 9.3),
       ("0.40", 1, 0.2, 22.3), ("0.40", 2, 0.2, 15.1), ("0.40", 3, 0.5, 8.2), ("0.40", 2, 1.0, 6.3)]
worst = max(abs(strip_mV(f, n, c) / v - 1) for f, n, c, v in chk)
print("strip levels against Part VII: largest relative difference %.3f of %d" % (worst, len(chk)))
rows.append(dict(what="strip voltages of Part VII from one capacitance of 0.1865 fF per arm: largest relative difference", mine=worst, arch=None, ratio=None, agrees=worst < 0.02, source="physics report, lines 343 and 359"))
action = {}
json.dump({}, open(os.path.join(HERE, "out", "c1_tmp.json"), "w"))
loss = 10 ** (-9.25 / 20)
n_amp = 0.75                                   # mV at the amplifier's input
n_strip = n_amp / loss / math.sqrt(2)          # noise referred to one strip when both strips are read and added
cmp("noise of the reader referred to a strip, mV", n_strip, A["unit_arithmetic"]["reader_model_check"]["strip_noise_mV"], tol=0.002)
def F_reader(f, n_arms, CL, act, margin_counts=0.5, slots=1):
    lev = strip_mV(f, n_arms, CL) * act
    noise = math.hypot(n_strip, lev * 0.5 / Fhot[f] * math.sqrt(n_arms / 2))   # arms' own noise in mV: sigma of two arms = 0.5 / F steps
    return margin_counts * lev / noise * math.sqrt(slots)
# the strip's action on the arms: factor 1 - a * nC/(nC + C_L). a from Part VII's own pairs of levels (physics report, lines 316, 326 and 359; Section 11.3)
def act_f(f, n, CL, C=0.1865):
    return 1 - A_[f] * n * C / (n * C + CL)
pairs = {"0.85": [(3, 0.5, 11.0, 12.1), (3, 0.2, 14.9, 16.8), (1, 0.2, 30, 33.1), (1, 0.5, 18, 18.6)], "0.40": [(3, 0.5, 7.5, 8.2), (3, 0.2, 10.1, 11.4), (1, 0.2, 21, 22.3), (1, 0.5, 12, 12.6)]}
A_ = {f: sum((1 - w / wo) for n, c, w, wo in pairs[f]) / sum(n * 0.1865 / (n * 0.1865 + c) for n, c, w, wo in pairs[f]) for f in pairs}
print("strip's action on the arms: a =", {k: round(v, 3) for k, v in A_.items()})
R = M["what_a_reader_must_do_in_one_slot"]["value"]
for nm, f, K in (("D4, 0.85 ps", "0.85", 4), ("D16, 0.85 ps", "0.85", 16), ("D4, 0.40 ps", "0.40", 4), ("D16, 0.40 ps", "0.40", 16)):
    action[nm] = R[nm]["level_mV_per_count"] / strip_mV(f, 2 * K, 0.5)
print("factor for the strip's action on the arms implied by arch's levels:", {k: round(v, 3) for k, v in action.items()})
rows.append(dict(what="factor for the strip's action on the arms that arch's levels imply", mine=min(action.values()), arch=None, ratio=None, agrees=None, detail=action,
                 source="Part VII, Section 11.3: 3 to 16 % smaller, 7 to 11 % for two arms side by side"))
act = {("0.85", 4): action["D4, 0.85 ps"], ("0.85", 16): action["D16, 0.85 ps"], ("0.40", 4): action["D4, 0.40 ps"], ("0.40", 16): action["D16, 0.40 ps"]}
SL = M["slots_per_read_against_load"]["value"]
def need_slots(f, K, CL, ac, plain, p):
    F1 = F_reader(f, 2 * K, CL, ac, 0.5 if plain else 1.0)
    return (Finv(p) / F1) ** 2
slots_mine = {}
for v, K, plain in (("D1", 1, True), ("D2", 2, False), ("D4", 4, False), ("D8", 8, False), ("D16", 16, False), ("D32", 32, False)):
    for f in ("0.85", "0.40"):
        for CL in (0.2, 0.5, 2.0, 6.0):
            ac = act_f(f, 2 * K, CL)
            n = need_slots(f, K, CL, ac, plain, PR[v])
            slots_mine[f"{v} {f} {CL}"] = n
            theirs = SL[v][f][f"{CL:.1f} fF"]
            mine = max(1, math.ceil(n))
            ok = abs(mine - theirs) <= max(1, 0.12 * theirs)
            rows.append(dict(what=f"slots per read, published parts, {v}, {f} ps, {CL} fF", mine=mine, arch=theirs, ratio=mine / theirs, agrees=bool(ok), unrounded=n, source="Part VII, Section 11.3 and physics report P3"))
            if not ok:
                print(f"DIFFERS slots {v} {f} {CL} fF: mine {n:.2f}, arch {theirs}")
bad = [r for r in rows if r["what"].startswith("slots per read") and not r["agrees"]]
print("slots per read: %d of 48 agree within one slot or 12 %%" % (48 - len(bad)))
# ---------------------------------------------------------------- reads: energy with the 1-W stage, at the pass line and for an exact token
def stage_J(K, S, slots, lo=22e-12, hi=38e-12):
    e = slots * T * 1.0
    n = macs * S / K
    return max(e, lo) * n, max(e, hi) * n
exact = {}
for v, K, plain in (("D1", 1, True), ("D2", 2, False), ("D4", 4, False), ("D8", 8, False), ("D16", 16, False), ("D32", 32, False)):
    for f in ("0.85", "0.40"):
        lo, hi = M["versions"][v]["friction"][f]["slots_per_read_published_0_2_to_0_5_fF"]
        j = (stage_J(K, 8, lo)[0], stage_J(K, 8, hi)[1])
        cmp(f"reads with the 1-W stage, lower, {v} {f} ps, J", j[0], M["versions"][v]["friction"][f]["reads_J_per_token_stage"][0], tol=0.01)
        cmp(f"reads with the 1-W stage, upper, {v} {f} ps, J", j[1], M["versions"][v]["friction"][f]["reads_J_per_token_stage"][1], tol=0.01)
        # the same reader, but less than one wrong read per token in place of the pass line
        n1 = macs * 8 / K
        grow = (Finv(1 / n1) / Finv(PR[v])) ** 2
        s02, s05 = slots_mine[f"{v} {f} 0.2"] * grow, slots_mine[f"{v} {f} 0.5"] * grow
        s02, s05 = max(1, math.ceil(s02)), max(1, math.ceil(s05))
        e = (stage_J(K, 8, s02)[0], stage_J(K, 8, s05)[1])
        exact[f"{v} {f}"] = dict(slots_at_the_pass_line=[lo, hi], wrong_reads_per_token_at_the_pass_line=PR[v] * n1, J_at_the_pass_line=list(j),
                                 time_factor=grow, slots_for_one_wrong_read_per_token=[s02, s05], J_then=list(e))
print("less than one wrong read per token instead of the pass line:")
for k, v in exact.items():
    print("  ", k, "slots", v["slots_at_the_pass_line"], "->", v["slots_for_one_wrong_read_per_token"], " J", [round(x, 2) for x in v["J_at_the_pass_line"]], "->", [round(x, 2) for x in v["J_then"]], " factor %.2f" % v["time_factor"])
# ---------------------------------------------------------------- traffic, tokens per second, units, in between
unit = 256 / 8 / T                             # products per second of a unit of 256 cells, one slot per read, 8 slots
cmp("tokens/s of one unit", unit / macs, M["swapped_unit"]["tok_s"], tol=0.002)
for i, t in enumerate(W["traffic"]):
    c = M["traffic"][i]
    w_new = 16 * 2 * 4 * 256 * 2 / 1e9            # GB: the new keys and values of one token are written once as well (16 blocks, 2 x 1,024 values, FP16)
    t["held_GB"] += w_new; t["swapped_GB"] += w_new
    t["tok_s_3TBs_held"] = 3e3 / t["held_GB"]; t["tok_s_3TBs_swapped"] = 3e3 / t["swapped_GB"]
    t["J_held_4pJ"] = t["held_GB"] * 0.032; t["J_swapped_4pJ"] = t["swapped_GB"] * 0.032
    t["share_taken_away"] = 1 - t["held_GB"] / t["swapped_GB"]
    cmp(f"traffic swapped {t['context']}, GB", t["swapped_GB"], c["traffic_swapped_GB"], tol=1e-4)
    cmp(f"traffic held {t['context']}, GB", t["held_GB"], c["traffic_resident_GB"], tol=1e-4)
    cmp(f"tokens/s at 3 TB/s swapped {t['context']}", t["tok_s_3TBs_swapped"], c["tok_s"]["3 TB/s"]["swapped"], tol=1e-4)
    cmp(f"tokens/s at 3 TB/s held {t['context']}", t["tok_s_3TBs_held"], c["tok_s"]["3 TB/s"]["resident"], tol=1e-4)
    cmp(f"units swapped {t['context']}", math.ceil(t["tok_s_3TBs_swapped"] * macs / unit), c["tok_s"]["3 TB/s"]["units_of_256_D16_swapped"], tol=0)
    cmp(f"memory energy swapped {t['context']}, J", t["J_swapped_4pJ"], c["memory_J_swapped"], tol=1e-4)
    cmp(f"memory energy held {t['context']}, J", t["J_held_4pJ"], c["memory_J_resident"], tol=1e-4)
    cmp(f"share taken away {t['context']}", t["share_taken_away"], 1 - c["traffic_resident_GB"] / c["traffic_swapped_GB"], tol=1e-4)
stream, held32 = W["stream"]["stream_GB"], W["traffic"][1]["held_GB"]
rr = [r for r in M["in_between_reuse"]["rows"] if r["context"] == "32k"]
for r in rr:
    n = r["tokens_per_loading"]
    tr = stream / n + held32
    cmp(f"in between, {n} tokens per loading: traffic", tr, r["traffic_GB_per_token"], tol=1e-4)
    cmp(f"in between, {n}: tokens/s", 3e3 / tr, r["tok_s_all_streams_3TBs"], tol=1e-4)
    cmp(f"in between, {n}: units", math.ceil(3e3 / tr * macs / unit), r["units_D16"], tol=0)
# 16 neighbouring tokens of ONE prompt: the cache and the state are then read once for all 16 as well
pr16 = 3e12 / ((stream + held32) * 1e9 / 16)
print("16 tokens of one prompt per loading, cache and state read once for the 16:", round(pr16), "tokens/s at 3 TB/s (held:", round(3e12 / (held32 * 1e9 / 16)), ")")
extra = dict(prompt_16_tokens_tok_s_swapped=pr16, prompt_16_tokens_tok_s_held=3e12 / (held32 * 1e9 / 16),
             units_needed_for_that=math.ceil(pr16 * (macs - 1271398400) / unit))
cmp("energy saved per token, J", stream * 1e9 * 8 * 4e-12, M["traffic"][1]["memory_J_swapped"] - M["traffic"][1]["memory_J_resident"], tol=1e-4)
for v in ("D1", "D4", "D16"):
    K, S, _ = VERS[v]
    cmp(f"break-even energy of a read {v}, J", stream * 1e9 * 32e-12 / (macs * S / K), M["versions"][v]["break_even_J_per_read"], tol=1e-3)
cmp("memory for the same speed, TB/s (report: 9.9)", 3 * W["traffic"][1]["swapped_GB"] / held32, 9.9, tol=0.005)
# ---------------------------------------------------------------- power, tiers
for f in P_arm:
    pc = sum(P_arm[f])
    cmp(f"1-THz power, FFN gate and up together, kW {f}", 2 * 17408 * 5120 * pc / 1e3, M["clock_power"]["value"][f]["FFN_gate_and_up_kW"], tol=0.005)
    cmp(f"1-THz power, one unit, mW {f}", 256 * pc * 1e3, M["clock_power"]["value"][f]["unit_of_256_mW"], tol=0.005)
gdn, att = W["workload"]["cells_block_linear"], W["workload"]["cells_block_full_attention"]
area_t = gdn * 2 * L * (w + gap) * 1e-8
cmp("area of a tier, cm2", area_t, M["tiers"]["cm2_per_tier"]["with_200nm_between_arms"], tol=0.001)
side = math.sqrt(area_t) * 10
cmp("side of a tier, mm", side, M["tiers"]["side_mm"], tol=0.001)
cmp("loss across a tier, low, dB", side * 1.1, M["tiers"]["line_loss_across_a_tier_dB"][0], tol=0.001)
cmp("loss across a tier, high, dB", side * 8.6, M["tiers"]["line_loss_across_a_tier_dB"][1], tol=0.001)
cmp("what climbs, MB per token", 64 * 5120 * 2 / 1e6, M["tiers"]["between_tiers"]["MB_per_token_16bit"], tol=0.001)
cmp("tiers for the output head", math.ceil(1271398400 / gdn), M["tiers"]["tiers_for_LM_head"], tol=0)
j4 = stage_J(4, 8, 2)[0]
tps = W["traffic"][1]["tok_s_3TBs_held"]
cmp("heat with the reads of the stage, W", j4 * tps, M["tiers"]["heat"][1]["W_at_1219_tok_s"], tol=0.005)
cmp("the same per cm2 of the stack", j4 * tps / area_t, M["tiers"]["heat"][1]["W_per_cm2_stack"], tol=0.005)
# ---------------------------------------------------------------- multi-token head: what a kept token costs
extra["multi_token_head"] = dict(positions_per_pass=4, products_per_kept_token_factor=[4 / 1.84, 4 / 1.53],
    reads_J_per_kept_token_D4_085=[1.4837 * 4 / 1.84, 1.9455 * 4 / 1.53], source="whitepaper, Table 6 (setting 3 drafts per pass; measured gain 1.53 to 1.83)")
print("multi-token head: products and reads per kept token rise by", [round(x, 2) for x in extra["multi_token_head"]["products_per_kept_token_factor"]],
      "; reads of D4 (0.85 ps) with the stage then", [round(x, 2) for x in extra["multi_token_head"]["reads_J_per_kept_token_D4_085"]], "J")
# graphics card per token, if the power is that of Part III
extra["card_J_per_token_if_same_power"] = dict(plain_2_5=1.95 * 129.9 / 163, multi_token=1.95 * 129.9 / 305, multi_token_testing=1.95 * 129.9 / 312)
print("card, same board power (inferred):", {k: round(v, 3) for k, v in extra["card_J_per_token_if_same_power"].items()})
# converters that hand over a binary number, published, from Part VII's own list (physics report lines 226 to 232)
extra["published_converters"] = [dict(rate_GS=r, bits=b, power_W=p, pJ_per_sample=p / r * 1e3) for r, b, p in ((128, "5-bit flash pair, 4 effective up to 32 GHz", 1.25), (90, "8-bit, 5.2 effective at 20 GHz", 0.667), (72, "8-bit, 4.8 effective at 36 GHz", 0.235), (56, "8-bit, more than 5.2 effective", 0.240))]
for c in extra["published_converters"]:
    c["J_per_token_rows_of_16_one_sample_per_read"] = c["pJ_per_sample"] * 1e-12 * macs / 2
    print("converter", c)
# single cells with the sign of the burst and the known parity: margin one step
extra["single_cell_sign_parity"] = {}
for f in ("0.85", "0.40"):
    for CL in (0.2, 0.5):
        n = need_slots(f, 1, CL, act_f(f, 2, CL), False, pass_rate(1, "sign", 2))
        n1 = need_slots(f, 1, CL, act_f(f, 2, CL), False, 1 / (macs * 8))
        extra["single_cell_sign_parity"][f"{f} ps, {CL} fF"] = dict(slots_at_the_pass_line=n, slots_for_one_wrong_read_per_token=n1)
print("single cells, sign input and parity:", {k: {a: round(b, 2) for a, b in v.items()} for k, v in extra["single_cell_sign_parity"].items()})
os.remove(os.path.join(HERE, "out", "c1_tmp.json"))
out = dict(made_by="lane check, c1_budget.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (a second program)", compared=rows,
           agree=sum(1 for r in rows if r["agrees"]), of=sum(1 for r in rows if r["agrees"] is not None), pass_rates=PR, pass_sigma_A8=sig8, exact_tokens=exact, extra=extra)
json.dump(out, open(os.path.join(HERE, "out", "c1_budget.json"), "w", encoding="utf-8"), indent=1)
print(out["agree"], "of", out["of"], "agree")
