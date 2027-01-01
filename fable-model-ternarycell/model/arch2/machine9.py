# -*- coding: utf-8 -*-
"""machine9.py (lane arch, second sitting): the unit as the physics check leaves it (M3), what would have to be true (M4), the traffic again (M6) and the tiers again (M7).
Own program; the first sitting's machine8.py was the model for the inputs and the layout, no line of it is used for a new number.  Its results are read only to print them beside.
Label: design arithmetic (one program) on the two codes, the design program, a kinetic program, a field calculation and published devices, as each input says.
usage: PY_VENV -B -X utf8 machine9.py out\\machine9.json > out\\machine9.out"""
import json
import math
import os
import sys
import time
from statistics import NormalDist
import reader9 as R

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..")
L = lambda *p: json.load(open(os.path.join(MOD, *p), encoding="utf-8"))
M8, W8, N8 = L("arch", "out", "machine8.json"), L("arch", "out", "work8.json"), L("arch", "out", "netlist8.json")
PHR, P67 = L("physics", "p2_rows_summary.json"), L("physics", "p67_8.json")
OUT = dict(made_by="lane arch, second sitting, machine9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (one program)")
INP = {}
nd = NormalDist()
say = lambda *a: print(*a, flush=True)
PS = R.PS


def inp(key, val, unit, src):
    INP[key] = dict(value=val, unit=unit, source=src)
    return val


# ------------------------------------------------------------------------------------------------------------------ inputs
CEL = inp("products_per_token", W8["totals"]["ternary_macs_per_token"], "ternary weight times 8-bit activation", "arch\\out\\work8.json, checked by lane check (c1_workload.json); shapes: Part III, Table T4 (external)")
STEPS = inp("matrix_steps_per_token", W8["totals"]["matrix_steps_one_after_another"], "", "arch\\out\\work8.json")
STREAM = inp("weights_per_token", W8["input_data"]["rows"][0]["weights_GB"] * 1e9, "byte", "Part III, Section 3 (5.669 GB, external); arch\\out\\work8.json")
STATE = W8["input_data"]["rows"][0]["GDN_state_read_and_written_GB"] * 1e9
KVB = W8["input_data"]["KV_bytes_per_token_of_context"]
CTX = {"4k": 4096, "32k": 32768, "262k": 262144}
SLOT = inp("slot", R.SLOT, "s", "Part VII, Section 4.3")
E_BIT = inp("memory_energy", 4e-12, "J per bit", "Part III, Section 4.5 (its reference 19, HBM2 class); 3.9 to 7.0 pJ per bit for HBM2 in sources.md no. 2")
BW = inp("memory_bandwidth", 3e12, "byte/s", "Part III, Table T6, largest case")
ETA = inp("efficiency_of_the_1_THz_source", R.ETA, "1-THz power over supply power", "physics\\sources.md no. 31: 0.23 mW at 0.86 THz with 0.2 % of the supply (abstract read there)")
E_FA = inp("one_full_adder", 0.007e-12 / 8, "J", "an INT8 addition takes 0.007 pJ at 7 nm (sources.md no. 1), divided by 8")
FP = inp("host_operations", dict(FP16_add=0.16e-12, FP16_mul=0.34e-12, FP32_add=0.38e-12, FP32_mul=1.31e-12), "J per operation at 7 nm", "sources.md no. 1")
E_GPU = inp("graphics_card", 1.95, "J per token, whole board, RTX 5090, model of September", "Part III, Section 3.1 (external)")
P_GPU = inp("graphics_card_power", 1.95 * 129.9, "W while it decodes", "1.95 J x 129.9 tokens/s, Part III, Section 3.1 (external)")
GPU25 = inp("graphics_card_2_5", dict(plain=163, multi_token=312), "tokens/s of Ternary Bonsai 2.5 on an RTX 5090", "whitepaper, p. 5 and p. 7 (published)")
CELL_UM2 = inp("area_of_a_cell", P67["cell_area_um2"], "um2: sheet alone, with 200 nm between the arms, with 200 nm on all sides", "Part VII, Table 3 and Section 3.5; physics\\p67_8.json")
W_LATCH = inp("holding_two_latches_per_cell", 51e-3, "W for all 51.2 x 10^9 arms", "physics\\p5_hold8.json, holders (2 pA per latch at 0.5 V, 65 nm)")
E_SET = inp("new_weight_on_the_inner_gates", P67["P6"]["energy_per_new_weight_fJ"]["inner_gate_alone"] * 1e-15, "J per weight", "physics\\p67_8.json, P6")
CLK = {t: 2 * R.P_ARM[t] * R.WIN for t in PS}
INP["clock_of_a_cell_per_burst"] = dict(value=CLK, unit="J at 1 THz, at the gates", source="physics\\p4_lines8.json (kinetic check) x 10.4 ps (integral of the burst's window squared)")
T_SLOW = inp("one_sign_per_ns", 1.0e-9, "s per read with the slow input", "physics\\REPORT.md, P4: about 1 GBd is in reach (judgement)")

FA = {"D1": 248, "D2": 248, "D4": 184, "D8": 120, "D16": 72}
for r in N8["rows"]:
    if r["version"].startswith("A2, K = 4"):
        FA["A2"] = r["full_adders"]
INP["full_adders_per_block_of_32"] = dict(value=FA, unit="", source="arch\\out\\netlist8.json (a netlist check); D1 = one cell with the sign input and the parity: check\\out\\c1_netlist.json")

