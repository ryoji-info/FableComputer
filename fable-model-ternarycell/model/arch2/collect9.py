# -*- coding: utf-8 -*-
"""collect9.py (lane arch, second sitting): puts machine9, error_model2, chips9, extra9 and the tests together as result_arch2.json, and writes the tables of the report (out\\tables9.md) from the same numbers.
usage: PY_VENV -B -X utf8 collect9.py"""
import hashlib
import json
import math
import os
import time
import reader9 as R

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(HERE, *a)
J = lambda *a: json.load(open(P(*a), encoding="utf-8"))
M, E, C, X, T, A2D = J("out", "machine9.json"), J("error_model2.json"), J("out", "chips9.json"), J("out", "extra9.json"), J("out", "t_machine9.json"), J("out", "t_a2_drawn.json")
M8 = json.load(open(P("..", "arch", "out", "machine8.json"), encoding="utf-8"))
PS = ("0.85", "0.40")
TK, LN, E9 = "less than one wrong read per token", "Part III's line", "one in 10^9 reads"
ROW = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in M["M3_versions"]["rows"]}
tg = lambda v, t, tr, g=TK: ROW[(v, t, tr)]["targets"][g]
F = {(r["version"], r["weights"], r["trimmed"], r["target"]): r["friction"] for r in M["M3_energy_by_part"]["rows"]}
DA = "design arithmetic (one program)"
out, tables = [], {}


def sci(x, d=1):
    if x is None:
        return "-"
    if x == 0:
        return "0"
    e = int(math.floor(math.log10(abs(x)) + 1e-12)); m = x / 10 ** e
    if round(m, d) >= 10:
        m /= 10; e += 1
    return ("%." + str(d) + "f × 10^%d") % (m, e)


def short(c):
    """'0 ; 0 wrong of 4,096 ; 4,096 reads' -> '0 ; 0 of 4,096 each'"""
    a, b = c.replace(" reads", "").split(" wrong of "); n = b.split(" ; ")
    return a + " of " + (n[0] + " each" if n[0] == n[1] else b)


def num(x):
    """a wrong-read number for a table: small powers as powers"""
    return "-" if x is None else "{:,.0f}".format(x) if 10 <= x < 1e4 else "%.1f" % x if 0.1 <= x < 10 else sci(x)


def table(key, title, head, rows, label, unit="as in the columns"):
    tables[key] = dict(title=title, label=label, unit=unit, columns=head, rows=rows)
    out.append("**%s** [%s]\n" % (title, label))
    out.append("| " + " | ".join(head) + " |"); out.append("|" + "---|" * len(head))
    out.extend("| " + " | ".join(str(c) for c in r) + " |" for r in rows); out.append("")


pair = lambda f, s=" / ": s.join(f(t) for t in PS)
# ------------------------------------------------------------------------------------------------------------ versions
rows = []
old = {"D1": ("D1", "bursts on or off"), "D2": ("D2", ""), "D4": ("D4", ""), "D16 one tap": ("D16", "strip as a point"), "A2": ("A2", "rows of 16")}
for v, nm in (("D1", "D1: one cell per tap"), ("D2", "D2: two cells per tap"), ("D4", "**D4: rows of 16 as four taps of 4, each decoded, logic adds**"), ("D16 base band", "D16: four taps added at base band"), ("D16 one tap", "D16: one tap (no real strip does this)"), ("A2", "A2: two bits per slot, taps of 4")):
    r0 = ROW[(v, "0.85", True)]
    s = lambda t, g: "%s (%s)" % (tg(v, t, True, g)["slots"] or "never", tg(v, t, False, g)["slots"] or "never")
    e = lambda t, g: "%s (%s)" % tuple("%.1f" % tg(v, t, q, g)["J_per_token_supply"] if tg(v, t, q, g)["slots"] else "never" for q in (True, False))
    o = "-"
    if v in old:
        q = M8["versions"][old[v][0]]["friction"]
        o = "; ".join("%d to %d" % tuple(q[t]["slots_per_read_published_0_2_to_0_5_fF"]) if q[t]["slots_per_read_published_0_2_to_0_5_fF"][0] != q[t]["slots_per_read_published_0_2_to_0_5_fF"][1] else "%d" % q[t]["slots_per_read_published_0_2_to_0_5_fF"][0] for t in PS) + " slots, " + "; ".join("%.1f to %.1f" % tuple(q[t]["reads_J_per_token_stage"]) for t in PS) + " J" + (" (%s)" % old[v][1] if old[v][1] else "")
    rows.append([nm, sci(r0["reads_per_token"]), r0["full_adders_per_block_of_32"], pair(lambda t: s(t, LN)), pair(lambda t: s(t, TK)), pair(lambda t: e(t, LN)), pair(lambda t: e(t, TK)), pair(lambda t: "%.2f" % tg(v, t, True)["J_per_token_devices"]), o])
