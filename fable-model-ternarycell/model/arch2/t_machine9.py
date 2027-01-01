# -*- coding: utf-8 -*-
"""t_machine9.py (lane arch, second sitting): a second way to the numbers of machine9.json, from raw constants typed here with their sources, without importing reader9.py or machine9.py.
Each line: what, second way, machine9, passed (within the limit given).
usage: PY_VENV -B -X utf8 t_machine9.py out\\t_machine9.json"""
import json
import math
import os
import sys
import time
from scipy.special import erfc, erfcinv

HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "out", "machine9.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "error_model2.json"), encoding="utf-8"))
CH = json.load(open(os.path.join(HERE, "out", "chips9.json"), encoding="utf-8"))
N = 48 * (10240 * 5120 + 6144 * 5120 + 5120 * 6144) + 16 * (12288 * 5120 + 2 * 1024 * 5120 + 5120 * 6144) + 64 * 3 * 17408 * 5120 + 248320 * 5120          # Part III, Table T4
S = 14.49e-12
F = lambda p: math.sqrt(2) * float(erfcinv(p))
T = []


def t(what, a, b, tol=2e-3):
    T.append(dict(what=what, second_way=a, machine9=b, ratio=a / b if b else None, passed=bool(abs(a - b) <= tol * abs(b))))


row = {(r["version"], r["friction_ps"], r["trimmed"]): r for r in M["M3_versions"]["rows"]}
TK, LN = "less than one wrong read per token", "Part III's line"
t("products per token", N, M["inputs"]["products_per_token"]["value"], 0)
# signal of a tap of 4: field value 5.600 / 3.777 mV at 0.5 fF (physics, p3_field8.json) times the action of the strip at a share of 0.781, read off the kinetic rows (0.9125 at 0.4985 and 0.8335 at 1.0 ; 0.9189 and 0.8476)
act = {"0.85": 0.9125 + (0.8335 - 0.9125) * (0.7811 - 0.4985) / (1 - 0.4985), "0.40": 0.9189 + (0.8476 - 0.9189) * (0.7811 - 0.4985) / (1 - 0.4985)}
noise = math.sqrt(4 * 1.380649e-23 * 290 * 50 * 10 * 70e9) * 1e3 * 10 ** (9.25 / 20) * math.sqrt(1 + 2660 / (10 ** 0.925 * 2900)) / math.sqrt(2)
hot3 = {"0.85": 0.5 / 26.07, "0.40": 0.5 / 18.29}                                                    # physics, P2: F of a cell, three periods
arm = {"0.85": (16.728 + 24.866) * 1e-6, "0.40": (23.939 + 44.819) * 1e-6}                           # W per cell while the clock is on
fix = {("0.85", True): 0.067, ("0.40", True): 0.077, ("0.85", False): 0.177, ("0.40", False): 0.205}  # lane design, budget 'middle', row of 16
for p, v in (("0.85", 5.6002), ("0.40", 3.7768)):
    r = noise / (v * act[p])
    for tr in (True, False):
        for nm, pr in ((TK, 4 / (8 * N)), (LN, (2 / 3) / 12 * 4 / 21845)):
            need = 1 / F(pr) ** 2 - (fix[(p, tr)] / 2) ** 2
            n = (r * r + 4 * hot3[p] ** 2) / need
            d = row[("D4", p, tr)]["targets"][nm]
            t("slots of a tap of 4, %s ps, %s, %s (exact)" % (p, "trim" if tr else "no trim", nm), n, d["slots_exact"], 6e-3)
            t("the same, whole slots", math.ceil(n), d["slots"], 0)
            k = d["slots"]
            sup = 2 * N * 2 * 1.5e-3 * k * S / 0.002 + 8 * N * arm[p] * 10.4e-12 * k / 0.002 + 2 * N * 2 * (0.1 if k < 4 else 1e-3) * k * S + 2 * N * (117e-15 if k < 4 else 58e-15) * 2 ** (math.log2(6.11 * 8 / math.sqrt(12)) + 1) + 184 * N / 32 * 0.007e-12 / 8
            t("J per token from the supply", sup, d["J_per_token_supply"])
