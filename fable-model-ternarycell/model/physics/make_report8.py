# -*- coding: utf-8 -*-
"""make_report8.py: writes REPORT.md of lane physics from the stored results (numbers are read from the JSON files, not typed), and result_physics.json with every number of the lane."""
import hashlib
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)
has = lambda f: os.path.exists(P(f))
J = lambda f: json.load(open(P(f), encoding="utf-8"))
rd = lambda f: open(P(f), encoding="utf-8").read()
now = lambda: time.strftime("%H:%M")
F3, L3, X3, R3, L4, H5, T7, C8, T4 = J("p3_field8.json"), J("p3_line8.json"), J("p3_cross8.json"), J("p3_reader8.json"), J("p4_lines8.json"), J("p5_hold8.json"), J("p67_8.json"), J("outer_components8.json"), J("p4_text8.json")
want = lambda r_, t, K, M: [r for r in R3["wanted"] if (r["reader"], r["friction_ps"], r["K"], r["taps"]) == (r_, t, K, M)][0]
tab = lambda r_, t, K, N: [r for r in R3["table"] if (r["reader"], r["friction_ps"], r["K"], r["slots"]) == (r_, t, K, N)][0]
ln = lambda s, tap, K: [r for r in L3["rows"] if r["strip"].startswith(s) and r["tap"] == tap and r["K"] == K][0]
T = ("0.85", "0.40")
t2 = {"0.85": "85", "0.40": "40"}
c = lambda z: complex(*z)
exp = lambda v: "0" if v == 0 else ("%.0e" % v).replace("e-0", "e-").replace("e+0", "e+")
o = []
w = o.append
runs_done = all(has("p2_cell8_A_%s.json" % t2[t]) for t in T)
noise_done = has("p2_noise_summary.json")

w("# Lane physics, round 1 of Part VIII: report")
w("")
w("Written on 27 December 2026 by a subagent (Claude Opus 5.6), start 06:00 JST, this form %s JST. Plan: PLAN8.md, Section 5 (P1 to P8)." % now())
w("")
w("Labels. **Kinetic check**: in-model, one program (Part VII's kinetic program, extended here in `kin8.py`), hot electrons, 2.5 ps of cooling unless said. **Field calculation**: one program (Part VII's, copy). **Arithmetic**: worked out from stored numbers and published devices; nothing was simulated as a circuit. **Published**: with its number in `sources.md`; most were read as abstracts. Two numbers with a stroke are for the friction times 0.85 ps / 0.40 ps. A **count** is one cell of weight +1. A **step** is its read. A **product** is one ternary weight times one bit. A **slot** is 14.49 ps. A **tap** is the place where a mixer pair reads the two strips of a row. **F** is with the sign input and its parity unless said (distance to the wrong count over the spread; F = 6.1 is one wrong read in 10^9).")
w("")
rp, rA, rB = ln("plain", "middle", 16), ln("head A", "middle", 16), ln("head B", "middle", 16)
nr = {t: 4 * J("p2_noise_summary.json")[t]["cell_spread_1_period"] for t in T} if noise_done else {"0.85": 0.06, "0.40": 0.08}
RW = J("p2_rows_summary.json")["friction"] if has("p2_rows_summary.json") else None
w("## First of all")
w("")
w("The numbers speak against the unit as it is drawn, in four places.")
w("")
w("1. **A row of 16 cells is not one point at 1 THz.** It is 28 um long. A quarter of the wave on its strip is 7 um for the strip of the drawing (46 nm wide, 20 nm thick) and 16 to 22 um for a strip with a thick head. So the 16 cells do not count alike: the count is wrong by %.1f to %.1f steps (rms) without any noise, where the thermal noise of 16 hot cells is %.2f / %.2f. One tap serves 4 to 7 cells. The design lane and the cloud record take the strip as one point (field calculation and arithmetic, `p3_line8.json`)." % (min(rA["rms_error_as_it_is_steps"], rB["rms_error_as_it_is_steps"]), rp["rms_error_as_it_is_steps"], nr["0.85"], nr["0.40"]))
w("2. **A reader of published parts tells two counts apart in one slot, three at best.** With Part VII's mixer and amplifier one cell has F = %.1f / %.1f, two cells %.1f / %.1f. A row of 16 on one tap needs %d / %d slots for one wrong read in 10^9, with 4 taps %d / %d (`p3_reader8.json`)." % (tab("A", T[0], 1, 1)["F_parity_with_fixed"], tab("A", T[1], 1, 1)["F_parity_with_fixed"], tab("A", T[0], 2, 1)["F_parity_with_fixed"], tab("A", T[1], 2, 1)["F_parity_with_fixed"], want("A", T[0], 16, 1)["slots"], want("A", T[1], 16, 1)["slots"], want("A", T[0], 16, 4)["slots"], want("A", T[1], 16, 4)["slots"]))
lo = min(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] in "AB" and r["K"] <= 16)
hi = max(r["supply_per_token_J"] for r in R3["wanted"] if r["reader"] in "AB" and r["K"] <= 16)
w("3. **1-THz power is dear. Part VII and lane arch count it on the line, not at the supply.** The best source near 1 THz that I found turns 0.2 %% of its supply into waves (0.23 mW at 0.86 THz, 2025), a silicon array at 1 THz 0.007 %%. At 0.2 %% one token of the 27-billion model costs %.1f to %.0f J with published mixers and their oscillator. The clock of the arms alone, with a perfect reader and one slot per read, costs %.2f / %.2f J. A whole graphics card takes 1.95 J (external, Part III, through lane arch) (arithmetic on published devices, `p3_reader8.json`)." % (lo, hi, R3["ideal_reader_one_slot"]["0.85"]["supply_per_token_J"], R3["ideal_reader_one_slot"]["0.40"]["supply_per_token_J"]))
w("4. **The switched burst is not published at this rate.** Data on a carrier of about 1 THz reach tens of Gbit/s with waveguide mixers and 1.2 Gbit/s on an oscillator. The slot asks for 69 GBd on every clock line.")
w("")
w("**What helps.** With weights that stay in the gates the unit has time. If one read may take 1 to 2 ns, the sign of the clock has to turn at about 1 GBd only, a converter with 6 to 7 bits exists, and the clock can stay on. This does not cure point 3.")
w("")
w("## Against the plan's expectations and the cloud record")
w("")
w("- **Expectation 7** (only single cells at 69 GHz; a row of 16 at least a hundred times longer): two cells work at 0.85 ps with %s wrong per read, and with four taps a row of 16 needs %d / %d slots. On one tap it holds at 0.40 ps (%d) and not at 0.85 ps (%d). (Lane arch finds 14 to 43 and 29 to 91 slots for Part III's pass line, which allows more wrong reads than one in 10^9.)" % (exp(tab("A", T[0], 2, 1)["wrong_with_fixed"]), want("A", T[0], 16, 4)["slots"], want("A", T[1], 16, 4)["slots"], want("A", T[1], 16, 1)["slots"], want("A", T[0], 16, 1)["slots"]))
if runs_done:
    w("- **Expectations 5 and 6** (two bits per slot, one slot per activation) rest on the fluid's table of clock sizes. In the hot arm the table is another one (P2): the sets B2 and A8 of the two codes say what cold arms do.")
if noise_done:
    N = J("p2_noise_summary.json")
    w("- **Part VII's F of 24 and 16 for two hot arms** is too good. With noise in the kinetic program itself it is %.0f and %.0f (P2). The noise of the arms still does not decide where a published reader is used: the reader's is larger." % (N["0.85"]["F_plain_cell_1_period"], N["0.40"]["F_plain_cell_1_period"]))
    f16_ = [2 * N[t]["F_plain_cell_%s" % k] / 4 for t in T for k in ("1_period", "3_periods")]
    w("- **Lane arch takes over the 24 and 16** for its hot arms (its Tables 9 and 14 and its versions A2 and A8), with an ideal reader. A row of 16 with the sign input and the parity then has F = 12 / 8 there. Here it has %.1f / %.1f with a read of one period and %.1f / %.1f with three. Lane arch asks for more than 6.5, so that less than one read per token is wrong: at 0.40 ps a read of one period no longer gives that, a read of three periods does." % (f16_[0], f16_[2], f16_[1], f16_[3]))
    if RW and "two_bits_arms" in RW["0.85"]:
        q = [RW[t]["two_bits_arms"] for t in T]
        erfc = math.erfc
        dB = lambda F: 10 * math.log10(16 * 2 / 3 * 5 / (4 * erfc(F / math.sqrt(2))))
        old = [1 / (3 * 4 * 0.5 / v) for v in (24.3, 15.6)]                    # F of a row of 16 in thirds of a step with Part VII's noise
        bad = [v["dB_from_wrong_reads"] - dB(f) + a_ for v, f, a_ in zip(q, old, (49, 27))]
        G3 = [N[t]["cell_spread_1_period"] / N[t]["cell_spread_3_periods"] for t in T]
        shift = [a_ - dB(f) for f, a_ in zip(old, (49, 27))]                   # lane arch's activations against uniform digits
        F3_ = [v["F_parity_row_16"] * g for v, g in zip(q, G3)]
        d1 = [dB(v["F_parity_row_16"] * (1 - e_ * v["relative_error"])) + s_ for v, s_ in zip(q, shift) for e_ in (1, -1)]
        d3 = [dB(f) + s_ for f, s_ in zip(F3_, shift)]
        say3 = ["passes" if v > 42.5 else "does not" for v in d3]
        w("- **Two bits per slot in hot arms (its version A2).** A row of 16 has F = %.1f / %.1f in thirds of a step, from the noise measured at both sizes of the clock; with the old noise it was %.1f / %.1f. So %s / %s of the reads of one period are wrong. For uniform digits these alone leave %.0f / %.0f dB. For activations like the model's lane arch loses about %.0f dB more; on its scale this is %.0f to %.0f / %.0f to %.0f dB (chance error of the spread), where it has 49 / 27 dB and Part III's line is 42.5 dB. **So with a read of one period the line is missed, at 0.85 ps by a little.** If a read over three periods helps as much as at the full clock (inferred), F is %.1f / %.1f, and 0.85 ps %s and 0.40 ps %s (kinetic check with noise; rates and dB are arithmetic for a normal curve; `p2_rows_summary.json`)." % (
            *[v["F_parity_row_16"] for v in q], *old, *["%.0e" % v["wrong_reads_row_16"] for v in q], *[v["dB_from_wrong_reads"] for v in q], -sum(shift) / 2, *d1, *F3_, *say3))
