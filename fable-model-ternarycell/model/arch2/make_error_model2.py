# -*- coding: utf-8 -*-
"""make_error_model2.py (lane arch, second sitting, M2): the error model again, in the layout of arch\\error_model.json.
It loads the first sitting's file, keeps its layout, puts the round's numbers in and marks every entry: "status": "changed", "new" or "as in the first sitting"; changed entries carry the old value under "first_sitting".
What is new in kind: no table entry rests on a drawn sample any more.  Rates are normal estimates from a spread and are called so; counts are the two codes' counts with their number of reads and the bound 3 / N.
Rate of wrong reads of a row with fixed errors: averaged over rows with arms of their own (fixed errors normal and independent from cell to cell), so p = 2 Q(room / root(K (noise^2 + fixed^2))).
usage: PY_VENV -B -X utf8 make_error_model2.py error_model2.json > out\\error_model2.out"""
import copy
import json
import math
import os
import sys
import time
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np
from statistics import NormalDist
import unit9 as U
import reader9 as R

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, "..")
L = lambda *p: json.load(open(os.path.join(MOD, *p), encoding="utf-8"))
OLD = L("arch", "error_model.json")
NEW = copy.deepcopy(OLD)
FIRST, SECOND = L("first", "result8_first.json"), L("second", "result8_second.json")
DES = L("design", "q_d_exact.json")
BUD = L("design", "q_d_budget.json")
_g3 = os.path.join(MOD, "design", "card", "g_g3.json")
G3R = json.load(open(_g3, encoding="utf-8")) if os.path.exists(_g3) else None
PHR = L("physics", "p2_rows_summary.json")
CEL = 25598361600
PS = ("0.85", "0.40")
TAG = {"0.85": "85", "0.40": "40"}
two_q = R.two_q
f_of = R.f_of
nd = NormalDist()
CODE = {"first": FIRST, "second": SECOND}

# ------------------------------------------------------------------------------ the two codes' reads
SETS = {c: {s["name"]: s for s in d["sets"]} for c, d in CODE.items()}
UC = {c: {s["name"]: s for s in d["U"]["counted"]} for c, d in CODE.items()}


def codes(name, K, decoding, scale=1):
    """counts and spreads of both codes for one set and K at a noise scale: list of two dicts (first, second)"""
    out = []
    for c in ("first", "second"):
        s = SETS[c].get(name) or UC[c].get(name)
        k = [x for x in s["per_K"] if x["K"] == K][0]
        t = [x for x in k["tests"] if x["noise_scale"] == scale][0]
        n = t["reads"]
        w = t["wrong_plain" if decoding == "plain" else "wrong_parity"]
        out.append(dict(code=c, set=name, reads=n, wrong=w, bound_on_the_rate_95_percent=(3 / n if w == 0 else None), rms_v_minus_c=t["rms_v_minus_c"], largest=t["largest_abs_v_minus_c"], F=(0.5 if decoding == "plain" else 1.0) / t["rms_v_minus_c"]))
    return out


# slopes of unequal arms (steps per 1 % of length of arm P, a zero cell high or low, mean of -1 % and +1 %)
SL = {}
for c, d in CODE.items():
    SL[c] = {}
    for ps in PS:
        e = {}
        for z, st in (("0 zero-high", "H"), ("0 zero-low", "L")):
            v = {x["eps_P"]: x["v"] for x in d["U"]["cells"] if abs(x["friction_ps"] - float(ps)) < 1e-9 and x["trit"] == z and x["eps_N"] == 0 and x["g"] in (1, 1.0) and abs(abs(x["eps_P"]) - 0.01) < 1e-9}
            e[st] = (v[0.01] - v[-0.01]) / 2
        SL[c][ps] = e
OFF1 = {c: {ps: [x for x in UC[c]["U-" + TAG[ps]]["per_K"] if x["K"] == 1][0]["noise_free"] for ps in PS} for c in CODE}
off_rms = {c: {ps: (OFF1[c][ps].get("rms_v_minus_c") if isinstance(OFF1[c][ps], dict) else None) for ps in PS} for c in CODE}
TRIM16 = {"0.85": 0.0169, "0.40": 0.0228}                                  # lane design, 3 (d): row of 16, 1 % scatter, longer arm trimmed, a shift for each level set (one program)
NOTRIM16 = {"0.85": 0.1652, "0.40": 0.1914}

HOT1, HOT3 = R.CELL, R.CELL3
ARM2 = {ps: (PHR["friction"][ps]["two_bits_arms"]["small"] * math.sqrt(2), PHR["friction"][ps]["two_bits_arms"]["full"] * math.sqrt(2)) for ps in PS}      # a cell with the small and with the full clock, one period
G3 = {ps: HOT1[ps] / HOT3[ps] for ps in PS}
A8HOT = HOT1                                                               # one slot per activation: the noise of the full clock is taken for every size (small sizes are quieter by up to a quarter, so this is a little too large)


