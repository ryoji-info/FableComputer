# -*- coding: utf-8 -*-
"""tables_md.py (lane design): markdown tables of predictions8.json for the report.  Usage: python tables_md.py <predictions file>"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "predictions8.json"), encoding="utf-8"))
S = {s["name"]: s for s in P["sets"]}
f = lambda x, n=2: "-" if x is None else ("%.*f" % (n, x))


def e(x):
    return "0" if x < 1e-9 else ("%.1e" % x if x < 0.01 else ("%.2f" % x if x < 10 else "%.0f" % x))


print("| set | program | step | axis, deg | F_plain at K = 1 | 4 | 16 | 32 | 64 | F_parity at K = 16 | 64 |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for typ in ("R-SG", "R-OO", "U", "S-SG", "B2-SG", "B2-OO"):
    for q in ("85", "40"):
        s = S["%s-%s" % (typ, q)]
        for nm, o in s["programs"].items():
            k = {r["K"]: r for r in o["per_K"]}
            g = lambda K, key: f(k[K][key]) if K in k else "-"
            print("| %s | %s | %.4f | %.2f | %s | %s | %s | %s | %s | %s | %s |" % (s["name"], nm, o["step"], o["theta_deg"], g(1, "F_plain"), g(4, "F_plain"), g(16, "F_plain"), g(32, "F_plain"), g(64, "F_plain"), "-" if typ.endswith("OO") else g(16, "F_parity"), "-" if typ.endswith("OO") else g(64, "F_parity")))
print()
print("| set | K | noise scale | size, reads | plain: expected wrong (95 % range), first / second code | parity: first / second |")
print("|---|---|---|---|---|---|")
for typ in ("R-SG", "R-OO", "U", "S-SG", "B2-SG", "B2-OO"):
    for q in ("85", "40"):
        s = S["%s-%s" % (typ, q)]
        a, b = ({r["K"]: r for r in s["programs"][nm]["per_K"]} for nm in ("first", "second"))
        for K in a:
            for ra, rb in zip(a[K]["expected_wrong"], b[K]["expected_wrong"]):
                if max(ra["plain"], rb["plain"], ra.get("parity", 0), rb.get("parity", 0)) < 0.005 and K != 16:
                    continue
                print("| %s | %d | %d | %s, %d | %s (%s) / %s (%s) | %s |" % (s["name"], K, ra["noise_scale"], ra["size"], ra["reads"], e(ra["plain"]), "-" if ra["plain_95"] is None else "%d to %d" % tuple(ra["plain_95"]), e(rb["plain"]), "-" if rb["plain_95"] is None else "%d to %d" % tuple(rb["plain_95"]),
                                                                            "%s / %s" % (e(ra["parity"]), e(rb["parity"])) if "parity" in ra else "-"))
print()
print("| set | program | K | rms of e without noise, steps | with noise | ratio, dB, with noise |")
print("|---|---|---|---|---|---|")
for q in ("85", "40"):
    for nm, o in S["A8-" + q]["programs"].items():
        for r in o["per_K"]:
            print("| A8-%s | %s | %d | %.5f | %.4f | %.2f |" % (q, nm, r["K"], r["rms_e_noise_free"], r["rms_e_with_noise"], r["ratio_dB_with_noise"]))