# ------------------------------------------------------------------------------------------------------------------ versions
PL1 = lambda K: (2 / 3) / 12 * K / sum(4 ** m for m in range(8))          # Part III's line: rate of wrong reads whose error power is that of the 8-bit blocks (one bit per slot, parity)
PL2 = lambda K: (2 / 3) / 12 * K / sum(16 ** m for m in range(4))         # the same for two bits per slot, signed sizes, parity
SIG8 = math.sqrt((2 / 3) / 12) / 127.5                                    # noise of one cell in steps at which an unrounded read stands on the line
VER = {  # k cells per tap, taps whose mixers are added before the decision, slots per activation, room in steps, rms size of the clock, adders
    "D1": dict(k=1, m=1, S=8, room=1.0, size=1.0, pl=PL1, fa=FA["D1"], what="digital, one cell per tap"),
    "D2": dict(k=2, m=1, S=8, room=1.0, size=1.0, pl=PL1, fa=FA["D2"], what="digital, two cells per tap"),
    "D4": dict(k=4, m=1, S=8, room=1.0, size=1.0, pl=PL1, fa=FA["D4"], what="digital, a row of 16 read as four taps of 4 cells, each tap decoded by itself, the four counts added by logic"),
    "D16 base band": dict(k=4, m=4, S=8, room=1.0, size=1.0, pl=PL1, fa=FA["D16"], what="digital, a row of 16, the outputs of four taps' mixers added before one converter (lane physics' four taps)"),
    "D16 one tap": dict(k=16, m=1, S=8, room=1.0, size=1.0, pl=PL1, fa=FA["D16"], what="digital, a row of 16 on one tap: NOT possible on a real strip, for comparison only"),
    "A2": dict(k=4, m=1, S=4, room=1 / 3, size=math.sqrt((1 / 9 + 1) / 2), pl=PL2, fa=FA["A2"], what="analogue, two bits per slot (four signed sizes), taps of 4 cells, parity"),
}
G2 = {"0.85": 0.348, "0.40": 0.290}                                       # the small clock of two bits per slot in the hot arm (physics, P2)
ARM2 = {t: math.sqrt(PHR["friction"][t]["two_bits_arms"]["small"] ** 2 + PHR["friction"][t]["two_bits_arms"]["full"] ** 2) for t in PS}    # a cell, mean over the four sizes, one period
GAIN3 = {t: R.CELL[t] / R.CELL3[t] for t in PS}
DUTY = {"A2": {t: (G2[t] ** 2 + 1) / 2 for t in PS}, "A8": {t: M8["clock_duty"]["value"][t]["AN8"] for t in PS}}


def need(v, t, F, trim=True, load=0.5, integrate=False):
    """slots a read must last (a real number), or None.  integrate = the clock stays on and the receiver integrates over the whole read: 1/(2T) of bandwidth in place of 70 GHz per slot"""
    c = VER[v]
    r, a = R.spread(t, c["k"], "A", load)
    if v == "A2":
        a = ARM2[t] * math.sqrt(c["k"]) / GAIN3[t]
    fx = (R.FIX16_TRIM if trim else R.FIX16_NOTRIM)[t] * math.sqrt(c["k"] * c["m"] / 16) * c["size"]
    q = (c["room"] / F) ** 2 - fx * fx
    if q <= 0:
        return None
    f = 1 / (2 * SLOT) / 70e9 if integrate else 1.0
    return (r * r * f + a * a) * c["m"] / q


def parts(v, t, N, reader="A", T_lo=None):
    """J per token by part, arms and oscillator at 1 THz; N slots per read (whole slots, a burst in each)"""
    c = VER[v]
    K = c["k"] * c["m"]
    e = R.energies(t, c["k"], N, reader, c["m"])
    n = CEL * c["S"] / K
    if v == "A2":
        e["arms"] *= DUTY["A2"][t]
        e["converter"] = R.STEPS_FOM and [f for q, f in R.STEPS_FOM if N >= q][-1] * 2 ** (R.bits_of(3 * K) + 1)
    return dict(arms=e["arms"] * n, oscillator=e["oscillator"] * n, amplifiers=e["amplifiers"] * n, converter=e["converter"] * n, adders=c["fa"] * CEL / 32 * E_FA), n


def total_supply(p, eta=None):
    eta = eta or ETA
    return (p["arms"] + p["oscillator"]) / eta + p["amplifiers"] + p["converter"] + p["adders"]


rows = []
say("M3a. slots per read and energy of the reads per token; reader A (Part VII's mixer and amplifier), tap load 0.5 fF, hot arms, middle budget of fixed errors")
say("version         friction trim | F and slots at Part III's line | F and slots for less than one wrong read per token | slots for 1e-9 | reads/token | at < 1 wrong per token, J: devices, supply | at the line: supply")
for v, c in VER.items():
    K = c["k"] * c["m"]
    for t in PS:
        for trim in (True, False):
            n_reads = CEL * c["S"] / K
            Fl, Ft = R.f_of(c["pl"](K)), R.f_of(1 / n_reads)
            row = dict(version=v, what=c["what"], friction_ps=t, trimmed=trim, cells_per_tap=c["k"], cells_per_decision=K, slots_per_activation=c["S"], reads_per_token=n_reads, taps=CEL / c["k"], full_adders_per_block_of_32=c["fa"], targets={})
            for nm, F in (("Part III's line", Fl), ("less than one wrong read per token", Ft), ("one in 10^9 reads", 6.11)):
                N = need(v, t, F, trim)
                Ni = None if N is None else max(1, math.ceil(N - 1e-9))
                d = dict(F=F, wrong_reads_per_token=R.two_q(F) * n_reads, slots_exact=N, slots=Ni)
                if Ni:
                    p, _ = parts(v, t, Ni)
                    dev = sum(p.values())
                    d.update(read_time_ps=Ni * SLOT * 1e12, symbol_rate_on_a_clock_line_GBd=1e-9 / (Ni * SLOT), J_per_token_by_part=p, J_per_token_devices=dev, J_per_token_supply=total_supply(p))
                    Nc = need(v, t, F, trim, integrate=True)
                    Tc = Nc * SLOT + 5e-12
                    e_arm = 2 * CEL * c["S"] * R.P_ARM[t] * Tc * (DUTY["A2"][t] if v == "A2" else 1)
                    e_lo = 2 * 1.5e-3 * c["m"] * Tc * n_reads
                    amp = 2 * c["m"] * (0.1 if Tc < 4 * SLOT else 1e-3) * Tc * n_reads
                    cv = p["converter"]
                    d["clock_stays_on"] = dict(read_time_ps=Tc * 1e12, J_per_token_supply=(e_arm + e_lo) / ETA + amp + cv + p["adders"], arms_1_THz_J=e_arm, oscillator_1_THz_J=e_lo, amplifiers_J=amp)
                row["targets"][nm] = d
            rows.append(row)
            a, b, e9 = (row["targets"][q] for q in ("Part III's line", "less than one wrong read per token", "one in 10^9 reads"))
            say("%-15s %s %-8s | %.2f %6s %4s | %.2f %6s %4s | %4s | %.3g | %s | %s" % (v, t, "trim" if trim else "no trim", a["F"], "-" if a["slots_exact"] is None else "%.2f" % a["slots_exact"], a["slots"], b["F"], "-" if b["slots_exact"] is None else "%.2f" % b["slots_exact"], b["slots"], e9["slots"], n_reads,
                "-" if not b["slots"] else "%.3f, %.2f (clock stays on: %.0f ps, %.2f)" % (b["J_per_token_devices"], b["J_per_token_supply"], b["clock_stays_on"]["read_time_ps"], b["clock_stays_on"]["J_per_token_supply"]), "-" if not a["slots"] else "%.2f (stays on %.2f)" % (a["J_per_token_supply"], a["clock_stays_on"]["J_per_token_supply"])))