t("perfect reader, 0.85 ps, J from the supply", 8 * N * arm["0.85"] * 10.4e-12 / 0.002, M["M4_perfect_reader"]["value"]["0.85"]["from_the_supply_J"])
t("perfect reader, 0.40 ps, J from the supply", 8 * N * arm["0.40"] * 10.4e-12 / 0.002, M["M4_perfect_reader"]["value"]["0.40"]["from_the_supply_J"])
stream = 5946648928 - 248320 * 5120 * 28 / 128 + 5120 * 28 / 128
state = 2 * (48 * 48 * 128 * 128 * 4 + 48 * 10240 * 3 * 4)
kv = 16 * 2 * 4 * 256 * 2
rest = state + kv * 32769
t("tokens per second held, 32 k, 3 TB/s", 3e12 / rest, M["M6"]["rows"][1]["tok_s_held_3TBs"])
t("tokens per second swapped, 32 k", 3e12 / (rest + stream), M["M6"]["rows"][1]["tok_s_swapped_3TBs"])
t("16 tokens of one prompt, tokens per second (lane check: 5,904)", 3e12 / ((rest + stream) / 16), M["M6"]["one_prompt"]["tok_s"])
t("the same against lane check's number", 5904.155482392135, M["M6"]["one_prompt"]["tok_s"], 1e-6)
t("memory, held, 32 k, J", rest * 32e-12, M["memory_J_per_token"]["value"]["32k"]["held"])
t("host arithmetic at 32 k, J", N / 32 * 1.69e-12 + 6442450944 * 0.5e-12 + 151e6 * 1.69e-12 + 29.05e6 * 0.38e-12 + 2167808 * 1.31e-12, M["host_arithmetic_J_per_token"]["value"]["32k"]["all"])
d = row[("D4", "0.85", True)]["targets"][TK]["J_per_token_by_part"]
b = 1.95 - rest * 32e-12 - M["host_arithmetic_J_per_token"]["value"]["32k"]["all"]
m = next(x for x in M["M4_against_the_card"]["rows"] if x["against"].startswith("graphics card, 1.95") and x["friction_ps"] == "0.85" and x["trimmed"] and x["target"] == TK)["parts"]
t("M4: efficiency of the source, alone", (d["arms"] + d["oscillator"]) / (b - d["adders"] - d["amplifiers"] - d["converter"]), m["efficiency of the 1-THz source"]["alone"])
t("M4: oscillator power per mixer, alone, W", 1.5e-3 * (b - d["adders"] - d["amplifiers"] - d["converter"] - d["arms"] / 0.002) / (d["oscillator"] / 0.002), m["oscillator power per mixer"]["alone"])
P4 = (7.1695e-3 * 0.8810) ** 2 / (4 * 89.193)                                                        # V open x action at 0.7 of the free voltage, reactance of the tap
t("shortest read of a receiver at 290 K, tap of 4, 0.85 ps, ps", F(4 / (8 * N)) ** 2 * 1.380649e-23 * 290 / (4 * P4) * 1e12, M["M4_laws"]["value"]["0.85"]["thermal"]["tap of 4"]["shortest_read_ps_receiver_at_290_K"], 5e-3)
cell = 2 * (0.686 + 0.2) * (0.585 + 0.2)
t("tier, cm2", 382730240 * cell / 1e8, M["M7"]["cm2_per_tier"])
t("heat per tier with the sources, 0.85 ps, trimmed, W/cm2", row[("D4", "0.85", True)]["targets"][TK]["J_per_token_supply"] * 3e12 / rest / (64 * 382730240 * cell / 1e8), next(x for x in M["M7"]["heat"] if x["version"] == "D4" and x["trimmed"] and x["friction_ps"] == "0.85" and x["target"] == TK)["at_1219_tokens_per_s"]["sources in the tiers"]["W_per_cm2_per_tier"])
t("pitch of the connections of a unit, um", math.sqrt(256 * cell / 672), M["M7"]["connections_per_unit"]["pitch_um"])
t("one slot per activation, fixed errors alone, 0.85 ps trimmed, dB", 10 * math.log10((2 / 3) / (0.067 / 4) ** 2), M["M3_A8"]["value"]["0.85 ps, fixed errors alone"]["trimmed"]["dB"])
w = {q["name"]: q for q in CH["rows"]}
t("NorthPole scaled, J per token", 672 / 28356 * N / 3e9, next(x for k, x in w.items() if k.startswith("NorthPole, 16"))["J_per_token"][0])
t("Taalas scaled, J per token", 250 / 17000 * N / 8e9, next(x for k, x in w.items() if k.startswith("Taalas"))["J_per_token"][0])
# error model: rates by scipy's erfc (the fixed error of the second case is design\q_d_budget.json, middle, trimmed; a first run of this test had a number typed from memory there and failed)
q = E["versions"]["D4"]["cases"]
c = next(x for x in q if x["friction_ps"] == 0.4 and x["case"].startswith("own noise of hot") and "one period" in x["case"])
t("D4, hot arms, 0.40 ps, one period: rate", float(erfc(1 / (0.5 / 12.0945 * 2) / math.sqrt(2))), c["rate_of_wrong_reads_normal_estimate"], 2e-2)
c = next(x for x in E["whole_budget"]["rows"] if x["friction_ps"] == 0.85 and x["tolerances"] == "middle" and x["trim"] == "trimmed")["versions"]["D16"]["one period"]
t("D16, middle budget, trimmed, 0.85 ps: wrong reads per token", float(erfc(1 / math.sqrt(16 * (0.5 / 18.0139) ** 2 + 0.0673179959541788 ** 2) / math.sqrt(2))) * N / 2, c["wrong_reads_per_token"], 6e-2)
ok = sum(x["passed"] for x in T)
json.dump(dict(made_by="lane arch, second sitting, t_machine9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), passed=ok, of=len(T), rows=T), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
for x in T:
    print("%-6s %-84s %.6g  %.6g" % ("ok" if x["passed"] else "FAILED", x["what"], x["second_way"], x["machine9"]))
print("%d of %d" % (ok, len(T)))