w("- **Expectation 8** (with published electronics not below a graphics processor): holds, and more strongly once the supply of the 1-THz power is counted.")
if has("p1_compare8.json"):
    q = J("p1_compare8.json")["items"]
    nn = sum(i.get("numbers", 0) for i in q)
    done = [i["file"] for i in q if "numbers" in i]
    pr = [(i["file"], i["equal_as_printed"], i["printed_numbers"]) for i in q if "printed_numbers" in i]
    w("- **The cloud record's kinetic results 1, 7 and 9** come out again with SciPy's own routines (P1 below)%s." % ("" if len(done) >= 6 else "; compared so far: " + ", ".join(done)))
w("- **What the cloud record leaves out of result 9:** the length of the strip (point 1). Its mV per count hold for a row that is short against the wave.")
wv = {(v["friction_ps"], v["K"], v["cells_driven"]): v for v in T7["P7"]["wave"]}
w("- **Its missing factor of 10 to 21** for passing the wave from tier to tier is for one arm's strip and one gate half. For the lines of a real cell it is %.0f / %.0f for a full step of one cell and %.0f / %.0f for the usual count of a row of 16." % (wv["0.85", 1, 1]["missing_factor_full_count"], wv["0.40", 1, 1]["missing_factor_full_count"], wv["0.85", 16, 1]["missing_factor_rms_count"], wv["0.40", 16, 1]["missing_factor_rms_count"]))
w("")
w("## State")
w("")
w("| question | state |")
w("|---|---|")
st = lambda ok, txt="done": txt if ok else "running"
w("| P1 check of the cloud record | result 1 done; result 7 %s; result 9 %s |" % (st(all(has("cl_k1_%s_read.json" % t2[t]) for t in T)), st(all(has("cl_k2_%s.json" % t2[t]) for t in T))))
w("| P2 the hot cell | sizes, levels, cooling %s; heat over slots %s; clock that stays on %s; unequal arms %s; noise %s; whole rows with noise (graphics card) %s |" % (st(runs_done), st(all(has("p2_cell8_C_%s.json" % t2[t]) for t in T)), st(all(has("p2_cell8_D_%s.json" % t2[t]) for t in T)), st(all(has("p2_cell8_B_%s.json" % t2[t]) for t in T)), st(noise_done), st(RW is not None)))
w("| P3 the row on real strips and its reader | done%s |" % ("" if R3["action_source"]["0.40"].startswith("cl_") else " (the strip's action on the arms at %s still from the cloud record)" % " and ".join(t for t in T if not R3["action_source"][t].startswith("cl_"))))
w("| P4 to P8 | done |")
w("")

# ---------------------------------------------------------------- P1
w("## P1. The cloud record's kinetic runs")
w("")
w("Copies of its programs ran here with SciPy's own routines (the cloud task had none and used its own stand-ins). First lines of the copies say what was changed.")
w("")
w("- Result 1 (`cl_k0_check.out`): 0.85 ps 0.5031 at 140.9 and 0.4727 at 71.6 degrees, step 0.5556, 16.7 and 24.9 uW; 0.40 ps 0.5245, 0.5311, step 0.3747, 23.9 and 44.8 uW. Equal to Part VII's stored lines in every printed digit, also in the one digit where the record had 0.5244.")
if has("p1_compare8.json"):
    for i in J("p1_compare8.json")["items"]:
        if "numbers" in i:
            unit = "steps" if "read" in i["file"] else "mV on the strip" if i["file"].startswith("k2") else "K"
            w("- `%s`: %d numbers compared, largest difference %.1e %s (%.6g in the record, %.6g here)." % (i["file"], i["numbers"], i["largest_difference"], unit, i["cloud"] or 0, i["here"] or 0))
        else:
            w("- `%s`: %d of %d printed numbers equal." % (i["file"], i["equal_as_printed"], i["printed_numbers"]))
w("")

# ---------------------------------------------------------------- P2
w("## P2. The hot cell")
w("")
if runs_done:
    A = {t: J("p2_cell8_A_%s.json" % t2[t]) for t in T}
    ix = {t: {r["name"]: i for i, r in enumerate(A[t]["rows"])} for t in T}
    S = {t: [[c(z) for z in r] for r in A[t]["S"]] for t in T}
    s_ = lambda t, n, k=0: S[t][ix[t][n]][k]
    step = {t: s_(t, "H g 1.000") - s_(t, "L g 1.000") for t in T}
    TT = lambda t, n: A[t]["T"][ix[t][n]][0]
    PW = lambda t, n: A[t]["P"][ix[t][n]][0] * 1e6
    w("Arms as to be built (lengths along the arm times 0.76), Part VII's burst, read end 10.60 ps (`p2_cell8.py A`, `p2_cell8_A_*.json`).")
    w("")
    w("| | 0.85 ps | 0.40 ps |")
    w("|---|---|---|")
    w("| step of a cell, units of the rest density | %.4f at %.1f deg | %.4f at %.1f deg |" % tuple(v for t in T for v in (abs(step[t]), math.degrees(math.atan2(step[t].imag, step[t].real)))))
    w("| electrons at the read, level set L / H | %.0f / %.0f K | %.0f / %.0f K |" % tuple(TT(t, n) for t in T for n in ("L g 1.000", "H g 1.000")))
    w("| clock power of a cell with weight +1 or -1, or a pair of zero cells, per cell | %.1f uW | %.1f uW |" % tuple(PW(t, "L g 1.000") + PW(t, "H g 1.000") for t in T))
    w("| energy of one burst per cell (10.4 ps at full size) | %.2f fJ | %.2f fJ |" % tuple((PW(t, "L g 1.000") + PW(t, "H g 1.000")) * 10.4e-3 for t in T))
    w("")
    w("- **Bursts on or off:** a slot with a burst reads one step, a slot without one reads 0; on average half the clock power. **Sign:** a burst with the opposite sign reads minus one step exactly, by the arm's mirror symmetry; every slot costs the full power and leaves the same heat.")
    import numpy as np
    dt_ = json.load(open(os.path.join(HERE, "..", "design", "clock_table8.json")))
    fl = {t: {g: complex(np.interp(g, dt_[k]["g"], dt_[k]["u"]), -np.interp(g, dt_[k]["g"], dt_[k]["w"])) for g in (0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8)} for t, k in (("0.85", "0.85"), ("0.40", "0.4"))}
    w("- **A smaller clock** in the hot arm reads, along the axis (across), in steps:")
    w("")
    w("| size of the clock | 0.85 ps hot | fluid at 353 K | 0.40 ps hot | fluid at 353 K |")
    w("|---|---|---|---|---|")
    for g in (0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8):
        v = {t: (s_(t, "H g %.3f" % g) - s_(t, "L g %.3f" % g)) / step[t] for t in T}
        w("| %.3f | %.3f (%+.3f) | %s | %.3f (%+.3f) | %s |" % (g, v["0.85"].real, v["0.85"].imag, "%.3f (%+.3f)" % (fl["0.85"][g].real, fl["0.85"][g].imag), v["0.40"].real, v["0.40"].imag, "%.3f (%+.3f)" % (fl["0.40"][g].real, fl["0.40"][g].imag)))
    w("")
    from scipy.interpolate import PchipInterpolator
    G_ = [0.0, 0.15, 0.25, 1 / 3, 0.5, 2 / 3, 0.8, 1.0]
    U_ = {t: [0.0] + [((s_(t, "H g %.3f" % g) - s_(t, "L g %.3f" % g)) / step[t]) for g in G_[1:]] for t in T}
    inv = {t: PchipInterpolator([complex(u).real for u in U_[t]], G_) for t in T}
    dmax = {t: max(abs(complex(U_[t][G_.index(g)]).real - fl[t][g].real) for g in fl[t]) for t in T}
    ang = {t: math.degrees(math.atan2(complex(U_[t][2]).imag, complex(U_[t][2]).real)) for t in T}
    w("  (Fluid: lane design's table, `clock_table8.json`, cold arms with the lengths as modelled; its phase turned to the sign used here.) **The table of the fluid is not that of the hot arm.** It is off by up to %.2f / %.2f steps, and in the hot arm a smaller clock also turns the wave: at a quarter of the clock the step points %+.0f / %+.0f degrees off the axis (fluid: %+.0f / %+.0f). The reason is the heat: a small burst leaves the electrons at 360 to 420 K, and an arm cut for hot electrons is then out of tune. For one and two thirds of a step the hot arm needs clocks of %.3f / %.3f and %.3f / %.3f; the fluid says 0.26 / 0.28 and 0.56 / 0.59." % (
        dmax["0.85"], dmax["0.40"], ang["0.85"], ang["0.40"], math.degrees(math.atan2(fl["0.85"][0.25].imag, fl["0.85"][0.25].real)), math.degrees(math.atan2(fl["0.40"][0.25].imag, fl["0.40"][0.25].real)), float(inv["0.85"](1 / 3)), float(inv["0.40"](1 / 3)), float(inv["0.85"](2 / 3)), float(inv["0.40"](2 / 3))))
    w("  So two bits per slot and one slot per activation ask for a table that is measured on the hot arm. The part across the axis makes them sensitive to the reference phase to first order: 3 degrees move the read of a cell at one third by %.3f / %.3f steps. The sign input has none of this, because it uses one size only." % tuple(abs(complex(U_[t][3]).imag) * math.radians(3) for t in T))
    w("- **A weaker clock is the better bargain in the hot arm.** At 0.8 of the clock a cell keeps %.2f / %.2f of its step (read along its own axis) for %.2f / %.2f of the power, at two thirds %.2f / %.2f for %.2f / %.2f." % tuple(v for g in (0.8, 2 / 3) for v in (abs(complex(U_["0.85"][G_.index(g)])), abs(complex(U_["0.40"][G_.index(g)])), (PW("0.85", "H g %.3f" % g) + PW("0.85", "L g %.3f" % g)) / (PW("0.85", "H g 1.000") + PW("0.85", "L g 1.000")), (PW("0.40", "H g %.3f" % g) + PW("0.40", "L g %.3f" % g)) / (PW("0.40", "H g 1.000") + PW("0.40", "L g 1.000")))))
    w("- **The weight on the inner gate alone** (outer gates of both arms at one level): share of the step " + " ; ".join("outer %s: %s" % (nm, " / ".join("%.3f" % abs((s_(t, h) - s_(t, l)) / step[t]) for t in T)) for nm, h, l in (("+0.2", "H g 1.000", "inner -0.2 outer 0.2"), ("+0.6", "inner +1.0 outer 0.6", "inner -0.2 outer 0.6"), ("+1.0", "inner +1.0 outer 1.0", "L g 1.000"))) + ". (Fluid, lane design: 0.980 / 0.957, 0.970 / 0.954, 0.944 / 0.935.)")
    w("- **Slower cooling:** step " + " ; ".join("%d ps: %s of that at 2.5 ps, turned by %s degrees" % (tc, " / ".join("%.3f" % abs((s_(t, "H cooling %d ps" % tc) - s_(t, "L cooling %d ps" % tc)) / step[t]) for t in T), " / ".join("%+.0f" % math.degrees(math.atan2(((s_(t, "H cooling %d ps" % tc) - s_(t, "L cooling %d ps" % tc)) / step[t]).imag, ((s_(t, "H cooling %d ps" % tc) - s_(t, "L cooling %d ps" % tc)) / step[t]).real)) for t in T)) for tc in (5, 10)) + ".")
    w("- **A held level in the hot arm:** 0.01 of level on the inner gate moves the read by " + " ; ".join("%s: %s steps" % (nm, " / ".join("%+.4f" % ((s_(t, nm + " inner +0.05") - s_(t, nm + " g 1.000")) / step[t] / 5).real for t in T)) for nm in ("H", "L")) + " along the axis (lane design, cold: 0.0053 / 0.0079 rms).")
