# -*- coding: utf-8 -*-
"""u4_table3.py (lane pump, U4): Tables 7 and 8 of the report on the third form of the arithmetic (u4_energy3.py), beside the electronic account of lane arch, second sitting.  DESIGN ARITHMETIC (one program).
The operating point of each version is the one that asks the least of the pump's source (u4_energy3.choose).
written: u4_table3.json, u4_table3.md ; printed: u4_table3.out"""
import json
import math
import os
import time

import u4_energy3 as E

HERE = os.path.dirname(os.path.abspath(__file__))
FS = E.FS
VERS = [("held, taps of 4, trimmed", 4, True, "held"), ("held, taps of 4, no trim", 4, False, "held"), ("held, taps of 2, trimmed", 2, True, "held"), ("held, taps of 2, no trim", 2, False, "held"), ("swapped, taps of 2, trimmed", 2, True, "swapped"), ("16 requests per loading, taps of 2, trimmed", 2, True, "shared"), ("swapped, taps of 4, trimmed", 4, True, "swapped")]
out = dict(what=__doc__.split("\n")[0], label="design arithmetic (one program) on in-model numbers of this lane (one program) and on published values as Part IV, lane physics and lane arch quote them", written=time.strftime("%Y-%m-%d %H:%M:%S"), arch2_sha256=json.load(open(os.path.join(HERE, "u4_energy3.json")))["arch2_sha256"], versions=[])


def arch(K, f, trim, target="less than one wrong read per token"):
    return [q for q in E.A2["M3_versions"]["rows"] if q["version"] == {4: "D4", 2: "D2"}[K] and q["friction_ps"] == f and q["trimmed"] == trim][0]["targets"][target]


for name, K, trim, form in VERS:
    v = dict(version=name, cells_per_tap=K, m=E.MK[K], trimmed=trim, form=form)
    for f in FS:
        o = E.choose(f, K, trim, form)
        lo, hi = [E.unit(f, K, o["pump"], o["slots_per_decision"], o["votes"], trim, form, Q=q) for q in (E.QHI, E.QLO)]
        o["ranges_for_Q_10_and_5"] = dict(pump_J=[lo["pump_J_at_2THz"]["all"], hi["pump_J_at_2THz"]["all"]], efficiency_for_the_card=[lo["efficiency_for_the_card"], hi["efficiency_for_the_card"]], J_laser_source=[lo["J_laser_source"], hi["J_laser_source"]], reader_mW=[lo["pump_mW_per_pair"]["reader"], hi["pump_mW_per_pair"]["reader"]], line_mW=[lo["pump_mW_per_pair"]["line"], hi["pump_mW_per_pair"]["line"]])
        a = arch(K, f, trim)
        b, rest = a["J_per_token_by_part"], E.MEM[form] + E.HOST
        o["electronic"] = dict(slots=a["slots"], from_the_supply=a["J_per_token_supply"] + rest, at_the_devices=a["J_per_token_devices"] + rest, source_efficiency_for_the_card=(b["arms"] + b["oscillator"]) / (E.CARD - b["amplifiers"] - b["converter"] - b["adders"] - rest))
        ln = E.line(f)
        o["J_line_pairs_at_0p2_percent"] = o["J"]["line_pairs"] * ln["efficiency"] / 0.002
        pr = o["J"]["reader_pairs"] + o["J"]["line_pairs"] + o["J"]["latches"]
        fa = 0.007e-12 / 8                                                      # J per full adder at 7 nm (arch2, no. 1)
        saved = {4: 1.0, 2: 0.0}[K]                                             # full adders that a tap saves per read: (248 - 184) per 256 bit products, 4 cells
        d = E.pt(f, K, o["pump"], o["slots_per_decision"])
        o["pairs_and_latches_J"] = pr
        o["one_read"] = dict(full_adders_saved=saved, saved_fJ=saved * fa * 1e15, pairs_and_latches_fJ=pr / (E.W * 8 / K) * 1e15, one_decision_of_a_pair_fJ=d["energy_fJ"] / E.MK[K], one_decision_in_full_adders=d["energy_fJ"] * 1e-15 / E.MK[K] / fa)
        o["pairs_and_latches_over_Part_IIIs_adder_tree"] = pr / 0.000174
        if form == "swapped":
            nu = E.W * 8 / 256 * o["read_time_ps"] * 1e-12 * 369
            o["swapped"] = dict(tokens_per_s=369, units=nu, pairs=nu * (o["unit"]["reader_pairs"] + o["unit"]["line_pairs"]), direct_W=pr * 369, pump_mW=o["pump_J_at_2THz"]["all"] * 369e3)
        v[f] = o
    out["versions"].append(v)