OUT["M3_versions"] = dict(rows=rows, note="reader A: noise of 2.29 mV on one strip in a slot (70 GHz), two strips; the arms' noise is that of hot arms with a read of three periods (kinetic program with noise); fixed errors: lane design's middle budget, scaled with the root of the cells per decision; "
                          "supply: arms and oscillator divided by 0.002; amplifiers 100 mW each below 4 slots and 1 mW from 4 slots on (estimates of lane physics); 'clock stays on': own variant, noise bandwidth 1/(2T), 5 ps more per read to settle")
ROW = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in rows}

# load of the tap
ld = {}
for t in PS:
    for load in (0.2, 0.5, 1.0, 2.0, 5.0):
        F = R.f_of(1 / (CEL * 8 / 4))
        ld["%s ps, %.1f fF" % (t, load)] = {tr: need("D4", t, F, tr == "trimmed", load) for tr in ("trimmed", "no trim")}
OUT["M3_load_of_a_tap"] = dict(value=ld, unit="slots (exact) for less than one wrong read per token, taps of 4")
say("\nslots against the load of a tap (taps of 4, less than one wrong read per token): " + "; ".join("%s %.1f (no trim %.1f)" % (k, x["trimmed"], x["no trim"]) for k, x in ld.items()))

# one slot per activation, not rounded: noise alone, taps of 4 cells (the row length does not matter)
a8 = {}
for t in PS:
    r, a = R.spread(t, 4)
    s1 = math.hypot(r, a) / 2                                              # steps per cell in one slot
    for dB in (42.5, 30.0, 20.0):
        s = SIG8 * 10 ** ((42.5 - dB) / 20)
        N = (s1 / s) ** 2
        n = CEL / 4
        e = dict(arms=CEL * CLK[t] * DUTY["A8"][t] * N, oscillator=n * 2 * 1.5e-3 * N * SLOT, amplifiers=n * 2 * 1e-3 * N * SLOT, converter=n * 2.5e-15 * 2 ** (math.log2(8 / (s * 2 * math.sqrt(12))) + 1))
        a8["%s ps, %.1f dB" % (t, dB)] = dict(slots_per_read=N, read_time_ns=N * SLOT * 1e9, slots_per_activation=N, J_per_token_by_part=e, J_per_token_supply=(e["arms"] + e["oscillator"]) / ETA + e["amplifiers"] + e["converter"], J_per_token_devices=sum(e.values()),
                                                   times_the_slots_of_D4_at_the_line=N / (8 * ROW[("D4", t, True)]["targets"]["Part III's line"]["slots"]))
    fx = {tr: f[t] / 4 for tr, f in (("trimmed", R.FIX16_TRIM), ("no trim", R.FIX16_NOTRIM))}
    a8["%s ps, fixed errors alone" % t] = {tr: dict(steps_per_cell=x, dB=20 * math.log10(math.sqrt(2 / 3) / x)) for tr, x in fx.items()}     # a fixed error multiplies its input as the weight does: error over signal = x / root(2/3)
    a8["%s ps, 1 %% of scatter of the lengths alone (check: lane design, answer 8, 26 / 25 dB)" % t] = {"no trim": dict(steps_per_cell={"0.85": 0.1652, "0.40": 0.1914}[t] / 4, dB=20 * math.log10(math.sqrt(2 / 3) / ({"0.85": 0.1652, "0.40": 0.1914}[t] / 4)))}
OUT["M3_A8"] = dict(value=a8, note="one slot per activation: noise of the arms (three periods) and of reader A averaged over N slots; at 42.5 dB noise alone uses up the whole line; the fixed errors of the budget stay below the line at any read time (a fixed error multiplies its input, so dB = 20 log10(root(2/3) / error per cell))")
for k, x in a8.items():
    say("A8 %-28s %s" % (k, "; ".join("%s %.1f dB" % (q, y["dB"]) for q, y in x.items()) if "alone" in k else "%.0f slots (%.2f us) per read; supply %.0f J, devices %.2f J; %.0f times the slots of D4 at the line" % (x["slots_per_read"], x["read_time_ns"] / 1e3, x["J_per_token_supply"], x["J_per_token_devices"], x["times_the_slots_of_D4_at_the_line"])))

# the way from physics' row of 16 with four taps to this lane's unit, energy from the supply
walk = []
for t in PS:
    g = lambda v, F, trim, integ=False: ROW[(v, t, trim)]["targets"][F]
    w = [("lane physics: row of 16, four taps added at base band, one wrong read in 10^9, trimmed", g("D16 base band", "one in 10^9 reads", True)), ("the same, each tap decoded by itself, logic adds", g("D4", "one in 10^9 reads", True)),
         ("the same, less than one wrong read per token", g("D4", "less than one wrong read per token", True)), ("the same without a trim", g("D4", "less than one wrong read per token", False))]
    for nm, d in w:
        walk.append(dict(friction_ps=t, step=nm, slots=d["slots"], J_per_token_supply=d["J_per_token_supply"], J_per_token_devices=d["J_per_token_devices"]))
    d = g("D4", "less than one wrong read per token", False)["clock_stays_on"]
    walk.append(dict(friction_ps=t, step="the same, clock stays on and the receiver integrates over the whole read", slots=d["read_time_ps"] / 14.49, J_per_token_supply=d["J_per_token_supply"], J_per_token_devices=None))
    d = g("D4", "Part III's line", False)
    walk.append(dict(friction_ps=t, step="no trim, a burst per slot, but Part III's line (520,808 wrong reads per token)", slots=d["slots"], J_per_token_supply=d["J_per_token_supply"], J_per_token_devices=d["J_per_token_devices"]))
    d = d["clock_stays_on"]
    walk.append(dict(friction_ps=t, step="no trim, Part III's line, clock stays on", slots=d["read_time_ps"] / 14.49, J_per_token_supply=d["J_per_token_supply"], J_per_token_devices=None))
OUT["M3_walk"] = walk
say("")
for w in walk:
    say("walk %s ps: %-92s %5.1f slots, %.2f J per token from the supply" % (w["friction_ps"], w["step"], w["slots"], w["J_per_token_supply"]))

