# -*- coding: utf-8 -*-
"""recount3_second_corrected.json: the frozen recount with two corrections, made AFTER the comparison (so it is not blind).  The frozen file stays as it is and is the one that counts as the recount.
  1. "g" of the uncorrected cases of Q2 and Q3 is [1, 1] (PLAN3.md 2.4: "Uncorrected: g_i = 1"); the frozen file repeats the gain of the corrected case.
  2. "F" and "F_min" of loop rows without noise are empty: they are a margin over a rounding error.
No count, threshold, margin, spread or read is touched: this is checked here."""
import copy, json, os, time

import reader3 as R

src, dst = os.path.join(R.HERE, "recount3_second.json"), os.path.join(R.HERE, "recount3_second_corrected.json")
h = R.sha(src)
assert h == "ee913805c494d60aceeeabad46624bfbe633e3988328c3276e3c6f2b5f064d2a"
a = json.load(open(src, encoding="utf-8"))
b = copy.deepcopy(a)
n1 = n2 = 0
for q in b["analogue"]["Q2"] + b["analogue"]["Q3"]:
    if q["variant"] == "uncorrected":
        n1 += q["g"] != [1.0, 1.0]
        q["g"] = [1.0, 1.0]
for s in b["sets"]:
    for t in s.get("tests_without_noise", []):
        t["F"] = t["F_min"] = None
        n2 += 1
b["corrections"] = dict(of="recount3_second.json", sha256_of_the_frozen_file=h, time=time.strftime("%Y-%m-%d %H:%M:%S"), after_the_comparison=True, what=["g of the uncorrected cases of Q2 and Q3 set to [1, 1]: %d entries" % n1, "F and F_min of the loop rows without noise emptied: %d entries" % n2])


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, p + "." + k)
    elif isinstance(x, list):
        yield p + "#", len(x)
        for i, v in enumerate(x):
            yield from leaves(v, "%s[%d]" % (p, i))
    else:
        yield p, x


A, B = dict(leaves(a)), dict(leaves(b))
ch = sorted(k for k in set(A) | set(B) if A.get(k, "-") != B.get(k, "-") and not k.startswith(".corrections"))
ok = all((".g[" in k) or (".tests_without_noise[" in k and (".F" in k)) for k in ch)
assert ok, [k for k in ch if not ((".g[" in k) or (".tests_without_noise[" in k and (".F" in k)))][:5]
json.dump(b, open(dst, "w", encoding="utf-8"), indent=1, allow_nan=False)
print(time.strftime("%Y-%m-%d %H:%M:%S"), "corrected copy written; entries changed:", len(ch), "(only g of uncorrected cases and F of loop rows without noise); SHA-256", R.sha(dst), "; frozen file still", R.sha(src) == h)
