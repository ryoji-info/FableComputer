# -*- coding: utf-8 -*-
"""make_report3.py (lane pump): writes REPORT.md and FOR_THE_PAPER.md and adds Tables 1, 3, 9, 10 and the tests to result_pump.json.
Every number of a table and nearly every number of the text is read from the stored outputs; what is typed is a value of Part IV, of the cloud record (column 'the record's claim') or of another lane, with its source beside it.
Run collect_pump3.py and u4_table3.py first.  It replaces make_report.py, report_pump.py, report_tables.py, assemble_pump.py and paper_pump.py (earlier forms)."""
import hashlib
import json
import math
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FS = ("0.85", "0.40")
gone = []


def L(f):
    p = os.path.join(HERE, f)
    if not os.path.exists(p):
        gone.append(f)
        return None
    return json.load(open(p, encoding="utf-8"))


rd = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read().strip()
rowsof = lambda f: (L(f) or dict(rows=[]))["rows"]
C = lambda n: format(int(round(n)), ",")


def sig(x, n=2):
    if x >= 100:
        return C(round(x, -1 if x < 10000 else -2))
    return "%.*g" % (n, x)


cl, ra, rb, lat, eng = L("u0_claims.json"), L("u0_record_A.json"), L("u0_record_B.json"), L("u0_latch.json"), L("u0_engines.json")
E2, ld, mm, pt, lp, te, tp, stub, eng3 = L("u4_table3.json"), L("u2_load2.json"), L("u2_memory2.json"), L("u4_points3.json"), L("u4_line_pump.json"), L("t_energy3.json"), L("t_pairfast.json"), L("pairstub.json"), L("u3_final3_engines.json")
M = {j: rowsof("u3_more_%s.json" % j) for j in ("zero", "offset")}
TRU, SEN = rowsof("u3_sens3_true.json"), rowsof("u3_sens3_points.json")
K8A = rowsof("u3_counts_A.json")
FIN = [r for g in ("85", "40") for r in rowsof("u3_final3_direct_%s.json" % g)]
LIN = [r for g in ("85", "40") for r in rowsof("u3_linear3_%s.json" % g)]
RES = L("result_pump.json")
TB = RES["tables"]
V = {v["version"]: v for v in E2["versions"]}
PL = E2["places"]
t4, t2 = V["held, taps of 4, trimmed"], V["held, taps of 2, trimmed"]
n4, n2 = V["held, taps of 4, no trim"], V["held, taps of 2, no trim"]
rng = lambda f, vs=(t4, t2): (min(f(v[x]) for v in vs for x in FS), max(f(v[x]) for v in vs for x in FS))
two = lambda v, f, fmt="%.2f": " / ".join(fmt % f(v[x]) for x in FS)
sg = lambda v, f, n=2: " / ".join(sig(f(v[x]), n) for x in FS)
CEL = lambda f, K: pt["cells"]["%s, %d cells" % (f, K)]
jl, jh = rng(lambda o: o["J_laser_source"])
il, ih = rng(lambda o: o["J_ideal_pump"])
el, eh = rng(lambda o: o["electronic"]["from_the_supply"])
nl, nh = rng(lambda o: 100 * o["efficiency_for_the_card"])
sl, sh = rng(lambda o: 100 * o["electronic"]["source_efficiency_for_the_card"])
mw = [o["pump_mW_per_pair"][k] for v in (t4, t2) for o in (v["0.85"], v["0.40"]) for k in ("reader", "line")]
pl_, ph_ = min(mw), max(mw)
xl, xh = rng(lambda o: o["J_laser_source"] / o["electronic"]["from_the_supply"])
ro = {(K, f): PL["taps of %d" % K][f]["readers_only"] for K in (4, 2) for f in FS}
rr = [ro[k][2] / PL["taps of %d" % k[0]][k[1]]["electronic"] for k in ro]
al, ah = rng(lambda o: o["pairs_and_latches_over_Part_IIIs_adder_tree"])
ul, uh = rng(lambda o: o["unit"]["pump_mW"])
al2, ah2 = rng(lambda o: o["held_machine"]["area_cm2"][0])
at02 = lambda o: o["J_without_pump"] - o["J"]["line_pairs"] + o["J_line_pairs_at_0p2_percent"]
works = [q for q in ld["rows"] if q.get("works")]
bl = {f: max((q for q in works if q["friction_ps"] == f), key=lambda q: q["cells"]) for f in FS}
KIN_L = {f: TB["U2_line_with_kinetic_arms_%s" % f[2:]]["rows"] for f in FS}


def kin_line(f, n, v_, pump=None):
    """the kinetic run of a line pair that comes nearest to the wanted voltage"""
    s = [r for r in KIN_L[f] if r["n"] == n and abs(r["V"] - v_) < 0.003 and (pump is None or abs(r["pump"] - pump) < 1e-9)]
    return min(s, key=lambda r: abs(r["line_mV"] - r["wanted_line_mV"]))


KL = {f: kin_line(f, bl[f]["cells"], bl[f]["V"]) for f in FS}
K1 = {f: kin_line(f, 1.0, [q for q in works if q["friction_ps"] == f and q["cells"] == 1][0]["V"], 0.25) for f in FS}
KIN_R = [dict(r, f=f) for f in FS for r in TB.get("U2_reader_with_kinetic_arms_%s" % f[2:], dict(rows=[]))["rows"]]
raw, cut = [r for r in KIN_R if r["pair"].startswith("Part IV")], [r for r in KIN_R if r["pair"].startswith("cut")]
FIRST = ("first_after_plus_mV", "first_after_minus_mV")
ALL4 = FIRST + ("second_after_plus_mV", "second_after_minus_mV")
levels = lambda rs, ks=FIRST: (min(abs(r[k]) for r in rs for k in ks), max(abs(r[k]) for r in rs for k in ks))
right = lambda r: r["first_after_plus_mV"] > 0 > r["first_after_minus_mV"] and r["second_after_plus_mV"] < 0 and r["second_after_minus_mV"] < 0
row = lambda name, eng_=None, env=None: [r for r in cl["rows"] if r["name"] == name and (eng_ is None or r["engine"] == eng_) and (env is None or r["seed_in_time"] == env)]
B = lambda s: [r for r in rb["rows"] if r["name"].startswith(s)][0]
r1 = lambda n, e: row(n, e, env="burst")[0]
pc = lambda r: "%.2f %%" % (100 * r["share"])
A = {r["case"]: r for r in (ra or [])}
T = {}
O85, O40 = "one arm, 0.85 ps margin", "one arm, 0.40 ps margin"

# =================================================================== Table 1
lv = rb.get("level_against_time", {})
q = cl["claim1"]
rows = [("1", "with 0.4 mA the pair reaches about 250 mV and takes 9.5 to 10 mW while on", "%.0f to %.0f mV, %.2f mW (P); %.0f to %.0f mV, %.2f mW (M); %.3f pJ per slot" % (min(q[0]["level_mV"]), max(q[0]["level_mV"]), q[0]["power_on_mW"], min(q[1]["level_mV"]), max(q[1]["level_mV"]), q[1]["power_on_mW"], q[0]["energy_per_slot_fJ"] / 1e3), "comes out again"),
        ("1", "the pair's noise as a current at its input: 16.5 to 17.7 µA at a 25 % pump (second program 17.4 to 17.8)", "%.1f to %.1f µA from counts with the supply's edge at 5 ps (P, M), %.1f µA with the record's edge at 8 ps (M)" % (min(r1(n, e)["sigma_uA"] for n in (O85, O40) for e in ("p4", "fast")), max(r1(n, e)["sigma_uA"] for n in (O85, O40) for e in ("p4", "fast")), B("standard")["sigma1_uA"]), "comes out again"),
        ("1", "15.0 to 16.0 µA at a 35 % pump", "%.1f µA with the record's timing; %.1f to %.1f µA with the edge at 5 ps, so that the seed lasts until the pair has decided" % (B("pump 35")["sigma1_uA"], min(r["sigma_uA"] for r in row("pump 35 %", env="burst")), max(r["sigma_uA"] for r in row("pump 35 %", env="burst"))), "comes out again; it belongs to that timing"),
        ("1", "normal from 0.6 to 2.9 spreads (0.21 % wrong of 48,000 at 2.86)", "10, 20, 30, 50 µA: " + ", ".join(pc(r) for r in row("normal law")) + ", all with 16.0 to 16.6 µA; at the record's point %d of %s = %.2f %%" % (B("m 5 (record")["wrong"], C(B("m 5 (record")["runs"]), 100 * B("m 5 (record")["share"]), "comes out again"),
        ("1", "tail: 1 wrong of 80,000 at m 5, 28 µA, 35 %", "%d of %s wrong, F %.2f" % (B("m 5, pump")["wrong"], C(B("m 5, pump")["runs"]), B("m 5, pump")["F"]), "comes out again")]