a8 = M["M3_A8"]["value"]
rows.append(["A8: one slot per activation, not rounded", sci(25598361600 / 4), "-", pair(lambda t: "{:,.0f}".format(a8[t + " ps, 42.5 dB"]["slots_per_read"])) + ", noise alone; the fixed errors stop it at " + pair(lambda t: "%.0f" % a8[t + " ps, fixed errors alone"]["trimmed"]["dB"]) + " dB (" + pair(lambda t: "%.0f" % a8[t + " ps, fixed errors alone"]["no trim"]["dB"]) + ")", "no such target", pair(lambda t: "{:,.0f}".format(a8[t + " ps, 42.5 dB"]["J_per_token_supply"])), "-", pair(lambda t: "%.1f" % a8[t + " ps, 42.5 dB"]["J_per_token_devices"]), "14,876 to 16,033; 31,198 to 33,708 slots"])
table("versions", "Table 2. The versions with the reader of published parts (lane physics' reader A, tap load 0.5 fF, hot arms, middle budget of fixed errors). In brackets: without the trim. Two values with a stroke: 0.85 / 0.40 ps", ["version", "decisions per token", "full adders left per 32 products", "slots per read at Part III's line (520,808 wrong reads per token; A2: 1.3 million)", "slots for less than one wrong read per token", "reads and clock, J per token from the supply, at the line", "the same, less than one wrong read per token", "the same at the devices (trimmed)", "first sitting (stage of 1 W, Part III's line)"], rows, DA + " on published devices, a field calculation, one kinetic program and one design program")

P3T = json.load(open(P("..", "physics", "p3_reader8.json"), encoding="utf-8"))["table"]
rows = []
pe = lambda p: "below 10^-20" if p < 1e-20 else sci(p, 0)
for k in (1, 2, 4):
    for t in PS:
        c = {r["slots"]: r for r in P3T if r["reader"] == "A" and r["K"] == k and r["friction_ps"] == t}
        rows.append([str(k), t] + ["%.1f; %s; %.3g" % (c[n]["F_parity_with_fixed"], pe(c[n]["wrong_with_fixed"]), c[n]["energy_pJ"][-1]) for n in (1, 10, 100, 10000)])
table("cells_against_read_time", "Table 2b. Lane physics' table of cells against read time, for the taps that a real strip allows (reader A, trimmed, one tap): F with the parity; wrong per read; pJ per read at the devices", ["cells on the tap", "friction, ps", "1 slot (14.5 ps)", "10 slots (0.14 ns)", "100 slots (1.4 ns)", "10,000 slots (145 ns)"], rows, "lane physics, p3_reader8.json: arithmetic on published devices, a field calculation and one kinetic program")

# ------------------------------------------------------------------------------------------------------------ walk
rows = []
w = {t: [x for x in M["M3_walk"] if x["friction_ps"] == t] for t in PS}
for a, b in zip(w["0.85"], w["0.40"]):
    rows.append([a["step"], "%.3g / %.3g" % (a["slots"], b["slots"]), "%.1f / %.1f" % (a["J_per_token_supply"], b["J_per_token_supply"])])
table("walk", "Table 3. From lane physics' row of 16 to this unit: reads and clock from the supply", ["step", "slots per read", "J per token"], rows, DA + " on published devices")

# ------------------------------------------------------------------------------------------------------------ energy by part
names = ["arms' clock", "oscillators of the mixers", "amplifiers", "converters", "adders", "new levels on the gates", "memory traffic", "host (arithmetic alone)"]
cols = [("D4", "held", True, TK), ("D4", "held", False, TK), ("D4", "in_between", True, TK), ("D4", "swapped", True, TK), ("D4", "held", False, LN), ("A2", "held", True, TK)]
head = ["part, J per token", "digital, held, trimmed", "digital, held, no trim", "digital, 16 requests per loading, trimmed", "digital, swapped, trimmed", "digital, held, no trim, at Part III's line", "analogue 2 bit, held, trimmed", "first sitting (held, one slot per read)"]
fs = {"arms' clock": "0.0001 / 0.0002 at the gates; source not priced", "oscillators of the mixers": "not priced", "amplifiers": "not priced", "converters": "0.06 to 0.12 for comparators; 1.5 to 8.9 with the stage of 1 W", "adders": "counted, not priced", "new levels on the gates": "0.000008 (swapped)", "memory traffic": "0.079 (swapped 0.260)", "host (arithmetic alone)": "not priced"}
f1 = lambda x: "0" if x == 0 else "%.2f" % x if x >= 0.095 else "%.3f" % x if x >= 0.0015 else "%.5f" % x if x >= 1e-5 else sci(x)
a8p = {t: a8[t + " ps, 42.5 dB"]["J_per_token_by_part"] for t in PS}
a8v = {t: {"arms' clock": a8p[t]["arms"] / R.ETA, "oscillators of the mixers": a8p[t]["oscillator"] / R.ETA, "amplifiers": a8p[t]["amplifiers"], "converters": a8p[t]["converter"], "adders": 0.0, "new levels on the gates": 0.0, "memory traffic": M["memory_J_per_token"]["value"]["32k"]["held"], "host (arithmetic alone)": M["host_arithmetic_J_per_token"]["value"]["32k"]["all"]} for t in PS}
a8s = {t: sum(a8v[t].values()) for t in PS}
a8d = {t: a8s[t] - (a8p[t]["arms"] + a8p[t]["oscillator"]) * (1 / R.ETA - 1) for t in PS}
f1 = lambda x: "0" if x == 0 else "{:,.0f}".format(x) if x >= 100 else "%.2f" % x if x >= 0.095 else "%.3f" % x if x >= 0.0015 else "%.5f" % x if x >= 1e-5 else sci(x)
head.insert(7, "analogue, one slot per activation, held: the line by noise alone")
rows = [[n] + [pair(lambda t: f1(F[c][t]["from_the_supply"][n])) for c in cols] + [pair(lambda t: f1(a8v[t][n])) if n != "adders" else "not counted"] + [fs[n]] for n in names]
rows.append(["**all, from the supply**"] + ["**%s**" % pair(lambda t: "%.1f" % F[c][t]["sum_supply"]) for c in cols] + ["**%s**" % pair(lambda t: "{:,.0f}".format(a8s[t]))] + ["0.079 with an ideal reader; 1.6 to 3.0 (rows of 4)"])
rows.append(["all, at the devices (1-THz power as delivered)"] + [pair(lambda t: "%.2f" % F[c][t]["sum_devices"]) for c in cols] + [pair(lambda t: "%.1f" % a8d[t])] + ["-"])
rows.append(["slots per read"] + [pair(lambda t: "%d" % F[c][t]["slots"]) for c in cols] + [pair(lambda t: "{:,.0f}".format(a8[t + " ps, 42.5 dB"]["slots_per_read"]))] + ["1"])
rows.append(["tokens per second at 253 W, the card's own power"] + [pair(lambda t: "%.0f" % (M["inputs"]["graphics_card_power"]["value"] / F[c][t]["sum_supply"])) for c in cols] + [pair(lambda t: "%.1f" % (M["inputs"]["graphics_card_power"]["value"] / a8s[t]))] + ["-"])
table("energy_by_part", "Table 4. Energy per token by part, 32 k of context, taps of 4, less than one wrong read per token unless said; arms and oscillators divided by the 0.2 % of the best published source", head, rows, DA + " on published devices")

