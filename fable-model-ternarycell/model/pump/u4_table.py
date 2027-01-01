# -*- coding: utf-8 -*-
"""u4_table.py (lane pump, U4): the energy per token by part for the versions of the unit, with pumped pairs and beside it the electronic account of the same version (lane arch, second sitting).  DESIGN ARITHMETIC (one program).
Uses u4_energy.py (the formulas) at chosen points of the reader.  Also: what each place of a pair brings alone, the two ends of the pump's feed (Q 5 and 10), line pairs that are only as good as the best published diode source, Part III's line as the target,
units and chip area of the swapped version, sources that one unit needs, and what a read saves in adders against what it costs.
written: u4_table.json, u4_table.md ; printed: u4_table.out"""
import json
import math
import os
import time

import u4_energy as E

HERE = os.path.dirname(os.path.abspath(__file__))
FS = ("0.85", "0.40")
VERS = [
    ("held, taps of 4, trimmed", 4, 1.25, True, "held", {"0.85": (0.94, 0.38, 1, 1), "0.40": (0.94, 0.44, 2, 1)}),
    ("held, taps of 4, no trim", 4, 1.25, False, "held", {"0.85": (0.94, 0.42, 2, 1), "0.40": (0.94, 0.43, 2, 3)}),
    ("held, taps of 2, trimmed", 2, 2.5, True, "held", {"0.85": (0.94, 0.25, 1, 1), "0.40": (0.94, 0.40, 2, 1)}),
    ("held, taps of 2, no trim", 2, 2.5, False, "held", {"0.85": (0.94, 0.30, 1, 1), "0.40": (0.94, 0.42, 2, 1)}),
    ("swapped, taps of 4, trimmed", 4, 1.25, True, "swapped", {"0.85": (0.94, 0.38, 1, 1), "0.40": (0.94, 0.44, 2, 1)}),
    ("swapped, taps of 2, trimmed", 2, 2.5, True, "swapped", {"0.85": (0.94, 0.25, 1, 1), "0.40": (0.94, 0.40, 2, 1)}),
    ("16 requests per loading, taps of 2, trimmed", 2, 2.5, True, "shared", {"0.85": (0.94, 0.25, 1, 1), "0.40": (0.94, 0.40, 2, 1)}),
]
out = dict(what=__doc__.split("\n")[0], label="design arithmetic (one program) on in-model numbers of this lane (one program) and published values as Part IV and lane physics quote them", written=time.strftime("%Y-%m-%d %H:%M:%S"), versions=[])


def elec(K, f, trim, form, target="less than one wrong read per token"):
    a = E.arch({4: "D4", 2: "D2"}[K], f, trim, target)
    return dict(slots=a["slots"], reads_and_clock_from_the_supply=a["J_per_token_supply"], all_from_the_supply=a["J_per_token_supply"] + E.MEM[form] + E.HOST, all_at_the_devices=a["J_per_token_devices"] + E.MEM[form] + E.HOST, by_part_at_the_devices=a["J_per_token_by_part"])