out["places"] = {}
for K in (4, 2):
    v = [q for q in out["versions"] if q["version"] == "held, taps of %d, trimmed" % K][0]
    d = {}
    for f in FS:
        o, a, ln = v[f], arch(K, f, True), E.line(f)
        b, rest = a["J_per_token_by_part"], E.MEM["held"] + E.HOST
        T = a["slots"] * E.SLOT
        n = E.W * 8 / 16 * o["pairs_per_line"]
        d[f] = dict(electronic=a["J_per_token_supply"] + rest,
                    lines_only=[b["oscillator"] / 0.002 + b["amplifiers"] + b["converter"] + b["adders"] + n * ln["supply_mW"] * 1e-3 * T + rest, n * o["pump_mW_per_pair"]["line"] * 1e-3 * T],
                    readers_only=[b["arms"] / a["slots"] * o["slots_per_read"] / 0.002 + o["J"]["reader_pairs"] + o["J"]["latches"] + E.ADD[K] + rest, o["pump_J_at_2THz"]["readers"]],
                    both=[o["J_without_pump"], o["pump_J_at_2THz"]["all"]])
        for k_ in ("lines_only", "readers_only", "both"):                       # with the published kind of pump source ; the source efficiency at which a token costs 1.95 J
            a_, b_ = d[f][k_]
            d[f][k_] = [a_, b_, a_ + b_ / E.ETA_LASER, b_ / (E.CARD - a_) if a_ < E.CARD else None]
    out["places"]["taps of %d" % K] = d
out["at_Part_IIIs_line"] = {}
for K in (4, 2):
    for f in FS:
        o = E.choose(f, K, True, target=520808)
        a = arch(K, f, True, "Part III's line")
        o["electronic"] = dict(slots=a["slots"], from_the_supply=a["J_per_token_supply"] + E.MEM["held"] + E.HOST)
        out["at_Part_IIIs_line"]["taps of %d, %s ps" % (K, f)] = o
json.dump(out, open(os.path.join(HERE, "u4_table3.json"), "w"), indent=1)

g = lambda x, n=3: ("%.*g" % (n, x)) if x < 1000 else format(int(round(x, -1 if x < 10000 else -2)), ",")
r2 = lambda c, fn, n=2: " / ".join(g(fn(c[f]), n) for f in FS)
cols = out["versions"][:4]
md = ["**Table 7. Energy per token by part, J; weights held, 32 k of context, less than one wrong read per token (normal estimate).** From the supply unless said. The electronic account is that of lane arch, second sitting, for the same version [design arithmetic (one program) on in-model numbers, one program; the electronic account on published devices]", "", "| part | " + " | ".join(c["version"].replace("held, ", "") for c in cols) + " |", "|---|" + "---|" * 4]
ln = lambda nm, fn: md.append("| %s | " % nm + " | ".join(fn(c) for c in cols) + " |")
ln("reader: pump; slots per decision; votes", lambda c: " / ".join("%.0f %%; %d; %d" % (100 * c[f]["pump"], c[f]["slots_per_decision"], c[f]["votes"]) for f in FS))
ln("level of one count, mV: on the strip; at the latch", lambda c: " / ".join("%.0f; %.0f" % (c[f]["level_mV"], c[f]["latch_level_mV"]) for f in FS))
ln("slots per read (all thresholds)", lambda c: "%d / %d" % tuple(c[f]["slots_per_read"] for f in FS))
ln("sign rate on a clock line, GBd", lambda c: r2(c, lambda o: o["sign_rate_on_a_line_GBd"]))
for k, nm in (("reader_pairs", "reader pairs, direct supply"), ("line_pairs", "line pairs, direct supply: the source of the clock"), ("latches", "latches, phase to level"), ("adders", "adders"), ("memory", "memory traffic"), ("host", "host (arithmetic alone)")):
    ln(nm, lambda c, k=k: r2(c, lambda o: o["J"][k]))
