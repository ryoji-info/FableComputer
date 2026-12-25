"""Review, test 14: the noise sizes of plan_values.json against common/noise_sizes.json, against rule B worked out from its parts, and the two resistances of the contacts that follow the density."""
import json, math, os
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common")
pv = json.load(open(os.path.join(C, "plan_values.json"), encoding="utf-8")); b = pv["added_2026_12_23"]["noise_sizes_rule_B"]; s = json.load(open(os.path.join(C, "noise_sizes.json"), encoding="utf-8"))["sets"]
print("sets of noise_sizes.json:", list(s)); rms = lambda x, y: math.sqrt((x * x + y * y) / 2); z = s["0"]; w = 0.0; n = 0; stretch = {0: 0.80, 1: 1.40}
print("| set | rule B from its parts | noise_sizes.json | plan_values.json | first / 0.0038 | second / 0.00384 | R for bit 0, bit 1 by R x density^(-a) |")
for k, v in b.items():
    num = lambda t: tuple(float(x) for x in t.split(" law ")); name = ([q for q in s if num(q) == num(k)] or [None])[0]          # "65 law 0.5" here, "65 law 0.50" there
    if name is None:
        print("| %s | not in noise_sizes.json under this name |" % k); continue
    x = s[name]; st, kk = rms(x["sigma_bit0"], x["sigma_bit1"]), rms(x["k_bit0"], x["k_bit1"]); s0, k0 = rms(z["sigma_bit0"], z["sigma_bit1"]), rms(z["k_bit0"], z["k_bit1"]); r = st / s0 * k0 / kk
    R, a = float(k.split()[0]), float(k.split()[2]) if "law" in k else 0.0; rb = [R * stretch[i] ** (-a) for i in (0, 1)]
    print("| %s | %.4f | %.4f | %.4f | %.4f | %.4f | %.2f, %.2f (files: %s, %s) |" % (k, r, x["rule_B_ratio"], v["ratio"], v["first"] / 0.0038, v["second"] / 0.00384, *rb, v.get("R_bit0"), v.get("R_bit1")))
    w = max(w, abs(r / v["ratio"] - 1), abs(v["first"] / 0.0038 / r - 1), abs(v["second"] / 0.00384 / r - 1), *(abs(p - q) / max(q, 1) for p, q in zip(rb, (x["R_bit0"], x["R_bit1"])))); n += 1
print("%d sets; largest relative difference %.1e (rounding of the table: 1e-4)" % (n, w))