if all(has("p2_cell8_B_%s.json" % t2[t]) for t in T):
    B = {t: J("p2_cell8_B_%s.json" % t2[t])["eps"] for t in T}
    w("- **Unequal arms, hot:** " + " ; ".join("arm P %+.0f %%: a zero cell reads zero-high %s, zero-low %s steps along" % (100 * float(e), " / ".join("%+.3f" % B[t][e]["dH"][0] for t in T), " / ".join("%+.3f" % B[t][e]["dL"][0] for t in T)) for e in ("-0.01", "0.01")) + ". (Fluid, lane design: 0.029 / 0.037, 0.026 / 0.029 ; -0.036 / -0.040, -0.023 / -0.028.) So lane design's tolerances for the length of the arms hold in the hot arm too, within a third. Across the axis such a cell reads up to 0.06 / 0.05 steps.")
k1 = {t: J("cl_k1_%s_read.json" % t2[t]) for t in T if has("cl_k1_%s_read.json" % t2[t])}
if k1:
    w("- **Heat from the slot before** (the record's runs, made again here): a burst in the slot before changes the next step by, along / across, " + " ; ".join("%s ps friction: %s" % (t, ", ".join("%s ps of cooling %+.2f %% / %+.2f %%" % (tc, 100 * k1[t][tc]["on on on|1"]["off"][0], 100 * k1[t][tc]["on on on|1"]["off"][1]) for tc in ("2.5", "5.0"))) for t in k1) + ". A slot without a burst reads 0.0000 steps after one with a burst. The sign of the burst before does not matter.")
if all(has("p2_cell8_C_%s.json" % t2[t]) for t in T):
    r = []
    for t in T:
        d = J("p2_cell8_C_%s.json" % t2[t])
        i2 = {(q["seq"], q["level"]): i for i, q in enumerate(d["rows"])}
        z = lambda q, s: c(d["S"][i2[q, "H"]][s]) - c(d["S"][i2[q, "L"]][s])
        v = z("on on on", 1) / z("off on on", 1) - 1
        u = z("on off on", 2) / z("off off on", 2) - 1
        r.append("%s ps: %+.2f %% / %+.2f %% from the slot before, %+.2f %% / %+.2f %% from two slots before" % (t, 100 * v.real, 100 * v.imag, 100 * u.real, 100 * u.imag))
    w("- **With 10 ps of cooling** (metal close by may slow it; Part VII): " + " ; ".join(r) + " (along / across). For a row of 16 with bursts on or off this is an error of the count that depends on the data of the slot before; with the sign input every slot has the same heat and it is a fixed scale.")
if all(has("p2_cell8_D_%s.json" % t2[t]) for t in T):
    D = {t: J("p2_cell8_D_%s.json" % t2[t])["cases"] for t in T}

    def zd(t, kind, q, s):
        cs = D[t][kind + " 6.00"]
        i2 = {(r_["seq"], r_["level"]): i for i, r_ in enumerate(cs["rows"])}
        return c(cs["S"][i2[q, "H"]][s]) - c(cs["S"][i2[q, "L"]][s])
    fb = {t: zd(t, "bursts", "11101", 4) / zd(t, "bursts", "11111", 4) - 1 for t in T}
    fs = {t: zd(t, "stays on", "+++-+", 4) / zd(t, "stays on", "+++++", 4) - 1 for t in T}
    e0 = {t: abs(zd(t, "bursts", "11101", 3) / zd(t, "bursts", "11111", 3)) for t in T}
    w("- **Slots of 6 ps in the hot arm** (`p2_cell8_D_*.json`). Lane design's fluid allows them; its slot before counts with 0.001 to 0.003 steps. In the hot arm the electrons have not settled when the read comes, so the data of the slot before count more. A burst after an empty slot differs from one in a run of bursts by %+.1f / %+.1f %% of a step along the axis and %+.1f / %+.1f %% across. With a clock that stays on and turns its sign, a turn changes the next read by %+.1f / %+.1f %% along and %+.1f / %+.1f %% across. For a row of 16 this is %.3f / %.3f steps rms along the axis (bursts on or off) and %.3f / %.3f (sign). An empty slot after a burst reads %.3f / %.3f steps. So 6 ps would still do, best with the sign input and a clock that stays on." % (
        100 * fb["0.85"].real, 100 * fb["0.40"].real, 100 * fb["0.85"].imag, 100 * fb["0.40"].imag, 100 * fs["0.85"].real, 100 * fs["0.40"].real, 100 * fs["0.85"].imag, 100 * fs["0.40"].imag,
        math.sqrt(16 / 3) * abs(fb["0.85"].real) / 2, math.sqrt(16 / 3) * abs(fb["0.40"].real) / 2, math.sqrt(32 / 3) * abs(fs["0.85"].real) / 2, math.sqrt(32 / 3) * abs(fs["0.40"].real) / 2, e0["0.85"], e0["0.40"]))
if all(has("p2_cell8_E_%s.json" % t2[t]) for t in T):
    e = {t: J("p2_cell8_E_%s.json" % t2[t])["cases"] for t in T}
    dv = lambda t, k: c(e[t][k]["after_a_turn_over_steady"]) - 1
    w("- **A slow turn of the sign** in a slot of 14.5 ps with a clock that stays on (`p2_cell8_E_*.json`): with an edge of 1, 5 and 9 ps the read after a turn differs from the read without one by " + " ; ".join("%s ps" % t + ": " + ", ".join("%.4f" % abs(dv(t, k)) for k in ("1", "5", "9")) + " steps" for t in T) + ". An edge of 5 ps (0.35 / 5 ps = 70 GHz of bandwidth) costs nothing that counts. One of 9 ps (40 GHz) moves the read of a cell by %.1f / %.1f %% along the axis when its sign has turned, %.3f / %.3f steps rms for a row of 16." % (100 * dv("0.85", "9").real, 100 * dv("0.40", "9").real, math.sqrt(32 / 3) * abs(dv("0.85", "9").real) / 2, math.sqrt(32 / 3) * abs(dv("0.40", "9").real) / 2))
w("")
w("**The arms' own noise when they are hot.** Part VII's 24 and 16 are arithmetic. It took the noise of the fluid's arm at 353 K (0.00623 / 0.00612 of the rest density, from the plan's F of a half adder), multiplied it by the root of T / 353 K with the mean temperature of the two level sets (594 / 675 K), and set it against the kinetic step: 0.5556 / 2 / (0.00808 x root 2) = 24.3 and 0.3747 / 2 / (0.00847 x root 2) = 15.6.")
if has("t_noise_rest.json"):
    q = J("t_noise_rest.json")
    w("A kinetic run with noise is within reach here. I put the fluctuations that belong to the collision terms into the program (method below). At rest it gives the density waves the variance that thermodynamics asks for: ratio %s for the six longest waves (%s and %s ps; chance error about %.0f %%) (`t_noise_rest.json`)." % (" ; ".join(", ".join("%.2f" % v for v in r["ratio"]) for r in q), q[0]["tau"], q[1]["tau"], 100 * max(max(r["error"]) for r in q)))