# the cheapest tap for each target: k = 1 ... 7
best = {}
for t in PS:
    for trim in (True, False):
        for tg in ("line", "token"):
            for mode in ("a burst per slot", "clock stays on"):
                c_ = []
                for k in range(1, 8):
                    n = CEL * 8 / k
                    F = R.f_of(PL1(k)) if tg == "line" else R.f_of(1 / n)
                    r, a = R.spread(t, k)
                    fx = (R.FIX16_TRIM if trim else R.FIX16_NOTRIM)[t] * math.sqrt(k / 16)
                    q = 1 / F ** 2 - fx * fx
                    if q <= 0:
                        continue
                    if mode == "a burst per slot":
                        N = max(1, math.ceil((r * r + a * a) / q - 1e-9)); T = N * SLOT; e = R.energies(t, k, N)
                    else:
                        T = (r * r / (2 * SLOT * 70e9) + a * a) / q * SLOT + 5e-12; N = max(1, T / SLOT)
                        e = dict(arms=2 * k * R.P_ARM[t] * T, oscillator=3e-3 * T, amplifiers=2 * T * (0.1 if T < 4 * SLOT else 1e-3), converter=R.converter_J(k, N))
                    c_.append((R.supply(e) * n, k, T * 1e12))
                b = min(c_)
                best["%s ps, %s, %s, %s" % (t, "trimmed" if trim else "no trim", {"line": "Part III's line", "token": "less than one wrong read per token"}[tg], mode)] = dict(cells_per_tap=b[1], read_time_ps=b[2], J_per_token_supply=b[0], all={str(k): j for j, k, _ in c_})
OUT["M3_cheapest_tap"] = dict(value=best, note="energy of the reads and of the arms' clock from the supply, without memory, host and adders; cells per tap 1 to 7")
say("")
for k, x in best.items():
    say("cheapest tap: %-86s %d cells, %.0f ps, %.2f J per token ; all: %s" % (k, x["cells_per_tap"], x["read_time_ps"], x["J_per_token_supply"], ", ".join("%s: %.2f" % (q, j) for q, j in x["all"].items())))

# ------------------------------------------------------------------------------------------------------------------ the parts that do not depend on the version
rest = {k: STATE + KVB * T + KVB for k, T in CTX.items()}
MEM = {k: dict(held=x * 8 * E_BIT, swapped=(x + STREAM) * 8 * E_BIT, in_between=(x + STREAM / 16) * 8 * E_BIT) for k, x in rest.items()}
att = {k: W8["input_data"]["rows"][i]["attention_products_G"] * 1e9 for i, k in enumerate(CTX)}
host = {}
for k in CTX:
    host[k] = dict(scaling_of_block_sums=CEL / 32 * (FP["FP32_mul"] + FP["FP32_add"]), attention=att[k] * (FP["FP16_mul"] + FP["FP16_add"]), recurrence=151e6 * (FP["FP32_mul"] + FP["FP32_add"]), hadamard=29.05e6 * FP["FP32_add"], rounding_to_8_bits=2167808 * FP["FP32_mul"])
    host[k]["all"] = sum(host[k].values())
OUT["host_arithmetic_J_per_token"] = dict(value=host, note="operations of Part III, Section 4.1 (external) times published energies per operation at 7 nm; arithmetic alone: a real host moves the data as well, which usually costs several times more (inferred), so this is a lower bound")
OUT["memory_J_per_token"] = dict(value=MEM, note="4 pJ per bit; in between = 16 requests share one loading of the weights")
say("\nmemory at 32 k: held %.3f J, 16 requests per loading %.3f J, swapped %.3f J ; host arithmetic at 4 k, 32 k, 262 k: %s mJ" % (MEM["32k"]["held"], MEM["32k"]["in_between"], MEM["32k"]["swapped"], ", ".join("%.1f" % (host[k]["all"] * 1e3) for k in CTX)))

# ------------------------------------------------------------------------------------------------------------------ energy per token by part, the unit of this lane: taps of 4, no trim and trimmed
EN = []
for v in ("D4", "A2"):
    for trim in (True, False):
        for tg in ("less than one wrong read per token", "Part III's line"):
            for form in ("held", "in_between", "swapped"):
                e = dict(version=v, trimmed=trim, target=tg, weights=form, context="32k", friction={})
                for t in PS:
                    d = ROW[(v, t, trim)]["targets"][tg]
                    if not d["slots"]:
                        continue
                    p = d["J_per_token_by_part"]
                    gates = 0 if form == "held" else CEL * E_SET / (16 if form == "in_between" else 1)
                    q = {"arms' clock": p["arms"] / ETA, "oscillators of the mixers": p["oscillator"] / ETA, "amplifiers": p["amplifiers"], "converters": p["converter"], "adders": p["adders"], "new levels on the gates": gates, "memory traffic": MEM["32k"][form], "host (arithmetic alone)": host["32k"]["all"]}
                    e["friction"][t] = dict(slots=d["slots"], from_the_supply=q, sum_supply=sum(q.values()), at_1_THz={"arms' clock": p["arms"], "oscillators": p["oscillator"]}, sum_devices=p["arms"] + p["oscillator"] + sum(x for n, x in q.items() if n not in ("arms' clock", "oscillators of the mixers")))
                EN.append(e)
OUT["M3_energy_by_part"] = dict(rows=EN, note="J per token at 32 k of context; losses between source and gates, the switches, the clock's distribution and the data movement inside the host are NOT in it")
say("\nenergy per token by part, 32 k, from the supply (arms and oscillators at 0.2 %)")
for e in EN:
    if e["weights"] == "held" or (e["version"] == "D4" and e["target"].startswith("less") and not e["trimmed"]):
        for t in e["friction"]:
            f = e["friction"][t]
            say("%-3s %-8s %-10s %-36s %s ps %3d slots: %s | sum %.2f J ; at the devices %.3f J" % (e["version"], "trim" if e["trimmed"] else "no trim", e["weights"], e["target"], t, f["slots"], ", ".join("%s %.4g" % (n, x) for n, x in f["from_the_supply"].items()), f["sum_supply"], f["sum_devices"]))

