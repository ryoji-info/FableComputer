# From the checker of the passage on diodes without bias (31 December 2026), its program numbers.py.  Changed for the package: the paths, the name of the result, and where the lines of the paper and the numbers of the draft come from.  CHANGES_FROM_THE_STUDY.md lists every changed line.
# -*- coding: utf-8 -*-
"""diodes_without_bias.py: the numbers of the passage on diodes without bias (the last two paragraphs of the paper's Section 13.4), made again from the stored results.

Own program of the checker.  It imports no program of the study.  Every input of the study is read from a stored file (the key or line is
kept beside it in the result), what the paper prints from paper_lines.md; the values of the relayed report, the draft of a separate cloud task of the
author that is not in the package, are read from diodes_draft_numbers.txt; the values of the published sources
are given in SOURCES below, each with the place where the checker read it.

Order of the parts
  1  the paper's own energies back: the machine arithmetic's reader (Schottky mixers) -> slots, joules by part, 7.1 / 14.4 and 9.4 / 25.1 J
  2  the physics check's own diode reader ("reader C": 3e-19 W/Hz with 70 uW) back from its stored rows: slots and joules
  3  the relayed report's formula, with its hidden rule for the time of a slot found from its own table
  4  the passage's numbers: relayed / from the paper's printed entries / from the stored results
  5  the bound against the card, and what "at most 0.2 mW per diode" does in it
  6  parts measured or on sale near 1 THz
  7  what each assumption is worth

Formula of a read (Sections 1 and 2 of the relayed report, and the physics check's reader C, are the same formula with another time):
  F^2 = 2 P T / N   with N the noise of the receiver in W/Hz counted on both sides of the reference (double sideband), P the power per count
  that both strips give, T the time over which the receiver integrates.  N = M / P_ref with M the product of noise and reference per diode.
  The machine arithmetic takes 70 GHz of noise bandwidth in every slot, that is T = 1 / (2 x 70 GHz) = 7.14 ps per slot.

usage: python recount/diodes_without_bias.py [<file for the result, default: again_diodes_without_bias.json in the current folder>]     standard library only; about 1 s
writes that file and prints a summary; the checker's own result is diodes_without_bias.json"""
import hashlib
import json
import math
import os
import re
import sys
import time

NEW = sys.argv[1] if len(sys.argv) > 1 else "again_diodes_without_bias.json"

HERE = os.path.dirname(os.path.abspath(__file__))
P8 = os.path.normpath(os.path.join(HERE, ".."))                            # the package
MOD = os.path.join(P8, "model")
KB = 1.380649e-23
PS = ("0.85", "0.40")
TRIM = ("trimmed", "no trim")
OUT = dict(made_by="recount/diodes_without_bias.py", time=time.strftime("%Y-%m-%d %H:%M:%S"),
           label="design arithmetic; one program (the checker's) on the stored inputs and rules of the machine arithmetic and of the physics check", inputs_sha256={}, tests=[])
PRINT = []


def say(*a):
    s = " ".join(str(x) for x in a)
    PRINT.append(s)
    print(s, flush=True)


def path(*p):
    f = os.path.join(P8, *p)
    k = "\\".join(p)
    if k not in OUT["inputs_sha256"]:
        OUT["inputs_sha256"][k] = hashlib.sha256(open(f, "rb").read()).hexdigest().upper()
    return f


def J(*p):
    return json.load(open(path(*p), encoding="utf-8"))


def text(*p):
    return open(path(*p), encoding="utf-8").read()


def test(name, passed, detail):
    OUT["tests"].append(dict(name=name, passed=bool(passed), detail=detail))
    say(("PASSED  " if passed else "FAILED  ") + name + ": " + detail)


# ----------------------------------------------------------------------------------------------------------------- inputs of the study
A2 = J("model", "arch2", "result_arch2.json")
IN = A2["inputs"]
FIELD = {q["K"]: q for q in J("model", "physics", "p3_field8.json")["mV_per_count"] if q["space_nm"] == 200 and q["load_fF"] == 0.0}
FIELD05 = {q["K"]: q for q in J("model", "physics", "p3_field8.json")["mV_per_count"] if q["space_nm"] == 200 and q["load_fF"] == 0.5}
NOISE = J("model", "physics", "p2_noise_summary.json")
RD = J("model", "physics", "p3_reader8.json")
BUDGET = J("model", "design", "q_d_budget.json")
MS = text("recount", "paper_lines.md")
REP = text("recount", "diodes_draft_numbers.txt")

CEL = IN["products_per_token"]["value"]                                   # ternary products of 8 bits per token
SLOT = IN["slot"]["value"]                                                # s
ETA = IN["efficiency_of_the_1_THz_source"]["value"]
CARD = IN["graphics_card"]["value"]
E_FA = IN["one_full_adder"]["value"]
FA4 = IN["full_adders_per_block_of_32"]["value"]["D4"]
CLK = IN["clock_of_a_cell_per_burst"]["value"]                            # J at 1 THz per cell and burst
MEM = A2["memory"]["value"]["32k"]["held"]
HOST = A2["host"]["value"]["32k"]["all"]
ROW = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in A2["M3_versions"]["rows"]}
NOTE = A2["M3_versions"]["note"]
B70 = float(re.search(r"in a slot \((\d+) GHz\)", NOTE).group(1)) * 1e9    # noise bandwidth of one slot
m_ = re.search(r"amplifiers (\d+) mW each below (\d+) slots and (\d+) mW from (\d+) slots on", NOTE)
AMP_HI, AMP_N, AMP_LO = float(m_.group(1)) * 1e-3, int(m_.group(2)), float(m_.group(3)) * 1e-3
T70 = 1 / (2 * B70)                                                       # s of integration per slot
LO = [r for r in A2["M4_against_the_card"]["rows"]][0]["parts"]["oscillator power per mixer"]["published"]
NOISE_A = RD["noise_mV_one_slot"]["A_at_the_strip"]                       # mV on one strip in one slot
NOISE_C = RD["noise_mV_one_slot"]["C_W_per_Hz"]
STEPS = [(s["from_slots"], s["J_per_step"]) for s in RD["converter_steps"]]
BITS = {c["K"]: c["effective_bits"] for c in RD["converter"]}
FIX = {}
for r in BUDGET:
    if r["tolerances"] == "middle":
        FIX[("%.2f" % r["friction_ps"], r["trim"])] = r["fixed_errors"]   # steps, a row of 16

ACT = {}
for t, f in (("0.85", "cl_k2_85.json"), ("0.40", "cl_k2_40.json")):
    d = J("model", "physics", f)
    c = d["n_arms"] * d["C_src_fF"]
    ACT[t] = [(0.0, 1.0)] + sorted((c / (c + r["load"]), abs(complex(*r["read"])) / r["count"]) for r in d["rows"] if r["comp"] == "A 4")


def action(t, share):
    """what the strip's own action on the arms leaves of the read per count, against the share of its free voltage that the strip follows"""
    a = ACT[t]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        if share <= x1 + 1e-9:
            return y0 + (y1 - y0) * (share - x0) / (x1 - x0)
    return a[-1][1]


def reactance(k):
    return 1 / (2 * math.pi * 1e12 * FIELD[k]["own_fF"] * 1e-15)