ln("**all, pump source without loss**", lambda c: "**" + r2(c, lambda o: o["J_ideal_pump"]) + "**")
ln("of it the pump at 2.15 THz, delivered, mJ (feed of quality factor 10 to 5)", lambda c: " / ".join("%.2g (%.2g to %.2g)" % (1e3 * c[f]["pump_J_at_2THz"]["all"], *[1e3 * x for x in c[f]["ranges_for_Q_10_and_5"]["pump_J"]]) for f in FS))
ln("**all, published kind of source near 2 THz (0.8 × 10⁻⁶)**", lambda c: "**" + r2(c, lambda o: o["J_laser_source"], 3) + "**")
ln("**efficiency of the source at which a token costs 1.95 J** (feed 10 to 5)", lambda c: " / ".join("**%.2g %%** (%.2g to %.2g)" % (100 * c[f]["efficiency_for_the_card"], *[100 * x for x in c[f]["ranges_for_Q_10_and_5"]["efficiency_for_the_card"]]) for f in FS))
ln("all, if a source of 0.2 % existed at 2.15 THz (published at 0.86 THz)", lambda c: r2(c, lambda o: o["J_if_0p2_percent"]))
ln("electronic account: slots per read", lambda c: "%d / %d" % tuple(c[f]["electronic"]["slots"] for f in FS))
ln("electronic account: from the supply, 1-THz source of 0.2 %", lambda c: " / ".join("%.1f" % c[f]["electronic"]["from_the_supply"] for f in FS))
ln("electronic account: at the devices, 1-THz power as delivered", lambda c: r2(c, lambda o: o["electronic"]["at_the_devices"]))
ln("electronic account: efficiency of the 1-THz source for 1.95 J", lambda c: " / ".join("%.2g %%" % (100 * c[f]["electronic"]["source_efficiency_for_the_card"]) for f in FS))
md.append("")
sw, sh = out["versions"][4], out["versions"][5]
md += ["Swapped weights change the memory traffic alone (0.26 J in place of 0.079): taps of 2 then take %s J with a pump source without loss, and the card's 1.95 J ask %s %% of the source; with 16 requests per loading they take %s J. The swapped machine at the 369 tokens per second that its memory allows has %.0f / %.0f units with %s / %s pairs, %.0f / %.0f W of direct power in pairs and latches and %.0f / %.0f mW of pump." % (r2(sw, lambda o: o["J_ideal_pump"]), " / ".join("%.2g" % (100 * sw[f]["efficiency_for_the_card"]) for f in FS), r2(sh, lambda o: o["J_ideal_pump"]), *[sw[f]["swapped"]["units"] for f in FS], *[format(int(round(sw[f]["swapped"]["pairs"], -2)), ",") for f in FS], *[sw[f]["swapped"]["direct_W"] for f in FS], *[sw[f]["swapped"]["pump_mW"] for f in FS]), ""]
P = out["places"]
pl = lambda K, k: " / ".join("%s; %s mJ; %s" % (g(P["taps of %d" % K][f][k][0]), g(1e3 * P["taps of %d" % K][f][k][1], 2), g(P["taps of %d" % K][f][k][2], 3 if P["taps of %d" % K][f][k][2] >= 100 else 2)) for f in FS)
md += ["**Table 8. What each place of the pair brings** (weights held, trimmed). J per token without the pump; the pump's energy at 2.15 THz; J per token with the published kind of pump source (0.8 × 10⁻⁶) [design arithmetic (one program)]", "", "| the pairs stand | taps of 4 | taps of 2 |", "|---|---|---|",
       "| nowhere: the electronic chain | " + " | ".join(" / ".join("%.1f" % P["taps of %d" % K][f]["electronic"] for f in FS) for K in (4, 2)) + " |",
       "| as the source of the clock lines only | " + " | ".join(pl(K, "lines_only") for K in (4, 2)) + " |", "| as the readers only (clock from the published source of 0.2 %) | " + " | ".join(pl(K, "readers_only") for K in (4, 2)) + " |", "| as both | " + " | ".join(pl(K, "both") for K in (4, 2)) + " |", ""]
open(os.path.join(HERE, "u4_table3.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md))
for v in out["versions"]:
    for f in FS:
        o = v[f]
        print("%-44s %s ps: %.0f %%, %d slot(s), vote %d, F %.2f, %.2g wrong reads per token ; pump per reader %.3f mW (%.3f to %.3f), line pair %.3f (%.3f to %.3f) ; unit %d + %d pairs, %.2f W, %.1f mW of pump = %s sources ; read: pairs and latches %.0f fJ, saves %.2f fJ ; decision %.0f fJ = %.0f full adders ; %.0f x the adder tree ; lines at 0.2 %%: %.2f J ; pairs %.3g, %.0f to %.0f cm2 ; 253 W: %.0f and %.2f tokens/s" % (
            v["version"], f, 100 * o["pump"], o["slots_per_decision"], o["votes"], o["F_of_a_decision"], o["wrong_reads_per_token"], o["pump_mW_per_pair"]["reader"], *o["ranges_for_Q_10_and_5"]["reader_mW"], o["pump_mW_per_pair"]["line"], *o["ranges_for_Q_10_and_5"]["line_mW"], o["unit"]["reader_pairs"], o["unit"]["line_pairs"], o["unit"]["direct_W"], o["unit"]["pump_mW"], format(int(round(o["unit"]["sources_of_0p6_uW"], -2)), ","),
            o["one_read"]["pairs_and_latches_fJ"], o["one_read"]["saved_fJ"], o["one_read"]["one_decision_of_a_pair_fJ"], o["one_read"]["one_decision_in_full_adders"], o["pairs_and_latches_over_Part_IIIs_adder_tree"], o["J_line_pairs_at_0p2_percent"], o["held_machine"]["pairs"], *o["held_machine"]["area_cm2"], o["tokens_per_s_at_253_W"]["ideal"], o["tokens_per_s_at_253_W"]["laser"]))
for k, o in out["at_Part_IIIs_line"].items():
    print("Part III's line, %s: %.0f %%, %d slot(s), vote %d: %d slots, %.3f J without the pump, %.2f mJ of pump, card at %.4f %%, laser %.0f J ; electronic %d slots, %.2f J" % (k, 100 * o["pump"], o["slots_per_decision"], o["votes"], o["slots_per_read"], o["J_without_pump"], 1e3 * o["pump_J_at_2THz"]["all"], 100 * o["efficiency_for_the_card"], o["J_laser_source"], o["electronic"]["slots"], o["electronic"]["from_the_supply"]))
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
