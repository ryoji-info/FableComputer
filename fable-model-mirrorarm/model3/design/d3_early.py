# -*- coding: utf-8 -*-
"""d3_early.py (lane C, round 3): a first set of predictions from noise-free runs (200 cells per half) and the linear noise only, stored early in case this subagent is cut off.  predictions3.json (from rows with noise) replaces it."""
import hashlib, json, math, os, time
H = os.path.dirname(os.path.abspath(__file__))
J = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8"))
s, a = J("strip_choice.json"), J("analogue_reference.json")
Q = lambda x: 0.5 * math.erfc(x / math.sqrt(2))
sets = []
for ps, tag, clk in (("0.85", "85", 0.185), ("0.40", "40", 0.255)):
    x = s["against_A85"][ps]["A85"]
    one = x["noise_read_1um"] / math.sqrt(0.686)
    for name, n in (("C0", 2), ("HS", 2), ("G3", 3), ("G7", 7), ("ACC", 2), ("SER", 3)):
        st = name == "HS"
        m = s[ps]["expected"]["margin"] if st else x["margin"]
        sp = (s[ps]["expected"]["noise_read_1um"] / math.sqrt(0.686) if st else one) * math.sqrt(n)
        rec = dict(name=name + "-" + tag, arms=n, clock=s[ps]["nominal_clock"] if st else clk, smallest_margin=m, spread_scale_1=round(sp, 5), F_scale_1=round(m / sp, 1), F_scale_2=round(m / sp / 2, 1), wrong_expected_scale_1=float("%.1g" % (1024 * 2 * Q(m / sp))), wrong_expected_scale_2=float("%.1g" % (1024 * 2 * Q(m / sp / 2))))
        if name in ("ACC", "SER"):
            rec["F_with_s_stage_1"] = dict(scale_1=round(m / sp / math.sqrt(2), 1), scale_2=round(m / sp / math.sqrt(5), 1))
            rec["wrong_updates_expected"] = 0
        sets.append(rec)
        print(rec)
an = [{k: c[k] for k in ("set", "friction_ps", "w", "sign_B", "variant", "wrong_points_without_noise", "points_counted", "expected_wrong_reads")} for c in a["cases"]]
out = dict(status="EARLY", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", made_by="design (lane C)", what="first predictions from noise-free runs on 200 cells per half and the linear noise at rest; predictions3.json with rows of noise replaces them", sets=sets, analogue=an, Q1=a["Q1"])
p = os.path.join(H, "predictions3_early.json")
assert not os.path.exists(p)
json.dump(out, open(p, "w", encoding="utf-8"), indent=1, allow_nan=False)
print("sha256", hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