# ------------------------------------------------------------------------------------------------------------------ cells, units, readers, lines, area, time, power in the three forms
FORM = []
for trim in (True, False):
    for t in PS:
        for mode in ("back to back", "one sign per ns"):
            for v in ("D4", "A2"):
                d = ROW[(v, t, trim)]["targets"]["less than one wrong read per token"]
                if not d["slots"]:
                    continue
                S = VER[v]["S"]
                T_burst = d["slots"] * SLOT
                T_read = T_burst if mode == "back to back" else max(T_SLOW, T_burst)
                p = d["J_per_token_by_part"]
                e_dev, e_sup = d["J_per_token_devices"], d["J_per_token_supply"]
                unit_rate = 256 / S / T_read / CEL                             # tokens per second of one unit
                p1 = 512 * R.P_ARM[t] * (DUTY["A2"][t] if v == "A2" else 1), 128 * 1.5e-3          # W at 1 THz in one unit while it reads: arms (clock on), oscillators
                for form, rate, B in (("held", BW / rest["32k"], 1), ("in between (16 requests)", BW / (rest["32k"] + STREAM / 16), 16), ("swapped", BW / (rest["32k"] + STREAM), 1)):
                    units = CEL / 256 if form == "held" else math.ceil(rate / unit_rate)
                    q = dict(form=form, version=v, trimmed=trim, friction_ps=t, input=mode, slots_per_read=d["slots"], burst_ps=T_burst * 1e12, read_every_ps=T_read * 1e12, symbol_rate_GBd=1e-9 / T_read, units=units, cells=units * 256, taps=units * 64, mixers=units * 128, amplifiers=units * 128,
                             array_time_per_token_s=STEPS * S * T_read, tokens_per_s_memory_bound=rate, tokens_per_s_per_stream=rate / B, supply_kW_at_that_rate=e_sup * rate / 1e3, device_W_at_that_rate=e_dev * rate, tokens_per_s_at_the_cards_power=P_GPU / (e_sup + MEM["32k"][{"held": "held", "swapped": "swapped"}.get(form, "in_between")] + host["32k"]["all"]),
                             units_at_work=rate / unit_rate, share_of_time_a_unit_works=min(1.0, rate / unit_rate / units), one_unit_reading_W_at_1_THz=dict(arms=p1[0], oscillators=p1[1]), one_unit_reading_W_of_supply=sum(p1) / ETA,
                             published_sources_of_2_mW_per_unit=sum(p1) / 2e-3, cells_mm2=units * 256 * CELL_UM2["space_on_all_sides"] / 1e6, chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2=e_dev * rate / 100 * 100, chip_mm2_with_the_sources_on_it=e_sup * rate / 100 * 100)
                    if form != "held":
                        q["weights_Gbit_s_per_unit"] = 256 * 1.6 / (S * T_read * B) / 1e9
                        q["a_weight_stays_ns"] = S * T_read * B * 1e9
                    else:
                        big = 2 * 17408 * 5120
                        q["FFN_gate_and_up_at_once"] = dict(cells=big, arms_kW_1_THz=big * 2 * R.P_ARM[t] / 1e3, oscillators_kW_1_THz=big / 4 * 3e-3 / 1e3, supply_MW=(big * 2 * R.P_ARM[t] + big / 4 * 3e-3) / ETA / 1e6)
                    FORM.append(q)
OUT["M3_three_forms"] = dict(rows=FORM, note="32 k of context, 3 TB/s; less than one wrong read per token; 'back to back': the next read begins when the last one ends; 'one sign per ns': one common burst of so many slots per ns, data choose only its sign on each line in the pause (own proposal, design)")
say("\nthree forms, taps of 4, less than one wrong read per token")
for q in FORM:
    if q["version"] == "D4" and not q["trimmed"]:
        say("%s ps %-16s %-26s %2d slots, %5.2f GBd: units %.4g (at work %.4g), taps %.3g, tokens/s %.0f by the memory (%.0f per stream), %.0f at the card's 253 W ; supply %.1f kW, devices %.0f W ; cells %.4g mm2, heat asks %.4g mm2 (with the sources %.4g) ; array time %.3g us %s" % (
            q["friction_ps"], q["input"], q["form"], q["slots_per_read"], q["symbol_rate_GBd"], q["units"], q["units_at_work"], q["taps"], q["tokens_per_s_memory_bound"], q["tokens_per_s_per_stream"], q["tokens_per_s_at_the_cards_power"], q["supply_kW_at_that_rate"], q["device_W_at_that_rate"], q["cells_mm2"],
            q["chip_mm2_that_the_device_heat_asks_at_100_W_per_cm2"], q["chip_mm2_with_the_sources_on_it"], q["array_time_per_token_s"] * 1e6, "" if q["form"] == "held" else "; weights %.0f Gbit/s per unit" % q["weights_Gbit_s_per_unit"]))
q = [x for x in FORM if x["form"] == "held" and x["version"] == "D4"]
say("held: FFN gate and up at once: " + "; ".join("%s ps arms %.1f kW, oscillators %.0f kW at 1 THz, %.0f MW from the supply" % (x["friction_ps"], x["FFN_gate_and_up_at_once"]["arms_kW_1_THz"], x["FFN_gate_and_up_at_once"]["oscillators_kW_1_THz"], x["FFN_gate_and_up_at_once"]["supply_MW"]) for x in q if x["input"] == "back to back" and x["trimmed"]))
say("one unit while it reads: " + "; ".join("%s ps arms %.1f mW, oscillators %.0f mW at 1 THz, %.0f W from the supply, %.0f published sources of 2 mW" % (x["friction_ps"], x["one_unit_reading_W_at_1_THz"]["arms"] * 1e3, x["one_unit_reading_W_at_1_THz"]["oscillators"] * 1e3, x["one_unit_reading_W_of_supply"], x["published_sources_of_2_mW_per_unit"]) for x in q if x["input"] == "back to back" and x["trimmed"]))

# what taps do to readers, lines, area
unit_um2 = 256 * CELL_UM2["space_on_all_sides"]
OUT["M3_what_taps_do"] = dict(per_unit_of_256_cells={"one tap per row of 16": dict(taps=16, mixers=32, bits_per_read=16 * 5, full_adders_per_block_of_32=72), "four taps, each decoded": dict(taps=64, mixers=128, bits_per_read=64 * 3, full_adders_per_block_of_32=184)}, held_version=dict(taps_one_per_row=CEL / 16, taps_four_per_row=CEL / 4, mixers=CEL / 2, amplifiers=CEL / 2),
                              area_of_its_own_um2=dict(row_of_16=16 * CELL_UM2["space_on_all_sides"], tap_of_4=4 * CELL_UM2["space_on_all_sides"]), unit_um2=unit_um2,
                              adders_saved_J_per_token=dict(rows_of_16=(248 - 72) * CEL / 32 * E_FA, taps_of_4=(248 - 184) * CEL / 32 * E_FA, all_adders=248 * CEL / 32 * E_FA), arms_clock_at_the_gates_one_slot_per_read_J_per_token={t: CLK[t] * 8 * CEL for t in PS},
                              arms_clock_at_the_gates_slot_of_6_ps_J_per_token={t: CLK[t] * 4.8 / 10.4 * 8 * CEL for t in PS})
z = OUT["M3_what_taps_do"]
say("\nadders of the direct tree %.3f mJ per token at 7 nm; saved by rows of 16 %.3f mJ, by taps of 4 %.3f mJ ; the arms' clock at the gates, one slot per read, lossless source: %.3f | %.3f mJ (slot of 6 ps: %.3f | %.3f)" % (
    z["adders_saved_J_per_token"]["all_adders"] * 1e3, z["adders_saved_J_per_token"]["rows_of_16"] * 1e3, z["adders_saved_J_per_token"]["taps_of_4"] * 1e3, *(x * 1e3 for x in z["arms_clock_at_the_gates_one_slot_per_read_J_per_token"].values()), *(x * 1e3 for x in z["arms_clock_at_the_gates_slot_of_6_ps_J_per_token"].values())))

