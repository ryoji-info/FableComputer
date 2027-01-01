# -*- coding: utf-8 -*-
"""q_efg.py (lane design, PLAN8 Section 4, 3 (e), (f), (g)): arithmetic on the noise and the tables of the design program.
(e) input codes side by side: the largest row whose thermal noise alone leaves at most 1e-6, 1e-9, 1e-12 wrong reads (normal distribution), and what one read and one slot then do;
(f) Part II's read (two thresholds, three symbols) on a row of K cells: how much of the count one symbol keeps;
(g) a row of 128 cells in one read, or eight rows of 16 whose counts are added outside.
Uses predictions8.json (sets, 100 cells per half) and q_d_exact.json (unequal arms).  Writes q_efg.json."""
import json
import math
import os

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, "predictions8.json"), encoding="utf-8"))
X = json.load(open(os.path.join(HERE, "q_d_exact.json")))
S = {s["name"]: s["programs"]["design_100"] for s in P["sets"]}
Q = lambda x: ndtr(-x)
out = dict(e=[], f=[], g=[])
print("(e) input codes; thermal noise alone, 353 K, equal arms")
CODES = (("bursts on or off", "R-OO", 1, 0.5, "plain"), ("sign, plain", "R-SG", 1, 0.5, "plain"), ("sign, parity", "R-SG", 1, 1.0, "parity"), ("two bits, sizes from zero", "B2-OO", 2, 1 / 6, "plain"), ("two bits, signed sizes, plain", "B2-SG", 2, 1 / 6, "plain"), ("two bits, signed sizes, parity", "B2-SG", 2, 1 / 3, "parity"))
for ps, q in ((0.85, "85"), (0.40, "40")):
    uneq = [u for u in X["%.2f" % ps]["unequal"] if u["sd"] == 0.01][0]["cases"]
    for nm, st, bits, lim, dec in CODES:
        r1 = S["%s-%s" % (st, q)]["per_K"][0]
        sig = r1["spread"] * (1 / 3 if st.startswith("B2") else 1.0)                    # steps, one cell
        r = dict(friction_ps=ps, code=nm, bits_per_slot=bits, slots_per_8_bits=8 // bits, spread_cell_steps=sig, limit_steps=lim, F_of_a_cell=lim / sig, K_max={}, mac_bits_per_read={}, F_at_16=lim / sig / 4)
        for p in (1e-6, 1e-9, 1e-12):
            zc = -ndtri(p / 2)
            K = int((lim / sig / zc) ** 2)
            r["K_max"]["%.0e" % p] = K
            r["mac_bits_per_read"]["%.0e" % p] = K * bits
        # with a fixed error per cell from unequal arms (1 %, no trim / trimmed), taken as normal and added in squares; for the sizes below 1 the fixed error is smaller, the value at full clock is used
        for lab, key in (("arms 1 %, no trim", "no trim"), ("arms 1 %, trimmed", "trim, a shift of its own for each level set")):
            fx = uneq[key]["row16_rms_along"] / 4
            r["K_max with " + lab] = {"%.0e" % p: int((lim / math.hypot(sig, fx) / -ndtri(p / 2)) ** 2) for p in (1e-6, 1e-9)}
        out["e"].append(r)
        print("  %.2f ps %-32s spread of a cell %.5f steps, F(1) %.1f, F(16) %.2f; largest K at 1e-6 / 1e-9 / 1e-12: %s; K x bits per read %s; with arms of 1 %% at 1e-9: no trim %d, trimmed %d" % (
            ps, nm, sig, r["F_of_a_cell"], r["F_at_16"], " / ".join(str(v) for v in r["K_max"].values()), " / ".join(str(v) for v in r["mac_bits_per_read"].values()), r["K_max with arms 1 %, no trim"]["1e-09"], r["K_max with arms 1 %, trimmed"]["1e-09"]))
    a = S["A8-" + q]["per_K"]
    out["e"].append(dict(friction_ps=ps, code="one slot per activation, not rounded", bits_per_slot=8, ratio_dB={str(r["K"]): r["ratio_dB_with_noise"] for r in a}))
    print("  %.2f ps one slot per activation, not rounded: %s dB at any K (error of a group sum); 8 K bits per read, but not exact" % (ps, " ".join("%.2f" % r["ratio_dB_with_noise"] for r in a)))
print("(f) three symbols from a row of K cells")


def pmf(K, code):
    p1 = np.array([1, 1, 1]) / 3 if code == "sign" else np.array([1, 4, 1]) / 6
    p = np.array([1.0])
    for _ in range(K):
        p = np.convolve(p, p1)
    return np.arange(-K, K + 1), p


def H2(p):
    p = np.asarray(p)[np.asarray(p) > 0]
    return float(-(p * np.log2(p)).sum())


for ps, q in ((0.85, "85"), (0.40, "40")):
    for code, st in (("sign", "R-SG"), ("on or off", "R-OO")):
        sig = S["%s-%s" % (st, q)]["per_K"][0]["spread"]
        for K in (1, 2, 4, 8, 16, 32, 64, 128):
            c, p = pmf(K, code)
            s = sig * math.sqrt(K)
            best = {}
            for T in np.arange(0.5, K + 0.51, 0.5 if K > 2 else 0.25):
                hi = Q((T - c) / s)
                lo = Q((T + c) / s)
                W = np.stack([lo, 1 - lo - hi, hi])                                     # chance of a symbol for each count
                ps_ = W @ p
                I = H2(ps_) - sum(p[i] * H2(W[:, i]) for i in range(len(c)))
                est = (W * p) @ c / np.where(ps_ > 0, ps_, 1)
                kept = float((ps_ * est ** 2).sum() / (p * c ** 2).sum())
                for nm, val in (("information", I), ("variance", kept)):
                    if nm not in best or val > best[nm][0] + 1e-12:
                        best[nm] = (float(val), float(T), float(I), kept, ps_.tolist())
            b = best["variance"]
            r = dict(friction_ps=ps, code=code, K=K, entropy_of_the_count_bits=H2(p), best_threshold_steps=b[1], information_bits=b[2], variance_kept=b[3], ratio_dB=None if b[3] > 1 - 1e-12 else 10 * math.log10(1 / (1 - b[3])), shares_of_the_symbols=b[4], best_information_bits=best["information"][0],
                     threshold_for_information=best["information"][1])
            out["f"].append(r)
            print("  %.2f ps %-9s K %3d: count has %.2f bits; best thresholds at +-%.2f: one symbol keeps %.2f bits, %.4f of the count's variance (%s dB)" % (ps, code, K, r["entropy_of_the_count_bits"], b[1], b[2], b[3], "exact" if r["ratio_dB"] is None else "%.1f" % r["ratio_dB"]))
print("(g) 128 cells")
for ps, q in ((0.85, "85"), (0.40, "40")):
    uneq = [u for u in X["%.2f" % ps]["unequal"] if u["sd"] == 0.01][0]["cases"]
    for code, st, lims in (("sign", "R-SG", (("plain", 0.5), ("parity", 1.0))), ("on or off", "R-OO", (("plain", 0.5),))):
        sig = S["%s-%s" % (st, q)]["per_K"][0]["spread"]
        for dec, lim in lims:
            for lab, fx in (("equal arms", 0.0), ("arms 1 %, no trim", uneq["no trim"]["row16_rms_along"] / 4), ("arms 1 %, trimmed", uneq["trim, a shift of its own for each level set"]["row16_rms_along"] / 4)):
                w = {K: 2 * float(Q(lim / (math.hypot(sig, fx) * math.sqrt(K)))) for K in (16, 128)}
                F = {K: lim / (math.hypot(sig, fx) * math.sqrt(K)) for K in (16, 128)}
                r = dict(friction_ps=ps, code=code, decoding=dec, arms=lab, F_128=F[128], wrong_per_read_128=w[128], F_16=F[16], wrong_per_group_as_8_rows_of_16=8 * w[16], reads_per_group_and_bit=dict(one_row=1, rows_of_16=8))
                out["g"].append(r)
                print("  %.2f ps %-9s %-6s %-18s one row of 128: F %.2f, wrong reads %.1e; eight rows of 16: F %.2f, a wrong group sum %.1e" % (ps, code, dec, lab, F[128], w[128], F[16], 8 * w[16]))
json.dump(out, open(os.path.join(HERE, "q_efg.json"), "w"), indent=1)