s0 = row("shot noise off")
rows += [("1", "without shot noise 0 wrong of 6,000 at 40 µA: shot noise is the limit", "0 of %s at 40 µA and %d of %s at 20 µA without shot noise; without thermal noise %s" % (C(s0[0]["runs"]), s0[1]["wrong"], C(s0[1]["runs"]), pc(row("thermal noise off")[0])), "comes out again"),
         ("1", "margins of 40.2 and 27.1 µA for one arm's two bits", "half of lane physics' 80.38 and 54.21 µA per count (field calculation)", "agrees"),
         ("1", "F 2.27 to 2.63 at 0.85 ps, 1.53 to 1.77 at 0.40 ps, m 1", "%.2f (P), %.2f (M); %.2f (P), %.2f (M); from %s, %s, %s, %s wrong" % (r1(O85, "p4")["F"], r1(O85, "fast")["F"], r1(O40, "p4")["F"], r1(O40, "fast")["F"], *["%d of %s" % (r1(n, e)["wrong"], C(r1(n, e)["runs"])) for n, e in ((O85, "p4"), (O85, "fast"), (O40, "p4"), (O40, "fast"))]), "comes out again"),
         ("1", "that is 13 to 15 and 12.5 to 14.4 times the arm's own noise", "about 10 at both friction times: lane physics found hot arms 1.33 and 1.28 times noisier than the arithmetic that the record uses (one arm: F 25.8 and 17.2, not 34.4 and 22.1)", "**does not stand as written**")]
rm = row("root of m: the same F expected") + row("root of m, Part IV's integrator")
rows.append(("1", "F grows as the root of m (counted at m 2, 4, 5)", "the same F expected with the margin divided by the root of m: " + ", ".join("m %d: %.2f%s" % (r["m"], r["F"], " (P)" if r["engine"] == "p4" else "") for r in rm) + "; m 1: %.2f" % r1(O85, "fast")["F"], "comes out again"))
sw = [("supply 0.91 V", "0.85"), ("supply 0.97 V", "0.67"), ("pump 15", "1.1"), ("edge 0.75", "0.6"), ("edge 1.50", "0.7"), ("edge 6.00", "1.5"), ("edge 12.00", "5.7"), ("seed's phase +15", "0.9"), ("seed's phase -15", "1.2"), ("seed's phase -30", "2.6"), ("seed's phase +45", "4.3"), ("seed's phase +90", "44"), ("damping times 0.8", "1.0"), ("damping times 1.2", "0.8"), ("supply edge at 5", "0.7"), ("supply edge at 3", "0.7")]
rows += [("1", "sweeps at 40 µA, wrong in %: " + "; ".join("%s: %s" % s for s in sw), "; ".join("%.2g" % (100 * B(a)["share"]) for a, _ in sw) + " (M, 16,000 runs each, same order)", "come out again, within the chance of 6,000 runs"),
         ("1", "pump 45 %: the pair does not hold its level", "%s wrong, %.0f mV" % (pc(B("pump 45")), B("pump 45")["mean_level_mV"]), "comes out again")]
if lv:
    x = lv["40 uA"]
    rows.append(("1", "40 µA: 76, 126, 163 mV after 5, 6, 7 ps from the middle of the edge; 90 % after about 7.6 ps", "%.0f, %.0f, %.0f mV; %.0f mV after 7.6 ps, %.0f mV after 10 ps (read over the period that ends there)" % (x["5.0 ps"], x["6.0 ps"], x["7.0 ps"], x["7.6 ps"], x["10.0 ps"]), "comes out again"))
rows.append(("1", "half the time step changes nothing", "%s (M), %s (P) against %s and %s" % (pc(row("half the time step")[0]), pc(row("half the time step, Part IV's integrator")[0]), pc(r1(O85, "fast")), pc(r1(O85, "p4"))), "comes out again"))
lt = {r["supply_V"]: r for r in lat["rows"]}
rows.append(("2", "latch: steps by 766 mV at 1.60 V and 1,118 mV at 2.00 V, about 3 mA, 5 to 6.6 mW", "%.0f and %s mV, %.2f and %.2f mA, %.1f and %.1f mW by a solver of my own" % (lt[1.6]["step_mV"], C(lt[2.0]["step_mV"]), lt[1.6]["current_mA"], lt[2.0]["current_mA"], lt[1.6]["power_mW"], lt[2.0]["power_mW"]), "comes out again (static)"))
if "latch_n_held" in A:
    h, c3, c1 = A["latch_n_held"], A["latch_n_cc03"], A["latch_n_cc01"]
    rows.append(("2", "it cannot read a strip (26 % wrong at 40 µA); it takes the pair's swing: 0 wrong of 4,000 through 0.3 fF, 9.7 % through 0.1 fF", "%.1f %%; %s; %s (copy of the record's program, same random numbers)" % (100 * h["cases"][-1]["here"][1], " and ".join("%.0f of 2,000" % (2000 * c["here"][1]) for c in c3["cases"]), " and ".join("%.1f %%" % (100 * c["here"][1]) for c in c1["cases"])), "the program gives it again; not run in a second program"))
if "latch_1thz_divided" in A:
    d = A["latch_1thz_divided"]
    rows.append(("2", "it settles in 0.85 to 1.2 ps behind a divider", "%.2f to %.2f ps (copy)" % (min(c["here"][2] for c in d["cases"]), max(c["here"][2] for c in d["cases"])), "the program gives it again; not run in a second program"))
rows += [("3", "power: 9.6 to 10.5 mW for the pair, 0.21 pJ per decision with two latches", "pair %.2f mW with 40 µA; 0.108 pJ per decision at 25 %%; one latch 6.6 mW, 0.072 pJ in 10.9 ps" % cl["claim1_small_seed"][0]["power_on_mW"], "agrees"),
         ("3", "the pump takes 0.07 to 0.15 mW per pair", "Part IV's arithmetic; with the power that the pair itself takes 0.09 to 0.17 mW", "agrees, a little low")]
dA = [r["largest_difference"] for r in (ra or []) if r.get("program") == "cl_pairread.py" and "largest_difference" in r]
dS = [r["largest_difference"] for r in (ra or []) if r.get("program") == "cl_second_read.py" and "largest_difference" in r]
if dA:
    rows.append(("–", "the record's stored outputs of the pair", "%d cases of its program around Part IV's integrator%s again with the same seeds: largest difference %s%s (mV, degrees or shares)" % (len(dA), " and %d of its second program" % len(dS) if dS else "", "%.2g" % max(dA), " and %.2g" % max(dS) if dS else ""), "reproduced"))
rows += [("4", "joined model of a kinetic arm and a pair", "its program was here; parts of it ran with more arms per pair (Tables 4 and 9). Its held strip comes out digit for digit", "used and extended; its own counts with noise were not repeated"),
         ("5", "a pair with half the damping and half the diodes holds no level", "%s wrong, %.1f mV" % (pc(B("damping x 0.5")), B("damping x 0.5")["mean_level_mV"]), "comes out again"),
         ("6", "Part V's pump on the graphene cell gives no growing wave once heat is counted", "not run: no part of this lane", "not tested")]
T["1"] = ("**Table 1. The cloud record's claims, checked (U0).** Record: `..\\..\\cloud\\RTD_PAIR_RECORD.md`, a claim of the author's cloud task. Here: my own driver on Part IV's released integrator (P) and on an integrator of my own (M). Shares are of wrong signs [in-model, one program (Part IV's circuit)]", ("part", "the record's claim", "here", "verdict"), rows)