# ------------------------------------------------------------------------------------------------------------ three forms
g = {(r["form"], r["version"], r["trimmed"], r["friction_ps"], r["input"]): r for r in M["M3_three_forms"]["rows"]}
forms = ("held", "in between (16 requests)", "swapped")
q = lambda f, t, i, tr=True: g[(f, "D4", tr, t, i)]
BB, SL = "back to back", "one sign per ns"
rng = lambda f: "%s to %s" % f
rows = [["cells: reads back to back; one sign per ns", "25.6 × 10^9", *("{:,} / {:,}; {:,}".format(q(f, "0.85", BB)["cells"], q(f, "0.40", BB)["cells"], q(f, "0.85", SL)["cells"]) for f in forms[1:]), "25.6 × 10^9; 3,328; 1,280"],
        ["units of 256 cells: reads back to back; one sign per ns", "10^8", *("%d / %d; %d" % (q(f, "0.85", BB)["units"], q(f, "0.40", BB)["units"], q(f, "0.85", SL)["units"]) for f in forms[1:]), "10^8; 13; 5"],
        ["units that work at one time", *("%.0f / %.0f; %.0f" % (q(f, "0.85", BB)["units_at_work"], q(f, "0.40", BB)["units_at_work"], q(f, "0.85", SL)["units_at_work"]) for f in forms), "-"],
        ["taps (each two mixers and two amplifiers): back to back; one sign per ns", "6.4 × 10^9", *("{:,} / {:,}; {:,}".format(q(f, "0.85", BB)["taps"], q(f, "0.40", BB)["taps"], q(f, "0.85", SL)["taps"]) for f in forms[1:]), "1.6 × 10^9; 208; 80 readers"],
        ["area of the cells (200 nm of space on all sides)", "356 cm²", *("%.3f / %.3f; %.2f mm²" % (q(f, "0.85", BB)["cells_mm2"], q(f, "0.40", BB)["cells_mm2"], q(f, "0.85", SL)["cells_mm2"]) for f in forms[1:]), "265 cm²; 0.0034; 0.0013 mm² (space between arms only)"],
        ["chip that the heat of the devices asks for at 100 W/cm²; with the sources on it, mm²", *("{:.0f} / {:.0f}; {:,.0f} / {:,.0f}".format(*(q(f, t, BB)["chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2"] for t in PS), *(q(f, t, BB)["chip_mm2_with_the_sources_on_it"] for t in PS)) for f in forms), "not given"],
        ["bound by the memory, tokens per second in all; for one stream (3 TB/s)", *("{:,.0f}; {:,.0f}".format(q(f, "0.85", BB)["tokens_per_s_memory_bound"], q(f, "0.85", BB)["tokens_per_s_per_stream"]) for f in forms), "the same"],
        ["bound by the array if all of a matrix ran at once, µs per token", *("%.2f / %.2f; %.1f" % (q(f, "0.85", BB)["array_time_per_token_s"] * 1e6, q(f, "0.40", BB)["array_time_per_token_s"] * 1e6, q(f, "0.85", SL)["array_time_per_token_s"] * 1e6) if f == "held" else "set by the number of units" for f in forms), "0.030"],
        ["supply power at the memory's bound, kW", *("%.1f / %.1f" % tuple(q(f, t, BB)["supply_kW_at_that_rate"] for t in PS) for f in forms), "not given"],
        ["**what bounds it: power.** Tokens per second at 253 W", *("%.0f / %.0f" % tuple(q(f, t, BB)["tokens_per_s_at_the_cards_power"] for t in PS) for f in forms), "memory"],
        ["the same without a trim", *("%.0f / %.0f" % tuple(q(f, t, BB, False)["tokens_per_s_at_the_cards_power"] for t in PS) for f in forms), "-"],
        ["weights that stream into one unit, Gbit/s: back to back; one sign per ns", "none", *("%.0f / %.0f; %.0f" % (q(f, "0.85", BB)["weights_Gbit_s_per_unit"], q(f, "0.40", BB)["weights_Gbit_s_per_unit"], q(f, "0.85", SL)["weights_Gbit_s_per_unit"]) for f in forms[1:]), "none; 280; 4,420 (512 nodes)"]]