# ------------------------------------------------------------------------------------------------------------------ M4
KT = R.KB * 290
lim = {}
for t in PS:
    e = {}
    for k in (1, 2, 4, 16):
        P = R.power_open(t, k)
        F = R.f_of(1 / (CEL * 8 / k))
        e["tap of %d" % k] = dict(signal_nW_per_count=P * 1e9, F=F, shortest_read_ps_receiver_at_290_K=F * F * KT / (4 * P) * 1e12, times_shorter_than_reader_A=need_t if False else None, reader_A_ps=(R.spread(t, k)[0] * F) ** 2 / (2 * 70e9) * 1e12)
        e["tap of %d" % k]["times_shorter_than_reader_A"] = e["tap of %d" % k]["reader_A_ps"] / e["tap of %d" % k]["shortest_read_ps_receiver_at_290_K"]
    lim[t] = dict(thermal=e, arms_noise={("row of %d" % K): dict(F_one_period=1 / (R.CELL[t] * math.sqrt(K)), F_three_periods=1 / (R.CELL3[t] * math.sqrt(K)), F_wanted=R.f_of(1 / (CEL * 8 / K)), wrong_reads_per_token_one_period=R.two_q(1 / (R.CELL[t] * math.sqrt(K))) * CEL * 8 / K) for K in (1, 4, 16)})
OUT["M4_laws"] = dict(value=lim, note="shortest read of a receiver whose only noise is that of a resistance at 290 K matched to the strip (one receiver per strip): F^2 = 4 P T / (k T0), P the power per count into a resistance equal to the strip's reactance. At 1 THz hf/k is 48 K, so the quantum of the wave does not change this much. The arms' own noise: kinetic program with noise.")
say("\nM4. laws")
for t in PS:
    for k, x in lim[t]["thermal"].items():
        say("   %s ps %-9s: %.1f nW per count ; a receiver at 290 K needs %.2f ps for F %.2f ; reader A %.1f ps (%.0f times as long)" % (t, k, x["signal_nW_per_count"], x["shortest_read_ps_receiver_at_290_K"], x["F"], x["reader_A_ps"], x["times_shorter_than_reader_A"]))
    for k, x in lim[t]["arms_noise"].items():
        say("   %s ps %-9s: arms' own noise F %.1f in one period, %.1f in three ; wanted %.2f ; wrong reads per token in one period %.2g" % (t, k, x["F_one_period"], x["F_three_periods"], x["F_wanted"], x["wrong_reads_per_token_one_period"]))

ideal = {t: dict(at_the_gates_J=CLK[t] * 8 * CEL, from_the_supply_J=CLK[t] * 8 * CEL / ETA) for t in PS}
OUT["M4_perfect_reader"] = dict(value=ideal, check="physics\\REPORT.md, 'First of all', point 3: 0.04 / 0.07 J per token: " + ("confirmed" if abs(ideal["0.85"]["from_the_supply_J"] - 0.0443) < 1e-3 and abs(ideal["0.40"]["from_the_supply_J"] - 0.0732) < 1e-3 else "NOT confirmed"),
                                leaves_out=dict(memory_traffic_held_32k_J=MEM["32k"]["held"], memory_traffic_swapped_32k_J=MEM["32k"]["swapped"], host_arithmetic_32k_J=host["32k"]["all"], adders_J=184 * CEL / 32 * E_FA, clock_that_stays_on_factor=14.49 / 10.4, switch_loss_3_to_6_dB_factor=[10 ** 0.3, 10 ** 0.6], line_loss_over_a_row_factor=[10 ** 0.003, 10 ** 0.024],
                                                source_in_silicon_at_1_THz_0_007_percent_J={t: CLK[t] * 8 * CEL / 7e-5 for t in PS}))
say("perfect reader, one slot per read: at the gates %.4f | %.4f mJ, from the supply %.4f | %.4f J ; %s" % (ideal["0.85"]["at_the_gates_J"] * 1e3, ideal["0.40"]["at_the_gates_J"] * 1e3, ideal["0.85"]["from_the_supply_J"], ideal["0.40"]["from_the_supply_J"], OUT["M4_perfect_reader"]["check"]))
say("   left out: " + json.dumps(OUT["M4_perfect_reader"]["leaves_out"]))


def m4(t, trim, tg, budget, memory, hostJ):
    """for each part: the value at which the token costs the budget, the other parts as published ('alone'), and with every other outer part of the reads costing nothing ('at best')"""
    d = ROW[("D4", t, trim)]["targets"][tg]
    p, N, n = d["J_per_token_by_part"], d["slots"], ROW[("D4", t, trim)]["reads_per_token"]
    thz, base = p["arms"] + p["oscillator"], memory + hostJ + p["adders"]
    o = {}
    left = lambda others: budget - base - others
    x = left(p["amplifiers"] + p["converter"])
    o["efficiency of the 1-THz source"] = dict(published=ETA, unit="share of the supply", alone=thz / x if x > 0 else None, at_best=thz / left(0) if left(0) > 0 else None, better="larger")
    x = left(p["arms"] / ETA + p["amplifiers"] + p["converter"])
    o["oscillator power per mixer"] = dict(published=1.5e-3, unit="W", alone=1.5e-3 * x / (p["oscillator"] / ETA) if x > 0 else None, at_best=1.5e-3 * left(p["arms"] / ETA) / (p["oscillator"] / ETA) if left(p["arms"] / ETA) > 0 else None, better="smaller")
    # read time: arms, oscillator and amplifiers scale with it ; the arms need at least one burst per read
    per = (p["arms"] + p["oscillator"]) / ETA + p["amplifiers"]
    x = left(p["converter"])
    o["time per read"] = dict(published=N * SLOT * 1e12, unit="ps", alone=N * SLOT * 1e12 * x / per if x > 0 else None, at_best=N * SLOT * 1e12 * left(0) / per if left(0) > 0 else None, better="smaller")
    x = left(per - p["amplifiers"] + p["converter"])
    o["power per amplifier"] = dict(published=1e-3 if N >= 4 else 0.1, unit="W", alone=(1e-3 if N >= 4 else 0.1) * x / p["amplifiers"] if x > 0 else None, at_best=(1e-3 if N >= 4 else 0.1) * left(0) / p["amplifiers"] if left(0) > 0 else None, better="smaller")
    x = left(per)
    o["converter energy per read"] = dict(published=p["converter"] / n, unit="J", alone=x / n if x > 0 else None, at_best=left(0) / n if left(0) > 0 else None, better="smaller")
    al = (budget - base) / (total_supply(p) - p["adders"])
    o["all outer parts of a read together"] = dict(published=1.0, unit="factor on every one of them", alone=al if al > 0 else None, at_best=None, better="smaller")
    for q in o.values():
        for w in ("alone", "at_best"):
            if q[w]:
                q["factor_" + w] = q[w] / q["published"] if q["better"] == "larger" else q["published"] / q[w]
    return dict(budget_J=budget, friction_ps=t, trimmed=trim, target=tg, slots=N, total_as_published_J=total_supply(p) + memory + hostJ, parts=o)


