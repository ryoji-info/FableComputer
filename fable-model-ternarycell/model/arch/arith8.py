# -*- coding: utf-8 -*-
"""arith8.py: the unit's arithmetic with read errors (lane arch, PLAN8.md, Section 6, point 2).
A  the cloud record's cases of u1_unit.out again, with this lane's own program unit8.py
B  every version: how much noise a read may have, how many slots a read of published parts needs, what is left for the electronics
C  drawn dot products for every version: noise of hot arms with an ideal reader, and unequal arms without a trim
Label: design arithmetic (one program); noise of the arms: in-model, one program (cloud record, design program) or Part VII's hot arms; reader: Part VII's arithmetic on published parts.
usage: PY_VENV -B -X utf8 arith8.py out\\arith8.json [trials]"""
import json
import math
import os
import re
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from statistics import NormalDist
import unit8 as U

T0 = time.time()
TR = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
N = 5120
two_q = lambda F: math.erfc(F / math.sqrt(2))
f_need = lambda p: NormalDist().inv_cdf(1 - p / 2)
R = {"made_by": "lane arch, arith8.py with unit8.py", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "python": sys.version.split()[0], "numpy": np.__version__,
     "label": "design arithmetic (one program)", "trials": TR}


def run(code, K, mode, sigma, offsets, rng, t, x, y):
    q, d = U.quantise(x, U.CODES[code]["form"])
    ref = U.reference_block_sums(t, q)
    got, wr = U.unit_block_sums(t, q, code, K, mode=mode, sigma_cell=sigma, offsets=offsets, rng=rng)
    e = float(np.mean((((got - ref) * d).sum(-1)) ** 2))
    e_all = float(np.mean((((got * d).sum(-1)) - y) ** 2))
    return wr, e, U.dB(float(np.mean(y ** 2)), e), U.dB(float(np.mean(y ** 2)), e_all), int(t.size / K * len(U.CODES[code]["place"]))


# ------------------------------------------------------------------------------------------------ A
CL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "cloud", "part8-cloud-model", "model", "out", "u1_unit.out")
cloud = {}
for line in open(CL, encoding="utf-8"):
    m = re.match(r"\s+(0\.\d+) ps, (cold electrons|hot arms)[^,]*, K (\d+), (burst on or off|sign of the burst)(, parity used)?\s+wrong reads (\S+) ; unit's error (\S+) dB", line)
    if m:
        cloud[(m[1], m[2], int(m[3]), m[4], bool(m[5]))] = (float(m[6]), None if m[7] == "none" else float(m[7]))
rng = np.random.default_rng(20261227_3)
t, x = U.make_data(TR, N, rng, "t4")
y = (t * x).sum(1)
SIG = {("0.85", "cold electrons"): 0.0618 / 4, ("0.40", "cold electrons"): 0.0859 / 4, ("0.85", "hot arms"): 0.5 / 24, ("0.40", "hot arms"): 0.5 / 16}
A = []
print("A. the cloud record's cases again: wrong reads and error in dB, here (cloud)")
for (ps, kind, K, inp, par), (wc, dc) in cloud.items():
    code = "OO1" if inp == "burst on or off" else "SG1q"
    mode = "parity" if par else "plain"
    s = SIG[(ps, kind)]
    wr, e, db, dball, reads = run(code, K, mode, s, None, np.random.default_rng(11), t, x, y)
    F = (1.0 if par else 0.5) / (s * math.sqrt(K))
    p = two_q(F)
    exp_cloud, exp_here = p * 2000 * N / K * 8, p * reads
    # do both counts fit the same normal estimate?  (4 standard deviations of a count, at least 3 reads)
    nc, nh = wc * 2000 * N / K * 8, wr * reads
    ok = abs(nc - exp_cloud) <= max(3, 4 * math.sqrt(exp_cloud)) and abs(nh - exp_here) <= max(3, 4 * math.sqrt(exp_here))
    A.append(dict(friction_ps=float(ps), arms=kind, K=K, input=inp, parity=par, F=F, normal_estimate=p, wrong_here=wr, wrong_cloud=wc, dB_here=db, dB_cloud=dc, agree=bool(ok)))
    print("  %s ps %-14s K %2d %-18s %-7s F %5.1f normal %.1e | wrong %.2e (%.2e) | %s (%s) dB | %s" % (ps, kind, K, inp, "parity" if par else "", F, p, wr, wc, "none" if db is None else "%.1f" % db, "none" if dc is None else "%.1f" % dc, "agree" if ok else "DO NOT AGREE"), flush=True)