x = q("held", "0.85", BB)["FFN_gate_and_up_at_once"], q("held", "0.40", BB)["FFN_gate_and_up_at_once"]
u = q("held", "0.85", BB), q("held", "0.40", BB)
rows.append(["power while a matrix runs", "FFN gate and up at once: arms %.1f / %.1f kW and oscillators %.0f kW at 1 THz, %.0f / %.0f MW from the supply" % (x[0]["arms_kW_1_THz"], x[1]["arms_kW_1_THz"], x[0]["oscillators_kW_1_THz"], x[0]["supply_MW"], x[1]["supply_MW"]), "one unit that reads: arms %.0f / %.0f mW, oscillators %.0f mW at 1 THz, %.0f / %.0f W from the supply" % (u[0]["one_unit_reading_W_at_1_THz"]["arms"] * 1e3, u[1]["one_unit_reading_W_at_1_THz"]["arms"] * 1e3, u[0]["one_unit_reading_W_at_1_THz"]["oscillators"] * 1e3, u[0]["one_unit_reading_W_of_supply"], u[1]["one_unit_reading_W_of_supply"]), "the same unit", "7.4; 12.2 kW (arms); 138; 229 mW; 53; 88 mW"])
table("three_forms", "Table 5. The digital unit in its three forms (taps of 4, less than one wrong read per token, trimmed, 32 k of context). 'One sign per ns': the slow input of point (c)", ["item", "held", "16 requests share a loading", "swapped for every token", "first sitting (held; in between; swapped)"], rows, DA + " on published devices")

g2 = lambda f, t, i: g[(f, "A2", True, t, i)]
a8u = {t: 256 / (a8[t + " ps, 42.5 dB"]["slots_per_read"] * 14.49e-12) / 25598361600 for t in PS}
rate = {f: q(f, "0.85", BB)["tokens_per_s_memory_bound"] for f in forms}
rows = [["**two bits per slot, trimmed**: units of 256 cells", "10^8 (at work %s)" % pair(lambda t: "%.0f" % g2(forms[0], t, BB)["units_at_work"]), *(pair(lambda t: "%d" % g2(f, t, BB)["units"]) for f in forms[1:])],
        ["one sign and size per read: rate on a clock line, GBd", *(pair(lambda t: "%.2f" % g2(f, t, BB)["symbol_rate_GBd"]) for f in forms)],
        ["bound by the memory, tokens/s; at 253 W", *("%s; %s" % ("{:,.0f}".format(rate[f]), pair(lambda t: "%.0f" % g2(f, t, BB)["tokens_per_s_at_the_cards_power"])) for f in forms)],
        ["supply power at the memory's bound, kW", *(pair(lambda t: "%.0f" % g2(f, t, BB)["supply_kW_at_that_rate"]) for f in forms)],
        ["chip for the heat of the devices, mm²", *(pair(lambda t: "%.0f" % g2(f, t, BB)["chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2"]) for f in forms)],
        ["**one slot per activation**, the line by noise alone: units", "10^8 (at work %s)" % pair(lambda t: "{:,.0f}".format(rate[forms[0]] / a8u[t])), *(pair(lambda t: "{:,.0f}".format(rate[f] / a8u[t])) for f in forms[1:])],
        ["supply power at the memory's bound, kW", *(pair(lambda t: "{:,.0f}".format(a8[t + " ps, 42.5 dB"]["J_per_token_supply"] * rate[f] / 1e3)) for f in forms)]]
table("three_forms_analogue", "Table 5b. The analogue versions in the three forms (taps of 4, cells and area as in Table 5; the first sitting had 3 and 1 swapped units with one slot per read)", ["item", "held", "16 requests share a loading", "swapped for every token"], rows, DA + " on published devices")

