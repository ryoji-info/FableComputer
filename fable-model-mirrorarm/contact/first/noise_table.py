# -*- coding: utf-8 -*-
"""Rule B of PLAN.md for the first code: builds the table of rows_first.py from sigma_T(R) of the reference and k(R) of step 2.
    A_n(R) = A_n(0) x [sigma_T(R) / sigma_T(0)] x [k(0) / k(R)],      A_n(0) = 0.0038,   k(R): mean square over both bit states
usage: noise_table.py <sigma.json> <table.json> [smoothed]
sigma.json: {"sigma_T": {"0": ..., "20": ..., "57.2": ..., "100": ..., "150": ...}}   (any unit; only the ratios are used; mean square over both bit states)
k as measured in step 2 on 8 rows (rest_first.json) is the default, as the plan says.  With the word "smoothed" the table takes k with the chance of the seeds taken out
(rest_check.json, see check_rest.py).  Both are printed."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
if len(sys.argv) not in (3, 4) or sys.argv[3:] not in ([], ["smoothed"]):
    sys.exit(__doc__)
s = {float(k): float(v) for k, v in rd(sys.argv[1])["sigma_T"].items()}; sm = len(sys.argv) == 4
V = rd(HERE, "..", "common", "plan_values.json"); A0 = V["noise_size_part_vi"]["first"]; An = {}
k = {float(x["contact"]): x["k0_over_k"] for x in rd(HERE, "rest_first.json")["k_both_states"]}; q = {float(x["contact"]): x["k0_over_k_smoothed"] for x in rd(HERE, "rest_check.json")["both_states"]}
print("| contact | sigma_T(R)/sigma_T(0) | k(0)/k(R) measured | smoothed | A_n(R) with the measured k | with the smoothed k |")
for R in sorted({float(x) for x in V["contact_noise_rows_no_drift"] + V["contact_noise_rows_drift"]}):
    a = [A0 * s[R] / s[0.0] * f[R] for f in (k, q)]; An["%g" % R] = a[sm]
    print("| %g | %.4f | %.4f | %.4f | %.5f | %.5f |" % (R, s[R] / s[0.0], k[R], q[R], *a))
json.dump(dict(what="noise sizes of rule B for rows_first.py, k %s" % ("smoothed" if sm else "measured"), A_n=An), open(sys.argv[2], "w"), indent=1); print("written:", sys.argv[2])
