# -*- coding: utf-8 -*-
"""Additions of the second sitting to the counts of the plan, all from the stored arm rows (no run).  Used for no choice and for no count of the plan.  Written 27 December 2026.
  read_ends   spread and F of the R and S sets at the three stored read ends (38.864, 42.864, 46.864), each with its own axis and step from the noise-free tuning rows (cut8_*.json)
  k128        reads of 128 cells (one weight group of the language model): groups 8m-7 to 8m joined; only sets with at least 64 such reads
  noise_of_g  noise of an arm and of a cell against the size of the burst |g|: rows with noise less the same rows without it (B2 and A8)
  pooled      spread of one cell from all test rows of a set (v - c, K = 1), with its chance, and rms over root K for every K
usage: extra8.py       writes extra8.json and prints the tables"""
import math
import os

import numpy as np

import reader8 as R
import rows8 as W
import sets8 as T
from rows8 import A, HERE, now

ready = lambda n: os.path.exists(os.path.join(HERE, "cut8_%s.json" % T.S[n].axis_of)) and W.files(n, "test_n1")
rms = lambda x: float(np.sqrt((np.asarray(x) ** 2).mean()))


def read_ends():
    out = []
    for n in T.NAMES:
        s = T.S[n]
        if s.kind not in ("R-SG", "R-OO", "S-SG") or not ready(n):
            continue
        e = dict(set=n, ends=[])
        for i, t1 in enumerate(A.READS):
            ax = T.axis_of(s, i); a, b, x = T.arrays(s, "tune_n1", i), T.arrays(s, "tune_nf", i), T.arrays(s, "test_n1", i); d = dict(read_end=t1, step=ax["step"], theta_deg=float(np.degrees(ax["theta"])), per_K=[])
            for K in (1, 16):
                r, q = R.count(a["y"], a["t"], a["q"], ax, K, s.scale, y0=b["y"]), R.count(x["y"], x["t"], x["q"], ax, K, s.scale); d["per_K"].append(dict(K=K, tuning_reads=r["reads"], spread=r["spread"], F_plain=0.5 / r["spread"], test_reads=q["reads"], rms_v_minus_c=q["rms"], F_plain_from_rms=0.5 / q["rms"], wrong_plain=q["wrong_plain"], wrong_parity=q["wrong_parity"] if s.decoding == "parity" else None))
            e["ends"].append(d)
        out.append(e); print("%s:" % n, "; ".join("end %.3f: step %.5f, axis %.2f deg, F plain (test rows) K = 1 %.2f, K = 16 %.2f, wrong plain %d of %d, %d of %d" % (d["read_end"], d["step"], d["theta_deg"], d["per_K"][0]["F_plain_from_rms"], d["per_K"][1]["F_plain_from_rms"], d["per_K"][0]["wrong_plain"], d["per_K"][0]["test_reads"], d["per_K"][1]["wrong_plain"], d["per_K"][1]["test_reads"]) for d in e["ends"]))
    return out


def k128(K=128):
    out = []
    for n in T.NAMES:
        s = T.S[n]
        if s.kind not in ("R-SG", "R-OO", "S-SG") or not ready(n):
            continue
        for w in ("test_n1", "test_n2"):
            x = T.arrays(s, w)
            if x and x["groups"] * 16 // K * 16 >= 64:
                r = R.count(x["y"], x["t"], x["q"], T.axis_of(s), K, s.scale); d = dict(set=n, noise_scale=T.WHAT[w][1], K=K, reads=r["reads"], wrong_plain=r["wrong_plain"], wrong_parity=r["wrong_parity"] if s.decoding == "parity" else None, rms_v_minus_c=r["rms"], largest_abs_v_minus_c=r["largest"], F_plain_from_rms=0.5 / r["rms"], F_parity_from_rms=1 / r["rms"] if s.decoding == "parity" else None); out.append(d); print(d)
    return out