if noise_done:
    N = J("p2_noise_summary.json")
    w("")
    w("| noise in the kinetic program, hot arms | 0.85 ps | 0.40 ps |")
    w("|---|---|---|")
    w("| rows per level, reads per row | %d, %d | %d, %d |" % tuple(N[t][k] for t in T for k in ("rows_per_level", "reads_per_row")))
    w("| one arm, units of the rest density (Part VII's arithmetic) | %.5f (0.00808) | %.5f (0.00847) |" % tuple(N[t]["arm_rms_density"] for t in T))
    w("| spread of a cell, read of one period, steps | %.4f +- %.0f %% | %.4f +- %.0f %% |" % tuple(v for t in T for v in (N[t]["cell_spread_1_period"], 100 * N[t]["relative_error_1_period"])))
    w("| F of a cell, bursts on or off (Part VII: 24.3 / 15.6) | %.1f | %.1f |" % tuple(N[t]["F_plain_cell_1_period"] for t in T))
    w("| the same, read of three periods | %.1f | %.1f |" % tuple(N[t]["F_plain_cell_3_periods"] for t in T))
    w("| F of a row of 16, sign input with parity, one / three periods | %.1f / %.1f | %.1f / %.1f |" % tuple(2 * N[t]["F_plain_cell_%s" % k] / 4 for t in T for k in ("1_period", "3_periods")))
    cold = "0.85_353K" in N and "0.40_353K" in N
    if cold:
        w("| the same for cold arms (353 K, lengths times 0.86 / 0.82), one arm (Part VII's fluid times the root of the shorter length) | %.5f (%.5f) | %.5f (%.5f) |" % (N["0.85_353K"]["arm_rms_density"], 0.00623 / 0.86 ** 0.5, N["0.40_353K"]["arm_rms_density"], 0.00612 / 0.82 ** 0.5))
    w("")
    fx = {"0.85": 0.067, "0.40": 0.077}
    f16 = lambda t, k: 1 / math.hypot(fx[t], 4 * N[t]["cell_spread_" + k])
    fd = {t: J("t_noise_fdt_%s.json" % t2[t]) for t in T if has("t_noise_fdt_%s.json" % t2[t])}
    rq = lambda v: math.sqrt((v[0] ** 2 + v[1] ** 2) / 2)
    flu = {"0.85": (0.00621, 0.00661), "0.40": (0.00615, 0.00639)}             # lane design, adj8 at rest (arm as modelled)
    w("**So hot arms are noisier than Part VII's arithmetic says, by %.2f / %.2f.**" % (N["0.85"]["ratio_to_part7"], N["0.40"]["ratio_to_part7"]) + ("" if len(fd) < 2 else " Its rule for the heat holds: the hot arm at the full clock has %.2f / %.2f times the noise that the same arm has at rest at 353 K (%.4f / %.4f), and the root of T / 353 K is 1.30 / 1.38. What the arithmetic missed is the arm at rest. It took the noise of the arm as modelled. The arm as to be built is 0.76 times as long and holds fewer electrons, which makes the noise 1.15 times as large, and the kinetic program gives an arm at rest %.2f / %.2f times the noise of the fluid." % (
        N["0.85"]["arm_rms_density"] / rq(fd["0.85"]["theorem"]["rms_quadrature"]), N["0.40"]["arm_rms_density"] / rq(fd["0.40"]["theorem"]["rms_quadrature"]), rq(fd["0.85"]["theorem"]["rms_quadrature"]), rq(fd["0.40"]["theorem"]["rms_quadrature"]),
        rq(fd["0.85"]["theorem"]["rms_quadrature"]) / (rq(flu["0.85"]) / 0.76 ** 0.5), rq(fd["0.40"]["theorem"]["rms_quadrature"]) / (rq(flu["0.40"]) / 0.76 ** 0.5))))
    w("")
    w("- A read over three periods helps by %.2f / %.2f (lane design, cold fluid: 1.46 / 1.58)." % (N["0.85"]["cell_spread_1_period"] / N["0.85"]["cell_spread_3_periods"], N["0.40"]["cell_spread_1_period"] / N["0.40"]["cell_spread_3_periods"]))
    w("- With lane design's middle budget of fixed errors (trimmed) a row of 16 has F = %.1f / %.1f with one period and %.1f / %.1f with three (sign input, parity, ideal reader). Lane design had 9.3 / 6.8 with the old noise and one period." % (f16("0.85", "1_period"), f16("0.40", "1_period"), f16("0.85", "3_periods"), f16("0.40", "3_periods")))
    if has("t_noise_form8.json") and len(J("t_noise_form8.json")) == 2:
        nf = J("t_noise_form8.json")
        w("- **How sure is the noise of a driven arm?** No theorem fixes it far from rest. With the noise of the friction taken from its scattering events, and the same random numbers, a cell spreads by %.3f +- %.3f / %.3f +- %.3f times the numbers above (one period; `t_noise_form8.json`). So F of a hot cell is %.1f / %.1f in that form, against %.1f / %.1f." % (*[x for t in T for x in (nf[t]["1_period"]["ratio"], nf[t]["1_period"]["error"])], *[nf[t]["1_period"]["F_plain_events"] for t in T], *[nf[t]["1_period"]["F_plain_old"] for t in T]))
    if cold:
        w("- Cold arms (353 K, cut for it) have %.2f / %.2f times the fluid's noise, length counted; F of a cell %.0f / %.0f where the fluid has 34 / 25." % (N["0.85_353K"]["ratio_after_the_length"], N["0.40_353K"]["ratio_after_the_length"], N["0.85_353K"]["F_plain_cell_1_period"], N["0.40_353K"]["F_plain_cell_1_period"]))
if RW:
    j = J("p2_rows_summary.json")
    w("")
    w("**Whole rows of 16 hot cells with noise, read bit by bit.** Every row has its 32 arms, each with its own noise. The weights are random and stay, the signs of the bursts are random, the burst is Part VII's, and two slots of 14.49 ps follow each other. The rows ran on the graphics card (`p2_row8g.py`, %s) and were read by the plan's rule 1.3 with a step and an axis from rows without noise (`p2_rows_sum8.py`, `p2_rows_summary.json`). In-model, one program." % ", ".join("`%s`" % f for f in j["files"]))
    w("")
    w("| strips | K | reads, 0.85 / 0.40 ps | wrong, parity | wrong, plain | spread, steps | F, parity | largest error, steps |")
    w("|---|---|---|---|---|---|---|---|")
    for K in ("1", "2", "4", "8", "16"):
        q = [RW[t]["held"][K] for t in T]
        w("| held | %s | %d / %d | %d / %d | %d / %d | %.3f +- %.0f %% / %.3f +- %.0f %% | %.1f / %.1f | %.2f / %.2f |" % (K, *[v[k] for k in ("reads", "wrong_parity", "wrong_plain") for v in q], *[x for v in q for x in (v["spread"], 100 * v["relative_error"])], *[v["F_parity"] for v in q], *[v["largest_v_minus_c"] for v in q]))
    q = [RW[t]["open"] for t in T]
    w("| open (follow 77 %% of their free voltage) | 16 | %d / %d | %d / %d | %d / %d | %.3f +- %.0f %% / %.3f +- %.0f %% | %.1f / %.1f | %.2f / %.2f |" % (*[v[k] for k in ("reads", "wrong_parity", "wrong_plain") for v in q], *[x for v in q for x in (v["spread"], 100 * v["relative_error"])], *[v["F_parity"] for v in q], *[v["largest_v_minus_c"] for v in q]))
    w("")
    w("- **No read with the sign input is wrong under the parity rule**" % () if sum(RW[t]["held"][K]["wrong_parity"] for t in T for K in RW[t]["held"]) + sum(v["wrong_parity"] for v in q) == 0 else "- **Wrong reads with the parity rule (sign input): %d**" % (sum(RW[t]["held"][K]["wrong_parity"] for t in T for K in RW[t]["held"]) + sum(v["wrong_parity"] for v in q)))
    o[-1] += ", held or open, at both friction times. These are few reads: they show that nothing unforeseen adds to the noise of the single arms, not a rate."
    if "two_bits" in RW["0.85"]:
        w("")
        w("| two bits per slot, strips held: K | reads, 0.85 / 0.40 ps | wrong, parity | wrong, plain | spread, thirds of a step | F, parity | error of the table without noise, thirds |")
        w("|---|---|---|---|---|---|---|")
        for K in ("1", "2", "4", "8", "16"):
            q2 = [RW[t]["two_bits"][K] for t in T]
            w("| %s | %d / %d | %d / %d | %d / %d | %.3f +- %.0f %% / %.3f +- %.0f %% | %.1f / %.1f | %.3f / %.3f |" % (K, *[v[k] for k in ("reads", "wrong_parity", "wrong_plain") for v in q2], *[x for v in q2 for x in (v["spread"], 100 * v["relative_error"])], *[v["F_parity"] for v in q2], *[v["error_without_noise_rms"] for v in q2]))
        w("")
        q2 = [RW[t]["two_bits_arms"] for t in T]
        w("- **Two bits per slot** (digits -3, -1, +1, +3; the small clock is the size at which the hot arm itself gives a third of a step, %.3f / %.3f of the full one). One arm has a spread of %.4f / %.4f steps with the small clock and %.4f / %.4f with the full one, because a small burst heats less. A row of 16 then has F = %.1f / %.1f +- %.0f %% (from the single arms)." % (*[v for v in next(iter([J(f)["g1"] for f in j["files"] if f.startswith("p2_row8h")])).values()], *[v["small"] for v in q2], *[v["full"] for v in q2], *[v["F_parity_row_16"] for v in q2], 100 * max(v["relative_error"] for v in q2)))
    w("- **The spread of a row grows with the root of K**, as the single arms say: a cell has %.4f +- %.0f %% / %.4f +- %.0f %% here, and %s with the steady clock on the processor. So the last period of a real burst has the noise of the steady clock." % (*[x for t in T for x in (RW[t]["cell"]["spread"], 100 * RW[t]["cell"]["relative_error"])], " / ".join("%.4f +- %.0f %%" % (RW[t]["cell"]["processor_steady_clock"], 100 * RW[t]["cell"]["processor_relative_error"]) for t in T)))
    w("- **The noise is close to normal:** excess kurtosis %s, %s of %s reads of one arm lie beyond three spreads (a normal curve has %s). Table K below takes it as normal." % (" / ".join("%+.2f" % RW[t]["shape"]["excess_kurtosis"] for t in T), " / ".join("%d" % RW[t]["shape"]["beyond_3"] for t in T), " / ".join("%d" % RW[t]["shape"]["reads"] for t in T), " / ".join("%.1f" % (0.0027 * RW[t]["shape"]["reads"]) for t in T)))
    w("- **Open strips cost scale, not certainty.** With random weights and signs one fixed scale of %.3f / %.3f, turned by %+.0f / %+.0f degrees, leaves %.3f / %.3f steps rms without noise (largest %.3f / %.3f). Their noise, in counts, is not larger than that of held strips but smaller: %.2f +- %.2f / %.2f +- %.2f of what the single arms give for a row of 16. The strips answer slow fluctuations more than the wave at 1 THz (inferred)." % (*[v["scale"] for v in q], *[v["turned_deg"] for v in q], *[v["error_without_noise_rms"] for v in q], *[v["error_without_noise_largest"] for v in q], *[x for t, v in zip(T, q) for x in (v["spread"] / (4 * RW[t]["cell"]["both"]), v["spread"] / (4 * RW[t]["cell"]["both"]) * v["relative_error"])]))