# ------------------------------------------------------------------------------------------------------------ M4
card = lambda t, tr, g_: next(r for r in M["M4_against_the_card"]["rows"] if r["against"].startswith("graphics card, 1.95") and r["friction_ps"] == t and r["trimmed"] == tr and r["target"] == g_)["parts"]
chipn = "Taalas HC1 (silicon, maker's claim), scaled"
ch = lambda t, tr=True: next(r for r in M["M4_against_chips"]["rows"] if r["against"] == chipn and r["friction_ps"] == t and r["trimmed"] == tr)["parts"]
K = ["efficiency of the 1-THz source", "oscillator power per mixer", "time per read", "power per amplifier", "converter energy per read"]
fmt = {K[0]: lambda x: "%.2f %%" % (100 * x) if x < 0.1 else "%.0f %%" % (100 * x), K[1]: lambda x: "%.2g mW" % (x * 1e3), K[2]: lambda x: "%.2g ps" % x, K[3]: lambda x: ("%.0f mW" if x > 0.0095 else "%.2g mW") % (x * 1e3), K[4]: lambda x: ("%.0f pJ" if x > 9.5e-12 else "%.2g pJ") % (x * 1e12)}
pub = {K[0]: "0.2 % at 0.86 THz (physics 31)", K[1]: "1 to 2 mW (1.5 taken), 0.85 THz, waveguide", K[2]: "%s ps with the noise of these parts" % pair(lambda t: "%.0f" % (tg("D4", t, True)["slots"] * 14.49)), K[3]: "1 mW (an estimate of lane physics)", K[4]: "1.6 pJ (58 fJ per step at 8.8 GS/s)"}
law = {K[0]: "Above 100 %: energy is conserved. Below it: engineering, not published; the best near 1 THz is 0.2 %", K[1]: "none known here; not published at 1 THz (0.07 mW is published at 0.3 THz)", K[2]: "the arms' own noise asks for one period (1 ps); a receiver at 290 K for %s ps (Table 7). Against the best chip the read would have to be shorter than one period of the wave: not possible. The rest is engineering" % pair(lambda t: "%.2f" % M["M4_laws"]["value"][t]["thermal"]["tap of 4"]["shortest_read_ps_receiver_at_290_K"]), K[3]: "not the obstacle", K[4]: "not the obstacle against the card"}
ff = lambda x: ("%.3g" % x) if x < 100 else "%.0f" % x


def cellv(k, a, w_):
    v = a[k][w_]
    if not v:
        return "no value is enough"
    if k in (K[3], K[4]) and a[k]["factor_" + w_] < 1:
        return "up to %s allowed" % fmt[k](v)
    return "%s (%s ×)" % (fmt[k](v), ff(a[k]["factor_" + w_]))


rows = []
for k in K:
    w1 = "alone" if k in K[:3] else "at_best"                                 # amplifier and converter: what they may cost if the rest of the read were free
    rows.append([k, pub[k], pair(lambda t: cellv(k, card(t, True, TK), w1)), pair(lambda t: cellv(k, card(t, False, TK), w1)), pair(lambda t: cellv(k, card(t, False, LN), w1)), pair(lambda t: cellv(k, ch(t), "at_best")), law[k]])
al = lambda a: "%s ×" % ff(a["all outer parts of a read together"]["factor_alone"])
rows.append(["all outer parts of a read together", "-", pair(lambda t: al(card(t, True, TK))), pair(lambda t: al(card(t, False, TK))), pair(lambda t: al(card(t, False, LN))), pair(lambda t: al(ch(t))), "-"])
_h = {t: next(r for r in M["M7"]["heat"] if r["version"] == "D4" and r["trimmed"] and r["friction_ps"] == t and r["target"] == TK)["at_1219_tokens_per_s"]["sources in the tiers"]["W_per_cm2_per_tier"] for t in PS}
rows.append(["heat that one of 64 tiers can lose", "0.71 to 2.75 W/cm² for 40 K (lane physics)", "not asked at the card's 253 W", "-", "-", "-", "yes, for the held version at the memory's 1,219 tokens/s: with today's sources in the tiers it is %s W/cm²" % pair(lambda t: "%.0f" % _h[t])])
rows.append(["memory traffic of cache and state", "4 pJ per bit: 0.079 J at 32 k, held", "enough", "enough", "enough", "left out on both sides", "every machine with its cache outside pays this"])
table("what_would_have_to_be_true", "Table 6. The value each outer part would have to reach, and how far the published one is away. Against the card (1.95 J, external): this part alone changes. Against the best chip in silicon of Table 9 (0.047 J, scaled): every other outer part costs nothing", ["part", "published", "card: less than one wrong read, trimmed", "card: the same without a trim", "card: at Part III's line, no trim", "best chip: trimmed", "forbidden by a law?"], rows, DA + " on published devices; laws: arithmetic")

rows = []
L_ = M["M4_laws"]["value"]
for k in (1, 2, 4, 16):
    a = [L_[t]["thermal"]["tap of %d" % k] for t in PS]
    n = [L_[t]["arms_noise"].get("row of %d" % k) for t in PS]
    rows.append([str(k) + (" (one tap: no real strip)" if k == 16 else ""), "%.0f / %.0f" % tuple(z["signal_nW_per_count"] for z in a), "%.2f" % a[0]["F"], "%.2f / %.2f" % tuple(z["shortest_read_ps_receiver_at_290_K"] for z in a), "%.0f / %.0f" % tuple(z["reader_A_ps"] for z in a), "%.0f / %.0f" % tuple(z["times_shorter_than_reader_A"] for z in a), "-" if n[0] is None else "%.1f / %.1f; %.1f / %.1f" % (n[0]["F_one_period"], n[1]["F_one_period"], n[0]["F_three_periods"], n[1]["F_three_periods"])])