BUD = {"graphics card, 1.95 J (Part III)": E_GPU, "graphics card with 2.5 at the same power, plain": P_GPU / 163, "graphics card with 2.5 and the multi-token head": P_GPU / 312}
M4 = []
for nm, b in BUD.items():
    for t in PS:
        for trim in (True, False):
            for tg in ("less than one wrong read per token", "Part III's line"):
                M4.append(dict(against=nm, **m4(t, trim, tg, b, MEM["32k"]["held"], host["32k"]["all"])))
OUT["M4_against_the_card"] = dict(rows=M4, note="held weights, taps of 4, 32 k of context, memory traffic and host arithmetic taken as they are; 'alone': only this part changes; 'at best': every other outer part of the reads costs nothing")
say("")
for m in M4:
    if m["against"].startswith("graphics card, 1.95") and not m["trimmed"]:
        say("M4 %s, %s ps, %s, %s, %d slots, %.2f J as published" % (m["against"], m["friction_ps"], "trim" if m["trimmed"] else "no trim", m["target"], m["slots"], m["total_as_published_J"]))
        for k, x in m["parts"].items():
            say("     %-36s published %.4g %s ; alone %s ; at best %s" % (k, x["published"], x["unit"], "no value is enough" if not x["alone"] else "%.4g (factor %.3g)" % (x["alone"], x["factor_alone"]), "-" if not x["at_best"] else "%.4g (factor %.3g)" % (x["at_best"], x["factor_at_best"])))

# against chips that exist (M5): energy of the arithmetic with its weights, per token of the 27-billion model, KV traffic and host left out on both sides
CHIP = inp("chips_of_M5_scaled", {}, "J per token of 25.6 x 10^9 products", "filled by chips9.py; see result_arch2.json, M5")
if os.path.exists(os.path.join(HERE, "out", "chips9.json")):
    C9 = json.load(open(os.path.join(HERE, "out", "chips9.json"), encoding="utf-8"))
    M4c = []
    tk = "less than one wrong read per token"
    for nm in C9["for_M4"]:
        b = C9["for_M4"][nm]
        for t in PS:
            for trim in (True, False):
                x = dict(against=nm, **m4(t, trim, tk, b + MEM["32k"]["held"] + host["32k"]["all"], MEM["32k"]["held"], host["32k"]["all"]))
                x["budget_J"] = b
                p_ = ROW[("D4", t, trim)]["targets"][tk]["J_per_token_by_part"]
                x["adders_behind_taps_of_4_J"] = p_["adders"]
                x["at_1_THz_alone_J"] = p_["arms"] + p_["oscillator"]
                x["perfect_reader_needs_a_source_of"] = CLK[t] * 8 * CEL / (b - p_["adders"]) if b > p_["adders"] else None
                e_ = x["parts"]["efficiency of the 1-THz source"]
                x["verdict_on_the_source"] = ("the adders left behind the taps alone cost more than the budget" if b <= p_["adders"] else "with every other part free the source would have to give more than 100 % of its supply: forbidden (energy is conserved)" if e_["at_best"] and e_["at_best"] > 1
                                              else "not alone (amplifiers and converters already cost more than the budget); with them free %.0f %%" % (100 * e_["at_best"]) if not e_["alone"] else "%.1f %% alone" % (100 * e_["alone"]))
                M4c.append(x)
    OUT["M4_against_chips"] = dict(rows=M4c, note="arithmetic and weights alone on both sides: memory traffic of the KV cache and the host are left out of the budget (the chips' own numbers hold their caches on the chip)")
    for m in M4c:
        say("M4 against %s (%.3g J), %s ps, %s, %d slots: source: %s ; a perfect reader needs %s ; all outer parts together %s times less" % (m["against"], m["budget_J"], m["friction_ps"], "trim" if m["trimmed"] else "no trim", m["slots"], m["verdict_on_the_source"],
            "-" if not m["perfect_reader_needs_a_source_of"] else "a source of %.3g %%" % (100 * m["perfect_reader_needs_a_source_of"]), "-" if not m["parts"]["all outer parts of a read together"].get("factor_alone") else "%.0f" % m["parts"]["all outer parts of a read together"]["factor_alone"]))
# ------------------------------------------------------------------------------------------------------------------ M6
M6 = dict(weights_GB_per_token=STREAM / 1e9, rows=[])
for k, T in CTX.items():
    full = STREAM + rest[k]
    M6["rows"].append(dict(context=k, traffic_swapped_GB=full / 1e9, traffic_held_GB=rest[k] / 1e9, share_removed=STREAM / full, tok_s_swapped_3TBs=BW / full, tok_s_held_3TBs=BW / rest[k], KV_GB=KVB * T / 1e9))
one_prompt = dict(tokens_per_loading=16, tok_s=BW / (STREAM / 16 + rest["32k"] / 16), tok_s_held=BW / (rest["32k"] / 16), note="16 neighbouring tokens of one prompt read the weights, the cache and the state once for all of them (lane check, A4)")
one_prompt["share_of_held"] = one_prompt["tok_s"] / one_prompt["tok_s_held"]
M6["one_prompt"] = one_prompt
M6["sixteen_requests"] = dict(tok_s=BW / (STREAM / 16 + rest["32k"]), share_of_held=BW / (STREAM / 16 + rest["32k"]) / (BW / rest["32k"]))
kv = []
for t in PS:
    d = ROW[("D4", t, False)]["targets"]["less than one wrong read per token"]
    per = d["J_per_token_supply"] / (CEL * 8)
    for k in CTX:
        pr = att[k] * 8 * 6
        kv.append(dict(friction_ps=t, context=k, cached_value="8 bits in 6 trits", bit_products=pr, over_the_weights=pr / (CEL * 8), reads_J_per_token_supply=per * pr, memory_J_saved=KVB * CTX[k] * 8 * E_BIT, times_dearer=per * pr / (KVB * CTX[k] * 8 * E_BIT)))
