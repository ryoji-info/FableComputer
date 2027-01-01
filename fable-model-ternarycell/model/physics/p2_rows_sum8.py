# -*- coding: utf-8 -*-
"""p2_rows_sum8.py: reads the rows of 16 hot cells with noise from the graphics card (p2_row8g.json: sign input, strips held and open ; p2_row8h_<seed>.json: two bits per slot, and more rows with the sign input) by the plan's rules 1.3 and 2.5.   -> p2_rows_summary.json
Step and axis: from the noise-free held twins at the full clock, mean of the two slots (one number per friction time, as a reader has it).
Strips held: arms do not act on each other, so runs of K neighbouring cells are reads of K cells (K = 1, 2, 4, 8, 16; no arm twice in one K).  Strips open: K = 16 only; one complex scale per friction time, fitted to the noise-free twins of the open rows (count against read).
Counted: wrong reads with parity and plain ; spread = rms of (v with noise - v without) ; for two bits everything in thirds of a step."""
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
files = sorted(glob.glob(os.path.join(HERE, "p2_row8g*.json")) + glob.glob(os.path.join(HERE, "p2_row8h*.json")))
if not files:
    sys.exit(0)
rnd = lambda x: np.floor(x + 0.5)
parity = lambda v, n: n - 2 * rnd((n - v) / 2)
Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
D = [json.load(open(f)) for f in files]
seeds = [d["seed"] for d in D]
assert len(set(seeds)) == len(seeds)
res = dict(files=[os.path.basename(f) for f in files], rule="plan 1.3 and 2.5", seeds=seeds, friction={})
pn = os.path.join(HERE, "p2_noise_summary.json")
cpu = json.load(open(pn)) if os.path.exists(pn) else {}
KS = (1, 2, 4, 8, 16)
cz = lambda a: np.array(a) @ np.array([1, 1j])


def rms(a):
    return float(np.sqrt((np.asarray(a) ** 2).mean()))


def rows_err(a):
    """rms and its relative chance error from row to row (each arm row is one sample)"""
    ms = np.array([(np.asarray(v) ** 2).mean() for v in a])
    return math.sqrt(ms.mean()), 0.5 * ms.std(ddof=1) / math.sqrt(len(ms)) / ms.mean()


def table(h, unit):
    out = {}
    for K in KS:
        v, v0, c, n = [np.concatenate([np.asarray(a).ravel() for a in h[K][k]]) for k in ("v", "v0", "c", "n")]
        s = rms(v - v0)
        pd = parity(v, n)
        out[str(K)] = dict(reads=int(v.size), wrong_parity=int((pd != c).sum()), wrong_plain=int((rnd(v) != c).sum()), wrong_without_noise=int((parity(v0, n) != c).sum()), spread=s, relative_error=1 / math.sqrt(2 * v.size), F_parity=1 / s, F_plain=0.5 / s,
                           error_without_noise_rms=rms(v0 - c), rms_v_minus_c=rms(v - c), largest_v_minus_c=float(np.abs(v - c).max()), lowest_right=float((1 - np.abs(v - c))[pd == c].min()), unit=unit)
    return out