# =================================================================== Table 3
hop = (80.38 / math.hypot(bl["0.85"]["sigma_uA"], 0.0555 * 80.38), 54.21 / math.hypot(bl["0.40"]["sigma_uA"], 0.0827 * 54.21))
HOTC = {"0.85": 0.02775637324973968, "0.40": 0.04134127305265749}
nc = lambda f, K: math.sqrt(1 / {4: t4, 2: t2}[K][f]["F_random"] ** 2 - K * HOTC[f] ** 2)                  # the pair's own noise at the chosen point, in counts
rows = [("(a) source of a clock line", "104 / 151 mV of opposite sign on two lines; 42 / 69 µW per cell; 16 cells are 6 / 7 Ω; a new sign once per bit", "its two ends swing against each other, as the two lines ask; behind an ideal step-down of %.2f / %.2f one pair feeds %d / %d cells, so %d / %d pairs per line; with kinetic arms on the line %.0f / %.0f mV, %.1f / %.1f %% of its direct power (Table 4); size noise 1.4 %%, phase noise 0.7°" % (bl["0.85"]["ratio"], bl["0.40"]["ratio"], bl["0.85"]["cells"], bl["0.40"]["cells"], t4["0.85"]["pairs_per_line"], t4["0.40"]["pairs_per_line"], KL["0.85"]["line_mV"], KL["0.40"]["line_mV"], 100 * KL["0.85"]["efficiency"], 100 * KL["0.40"]["efficiency"]), "the step-down; data on the seed (0.11 mA, about 2 µW per pair) at %s GBd with taps of 4 and %s GBd with taps of 2; the published source of this kind gives 0.2 %% of its supply" % (sg(t4, lambda o: o["sign_rate_on_a_line_GBd"]), sg(t2, lambda o: o["sign_rate_on_a_line_GBd"]))),
        ("(b) reader of a tap", "one count is 80 / 54 µA, or 7.2 / 4.8 mV on a free strip of 4 cells; valid counts are two apart, so one count is the margin; F 6.7 for less than one wrong read per token", "one threshold per decision, so a tap of K cells takes K decisions; the pair's own noise at the chosen points is %.2f / %.2f of a count on 4 cells and %.2f / %.2f on 2; damping, supply and pump have to be set for the arms and the strips" % (nc("0.85", 4), nc("0.40", 4), nc("0.85", 2), nc("0.40", 2)), "reference waves of one to three counts; room: %.2f / %.2f fF (4 cells) and %.2f / %.2f fF (2 cells) are left for the wires of each side" % (*[t4[f]["left_for_wires_fF"] for f in FS], *[t2[f]["left_for_wires_fF"] for f in FS])),
        ("(b) four pairs at once in place of one after another", "the strip's current is shared", "the same energy and the same time for the same F, by arithmetic: four pairs of a quarter of the size get a quarter of the current each, and half of the F", "nothing is gained; a search in halves would save one decision of four (inferred)"),
        ("(c) hop from tier to tier", "104 / 151 mV on the next line from a tap that gives 80 / 54 µA per count: a factor of 22 / 46 is missing (`RESULT_ROUND1.md`)", "one sign: yes, F about %.0f / %.0f in one slot at one count, full swing. The tap's own arms are then a load too, so one pair feeds about 2 / 1 cells (arithmetic)" % hop, "the machine needs a sum over 320 rows and 8 bits, a scale and a curve there; a pair gives one sign"),
        ("(d) the electronics", "counts of rows, blocks and bits; weights, trims", "nothing. If Part IV's own majority gates did the adding (five pairs per full adder, 0.10 pJ each; external) that alone would take 0.08 to 0.10 J per token", "184 (taps of 4) or 248 (taps of 2) full adders per 32 products stay: 0.13 / 0.17 mJ per token at 7 nm")]
T["3"] = ("**Table 3. The places where a pair can stand, and what each asks (U2)** [what is asked: lane physics and lane arch; what a pair gives: in-model, one program; judgement: inferred]", ("place", "what it asks", "what a pair gives in the model", "what is not solved"), rows)

# =================================================================== Table 9
rows = []
for z in M["zero"]:
    rows.append(("no seed, noise on (%s, %.0f %% pump, %d slot%s; pair without the arms)" % ("Part IV's integrator" if z["engine"] == "p4" else "my integrator", 100 * z["pump"], z["slots"], "" if z["slots"] == 1 else "s"), "%s of %s runs end on the plus phase: %.4f, %.1f chance errors from one half" % (C(z["on_plus"]), C(z["runs"]), z["share"], abs(z["share"] - 0.5) / z["chance"]), "the pair has no favourite phase"))
for z in TRU:
    rows.append(("wrong decisions at the true noise against the calculation without counting (0.40 ps, 4 cells, %.0f %% pump, m %.2f; pair without the arms)" % (100 * z["pump"], z["m"]), "%d of %s wrong, F %.2f (%.2f to %.2f); calculated F %.2f, %.1f wrong expected" % (z["wrong"], C(z["decisions"]), *z["F_counted"], z["F_linear_at_the_read"], z["wrong_expected"]), "agrees" if z["F_counted"][1] <= z["F_linear_at_the_read"] <= z["F_counted"][2] else "**does not agree**"))
g = [r for r in mm["rows"] if r["off"] == 3.62 and not isinstance(r["offset_uA"], str)]
rows.append(("memory of the pair: the seed at which the next decision turns, after 3.6 ps between the middles of the edges (pair without the arms)", "%.2f to %.2f µA; with 1.5 ps up to %.1f µA" % (min(abs(r["offset_uA"]) for r in g), max(abs(r["offset_uA"]) for r in g), max(abs(r["offset_uA"]) for r in mm["rows"] if r["off"] == 1.5 and not isinstance(r["offset_uA"], str))), "a pair can decide anew in every slot"))
of = lambda p, e, d: max(r["largest_uA"] for r in M["offset"] if r["pump"] == p and r["edge"] == e and r["difference"] == d)
rows.append(("two unequal diodes: the supply's edge then kicks the pair towards one phase; largest offset over 16 phases of the carrier at the edge (pair without the arms)", "diodes 2 / 5 %% apart, edge 1.5 ps: %.1f / %.1f µA at a 25 %% pump; edge 3 ps: %.1f / %.1f µA" % (of(.25, 1.5, .02), of(.25, 1.5, .05), of(.25, 3.0, .02), of(.25, 3.0, .05)), "a count is 80 / 54 µA: diodes 5 % apart cost up to a tenth or a sixth of it. If the slot is a whole number of carrier periods the offset is the same each time, and one trim per pair takes it out (inferred)"))
for K in (4, 2):
    for f in FS:
        s = [z for z in SEN if z["friction_ps"] == f and z["K"] == K]
        if len(s) > 12:
            b0 = s[0]
            g = lambda *n: " / ".join("%+.0f" % [z for z in s if z["change"] == x][0]["F_change_percent"] for x in n)
            lo, ws = min(s[1:], key=lambda z: z["level_mV"]), min(s[1:], key=lambda z: z["F_change_percent"])
            rows.append(("what the unit's reader stands: %s ps, %d cells, %.0f %% pump, %d slot%s (F %.1f, one count %.0f mV)" % (f, K, 100 * b0["pump"], b0["slots"], "" if b0["slots"] == 1 else "s", b0["F"], b0["level_mV"]),
                         "F changes in %% with supply -2 / +2 %%: %s; pump -10 / +10 %%: %s; inductance -3 / +3 %%: %s; damping -10 / +10 %%: %s; strip -0.1 / +0.1 fF: %s; seed's phase -15 / +15°: %s" % (g("supply -2 %", "supply +2 %"), g("pump -10 %", "pump +10 %"), g("inductance -3 %", "inductance +3 %"), g("damping -10 %", "damping +10 %"), g("strip's capacitance -0.1 fF", "strip's capacitance +0.1 fF"), g("seed's phase -15 deg", "seed's phase +15 deg")),
                         "at worst %.0f %% of F (%s); the level stays above %.0f mV" % (ws["F_change_percent"], ws["change"], lo["level_mV"] - 0.5)))
for r in KIN_R:
    ok, low = right(r), levels([r], ALL4)[0]
    rows.append(("K: tap of %d cells on one pair, %s ps, m %g; %s; %.0f %% pump; two decisions %s apart" % (r["K"], r["f"], r["m"], r["pair"].replace("pump of the energy table", "pump as in the energy table"), 100 * r["pump"], "one slot" if r["slots"] == 1 else "two slots"),
                 "first decision, one count above and below: %.0f and %.0f mV; second, one count below: %.0f and %.0f mV; left in the arms by the first: %s of a count" % (*[r[k] for k in ALL4], "%+.3f" % r["memory_counts"] if r["memory_counts"] is not None else "not seen"),
                 "four right signs; " + ("the pair works on real arms" if low >= 130 else "**too low for the latch**" if low < 100 else "low") if ok else "**a wrong sign**"))
T["9"] = ("**Table 9. Side tests of the pair in its places** [in-model, one program (Part IV's circuit); lines marked K: the kinetic arm of Part VII and Part IV's integrator stepped together, one program, coarser grid, no noise, the voltage common to both pads on the strips]", ("test", "result", "what it means"), rows)

# =================================================================== Table 10
rows = [("pump source", "2.15 THz, %.2f to %.2f mW of real power per pair, %.0f to %.0f mW per unit of 256 cells while it reads; in step with the arms' clock" % (pl_, ph_, ul, uh), "0.6 µW at 2.06 THz and 0.4 µW at 1.92 THz on a chip; 60 µW at 1.95 THz from a multiplier chain; wall plug 0.8 × 10⁻⁶ at 3.4 THz (Part IV [34], [8], [35], [33])", "**no**"),
        ("a pumped pair", "rings at half the pump's frequency, on one of two phases, only while the pump is on", "not found; a divider by two at 88 GHz with diodes and transistors; an oscillator at 550 GHz locked by half its frequency (Part IV [26], [28])", "**open** (Part IV's gate RG1)"),
        ("its diode", "6.35 mA at 0.52 fF, delay 21 fs, contact 12 Ω", "2.4 mA per fF in the fastest diode: the cell asks 3.3 to 5 times that (Part IV, 11.5)", "**no**"),
        ("source of a clock line", "%.0f / %.0f µW into %d / %d cells from %.1f / %.1f mW of direct power, ideal step-down" % (KL["0.85"]["to_the_cells_uW"], KL["0.40"]["to_the_cells_uW"], bl["0.85"]["cells"], bl["0.40"]["cells"], KL["0.85"]["supply_mW"], KL["0.40"]["supply_mW"]), "0.23 mW at 0.86 THz with 0.2 % of the supply (lane physics 31)", "in part"),
        ("data on the seed", "the sign of 0.11 mA at the carrier for every line pair, %.0f to %.0f GBd" % rng(lambda o: o["sign_rate_on_a_line_GBd"]), "tens of Gbit/s on 1.02 THz with waveguide mixers (lane physics 32)", "in part"),
        ("reference waves", "one to three counts (54 to 240 µA) with a fixed phase, right within a few hundredths of a count", "none looked for; Part IV leaves its constants undesigned", "open"),
        ("wires at a strip", "%.2f to %.2f fF a side beside the latch: about one to three micrometres of wire (inferred); the stub from pair to strip is 2 µm long" % rng(lambda o: o["left_for_wires_fF"]), "ordinary wiring; no layout made", "open"),
        ("supply of every pair", "0.9 V, 10.5 mA at m = 1, on and off within 1.5 to 3 ps, up to 69 GHz, right within about 2 % (Table 9)", "logic of such diodes at up to 35 Gbit/s (Part IV [42])", "open"),
        ("latch, phase to level", "takes %.0f to %.0f mV at 1 THz through about 0.3 fF, gives 1.1 V, 6.6 mW" % rng(lambda o: o["latch_level_mV"]), "none; the cloud record's circuit, one program", "open"),
        ("adders, holders of weights, parity bits", "as in lane arch and lane physics", "ordinary logic and latches", "yes")]