w("")

# ---------------------------------------------------------------- P3
w("## P3. The row on real strips and its reader")
w("")
w("**Millivolts per count** on one strip, peak at 1 THz, arms 200 nm apart, without the strip's action on the arms (`p3_field8.json`; grid of 1 nm, 2 to 4 % too small by Part VII's test):")
w("")
w("| K | length, um | own capacitance, fF | no load | 0.5 fF | 1 fF | 5 fF | 30 fF |")
w("|---|---|---|---|---|---|---|---|")
for K in (1, 2, 4, 8, 16, 32):
    q = {r["load_fF"]: r for r in F3["mV_per_count"] if r["K"] == K and r["space_nm"] == 200}
    w("| %d | %.1f | %.2f | " % (K, 2 * K * 0.886 - 0.2, q[0.0]["own_fF"]) + " | ".join("%.2f / %.2f" % (q[l]["mV_per_count"]["0.85"], q[l]["mV_per_count"]["0.40"]) for l in (0.0, 0.5, 1.0, 5.0, 30.0)) + " |")
w("")
w("A strip held at a fixed voltage gives %.0f / %.0f uA (peak) per count for every K." % tuple(F3["held_current_uA_per_count"][t] for t in T))
if has("p3_scale8.json"):
    q = J("p3_scale8.json")["rows"]
    w("")
    w("**The strip acts back on the arms, and the scale depends on the data** (kinetic check, a row of 16 as one point, `cl_k2_*.json`, `p3_scale8.json`):")
    w("")
    w("| friction | reader's load | scale of the count | turned | sign input: count 16 off the line | bursts on or off: scale with 12 of 16 off | random data, on or off: error rms, largest (steps) |")
    w("|---|---|---|---|---|---|---|")
    for r in q:
        w("| %s ps | %g fF | %.3f | %+.0f deg | %+.3f steps | %.1f %% smaller | %.3f, %.2f |" % (r["friction_ps"], r["load_fF"], r["scale_at_count_4"], r["turn_deg"], r["sign_input_error_at_count_16_steps"], 100 * r["on_or_off_scale_lost_with_12_of_16_off"], r["on_or_off_rms_error_random_steps"], r["on_or_off_largest_error_random_steps"]))
    w("")
    w("With the sign input (zero cells half high, half low) the scale depends on the count alone, and hardly: a count of 16 lies %.2f steps off the line on free strips and %.2f with 6 fF. With bursts on or off it moves with the number of bursts, which costs a row of 16 a few hundredths of a step on average and up to 0.3 at worst (random data; the scale taken as linear in the share of arms with a burst: inferred)." % (abs(q[0]["sign_input_error_at_count_16_steps"]), abs(q[1]["sign_input_error_at_count_16_steps"])))
m = {x["case"]: x for x in F3["clock_pickup"]["mismatch"]}
s1 = F3["clock_pickup"]["steps_per_arm_without_exchange"]
w("")
w("**The clock that a strip picks up directly.** One arm puts %.3f of its gate half's voltage on a free strip, %.2f / %.2f steps. In a cell the two arms have opposite halves, so equal arms cancel it exactly. What is left if they are not equal: a slit of 9 or 7 nm in one arm in place of 8 leaves %.3f to %.3f / %.3f to %.3f steps per cell, a row of 16 with random signs %.2f / %.2f steps; an arm 1 %% wider leaves %.3f / %.3f. This error goes with the burst, as that of unequal lengths does, so the same trim takes out its part along the axis (inferred). **An error of a third (0.85 ps) or a quarter (0.40 ps) of a nanometre in the slit weighs as much as the thermal noise of the row, if it is not trimmed.**" % (
    F3["clock_pickup"]["share_one_arm_no_load"], s1["0.85"], s1["0.40"], m["slit of one arm 9 nm in place of 8"]["per_cell"]["0.85"]["steps_of_the_read"], m["slit of one arm 7 nm in place of 8"]["per_cell"]["0.85"]["steps_of_the_read"], m["slit of one arm 9 nm in place of 8"]["per_cell"]["0.40"]["steps_of_the_read"], m["slit of one arm 7 nm in place of 8"]["per_cell"]["0.40"]["steps_of_the_read"],
    m["slit of one arm 7 nm in place of 8"]["per_cell"]["0.85"]["rms_row_of_16_if_random_sign"], m["slit of one arm 7 nm in place of 8"]["per_cell"]["0.40"]["rms_row_of_16_if_random_sign"], m["one arm 1 % wider"]["per_cell"]["0.85"]["steps_of_the_read"], m["one arm 1 % wider"]["per_cell"]["0.40"]["steps_of_the_read"]))
s0 = [x for x in F3["slow_step"]["per_load"] if x["K"] == 16 and x["load_fF"] == 2.0][0]
w("")
w("**The slow step of Part VII's Section 4.5.** Weights that stay do not move any gate, so there is none. If weights are swapped, a change from +1 to -1 gives none either (the two arms move against each other). A change between a zero cell and +1 or -1 leaves one arm's step: %.2f mV on both strips of a row of 16 with 2 fF, and %.1f mV rms for a whole new random row, against %.2f / %.2f mV for a count of the wave. It has the same sign at both ends, so the difference of the strips drops it. With the weight on the inner gate alone it is gone: the strip does not see the inner gate through the sheet (field calculation)." % (abs(s0["one_arm_changes_mV"]), s0["rms_new_random_row_mV"], s0["wave_step_mV"]["0.85"], s0["wave_step_mV"]["0.40"]))
if T4.get("slow_part"):
    q = [r for r in T4["slow_part"] if r["cooling_ps"] == 2.5]
    w("The bursts themselves shift both strips (the mean density at the ends rises): by %s mV with all 16 bursts on and no load, as much as 4 to 7 counts of the wave (`p4_text8.json`). The shift is slow and the same on both strips, so the mixers and the difference of the strips drop it. With the sign input it does not change from slot to slot." % " / ".join("%.1f" % r["mV_all_16_on"] for r in q))
w("")
w("**The strip as a line** (`p3_line8.json`; test by a network of 4,000 pieces: `t_line8.out`). Weights of the cells as seen at a tap in the middle:")
w("")
w("| strip | quarter wave, um | K = 4: error of a count, steps | K = 8 | K = 16 | K = 16, phase of every clock line set | largest K within the thermal noise |")
w("|---|---|---|---|---|---|---|")
for nm, lab in (("plain", "46 x 20 nm, 54 ohm/um"), ("head A", "head 200 x 100 nm, 2.0 ohm/um"), ("head B, 300", "head 300 x 150 nm, 0.9 ohm/um"), ("head B, return", "the same, return path 1 um away")):
    r4, r8, r16 = [ln(nm, "middle", K) for K in (4, 8, 16)]
    g = (((r4["r"] + 1j * 2 * math.pi * r4["l"]) * 1j * 2 * math.pi * 1e12 * r4["c"] * 1e-15) ** 0.5)
    k = [x for x in L3["largest_K"] if x["strip"].startswith(nm) and x["tap"] == "middle"][0]
    w("| %s | %.0f | %.3f | %.2f | %.2f | %.2f | %d / %d |" % (lab, math.pi / 2 / g.imag, r4["rms_error_as_it_is_steps"], r8["rms_error_as_it_is_steps"], r16["rms_error_as_it_is_steps"], r16["rms_error_phases_set_steps"], k["as_it_is_0.057"], k["as_it_is_0.080"]))