R["A_cloud_cases"] = A

# ------------------------------------------------------------------------------------------------ B
# reader of published parts, from Part VII's arithmetic: strip level per count and noise
import reader8 as RD
C_ARM, VC, SRX, SH, level = RD.C_ARM, RD.VC, RD.SRX, RD.SIGMA_HOT, RD.level
chk = []
for ps, n, load, want in (("0.85", 2, 0.2, 22.3), ("0.85", 2, 0.5, 14.7), ("0.85", 3, 0.5, 12.1), ("0.40", 2, 0.2, 15.1), ("0.40", 3, 0.2, 11.4)):
    got = VC[ps] / (n * C_ARM + load)
    chk.append(dict(case="%s ps, %d arms, %.1f fF, without the strip's action" % (ps, n, load), here=got, part_VII=want))
fr = []
for ps, n, load, want in (("0.85", 1, 0.2, 10.3), ("0.85", 2, 0.2, 7.0), ("0.85", 2, 0.5, 4.7), ("0.85", 3, 0.5, 3.9), ("0.40", 2, 0.5, 3.2), ("0.40", 7, 0.5, 1.5)):
    Fa = {"0.85": 34.4, "0.40": 22.1}[ps] / math.sqrt(n)
    Fr = VC[ps] / (n * C_ARM + load) / 2 / SRX
    fr.append(dict(case="%s ps, %d arms, %.1f fF" % (ps, n, load), here=1 / math.sqrt(1 / Fa ** 2 + 1 / Fr ** 2), part_VII=want))
R["reader_model_check"] = dict(levels_mV=chk, F_with_mixer_and_amplifier=fr, strip_noise_mV=SRX, capacitance_per_arm_fF=C_ARM)
print("B. reader model against Part VII's own table: levels " + "; ".join("%.1f (%.1f)" % (c["here"], c["part_VII"]) for c in chk) + " mV; F " + "; ".join("%.1f (%.1f)" % (c["here"], c["part_VII"]) for c in fr))
assert all(abs(c["here"] / c["part_VII"] - 1) < 0.02 for c in chk) and all(abs(c["here"] - c["part_VII"]) < 0.11 for c in fr)

VERS = [("D1", "OO1", 1, "plain"), ("D1 sign", "SG1", 1, "plain"), ("D2", "SG1", 2, "parity"), ("D4", "SG1", 4, "parity"), ("D8", "SG1", 8, "parity"), ("D16", "SG1", 16, "parity"), ("D16 on/off", "OO1", 16, "plain"), ("D32", "SG1", 32, "parity"),
        ("A2 K4", "SG2", 4, "parity"), ("A2 K8", "SG2", 8, "parity"), ("A2", "SG2", 16, "parity"), ("A2 on/off K4", "OO2", 4, "plain"), ("A8", "AN8", 16, "none")]
B = []
print("   version        levels  slots  bits/read  pass rate  F needed | noise allowed per read (steps) | adders left per product | slots per read with published parts, 0.5 fF: 0.85 / 0.40 ps; reader-slots per bit product")
for name, code, K, mode in VERS:
    C = U.CODES[code]
    S = len(C["place"])
    bits = K * 8 // S
    r = dict(version=name, code=code, K=K, decoding=mode, slots_per_activation=S, bit_products_per_read=bits, reads_per_token=25598361600 / K * S)
    un = 1 / C["unit"]
    if mode == "none":
        r["levels"] = None
        need_sigma = U.allowed_sigma_AN8() * math.sqrt(K)
        r["noise_allowed_per_read_steps"] = need_sigma
        r["converter_bits"] = 8
        # electronics: an unrounded read needs a converter; 8 bits taken here
        r["adders_left_per_product"] = 8 * S / K
    else:
        lv = (2 * K * un + 1) if mode == "plain" else (K * un + 1)
        lv = int(round(lv))
        pr = U.allowed_rate(code, K, mode)
        half = (0.5 if mode == "plain" else 1.0) / un
        r.update(levels=lv, pass_rate=pr, F_needed=f_need(pr), noise_allowed_per_read_steps=half / f_need(pr))
        need_sigma = half / f_need(pr)
        r["result_bits_per_read"] = math.ceil(math.log2(lv))
        r["adders_left_per_product"] = math.ceil(math.log2(lv)) * S / K          # a full adder removes one bit: bits that arrive, per product
        r["comparators_of_a_flash_reader_per_read"] = lv - 1
        r["comparators_per_bit_product"] = (lv - 1) / bits
    for ps in ("0.85", "0.40"):
        for load in (0.2, 0.5):
            L = level(K, load, ps)                                               # mV per step
            srx = SRX / L                                                        # steps
            sar = SH[ps] * math.sqrt(K)
            n = (srx ** 2 + sar ** 2) / need_sigma ** 2
            r["published_%s_%.1ffF" % (ps, load)] = dict(level_mV_per_count=L, reader_noise_steps=srx, arm_noise_steps=sar, slots_needed=n, slots_taken=max(1, math.ceil(n - 1e-9)), reader_slots_per_bit_product=max(1, math.ceil(n - 1e-9)) / bits)
    B.append(r)
    a, b = r["published_0.85_0.5fF"], r["published_0.40_0.5fF"]
    print("   %-13s %5s %5d %8d   %9s  %6s   | %.4f | %.2f | %.2f mV: %.1f -> %d ; %.2f mV: %.1f -> %d ; %.3f / %.3f" % (
        name, r["levels"] or "-", S, bits, "%.2g" % r["pass_rate"] if "pass_rate" in r else "-", "%.2f" % r["F_needed"] if "F_needed" in r else "-", need_sigma, r["adders_left_per_product"],
        a["level_mV_per_count"], a["slots_needed"], a["slots_taken"], b["level_mV_per_count"], b["slots_needed"], b["slots_taken"], a["reader_slots_per_bit_product"], b["reader_slots_per_bit_product"]), flush=True)
