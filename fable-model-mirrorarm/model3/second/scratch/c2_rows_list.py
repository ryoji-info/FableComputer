# -*- coding: utf-8 -*-
"""List of the row files of part 2 for c2_ROWS3.md, section 4: file, what it holds, number of arm rows, slots, SHA-256.  No result is in it (a blind recount reads it).   c2_rows_list.py          -> logs\\c2_rows_list.md
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import collections
import glob
import hashlib
import json
import os
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = ["| file | arm rows | slots | what (kind or case, noise scale, s_stage: arm rows) | finished | SHA-256 |", "|---|---|---|---|---|---|"]; total = 0
for f in sorted(glob.glob(os.path.join(HERE, "rows", "c2_*.json"))):
    d = json.load(open(f, encoding="utf-8")); b = os.path.basename(f)
    if "rows" not in d or not isinstance(d["rows"], list) or b.startswith("c2_choice"):
        out.append("| `rows\\%s` | - | - | frozen thresholds (section 1; they hold results) | - | `%s` |" % (b, hashlib.sha256(open(f, "rb").read()).hexdigest())); continue
    n = collections.OrderedDict()
    for r in d["rows"]:
        if r["set"][0] == "Q":
            k = ("w = %.1f, sign_B %+d, %s" % (r["w"], r["sign_B"], r["variant"]) if "w" in r else "one arm") + ", scale %d" % r["noise_scale"]
        elif r["set"] in ("table", "zero"):
            k = "%s, %.2f ps" % (r["arm_type"], r["friction_ps"])
        else:
            k = "%s, scale %d%s" % (r["kind"], r["noise_scale"], "" if r.get("s_stage") is None else ", s_stage %d" % r["s_stage"])
        n[k] = n.get(k, 0) + 1
    total += len(d["rows"]); out.append("| `rows\\%s` | %d | %s | %s | %s | `%s` |" % (b, len(d["rows"]), "/".join(str(x) for x in sorted({len(r["lam"]) for r in d["rows"]})), "; ".join("%s: %d" % x for x in n.items()), d["finished"][11:], hashlib.sha256(open(f, "rb").read()).hexdigest()))
out.append("\n%d arm rows in all (list made %s)." % (total, time.strftime("%d December %Y, %H:%M:%S JST"))); open(os.path.join(HERE, "logs", "c2_rows_list.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("\n".join(out[-3:]))