table("laws", "Table 7. What the laws allow a read: a receiver whose only noise is that of a resistance at 290 K, and the arms' own noise", ["cells on a tap", "signal of one count, nW per strip", "F wanted (less than one wrong read per token)", "shortest read at 290 K, ps", "reader A needs (noise alone), ps", "ratio", "F from the arms' noise: one period; three periods"], rows, "arithmetic on a field calculation; arms' noise: one kinetic program")

# ------------------------------------------------------------------------------------------------------------ M2
rows = []
ca = lambda n, t, s: next((c for c in E["versions"][n]["two_codes"] + [z for z in E["versions"][n]["cases"] if "code" not in z] if abs(c["friction_ps"] - float(t)) < 1e-9 and s(c["case"])), None)
for n, nm in (("D1-SG", "D1, one cell, sign, parity"), ("D2", "D2, two cells"), ("D4", "**D4, four cells**"), ("D8", "D8"), ("D16", "D16"), ("D16-OO", "D16, bursts on or off, nearest count"), ("D32", "D32"), ("A2-K4", "A2, taps of 4"), ("A2", "A2, rows of 16"), ("A8", "A8, rows of 16")):
    e = E["versions"][n]
    cold = [ca(n, t, lambda s: s.startswith("arms' own") and "swapped" not in s) for t in PS]
    h1 = [ca(n, t, lambda s: s.startswith("own noise") and "one period" in s) for t in PS]
    h3 = [ca(n, t, lambda s: s.startswith("own noise") and "three periods" in s) for t in PS]
    if n == "A8":
        rows.append([nm, "no count", "-", " / ".join("%.1f ; %.1f dB" % tuple(c["error_dB_at_yardstick_42_5"]) for c in cold), "-", " / ".join("%.1f dB" % c["error_dB_at_yardstick_42_5"] for c in h1), " / ".join("%.1f dB" % c["error_dB_at_yardstick_42_5"] for c in h3), "24.2 / 21.1 dB cold; 21.5 / 17.9 dB hot"])
        continue
    fo = [c.get("first_sitting") for c in h1]
    db = lambda c: "" if c["error_dB_at_yardstick_42_5"] > 90 or n not in ("A2", "A2-K4", "D16-OO") else ", %.0f dB" % c["error_dB_at_yardstick_42_5"]
    rows.append([nm, " / ".join(short(c["count"]) for c in cold), " / ".join(sci(max(c["bound_from_the_count"])) if all(c["bound_from_the_count"]) else "-" for c in cold), " / ".join("%.1f ; %.1f" % tuple(c["F"]) for c in cold), "%.1f" % e["F_needed_for_that"], " / ".join("%.1f (%s%s)" % (c["F"], num(c["wrong_reads_per_token_normal_estimate"]), db(c)) for c in h1), " / ".join("%.1f (%s%s)" % (c["F"], num(c["wrong_reads_per_token_normal_estimate"]), db(c)) for c in h3), " / ".join("%.1f" % f["F"] for f in fo) if fo[0] else "not in it"])
table("error_model", "Table 8. The error model again: an ideal reader and equal arms. Counts are counts of the two codes (first ; second), test reads at thermal noise with held weights; the bound is 3 / N; F of hot arms and the wrong reads per token (in brackets) are normal estimates", ["version", "wrong of reads, 0.85 / 0.40 ps", "bound on the rate", "F, arms at 353 K: first ; second code", "F for less than one wrong read per token", "hot arms, read of one period", "hot arms, read of three periods", "first sitting, F of hot arms"], rows, "counts and F at 353 K: in-model, two codes, recounted; hot arms: in-model, one program (kinetic)")

rows = []
for b in E["whole_budget"]["rows"]:
    cc = b.get("counted_by_lane_design_with_all_errors_at_once")
    def ce(n):
        z = [b["versions"][n][p] for p in ("one period", "three periods")]
        if n == "A8":
            return " ; ".join("%.0f dB" % v["error_dB"] for v in z)
        return " ; ".join("%s%s" % (num(v["wrong_reads_per_token"]) if v["wrong_reads_per_token"] > 1e-4 else "below 10^-4", "" if v["error_dB"] > 90 else " (%s%.0f dB)" % ("**fails** " if v["error_dB"] < 42.5 else "", v["error_dB"])) for v in z)
    rows.append(["%.2f" % b["friction_ps"], b["tolerances"], b["trim"], ce("D4"), ce("D8"), ce("D16"), ce("A2-K4"), ce("A2"), ce("A8"), "-" if not cc else "%d and %d of %s; F %.1f" % (cc["wrong_plain"], cc["wrong_parity"], format(cc["reads"], ","), cc["F_parity"])])
table("budget", "Table 8b. The versions against Part III's line (42.5 dB) with lane design's whole budget of fixed errors, hot arms and an ideal reader: expected wrong reads per token, and dB of a dot product where below 90; read of one ; three periods", ["friction, ps", "tolerances", "trim", "D4 (taps of 4)", "D8", "D16", "A2, taps of 4", "A2, rows of 16", "A8", "counted by lane design, rows of 16 at 353 K, all errors at once (interim): wrong, nearest and parity"], rows, "normal estimates on one kinetic and one design program; last column: in-model, one program (design)")