for tau in (0.85, 0.40):
    t = "%.2f" % tau
    sg, tb = [{K: dict(v=[], v0=[], c=[], n=[]) for K in KS} for _ in range(2)]
    dev, across = {"H": [], "L": []}, {"H": [], "L": []}
    small, large = [], []                                                      # two bits: deviation of arms in slots with the small and the full clock
    op = dict(V=[], V0=[], c=[], n=[], mV=[])
    T, steps, axes = {}, [], []
    for d in D:
        S = cz(d["S"])
        me = d["meta"]
        idx = [i for i, m in enumerate(me) if m["tau"] == tau]
        tw = {(me[i]["level"], *np.round(np.abs(me[i]["gate"]), 6)): S[i] for i in idx if me[i]["kind"] == "twin"}
        for i in idx:
            if me[i]["kind"] == "twin" and np.all(np.round(me[i]["gate"], 6) == 1):
                T[me[i]["level"]] = d["T"][i]
        st = (tw["H", 1.0, 1.0] - tw["L", 1.0, 1.0]).mean()
        steps.append(abs(st)), axes.append(np.degrees(np.angle(st)))
        u = np.exp(-1j * np.angle(st)) / abs(st)
        still = lambda i: np.sign(me[i]["gate"]) * tw[(me[i]["level"], *np.round(np.abs(me[i]["gate"]), 6))]       # the read without noise, from the twins
        for kind, h, f in (("held", sg, 1.0), ("two bits", tb, 3.0)):
            for q in [q for q in d["cells"] if q["tau"] == tau and q["kind"] == kind]:
                z, z0 = np.zeros((16, S.shape[1]), complex), np.zeros((16, S.shape[1]), complex)
                for i in idx:
                    m = me[i]
                    if m["kind"] == kind and m["row"] == q["row"]:
                        z[m["cell"]] += S[i]
                        z0[m["cell"]] += still(i)
                        e = (S[i] - still(i)) * np.sign(m["gate"]) * u         # a burst of the opposite sign gives minus the wave: turned back
                        if kind == "held":
                            dev[m["level"]].append(e.real), across[m["level"]].append(e.imag)
                        else:
                            for k in range(S.shape[1]):
                                (large if abs(m["gate"][k]) > 0.999 else small).append([e[k].real])
                tr = np.array(q["trits"])
                x = np.array(q["digits"] if kind == "two bits" else q["signs"])
                cc = tr[:, None] * x
                for K in KS:
                    g = lambda a: a.reshape(16 // K, K, -1).sum(1)
                    h[K]["v"].append(f * (g(z) * u).real), h[K]["v0"].append(f * (g(z0) * u).real), h[K]["c"].append(g(cc)), h[K]["n"].append(np.repeat(g((tr != 0)[:, None].astype(int)), cc.shape[1], 1))
        Vs = cz(d["Vs"]) if "Vs" in d else None
        for q in [q for q in d["cells"] if q["tau"] == tau and q["kind"] == "open"]:
            i1 = [i for i in idx if me[i]["kind"] == "open" and me[i]["row"] == q["row"]]
            i0 = [i for i in idx if me[i]["kind"] == "open twin" and me[i]["row"] == q["row"]]
            assert len(i1) == 32 and sum(me[i]["arms"] for i in i0) == 32
            op["V"].append(S[i1].sum(0) / st), op["V0"].append(sum(me[i]["arms"] * S[i] for i in i0) / st)
            op["c"].append(np.array(q["count"])), op["n"].append(np.full(S.shape[1], q["not_zero"])), op["mV"].append(Vs[i1[0]] * 1e3)
    r = res["friction"][t] = dict(step=float(np.mean(steps)), axis_deg=float(np.mean(axes)), T_of_the_twins=T)
    print("friction %s ps: step %s at %s deg ; electrons H %s K, L %s K" % (t, ", ".join("%.4f" % v for v in steps), ", ".join("%.1f" % v for v in axes), ", ".join("%.0f" % v for v in T["H"]), ", ".join("%.0f" % v for v in T["L"])))
    one = {}
    for lv in "HL":
        one[lv] = rows_err(dev[lv])
        r["arm_" + lv] = dict(along=one[lv][0], relative_error=one[lv][1], across=rms(np.array(across[lv])), mean=float(np.mean(dev[lv])), reads=int(np.size(dev[lv])))
        print("   one arm, full clock, level set %s: %d reads, spread along the axis %.4f +- %.0f %%, across %.4f, mean %+.4f steps" % (lv, np.size(dev[lv]), one[lv][0], 100 * one[lv][1], r["arm_" + lv]["across"], r["arm_" + lv]["mean"]))
    cell = math.hypot(one["H"][0], one["L"][0])
    err = math.sqrt((one["H"][0] ** 2 * one["H"][1]) ** 2 + (one["L"][0] ** 2 * one["L"][1]) ** 2) / cell ** 2
    old = cpu.get(t, {})
    r["cell"] = dict(spread=cell, relative_error=err, F_plain=0.5 / cell, density_one_arm=cell / math.sqrt(2) * r["step"], processor_steady_clock=old.get("cell_spread_1_period"), processor_relative_error=old.get("relative_error_1_period"))
    if old:
        a1, e1 = old["cell_spread_1_period"], old["relative_error_1_period"]
        w1, w2 = 1 / e1 ** 2, 1 / err ** 2
        both = (w1 * a1 + w2 * cell) / (w1 + w2)
        r["cell"].update(both=both, both_relative_error=(w1 + w2) ** -0.5, F_plain_both=0.5 / both, F_parity_row_16_both=1 / (4 * both))
    print("   a cell of one H and one L arm: spread %.4f +- %.0f %% ; F plain %.1f ; one arm %.5f of the rest density ; processor's rows with a steady clock: %s" % (cell, 100 * err, 0.5 / cell, cell / math.sqrt(2) * r["step"], "%.4f +- %.0f %% ; both together %.4f +- %.0f %%: F plain %.1f, row of 16 with parity %.1f" % (a1, 100 * e1, both, 100 * r["cell"]["both_relative_error"], 0.5 / both, 1 / (4 * both)) if old else "-"))
    al = np.concatenate([(np.array(dev[lv]) / one[lv][0]).ravel() for lv in "HL"])
    r["shape"] = dict(reads=int(al.size), excess_kurtosis=float((al ** 4).mean() / (al ** 2).mean() ** 2 - 3), skewness=float((al ** 3).mean()), beyond_2=float((np.abs(al) > 2).mean()), beyond_3=int((np.abs(al) > 3).sum()), largest=float(np.abs(al).max()))
    print("   shape of the noise, %d reads of one arm: excess kurtosis %+.2f (chance %.2f), skewness %+.2f (%.2f), beyond 2 spreads %.1f %% (normal 4.6), beyond 3: %d (normal %.1f), largest %.1f" % (
        al.size, r["shape"]["excess_kurtosis"], math.sqrt(24 / al.size), r["shape"]["skewness"], math.sqrt(6 / al.size), 100 * r["shape"]["beyond_2"], r["shape"]["beyond_3"], al.size * 2 * Q(3), np.abs(al).max()))
    r["held"] = table(sg, "steps")
    line = lambda K, v, nm, un: print("   %s, K = %2s: %4d reads, wrong with parity %d, plain %d (without noise %d) ; spread %.4f +- %.0f %% %s ; F with parity %.1f, plain %.1f ; error without noise %.4f rms ; v - c rms %.3f, largest %.3f ; lowest right %.2f" % (
        nm, K, v["reads"], v["wrong_parity"], v["wrong_plain"], v["wrong_without_noise"], v["spread"], 100 * v["relative_error"], un, v["F_parity"], v["F_plain"], v["error_without_noise_rms"], v["rms_v_minus_c"], v["largest_v_minus_c"], v["lowest_right"]))
    for K, v in r["held"].items():
        line(K, v, "sign, strips held", "steps")
    if tb[1]["v"]:
        r["two_bits"] = table(tb, "thirds of a step")
        sm, la = rows_err(small), rows_err(large)
        s16 = 3 * math.sqrt(16) * math.sqrt(2) * math.sqrt((sm[0] ** 2 + la[0] ** 2) / 2)          # spread of a row of 16 in thirds of a step, from the single arms (half of the slots small, half full)
        p = 2 * Q(1 / s16)
        r["two_bits_arms"] = dict(small=sm[0], small_relative_error=sm[1], full=la[0], full_relative_error=la[1], spread_row_16_thirds=s16, relative_error=math.hypot(sm[1] * sm[0] ** 2, la[1] * la[0] ** 2) / (sm[0] ** 2 + la[0] ** 2), F_parity_row_16=1 / s16, wrong_reads_row_16=p, dB_from_wrong_reads=10 * math.log10(16 * 2 / 3 * 5 / (4 * p)))
        for K, v in r["two_bits"].items():
            line(K, v, "two bits, strips held", "thirds")
        print("   two bits: one arm with the small clock %.4f +- %.0f %%, with the full clock %.4f +- %.0f %% steps ; so a row of 16 has %.3f +- %.0f %% thirds: F with parity %.2f, wrong reads %.1e, which alone leave %.0f dB" % (sm[0], 100 * sm[1], la[0], 100 * la[1], s16, 100 * r["two_bits_arms"]["relative_error"], 1 / s16, p, r["two_bits_arms"]["dB_from_wrong_reads"]))
    if op["V"]:
        V, V0, c, n, mV = [np.concatenate([np.asarray(a).ravel() for a in op[k]]) for k in ("V", "V0", "c", "n", "mV")]
        a = (c * V0).sum() / (c ** 2).sum()
        v, v0 = (V / a).real, (V0 / a).real
        s, e0 = rms(v - v0), v0 - c
        r["open"] = dict(reads=int(v.size), scale=float(abs(a)), turned_deg=float(np.degrees(np.angle(a))), wrong_parity=int((parity(v, n) != c).sum()), wrong_plain=int((rnd(v) != c).sum()), wrong_without_noise=int((parity(v0, n) != c).sum()), spread=s, relative_error=1 / math.sqrt(2 * v.size), F_parity=1 / s,
                         error_without_noise_rms=rms(e0), error_without_noise_largest=float(np.abs(e0).max()), rms_v_minus_c=rms(v - c), largest_v_minus_c=float(np.abs(v - c).max()), mV_per_count=float((np.abs(mV) @ np.abs(c)) / (c @ c)), counts=[int(k) for k in c])
        q = r["open"]
        print("   sign, strips open, K = 16: %d reads, scale %.4f turned by %+.1f deg ; wrong with parity %d, plain %d (without noise %d) ; error of the scale without noise rms %.4f, largest %.4f ; spread %.4f +- %.0f %% ; F with parity %.1f ; v - c largest %.3f ; %.3f mV per count on the strip" % (
            q["reads"], q["scale"], q["turned_deg"], q["wrong_parity"], q["wrong_plain"], q["wrong_without_noise"], q["error_without_noise_rms"], q["error_without_noise_largest"], s, 100 * q["relative_error"], q["F_parity"], q["largest_v_minus_c"], q["mV_per_count"]))
json.dump(res, open(os.path.join(HERE, "p2_rows_summary.json"), "w"), indent=1)
print("written p2_rows_summary.json from " + ", ".join(res["files"]))