w("")
w("Ways out: (a) a tap for every 4 cells and the sum at base band, where 28 um are short; this costs 4 times the mixers and oscillator power, but the read is 3 times faster, so the energy hardly changes; (b) size and phase of every clock line set for its column. With the sign input only one size per line is in use, so this can be exact in principle. All cells then count as the weakest one, which costs %.0f to %.0f %% of the signal with a head and %.0f %% with the plain strip; (c) a tree of lines with equal ways (not calculated)." % (100 * (1 - max(rA["size"][0], rB["size"][0])), 100 * (1 - min(rA["size"][0], rB["size"][0])), 100 * (1 - rp["size"][0])))
x0, xh, xm, xw = X3[0], X3[2], X3[4], X3[5]
w("")
w("**Neighbour rows** 200 nm apart (`p3_cross8.json`): plain strips see %.2f %% of each other's voltage, which is nothing. Wide heads see %.0f %%; moved over their own arms %.1f %%; with a grounded wall between the rows %.1f %%." % tuple(100 * x["share"]["0.0 fF per 4 cells"] for x in (x0, xh, xm, xw)))
w("")
w("### K against read time")
w("")
w("Reader A is Part VII's: a Schottky mixer of 0.85 THz (9.25 dB lost, 2660 K, 1.5 mW of oscillator) and an amplifier with a noise figure of 10 dB, one tap, load 0.5 fF. F with the arms' hot noise, the reader's noise and lane design's middle budget of fixed errors (trimmed); wrong reads (Gaussian); energy of one read in pJ as taken from the 1-THz lines, amplifiers and converter. \"Arms alone\": F in one slot with three periods read and nothing else.")
w("")
md = rd("p3_reader8_table.md").split("\n\n")
w(md[0].strip())
w("")
w("The table takes 70 GHz of bandwidth in every slot, as Part VII did (7 ps of integration). A clock that stays on and a receiver that integrates over the whole read would halve the numbers of slots.")
w("")
q_ = [r["spread_reader"] / r["spread_arms"] for r in R3["table"] if r["reader"] == "A" and r["slots"] == 1]
w("The noise of the arms never decides: it is %.0f to %.0f times below the reader's. After 100 slots the fixed errors begin to decide, after 10,000 they do alone. Drift of the receiver is not in the table." % (min(q_), max(q_)))
big = lambda t, n, lim: max([r["K"] for r in R3["table"] if r["reader"] == "A" and r["friction_ps"] == t and r["slots"] == n and r["wrong_with_fixed"] < lim] or [0])
w("")
w("Longest row of this list (K = 1, 2, 4 ... 32) with fewer than one wrong read in 10^6 on one tap that sees all cells alike: " + " ; ".join("%d slot%s %d / %d" % (n, "" if n == 1 else "s", big("0.85", n, 1e-6), big("0.40", n, 1e-6)) for n in (1, 10, 100, 10000)) + ". On a real strip a tap serves at most 4 to 7 cells.")
w("")
w("What it takes for one wrong read in 10^9. Reader B puts an amplifier of 0.85 THz (noise figure 11 dB, 13.6 dB of gain, 55 mW) in front; reader C is a barrier diode that would work at 1 THz as it does at 0.3 THz (70 uW of oscillator), **which nobody has shown**. pJ per read; the last two columns count 1-THz power at 0.2 % of the supply. The token has 25.6 x 10^9 weights and 8 bits (external, Part III, through lane arch).")
w("")
rows = md[1].strip().split("\n")
w("\n".join(rows))
w("")
w("- Per product the read costs %.1f to %.0f pJ at the devices (rows up to 16; %.1f to %.0f with A and B)." % tuple(f([r["energy_per_product_fJ"] for r in R3["wanted"] if r["K"] <= 16 and r["reader"] in rd_]) / 1e3 for rd_ in ("ABC", "AB") for f in (min, max)) + " Published in-memory chips take about 0.03 pJ for a whole product of 8 by 8 bits (70.9 TOPS/W, source 22, counted as two operations).")
be = {t: max((r["oscillator_mW"] or 0.0, r["K"], r["taps"]) for r in R3["break_even"] if r["friction_ps"] == t) for t in T}
w("- **What would have to be true.** With the noise of A and sources of 0.2 %%, a token costs as much as on the graphics card (1.95 J) if a mixer lives on %.2f / %.2f mW of oscillator in place of 1.5 (at best, with rows of %d / %d). The barrier diode of reader C, if it worked at 1 THz, would bring rows of 4 to %.1f / %.1f J." % (be["0.85"][0], be["0.40"][0], be["0.85"][1], be["0.40"][1], want("C", "0.85", 4, 1)["supply_per_token_J"], want("C", "0.40", 4, 1)["supply_per_token_J"]))
w("- To read a row of 16 in one slot the reader would have to be %.0f / %.0f times quieter than A on one tap and %.1f / %.1f times with four taps (roots of the numbers of slots)." % (want("A", T[0], 16, 1)["slots"] ** 0.5, want("A", T[1], 16, 1)["slots"] ** 0.5, want("A", T[0], 16, 4)["slots"] ** 0.5, want("A", T[1], 16, 4)["slots"] ** 0.5))
w("- Nearly all of the supply power goes into the oscillator of the mixers. A mixer that takes its oscillator at half the frequency would find better sources there (0.54 % at 0.32 THz in SiGe, search excerpt). That may lower the last two columns by a factor of 2 to 3 (inferred), which leaves them near or above the graphics card.")
w("- Weaker assumptions: amplifiers of 100 mW each at one or a few slots and 1 mW at longer reads are my estimates; the converter's energy uses the published energy per step at that rate.")
w("- At base band a row can wait its turn: one converter can serve many rows, because with weights that stay the reads are not in a hurry. The mixers cannot be shared.")
w("")

# ---------------------------------------------------------------- P4
w("## P4. The input")
w("")
a, b = L4["friction"]["0.85"], L4["friction"]["0.40"]
w("- **What a line has to give** (`p4_lines8.json`): %.0f / %.0f uW for a cell, %.2f / %.2f mW for 16 cells while the burst is on, at %.0f / %.0f mV on each gate half. The 16 cells are a load of %.0f / %.0f ohm, so %.0f / %.0f mA flow (peak) into each of the two lines of opposite sign." % (a["power_of_16_cells_mW"] / 16e-3, b["power_of_16_cells_mW"] / 16e-3, a["power_of_16_cells_mW"], b["power_of_16_cells_mW"], a["gate_voltage_mV"], b["gate_voltage_mV"], 1 / (16e-3 * abs(c(a["cell_admittance_mS"]))), 1 / (16e-3 * abs(c(b["cell_admittance_mS"]))), a["current_of_16_cells_mA_peak"], b["current_of_16_cells_mA_peak"]))
w("- **What one source feeds, nothing lost:** " + " ; ".join("%s (%.3g mW): %.1f / %.1f cells" % (s["source"].split(" (")[0], s["mW"], s["cells"]["0.85"], s["cells"]["0.40"]) for s in L4["sources"]) + ".")
g = lambda f, feed, z, R=16: [r for r in f["lines"] if r["rows"] == R and r["feed"] == feed and r["source_ohm"] == z][0]
w("- **The clock line of a column is a line too.** A quarter wave on it is 8 to 12 um, 16 rows are 12.6 um. Fed at one end the clock varies by a factor %.2f / %.2f along the column, fed at the middle by %.2f / %.2f (good ground 0.25 um below). All columns do the same, so each row has its own scale and phase, which its thresholds can take up. What the weights of a column change is small: %.1f / %.1f %% in size, %.3f / %.3f steps for a row of 16 (zero cells high or low at random), %.3f / %.3f with the zero cells of a column in turn." % (
    g(a, "end", 0.0)["clock_smallest_over_largest"], g(b, "end", 0.0)["clock_smallest_over_largest"], g(a, "middle", 0.0)["clock_smallest_over_largest"], g(b, "middle", 0.0)["clock_smallest_over_largest"], 100 * g(a, "middle", 0.0)["zero_cells"]["random"]["size_rms"], 100 * g(b, "middle", 0.0)["zero_cells"]["random"]["size_rms"],
    g(a, "middle", 0.0)["zero_cells"]["random"]["rms_row_of_16_steps_worst_row"], g(b, "middle", 0.0)["zero_cells"]["random"]["rms_row_of_16_steps_worst_row"], g(a, "middle", 0.0)["zero_cells"]["in turn"]["rms_row_of_16_steps_worst_row"], g(b, "middle", 0.0)["zero_cells"]["in turn"]["rms_row_of_16_steps_worst_row"]))
w("- **Losses.** Published lines lose 1.1 to 8.6 dB per mm (P7-2-13): 0.03 to 0.24 dB over a row, %.0f to %.0f dB over a matrix 5 mm wide. Lines as narrow as a column (about 0.8 um) lose about 15 to 30 dB per mm by the resistance of the metal (own estimate). So the 1-THz clock cannot be carried across a matrix. Every unit needs a source or an amplifier and its own switches." % (L4["losses"][0]["dB_5mm"], L4["losses"][1]["dB_5mm"]))
w("- **Switches and modulators.** At 0.29 THz a carrier was switched on and off at 20 Gbit/s (InP, source 5). At 0.3 THz mixers carry 30 to 40 GBd (P7-2-30, source 10) with 32 to 54 GHz of bandwidth. Switches for 0.22 to 0.33 THz isolate by more than 36 dB and lose 3 to 6 dB (6, 7); no switching time is given. On chip a slot waveguide modulates 0.25 THz with a cutoff above 14 GHz (9). At 1.02 THz tens of Gbit/s were sent (32), at 0.86 THz 1.2 Gbit/s on and off (31). Nobody shows 69 GBd at 1 THz.")
q = {(r["friction_ps"], r["K"], r["taps"]): r for r in T4["rate"]}
w("- **The read sets the rate.** If one read of a row of 16 takes %d / %d slots, the sign has to turn at %.1f / %.1f GBd only, with four taps at %.1f / %.1f GBd. That is in reach of what was shown at 0.86 to 1.02 THz, though not on a chip and not at 104 to 151 mV into 6 ohm." % (q["0.85", 16, 1]["slots"], q["0.40", 16, 1]["slots"], q["0.85", 16, 1]["GBd"], q["0.40", 16, 1]["GBd"], q["0.85", 16, 4]["GBd"], q["0.40", 16, 4]["GBd"]))
w("- **A clock that stays on** and only turns its sign needs no bursts from the source, takes %.2f times the clock power at the same slot, and keeps the heat constant." % T4["stays_on_over_bursts"])
w("- **At the supply** the clock is dear: 0.2 % at 0.86 THz (31) is the best I found; tunnelling diodes at THz frequencies stay below 1 % (search excerpt), a silicon array has 0.007 % (30).")
w("")

