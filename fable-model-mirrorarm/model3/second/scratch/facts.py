# numbers for the text of the report, from result3_second.json and the row files
import json, math, os, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
import drive4 as D
r = json.load(open(os.path.join(ROOT, "result3_second.json"))); S = r["sets"]
for sc in (1, 2):
    t = [(s["name"], x) for s in S for x in s["tests"] if x["noise_scale"] == sc]; print("scale", sc, ": counted slots", sum(x["slots_read"] for _, x in t), "of", sum(x["slots_planned"] for _, x in t), "; wrong levels", sum(x["wrong_level"] for _, x in t), "; wrong outputs", sum(sum(x["wrong"].values()) for _, x in t), "; rows lost", sum(x["rows_lost"] for _, x in t), "; smallest F %.2f in %s" % min((x["F_min"], n) for n, x in t), "; lowest right %.3f in %s" % min((x["lowest_right"], n) for n, x in t), "; largest speed %.4f, lowest density %.4f" % (max(x["speed_with_noise"] for _, x in t), min(x["density_min_with_noise"] for _, x in t)))
    print("   wrong AND/OR", sum(x.get("wrong_AND", 0) + x.get("wrong_OR", 0) for _, x in t), "first slots", sum(x["first_slots_after_a_change"]["slots"] for _, x in t if "wrong_AND" in x), "wrong", sum(x["first_slots_after_a_change"]["wrong"] for _, x in t if "wrong_AND" in x))
R = D.stored(); c = Counter((k[0], k[1] if k[1] in ("tune", "reference") else "test") for k in R); print("arm rows:", sum(v for k, v in c.items() if k[0] != "ref"), "+ reference", c[("ref", "reference")], dict(c)); print("rows lost of all:", sum(bool(x["lost"]) for x in R.values()), "| lowest density at scale 1, tuning rows included: %.4f" % min(x["density_min"] for x in R.values() if x["noise_scale"] == 1))
for f in (0.85, 0.40):
    print(f, "ps, n arms: smallest margin, F of random test rows at scale 1, F x sqrt(n), F at scale 2:", [(s["name"], len(s["arms"]), "%.4f" % min(s["margins"]), "%.2f" % x["F_min"], "%.1f" % (x["F_min"] * math.sqrt(len(s["arms"]))), "%.2f" % y["F_min"]) for s in S if s["friction_ps"] == f for x in s["tests"] for y in s["tests"] if x["kind"] == y["kind"] == "random" and x["noise_scale"] == 1 and y["noise_scale"] == 2])
for s in S:
    if s.get("clocks"):
        for c in s["clocks"]:
            print(s["name"], c["clock"], "margin A2 %.4f, 1.1 %.4f, F %.2f, speed %.4f at %s, density %.4f at %s" % (min(c["margins"]), min(c["rule_1_1"]["margins"]), c["F_min"], c["speed_noise_free"], c["largest_speed_at"], c["density_min_noise_free"], c["lowest_density_at"]))
low = sorted((x["density_min"], k) for k, x in R.items() if x["noise_scale"] == 2)[:5]; print("lowest densities at scale 2:", [("%.4f" % a, k[0], k[1], k[4], k[5], R[k]["seed"], R[k].get("density_min_at")) for a, k in low])
print("sets inside the bounds:", {s["name"]: s["occurred_levels_inside_bounds"] and all(c["occurred_levels_inside_bounds"] for c in s.get("clocks", [])) for s in S}); print("works:", {s["name"]: s["works"] for s in S}); print("reference rows against tuning rows:", {s["name"]: s.get("reference_rows_against_tuning_rows") for s in S}); print("levels missing in the noise-free tuning groups:", {s["name"]: [o["level"] for o in s["levels_noise_free"] if not o["slots"]] for s in S})
print("wrong level without noise at the bits of the test rows:", sum(t.get("wrong_level_without_noise", 0) for s in S for t in s["tests"]), "| single arms:", {s["name"]: [round(v, 4) for v in (s["single_arm_outputs"]["size0"], s["single_arm_outputs"]["size1"], s["single_arm_outputs"]["angle_deg"], s["single_arm_outputs"]["difference"])] for s in S if "single_arm_outputs" in s})