def rate(code, K, mode, noise, fixed=0.0, small=None, large=0.5):
    """normal estimate of the share of wrong reads.  noise: steps per cell (full clock); fixed: steps per cell; small: noise of a cell at a third of a step (two bits per slot)"""
    room = (1.0 if mode == "parity" else 0.5) * U.CODES[code]["unit"]
    if code in ("OO1",):                                                   # bursts on or off: half of the bursts, fixed errors only where a burst is
        return sum(math.comb(K, b) / 2 ** K * two_q(room / math.sqrt(max(1e-30, b * noise ** 2 + (K - b) * (0.0) + b * fixed ** 2))) for b in range(1, K + 1))
    if code == "SG2":
        sm = noise if small is None else small
        return sum(math.comb(K, b) * large ** b * (1 - large) ** (K - b) * two_q(room / math.sqrt(b * (noise ** 2 + fixed ** 2) + (K - b) * (sm ** 2 + (fixed / 3) ** 2))) for b in range(K + 1))
    if code == "OO2":
        sm = noise if small is None else small
        p = 0.0
        for n1 in range(K + 1):                                            # sizes 0, 1/3, 2/3, 1, each a quarter
            for n2 in range(K + 1 - n1):
                for n3 in range(K + 1 - n1 - n2):
                    n0 = K - n1 - n2 - n3
                    w = math.factorial(K) / (math.factorial(n0) * math.factorial(n1) * math.factorial(n2) * math.factorial(n3)) / 4 ** K
                    var = n1 * (sm ** 2 + (fixed / 3) ** 2) + n2 * (((sm + noise) / 2) ** 2 + (2 * fixed / 3) ** 2) + n3 * (noise ** 2 + fixed ** 2)
                    if var > 0:
                        p += w * two_q(room / math.sqrt(var))
        return p
    return two_q(room / math.sqrt(K * (noise ** 2 + fixed ** 2)))


XRMS = None                                                                # rms size of an activation in blocks of 32 (Student-t, 4 degrees of freedom), as a share of the largest


def a8_dB(noise, fixed=0.0):
    """error of a dot product in dB, one slot per activation: noise per cell (steps) and fixed error per cell (multiplies its input); signal: random trits, a third of them zero"""
    return 10 * math.log10((2 / 3) * XRMS ** 2 / (noise ** 2 + fixed ** 2 * XRMS ** 2))


rng = np.random.default_rng(20261227_9)
t_, x_ = U.make_data(1200, 5120, rng, "t4")
qo, do = U.quantise(x_, "odd")
XRMS = math.sqrt(float(np.mean((qo / 255.0 * do[..., None].repeat(32, -1).reshape(qo.shape)) ** 2)) / float(np.mean(do ** 2)))
LARGE = [float(x) for x in np.mean(np.abs(U.digits(qo, "SG2")) == 3, axis=(0, 1))]      # share of full-size digits in the places 1, 4, 16, 64 for such activations


def rate_dB(name, noise, fixed=0.0, small=None):
    """(share of wrong reads, dB of a dot product) with the share of large digits of every place for two bits per slot"""
    v = VERS[name]; code, K, mode = v["code"], v["K"], v["mode"]
    pr = U.allowed_rate(code, K, mode)
    if code != "SG2":
        p = rate(code, K, mode, noise, fixed, small)
        return p, 42.5 - 10 * math.log10(max(p, 1e-300) / pr)
    P2 = [float(q) ** 2 for q in U.CODES[code]["place"]]
    pk = [rate(code, K, mode, noise, fixed, small, large=q) for q in LARGE]
    return sum(pk) / len(pk), 42.5 - 10 * math.log10(max(sum(a * b for a, b in zip(P2, pk)) / sum(P2), 1e-300) / pr)


from scipy.special import ndtr
_T = 240
_r = np.random.default_rng(20261227_11)
_t = _r.integers(-1, 2, (_T, 5120)).astype(np.int8); _x = _r.standard_t(4, _t.shape)
_q, _d = U.quantise(_x, "odd")
_Z = _r.normal(0, 1, _t.shape).astype(np.float32)
_SG = float(np.mean((_t != 0).mean() * (_x ** 2).sum(-1)))                  # expected signal power for these activations: the chance of the 240 sums is taken out
_DG = {c: U.digits(_q, c).astype(np.float32) for c in ("SG1", "SG2")}