R["B_versions"] = B
R["B_direct_electronics"] = dict(adders_per_product=8, source="Part III, Section 4.2: a block of 32 products of 8 bits goes in as 256 bits and leaves as 13; 236 + 12 full adders, 7.75 per product; the select of a product bit takes two ANDs and an OR")

# ------------------------------------------------------------------------------------------------ C
_DN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "design_numbers8.json"), encoding="utf-8"))["slope"]
SL = {ps: (_DN[ps]["H"], _DN[ps]["L"]) for ps in _DN}                       # steps per % of length, H and L (lane design, predictions8.json)
CC = []
print("C. drawn dot products (%d of 5,120): wrong reads and error in dB (pass line %.1f dB)" % (TR, U.dB(float(np.mean(y ** 2)), run("SG1", 16, "parity", 0, None, rng, t, x, y)[1] or 1e-300) if False else 42.5))
ps_list = ("0.85", "0.40")
ze = np.random.default_rng(5).random(t.shape) < 0.5
PH = np.where(t == 1, True, np.where(t == -1, False, ze)); NH = np.where(t == -1, True, np.where(t == 1, False, ze))
for ps in ps_list:
    for eps in (0.0, 0.5, 1.0, 2.0):
        r2 = np.random.default_rng(77)
        o = None
        if eps:
            sH, sL = SL[ps]
            o = np.where(PH, sH, sL) * r2.normal(0, eps, t.shape) - np.where(NH, sH, sL) * r2.normal(0, eps, t.shape)
        for name, code, K, mode in (("D1", "OO1", 1, "plain"), ("D8", "SG1", 8, "parity"), ("D16", "SG1", 16, "parity"), ("D16 on/off", "OO1", 16, "plain"), ("D32", "SG1", 32, "parity"), ("A2 K4", "SG2", 4, "parity"), ("A2 K8", "SG2", 8, "parity"), ("A2", "SG2", 16, "parity"), ("A8", "AN8", 16, "none")):
            wr, e, db, dball, reads = run(code, K, mode, SH[ps], o, r2, t, x, y)
            CC.append(dict(friction_ps=float(ps), eps_rms_percent=eps, version=name, noise="hot arms, ideal reader", wrong=wr if mode != "none" else None, reads=reads, error_dB=db, with_8_bit_blocks_dB=dball, passes=bool(db is None or db >= 42.5)))
        print("  %s ps, length error %.1f %%: " % (ps, eps) + "; ".join("%s %s %s" % (c["version"], "-" if c["wrong"] is None else ("0" if c["wrong"] == 0 else "%.0e" % c["wrong"]), "exact" if c["error_dB"] is None else "%.1f dB" % c["error_dB"]) for c in CC[-9:]), flush=True)
R["C_drawn"] = CC
R["seconds"] = time.time() - T0
json.dump(R, open(sys.argv[1], "w", encoding="utf-8"), indent=1)
print("seconds %.0f" % R["seconds"])