def signal_mV(t, k):
    """mV (peak) per count on one strip with 0.5 fF of reader on it, the strip's action on the arms included"""
    return FIELD05[k]["mV_per_count"][t] * action(t, FIELD05[k]["share_of_the_free_voltage"])


def power_strip(t, k):
    """W per count that one strip gives into a resistance equal to its reactance (as the machine arithmetic and the physics check count it)"""
    return (FIELD[k]["mV_per_count"][t] * 1e-3 * action(t, 0.7)) ** 2 / (4 * reactance(k))


def F_for(reads):
    """F at which one read of so many is wrong, two-sided normal distribution"""
    p, x = 1 / reads, 4.0                                                  # Newton steps on erfc(x) = p
    for _ in range(200):
        d = (math.erfc(x) - p) / (2 / math.sqrt(math.pi) * math.exp(-x * x))
        x += d
        if abs(d) < 1e-15 * x:
            break
    return math.sqrt(2) * x


def reads(k):
    return CEL * 8 / k


def fixed(t, trim, k, rounded=True):
    x = FIX[(t, trim)]
    return (round(x, 3) if rounded else x) * math.sqrt(k / 16)            # the machine arithmetic uses the budget rounded to three digits


def arms(t, k):
    return NOISE[t]["cell_spread_3_periods"] * math.sqrt(k)               # steps, hot arms, read of three periods, one slot


def converter_J(k, n, faster_below=None):
    """J per read; the machine arithmetic's rule: energy per step by the slots of the read.  faster_below = n0: reads shorter than n0 slots take the fastest part"""
    e = [f for q, f in STEPS if n >= q][-1]
    if faster_below and n < faster_below:
        e = STEPS[0][1]
    return e * 2 ** (BITS[k] + 1)


def amp_W(n, always_1mW=False):
    return AMP_LO if (n >= AMP_N or always_1mW) else AMP_HI


def token(t, k, n, p_ref, amps_1mW=False, faster_below=None, read_s=None, clock_s=None):
    """J per token by part, counted as in Table 14 (held weights, 32 k of context): clock, reference, amplifiers, converter, adders, memory, host"""
    T = n * SLOT if read_s is None else read_s
    N = reads(k)
    clock = k * CLK[t] * (n if clock_s is None else clock_s) * N / ETA
    q = {"the arms' clock": clock, "reference power": 2 * p_ref * T * N / ETA, "amplifiers": 2 * amp_W(n, amps_1mW) * T * N, "converters": converter_J(k, n, faster_below) * N,
         "adders": {4: FA4}.get(k, 248) * CEL / 32 * E_FA, "memory traffic": MEM, "host": HOST}
    q["all"] = sum(q.values())
    return q


# ================================================================================================================= 1. the paper's own energies
say("1. THE PAPER'S OWN ENERGIES BACK (its mixers: %.4f mV of noise on one strip in a slot, %.1f mW of oscillator each)" % (NOISE_A, LO * 1e3))
own, worst = [], 0.0
tab14 = {}
for ln in MS.splitlines():                                                # Table 14 as printed
    if ln.startswith("| oscillator power of the mixers |") or ln.startswith("| the arms' clock |") or ln.startswith("| converters |") or ln.startswith("| amplifiers |") or ln.startswith("| all | 7.1") or ln.startswith("| slots per read | 6 / 12 | 8"):
        c_ = [x.strip() for x in ln.strip("|").split("|")]
        tab14[c_[0]] = c_[1:3]
for trim in TRIM:
    for t in PS:
        F = F_for(reads(4))
        r2 = (NOISE_A / math.sqrt(2) / signal_mV(t, 4)) ** 2
        a2 = arms(t, 4) ** 2
        q = 1 / F ** 2 - fixed(t, trim, 4) ** 2
        n_x = (r2 + a2) / q
        n = math.ceil(n_x)
        e = token(t, 4, n, LO)
        st = ROW[("D4", t, trim == "trimmed")]["targets"]["less than one wrong read per token"]
        sp = [x for x in A2["M3_energy_by_part"]["rows"] if x["version"] == "D4" and x["trimmed"] == (trim == "trimmed") and x["target"] == "less than one wrong read per token" and x["weights"] == "held"][0]["friction"][t]
        rel = max(abs(n_x / st["slots_exact"] - 1), abs(e["all"] / sp["sum_supply"] - 1), abs(F / st["F"] - 1))
        worst = max(worst, rel)
        own.append(dict(friction_ps=t, trim=trim, F=F, slots_exact=n_x, slots=n, stored_slots_exact=st["slots_exact"], stored_slots=st["slots"], J_by_part=e, stored_J=sp["sum_supply"], largest_relative_difference=rel))
        say("   %s ps, %-8s F %.4f, slots %.4f -> %d (stored %.4f -> %d) ; J per token %.3f (stored %.3f) : clock %.3f, oscillators %.3f, converters %.3f, amplifiers %.3f, memory %.3f, host %.4f" % (
            t, trim, F, n_x, n, st["slots_exact"], st["slots"], e["all"], sp["sum_supply"], e["the arms' clock"], e["reference power"], e["converters"], e["amplifiers"], e["memory traffic"], e["host"]))
OUT["1_the_papers_own_energies"] = dict(rows=own, table_14_as_printed=tab14)
pr = lambda trim: " / ".join("%.1f" % [o for o in own if o["friction_ps"] == t and o["trim"] == trim][0]["J_by_part"]["all"] for t in PS)
printed = [tab14["all"][0], tab14["all"][1]]
test("the paper's own 7.1 / 14.4 and 9.4 / 25.1 J per token", worst < 1e-9 and [pr("trimmed"), pr("no trim")] == printed, "own program %s J (trim), %s J (no trim); Table 14 prints %s and %s; slots %s; largest relative difference from the stored numbers %.1e" % (
    pr("trimmed"), pr("no trim"), printed[0], printed[1], ", ".join(str(o["slots"]) for o in own), worst))

# the same mixers as a noise power in W/Hz, in the formula of the report
say("   the same mixers put into the formula F^2 = 2 P T / N:")
eq = []
for o in own:
    t = o["friction_ps"]
    r2 = (NOISE_A / math.sqrt(2) / signal_mV(t, 4)) ** 2
    N_eq = r2 * 2 * 2 * power_strip(t, 4) * T70                            # the N at which the formula gives the same slots
    eq.append(N_eq)
OUT["1_the_papers_own_energies"]["mixers_as_noise_power_W_per_Hz"] = {t: (NOISE_A / math.sqrt(2) / signal_mV(t, 4)) ** 2 * 4 * power_strip(t, 4) * T70 for t in PS}
say("   the mixer and amplifier of the paper stand for N = %s x 10^-19 W/Hz (%s K) at the tap ; times 1.5 mW: %s x 10^-22 W^2/Hz" % (
    " / ".join("%.2f" % (OUT["1_the_papers_own_energies"]["mixers_as_noise_power_W_per_Hz"][t] * 1e19) for t in PS), " / ".join("%.0f" % (OUT["1_the_papers_own_energies"]["mixers_as_noise_power_W_per_Hz"][t] / KB) for t in PS),
    " / ".join("%.2f" % (OUT["1_the_papers_own_energies"]["mixers_as_noise_power_W_per_Hz"][t] * LO * 1e22) for t in PS)))