M6["KV_cache_in_the_gates"] = kv
sw = []
for t in PS:
    for trim in (True, False):
        N = ROW[("D4", t, trim)]["targets"]["less than one wrong read per token"]["slots"]
        for nm, T in (("one slot per read (lane physics)", SLOT), ("%d slots per read" % N, N * SLOT), ("one sign per ns", T_SLOW)):
            sw.append(dict(friction_ps=t, trimmed=trim, case=nm, Gbit_s_per_unit=256 * 1.6 / (8 * T) / 1e9, a_weight_serves_ns=8 * T * 1e9, units_fed_by_3_TB_s_at_32k=BW * STREAM / (STREAM + rest["32k"]) * 8 / (256 * 1.6 / (8 * T))))
M6["swapped_stream"] = sw
OUT["M6"] = M6
say("\nM6. shares removed: " + "; ".join("%s %.0f %%" % (r["context"], 100 * r["share_removed"]) for r in M6["rows"]) + " ; 16 tokens of one prompt %.0f tokens/s = %.0f %% of held (%.0f) ; 16 requests %.0f = %.0f %%" % (one_prompt["tok_s"], 100 * one_prompt["share_of_held"], one_prompt["tok_s_held"], M6["sixteen_requests"]["tok_s"], 100 * M6["sixteen_requests"]["share_of_held"]))
for r in kv:
    say("   KV cache in the gates, %s ps, %-4s: %.2f times the weights' reads, %.2f J per token from the supply against %.3f J of traffic saved: %.0f times dearer" % (r["friction_ps"], r["context"], r["over_the_weights"], r["reads_J_per_token_supply"], r["memory_J_saved"], r["times_dearer"]))
for r in sw:
    if not r["trimmed"]:
        say("   swapped weights %s ps, %-32s: %.0f Gbit/s per unit, a weight serves %.2f ns, 3 TB/s feed %.0f units" % (r["friction_ps"], r["case"], r["Gbit_s_per_unit"], r["a_weight_serves_ns"], r["units_fed_by_3_TB_s_at_32k"]))

# ------------------------------------------------------------------------------------------------------------------ M7
g = W8["cells_per_block"]["GDN_block"]
A_TIER = g * CELL_UM2["space_on_all_sides"] / 1e8
ALLOW = {x["tier"]: x["W_per_cm2_per_tier_for_40_K"] for x in P67["P7"]["stack"] if x["tiers"] == 64}
INP["heat_allowed_per_tier"] = dict(value=ALLOW, unit="W per cm2 in every one of 64 tiers for a rise of 40 K, cooled from one side", source="physics\\p67_8.json, P7, stack (arithmetic on published interfaces)")
heat = []
A64 = A_TIER * 64
for v in ("D4", "A2"):
    for trim in (True, False):
        for t in PS:
            for tg in ("less than one wrong read per token", "Part III's line"):
                d = ROW[(v, t, trim)]["targets"][tg]
                if not d["slots"]:
                    continue
                p = d["J_per_token_by_part"]
                row = dict(version=v, trimmed=trim, friction_ps=t, target=tg, J_devices=d["J_per_token_devices"], J_supply=d["J_per_token_supply"], at_1219_tokens_per_s={}, tokens_per_s_that_the_heat_allows={})
                for nm, e in (("sources outside the stack", d["J_per_token_devices"]), ("sources in the tiers", d["J_per_token_supply"]), ("a perfect reader, the arms' clock alone, sources in the tiers", CLK[t] * 8 * CEL / ETA)):
                    row["at_1219_tokens_per_s"][nm] = dict(W=e * BW / rest["32k"], W_per_cm2_per_tier=e * BW / rest["32k"] / A64)
                    row["tokens_per_s_that_the_heat_allows"][nm] = {k: a * A64 / e for k, a in ALLOW.items()}
                heat.append(row)
hd_in, hd_out = 16 * 2, 64 * 2
conn = dict(clock_lines=16 * 2, strip_ends_of_the_taps=64 * 2, held_nodes=512, all=16 * 2 + 64 * 2 + 512)
conn.update(pitch_um=math.sqrt(unit_um2 / conn["all"]), pitch_um_without_held_nodes=math.sqrt(unit_um2 / (conn["all"] - 512)), published_um=[0.4, 0.2], source="physics\\sources.md no. 18 (wafer to wafer, 2023 and 2026)", first_sitting_and_physics_um=3.3)
big = 2 * 17408 * 5120
lines = dict(sums_16_bit_per_matrix_step_Mbit=34816 * 16 / 1e6, tap_results_per_matrix_step_Mbit=big / 4 * 3 * 8 / 1e6)
lines["times_more_if_the_tap_results_had_to_leave"] = lines["tap_results_per_matrix_step_Mbit"] / lines["sums_16_bit_per_matrix_step_Mbit"]
rate = BW / rest["32k"]
lines["edge_lines_at_1_Gbit_s_at_1219_tokens_per_s"] = dict(sums=34816 * 16 * STEPS * rate / 1e9, tap_results=big / 4 * 24 * STEPS * rate / 1e9)
lines["activations_in_at_once"] = dict(clock_lines_of_a_tier_edge=5120, note="one matrix step brings 5,120 values of 8 bits to all units of a tier; each unit needs its 16 signs per read")
OUT["M7"] = dict(tiers=64, tiers_for_the_output_head=4, cells_per_tier_M=g / 1e6, cm2_per_tier=A_TIER, taps_per_tier=g / 4, mixers_per_tier=g / 2, heat=heat, connections_per_unit=conn, lines=lines, zigzag_MB_per_token=M8["tiers"]["between_tiers"]["MB_per_token_16bit"],
                 what_it_does_not_save=["the 2.46 GB per token of cache and state at 32 k", "reads: %.3g per token" % (CEL * 2), "readers: %.3g taps" % (CEL / 4), "the supply power of the 1-THz sources"], note="W per cm2: over 64 tiers with 200 nm of space on all sides of an arm")
say("\nM7. a tier: %.1f M cells, %.2f cm2, %.3g taps ; connections per unit %d (pitch %.2f um; without held nodes %.2f um) ; tap results would be %.0f times the sums" % (g / 1e6, A_TIER, g / 4, conn["all"], conn["pitch_um"], conn["pitch_um_without_held_nodes"], lines["times_more_if_the_tap_results_had_to_leave"]))
for r in heat:
    if r["version"] == "D4" and not r["trimmed"]:
        say("   %s ps, %-36s: at 1,219 tokens/s %s ; the heat allows %s" % (r["friction_ps"], r["target"], "; ".join("%s %.0f W = %.2f W/cm2 per tier" % (k, x["W"], x["W_per_cm2_per_tier"]) for k, x in r["at_1219_tokens_per_s"].items()), "; ".join("%s %s tokens/s" % (k, " / ".join("%.0f" % y for y in x.values())) for k, x in r["tokens_per_s_that_the_heat_allows"].items())))

OUT["inputs"] = INP
json.dump(OUT, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
say("written", time.strftime("%Y-%m-%d %H:%M:%S"))