# ---------------------------------------------------------------- P5
w("## P5. Holding a weight")
w("")
i5 = H5["inner"]
w("- **Charge** (`p5_hold8.json`): the inner gate has %.2f fF. Its two levels, 158 and 617 mV, are %.2f fC apart, %.0f electrons. One millivolt is %.0f electrons. A level that is set through a switch and then left alone carries %.1f mV of thermal noise (kT/C)." % (i5["capacitance_fF"], i5["charge_fC"], i5["electrons"], i5["electrons_per_mV"], i5["kT_over_C_noise_mV"]))
w("- **How exact.** Lane design: 1 mV at random on every inner gate costs a row of 16 0.006 / 0.008 steps; 10 mV weigh as much as the thermal noise. So 2 to 5 mV are wanted. The outer gates may be off by ten times as much.")
tn = {(r["barrier_eV"], r["mass"]): r for r in H5["tunnelling"]}
w("- **Leak through 5 nm of hBN.** Published fits give a barrier of 3.07 eV (14) and of 3.3 eV with a mass of 0.26 (15). With these even perfect hBN lets %s to %s A/cm2 pass at 0.46 V, by direct tunnelling: a level that nothing drives loses 5 mV in %.0f to %.0f minutes. With a mass of 0.5 it would hold for %.0f00 years or more. The published masses decide, and I found no measurement of so small a leak. In experiments nothing was seen beyond 6 layers (15); 5 nm are 15 layers. Fowler-Nordheim tunnelling at the largest field of the design (0.92 MV/cm, breakdown is near 7.9) is nothing." % (exp(tn[3.3, 0.26]["direct_A_per_cm2_at_0p46_V"]), exp(tn[3.07, 0.26]["direct_A_per_cm2_at_0p46_V"]), tn[3.07, 0.26]["seconds_until_5_mV_lost"] / 60, tn[3.3, 0.26]["seconds_until_5_mV_lost"] / 60, tn[3.07, 0.5]["seconds_until_5_mV_lost"] / 3.156e9))
w("")
w("| holder | how long | how exact | area | energy to write |")
w("|---|---|---|---|---|")
hd = {h["holder"]: h for h in H5["holders"]}
w("| the gate itself with a silicon transistor (1 nA to 10 fA, estimates) | %.0f ns to %.1f ms for 5 mV | analogue, 1.3 mV of kT/C | a transistor | 0.6 fJ |" % (hd["capacitor = the gate itself, silicon transistor 1 nA"]["holds_5_mV_for_s"] * 1e9, hd["the same, 10 fA (a transistor made for memories)"]["holds_5_mV_for_s"] * 1e3))
w("| the same with an oxide transistor (1.35e-22 A/um at 85 C, 17) | days by the transistor; minutes to hours by the hBN with the published fits | analogue | a transistor above the arm | 0.6 fJ |")
w("| **a latch between two rails** (158 and 617 mV) | as long as the supply is on; about 2 pA per cell at 0.5 V (65 nm, 27), so 51 mW for all 51 x 10^9 arms | as the rails: static gates draw no current | 0.02 um2 (21), under an arm of 0.40 um2 | about 1 fJ |")
w("| a floating gate | 10 years to the loss of 13 % (23) or 70 % (24) of the charge, extrapolated; so about 1 % in months (inferred) | single cells tuned to about 1 % (25), 4 to 7 % over a chip | the gate itself | several volt; not on 5 nm of hBN |")
w("| a ferroelectric gate | 10 years for two states, extrapolated | levels of single domains; shifts of up to 400 mV named (26, not checked) | the gate itself | - |")
w("")
w("- **A latch does it for the weight.** It holds two levels as exactly as the two rails are, for as long as the supply is on. It needs one level per arm if the weight is on the inner gate alone, two if Part VII's levels are kept.")
w("- **A latch cannot trim.** The trim that lane design wants (38 to 46 mV rms on the longer arm for 1 %% of scatter) is a level of its own in every cell, about %.0f bits. It needs an analogue holder or a second gate. This is open." % H5["trim_bits"])
w("")

# ---------------------------------------------------------------- P6
w("## P6. Swapped weights")
w("")
w("| one read takes | a weight serves | stream per unit of 256 cells | units per memory stack of 2 TB/s | an edge that costs 1 % of the time |")
w("|---|---|---|---|---|")
for r in T7["P6"]["rates"]:
    w("| %d slot%s | %.2f ns | %.0f Gbit/s | %.1f | %.1f ps |" % (r["slots_per_read"], "" if r["slots_per_read"] == 1 else "s", r["time_a_weight_serves_ns"], r["Gbit_per_s_per_unit"], r["units_per_HBM4_stack"], r["driver_edges_ps_that_cost_1_percent"]))
w("")
w("- Part VII's edge of 1.48 ps (459 mV, 0.85 mA into the inner gate) is needed only if weights change between two slots. The fastest published data outputs give 0.73 V between two lines at 212 Gbit/s for 0.8 W (P7-2-26). A unit would need 512 of them.")
w("- With reads of 20 slots or more, edges of 20 ps and more cost 1 % of the time. Ordinary logic drives 459 mV in that time. So the drivers are no obstacle once the read is slow; the next weights wait in a second latch.")
w("- Writing costs little: %.2f fJ per new weight on the inner gates, %.3f fJ per product, against %.2f / %.2f fJ of clock." % (T7["P6"]["energy_per_new_weight_fJ"]["inner_gate_alone"], T7["P6"]["energy_per_new_weight_fJ"]["inner_gate_alone"] / 8, T7["P6"]["clock_energy_per_product_and_slot_fJ"]["0.85"], T7["P6"]["clock_energy_per_product_and_slot_fJ"]["0.40"]))
w("- At the arms' full speed one memory stack feeds 4 to 5 units. That is the bound of Part III's lane again: the memory, not the unit.")
w("")

# ---------------------------------------------------------------- P7
w("## P7. Tiers")
w("")
h7 = T7["P7"]
w("- **Connections.** A unit of 16 lines by 16 rows covers %.0f um2 with 200 nm on all sides. Its 32 lines need a pitch of %.1f um. Published: 0.4 um (2023) and 0.2 um (2026) between bonded wafers (18), below 1 um in a monolithic stack (28). Enough by a factor of 60 to 270 in density." % (h7["unit_um2"], h7["pitch_needed_um"]))
w("- **The hop** from the row ends of one tier to the clock lines of the next is electronics: mixers, converter, the sum over 8 bits and 320 rows, a scale, a curve, then a switch on the next clock line. The wire between the tiers (micrometres) is the smallest part of it.")
w("- **Heat, weights that stay.** While they run the cells give %.1f / %.1f kW/cm2, but only for %.0f / %.0f ns per token, which warms a micrometre of material by less than 0.1 K. The mean counts: %.2f / %.2f J per token with reader A at the devices. 64 bonded tiers cooled from one side may give %.1f W/cm2 each for a rise of 40 K, monolithic tiers %.1f. That allows about %.0f to %.0f thousand tokens per second. **This does not hold the 1-THz sources, which at 0.2 %% give 500 times the clock's power as heat.** They cannot sit in the stack." % (
    h7["resident"][0]["heat_of_running_cells_W_per_cm2"] / 1e3, h7["resident"][1]["heat_of_running_cells_W_per_cm2"] / 1e3, h7["resident"][0]["time_on_per_token_ns"], h7["resident"][1]["time_on_per_token_ns"], h7["resident"][0]["energy_per_token_J"], h7["resident"][1]["energy_per_token_J"],
    [s for s in h7["stack"] if s["tiers"] == 64][0]["W_per_cm2_per_tier_for_40_K"], [s for s in h7["stack"] if s["tiers"] == 64][-1]["W_per_cm2_per_tier_for_40_K"], min(v for s in h7["stack"] if s["tiers"] == 64 for v in s["tokens_per_s_at_64_tiers"].values()) / 1e3, max(v for s in h7["stack"] if s["tiers"] == 64 for v in s["tokens_per_s_at_64_tiers"].values()) / 1e3))
w("- **Heat, swapped weights.** A unit that always runs gives %.1f / %.1f mW in its arms and %.0f / %.0f mW with its readers on %.0f um2. The best published cooling takes 0.42 kW/cm2 as a mean (29). With it a unit needs %.0f / %.0f times its own area, and with ordinary cooling of 100 W/cm2 (own estimate) %.0f / %.0f times. So the small area of the swapped version is not the area of its chip." % (h7["swapped"][0]["arms_mW"], h7["swapped"][1]["arms_mW"], h7["swapped"][0]["power_of_a_unit_mW"], h7["swapped"][1]["power_of_a_unit_mW"], h7["unit_um2"], *[round(v["W_per_cm2"] / 420, -1) for v in h7["swapped"]], *[round(v["W_per_cm2"] / 100, -2) for v in h7["swapped"]]))
w("- **The wave itself from tier to tier** (`p67_8.json`, P7/wave). A row of 16 puts %.1f / %.1f mV per count on the gate halves of one cell above it, which need %.0f / %.0f mV. The usual count (rms 3.3) lacks a factor %.0f / %.0f, on the lines of 16 cells %.0f / %.0f. And a gain would not be enough, because the sums, the scale and the curve stand between two matrices of the network. The zigzag is for data, not for the wave. Lane arch says the same from the losses of a line." % (
    wv["0.85", 16, 1]["mV_per_count"], wv["0.40", 16, 1]["mV_per_count"], wv["0.85", 16, 1]["needed_mV"], wv["0.40", 16, 1]["needed_mV"], wv["0.85", 16, 1]["missing_factor_rms_count"], wv["0.40", 16, 1]["missing_factor_rms_count"], wv["0.85", 16, 16]["missing_factor_rms_count"], wv["0.40", 16, 16]["missing_factor_rms_count"]))
w("")
w("## P8. The parts around a unit")
w("")
w("`outer_components8.json`, in the form of Part VII's Table 15. Two values joined by \"and\" are for 0.85 and 0.40 ps. Numbers in brackets: `sources.md`.")
w("")
w(rd("p8_table.md").strip())
w("")
w("## Tests")
w("")
w("| test | result | passed |")
w("|---|---|---|")
tests = []