# ------------------------------------------------------------------------------------------------------------ M5
rows = []
fj = lambda a: " to ".join(dict.fromkeys(_g(x * (1e15 if a[-1] < 1e-12 else 1e12)) for x in a)) + (" fJ" if a[-1] < 1e-12 else " pJ")
_g = lambda x: ("%.3g" % x) if x < 100 else "%.0f" % x
jt = lambda a: " to ".join(dict.fromkeys(_g(x if a[-1] >= 0.02 else x * 1e3) for x in a)) + (" J" if a[-1] >= 0.02 else " mJ")
for r in sorted(C["rows"], key=lambda r: r["J_per_token"][-1]):
    mine = r["name"].startswith("this Part")
    f2 = (lambda a, h: " / ".join(h([v]) for v in a)) if mine and r["note"].startswith("0.85") else (lambda a, h: h(a))
    rows.append([("**%s**" % r["name"]) if mine else r["name"], str(r.get("year", "-")), r["technology"], r["precision"], r["published"], f2(r["J_per_ternary_product"], fj), f2(r["J_per_token"], jt), r["covers"], r["evidence"], r["label"], ("no. " + r["source"]) if r["source"][0].isdigit() else r["source"]])
table("what_exists", "Table 9. Existing chips are better than the unit. What exists, in one unit, the cheapest first. Energy per ternary product (weight times 8-bit activation) and per token of 25.6 × 10^9 of them; scaling in Section 3", ["machine", "year", "technology", "precision", "published", "per ternary product", "per token, scaled", "what the number covers", "evidence", "label", "source (sources.md)"], rows, "published work, scaling inferred; Part III external; this Part: " + DA)

# ------------------------------------------------------------------------------------------------------------ M6, M7
rows = [[r["context"], "%.2f" % r["KV_GB"], "%.2f" % r["traffic_swapped_GB"], "%.2f" % r["traffic_held_GB"], "%.0f %%" % (100 * r["share_removed"]), "%.0f" % r["tok_s_swapped_3TBs"], "%.0f" % r["tok_s_held_3TBs"]] for r in M["M6"]["rows"]]
table("traffic", "Table 10. The traffic, worked out again: unchanged (weights 5.67 GB per token)", ["context", "KV cache read, GB per token", "traffic with swapped weights, GB", "traffic with held weights, GB", "share taken away", "bound at 3 TB/s, swapped, tokens/s", "bound, held, tokens/s"], rows, DA + " on Part III's external numbers")
h = {(r["trimmed"], r["friction_ps"], r["target"]): r for r in M["M7"]["heat"] if r["version"] == "D4"}
rows = []
for tr, g_ in ((True, TK), (False, TK), (False, LN)):
    for s in ("sources outside the stack", "sources in the tiers"):
        rows.append(["%s, %s" % (g_, "trimmed" if tr else "no trim"), s, pair(lambda t: "%.2f" % h[(tr, t, g_)]["at_1219_tokens_per_s"][s]["W_per_cm2_per_tier"]), pair(lambda t: " to ".join("%.0f" % v for v in (min(h[(tr, t, g_)]["tokens_per_s_that_the_heat_allows"][s].values()), max(h[(tr, t, g_)]["tokens_per_s_that_the_heat_allows"][s].values()))), " / ")])
hA = {r["friction_ps"]: r for r in M["M7"]["heat"] if r["version"] == "A2" and r["trimmed"] and r["target"] == TK}
for s in ("sources outside the stack", "sources in the tiers"):
    rows.append(["analogue 2 bit, less than one wrong read per token, trimmed", s, pair(lambda t: "%.2f" % hA[t]["at_1219_tokens_per_s"][s]["W_per_cm2_per_tier"]), pair(lambda t: " to ".join("%.0f" % v for v in (min(hA[t]["tokens_per_s_that_the_heat_allows"][s].values()), max(hA[t]["tokens_per_s_that_the_heat_allows"][s].values()))), " / ")])
_a = 64 * M["M7"]["cm2_per_tier"]
rows.append(["analogue, one slot per activation, the line by noise alone", "sources outside; in the tiers", pair(lambda t: "%.0f; %s" % (a8[t + " ps, 42.5 dB"]["J_per_token_devices"] * 1218.85 / _a, "{:,.0f}".format(a8[t + " ps, 42.5 dB"]["J_per_token_supply"] * 1218.85 / _a))), pair(lambda t: "%.0f to %.0f; below 1" % (0.7123 * _a / a8[t + " ps, 42.5 dB"]["J_per_token_devices"], 2.747 * _a / a8[t + " ps, 42.5 dB"]["J_per_token_devices"]))])
s = "a perfect reader, the arms' clock alone, sources in the tiers"
rows.append(["perfect reader, one slot per read", "sources in the tiers, the arms' clock alone", pair(lambda t: "%.2f" % h[(True, t, TK)]["at_1219_tokens_per_s"][s]["W_per_cm2_per_tier"]), pair(lambda t: " to ".join("%.0f" % v for v in (min(h[(True, t, TK)]["tokens_per_s_that_the_heat_allows"][s].values()), max(h[(True, t, TK)]["tokens_per_s_that_the_heat_allows"][s].values()))), " / ")])
table("tiers_heat", "Table 11. Heat in 64 tiers of the held version (%.2f cm² each). Allowed for 40 K: 0.71 W/cm² in every tier (bonded wafers), 1.48 (without wiring oxide), 2.75 (monolithic), lane physics" % M["M7"]["cm2_per_tier"], ["target", "where the 1-THz sources sit", "W/cm² per tier at 1,219 tokens/s", "tokens per second that the heat allows"], rows, DA + " on published interfaces")