# ----------------------------------------------------------------------------------------------------------------- the diode reader
def diode(t, trim, M, n, k=4, F=None, t_slot=T70, lost=0.0, rounded=True):
    """reference power per diode (W) at which a read of n slots reaches F ; M = noise x reference per diode (W^2/Hz, double sideband) ; None = no reference is enough
    t_slot: integration time per slot (s) ; lost: time lost once per read (s)"""
    F = F or F_for(reads(k))
    q = 1 / F ** 2 - fixed(t, trim, k, rounded) ** 2 - arms(t, k) ** 2 / n
    T = n * t_slot - lost
    if q <= 0 or T <= 0:
        return None
    return M / (2 * 2 * power_strip(t, k) * T * q)                         # from 1/F^2_reader = N / (2 P T), P = both strips


def best(t, trim, M, k=4, pmax=None, pmin=0.0, nmax=60000, **kw):
    """the cheapest read: slots, reference, J per token ; pmax: largest reference a diode takes (W)"""
    ek = {x: kw.pop(x) for x in ("amps_1mW", "faster_below") if x in kw}
    b = None
    n = 1
    worse = 0
    while n <= nmax:
        p = diode(t, trim, M, n, k=k, **kw)
        if p is not None and (pmax is None or p <= pmax * (1 + 1e-12)):
            e = token(t, k, n, max(p, pmin), **ek)
            if b is None or e["all"] < b["J"]["all"]:
                b = dict(slots=n, reference_W=max(p, pmin), J=e)
                worse = 0
            else:
                worse += 1
                if worse > 60:
                    break
        n += 1 if n < 400 else max(1, n // 200)
    return b


# ================================================================================================================= 2. the physics check's own diode reader
say("\n2. THE PHYSICS CHECK'S READER C BACK (a barrier diode as at 0.3 THz: %.0e W/Hz with 70 uW ; NOT shown at 1 THz)" % NOISE_C)
C_LO = [w for w in RD["wanted"] if w["reader"] == "C" and w["K"] == 4 and w["taps"] == 1][0]
P_C = C_LO["energy_pJ"]["local_oscillator"] * 1e-12 / (2 * C_LO["slots"] * SLOT)
F9 = 6.11                                                                  # the physics check's F for one wrong read in 10^9 (its own rounded value; erfc gives it below)
wst, okC, rowsC = 0.0, True, []
for w in RD["wanted"]:
    if w["reader"] == "C" and w["taps"] == 1 and w["K"] in (1, 2, 4):
        t, k = w["friction_ps"], w["K"]
        q = 1 / F9 ** 2 - fixed(t, "trimmed", k) ** 2
        r2 = NOISE_C / (2 * 2 * power_strip(t, k) * T70)
        n_x = max(1.0, (r2 + arms(t, k) ** 2) / q)
        n = math.ceil(n_x)
        e = token(t, k, n, P_C)
        s = e["the arms' clock"] + e["reference power"] + e["amplifiers"] + e["converters"]
        rel = abs(s / w["supply_per_token_J"] - 1)
        okC &= n == w["slots"]; wst = max(wst, rel)
        rowsC.append(dict(friction_ps=t, K=k, slots=n, stored_slots=w["slots"], J_reads_and_clock=s, stored_J=w["supply_per_token_J"]))
        say("   %s ps, tap of %d: %d slots (stored %d), %.3f J per token, reads and clock alone (stored %.3f)" % (t, k, n, w["slots"], s, w["supply_per_token_J"]))
test("the physics check's own diode reader", okC and wst < 1e-3, "%d of %d slot counts equal; joules within %.1e (that lane rounded its clock powers)" % (sum(r["slots"] == r["stored_slots"] for r in rowsC), len(rowsC), wst))
# the same reader counted as in Table 14: less than one wrong read per token, with memory and host
C14 = {}
for trim in TRIM:
    for t in PS:
        n = 1
        while True:
            p = diode(t, trim, NOISE_C * P_C, n)
            if p is not None and p <= P_C * (1 + 1e-12):
                break
            n += 1
        C14[t + " " + trim] = dict(slots=n, J=token(t, 4, n, P_C)["all"])
OUT["2_reader_C"] = dict(rows=rowsC, reference_W=P_C, product_W2_per_Hz=NOISE_C * P_C, counted_as_in_table_14=C14)
say("   the same reader counted as in Table 14 (less than one wrong read per token, memory and host in it): " + " ; ".join("%s %d slots, %.2f J" % (a, x["slots"], x["J"]) for a, x in C14.items()))

# ----------------------------------------------------------------------------------------------------------------- published values used below (read by the checker: sources.md)
dBm = lambda x: 1e-3 * 10 ** (x / 10)
SOURCES = dict(
    noise_2018=dict(W_per_Hz=1.1e-18, reference_W=6e-6, diodes=1, source="[55], abstract"),
    noise_2024=dict(W_per_Hz=5e-20, reference_W=400e-6, diodes=2, IF_GHz_both_sides=43, source="[56], abstract"),
    noise_2019=dict(W_per_Hz=7e-18, reference_W=30e-6, diodes=1, source="[47], abstract"),
    noise_2023=dict(W_per_Hz=2e-19, reference_W=400e-6, diodes=2, source="IEICE Electron. Express 20(21), 20230395 (2023), abstract"),
    detector_on_sale=dict(NEP_W_per_rtHz=27.1e-12, V_per_W=750, linear_up_to_W=dBm(-25), one_dB_compression_W=dBm(-20), recommended_at_most_W=dBm(-3), source="[57], p. 7: WR1.0ZBD, typical; the power limits are one line for the detectors of all bands"),
    tunnelling_modules=dict(V_per_W=(40, 32), GHz=787, ohm=402, T_K=290, source="[58], abstract, for V/W; the 402 ohm are the relayed report's, from a text that the checker did not open"),
    simulation=dict(T_K=(1240, 4210), reference_W=dBm(-5), correction=5.5, source="[59], text: 2 THz, four barriers and one, -5 dBm, double sideband"),
    detector_1200=dict(NEP_W_per_rtHz=17e-12, source="Yadav and others, Sensors 23(7), 3469 (2023), text: 1.2 THz, optical, +-30 % on the power, no reference; NOT in the passage"),
    mixer_2026=dict(T_K=2000, reference_W=2e-3, loss_dB=10, amplifier_K=200, amplifier_GHz=9, source="arXiv:2610.15657, text: 1.13 THz, reference of about 2 mW at half the frequency, amplifier for 4 to 13 GHz that adds at least 200 K; NOT in the passage"))
OUT["published_values"] = SOURCES
prod = lambda q: q["W_per_Hz"] * q["reference_W"] / q["diodes"]
M03 = 1e-23                                                               # W^2/Hz per diode, the passage's round value
M18, M24, M19, M23 = (prod(SOURCES[x]) for x in ("noise_2018", "noise_2024", "noise_2019", "noise_2023"))
det_M = lambda nep: nep ** 2 / 4                                          # square-law detector: V = 2 R root(Ps Pref), noise v per root hertz, NEP = v / R ; noise counted on both sides of the reference
M_SALE = det_M(SOURCES["detector_on_sale"]["NEP_W_per_rtHz"])
s_ = SOURCES["tunnelling_modules"]
M_RTD = [det_M(math.sqrt(4 * KB * s_["T_K"] * s_["ohm"]) / x) for x in s_["V_per_W"]]
s_ = SOURCES["simulation"]
M_SIM = [KB * T * s_["correction"] * s_["reference_W"] for T in s_["T_K"]]
M_1200 = det_M(SOURCES["detector_1200"]["NEP_W_per_rtHz"])
P_MAX = SOURCES["noise_2024"]["reference_W"] / 2                          # W per diode: the strongest reference with which the product was measured

# ================================================================================================================= 3. the relayed report's formula
say("\n3. THE RELAYED REPORT'S TABLE OUT OF ITS FORMULA, with the time of a slot that it does not name")
WINDOW = float(re.search(r"slot; end of the clock window; end of the read \|[^|]*\| [\d.]+; ([\d.]+);", MS).group(1)) * 1e-12
mv = [float(x) * 1e-3 for x in re.search(r"\| mixer, two per tap \| ([\d.]+) / ([\d.]+) mV per count", MS).groups()]
R17 = float(re.search(r"The tap is taken as (\d+) ohm", REP).group(1))
F2R = [float(x) for x in re.search(r"F\^2 of (\d+) / (\d+) left to the reader with a trim and (\d+) / (\d+) without", REP).groups()]
PCR = [v * v / (8 * R17) for v in mv]                                      # W per count, both strips together, as the report counts it
CLKR = [CLK[t] * 8 * CEL / ETA for t in PS]
R_ = dict(sale=det_M(27e-12), rtd=det_M(math.sqrt(4 * KB * 290 * 402) / 40), sim=[KB * T * 5.5 * 0.32e-3 for T in (1240, 4210)])      # as the report has them


def rep_table(M, pmax, trim, i, t_slot=WINDOW, fast=8, amps=AMP_LO, nmin=2):
    F2 = F2R[(0 if trim == "trimmed" else 2) + i]
    b = None
    for n in range(nmin, 80):
        p = F2 * M / (2 * PCR[i] * n * t_slot)
        if p > pmax * 1.001:
            continue
        pj = 2 * p * n * SLOT / ETA + converter_J(4, 1 if n < fast else n)
        jt = (pj + 2 * amps * n * SLOT) * reads(4) + CLKR[i] * n + MEM + HOST
        if b is None or jt < b["J"]:
            b = dict(slots=n, reference_mW=p * 1e3, pJ=pj * 1e12, J=jt)
    return b


def pairs(x):
    return [[float(y) for y in q] for q in re.findall(r"([\d.]+) / ([\d.]+)", x)]


want = [("as measured at 0.3 THz", M03, 0.2e-3), ("simulated at 2 THz, four barriers, x5.5", R_["sim"][0], 0.32e-3), ("simulated at 2 THz, one barrier, x5.5", R_["sim"][1], 0.32e-3),
        ("0.3-THz value, response down 2.9 times", M03 * 2.9 ** 2, 0.2e-3 * 2.9), ("0.3-THz value, response down 5.7 times", M03 * 5.7 ** 2, 0.2e-3 * 5.7), ("Schottky detector on sale, up to 0.5 mW", R_["sale"], 0.5e-3),
        ("Schottky detector on sale, up to 0.2 mW", R_["sale"], 0.2e-3), ("resonant tunnelling module, up to 1 mW", R_["rtd"], 1e-3), ("0.3-THz value, response down 11 times", M03 * 11 ** 2, 0.2e-3 * 11)]
rt, nslots, devJ, devP = [], 0, 0.0, 0.0
for nm, M, pm in want:
    q = pairs([x for x in REP.splitlines() if x.startswith(nm)][0][45:])
    for i, t in enumerate(PS):
        b = rep_table(M, pm, "trimmed", i)
        nslots += b["slots"] == int(q[0][i])
        devJ = max(devJ, abs(b["J"] / q[3][i] - 1)); devP = max(devP, abs(b["pJ"] / q[2][i] - 1))
        rt.append(dict(row=nm, friction_ps=t, made_again=b, relayed=dict(slots=q[0][i], reference_mW=q[1][i], pJ=q[2][i], J=q[3][i])))
        say("   %-42s %s ps: %2d slots (%2.0f), %.3f mW (%.2f), %.1f pJ (%s), %.3f J (%s)" % (nm, t, b["slots"], q[0][i], b["reference_mW"], q[1][i], b["pJ"], q[2][i], b["J"], q[3][i]))
test("the relayed table comes out of its formula with 11.59 ps per slot (its entries have two digits, so up to 5 % is rounding)", nslots >= len(rt) - 1 and devJ < 0.06,
     "%d of %d slot counts equal, pJ per read within %.1f %%, J per token within %.1f %% ; reference up to 0.2 mW (times the drop), 0.32 mW for the simulation" % (nslots, len(rt), 100 * devP, 100 * devJ))
alt = {}
for x in (T70, 10.4e-12, WINDOW, SLOT):
    alt["%.2f ps" % (x * 1e12)] = sum(rep_table(M, pm, "trimmed", i, t_slot=x)["slots"] == pairs([l for l in REP.splitlines() if l.startswith(nm)][0][45:])[0][i] for nm, M, pm in want for i in (0, 1))
say("   slot counts equal with another time per slot: " + ", ".join("%s: %d of %d" % (a, b, len(rt)) for a, b in alt.items()))
nr = [math.ceil(F2R[i] * OUT["1_the_papers_own_energies"]["mixers_as_noise_power_W_per_Hz"][t] / (2 * PCR[i] * WINDOW)) for i, t in enumerate(PS)]
jr = [token(t, 4, nr[i], LO)["all"] for i, t in enumerate(PS)]
OUT["3_the_relayed_table"] = dict(rows=rt, time_per_slot_ps=WINDOW * 1e12, slot_counts_equal_with=alt, power_per_count_uW=[p * 1e6 for p in PCR], F2=F2R, the_papers_mixers_with_this_rule=dict(slots=nr, J=jr))
say("   the paper's own mixers would take %d / %d slots and %.1f / %.1f J with that rule, not 6 / 12 and 7.1 / 14.4 : so the relayed reads are not counted as in Table 14" % (nr[0], nr[1], jr[0], jr[1]))

# ================================================================================================================= 4. the passage's numbers
say("\n4. THE PASSAGE'S NUMBERS")
P4 = {}
pw = [2 * power_strip(t, 4) for t in PS]
F67 = float(re.search(r"For a normal distribution this asks for an F of ([\d.]+) with taps of 4", MS).group(1))
t29 = [float(x) * 1e-12 for x in re.search(r"could read a tap of 4 cells in ([\d.]+) / ([\d.]+) ps", MS).groups()]
KEYP = "result_arch2.json: M4_laws / value / t / thermal / tap of 4 / signal_nW_per_count, for one strip: %s" % " / ".join("%.2f" % A2["M4_laws"]["value"][t]["thermal"]["tap of 4"]["signal_nW_per_count"] for t in PS)
prT = [F67 ** 2 * KB * 290 / (2 * x) * 1e6 for x in t29]
test("power per count against the stored key", all(abs(power_strip(t, 4) * 1e9 / A2["M4_laws"]["value"][t]["thermal"]["tap of 4"]["signal_nW_per_count"] - 1) < 1e-12 for t in PS), "%.2f / %.2f nW per strip" % tuple(power_strip(t, 4) * 1e9 for t in PS))
b13 = {}
for ln in MS.splitlines():
    if ln.startswith("| spread of a cell, read of one period; of three |"):
        b13["cell3"] = [float(re.search(r"; ([\d.]+) steps", c).group(1)) for c in ln.split("|")[2:4]]
    if ln.startswith("| F of a row of 16, parity rule, one period; three |"):
        b13["F16"] = [float(c.split(";")[1]) for c in ln.split("|")[2:4]]
    if ln.startswith("| the same with the middle class of errors, trimmed |"):
        b13["F16err"] = [float(c.split(";")[1]) for c in ln.split("|")[2:4]]
f2p = [1 / (1 / F67 ** 2 - (1 / b13["F16err"][i] ** 2 - 1 / b13["F16"][i] ** 2) / 4 - (2 * b13["cell3"][i]) ** 2) for i in (0, 1)]
f2s = {trim: {t: {n: 1 / (1 / F_for(reads(4)) ** 2 - fixed(t, trim, 4) ** 2 - arms(t, 4) ** 2 / n) for n in (1, 2, 4, 6, 8, 12)} for t in PS} for trim in TRIM}
say("   power per count: relayed 0.23 / 0.11 ; printed entries %.3f / %.3f (5.6 / 3.8 mV on 17 ohm) and %.3f / %.3f (from the 0.40 / 0.87 ps of Section 11.4) ; stored %.4f / %.4f uW" % (*[p * 1e6 for p in PCR], *prT, *[p * 1e6 for p in pw]))
say("   mV per count on one strip with 0.5 fF: stored %.3f / %.3f ; with the strip's action on the arms %.2f / %.2f ; these mV would give the stored power on %.1f / %.1f ohm (the 17 ohm stand in no file of the study)" % (*[FIELD05[4]["mV_per_count"][t] for t in PS], *[signal_mV(t, 4) for t in PS], *[(FIELD05[4]["mV_per_count"][t] * 1e-3) ** 2 / (8 * pw[i]) for i, t in enumerate(PS)]))
say("   F^2 left to the reader: relayed 51 / 56 (70 / 100) ; from printed entries %.1f / %.1f (%.0f / %.0f) ; stored at 1, 2, 4 slots: with a trim %s ; without %s" % (f2p[0], f2p[1], f2p[0] * 8 / 6, f2p[1] * 21 / 12,
    " ".join("%.1f/%.1f" % (f2s["trimmed"]["0.85"][n], f2s["trimmed"]["0.40"][n]) for n in (1, 2, 4)), " ".join("%.1f/%.1f" % (f2s["no trim"]["0.85"][n], f2s["no trim"]["0.40"][n]) for n in (1, 2, 4))))
say("   products, W^2/Hz per diode: [55] %.2e at 6 uW, [56] %.2e at 200 uW per diode ; but [47] %.2e at 30 uW ; the pair of 2023 %.2e" % (M18, M24, M19, M23))
say("   products near 1 THz: detectors on sale %.3e ; tunnelling modules %.2e and %.2e ; simulation %.2e to %.2e ; NOT in the passage: the detector of 2023 at 1.2 THz %.2e" % (M_SALE, *M_RTD, *M_SIM, M_1200))

TT = {}
for trim in TRIM:
    for t in PS:
        rows = []
        for n in range(1, 13):
            p = diode(t, trim, M03, n)
            if p is not None:
                rows.append(dict(slots=n, reference_uW=p * 1e6, allowed=p <= P_MAX, J=token(t, 4, n, p)["all"], J_amplifiers_1mW=token(t, 4, n, p, amps_1mW=True)["all"], J_faster_converter=token(t, 4, n, p, faster_below=8)["all"], parts=token(t, 4, n, p)))
        TT[t + " " + trim] = rows
        say("   M = 1e-23, %s ps, %-8s: " % (t, trim) + " ; ".join("%d slots %.0f uW %.2f J [%.2f]" % (r["slots"], r["reference_uW"], r["J"], r["J_amplifiers_1mW"]) for r in rows[:6]) + "   [ ] with 1 mW per amplifier at every length")
B = {(t, trim): best(t, trim, M03, pmax=P_MAX) for t in PS for trim in TRIM}
B2 = {(t, trim): token(t, 4, B[(t, trim)]["slots"], B[(t, trim)]["reference_W"], faster_below=8)["all"] for t in PS for trim in TRIM}
fmt = lambda b, trim: "%d / %d slots, %.0f / %.0f uW, %.3f / %.3f J" % (b[("0.85", trim)]["slots"], b[("0.40", trim)]["slots"], b[("0.85", trim)]["reference_W"] * 1e6, b[("0.40", trim)]["reference_W"] * 1e6, b[("0.85", trim)]["J"]["all"], b[("0.40", trim)]["J"]["all"])
say("   cheapest read of a diode with 1e-23 and at most 0.2 mW, counted as the machine arithmetic counts Table 14: with a trim %s ; without %s" % (fmt(B, "trimmed"), fmt(B, "no trim")))
say("   the same with the faster converter that a read of 4 slots needs (17 billion samples per second): %.2f / %.2f J ; without a trim %.2f / %.2f J" % (B2[("0.85", "trimmed")], B2[("0.40", "trimmed")], B2[("0.85", "no trim")], B2[("0.40", "no trim")]))
for trim in TRIM:
    for t in PS:
        say("      of it, %s ps, %-8s: %s" % (t, trim, ", ".join("%s %.4f" % (k, v) for k, v in B[(t, trim)]["J"].items())))
fj = [2 * B[(t, "trimmed")]["reference_W"] * B[(t, "trimmed")]["slots"] * SLOT * 1e15 for t in PS]
say("   the reference of such a read at the devices, with a source that loses nothing: %.1f / %.1f fJ (Section 11.7 leaves 2.5 / 1.9 fJ for a read)" % (fj[0], fj[1]))
say("   band that a read of 4 slots needs: %.1f GHz on each side of the reference ; the module of [56] passes about %.1f ; a read of 2 slots needs %.1f" % (B70 / 4 / 1e9, SOURCES["noise_2024"]["IF_GHz_both_sides"] / 2, B70 / 2 / 1e9))
OUT["4_the_passage"] = dict(power_per_count_uW=dict(printed_mV_and_17_ohm=[p * 1e6 for p in PCR], printed_receiver_at_290_K=prT, stored=[p * 1e6 for p in pw], key=KEYP), F2_left=dict(printed=f2p, stored_by_slots=f2s), by_length_of_the_read=TT,
                            cheapest={t + " " + trim: B[(t, trim)] for t in PS for trim in TRIM}, cheapest_with_the_faster_converter={t + " " + trim: B2[(t, trim)] for t in PS for trim in TRIM}, reference_at_the_devices_fJ_per_read=fj,
                            products=dict(ref55=M18, ref56=M24, ref47=M19, pair_2023=M23, detectors_on_sale=M_SALE, tunnelling_modules=M_RTD, simulation=M_SIM, detector_2023_at_1200_GHz=M_1200))


# ================================================================================================================= 5. the bound
def bound(t, trim, pmax, budget=CARD, t_slot=T70, amps_1mW=False, faster_below=None, F2=None, pc=None, nmax=400):
    """largest product M at which a token costs the budget, the reference per diode at most pmax"""
    b = None
    for n in range(1, nmax):
        z = token(t, 4, n, 0.0, amps_1mW=amps_1mW, faster_below=faster_below)["all"]
        p = min(pmax, (budget - z) / (2 * n * SLOT * reads(4) / ETA))
        q = (1 / F_for(reads(4)) ** 2 - fixed(t, trim, 4) ** 2 - arms(t, 4) ** 2 / n) if F2 is None else 1 / F2
        if p <= 0 or q <= 0:
            continue
        M = p * 2 * (pc or 2 * power_strip(t, 4)) * n * t_slot * q
        if b is None or M > b["M"]:
            b = dict(M=M, slots=n, reference_W=p)
    return b


say("\n5. THE BOUND AGAINST THE CARD, %.2f J (W^2/Hz per diode)" % CARD)
x = [r for r in A2["M4_against_the_card"]["rows"] if r["against"].startswith("graphics card, 1.95") and r["target"] == "less than one wrong read per token"]
okb, det = True, []
for r in x:                                                                # test of the budget: the paper's own bound for its mixers, 0.34 / 0.10 mW (Table B18)
    t, trim = r["friction_ps"], "trimmed" if r["trimmed"] else "no trim"
    mine = (CARD - token(t, 4, r["slots"], 0.0)["all"]) / (2 * r["slots"] * SLOT * reads(4) / ETA)
    okb &= abs(mine / r["parts"]["oscillator power per mixer"]["alone"] - 1) < 1e-9
    det.append("%s %s %.3f mW" % (t, trim, mine * 1e3))
test("the budget of the bound: the paper's 0.34 / 0.10 mW for its mixers", okb, "; ".join(det) + " (stored: M4_against_the_card / oscillator power per mixer / alone)")
BD = {}
LIN, COMP, REC = (SOURCES["detector_on_sale"][k] for k in ("linear_up_to_W", "one_dB_compression_W", "recommended_at_most_W"))
for nm, pm in (("up to 3.2 uW", LIN), ("up to 10 uW", COMP), ("up to 0.1 mW", 0.1e-3), ("up to 0.2 mW", P_MAX), ("up to 0.5 mW", REC), ("up to 1 mW", 1e-3), ("any reference", 1.0)):
    BD[nm] = {}
    for trim in TRIM:
        a = {t: bound(t, trim, pm) for t in PS}
        r_ = {t: bound(t, trim, pm, t_slot=WINDOW, amps_1mW=True, faster_below=8, F2=F2R[(0 if trim == "trimmed" else 2) + i], pc=PCR[i]) for i, t in enumerate(PS)}
        BD[nm][trim] = dict(stored_rules=a, the_reports_rules=r_)
        say("   %-14s %-8s: stored rules %.3f / %.3f x 10^-22 (%d / %d slots, %.4f / %.4f mW) ; the report's rules %.2f / %.2f x 10^-22" % (nm, trim, a["0.85"]["M"] * 1e22, a["0.40"]["M"] * 1e22, a["0.85"]["slots"], a["0.40"]["slots"], a["0.85"]["reference_W"] * 1e3, a["0.40"]["reference_W"] * 1e3, r_["0.85"]["M"] * 1e22, r_["0.40"]["M"] * 1e22))
OUT["5_the_bound"] = dict(relayed="1.9 / 0.7 with a trim and up to 0.2 mW (report, Section 5: 1.6 / 0.5 with 0.1 mW, 2.2 / 0.9 with up to 1 mW; without 1.2 / 0.3, 1.4 / 0.4, 1.6 / 0.5)", rows=BD)
want5 = {("up to 0.1 mW", "trimmed"): (1.6, 0.5), ("up to 0.2 mW", "trimmed"): (1.9, 0.7), ("up to 1 mW", "trimmed"): (2.2, 0.9), ("up to 0.1 mW", "no trim"): (1.2, 0.3), ("up to 0.2 mW", "no trim"): (1.4, 0.4), ("up to 1 mW", "no trim"): (1.6, 0.5)}
bad = [(k, [round(BD[k[0]][k[1]]["the_reports_rules"][t]["M"] * 1e22, 2) for t in PS]) for k, v in want5.items() if any(abs(BD[k[0]][k[1]]["the_reports_rules"][t]["M"] * 1e22 - v[i]) > 0.06 for i, t in enumerate(PS))]
test("the report's own bounds come out with its rules", len(bad) <= 1, "12 values compared to one decimal; the pairs that differ by more than 0.06: %s" % (bad or "none"))

# ================================================================================================================= 6. parts measured or on sale near 1 THz
say("\n6. PARTS MEASURED OR ON SALE NEAR 1 THz: joules per token, counted as in Table 14 (card: %.2f J)" % CARD)
LN = J("model", "physics", "p4_lines8.json")["friction"]
P_ARM = {t: (LN[t]["power_uW"]["L"] + LN[t]["power_uW"]["H"]) / 2 * 1e-6 for t in PS}
SETTLE = float(re.search(r"noise bandwidth 1/\(2T\), (\d+) ps more per read to settle", NOTE).group(1)) * 1e-12


def stays_on(t, trim, M, pmax, k=4):
    """the machine arithmetic's own variant: the clock stays on for the whole read and the receiver integrates over all of it but 5 ps ; the cheapest reference up to pmax (W)"""
    q0 = 1 / F_for(reads(k)) ** 2 - fixed(t, trim, k) ** 2
    b = None
    for i in range(0, 801):
        p = pmax * 10 ** (-i / 200)
        T = (M / (2 * 2 * power_strip(t, k) * p) + arms(t, k) ** 2 * SLOT) / q0 + SETTLE
        n, N = T / SLOT, reads(k)
        e = 2 * k * P_ARM[t] * T * N / ETA + 2 * p * T * N / ETA + 2 * (AMP_LO if n >= AMP_N else AMP_HI) * T * N + converter_J(k, max(1, n), 8) * N + FA4 * CEL / 32 * E_FA + MEM + HOST
        if b is None or e < b["J"]:
            b = dict(J=e, read_ps=T * 1e12, reference_W=p)
    return b


okv, dv = True, []
for t in PS:
    for trim in TRIM:
        st = ROW[("D4", t, trim == "trimmed")]["targets"]["less than one wrong read per token"]["clock_stays_on"]
        q0 = 1 / F_for(reads(4)) ** 2 - fixed(t, trim, 4) ** 2
        T = ((NOISE_A / math.sqrt(2) / signal_mV(t, 4)) ** 2 * T70 + arms(t, 4) ** 2 * SLOT) / q0 + SETTLE
        okv &= abs(T * 1e12 / st["read_time_ps"] - 1) < 1e-9
        dv.append("%.1f ps" % (T * 1e12))
test("the variant 'clock stays on' against the stored read times of the paper's mixers", okv, ", ".join(dv))
PARTS = [("detectors on sale [57], 27.1 pW per root hertz", M_SALE, (LIN, COMP, P_MAX, REC, None)), ("module with a tunnelling diode [58], 40 V/W", M_RTD[0], (P_MAX, 1e-3, None)), ("module with a tunnelling diode [58], 32 V/W", M_RTD[1], (P_MAX, 1e-3, None)),
         ("barrier diode, response 11 times down (second-hand; report)", M03 * 121, (P_MAX, 2.2e-3, None)), ("NOT in the passage: detector of 2023, 17 pW per root hertz at 1.2 THz", M_1200, (LIN, COMP, P_MAX, REC, None))]
f_ = lambda b: "%.3g J (%d slots, %.3g mW)" % (b["J"]["all"], b["slots"], b["reference_W"] * 1e3) if b else "never"
P6 = {}
for nm, M, pms in PARTS:
    P6[nm] = dict(M=M, cases=[])
    for pm in pms:
        row = {trim: {t: best(t, trim, M, pmax=pm) for t in PS} for trim in TRIM}
        P6[nm]["cases"].append(dict(rule="stored rules", reference_up_to_W=pm, result=row))
        say("   %-72s ref <= %-9s: trim %s / %s ; no trim %s / %s" % (nm, "any" if pm is None else "%.4g mW" % (pm * 1e3), f_(row["trimmed"]["0.85"]), f_(row["trimmed"]["0.40"]), f_(row["no trim"]["0.85"]), f_(row["no trim"]["0.40"])))
    for rn, kw in (("the whole burst counts, 10.4 ps per slot", dict(t_slot=10.4e-12)), ("the report's 11.59 ps per slot", dict(t_slot=WINDOW))):
        row = {trim: {t: best(t, trim, M, pmax=REC, **dict(kw)) for t in PS} for trim in TRIM}
        P6[nm]["cases"].append(dict(rule=rn, reference_up_to_W=REC, result=row))
        say("      %s, ref <= 0.5 mW: trim %.2f / %.2f J ; no trim %.2f / %.2f J" % (rn, *[row["trimmed"][t]["J"]["all"] for t in PS], *[row["no trim"][t]["J"]["all"] for t in PS]))
    v = {trim: {t: stays_on(t, trim, M, 5e-3) for t in PS} for trim in TRIM}
    P6[nm]["clock_stays_on_any_reference"] = v
    say("      the clock stays on for the whole read (the machine arithmetic's own variant), any reference: trim %.2f / %.2f J ; no trim %.2f / %.2f J" % (*[v["trimmed"][t]["J"] for t in PS], *[v["no trim"][t]["J"] for t in PS]))
# taps of 1 and 2 cells with the detectors on sale, any reference
k12 = {k: {trim: {t: best(t, trim, M_SALE, k=k)["J"]["all"] for t in PS} for trim in TRIM} for k in (1, 2, 4)}
say("   detectors on sale, any reference, by the cells on a tap: " + " ; ".join("%d: trim %.2f / %.2f, no trim %.2f / %.2f J" % (k, *[k12[k][trim][t] for trim in TRIM for t in PS]) for k in k12))
P6["detectors_on_sale_by_cells_per_tap"] = k12
# the relayed range of the report's Section 1
rng = [rep_table(R_["sale"], 0.5e-3, "trimmed", i)["J"] for i in (0, 1)] + [rep_table(M03 * 121, 2.2e-3, "trimmed", i)["J"] for i in (0, 1)]
rs = [best(t, "trimmed", M_SALE, pmax=REC)["J"]["all"] for t in PS] + [best(t, "trimmed", M03 * 121, pmax=2.2e-3)["J"]["all"] for t in PS]
P6["the_reports_range"] = dict(relayed="1.7 to 9.0 / 3.9 to 21", with_its_rules=rng, with_the_stored_rules=rs)
say("   the report's range, 1.7 to 9.0 / 3.9 to 21 J: with its rules %.1f to %.1f / %.1f to %.1f ; with the stored rules %.1f to %.1f / %.1f to %.1f" % (rng[0], rng[2], rng[1], rng[3], rs[0], rs[2], rs[1], rs[3]))
lim = {}
for trim in TRIM:
    for t in PS:
        q = 1 / F_for(reads(4)) ** 2 - fixed(t, trim, 4) ** 2
        lim[t + " " + trim] = {rn: M_SALE / (2 * power_strip(t, 4) * q) / ETA * SLOT / x_ * reads(4) for rn, x_ in (("7.14 ps", T70), ("10.4 ps", 10.4e-12), ("11.59 ps", WINDOW), ("the whole read", SLOT))}
say("   detectors on sale: the reference alone takes at least so many J per token, whatever its strength (integration per slot 7.14 ps / 10.4 / 11.59 / the whole read): " + " ; ".join("%s %s" % (a, " / ".join("%.2f" % y for y in z.values())) for a, z in lim.items()))
P6["detectors_on_sale_reference_alone_J"] = lim
# the ordinary mixers of 2026 near 1.2 THz (they need a bias-free reading only of the text: 2 mW at half the frequency ; the source of 0.2 % is assumed for it)
mx = SOURCES["mixer_2026"]
P6["mixer_2026"] = {}
for nm, T, nmin in (("its own noise, as if its amplifier had the band of any read", mx["T_K"], 1), ("its own noise and its own amplifier's band of 9 GHz", mx["T_K"], math.ceil(1 / (2 * mx["amplifier_GHz"] * 1e9) / T70)), ("the amplifier that the paper assumes behind it (10 dB at 50 ohm)", mx["T_K"] - mx["amplifier_K"] + 10 ** (mx["loss_dB"] / 10) * 2900, 1)):
    r = {}
    for trim in TRIM:
        for t in PS:
            n = nmin
            while (lambda p: p is None or p > mx["reference_W"])(diode(t, trim, KB * T * mx["reference_W"], n)):
                n += 1
            r[t + " " + trim] = dict(slots=n, J=token(t, 4, n, mx["reference_W"], faster_below=8)["all"])
    P6["mixer_2026"][nm] = r
    say("   NOT in the passage: ordinary mixer of 2026 at 1.13 THz, 2 mW each, %s: %s" % (nm, " ; ".join("%s %d slots %.2f J" % (a, z["slots"], z["J"]) for a, z in r.items())))
OUT["6_parts_near_1_THz"] = P6

# ================================================================================================================= 7. what each assumption is worth
say("\n7. WHAT EACH ASSUMPTION IS WORTH (a diode with 1e-23 W^2/Hz, up to 0.2 mW ; the bound with up to 0.2 mW)")
A7 = {}
CASES = [("stored rules", dict(), 1.0), ("time per slot 11.59 ps (the report)", dict(t_slot=WINDOW), 1.0), ("time per slot 10.4 ps (the burst's window squared)", dict(t_slot=10.4e-12), 1.0), ("1 mW per amplifier at every length (the report)", dict(amps_1mW=True), 1.0),
         ("converter of the fastest kind below 8 slots (the report; Section 11.2)", dict(faster_below=8), 1.0), ("published noise counted on one side only", dict(), 0.5), ("half of the tap's power reaches the diodes", dict(), 2.0), ("product 0.66e-23 ([55])", dict(), M18 / M03), ("product 4e-23 (the pair of 2023)", dict(), M23 / M03),
         ("product 2.1e-22 (the module of [47])", dict(), M19 / M03), ("product 1e-23 at 0.3 THz, response at 1 THz 2.9 times lower", dict(), 2.9 ** 2)]
for nm, kw, fM in CASES:
    r = {trim: {t: best(t, trim, M03 * fM, pmax=P_MAX, **dict(kw)) for t in PS} for trim in TRIM}
    bb = {trim: {t: bound(t, trim, P_MAX, **dict(kw))["M"] / (fM if nm.startswith(("published", "half")) else 1.0) for t in PS} for trim in TRIM}
    A7[nm] = dict(read=r, bound=bb)
    say("   %-72s: %s ; no trim %s ; bound %.2f / %.2f (no trim %.2f / %.2f) x 10^-22" % (nm, " / ".join("%d slots %.2f J" % (r["trimmed"][t]["slots"], r["trimmed"][t]["J"]["all"]) if r["trimmed"][t] else "never" for t in PS), " / ".join("%d slots %.2f J" % (r["no trim"][t]["slots"], r["no trim"][t]["J"]["all"]) if r["no trim"][t] else "never" for t in PS),
        bb["trimmed"]["0.85"] * 1e22, bb["trimmed"]["0.40"] * 1e22, bb["no trim"]["0.85"] * 1e22, bb["no trim"]["0.40"] * 1e22))
drop = {trim: [math.sqrt(BD["up to 0.2 mW"][trim]["stored_rules"][t]["M"] / M03) for t in PS] for trim in TRIM}
say("   from 0.3 to 1 THz the response of the diode may fall by %.1f / %.1f times with a trim and %.1f / %.1f without, before a token costs the card's 1.95 J (relayed, Section 5: 4.7 / 2.9 and 4.0 / 2.1)" % (*drop["trimmed"], *drop["no trim"]))
OUT["7_assumptions"] = dict(cases=A7, drop_of_the_response_allowed=drop)

# ================================================================================================================= 8. the table: relayed, printed, stored
a2 = lambda x, f="%.2f": " / ".join(f % y for y in x)
sb = lambda trim: [BD["up to 0.2 mW"][trim]["stored_rules"][t]["M"] * 1e22 for t in PS]
rb = lambda trim: [BD["up to 0.2 mW"][trim]["the_reports_rules"][t]["M"] * 1e22 for t in PS]
TAB = [
    ("power per count, both strips, uW", "0.23 / 0.11", a2([p * 1e6 for p in PCR]) + "; from Section 11.4 " + a2(prT), a2([p * 1e6 for p in pw]), "differs by one in the last digit", KEYP),
    ("mV per count on one strip", "5.6 / 3.8", "5.6 / 3.8 (Table 16)", a2([FIELD05[4]["mV_per_count"][t] for t in PS]), "holds", "p3_field8.json: mV_per_count, K 4, space_nm 200, load_fF 0.5"),
    ("resistance of a tap, ohm", "17", "not printed", "not stored", "inferred by the report from two printed entries", "no file; %.1f / %.1f ohm give the stored power" % tuple((FIELD05[4]["mV_per_count"][t] * 1e-3) ** 2 / (8 * pw[i]) for i, t in enumerate(PS))),
    ("F^2 left to the reader, trim", "51 / 56", a2(f2p, "%.1f"), "%s at 4 slots (%s at 1)" % (a2([f2s["trimmed"][t][4] for t in PS], "%.0f"), a2([f2s["trimmed"][t][1] for t in PS], "%.0f")), "holds for a read of one slot; the arms' noise falls with the slots", "p2_noise_summary.json, q_d_budget.json, F of M3_versions"),
    ("F^2 left to the reader, no trim", "70 / 100", a2([f2p[0] * 8 / 6, f2p[1] * 21 / 12], "%.0f"), "%s at 4 slots" % a2([f2s["no trim"][t][4] for t in PS], "%.0f"), "close", "the same"),
    ("product at 0.3 THz, 10^-23 W^2/Hz", "about 1", "%.2f [55], %.2f [56]" % (M18 * 1e23, M24 * 1e23), "%.0f in the study's own reader C (3e-19 W/Hz with 70 uW)" % (NOISE_C * P_C * 1e23), "holds for [55] and [56]; [47] has %.0f" % (M19 * 1e23), "abstracts; p3_reader8.json, noise_mV_one_slot / C_W_per_Hz"),
    ("slots per read", "2", "2 (report's rule)", "%d / %d" % tuple(B[(t, "trimmed")]["slots"] for t in PS), "DIFFERS", "result_arch2.json, note of M3_versions: 70 GHz per slot; 100 mW per amplifier below 4 slots"),
    ("J per token, trim", "0.41 / 0.57", a2([rep_table(M03, P_MAX, "trimmed", i)["J"] for i in (0, 1)]), a2([B[(t, "trimmed")]["J"]["all"] for t in PS]) + " (with a faster converter " + a2([B2[(t, "trimmed")] for t in PS]) + ")", "DIFFERS", "the same rules; M3_energy_by_part, memory, host"),
    ("J per token, no trim", "0.44 / 0.77", a2([rep_table(M03, P_MAX, "no trim", i)["J"] for i in (0, 1)]), a2([B[(t, "no trim")]["J"]["all"] for t in PS]) + " (with a faster converter " + a2([B2[(t, "no trim")] for t in PS]) + ")", "DIFFERS", "the same"),
    ("bound, trim, up to 0.2 mW, 10^-22", "1.9 / 0.7", a2(rb("trimmed")), a2(sb("trimmed")), "DIFFERS", "the same; budget as M4_against_the_card"),
    ("bound, no trim, up to 0.2 mW, 10^-22 (report, Section 5)", "1.4 / 0.4", a2(rb("no trim")), a2(sb("no trim")), "DIFFERS", "the same"),
    ("product, detectors on sale, 10^-22", "1.8", "-", "%.2f (published value)" % (M_SALE * 1e22), "holds", "[57], p. 7"),
    ("product, two modules, 10^-21", "1.0 and 1.6", "-", "%.2f and %.2f (published values and 402 ohm)" % tuple(m * 1e21 for m in M_RTD), "holds, on an assumed resistance", "[58]"),
    ("product, simulation at 2 THz, 10^-22", "0.3 to 1.0", "-", "%.2f to %.2f (published values)" % tuple(m * 1e22 for m in M_SIM), "holds", "[59]"),
    ("the card, J", "1.95", "1.95", "%.2f" % CARD, "holds", "result_arch2.json: inputs / graphics_card"),
    ("the report's range for parts near 1 THz, J", "1.7 to 9.0 / 3.9 to 21", "%.1f to %.1f / %.1f to %.1f" % (rng[0], rng[2], rng[1], rng[3]), "%.1f to %.1f / %.1f to %.1f" % (rs[0], rs[2], rs[1], rs[3]), "DIFFERS", "the same rules (not in the passage)")]
OUT["8_table"] = [dict(zip(("quantity", "relayed", "from_printed_entries", "from_stored_results", "verdict", "where"), r)) for r in TAB]
say("\n8. RELAYED | FROM THE PAPER'S PRINTED ENTRIES (the report's rules) | FROM THE STORED RESULTS (the machine arithmetic's rules) | VERDICT")
for r in TAB:
    say("   %-58s | %-22s | %-44s | %-62s | %s" % r[:5])
say("\n%d tests, %d passed" % (len(OUT["tests"]), sum(x["passed"] for x in OUT["tests"])))
OUT["printed"] = PRINT
json.dump(OUT, open(NEW, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