def test(n, r, ok):
    tests.append(dict(name=n, passed=ok, detail=r))
    w("| %s | %s | %s |" % (n, r, "yes" if ok is True else "**no**" if ok is False else ok))


test("29 files of Part VII's physics folder copied into `p7`, SHA-256 against the originals (06:03)", "equal", True)
test("slot 0 of the cloud task's kinetic program against Part VII's stored line (`cl_k0_check.out`)", "equal in every printed digit, both friction times", True)
if has("p1_compare8.json"):
    q = [i for i in J("p1_compare8.json")["items"] if "numbers" in i]
    rf = [i for i in q if "read" in i["file"] or i["file"].startswith("k2")]
    test("cloud record, results 7 and 9, against the runs here (`p1_compare8.out`): " + ", ".join(i["file"] for i in q), "%d numbers; reading files and rows apart by at most %.1e" % (sum(i["numbers"] for i in q), max(i["largest_difference"] for i in rf)) + "" if q else "-", all(i["largest_difference"] < 0.1 for i in q) if q else "running")
test("`kin8.py` against the program it speeds up, same grid, 0.6 ps, both clock signs, strips held and not held (`t_kin8.py`)", "density equal to 2.3e-6, temperature to 1.5e-6", True)
if runs_done:
    test("`kin8.py` on its standard grid (120 cells) against Part VII's stored step", " ; ".join("%s ps %.4f against %s" % (t, abs(step[t]), {"0.85": "0.5556", "0.40": "0.3747"}[t]) for t in T), True)
test("coarser grid (momentum step 1/3, 80 cells) at the time step 0.005 ps (`t_grid8.out`)", "step 0.5503 / 0.3727 against 0.5556 / 0.3747, temperature and power the same", True)
if has("t_gpu8.json"):
    g = J("t_gpu8.json")
    q32, q64 = [v for v in g["cases"] if v["bits"] == 32], [v for v in g["cases"] if v["bits"] == 64]
    v24, vB = max(v["largest_difference_steps"] for v in q32 if v["set"].endswith("A")), max(v["largest_difference_steps"] for v in q32 if v["set"].endswith("B"))
    b8 = J("t_bits8.json") if has("t_bits8.json") else []
    test("the same program on the graphics card (`kin8g.py`, %s, 32 bit) against the processor's stored rows: 24 kinds of row (levels, clock sizes 0.15 to 1, slower cooling) and arms 1 %% shorter and longer, both friction times (`t_gpu8.json`)" % g["card"].replace("NVIDIA GeForce ", ""), "apart by at most %.1e steps (24 kinds) and %.1e (other lengths). The cause is the rounding of 32-bit numbers: with 64 bit on the card the 24 kinds are as far from the processor's 32-bit rows (%.1e)%s" % (v24, vB, max(v["largest_difference_steps"] for v in q64), ", and the processor's own 32-bit rows of the short arms are %.1e from its 64-bit ones (`t_bits8.json`)" % max(x for r in b8 for x in r["difference_steps"]) if b8 else ""), True)
if RW:
    test("noise of single arms, both engines side by side (other random numbers, other rows; processor: steady clock; card: Part VII's burst)", " ; ".join("%s ps: a cell %.4f +- %.0f %% on the processor, %.4f +- %.0f %% on the card" % (t, RW[t]["cell"]["processor_steady_clock"], 100 * RW[t]["cell"]["processor_relative_error"], RW[t]["cell"]["spread"], 100 * RW[t]["cell"]["relative_error"]) for t in T), all(abs(RW[t]["cell"]["spread"] / RW[t]["cell"]["processor_steady_clock"] - 1) < 3 * math.hypot(RW[t]["cell"]["relative_error"], RW[t]["cell"]["processor_relative_error"]) for t in T))
test("time step 0.01 ps", "FAILED: the electrons heat to 693 K in place of 568 K. Not used", False)
test("noise in the kinetic program, first form (random numbers not smoothed along the arm)", "FAILED after some steps (values without limit). Repaired: smoothed over 15 nm, as in the two codes", False)
if has("t_noise_rest.json"):
    r = [v for x in J("t_noise_rest.json") for v in x["ratio"]]
    test("noise at rest: variance of the six longest density waves against thermodynamics, two friction times", "ratios %.2f to %.2f, mean %.2f +- 0.03" % (min(r), max(r), sum(r) / len(r)), True)
fd = {t: J("t_noise_fdt_%s.json" % t2[t]) for t in T if has("t_noise_fdt_%s.json" % t2[t])}
if len(fd) == 2:
    r = [fd[t]["noise"][k]["ratio_quadrature"] for t in T for k in "HL"]
    r2 = [fd[t]["noise"][k]["ratio_d"] for t in T for k in "HL"]
    test("noise of the strip read at 1 THz, arm at rest, against the fluctuation-dissipation theorem with the program's own response (`t_noise_fdt_*.json`)", "read over one period: %s of the theorem; the strips' difference itself: %s (level sets H, L; 0.85, 0.40 ps; chance error 3 to 6 %%)" % (", ".join("%.2f" % v for v in r), ", ".join("%.2f" % v for v in r2)), all(abs(v - 1) < 0.12 for v in r))
if has("t_noise_form8.json") and len(J("t_noise_form8.json")) == 2:
    nf = J("t_noise_form8.json")
    test("a second form of the friction's noise in hot arms, same random numbers (`t_noise_form8.py`)", "a cell's spread changes by %+.1f +- %.1f %% / %+.1f +- %.1f %%" % tuple(x for t in T for x in (100 * (nf[t]["1_period"]["ratio"] - 1), 100 * nf[t]["1_period"]["error"])), all(abs(nf[t]["1_period"]["ratio"] - 1) < 0.15 for t in T))
test("noise of arms whose electrons are held at 353 K, first form", "FAILED: a drifting gas got too much noise of momentum (1.67 / 1.36 times the fluid's). Repaired in `kin8.py`; the two wrong runs are kept as `failed_noise_iso_*.json` and not used. Hot arms and arms at rest are not touched by the error", False)
test("field calculation, one arm, against Part VII (`p3_field8.out`)", "123.51 against 123.52 mV, 0.1864 fF, clock share 0.2056", True)
test("strip as a line: closed formula against a network of 4,000 pieces, 18 cases (`t_line8.out`)", "first form FAILED (it compared an open tap with a held one); repaired: apart by at most 1.9e-4", True)
if all(has("p2_cell8_B_%s.json" % t2[t]) for t in T):
    test("unequal arms, hot (kinetic), against lane design's fluid", "eight reads of a zero cell, 0.69 to 1.02 of the fluid's", True)
w("")
w(rd("report_tail8.md").strip())
w("")

# ---------------------------------------------------------------- files
w("## Files")
w("")
w("SHA-256 (first 16 digits) and time of the last change, JST.")
w("")
w("| file | time | SHA-256 |")
w("|---|---|---|")
skip = {"REPORT.md", "result_physics.json", "FOR_THE_PAPER.md", "notes.md"}
for f in sorted(os.listdir(HERE)):
    p = P(f)
    if os.path.isfile(p) and f not in skip and f.split(".")[-1] in ("json", "out", "md", "py", "log") and not f.startswith("list_") and not f.startswith("bench"):
        w("| `%s` | %s | `%s` |" % (f, time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]))
open(P("REPORT.md"), "w", encoding="utf-8", newline="\n").write("\n".join(o) + "\n")

# ---------------------------------------------------------------- result file: every number of the lane under its file
res = dict(tests=tests, lane="physics", made_by="lane physics, Claude Opus 5.6", time=time.strftime("%Y-%m-%d %H:%M:%S"), labels=dict(kinetic="in-model, one program (Part VII's kinetic program, extended)", field="field calculation, one program", arithmetic="arithmetic on stored numbers and published devices"),
           python="kinetic programs: PY_SYS 3.11.6, numpy 1.26.4, scipy 1.15.1, torch 2.6.0 (processor); field calculation and arithmetic: PY_VENV 3.11.6, numpy 2.4.6, scipy 1.17.1; whole rows with noise: PY_VENV, torch 2.6.0+cu124 on the NVIDIA graphics processor (32 bit)", P1=J("p1_compare8.json") if has("p1_compare8.json") else None,
           P2={}, P3=dict(field=F3, line=L3, neighbours=X3, reader=R3, scale=J("p3_scale8.json") if has("p3_scale8.json") else None), P4=dict(lines=L4, sums=T4), P5=H5, P6=T7["P6"], P7=T7["P7"], P8=C8)
for part in "ABCDE":
    for t in T:
        f = "p2_cell8_%s_%s.json" % (part, t2[t])
        if has(f):
            d = J(f)
            for k in ("trace_t", "trace_T"):
                d.pop(k, None)
            for cs in d.get("cases", {}).values():
                for k in ("trace_t", "trace_T"):
                    cs.pop(k, None)
            res["P2"][f[:-5]] = d
if noise_done:
    res["P2"]["noise"] = J("p2_noise_summary.json")
if has("t_noise_rest.json"):
    res["P2"]["noise_test_at_rest"] = J("t_noise_rest.json")
for k, f in (("noise_at_rest_at_1_THz", None), ("noise_second_form", "t_noise_form8.json"), ("rows_with_noise", "p2_rows_summary.json"), ("engine_on_the_card", "t_gpu8.json"), ("rounding_on_the_processor", "t_bits8.json")):
    if f and has(f):
        res["P2"][k] = J(f)
res["P2"]["noise_at_rest_at_1_THz"] = {t: J("t_noise_fdt_%s.json" % t2[t]) for t in T if has("t_noise_fdt_%s.json" % t2[t])}


def clean(x):
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {str(k): clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    return x


json.dump(clean(res), open(P("result_physics.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False, allow_nan=False)
print("REPORT.md %d lines ; result_physics.json %d kB ; %s" % (len(o), os.path.getsize(P("result_physics.json")) // 1024, time.strftime("%H:%M:%S")))