def noise_of_g():
    """arms: rms along the axis of (with noise - without), in steps, in bins of |g|"""
    out = []; bins = [(-0.01, 0.01), (0.01, 0.2), (0.2, 0.4), (0.4, 0.7), (0.7, 0.99), (0.99, 1.01)]
    for n in T.NAMES:
        s = T.S[n]; w, w0 = ("test_n1", "twin_nf") if s.kind == "A8" else ("tune_n1", "tune_nf")
        if not ready(n) or s.kind == "U" or not W.files(n, w) or not W.files(n, w0):
            continue
        ax = T.axis_of(s); a, b = T.arrays(s, w), T.arrays(s, w0); e = ((a["y"] - b["y"]) * np.exp(-1j * ax["theta"]) / ax["step"]).real; g = np.abs(np.repeat(a["g"][:, None], 2, 1)); d = dict(set=n, bins=[])
        for lo, hi in bins:
            m = (g > lo) & (g <= hi)
            if m.any():
                q = dict(size_from=max(lo, 0.0), size_to=min(hi, 1.0), arm_reads=int(m.sum()), arm=rms(e[m]), arm_at_H=rms(e[m & a["high"]]), arm_at_L=rms(e[m & ~a["high"]]), chance=1 / math.sqrt(2 * m.sum())); z = e.sum(1)[m[:, 0]]; q["cell"] = rms(z); d["bins"].append(q)
        out.append(d); print("%s: cell noise by |g|:" % n, "; ".join("%.2f to %.2f: %.4f (%.1f %%)" % (q["size_from"], q["size_to"], q["cell"], 141.4 * q["chance"]) for q in d["bins"]))
    return out


def pooled(say=True):
    out = []
    for n in T.NAMES:
        s = T.S[n]
        if s.kind not in ("R-SG", "R-OO", "S-SG") or not ready(n):
            continue
        for w in ("test_n1", "test_n2"):
            x = T.arrays(s, w)
            if x:
                r = {K: R.count(x["y"], x["t"], x["q"], T.axis_of(s), K, s.scale) for K in (1, 2, 4, 8, 16, 32, 64)}; d = dict(set=n, noise_scale=T.WHAT[w][1], groups=x["groups"], cell=r[1]["rms"], chance=1 / math.sqrt(2 * r[1]["reads"]), over_root_K={str(K): q["rms"] / math.sqrt(K) for K, q in r.items()}); out.append(d); say and print("%s scale %d (%d groups): one cell %.5f steps (chance %.1f %%); rms over root K:" % (n, d["noise_scale"], d["groups"], d["cell"], 100 * d["chance"]), ", ".join("%s: %.5f" % z for z in d["over_root_K"].items()))
    return out


def largest_row():
    """Gaussian estimate, no count: the largest K at which the share of wrong reads stays below a rate, from the spread of one cell in the test rows (scale 1) and rms = spread x root K; with the length errors of set U (standard deviation 1 %, no trim) from u8.py's arithmetic"""
    from scipy.special import erfcinv
    rates = (1e-3, 1e-6, 1e-9, 1e-12); need = {p: float(math.sqrt(2) * erfcinv(p)) for p in rates}; out = dict(F_needed={"%.0e" % p: v for p, v in need.items()}, sets=[]); U = {c["name"]: c for c in W.jload(HERE, "u_first.json")["U"]["counted"]} if os.path.exists(os.path.join(HERE, "u_first.json")) else {}
    for d in pooled(False):
        s = T.S[d["set"]]
        if d["noise_scale"] == 1:
            out["sets"].append(dict(set=d["set"], cell=d["cell"], plain={"%.0e" % p: int((0.5 / (need[p] * d["cell"])) ** 2) for p in rates}, parity={"%.0e" % p: int((1.0 / (need[p] * d["cell"])) ** 2) for p in rates} if s.decoding == "parity" else None))
    for n, c in U.items():
        x = {q["K"]: q for q in c["from_the_table_with_random_draws"]}[1]["rms_with_noise"]; out["sets"].append(dict(set=n + " (unequal arms, 1 %, no trim)", cell=x, plain={"%.0e" % p: int((0.5 / (need[p] * x)) ** 2) for p in rates}, parity={"%.0e" % p: int((1.0 / (need[p] * x)) ** 2) for p in rates}))
    for d in out["sets"]:
        print("%s: one cell %.4f; largest K for a rate below %s: plain %s; parity %s" % (d["set"], d["cell"], ", ".join(d["plain"]), list(d["plain"].values()), list(d["parity"].values()) if d["parity"] else "-"))
    return out


