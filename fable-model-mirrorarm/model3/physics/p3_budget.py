# -*- coding: utf-8 -*-
"""P3 (physics check of round 3, second subagent): all errors of one read together, for 3, 4 and 8 levels (2, 3 and 7 arms A85S as to be built, hot, 2.5 ps of cooling).  Arithmetic on stored results.
Everything in units of the margin (half of the step between two levels).
 random parts (added as squares):
   arms       thermal noise of the hot arms (p2_numbers.json, F_arms_hot)
   receiver   mixer and amplifier behind both strips, 70 GHz (p2_numbers.json), with the smaller step of a strip that is not held (p2_float_*.json): "published" = mixer with 9.25 dB loss, "ideal multiplier" = 2/pi of the wave
   decision   comparators with thresholds between the levels, with the error of source 2 (4.0 effective of 5 bits), without its own steps (p3_converter.out): 1/10.7, 1/8.0, 1/4.0
   jitter     between arms and reference, assumed 0 or 5 fs rms : 2 pi 1 THz x jitter x n x (common part across the axis) / margin
 parts that do not change from read to read (taken off the margin):
   heat       the cooling time has changed by a tenth since the setting (p3_drift2.json, runs)
   clock      the clock's size has changed by 3 % since the setting (the same)
   line       one clock line for all arms, 10 ohm per half, metal 50 nm, fed at the middle (p4_line.json)
 F = what is left of the margin / root of the sum of the squares ; wrong decisions per read erfc(F/sqrt 2) (both sides).
usage: python p3_budget.py     printed: p3_budget.out ; written: p3_budget.json"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(HERE, f + ".json")))
num, rd, dr, ln = L("p2_numbers"), L("p3_reader"), L("p3_drift2"), L("p4_line")["rows"]
er = lambda f: math.erfc(f / math.sqrt(2))
dec = {2: 1 / 10.7, 3: 1 / 8.0, 7: 1 / 4.0}
# the strip is not held: its voltage acts back on the arms and makes the step smaller (p2_float_*.json, step over the step without this action).  The factor depends only on the load per arm (load / number of arms); interpolated in it.
RAT = {}
for tau_, f_ in ((0.85, "p2_float_85"), (0.40, "p2_float_40")):
    if os.path.exists(os.path.join(HERE, f_ + ".json")):
        RAT[tau_] = sorted((r["load_fF"] / r["n"], r["step_ratio"]) for r in L(f_)["summary"])


def ratio(tau, n, CL):
    if tau not in RAT:
        return 1.0
    x, a = CL / n, RAT[tau]
    for (x0, y0), (x1, y1) in zip(a[:-1], a[1:]):
        if x0 - 1e-12 <= x <= x1 + 1e-12:
            return y0 + (y1 - y0) * ((x - x0) / (x1 - x0) if x1 > x0 else 0.0)
    raise ValueError(x)


print("step of the strip that is not held, over the step without its action on the arms: " + " ; ".join("%.2f ps: " % t_ + ", ".join("%d arms %.1f fF %.3f" % (n_, c_, ratio(t_, n_, c_)) for n_ in (2, 3, 7) for c_ in (0.2, 0.5)) for t_ in sorted(RAT, reverse=True)))

out = []
for tau in (0.85, 0.40):
    ps = "%.2f" % tau
    arm = [k for k in rd[ps] if "A85S" in k][0]
    dk = [k for k in dr[ps] if "A85S" in k][0]
    A0 = {0.85: 0.260, 0.40: 0.375}[tau]
    print("=== %s ps" % ps)
    for n in (2, 3, 7):
        p = rd[ps][arm]["%d" % n]["plain"]
        # jitter: sigma(phase) x across / margin ; p["jitter_fs_rms_for_7"] is the jitter that alone gives 7
        jf = lambda fs: fs / p["jitter_fs_rms_for_7"] / 7
        q = {k: v["%d" % n] for k, v in dr[ps][dk].items() if k.startswith("run:")}
        heat = max(1 - q["run: cooling %.2f ps, clock x 1.000" % tc]["plain_left"] for tc in (2.25, 2.75))
        clock = max(1 - q["run: cooling 2.50 ps, clock x %.3f" % f]["plain_left"] for f in (0.97, 1.03))
        line = 1 - [r for r in ln if r["friction_ps"] == tau and r["arms"] == n and r["other_arms_on_the_line"] == 0 and r["source_ohm_per_half"] == 10 and r["metal_nm"] == 50][0]["margin_left"]
        for CL in (0.2, 0.5):
            e = [r for r in num if r.get("tau") == tau and r.get("n") == n and r.get("load_fF") == CL][0]
            s = "  %d arms, %d levels, %.1f fF: margin %.1f mV on one strip ; arms 1/%.1f |" % (n, n + 1, CL, e["margin_mV"] * ratio(tau, n, CL), e["F_arms_hot"])
            for nm, key in (("published", "schottky"), ("ideal multiplier", "ideal")):
                fr = e["F_both_strips_" + key]
                rec = math.sqrt(1 / fr ** 2 - 1 / e["F_arms_hot"] ** 2) / ratio(tau, n, CL)
                for fs in (0.0, 5.0):
                    rms0 = math.sqrt(1 / e["F_arms_hot"] ** 2 + rec ** 2 + dec[n] ** 2 + jf(fs) ** 2)
                    F0 = 1 / rms0
                    left = 1 - heat - clock - line
                    F1 = left / rms0
                    out.append(dict(friction_ps=tau, arms=n, load_fF=CL, receiver=nm, jitter_fs=fs, share_arms=1 / e["F_arms_hot"], share_receiver=rec, share_decision=dec[n], share_jitter=jf(fs), heat=heat, clock=clock, line=line, F_settings_exact=F0, wrong_settings_exact=er(F0), margin_left=left, F_settings_off=F1, wrong_settings_off=er(max(F1, 0))))
                    if fs == 0 or nm == "published":
                        s += " %s, %.0f fs: receiver 1/%.1f, F %.1f (%.0e) with exact settings, %.1f (%.0e) with settings that are off |" % (nm, fs, 1 / rec, F0, er(F0), F1, er(max(F1, 0)))
            print(s)
        print("     decision 1/%.1f ; jitter of 5 fs 1/%.1f ; off: heat %.2f, clock %.2f, line %.2f, left %.2f of the margin" % (1 / dec[n], 1 / jf(5.0), heat, clock, line, 1 - heat - clock - line))
# the same for pairs: every arm has a partner on the same strip with exchanged clock halves and the opposite bit (p3_constant.json, form "pairs"): the step doubles, the common part, the clock's own share and the slow step cancel.
# On each clock line a pair always has one arm at bit 0 and one at bit 1, so its load does not change with the bits: line = 0.  Heat and clock: "exchanged" of p3_drift2.json.
con = L("p3_constant")
# step of pairs under a strip that is not held, over the step without its action: from the runs of pairs where they exist (p2_pairs_*.json), else from the plain arms' table at the same load per arm
PR = {}
for tau_, f_ in ((0.85, "p2_pairs_85"), (0.40, "p2_pairs_40")):
    if os.path.exists(os.path.join(HERE, f_ + ".json")):
        for r_ in L(f_)["summary"]:
            PR[tau_, r_["pairs"], r_["load_fF"]] = r_["step_ratio"]
            print("pairs, %.2f ps, %d pairs, %.1f fF: factor from the run %.3f, from the plain arms' table %.3f" % (tau_, r_["pairs"], r_["load_fF"], r_["step_ratio"], ratio(tau_, 2 * r_["pairs"], r_["load_fF"])))
pratio = lambda tau, n, CL: PR.get((tau, n, CL), ratio(tau, 2 * n, CL))
print("=== pairs (twice the arms, twice the clock power and S gates)")
for tau in (0.85, 0.40):
    ps = "%.2f" % tau
    dk = [k for k in dr[ps] if "A85S" in k][0]
    for n in (2, 3, 7):
        q = {k: v["%d" % n] for k, v in dr[ps][dk].items() if k.startswith("run:")}
        heat = max(1 - q["run: cooling %.2f ps, clock x 1.000" % tc]["exchanged_left"] for tc in (2.25, 2.75))
        clock = max(1 - q["run: cooling 2.50 ps, clock x %.3f" % f]["exchanged_left"] for f in (0.97, 1.03))
        e = [r for r in con if r["tau"] == tau and r["n"] == n and r["form"] == "pairs"][0]
        s = "  %s ps, %d pairs, %d levels:" % (ps, n, n + 1)
        for CL in ("0.2", "0.5"):
            fr, fa = e["strip"][CL + "_fF"]["F_all"], e["F_arms_hot"]
            fr = 1 / math.sqrt(1 / fa ** 2 + (1 / fr ** 2 - 1 / fa ** 2) / pratio(tau, n, float(CL)) ** 2)
            F0 = 1 / math.sqrt(1 / fr ** 2 + dec[n] ** 2)
            left = 1 - max(heat, 0) - max(clock, 0)
            out.append(dict(friction_ps=tau, pairs=n, load_fF=float(CL), receiver="published", jitter_fs=0.0, form="pairs", heat=heat, clock=clock, line=0.0, F_settings_exact=F0, wrong_settings_exact=er(F0), margin_left=left, F_settings_off=left * F0, wrong_settings_off=er(left * F0)))
            s += " %s fF: arms and published receiver %.1f, with comparators F %.1f (%.0e) with exact settings, %.1f (%.0e) with settings that are off |" % (CL, fr, F0, er(F0), left * F0, er(left * F0))
        print(s + " off: heat %.3f, clock %.3f" % (heat, clock))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "p3_budget.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