for name, K, m, trim, form, ch in VERS:
    v = dict(version=name, cells_per_tap=K, m=m, trimmed=trim, form=form)
    for f in FS:
        V, p, N, vo = ch[f]
        o = E.unit(f, K, m, V, p, N, vo, trim, form)
        lo, hi = E.unit(f, K, m, V, p, N, vo, trim, form, Q=E.QHI), E.unit(f, K, m, V, p, N, vo, trim, form, Q=E.QLO)
        o["pump_J_at_2THz"]["range"] = [lo["pump_J_at_2THz"]["all"], hi["pump_J_at_2THz"]["all"]]
        o["pump_mW_per_pair_range"] = dict(reader=[lo["pump_mW_per_pair"]["reader"], hi["pump_mW_per_pair"]["reader"]], line=[lo["pump_mW_per_pair"]["line"], hi["pump_mW_per_pair"]["line"]])
        o["efficiency_for_the_card_range"] = [lo["efficiency_for_the_card"], hi["efficiency_for_the_card"]]
        o["J_laser_source_range"] = [lo["J_laser_source"], hi["J_laser_source"]]
        ln = E.best_line(f)
        o["J_line_pairs_if_as_good_as_the_best_published_diode_0p2_percent"] = o["J"]["line_pairs"] * ln["efficiency"] / 0.002
        o["electronic"] = elec(K, f, trim, form)
        o["electronic"]["source_efficiency_for_the_card"] = None
        a = o["electronic"]["by_part_at_the_devices"]
        rest = E.CARD - (a["amplifiers"] + a["converter"] + a["adders"] + E.MEM[form] + E.HOST)
        o["electronic"]["source_efficiency_for_the_card"] = (a["arms"] + a["oscillator"]) / rest
        # what one read saves in adders and what it costs
        fa = 0.007e-12 / 8                                                      # J per full adder at 7 nm (arch2, no. 1)
        saved = {4: 64, 2: 0}[K] * K / 256                                      # full adders per read (248 - 184 per 32 products of 8 bits)
        pr = o["J"]["reader_pairs"] + o["J"]["line_pairs"] + o["J"]["latches"]
        o["one_read"] = dict(full_adders_saved=saved, saved_fJ=saved * fa * 1e15, pairs_and_latches_fJ=pr / (E.W * 8 / K) * 1e15, reader_decision_fJ=E.decision(V, p, N)["energy_fJ"] * vo / m, full_adders_worth_one_decision=E.decision(V, p, N)["energy_fJ"] * 1e-15 * vo / m / fa)
        o["pairs_and_latches_over_all_adders_of_Part_III"] = pr / 0.000174
        if form == "swapped":
            rate = 369
            nu = E.W * 8 / 256 * o["read_time_ps"] * 1e-12 * rate
            o["swapped"] = dict(tokens_per_s=rate, units=nu, pairs=nu * (o["unit"]["reader_pairs"] + o["unit"]["line_pairs"]), direct_W=pr * rate, chip_mm2_at_100W_per_cm2=pr * rate, pump_mW=o["pump_J_at_2THz"]["all"] * rate * 1e3, sources_of_0p6_uW=o["pump_J_at_2THz"]["all"] * rate / E.P_CHIP)
        v[f] = o
    out["versions"].append(v)

# hybrids for taps of 4 and 2, held, trimmed
out["places"] = {}
for K, name in ((4, "held, taps of 4, trimmed"), (2, "held, taps of 2, trimmed")):
    v = [q for q in out["versions"] if q["version"] == name][0]
    d = {}
    for f in FS:
        o, el = v[f], E.arch({4: "D4", 2: "D2"}[K], f, True)
        b, rest = el["J_per_token_by_part"], E.MEM["held"] + E.HOST
        ln = E.best_line(f)
        T = el["slots"] * E.SLOT
        line_dc = E.W * 8 / 16 * o["pairs_per_line"] * ln["supply_mW"] * 1e-3 * T
        line_pu = E.W * 8 / 16 * o["pairs_per_line"] * E.pump_real(0.94, 0.25, E.Q0) * T
        only_lines = dict(without_pump=b["oscillator"] / 0.002 + b["amplifiers"] + b["converter"] + b["adders"] + line_dc + rest, pump_J=line_pu)
        arms = b["arms"] / el["slots"] * o["slots_per_read"]
        only_readers = dict(without_pump=arms / 0.002 + o["J"]["reader_pairs"] + o["J"]["latches"] + E.ADD[K] + rest, pump_J=o["pump_J_at_2THz"]["readers"])
        d[f] = dict(all_electronic=el["J_per_token_supply"] + rest, pairs_as_line_source_only=only_lines, pairs_as_readers_only=only_readers, both=dict(without_pump=o["J_without_pump"], pump_J=o["pump_J_at_2THz"]["all"]))
        # oscillators of the mixers fed by pairs as well: the model's pair as a 1-THz source of its line efficiency
        d[f]["mixers_fed_by_pairs"] = dict(without_pump=(b["oscillator"] + b["arms"]) / ln["efficiency"] + b["amplifiers"] + b["converter"] + b["adders"] + rest, efficiency_used=ln["efficiency"])
    out["places"]["taps of %d" % K] = d

# Part III's line as the target: cheapest measured point
out["at_Part_IIIs_line"] = {}
for K, m in ((4, 1.25), (2, 2.5)):
    for f in FS:
        best = None
        for q in E.OPS["decision"]:
            for vo in (1, 3):
                if q["slots"] > 2:
                    continue
                o = E.unit(f, K, m, q["V"], q["pump"], q["slots"], vo, True)
                if o["wrong_reads_per_token"] <= 520808 and (best is None or o["efficiency_for_the_card"] < best["efficiency_for_the_card"]):
                    best = o
        best["electronic"] = elec(K, f, True, "held", "Part III's line")
        out["at_Part_IIIs_line"]["taps of %d, %s ps" % (K, f)] = best

json.dump(out, open(os.path.join(HERE, "u4_table.json"), "w"), indent=1)

# ---------------- tables
g = lambda x, n=3: ("%.*g" % (n, x)) if x < 1000 else format(int(round(x, -1 if x < 10000 else -2)), ",")