def weight_error():
    """arithmetic from the table of held arms (2.3 a, u_first.json), no run: an unequal arm gives its cell a fixed error of the weight.  With the input g = +-1 a cell reads g (t + delta); mean and rms of delta (along, and rms across) for the four states of a cell, with the length errors drawn as in set U"""
    if not os.path.exists(os.path.join(HERE, "u_first.json")):
        return []
    U = W.jload(HERE, "u_first.json")["U"]; s = T.S["U-85"]; p = dict(zip(s.eps, s.p)); out = []; sign = max(abs(a["v"] + b["v"]) for a in U["cells"] for b in U["cells"] if a["g"] == 1 and b["g"] == -1 and all(a[k] == b[k] for k in ("friction_ps", "eps_P", "eps_N", "trit")))
    for fr in ("0.85", "0.40"):
        e = dict(friction_ps=A.FR[fr]["ps"], states={}, largest_v_of_minus_g_plus_v_of_plus_g=sign)
        for t, want in (("+1", 1), ("-1", -1), ("0 zero-high", 0), ("0 zero-low", 0)):
            x = [(p[c["eps_P"]] * p[c["eps_N"]], c["v"] - want, c["w"]) for c in U["cells"] if c["friction_ps"] == A.FR[fr]["ps"] and c["trit"] == t and c["g"] == 1]; assert len(x) == 25 and abs(sum(q[0] for q in x) - 1) < 1e-12
            e["states"][t] = dict(mean=sum(q * d for q, d, _ in x), rms=math.sqrt(sum(q * d * d for q, d, _ in x)), rms_across=math.sqrt(sum(q * w * w for q, _, w in x)), largest=max(abs(d) for _, d, _ in x))
        e["all_cells_rms"] = math.sqrt((e["states"]["+1"]["rms"] ** 2 + e["states"]["-1"]["rms"] ** 2 + (e["states"]["0 zero-high"]["rms"] ** 2 + e["states"]["0 zero-low"]["rms"] ** 2) / 2) / 3); out.append(e); print("%s ps: error of the weight by unequal arms (1 %%): %s; all cells %.4f; reads with g = -1 are minus those with g = +1 to %.1e" % (fr, "; ".join("%s mean %+.4f rms %.4f largest %.3f" % (k, v["mean"], v["rms"], v["largest"]) for k, v in e["states"].items()), e["all_cells_rms"], sign))
    return out


def tails():
    """are the deviations v - c of the test rows Gaussian far out: reads beyond c times the rms, for every K, over the R and S sets at both noise scales; the rms of a read of K cells is taken as root K times that of a cell of the same set and scale.  The reads of different K share their arm rows"""
    Z = {}; out = []; far = []
    for n in T.NAMES:
        s = T.S[n]
        if s.kind not in ("R-SG", "R-OO", "S-SG") or not ready(n):
            continue
        for w in ("test_n1", "test_n2"):
            x = T.arrays(s, w)
            if x:
                one = R.count(x["y"], x["t"], x["q"], T.axis_of(s), 1)["rms"]
                for K in (1, 2, 4, 8, 16, 32, 64):
                    r = R.count(x["y"], x["t"], x["q"], T.axis_of(s), K); z = np.abs(r["v"] - r["c"])[r["ok"]] / (one * math.sqrt(K)); Z.setdefault(K, []).append(z)
                    if K == 64:
                        far.append(dict(set=n, noise_scale=T.WHAT[w][1], reads=int(z.size), largest_in_rms=float(z.max())))
    for K, v in Z.items():
        z = np.concatenate(v); out.append(dict(K=K, reads=int(z.size), beyond=[dict(times=c, found=int((z > c).sum()), gaussian=float(math.erfc(c / math.sqrt(2)) * z.size)) for c in (2.0, 2.5, 3.0, 3.5, 4.0, 4.5)])); print("K %2d: %6d reads;" % (K, z.size), "; ".join("beyond %.1f: %d (Gaussian %.1f)" % (b["times"], b["found"], b["gaussian"]) for b in out[-1]["beyond"]))
    print("largest deviation of a read of 64 cells, in rms:", ", ".join("%s scale %d %.2f of %d" % (q["set"], q["noise_scale"], q["largest_in_rms"], q["reads"]) for q in far)); out[-1]["largest_by_set"] = far
    return out


if __name__ == "__main__":
    out = {}
    for f in (read_ends, k128, noise_of_g, pooled, largest_row, weight_error, tails):
        print("==", f.__name__, now(), flush=True); out[f.__name__] = f()
    W.dump(dict(code="first", made_by="driver, second sitting", time=now(), what=__doc__, **out), os.path.join(HERE, "extra8.json"), indent=1)