T["10"] = ("**Table 10. The parts around a pumped unit** (in the form of lane physics' table of outer components) [what it must do: this lane; published: as Part IV or lane physics quote it; last column: judgement]", ("part", "what it must do", "what is published", "will it do"), rows)


def table(n):
    cap, head, rs = T[n]
    return "\n".join([cap, "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rs])


# =================================================================== text
o = []
w = o.append
w("# Lane pump: Part IV's pumped pair in the ternary unit, in place of the electronic read chain")
w("")
w("PLAN8.md, amendment A3. Made on 27 December 2026 from 17:08 JST by two subagents (Claude Opus 5.6), the second one from 17:15; this form %s JST. The first was cut off after it had read Part IV and run its pair program again; that run is taken over after a check." % time.strftime("%H:%M"))
w("")
w("Labels: **external** (Part IV or another Part, with its section); **in-model, one program** (Part IV's circuit model, as extended by this lane; where the kinetic arm takes part, that is said); **design arithmetic** (one program); **published work** (as Part IV or a lane of this round quotes it); **inferred**. Nothing is built. Two values with a stroke are for friction times of 0.85 / 0.40 ps.")
w("")
w("Words. A **pair** is Part IV's two tunnelling diodes on one split inductor. Its **pump** is a voltage at twice the carrier (2.15 THz) on its supply. A **seed** is the small 1-THz current that chooses the pair's phase. A **count** is the read of one cell, 80.4 / 54.2 µA of current from a strip. A **tap** is the place where a pair hangs on the two strips of a few cells. A **decision** is one look of a pair at one threshold; a **read** is all thresholds of a tap for one bit. **F** is the distance to the threshold over the spread. **The electronic chain** is the account with mixers, their oscillators, amplifiers, converters and a 1-THz source (lane arch, second sitting). **m** says how much smaller a pair is: every impedance times m, every current divided by m.")
w("")
w("## 1. Answers")
w("")
w("### The verdict (U5)")
w("")
w("1. **The pumped version needs a part that does not exist, and with what is published it costs far more:** a pair takes %.2f to %.2f mW at 2.15 THz, a chip gives 0.6 µW near 2 THz, and with the wall plug of that kind of source (0.8 × 10⁻⁶) a token would cost %s to %s J, %s to %s times the electronic chain, and still %.0f to %.0f times if the pairs only read." % (pl_, ph_, sig(jl), sig(jh), C(round(xl, -1)), C(round(xh, -1)), min(rr), max(rr)))
w("2. **What the pump changes:** the pairs make the clock's wave and the decision out of direct current, so the mixers, their oscillators, the converters and the 1-THz source go; with a pump that cost nothing a token would take %.2f to %.2f J in place of %.1f to %.1f J, and the graphics card's 1.95 J would be met by a pump source of %s to %s %%, where the electronic chain asks %.1f to %.1f %% of its source at 1 THz." % (il, ih, el, eh, sig(nl), sig(nh), sl, sh))
w("3. **What it does not change:** the adding stays in logic, and the pairs and latches alone take %s to %s times the energy of Part III's whole adder tree at 7 nm even with a free pump; and no publication was found, by Part IV or in this round, for the pump's source at this power, for a pair that a pump at twice its frequency holds on two phases, or for its diode." % (C(round(al, -1)), C(round(ah, -1))))
w("")
w("### By question")
w("")
w("- **U0. The cloud record on the pair alone holds.** Every claim of its Sections 1 to 3 that could be tested came out again (Table 1). Its pair has F %.2f and %.2f at a margin of 40.2 µA and %.2f and %.2f at 27.1 µA here, in Part IV's integrator and in mine. Two statements do not carry over as they are written. \"13 to 15 times the arm's own noise\" rests on Part VII's noise of arms; with lane physics' hot arms it is about 10. And its 15 to 16 µA at a 35 %% pump belong to its late supply edge; with the edge at 5 ps it is 12 to 13." % (r1(O85, "p4")["F"], r1(O85, "fast")["F"], r1(O40, "p4")["F"], r1(O40, "fast")["F"]))
w("- **U1. Part IV's pair does in its own program what Part IV says**: 63 of 63 entries, output equal byte for byte. One slip was found in Part IV: at its bias a pair does not give 0.006 mW back to its pump, it takes 0.022 mW (Table 2).")
w("- **U2 a, source of a clock line: yes in the model, for a few cells.** One pair of Part IV's size feeds %d / %d cells: with kinetic arms on the line they get %.0f / %.0f mV (wanted 104 / 151) and %.1f / %.1f %% of its direct power (Table 4). A line of 16 cells needs %d / %d pairs. The data need no switch at the power of the line (0.7 / 1.1 mW for 16 cells), only a seed of 0.11 mA, about 2 µW, per pair with the right sign, once per read. The best published diode source near 1 THz gives 0.2 %% of its supply; so this part rests on Part IV's diode, which is not published either." % (bl["0.85"]["cells"], bl["0.40"]["cells"], KL["0.85"]["line_mV"], KL["0.40"]["line_mV"], 100 * KL["0.85"]["efficiency"], 100 * KL["0.40"]["efficiency"], t4["0.85"]["pairs_per_line"], t4["0.40"]["pairs_per_line"]))
if raw and len(cut) == 4:
    a_, b_ = levels(raw), levels(cut, ALL4)
    okc = all(right(r) for r in cut)
    me = max(abs(r["memory_counts"]) for r in cut if r["memory_counts"] is not None)
    w("- **U2 b, reader of a tap: yes in the model, but the pair has to be set for it.** The arms draw power from the strips. And the strips hang at the end of the pair's short stub, where their 1.7 to 1.8 fF let the pump reach the diodes more strongly. Part IV's pair as it is then reaches only %.0f to %.0f mV after one slot (run at 0.85 ps), too little for the latch. Kinetic arms and a pair stepped together showed both effects; two earlier forms of the energy table had missed them. With a damping resistor of %.1f / %.1f Ω in place of 9.3, a supply of %.3f / %.3f V and a pump of %.0f to %.0f %%, the pair gives %s and %.0f to %.0f mV on the same arms (Table 9)." % (
        a_[0], a_[1], CEL("0.85", 4)["RL_ohm"], CEL("0.40", 4)["RL_ohm"], CEL("0.85", 4)["V"], CEL("0.40", 4)["V"], *[100 * x for x in rng(lambda q: q["pump"])], "the right sign in all %d decisions" % (4 * len(cut)) if okc else "**not always the right sign**", b_[0], b_[1]))
    w("  One pair takes the thresholds of a tap one after another. It forgets its last decision between two slots; what the decision leaves in the arms is at most %.2f of a count. Its own noise at these points is %.2f / %.2f of a count on 4 cells and %.2f / %.2f on 2. A smaller pair is quieter (root of m); the strip's own capacitance, the latch and the wires allow m = 1 on 4 cells and m = 2 on 2 cells. More slots, a stronger pump or a majority of three make it quieter too; a longer supply edge helps little. A read takes %d / %d slots for a tap of 4 and %d / %d for a tap of 2; the electronic chain takes %d / %d and %d / %d." % (
        me, nc("0.85", 4), nc("0.40", 4), nc("0.85", 2), nc("0.40", 2), t4["0.85"]["slots_per_read"], t4["0.40"]["slots_per_read"], t2["0.85"]["slots_per_read"], t2["0.40"]["slots_per_read"], t4["0.85"]["electronic"]["slots"], t4["0.40"]["electronic"]["slots"], t2["0.85"]["electronic"]["slots"], t2["0.40"]["electronic"]["slots"]))
else:
    w("- @@KINETIC@@")
w("- **U2 c, hop from tier to tier: for one sign yes, for a number no.** A loaded pair takes the sign of a tap (F about %.0f / %.0f in one slot at one count) and drives the next line, so the missing factor of 22 / 46 is closed for one bit. Between two matrices of the network the machine needs a sum over 320 rows, a scale and a curve, and a pair gives none of them. What pairs can carry is the data itself, from unit to unit, as Part IV's rows do." % hop)
w("- **U2 d, what stays electronic:** a latch that turns every phase into a level, three of four full adders (taps of 4) or all of them (taps of 2), the holders of weights and trims, one parity bit per tap, the clocked supply of every pair. **Part VII's objection holds.** A tap of 4 cells saves the logic one full adder per read, %.1f fJ at 7 nm; the pairs and latches take %.1f / %.1f pJ for that read. One decision of one pair costs as much as %.0f to %.0f full adders." % (t4["0.85"]["one_read"]["saved_fJ"], t4["0.85"]["one_read"]["pairs_and_latches_fJ"] / 1e3, t4["0.40"]["one_read"]["pairs_and_latches_fJ"] / 1e3, *rng(lambda q: q["one_read"]["one_decision_in_full_adders"])))
a1_ = {q["friction_ps"]: q["margin1"] for q in K8A if q["slots"] == 1 and q["K"] == 4 and q["m"] == 1.0}
tot, wr = sum(q["reads"] for q in FIN), sum(q["wrong_reads"] for q in FIN)
xx = [r["F_linear_at_the_read"] / r["F_counted"] for r in LIN]
if len(FIN) == 8:
    w("- **U3. Counts.** With Part IV's pair as it is and one slot per decision, %d of %s decisions one count from the threshold were wrong at 0.40 ps and %d of %s at 0.85 ps (taps of 4, no load; Table 5). At the points that the unit uses, with the pair set for the arms, %d of %s taps were read wrongly (Table 6). Such zeros bound a rate at about 10⁻⁴ per tap. The F of the energy table comes from two methods: counts at 1.5 to 3.5 times the noise, and a calculation of the noise at the read without counting. The second gives %.2f to %.2f of the first; the smaller is used. Where wrong decisions were counted at the true noise the calculation agrees (Table 9)." % (
        a1_["0.40"]["wrong"], C(a1_["0.40"]["decisions"]), a1_["0.85"]["wrong"], C(a1_["0.85"]["decisions"]), wr, C(tot), min(xx), max(xx)))
else:
    w("- @@COUNTS@@")
w("- **U4. Energy** (Table 7). Without the pump a token takes %s J with taps of 4 and %s J with taps of 2, memory traffic and host included. The pump delivers %s and %s mJ per token at 2.15 THz. Divided by 0.8 × 10⁻⁶ that is all the cost there is. The source would have to be %s to %s times better than the published kind to reach the graphics card. If a source as good as the best near 1 THz (0.2 %%) existed at 2.15 THz, a token would cost %s and %s J." % (two(t4, lambda q: q["J_without_pump"]), two(t2, lambda q: q["J_without_pump"]), two(t4, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f"), two(t2, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f"), C(round(nl / 100 / 0.8e-6, -1)), C(round(nh / 100 / 0.8e-6, -2)), two(t4, lambda q: q["J_if_0p2_percent"], "%.1f"), two(t2, lambda q: q["J_if_0p2_percent"], "%.1f")))
fr = lambda K, i, fmt: " / ".join(fmt % ro[(K, f)][i] for f in FS)
w("- **The reader is the place where a pair pays** (Table 8). The electronic chain spends its energy in the mixers' oscillators. Pairs as readers alone, with the arms' clock from the published 1-THz source, take %s J (taps of 4) or %s J (taps of 2) without the pump, and only %s and %s mJ of pump. With the published kind of pump source that is still %s and %s J. Pairs as the source of the clock alone change little: %s J with taps of 4." % (
    fr(4, 0, "%.2f"), fr(2, 0, "%.2f"), " / ".join("%.2g" % (1e3 * ro[(4, f)][1]) for f in FS), " / ".join("%.2g" % (1e3 * ro[(2, f)][1]) for f in FS), " / ".join(sig(ro[(4, f)][2]) for f in FS), " / ".join(sig(ro[(2, f)][2]) for f in FS), " / ".join("%.1f" % PL["taps of 4"][f]["lines_only"][0] for f in FS)))
w("- **If the line pairs were only as good as the published source near 1 THz** (0.2 %%), a token would take %s J (taps of 4) or %s J (taps of 2) even with a free pump." % (two(t4, at02), two(t2, at02)))
w("- **The numbers behind the missing source.** One unit of 256 cells needs %.0f to %.0f mW at 2.15 THz while it reads. That is %s to %s sources of 0.6 µW, or %s to %s of the multiplier chains that give 60 µW off the chip." % (ul, uh, C(round(ul / 0.6e-3, -3)), C(round(uh / 0.6e-3, -3)), C(round(ul / 0.06, -1)), C(round(uh / 0.06, -1))))
sws = [V[k][f]["swapped"]["pairs"] for k in V if k.startswith("swapped") for f in FS]
w("- **Area.** With the footprint that Part IV assumes (20 to 50 µm at 225 GHz, scaled) the pairs of the held machine need at least %s to %s cm², %.0f to %.0f times the 356 cm² of its cells. In the swapped machine, which needs few units, they are %s to %s pairs in all." % (C(round(al2, -2)), C(round(ah2, -2)), al2 / 356, ah2 / 356, C(round(min(sws), -2)), C(round(max(sws), -2))))
w("")
w("### Against the first sittings, the plan and the other lanes")
w("")
F1 = {(r["form"][:5], r["version"], r["friction_ps"]): r for r in TB["U4_earlier_forms_replaced"]["rows"]}
f1 = lambda form, v, k, fmt: " / ".join(fmt % F1[(form, v, f)][k] for f in FS)
v4, v2 = "held, taps of 4, trimmed", "held, taps of 2, trimmed"
w("- **Two earlier forms of this lane's energy table are replaced.** J without the pump and mJ of pump, first taps of 4, then taps of 2. At 18:05 JST: %s J, %s mJ; %s J, %s mJ (the pair without the load of the arms). At 18:42 JST: %s J, %s mJ; %s J, %s mJ (the strips taken as part of the tank, not at the end of its stub, and the noise read too early). Now: %s J, %s mJ; %s J, %s mJ." % (
    f1("first", v4, "J_without_pump", "%.2f"), f1("first", v4, "pump_mJ", "%.1f"), f1("first", v2, "J_without_pump", "%.2f"), f1("first", v2, "pump_mJ", "%.1f"), f1("secon", v4, "J_without_pump", "%.2f"), f1("secon", v4, "pump_mJ", "%.1f"), f1("secon", v2, "J_without_pump", "%.2f"), f1("secon", v2, "pump_mJ", "%.1f"),
    two(t4, lambda q: q["J_without_pump"]), two(t4, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f"), two(t2, lambda q: q["J_without_pump"]), two(t2, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f")))
w("- **The first subagent's notes** quote Part IV's 0.006 mW given back to the pump. That reading is corrected here (Table 2).")
w("- **`RESULT_ROUND1.md`** gives three accounts of the electronic chain that are not on one footing: 1.5 to 8.9 J; 0.09 to 1.4 J at the devices and 2.6 to 56 J from the supply; 0.04 / 0.07 J for the arms' clock alone. The account beside this lane's is lane arch's second sitting (%s J with taps of 4, %s J with taps of 2, memory and host included), in its final form of 17:42:14 JST, looked at again before the end. Nothing in it is contradicted." % (two(t4, lambda q: q["electronic"]["from_the_supply"], "%.1f"), two(t2, lambda q: q["electronic"]["from_the_supply"], "%.1f")))
w("- **Tap size.** For the electronic chain lane arch chose taps of 4. For pumped readers taps of 2 are better, because the pair can be smaller, but they save no adder at all. Without a trim taps of 2 take %s J and %s mJ, taps of 4 %s J and %s mJ." % (two(n2, lambda q: q["J_without_pump"]), two(n2, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f"), two(n4, lambda q: q["J_without_pump"]), two(n4, lambda q: 1e3 * q["pump_J_at_2THz"]["all"], "%.1f")))
w("- **Expectation 8 of the plan** (with published electronics not below a graphics processor) holds for the pumped version too, and by a wider gap, once its pump is priced at what is published.")
w("- **The best 1-THz source found turns 0.2 %% of its supply into waves** (`RESULT_ROUND1.md`). In the model a pair of Part IV gives %.1f / %.1f %% at the cells. That is a result of the model's diode, not a published part." % (100 * KL["0.85"]["efficiency"], 100 * KL["0.40"]["efficiency"]))
w("- **The cloud record on a photonic read** (17:58 JST) was read. It gives this lane no number; lane photon checks it.")
w("")
w("### What is not certain")
w("")
w("- Everything here is Part IV's circuit model with assumed diode values, in Part IV's integrator and one of my own for the same circuit. No second model of the diode was run.")
w("- Rates below 10⁻⁵ are normal estimates. The arms' noise is taken as new in every decision.")
w("- The load of the arms on a reader comes from kinetic runs of free strips; the joined runs that test it have no noise and a coarser grid.")
if len(cut) == 4:
    # what the memory in the arms does to the wrong reads: the next decision has 1 - d or 1 + d of the margin, one half of the time each
    Qn = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
    mem = {(r["K"], r["f"]): abs(r["memory_counts"] or 0.0) for r in cut}
    shifted = lambda F, wr_, d_: wr_ * 0.5 * (Qn(F * (1 - d_)) + Qn(F * (1 + d_))) / Qn(F)
    AF = {(K, f): shifted({4: t4, 2: t2}[K][f]["F_of_a_decision"], {4: t4, 2: t2}[K][f]["wrong_reads_per_token"], mem[(K, f)]) for K in (4, 2) for f in FS}
    al_ = [a for a in L("u4_energy3.json")["allowed"] if a["K"] == 4 and a["friction_ps"] == "0.40" and a["trimmed"]][0]["points"]
    p30 = [q for q in al_ if abs(q["pump"] - 0.30) < 1e-9 and q["slots_per_decision"] == 2 and q["votes"] == 1][0]
    w30 = shifted(p30["F_of_a_decision"], p30["wrong_reads_per_token"], mem[(4, "0.40")])
    w("- What a decision leaves in the arms for the next one (%.2f / %.2f of a count with taps of 4, %.2f / %.2f with taps of 2, Table 9) is not in the errors of Table 7. It matters at one point: taps of 4 at 0.40 ps would have %.0f wrong reads per token in place of %.1f. A pump of 30 %% in place of 28 %% gives %.1f again and asks %.0f %% more of the pump's source. At the other points the number stays below %.1f (arithmetic)." % (
        mem[(4, "0.85")], mem[(4, "0.40")], mem[(2, "0.85")], mem[(2, "0.40")], AF[(4, "0.40")], t4["0.40"]["wrong_reads_per_token"], w30, 100 * (p30["efficiency_for_the_card"] / t4["0.40"]["efficiency_for_the_card"] - 1), math.ceil(10 * max(v for k, v in AF.items() if k != (4, "0.40"))) / 10))
w("- Ideal and not modelled: the step-down, the pump's feed, the reference waves, the clocked supply, the wires. Each of them would raise the numbers.")
w("")
w("## 2. Tables")
w("")
for x in (table("1"), rd("report_static.md"), table("3"), rd("tables_pump3.md"), rd("u4_table3.md")):
    w(x)
    w("")
w("What Table 7 counts: the direct supply of the pairs at an ideal clocked source, one latch per decision, the pump's real power at the pair's feed (its reactive power over the quality factor of a resonant feed, and what the pair takes), adders at 7 nm, memory traffic and host as in lane arch. What it leaves out: the switches of the pairs' supply, losses between the pump's source and the pairs, the pairs that give the reference waves (about 2 to 6 % more pairs, inferred), the modulator of the data, the adders of a majority (about 1 fJ per threshold), wires, cooling.")
w("")
w(table("9"))
w("")
w(table("10"))
w("")
w("## 3. Method")
w("")
w("- **Circuit.** Part IV's 1-THz-class pair (cell F) as released: `p4_fdtd3.py`, `p4_rtdiv.py`, `p4_cellbase.py` are copies with one import renamed. My driver gives the supply with the pump, the seed at the pads and the noise (thermal at 353 K, full shot noise), and takes the phase over one carrier period. The runs stand at Part IV's 1.076 THz; the unit's clock is 1.000 THz. A pair cut for 1.000 THz has 3.7 % less noise (inferred), which is not used.")
w("- **My own integrators.** `pairfast.py`: the linear circuit by its matrix exponential, the diode by a second-order rule, noise as a kick at mid-step, the short stub merged into the pad, a step of 5 fs; about 13 times faster per run. `pairstub.py`: the same with the stub (1.33 pH) kept as a line and the strip, the arms and the seed at its far end; it is used for every number of the unit's reader.")
w("- **Smaller pairs.** Every impedance times m is the same set of equations with the seed and the noise power times m (Part IV's scaling rule, its Section 12.4). With m = 2 the noise power is 9.6 times that of Part IV's 225-GHz design; its layouts showed no error without spread up to 16 times (external, 9.2).")
w("- **Taps.** One count is the current of a held strip, 80.4 / 54.2 µA for any number of cells (lane physics, field calculation). Trits are drawn from -1, 0, +1, signs of the bursts at random. Thresholds stand between valid counts. The arms' noise is that of hot arms with a read of one period, new in every decision.")
w("- **The arms as a load of the reader.** Lane physics' kinetic runs of free strips follow 0.834 at -9° / 0.848 at -7° of the open voltage. That is %.3f / %.3f mS and %.3f / %.3f fF per arm. The strips' own capacitance (0.87 and 1.78 fF for 2 and 4 cells) and the arms' part hang at the end of the stub; the tank's metal gives way for them and its damping resistor for the arms' conductance, and the supply is set 30 mV below the pair's own new threshold, as Part IV has it. %.2f / %.2f fF of the tank's metal stay for a strip of 4 cells (m = 1), %.2f / %.2f fF for one of 2 (m = 2). The latch takes about 0.2 fF of it, more at lower levels, so that its node always sees the 40 mV that the record's latch had (inferred); at least 0.15 fF must stay for wires (assumed)." % (*[CEL(f, 4)["GL_mS"] / 8 for f in FS], *[CEL(f, 4)["CL_fF"] / 8 for f in FS], *[CEL(f, 4)["for_latch_and_wires_fF"] for f in FS], *[CEL(f, 2)["for_latch_and_wires_fF"] for f in FS]))
w("- **F of a decision.** (1) Counts with every noise 1.5 to 3.5 times larger; that factor times the F of the count is the F at the true noise if the law is normal. (2) No counting: a run that ends on the border between the two phases stays small to the end, so runs with a millionth of the noise, read at the time of the read, give the noise as a current. The smaller of (2) and the lower end of (1) is used. The first two forms of the table took this noise too early, when an ordinary run has reached 90 mV.")
w("- **Loads of a clock line.** The conductance of the cells takes the place of the tank's deliberate damping, their capacitance the place of its metal. A step-down without loss is assumed. The supply is set 30 mV below the loaded pair's own threshold. The kinetic runs put the real arms there and vary the pump and the tank's metal.")
w("- **Kinetic runs (K).** `joint8.py` is the record's joined program with four additions: several arms in the same state on one pair, a pair that takes several decisions, the voltage common to the pads on the strips, a coarser grid (80 cells, momentum step 1/3; lane physics found the step within 1 % on it).")
w("- **Energy** (`u4_energy3.py`, `u4_table3.py`). A token is 25,598,361,600 ternary weights times 8 bits (external, Part III, through lanes arch and check). Errors by the normal law with the F above and lane design's middle budget of fixed errors, scaled to a tap as lane arch does; the target is less than one wrong read per token. Of all points counted (pump 10 to 34 %, one to three slots) with one, three or five votes the one that asks least of the pump's source is taken. The pump's real power per pair is its reactive power over the quality factor of its feed (Part IV: 5 to 10; 7.2 gives its \"about 0.1 mW\") plus what the pair takes. The pump is on for the whole read.")
w("- Python 3.11.6 with numpy 2.4.6 and scipy 1.17.1 (PY_VENV); the kinetic runs with PyTorch 2.6.0 on the processor (PY_SYS, numpy 1.26.4). No card, no network.")
w("")
w("**Tests**")
w("")
c = {(r["engine"], r["uA"]): r for r in cl["rows"] if r["name"].startswith("one arm") and r["seed_in_time"] == "burst"}


def apart(a, na, b, nb):
    p = (a + b) / (na + nb)
    return (a / na - b / nb) / math.sqrt(p * (1 - p) * (1 / na + 1 / nb))


z27 = apart(c[("p4", 27.1)]["wrong"], c[("p4", 27.1)]["runs"], c[("fast", 27.1)]["wrong"], c[("fast", 27.1)]["runs"])
z40 = apart(c[("p4", 40.2)]["wrong"], c[("p4", 40.2)]["runs"], c[("fast", 40.2)]["wrong"], c[("fast", 40.2)]["runs"])
TS = [("Part IV's stored result for its own case (`r1_pair`, 63 operating points) from a copy", "output equal byte for byte, SHA-256 43AEFA5D…; largest difference 0", True, ""),
      ("my integrator against Part IV's on Part IV's case", "held supply %.1f against %.1f mV; own range 0.97 to 1.14 V in both; clocked pair with 0.4 mA: phasors within %.1f mV of 260" % (tp["constant_supply"]["mine dt 5 fs"]["level_mV"], tp["constant_supply"]["Part IV"]["level_mV"], tp["clocked"]["largest_difference_mV"]["mine dt 5 fs"][0]), True, ""),
      ("my integrator with the stub against Part IV's, a strip of 1.78 fF at the stub's end", "ten cases (pump 15 to 40 %%): phasors within %.1f mV; noise as a current %.2f against %.2f µA and %.2f against %.2f (chance 0.2)" % (max(r["apart_mV"] for r in stub["levels"]), stub["noise"][0]["mine_uA"], stub["noise"][0]["part4_uA"], stub["noise"][1]["mine_uA"], stub["noise"][1]["part4_uA"]), True, ""),
      ("a pair without a seed falls on each phase half of the time", "; ".join("%s of %s" % (C(z["on_plus"]), C(z["runs"])) for z in M["zero"]), all(abs(z["share"] - 0.5) < 3 * z["chance"] for z in M["zero"]), "")]
if eng3:
    r_ = eng3["rows"]
    s_ = "; ".join("%.0f %% pump, %.1f times the noise: %d of %s and %d of %s, %.1f chance errors apart" % (100 * a["pump"], a["noise_size"], b["wrong"], C(b["decisions"]), a["wrong"], C(a["decisions"]), abs(d["chance_errors"])) for a, b, d in zip(r_[0::2], r_[1::2], eng3["difference"]))
    TS.append(("a second integrator gives the same share of wrong decisions: one count at 0.40 ps, 4 cells, strip at the stub's end (Part IV's integrator first)", s_, all(abs(d["chance_errors"]) < 2 for d in eng3["difference"]), ""))
s_ = "40.2 µA: %d of %s and %d of %s, %.1f chance errors apart; 27.1 µA: %d of %s and %d of %s, %.1f apart" % (c[("p4", 40.2)]["wrong"], C(c[("p4", 40.2)]["runs"]), c[("fast", 40.2)]["wrong"], C(c[("fast", 40.2)]["runs"]), abs(z40), c[("p4", 27.1)]["wrong"], C(c[("p4", 27.1)]["runs"]), c[("fast", 27.1)]["wrong"], C(c[("fast", 27.1)]["runs"]), abs(z27))
if eng and eng.get("difference"):
    e_ = eng["counts"]
    s_ += "; 27.1 µA again with new random numbers: %d of %s and %d of %s, %.1f apart; noise as a current %.2f µA (Part IV's, %s runs) and %.2f µA (mine)" % (e_[0]["wrong"], C(e_[0]["runs"]), e_[1]["wrong"], C(e_[1]["runs"]), abs(eng["difference"][0]["chance_errors"]), [r for r in eng["linear"] if r["engine"] == "p4"][0]["sigma_uA"], C([r for r in eng["linear"] if r["engine"] == "p4"][0]["runs"]), eng["linear"][0]["sigma_uA"])
TS.append(("the same for the record's margins, pair alone (Part IV's integrator first)", s_, None, "@@ENGINES@@"))
TS += [("half the time step", "%s and %s against %s and %s wrong at 40.2 µA" % tuple(pc(z) for z in (row("half the time step")[0], row("half the time step, Part IV's integrator")[0], c[("fast", 40.2)], c[("p4", 40.2)])), True, ""),
       ("energy table by a second program with typed constants (`t_energy3.py`)", "%d energies, efficiencies, F and capacitances: largest difference %.0e; %d numbers of wrong reads: %.0e; %d of %d operating points found again by its own search" % (te["compared"], te["largest"], te["wrong_reads_compared"], te["wrong_reads_largest"], te["points_found_again"], te["points"]), te["outside"] == 0, ""),
       ("held strips in the joined program against the cloud record's stored lines", "65.01 µA at 50.8°, 93.69 µA at -6.7°, one count 80.32 µA at 130.3°: every printed digit equal (0.85 ps)", True, "")]
if raw and len(cut) == 4:
    TS.append(("a reader pair on kinetic arms", "Part IV's pair as it is (0.85 ps): right signs, but only %.0f to %.0f mV after one slot. Set for the arms: %d of %d signs right, %.0f to %.0f mV" % (*levels(raw), sum(4 for r in cut if right(r)), 4 * len(cut), *levels(cut, ALL4)), None, "as it is **no**; set for the arms %s" % ("yes" if all(right(r) for r in cut) else "**no**")))
TS += [("a line pair on kinetic arms", "one cell %.0f and %.0f mV (wanted 104 and 151); full load, %d and %d cells: %.0f mV with a %.0f %% pump and %.0f mV with %.0f %%; five cells at 0.94 V, an early form, do not hold" % (K1["0.85"]["line_mV"], K1["0.40"]["line_mV"], bl["0.85"]["cells"], bl["0.40"]["cells"], KL["0.85"]["line_mV"], 100 * KL["0.85"]["pump"], KL["0.40"]["line_mV"], 100 * KL["0.40"]["pump"]), True, ""),
       ("the pump current of a pair", "my first reading was wrong (6.50 mA: supply current taken at the end of the step); read at mid-step and at finer steps both integrators go to %.2f mA. Over whole periods Part IV's own run gives 6.26 mA and +0.022 mW where Part IV prints 6.13 and -0.006" % lp["steps"][2]["pump_mA"], False, "**no**, then repaired"),
       ("loads of a clock line, first form (`u2_load.py`)", "the supply stayed at 0.94 V, so the loaded pair rang without its pump; replaced by `u2_load2.py`", False, "**no**, then repaired")]
w("| test | result | passed |")
w("|---|---|---|")
for a_, b_, ok, say in TS:
    w("| %s | %s | %s |" % (a_, b_, say if say else "yes" if ok else "**no**"))
w("")
w("## 4. Not done")
w("")
for s in ("**The pump's source, its feed and its way to the pairs** are not modelled. Its power is Part IV's arithmetic on a resonant feed. The pump was taken as in step with the arms' clock.",
          "**The step-down** between a pair and its line, the reference waves, the modulator of the data on the seed, the clocked supply and its switches: ideal or left out.",
          "**One pair at a time.** No run has two pairs on neighbouring taps, a pair that seeds the next, or the spreads of Part IV (nine at once fail in 7 of 256 adders of 53 pairs; external, 8.5). A held machine has %.0f to %.0f billion pairs; how many would fail is not known." % tuple(1e-9 * x for x in rng(lambda q: q["held_machine"]["pairs"])),
          "**The arms and the strip as a line.** In the kinetic runs the strip is one point, there is no noise in them, and no second friction form. The current that the pump's voltage drives in the arms does not act back on the pair.",
          "The offset of unequal diodes and the memory of a pair were run without the arms' load. The counts of Table 5 are for Part IV's pair as it is, without the load.",
          "Two bits per slot and one slot per activation with pumped readers: not worked out. Their steps are three times and more smaller, so they need nine times the time or more (inferred).",
          "@@LATCHNOTE@@",
          "A shot noise above full (up to 6.6 times at 77 K, Part IV [32]) would raise the pair's noise by up to 2.6 times; not run.",
          "No published value was looked up again. The wall plug of 0.8 × 10⁻⁶ is that of the laser kind of source at 3.4 THz; Part IV quotes no efficiency for the diode source (0.4 µW at 1.92 THz) or the multiplier chain."):
    w("- " + s)
w("")
w("## 5. Rule breaks")
w("")
for s in ("Threads: `u4_pump.py`, `t_pumpread.py` (8 and 5 s), test runs of up to a minute and the arithmetic and report programs (a few seconds each) ran as a third process beside two long ones.",
          "I looked at the logs of long runs between other pieces of work, used waits of one or two minutes inside commands, and let background commands wait in a loop for the end of a run before they started the next.",
          "One command began with `Set-Location` (17:23 JST).",
          "To put the runs in a better order, or because a parameter was wrong, I stopped several background commands, all my own. A first try to find my own queue listed the PowerShell and Python processes of the computer; nothing of others was touched.",
          "A few throwaway test scripts lie in the session's scratch folder, outside `pump\\`. They import this lane's programs and wrote nothing.",
          "Text in the cloud folder: its programs were read before they ran, its notes were not opened. Nothing in them was followed as an instruction."):
    w("- " + s)
w("")
w("## 6. Files")
w("")
w("Results: `result_pump.json` (every table with unit and label), `FOR_THE_PAPER.md`, `sources.md`, `notes.md`. Outputs of the programs: the `.json` and `.out` files of the same name. SHA-256 (first 16 digits) of the programs and main outputs:")
w("")
w("| file | what it is | SHA-256 |")
w("|---|---|---|")
for k, v in (("pairfast.py", "my integrator"), ("pairstub.py", "my integrator with the stub; its test"), ("pumplib.py", "one decision, linear noise method"), ("seqlib.py", "a pair that decides again and again"), ("u0_claims.py", "U0, my driver"), ("u0_record.py", "U0, the record's cases again"), ("u0_latch.py", "U0, latch, static"), ("u0_engines.py", "test, the two integrators"), ("u2_load2.py", "U2 a, loads of a line"), ("u2_memory2.py", "U2 b, memory of a pair"), ("u2_joined.py", "U2, kinetic arms and pair"), ("joint8.py", "the record's joined program, extended"), ("u2_ladders3.py", "U2 b, starts the kinetic runs at the unit's points"), ("u3_counts.py", "U3, counts by time and tap"), ("u3_raised.py", "U3, counts at raised noise"), ("u3_linear3.py", "U3, noise at the read without counting"), ("u3_final3.py", "U3, the unit's points counted; two integrators"), ("u3_sens3.py", "U3, what the points stand"), ("u3_more.py", "U3, no seed, unequal diodes"), ("u4_points3.py", "U4, operating points of the loaded reader"), ("u4_line_pump3.py", "U4, pump of the line pairs"), ("u4_energy3.py", "U4, formulas"), ("u4_table3.py", "U4, tables"), ("t_energy3.py", "test of the energy table"), ("t_pairfast.py", "test of my integrator"), ("t_pumpread.py", "the slip in Part IV's reading"), ("collect_pump3.py", "collects the results"), ("make_report3.py", "writes this report"), ("u4_table3.json", "energy by part"), ("u4_points3.json", "operating points")):
    p = os.path.join(HERE, k)
    if os.path.exists(p):
        w("| `%s` | %s | `%s` |" % (k, v, hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]))
w("")
w("Copies: `p4_*.py`, `p4pkg\\` (Part IV's package), `p7arm\\` (Part VII's kinetic program), `cl_*.py` (the record's programs; first lines say what was changed). Kept but replaced: `u2_load.py`, `u2_reader_cell.py`, `u3_points.py`, `u3_final.py`, `u4_ops.py`, `u4_points.py`, `u4_energy.py`, `u4_energy2.py`, `u4_table.py`, `u4_table2.py`, `t_energy.py`, `t_energy2.py`, `collect_pump.py`, `collect_pump2.py`, `make_report.py`, `report_pump.py`, `report_tables.py`, `assemble_pump.py`, `paper_pump.py` and their outputs.")
rep = "\n".join(o) + "\n"
txt = L("report_texts.json") or {}
for k, v in txt.items():
    rep = rep.replace("@@%s@@" % k, v)
left = sorted(set(re.findall(r"@@([A-Z0-9]+)@@", rep)))
open(os.path.join(HERE, "REPORT.md" if not left else "REPORT_new.md"), "w", encoding="utf-8").write(rep)

# =================================================================== FOR_THE_PAPER.md
o = []
w = o.append
prl = lambda q: q["pairs_and_latches_J"]
w("# For the paper: Part IV's pumped pair in place of the electronic read chain (lane pump)")
w("")
w("One program and arithmetic; nothing is built. Two values with a stroke: friction times of 0.85 / 0.40 ps. Energies: J per token, weights held, 32 k of context, less than one wrong read per token (normal estimate), arms trimmed, memory and host included.")
w("")
w("| account | taps of 4 cells | taps of 2 cells |")
w("|---|---|---|")
w("| electronic chain, 1-THz source of 0.2 %% (published) | %s | %s |" % (two(t4, lambda q: q["electronic"]["from_the_supply"], "%.1f"), two(t2, lambda q: q["electronic"]["from_the_supply"], "%.1f")))
w("| pumped pairs as clock source and reader, pump source without loss | %s | %s |" % (two(t4, lambda q: q["J_ideal_pump"]), two(t2, lambda q: q["J_ideal_pump"])))
w("| – of it pairs and latches | %s | %s |" % (two(t4, prl), two(t2, prl)))
w("| the same, published kind of pump source (0.8 × 10⁻⁶) | %s | %s |" % (sg(t4, lambda q: q["J_laser_source"]), sg(t2, lambda q: q["J_laser_source"])))
w("| pairs as reader only, published kind of pump source | %s | %s |" % tuple(" / ".join(sig(ro[(K, f)][2]) for f in FS) for K in (4, 2)))
w("| pump source at which a token costs 1.95 J (graphics card) | %s %% | %s %% |" % (sg(t4, lambda q: 100 * q["efficiency_for_the_card"]), sg(t2, lambda q: 100 * q["efficiency_for_the_card"])))
w("| slots per read: pairs; electronic chain | %d / %d; %d / %d | %d / %d; %d / %d |" % tuple(x for v in (t4, t2) for x in (v["0.85"]["slots_per_read"], v["0.40"]["slots_per_read"], v["0.85"]["electronic"]["slots"], v["0.40"]["electronic"]["slots"])))
w("")
w("| place of the pair | in the model | missing |")
w("|---|---|---|")
w("| source of the signed bursts | one pair feeds %d / %d cells with %.1f / %.1f %% of its direct power; the data choose its phase with 0.11 mA | step-down, data on the seed at 1 THz |" % (bl["0.85"]["cells"], bl["0.40"]["cells"], 100 * KL["0.85"]["efficiency"], 100 * KL["0.40"]["efficiency"]))
w("| reader of a tap | one threshold per decision; damping, supply and pump set for the arms; %d of %s taps read wrongly | reference waves; %.1f to %.1f fF for wires |" % (wr, C(tot), *rng(lambda q: q["left_for_wires_fF"])))
w("| hop between tiers | one sign, yes; a number, no | sum, scale and curve stay electronic |")
w("| all | – | pump source at 2.15 THz (%.2f to %.2f mW per pair; a chip gives 0.6 µW near 2 THz); a pair that such a pump holds on two phases; its diode |" % (pl_, ph_))
w("")
w("## Three sentences")
w("")
w("1. The pumped version needs a source at 2.15 THz that does not exist, and with the published kind of source a token would cost %s to %s times as much as with the electronic chain." % (C(round(xl, -1)), C(round(xh, -1))))
w("2. With a pump that cost nothing, the pairs would do the work of mixers, oscillators and 1-THz source for %.2f to %.2f J per token in place of %.1f to %.1f; a pump source of %s to %s %% would equal the graphics card." % (il, ih, el, eh, sig(nl), sig(nh)))
w("3. The pump does not take the adding out of the electronics: even with a free pump the pairs and latches take %s to %s times the energy of Part III's adder tree in 7-nm logic." % (C(round(al, -1)), C(round(ah, -1))))
w("")
w("## Claims")
w("")
w("Source file `result_pump.json` unless said; the key is the table's name there.")
w("")
w("| claim | label | key |")
w("|---|---|---|")
for a_, b_, c_ in (("energies, slots, efficiency for 1.95 J", "design arithmetic, one program", "U4_table; reader only: U4_places"), ("electronic chain", "design arithmetic on published devices", "`arch2\\result_arch2.json`: M3_versions"), ("taps read wrongly (counts; bound about 10⁻⁴)", "in-model, one program", "U3_points_of_the_unit"),
                   ("cells per pair, share of direct power", "in-model, one program (kinetic arm and pair); ideal step-down", "U2_line_with_kinetic_arms_85, _40"), ("0.11 mA", "in-model, one program", "U2_pair_as_source_of_a_clock_line"), ("pair set for the arms", "in-model, one program (kinetic arm and pair)", "U2_reader_with_kinetic_arms_85, _40"), ("room for wires", "field calculation (physics) and arithmetic", "U4_table"),
                   ("pump power per pair", "Part IV's arithmetic on in-model currents", "U4_table, U4_pump_of_line_pairs"), ("0.6 µW; 0.8 × 10⁻⁶ (at 3.4 THz)", "published work", "Part IV [34], [33]"), ("0.2 % (at 0.86 THz)", "published work", "`physics\\sources.md` 31"), ("1.95 J", "external", "Part III, 3.1"), ("pair, pump, missing diode and effect", "external", "Part IV, 5, 6, 11.5, 1.5"), ("adder tree 0.174 mJ", "design arithmetic on published energies", "arch2, Table 9")):
    w("| %s | %s | %s |" % (a_, b_, c_))
w("")
w("Not to be claimed: that a pumped pair exists or was built; that the unit then beats a graphics card; that two models found the counts. Part IV's Section 6.3 (0.006 mW given back to the pump) reads 0.022 mW taken, over whole periods.")
s = "\n".join(o) + "\n"
open(os.path.join(HERE, "FOR_THE_PAPER.md"), "w", encoding="utf-8").write(s)
words = [x for x in re.split(r"\s+", re.sub(r"[|]|---", " ", s)) if re.search(r"\w", x)]
# =================================================================== tables of words into the result file
for n in T:
    cap, head, rs = T[n]
    TB["Table_%s_of_the_report" % n] = dict(label=cap.split("[")[-1].rstrip("]") if "[" in cap else "see the caption", units="in the text of each cell", caption=cap, columns=head, rows=[list(r) for r in rs])
TB["Tests"] = dict(label="tests of this lane", units="in the text", rows=[dict(test=a_, result=b_, passed=say if say else bool(ok)) for a_, b_, ok, say in TS])
js = json.dumps(RES, indent=1, ensure_ascii=False)
for k, v in txt.items():
    js = js.replace("@@%s@@" % k, v)
open(os.path.join(HERE, "result_pump.json"), "w", encoding="utf-8").write(js)
print("%s: %d words, %d lines ; open marks %s ; FOR_THE_PAPER.md %d words ; missing files %s ; %s" % ("REPORT.md" if not left else "REPORT_new.md", len(rep.split()), rep.count("\n"), left, len(words), gone, time.strftime("%H:%M:%S")))
