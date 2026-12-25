import os; import json
a = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "plan_values.json"), encoding="utf-8"))
x = a["added_2026_12_23"]
print({k: v for k, v in x.items() if k not in ("noise_sizes_rule_B",)})
print({k: a[k] for k in ("contact_ohm_um", "contact_noise_rows_no_drift", "contact_noise_rows_drift", "test_pairs")})
sets = [("N", R, 0, "B", 5) for R in (20, 57.2, 100, 150, 200)] + [("N", 65, .5, "B", 5), ("N", 150, .26, "B", 5), ("D", 57.2, 0, "B", 5), ("D", 150, 0, "B", 5), ("D", 65, .5, "B", 5)]
A = [("N", 57.2, 0, "A", 5), ("N", 100, 0, "A", 5)]
t1 = sum(18 * s[4] for s in sets + A) + 18 * 3; t2 = sum(18 * s[4] for s in sets) + sum(16 * s[4] for s in A) + 18 * 3
te = len(sets) * 2 * 64 * 2
print("tuning first", t1, "second", t2, "| test with a contact", te, "| without: first", 2 * 2 * (20 + 10 + 32 + 32), "second", 2 * 2 * (64 + 64 + 32 + 32), "| 4b at most", te, "| noisy with a contact", 16 * 5 * (len(sets) + 2) + 2 * te)