c7, l7 = M["M7"]["connections_per_unit"], M["M7"]["lines"]
rows = [["tiers", "64, one block of the model each, and 4 for the output head", "the same"], ["area of a tier", "%.2f cm² (200 nm on all sides)" % M["M7"]["cm2_per_tier"], "3.97 cm² (between arms only)"], ["taps in a tier", "%.0f million, 191 million mixers" % (M["M7"]["taps_per_tier"] / 1e6), "23.9 million readers"],
        ["connections of a unit to a tier of electronics below it", "%d: 32 clock lines, 128 strip ends of the taps, 512 held nodes; a pitch of %.2f µm (%.1f µm without the held nodes)" % (c7["all"], c7["pitch_um"], c7["pitch_um_without_held_nodes"]), "3.3 µm (lane physics: 32 lines)"], ["published pitch", "0.4 µm (2023), 0.2 µm (2026), wafer to wafer (physics 18)", "-"],
        ["loss of a 1-THz line across a tier", "%.0f to %.0f dB over %.0f mm" % (1.1 * math.sqrt(M["M7"]["cm2_per_tier"] * 100), 8.6 * math.sqrt(M["M7"]["cm2_per_tier"] * 100), math.sqrt(M["M7"]["cm2_per_tier"] * 100)), "22 to 171 dB over 20 mm"],
        ["results of all taps of the largest matrix step", "%.2f Gbit, %s times the sums: converters and adders have to sit under the units" % (l7["tap_results_per_matrix_step_Mbit"] / 1e3, "{:,.0f}".format(l7["times_more_if_the_tap_results_had_to_leave"])), "not counted"], ["lines over an edge at 1,219 tokens/s", "%.0f at 1 Gbit/s for the sums" % l7["edge_lines_at_1_Gbit_s_at_1219_tokens_per_s"]["sums"], "175"],
        ["what the zigzag carries from tier to tier", "5,120 values per block, %.2f MB per token: data, not the wave" % M["M7"]["zigzag_MB_per_token"], "the same"], ["what stacking does not save", "2.46 GB of cache and state per token at 32 k; 5.1 × 10^10 decisions; 6.4 × 10^9 taps; the supply power of the 1-THz sources", "traffic, reads, readers"]]
table("tiers", "Table 12. The tiers of the held version", ["item", "now", "first sitting"], rows, DA + " on published connections")

open(P("out", "tables9.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")

# ------------------------------------------------------------------------------------------------------------ the result file
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest().upper()
src = {}
for p in (r"..\arch\result_arch.json", r"..\arch\error_model.json", r"..\check\findings.json", r"..\physics\p3_reader8.json", r"..\physics\outer_components8.json", r"..\physics\p2_noise_summary.json", r"..\physics\p2_rows_summary.json", r"..\first\result8_first.json", r"..\second\result8_second.json", r"..\design\q_d_budget.json", r"..\design\card\g_g3.json"):
    src[p.replace("..\\", "")] = sha(P(p))
RES = dict(what="Lane arch, second sitting (PLAN8.md, amendment A2): every number of the report's tables, and the full files they come from", made_by="collect9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program) unless an entry says otherwise", units="J, s, W, m-based units as named in each key; two values with a stroke are for the friction times 0.85 and 0.40 ps",
           inputs_sha256=src, tables=tables, M1=J("out", "m1_table.json") if os.path.exists(P("out", "m1_table.json")) else None, M2_error_model="error_model2.json (own file)", M2_two_bits_drawn=A2D, M3_versions=M["M3_versions"], M3_load_of_a_tap=M["M3_load_of_a_tap"], M3_A8=M["M3_A8"], M3_walk=M["M3_walk"], M3_cheapest_tap=M["M3_cheapest_tap"], M3_energy_by_part=M["M3_energy_by_part"], M3_three_forms=M["M3_three_forms"],
           M3_what_taps_do=M["M3_what_taps_do"], M4_laws=M["M4_laws"], M4_perfect_reader=M["M4_perfect_reader"], M4_against_the_card=M["M4_against_the_card"], M4_against_chips=M["M4_against_chips"], M5=C, M6=M["M6"], M7=M["M7"], M8_numbers=dict(ideal_reader=X["ideal_reader"], published_parts=X["published_parts"]), single_numbers=X, inputs=M["inputs"], host=M["host_arithmetic_J_per_token"], memory=M["memory_J_per_token"],
           tests=dict(machine_second_way=T, reader_against_physics=R.self_test(), error_model_closed_forms=E["tests_of_the_closed_forms"]))
json.dump(RES, open(P("result_arch2.json"), "w", encoding="utf-8"), indent=1)
print("tables:", len(tables), "; result_arch2.json", os.path.getsize(P("result_arch2.json")), "bytes", time.strftime("%H:%M:%S"))