def r2(a, b, n=2):
    return "%s / %s" % (g(a, n), g(b, n))


md = ["**Table 7. Energy per token by part, J, 32 k of context, less than one wrong read per token (normal estimate).** Supply energy unless said. The electronic account is lane arch's second sitting for the same version [%s; electronic account: design arithmetic on published devices]" % "design arithmetic (one program) on in-model numbers, one program", ""]
cols = [q for q in out["versions"] if q["version"] in ("held, taps of 4, trimmed", "held, taps of 4, no trim", "held, taps of 2, trimmed", "held, taps of 2, no trim")]
md += ["| part | " + " | ".join(c["version"] for c in cols) + " |", "|---|" + "---|" * len(cols)]
line = lambda nm, fn: md.append("| %s | " % nm + " | ".join(fn(c) for c in cols) + " |")
line("reader: pump; slots per decision; decisions per threshold", lambda c: " / ".join("%.0f %%; %d; %d" % (100 * c[f]["pump"], c[f]["slots_per_decision"], c[f]["votes"]) for f in FS))
line("slots per read (all thresholds); sign rate on a line, GBd", lambda c: "%d / %d; %.0f / %.0f" % (c["0.85"]["slots_per_read"], c["0.40"]["slots_per_read"], c["0.85"]["sign_rate_on_a_line_GBd"], c["0.40"]["sign_rate_on_a_line_GBd"]))
for k, nm in (("reader_pairs", "reader pairs, direct supply"), ("line_pairs", "line pairs, direct supply (source of the clock)"), ("latches", "latches, phase to level"), ("adders", "adders"), ("memory", "memory traffic"), ("host", "host (arithmetic alone)")):
    line(nm, lambda c, k=k: r2(c["0.85"]["J"][k], c["0.40"]["J"][k]))