def expected_dB(name, noise, fixed=0.0, small=None):
    """dB of a dot product from the mean and the variance of the error of EVERY read, given its fixed error (no rare event has to be drawn): E[error^2] = sum of variances + (sum of means)^2.
    Contains that the signs of neighbouring places go together for small activations.  240 dot products of 5,120; the same numbers for every case."""
    v = VERS[name]; C = U.CODES[v["code"]]; K = v["K"]; dg = _DG[v["code"]]; S = dg.shape[-1]; un = C["unit"]
    room, dl = (1.0, 2.0) if v["mode"] == "parity" else (0.5, 1.0)
    off = ((_Z * fixed / un)[..., None] * dg * (1.0 if v["code"] == "SG1" else un)).reshape(_T, 5120 // K, K, S).sum(2) if fixed else np.zeros((_T, 5120 // K, S), np.float32)
    if v["code"] == "SG2":
        big = (np.abs(dg) == 3).reshape(_T, 5120 // K, K, S).sum(2)
        sd = np.sqrt(big * noise ** 2 + (K - big) * small ** 2) / un
    else:
        sd = noise * math.sqrt(K) / un
    p1, m1 = ndtr((off - room) / sd), ndtr((-off - room) / sd)
    p2, m2 = ndtr((off - 3 * room) / sd), ndtr((-off - 3 * room) / sd)
    mean = dl * (p1 + p2 - m1 - m2)
    var = dl * dl * (p1 + m1 + 3 * (p2 + m2)) - mean ** 2
    pl = np.array(C["place"], dtype=np.float64)
    M = (mean * pl).sum(-1).reshape(_T, 160, 32 // K).sum(-1) * _d
    V = (var * pl * pl).sum(-1).reshape(_T, 160, 32 // K).sum(-1) * _d * _d
    E2 = float(np.mean(M.sum(-1) ** 2 + V.sum(-1)))
    return 10 * math.log10(_SG / E2) if E2 > 0 else 999.0


# the yardstick: noise that stands on Part III's line, two ways
S8 = U.allowed_sigma_AN8()
Y = OLD["yardstick"]["dB_of_the_8_bit_blocks"]

VERS = {
    "D1": dict(code="OO1", K=1, mode="plain", sets=("R-OO", None)), "D16": dict(code="SG1", K=16, mode="parity", sets=("R-SG", "S-SG")), "D16-OO": dict(code="OO1", K=16, mode="plain", sets=("R-OO", None)), "D16-SG-plain": dict(code="SG1", K=16, mode="plain", sets=("R-SG", "S-SG")),
    "D8": dict(code="SG1", K=8, mode="parity", sets=("R-SG", "S-SG")), "D32": dict(code="SG1", K=32, mode="parity", sets=("R-SG", "S-SG")), "A2": dict(code="SG2", K=16, mode="parity", sets=("B2-SG", None)), "A2-K8": dict(code="SG2", K=8, mode="parity", sets=("B2-SG", None)),
    "A2-OO-K4": dict(code="OO2", K=4, mode="plain", sets=("B2-OO", None)), "A8": dict(code="AN8", K=16, mode="none", sets=("A8", None)),
    "D1-SG": dict(code="SG1", K=1, mode="parity", sets=("R-SG", "S-SG"), what="digital, single cells with the sign of the burst; the parity is known (n = 1 or 0), so a read hands over one bit and the electronics need 248 full adders per 32 products (lane check, finding A5)"),
    "D2": dict(code="SG1", K=2, mode="parity", sets=("R-SG", "S-SG"), what="digital, two cells per read, sign of the burst, parity"),
    "D4": dict(code="SG1", K=4, mode="parity", sets=("R-SG", "S-SG"), what="digital, four cells per read, sign of the burst, parity: a row of 16 on a real strip is read as four such taps and logic adds the four counts (the unit of the second sitting)"),
    "A2-K4": dict(code="SG2", K=4, mode="parity", sets=("B2-SG", None), what="analogue 2 bit in taps of four cells: signed sizes -3, -1, +1, +3 thirds of a step, parity"),
}
LAB2 = "in-model, two codes, each recounted blind; an ideal reader, equal arms at 353 K"
LABK = "in-model, one program (lane physics' kinetic program with noise); an ideal reader, equal arms, hot electrons"
LABR = "design arithmetic (one program) on a field calculation, a kinetic program and published devices"
NEW.update(what=OLD["what"], made_by="lane arch, second sitting, make_error_model2.py with unit9.py and reader9.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), python=sys.version.split()[0], numpy=np.__version__,
           state="second form, 27 December 2026: cold arms from the two codes' test reads (first; second), hot arms from lane physics' kinetic program with noise (F 18 / 12 for a cell in place of 24 / 16), unequal arms from the two codes' set U, the trim from lane design (one program), the reader of published parts from lane physics with taps of 4 cells. Every entry is marked with 'status'.",
           label="design arithmetic (one program); the read noise in it is in-model, two codes (cold arms) or in-model, one program (hot arms), as each entry says")
NEW["to_replace_later"] = dict(status="changed", first_sitting="see arch\\error_model.json", now="lane design's and lane err's sittings on the graphics card may still change the noise of whole budgets; the two codes' numbers are final for this round")
NEW["how_to_inject"]["status"] = "as in the first sitting"
NEW["yardstick"]["status"] = "as in the first sitting"
NEW["form_of_a_dot_product"]["status"] = "as in the first sitting"

for name, v in VERS.items():
    C = U.CODES[v["code"]]
    K, mode, slots = v["K"], v["mode"], len(C["place"])
    isnew = name not in OLD["versions"]
    e = {} if isnew else copy.deepcopy(OLD["versions"][name])
    if isnew:
        e = dict(what=v["what"], code=v["code"], K=K, slots_per_activation=slots, decoding=mode, reads_per_block_of_32=32 // K * slots, reads_per_group_of_128=128 // K * slots, multiply_accumulate_bits_per_read=K * 8 // slots)
        f = (0.5 if C["form"] == "odd" else 1.0) * (2.0 if mode == "parity" else 1.0)
        pl = [abs(p) * f for p in C["place"]]
        sg = OLD["form_of_a_dot_product"]["typical_size_of_the_sum_in_d"]
        e["one_wrong_read"] = dict(changes_the_sum_by="plus or minus one place weight: " + ("2^m, m = 0 ... 7" if slots == 8 else "4^k, k = 0 ... 3") + " (one slot each)", places_in_d=pl, how_often="each place once per row and activation: a share 1/%d of the reads each" % slots, mean_square_in_d2=sum(p * p for p in pl) / slots,
                                   largest_place_over_typical_group_sum=max(pl) / sg["group of 128"], largest_place_over_typical_dot_product=max(pl) / sg["dot product of 5,120"])
        e["pass_rate"] = U.allowed_rate(v["code"], K, mode); e["F_needed_for_pass_rate"] = f_of(e["pass_rate"]); e["expected_wrong_reads_per_token_at_pass_rate"] = e["pass_rate"] * CEL / K * slots
    e["status"] = "new" if isnew else "cases changed, the rest as in the first sitting"
    e["reads_per_token"] = CEL / K * slots
    if mode != "none":
        e["rate_for_less_than_one_wrong_read_per_token"] = K / (CEL * slots); e["F_needed_for_that"] = f_of(K / (CEL * slots))
    old_cases = [] if isnew else OLD["versions"][name]["cases"]
    cases = []
    for ps in PS:
        oc = lambda key: next((c for c in old_cases if abs(c["friction_ps"] - float(ps)) < 1e-9 and c["case"].startswith(key)), None)
        keep = lambda c: None if c is None else {k: c[k] for k in ("sigma_cell_steps", "F", "rate_of_wrong_reads_normal_estimate", "passes", "error_dB_at_yardstick_42_5", "slots_per_read_needed_for_the_pass_line") if k in c}
        st = lambda c: "new" if c is None else "changed"
        for si, sname in enumerate(v["sets"]):
            if sname is None:
                continue
            nm = "%s-%s" % (sname, TAG[ps])
            row = dict(friction_ps=float(ps), case=("arms' own thermal noise at 353 K, equal arms, ideal reader" + ("; swapped weights" if si else "")), label=LAB2, source="first\\result8_first.json; second\\result8_second.json, set %s, K = %d, test reads" % (nm, K), status=st(oc("arms' own thermal")) if not si else "new")
            if mode == "none":
                q = []
                for c in ("first", "second"):
                    k = [x for x in SETS[c][nm]["per_K"] if x["K"] == 16][0]
                    s = k["rms_e_with_noise"] / 4
                    q.append(dict(code=c, reads=k["reads"], rms_error_of_a_row_of_16_steps=k["rms_e_with_noise"], sigma_cell_steps=s, ratio_dB_uniform_inputs=k["ratio_dB_with_noise"], error_dB_model_like_activations=a8_dB(s)))
                row.update(first_and_second=q, sigma_cell_steps=[x["sigma_cell_steps"] for x in q], error_dB_at_yardstick_42_5=[42.5 - 20 * math.log10(x["sigma_cell_steps"] / S8) for x in q], passes=False, a_count=False)
            else:
                q = codes(nm, K, mode)
                un = 3.0 if v["code"] in ("SG2", "OO2") else 1.0
                for x in q:
                    x["sigma_cell_steps"] = x["rms_v_minus_c"] / un / math.sqrt(K); x["rate_normal_estimate"] = two_q(x["F"])
                row.update(first_and_second=q, F=[x["F"] for x in q], sigma_cell_steps=[x["sigma_cell_steps"] for x in q], rate_of_wrong_reads_normal_estimate=[x["rate_normal_estimate"] for x in q], count="%d ; %d wrong of %s ; %s reads" % (q[0]["wrong"], q[1]["wrong"], format(q[0]["reads"], ","), format(q[1]["reads"], ",")),
                           bound_from_the_count=[x["bound_on_the_rate_95_percent"] for x in q], passes=[bool(x["rate_normal_estimate"] <= e["pass_rate"]) for x in q], error_dB_at_yardstick_42_5=[42.5 - 10 * math.log10(max(x["rate_normal_estimate"], 1e-300) / e["pass_rate"]) for x in q])
                q2 = codes(nm, K, mode, 2) if any(z["noise_scale"] == 2 for z in [y for y in SETS["first"][nm]["per_K"] if y["K"] == K][0]["tests"]) else None
                if q2:
                    row["at_twice_the_noise"] = "%d ; %d wrong of %s ; %s reads" % (q2[0]["wrong"], q2[1]["wrong"], format(q2[0]["reads"], ","), format(q2[1]["reads"], ","))
            if not si:
                row["first_sitting"] = keep(oc("arms' own thermal"))
            cases.append(row)
        for per, sig, txt in ((1, HOT1[ps], "a read of one period"), (3, HOT3[ps], "a read of three periods")):
            row = dict(friction_ps=float(ps), case="own noise of hot arms, equal arms, ideal reader, " + txt, label=LABK, source="physics\\p2_noise_summary.json, cell_spread_%d_period%s" % (per, "" if per == 1 else "s") + ("; two bits: p2_rows_summary.json, two_bits_arms" + (", divided by the gain of three periods at the full clock (inferred)" if per == 3 else "") if v["code"] in ("SG2", "OO2") else ""),
                       status=(st(oc("own noise of hot")) if per == 1 else "new"), sigma_cell_steps=sig)
            if mode == "none":
                row.update(error_dB_at_yardstick_42_5=42.5 - 20 * math.log10(sig / S8), repeated_reads_needed_for_the_pass_line=(sig / S8) ** 2, passes=False)
            else:
                g = 1 if per == 1 else G3[ps]
                dbv = None
                if v["code"] in ("SG2", "OO2"):
                    p = rate(v["code"], K, mode, ARM2[ps][1] / g, small=ARM2[ps][0] / g)
                    if v["code"] == "SG2":
                        p, dbv = rate_dB(name, ARM2[ps][1] / g, 0.0, ARM2[ps][0] / g)
                    row["sigma_cell_steps"] = {"small clock": ARM2[ps][0] / g, "full clock": ARM2[ps][1] / g}
                else:
                    p = rate(v["code"], K, mode, sig)
                row.update(F=f_of(p) if p > 1e-300 else (1.0 if mode == "parity" else 0.5) / (sig * math.sqrt(K)), rate_of_wrong_reads_normal_estimate=p, wrong_reads_per_token_normal_estimate=p * e["reads_per_token"], passes=bool(p <= e["pass_rate"]), less_than_one_wrong_read_per_token=bool(p * e["reads_per_token"] < 1),
                           error_dB_at_yardstick_42_5=42.5 - 10 * math.log10(max(p, 1e-300) / e["pass_rate"]) if dbv is None else dbv)
                row["passes"] = bool(row["error_dB_at_yardstick_42_5"] >= 42.5)
            if per == 1:
                row["first_sitting"] = keep(oc("own noise of hot"))
            cases.append(row)
        # reader of published parts (lane physics' reader A) ; a tap holds at most 4 cells on a real strip
        k = min(K, 4); m = K // k
        r, a = R.spread(ps, k)
        row = dict(friction_ps=float(ps), case="reader of published parts (lane physics' reader A), 0.5 fF, taps of %d cells%s, hot arms, three periods, one slot per read, no fixed error" % (k, "" if m == 1 else ", %d taps added before the decision" % m), label=LABR, source="reader9.py; physics\\p3_reader8.json", status="changed" if not isnew else "new", reader_noise_steps=r * math.sqrt(m), arm_noise_steps=a * math.sqrt(m))
        sk = math.hypot(r, a) * math.sqrt(m)
        if mode == "none":
            sc = sk / math.sqrt(K)
            row.update(sigma_cell_steps=sc, error_dB_at_yardstick_42_5=42.5 - 20 * math.log10(sc / S8), slots_per_read_needed_for_the_pass_line=(sc / S8) ** 2, repeated_reads_needed_for_the_pass_line=(sc / S8) ** 2, passes=False)
        else:
            room = (1.0 if mode == "parity" else 0.5) * C["unit"]
            F = room / sk
            row.update(F=F, rate_of_wrong_reads_normal_estimate=two_q(F), passes=bool(two_q(F) <= e["pass_rate"]), slots_per_read_needed_for_the_pass_line=max(1, math.ceil((sk * e["F_needed_for_pass_rate"] / room) ** 2)), slots_for_less_than_one_wrong_read_per_token=max(1, math.ceil((sk * e["F_needed_for_that"] / room) ** 2)))
        row["first_sitting"] = keep(oc("reader of published parts (Part VII's mixer and assumed amplifier), 0.5 fF"))
        cases.append(row)
    # the first file's layout: one row per case with single numbers.  The pairs of the two codes stand in "two_codes"; "cases" has one row for each code.
    e["two_codes"] = [c for c in cases if "first_and_second" in c]
    flat = []
    for c in cases:
        if "first_and_second" not in c:
            if isinstance(c.get("sigma_cell_steps"), dict):
                z = c["sigma_cell_steps"]
                c["sigma_cell_by_size"] = z; c["sigma_cell_steps"] = math.sqrt((z["small clock"] ** 2 + z["full clock"] ** 2) / 2)
            if "F" in c and "F_needed_for_pass_rate" in e:
                c["margin_F"] = c["F"] - e["F_needed_for_pass_rate"]
            flat.append(c); continue
        for i, x in enumerate(c["first_and_second"]):
            r = dict(friction_ps=c["friction_ps"], case=c["case"] + "; %s code" % x["code"], code=x["code"], label=c["label"].replace("two codes, each recounted blind", "one of the two codes, recounted blind"), source=c["source"], status=c["status"], sigma_cell_steps=x["sigma_cell_steps"], reads=x["reads"], error_dB_at_yardstick_42_5=c["error_dB_at_yardstick_42_5"][i])
            if mode == "none":
                r.update(passes=False, repeated_reads_needed_for_the_pass_line=(x["sigma_cell_steps"] / S8) ** 2, rms_error_of_a_row_of_16_steps=x["rms_error_of_a_row_of_16_steps"], ratio_dB_uniform_inputs=x["ratio_dB_uniform_inputs"])
            else:
                r.update(F=x["F"], rate_of_wrong_reads_normal_estimate=x["rate_normal_estimate"], passes=c["passes"][i], margin_F=x["F"] - e["F_needed_for_pass_rate"], wrong_reads_counted=x["wrong"], bound_from_the_count=x["bound_on_the_rate_95_percent"])
            r["first_sitting"] = c.get("first_sitting")
            flat.append(r)
    e["cases"] = flat
    NEW["versions"][name] = e

# ------------------------------------------------------------------------------ sources
NEW["sources"] = dict(status="changed", first_sitting=OLD["sources"], sigma_cell={"cold arms": "the two codes' test reads at noise scale 1 (first code; second code), confirmed by blind recounts", "hot": "lane physics, kinetic program with noise: 0.0278 / 0.0413 steps per cell for a read of one period, 0.0192 / 0.0273 for three (3 to 5 % chance error)", "two bits, hot": "lane physics, whole rows on the graphics card: 0.0142 / 0.0238 (small clock) and 0.0192 / 0.0268 (full clock) steps per arm"},
                      slope="the two codes' tables of set U", published_reader="lane physics, reader A (Schottky mixer of 0.85 THz, amplifier with a noise figure of 10 dB)")

# ------------------------------------------------------------------------------ unequal arms
un = dict(status="changed", first_sitting=OLD["unequal_arms"], slope_steps_per_percent={ps: {k: (SL["first"][ps][k] + SL["second"][ps][k]) / 2 for k in ("H", "L")} for ps in PS}, slope_of="mean of the two codes (they differ by at most 0.6 %)", slopes_of_the_codes={"first": SL["first"], "second": SL["second"]}, rule=OLD["unequal_arms"]["rule"], counted=[], cases=[])
for ps in PS:
    for K in (1, 4, 8, 16, 32):
        for dec in ("plain", "parity"):
            q = codes("U-" + TAG[ps], K, dec)
            un["counted"].append(dict(friction_ps=float(ps), K=K, decoding=dec, first_and_second=q, count="%d ; %d wrong of %s ; %s reads" % (q[0]["wrong"], q[1]["wrong"], format(q[0]["reads"], ","), format(q[1]["reads"], ",")), label=LAB2.replace("equal arms", "arms with lengths scattering by 1 %, no trim,"), note="the reads of 16 cells come from 32 rows with arms of their own"))
def off_sq(c, ps, eps):
    s = SL[c][ps]
    return eps * math.sqrt(s["H"] ** 2 + s["L"] ** 2)                      # rms over cells: +-1 cells have one arm at H and one at L; zero cells both at H or both at L, half and half
for ps in PS:
    for eps, tr in ((0.5, "no trim"), (1.0, "no trim"), (1.0, "trimmed (lane design)"), (2.0, "no trim")):
        fx = {c: (off_sq(c, ps, eps) if tr == "no trim" else TRIM16[ps] / 4) for c in ("first", "second")}
        row = dict(friction_ps=float(ps), eps_rms_percent=eps, trim=tr, offset_per_cell_rms_steps=fx, label="normal estimate; slopes in-model, two codes; noise of hot arms, one kinetic program" if tr == "no trim" else "normal estimate; trim in-model, one program (design program); noise of hot arms, one kinetic program", versions={})
        for nm in ("D1-SG", "D4", "D8", "D16", "D16-SG-plain", "D32", "A2-K4", "A2", "A8"):
            v = VERS[nm]; z = {}
            for c in ("first", "second"):
                for per, g in (("one period", 1.0), ("three periods", G3[ps])):
                    if v["mode"] == "none":
                        z["%s, %s" % (c, per)] = dict(error_dB=a8_dB(HOT1[ps] / g, fx[c]))
                    else:
                        p, dbv = rate_dB(nm, (HOT1[ps] if v["code"] != "SG2" else ARM2[ps][1]) / g, fx[c], ARM2[ps][0] / g if v["code"] == "SG2" else None)
                        if p > 1e-8 and c == "first":
                            dbv = expected_dB(nm, (HOT1[ps] if v["code"] != "SG2" else ARM2[ps][1]) / g, fx[c], ARM2[ps][0] / g if v["code"] == "SG2" else None)
                        z["%s, %s" % (c, per)] = dict(rate=p, wrong_reads_per_token=p * NEW["versions"][nm]["reads_per_token"], error_dB=dbv, dB_from="every read" if (p > 1e-8 and c == "first") else "the rate alone")
            row["versions"][nm] = z
            y = z["first, one period"]                                           # the first file's layout
            row[nm] = dict(status="new" if nm in ("D1-SG", "D4", "D8", "A2-K4") else "changed", wrong_reads=y.get("rate"), reads=None, error_dB=y["error_dB"], kind="expected value (normal estimate), hot arms, read of one period, first code's slopes")
        row["offsets_of_the_codes"] = row["offset_per_cell_rms_steps"]
        row["offset_per_cell_rms_steps"] = (fx["first"] + fx["second"]) / 2
        row["offset_row_of_16_rms_steps_sign_input"] = 2 * (fx["first"] + fx["second"])
        un["cases"].append(row)
un["note"] = "expected values (normal estimates over rows with arms of their own), not drawn samples; in place of 'exact' the expected number of wrong reads per token stands beside each entry"
NEW["unequal_arms"] = un
NEW["cloud_record_values_for_comparison"]["status"] = "as in the first sitting"

# ------------------------------------------------------------------------------ the whole budget of lane design
bud = []
for b in BUD:
    ps = "%.2f" % b["friction_ps"]
    fx = b["fixed_errors"] / 4
    row = dict(friction_ps=b["friction_ps"], tolerances=b["tolerances"], trim=b["trim"], lines_steps=b["lines_steps"], fixed_part_row_of_16_steps=b["fixed_errors"], fixed_error_per_cell_rms_steps=fx, status="changed", versions={})
    for nm in ("D1-SG", "D2", "D4", "D8", "D16", "D16-SG-plain", "D32", "A2-K4", "A2", "A8"):
        v = VERS[nm]; z = {}
        for per, g in (("one period", 1.0), ("three periods", G3[ps])):
            if v["mode"] == "none":
                z[per] = dict(error_dB=a8_dB(HOT1[ps] / g, fx))
            else:
                p, dbv = rate_dB(nm, (HOT1[ps] if v["code"] != "SG2" else ARM2[ps][1]) / g, fx, ARM2[ps][0] / g if v["code"] == "SG2" else None)
                if p > 1e-8:
                    dbv = expected_dB(nm, (HOT1[ps] if v["code"] != "SG2" else ARM2[ps][1]) / g, fx, ARM2[ps][0] / g if v["code"] == "SG2" else None)
                z[per] = dict(F=f_of(p) if p > 1e-300 else None, rate=p, wrong_reads_per_token=p * NEW["versions"][nm]["reads_per_token"], error_dB=dbv, passes=bool(dbv >= 42.5))
        row["versions"][nm] = z
        y = z["one period"]                                                      # the first file's layout
        row[nm] = dict(status="new" if nm in ("D1-SG", "D2", "D4", "A2-K4") else "changed", wrong_reads=y.get("rate"), reads=None, error_dB=y["error_dB"], kind="expected value (normal estimate), hot arms, read of one period")
    old = next(o for o in OLD["whole_budget"]["rows"] if abs(o["friction_ps"] - b["friction_ps"]) < 1e-9 and o["tolerances"] == b["tolerances"] and o["trim"] == b["trim"])
    row["first_sitting"] = {k: old[k] for k in ("D8", "D16", "D16-SG-plain", "D32", "A2", "A8")}
    if G3R:
        q = next(c for c in G3R["cases"] if abs(c["friction_ps"] - b["friction_ps"]) < 1e-9 and c["tolerances"] == b["tolerances"] and (c["trim"] == "no trim") == (b["trim"] == "no trim"))
        row["counted_by_lane_design_with_all_errors_at_once"] = dict(status="new", label="in-model, one program (the design program, second sitting on the graphics card, interim of %s); rows of 16, sign input, arms at 353 K, a read of one period" % G3R["written"], reads=q["reads"], rows=q["rows_of_16"], wrong_plain=q["run"]["wrong_plain"], wrong_parity=q["run"]["wrong_parity"],
                                                                 bound_parity=(3 / q["reads"] if q["run"]["wrong_parity"] == 0 else None), F_parity=q["run"]["F_parity"], F_parity_over_the_budget=q["F_parity_run_over_budget"], fixed_error_steps=q["run"]["fixed_error"], parity_expected_in_these_reads_given_their_fixed_errors=q["run"]["normal_estimate_parity_given_the_fixed_errors"], cells_without_a_shift=q.get("cells_without_a_shift_within_0p4"))
    bud.append(row)
NEW["whole_budget"] = dict(status="changed", rows=bud, note="ideal reader; noise of hot arms from lane physics (one kinetic program); fixed errors of lane design's budget (one program) as independent normal errors per cell; expected values (normal estimate), no drawn sample. For the size of the tolerances see lane design, 3 (d). Limit: a normal estimate is too small in the far tail where single cells have large errors: with the loose class and the trim lane design's own rows give, from their own fixed errors, a chance of a wrong parity read of 0.14 in 4,096 reads at 0.85 ps where the budget says 4e-6.", tolerances=OLD["whole_budget"]["tolerances"])
NEW["other_errors"]["status"] = "as in the first sitting"
NEW["other_errors"]["the strip as a line"] = dict(status="new", text="a row of 16 on one strip read at one place is wrong by 0.4 to 3.6 steps rms without noise, a tap of 4 cells by 0.012 (field calculation and arithmetic, lane physics, p3_line8.json)")
NEW["other_errors"]["dead cells"] = dict(status="new", text="not modelled here; lane check: a share of 10^-5 of dead cells costs a small ternary network a KL of 1.1e-4 per byte, 10^-4 costs 2.2e-4 (a small ternary network, second program)")
NEW["other_errors"]["a clock line that is off acts on 16 rows at once, a reader's scale on 4 cells at once"] = dict(status="new", text="still taken as independent errors of the cells (not done)")
NEW["sweep_for_lane_err"] = dict(status="changed", first_sitting=OLD["sweep_for_lane_err"], rate_p=OLD["sweep_for_lane_err"]["rate_p"], ratio_dB_for_A8="marks with hot arms: %.1f / %.1f dB (one period), %.1f / %.1f dB (three periods); cold arms, first ; second code: %s / %s dB; pass line 42.5 dB" % (*[42.5 - 20 * math.log10(HOT1[p] / S8) for p in PS], *[42.5 - 20 * math.log10(HOT3[p] / S8) for p in PS],
                                 *[" ; ".join("%.1f" % x for x in next(c for c in NEW["versions"]["A8"]["two_codes"] if abs(c["friction_ps"] - float(p)) < 1e-9)["error_dB_at_yardstick_42_5"]) for p in PS]), ways_to_say_the_same_error=OLD["sweep_for_lane_err"]["ways_to_say_the_same_error"])
NEW["bound"]["status"] = "one line added"
NEW["bound"]["two bounds"] = "Part III's line allows 520,808 wrong reads per token in every version with one bit per slot; 'less than one wrong read per token' asks for F above 6.5 to 6.9; both stand beside every case (lane check, finding A2). A zero in N reads bounds a rate at 3 / N only."

# ------------------------------------------------------------------------------ tests: closed forms against drawn reads through the full path of unit9
tests = []
r3 = np.random.default_rng(91)
for nm, noise, fixed in (("D4", 0.23, 0.0), ("D4", 0.15, 0.17), ("D16", 0.10, 0.045), ("D16", 0.0413, 0.09), ("D1-SG", 0.30, 0.10), ("A2-K4", 0.045, 0.02), ("A2", 0.0268 * math.sqrt(2), 0.0), ("A8", 0.0278, 0.0), ("A8", 0.0, 0.0165), ("A8", 0.0278, 0.0443)):
    v = VERS[nm]
    t = r3.integers(-1, 2, (1500 if v["mode"] == "none" else 600, 5120)).astype(np.int8); x = r3.standard_t(4, t.shape)
    q, d = U.quantise(x, "odd"); ref = U.reference_block_sums(t, q)
    o = r3.normal(0, fixed, t.shape) if fixed else None
    got, wr = U.unit_block_sums(t, q, v["code"], v["K"], mode=v["mode"], sigma_cell=noise, offsets=o, rng=r3)
    err = float(np.mean((((got - ref) * d).sum(-1)) ** 2)); sg = float(np.mean(((t * x).sum(-1)) ** 2))
    db = U.dB(sg, err)
    if v["mode"] == "none":
        cf = a8_dB(noise, fixed); ok = abs(cf - db) < 0.6
        tests.append(dict(version=nm, noise=noise, fixed=fixed, drawn_dB=db, closed_form_dB=cf, passed=bool(ok)))
    else:
        p, cf0 = rate_dB(nm, noise, fixed)
        cf = expected_dB(nm, noise, fixed, noise)
        n = t.size / v["K"] * len(U.CODES[v["code"]]["place"])
        tests.append(dict(version=nm, noise=noise, fixed=fixed, reads=n, drawn_rate=wr, closed_form_rate=p, ratio=wr / p, drawn_dB=db, closed_form_dB=cf, dB_from_the_rate_alone=cf0, passed=bool(abs(wr / p - 1) < (0.05 if v["code"] != "SG2" else 0.12) and abs(db - cf) < 0.8)))
NEW["tests_of_the_closed_forms"] = dict(status="new", rows=tests, share_of_full_size_digits_in_the_places_1_4_16_64=LARGE, note="600 dot products of 5,120 (1,500 for one slot per activation) through the whole path of unit9.py (digits, counts, noise, decoding). Two bits per slot: a first form took the four digits as equally frequent in every place and failed by 3 dB; the share of full-size digits of every place, counted on such activations, is now in it")
json.dump(NEW, open(sys.argv[1], "w", encoding="utf-8"), indent=1)

say = print
say("share of full-size digits in the places 1, 4, 16, 64: %s" % ", ".join("%.3f" % z for z in LARGE))
say("XRMS %.4f ; noise on Part III's line, one slot per activation: %.5f steps per cell ; check of a8_dB: %.2f dB (42.5)" % (XRMS, S8, a8_dB(S8)))
say("slopes of unequal arms, steps per 1 %%: first %s ; second %s" % (json.dumps(SL["first"]), json.dumps(SL["second"])))
say("offsets of a cell, 1 %% scatter, rms: first %.4f / %.4f ; second %.4f / %.4f" % tuple(off_sq(c, p, 1.0) for c in ("first", "second") for p in PS))
say("noise-free rms of v - c at K = 1 in the counted sets: " + json.dumps(off_rms))
for t1 in tests:
    say("test:", {k: (round(x, 5) if isinstance(x, float) else x) for k, x in t1.items()})
for nm, e in NEW["versions"].items():
    say("\n%-13s K %2d, %d slots, %s" % (nm, e["K"], e["slots_per_activation"], e["status"]), "" if e["decoding"] == "none" else "| line %.3g (F %.2f) ; one per token F %.2f" % (e["pass_rate"], e["F_needed_for_pass_rate"], e["F_needed_for_that"]))
    for c in e["two_codes"] + [z for z in e["cases"] if "code" not in z]:
        f = c.get("F"); f = "/".join("%.1f" % z for z in f) if isinstance(f, list) else ("%.1f" % f if f else "-")
        p = c.get("rate_of_wrong_reads_normal_estimate"); p = "/".join("%.0e" % z for z in p) if isinstance(p, list) else ("%.1e" % p if p is not None else "-")
        db = c.get("error_dB_at_yardstick_42_5"); db = "/".join("%.1f" % z for z in db) if isinstance(db, list) else ("%.1f" % db if db is not None else "-")
        fs = c.get("first_sitting") or {}
        say("   %.2f %-92s F %-10s p %-14s dB %-13s %-44s %s | first sitting F %s, dB %s" % (c["friction_ps"], c["case"][:92], f, p, db, c.get("count", ""), "" if "wrong_reads_per_token_normal_estimate" not in c else "%.2g wrong per token" % c["wrong_reads_per_token_normal_estimate"], "%.1f" % fs["F"] if "F" in fs else "-", "%.1f" % fs["error_dB_at_yardstick_42_5"] if fs.get("error_dB_at_yardstick_42_5") else "-"))
say("\nbudget (hot arms of lane physics, ideal reader, expected values): wrong reads per token and dB, one period ; three periods")
for b in bud:
    say("%.2f ps %-6s %-8s fixed %.3f | " % (b["friction_ps"], b["tolerances"], b["trim"], b["fixed_part_row_of_16_steps"]) + " | ".join("%s %s" % (k, " ; ".join(("%.0f dB" % z["error_dB"]) if "rate" not in z else ("%.1g (%.0f)" % (z["wrong_reads_per_token"], min(999, z["error_dB"]))) for z in x.values())) for k, x in b["versions"].items()))
say("\nunequal arms, expected wrong reads per token (dB), first ; second code's slopes, one period")
for c in un["cases"]:
    say("%.2f ps %.1f %% %-22s | " % (c["friction_ps"], c["eps_rms_percent"], c["trim"]) + " | ".join("%s %s" % (k, " ; ".join(("%.0f dB" % x[z]["error_dB"]) if "rate" not in x[z] else ("%.1g (%.0f)" % (x[z]["wrong_reads_per_token"], min(999, x[z]["error_dB"]))) for z in ("first, one period", "second, one period"))) for k, x in c["versions"].items()))
say("\ncounted, unequal arms: " + " | ".join("%.2f K%d %s %s" % (c["friction_ps"], c["K"], c["decoding"], c["count"]) for c in un["counted"] if c["K"] in (4, 16)))