line("**all without the pump**", lambda c: "**" + r2(c["0.85"]["J_without_pump"], c["0.40"]["J_without_pump"]) + "**")
line("pump at 2.15 THz, delivered, mJ (feed of Q 10 to 5)", lambda c: " / ".join("%.2f (%.2f to %.2f)" % (1e3 * c[f]["pump_J_at_2THz"]["all"], *[1e3 * x for x in c[f]["pump_J_at_2THz"]["range"]]) for f in FS))
line("**all, ideal pump source (100 %)**", lambda c: "**" + r2(c["0.85"]["J_ideal_pump"], c["0.40"]["J_ideal_pump"]) + "**")
line("**all, published kind of source near 2 THz (0.8 × 10⁻⁶)**", lambda c: "**" + " / ".join(g(c[f]["J_laser_source"], 3) for f in FS) + "**")
line("**source efficiency at which a token costs 1.95 J** (Q 10 to 5)", lambda c: " / ".join("**%.3f %%** (%.3f to %.3f)" % (100 * c[f]["efficiency_for_the_card"], *[100 * x for x in c[f]["efficiency_for_the_card_range"]]) for f in FS))
line("all, if a source of 0.2 % existed at 2.15 THz (published at 0.86 THz)", lambda c: r2(c["0.85"]["J_if_0p2_percent"], c["0.40"]["J_if_0p2_percent"]))
line("electronic account of the same version: slots per read", lambda c: "%d / %d" % (c["0.85"]["electronic"]["slots"], c["0.40"]["electronic"]["slots"]))
line("electronic account: from the supply (1-THz source of 0.2 %)", lambda c: " / ".join("%.1f" % c[f]["electronic"]["all_from_the_supply"] for f in FS))
line("electronic account: at the devices (1-THz power as delivered)", lambda c: r2(c["0.85"]["electronic"]["all_at_the_devices"], c["0.40"]["electronic"]["all_at_the_devices"]))
line("electronic account: 1-THz source efficiency for 1.95 J", lambda c: " / ".join("%.2f %%" % (100 * c[f]["electronic"]["source_efficiency_for_the_card"]) for f in FS))
md.append("")
sw, s16 = [q for q in out["versions"] if q["version"] == "swapped, taps of 2, trimmed"][0], [q for q in out["versions"] if q["version"].startswith("16 requests")][0]
md += ["Swapped weights change the memory traffic alone: 0.26 J in place of 0.079, so taps of 2 take %s J with an ideal pump, and the card's 1.95 J ask %s %% of the source; 16 requests per loading take %s J. The swapped machine at the 369 tokens per second that its memory allows has %.0f / %.0f units, %.0f / %.0f W of direct power in its pairs and latches and %.0f / %.0f mW of pump." % (r2(sw["0.85"]["J_ideal_pump"], sw["0.40"]["J_ideal_pump"]), " / ".join("%.3f" % (100 * sw[f]["efficiency_for_the_card"]) for f in FS), r2(s16["0.85"]["J_ideal_pump"], s16["0.40"]["J_ideal_pump"]), sw["0.85"]["swapped"]["units"], sw["0.40"]["swapped"]["units"], sw["0.85"]["swapped"]["direct_W"], sw["0.40"]["swapped"]["direct_W"], sw["0.85"]["swapped"]["pump_mW"], sw["0.40"]["swapped"]["pump_mW"]), ""]
md += ["**Table 8. What each place of the pair brings** (held weights, trimmed, less than one wrong read per token; J per token without the pump, then the pump's energy at 2.15 THz in mJ) [design arithmetic (one program)]", "", "| the pairs stand | taps of 4 | taps of 2 |", "|---|---|---|"]
P = out["places"]
pl = lambda K, k: " / ".join("%s; %s mJ" % (g(P["taps of %d" % K][f][k]["without_pump"], 3), g(1e3 * P["taps of %d" % K][f][k]["pump_J"], 2)) for f in FS)
md.append("| nowhere: the electronic chain | " + " | ".join(" / ".join("%.1f" % P["taps of %d" % K][f]["all_electronic"] for f in FS) for K in (4, 2)) + " |")
md.append("| as the source of the clock lines only | " + " | ".join(pl(K, "pairs_as_line_source_only") for K in (4, 2)) + " |")
md.append("| as the readers only (clock from the published source of 0.2 %) | " + " | ".join(pl(K, "pairs_as_readers_only") for K in (4, 2)) + " |")
md.append("| as both | " + " | ".join(pl(K, "both") for K in (4, 2)) + " |")
md.append("")
open(os.path.join(HERE, "u4_table.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
for v in out["versions"]:
    for f in FS:
        o = v[f]
        print("%-44s %s ps: F %.2f, %.2g wrong reads per token ; read %.0f ps ; pump per reader %.3f mW (%.3f to %.3f), per line pair %.3f ; unit: %d + %d pairs, %.2f W direct, %.1f mW of pump = %s sources of 0.6 uW ; a read saves %.2f adders = %.2f fJ, costs %.0f fJ ; one decision = %.0f full adders ; line pairs at 0.2 %%: %.3f J%s" % (
            v["version"], f, o["F_of_a_decision"], o["wrong_reads_per_token"], o["read_time_ps"], o["pump_mW_per_pair"]["reader"], *o["pump_mW_per_pair_range"]["reader"], o["pump_mW_per_pair"]["line"], o["unit"]["reader_pairs"], o["unit"]["line_pairs"], o["unit"]["direct_W"], o["unit"]["pump_mW"], format(int(round(o["unit"]["sources_of_0p6_uW"], -2)), ","), o["one_read"]["full_adders_saved"], o["one_read"]["saved_fJ"], o["one_read"]["pairs_and_latches_fJ"], o["one_read"]["full_adders_worth_one_decision"], o["J_line_pairs_if_as_good_as_the_best_published_diode_0p2_percent"],
            " ; swapped: %.0f units, %.0f pairs, %.0f W, %.0f mW of pump" % (o["swapped"]["units"], o["swapped"]["pairs"], o["swapped"]["direct_W"], o["swapped"]["pump_mW"]) if "swapped" in o else ""))
print("held machine: pairs and area: " + " ; ".join("%s %s ps: %.3g pairs, %.0f to %.0f cm2" % (v["version"], f, v[f]["held_machine"]["pairs"], *v[f]["held_machine"]["area_cm2"]) for v in out["versions"][:4] for f in FS))
for k, o in out["at_Part_IIIs_line"].items():
    print("Part III's line, %s: pump %.0f %%, %d slot(s), vote %d: %d slots per read, %.3f J without the pump, %.2f mJ of pump, card at %.4f %%, laser %.0f J ; electronic %d slots, %.2f J" % (k, 100 * o["pump"], o["slots_per_decision"], o["votes"], o["slots_per_read"], o["J_without_pump"], 1e3 * o["pump_J_at_2THz"]["all"], 100 * o["efficiency_for_the_card"], o["J_laser_source"], o["electronic"]["slots"], o["electronic"]["all_from_the_supply"]))
print("hybrid, mixers' oscillators and clock both from pairs of the model: " + " ; ".join("%s %s ps %.2f J (efficiency %.2f %%)" % (K, f, P[K][f]["mixers_fed_by_pairs"]["without_pump"], 100 * P[K][f]["mixers_fed_by_pairs"]["efficiency_used"]) for K in P for f in FS))
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
