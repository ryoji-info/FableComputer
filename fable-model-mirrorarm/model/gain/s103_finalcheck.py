# -*- coding: utf-8 -*-
"""Second sitting: last checks.  (1) gain.json loads and its hashes agree with the files on disk;  (2) numbers that the report quotes for the late runs are taken again from the data files;  (3) the report has exactly ten numbered lines, no placeholder words, all needed sections, and every file it names exists;
(4) the 38 files of the first sitting are unchanged;  (5) no __pycache__ in the folder."""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
G = J("gain.json")
bad = [r["file"] for r in G["files"] if hashlib.sha256(open(os.path.join(HERE, r["file"]), "rb").read()).hexdigest().upper() != r["sha256"]]
print("gain.json: %d keys, %d data files, hashes that differ: %s" % (len(G), len(G["files"]), bad or "none"))

t = open(os.path.join(HERE, "REPORT.md"), encoding="utf-8").read()
a = t.index("## The answer in ten lines")
top = t[a:t.index("\n## ", a + 5)]
print("numbered lines at the top:", re.findall(r"(?m)^(\d+)\. ", top))
print("placeholder words left:", [w for w in ("CHAINTODO", "LOADED", "SEARCH040", "MARKFINE", "RINGSEARCH", "RINGGRID", "RINGLINE", "TODO") if w in t] or "none")
print("sections missing:", [s for s in ("## D0", "## D1", "## D2", "## D3(a)", "## D3(b)", "## D3(c)", "## D4", "## Tests", "## Exact settings", "## Not done", "## Rule breaks", "## Packages", "## Data files") if s not in t] or "none")
tab = t[t.index("## Data files (complete"):]
rows = re.findall(r"\| `([^`]+)` \| ([\d:]+) \| ([0-9A-F]{64}) \|", tab)
print("data table in the report: %d rows, wrong hashes: %s" % (len(rows), [f for f, _, h in rows if hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest().upper() != h] or "none"))
names = set(re.findall(r"`([A-Za-z0-9_.\-]+\.(?:py|log|json|md|sha256))`", t))
print("files named in the report that are not in this folder:", sorted(n for n in names if not os.path.exists(os.path.join(HERE, n))) or "none")

print("\nlate numbers from the data files")
b = J("s93_T_085.json")["best"][0]
print("best chain:", {k: round(b[k]["rate"], 3) for k in b if isinstance(b[k], dict) and "rate" in b[k]}, "lengths", [round(v, 1) for v in b["cand"]["len"]], "zeta", round(b["cand"]["zeta"], 3), "shift", round(b["cand"]["pump"][0][1], 4), "generations", J("s93_T_085.json")["generations"])
print("ring, sharp and smooth:", [(r["wk_nm"], r["cells"], r["scale"], round(r["rate"], 3), round(r["speed"], 3)) for r in J("s100_smoothK_ring.json")])
print("grid study:", [(r["cells"], r["tau_ps"], r["scale"], round(r["rate"], 3)) for r in J("s97_gridstudy.json")])
print("load, finer grids:", [(r["file"][4:8], r["pump_on"], sum(r["cells"]), round(r["gain_no_pump"], 2), round(r["gain"], 2)) for r in J("s99_loadgrid.json")])
print("load, smooth:", [(r["wk_nm"], r["cells"], r["cell"], round(r["without_pump"], 2), round(r["with_pump"], 2)) for r in J("s100_smoothK_load.json")])
print("free, smooth:", [(r["wk_nm"], r["cells"], r["cell"], round(r["without_pump"], 2), round(r["with_pump"], 2)) for r in J("s100_smoothK_free.json")])
R = J("s102_bestchain_40.json")
for tau, s in ((0.85, 0.0), (0.85, 1.0), (0.85, 1.1), (1.0, 1.0)):
    print("row of five, %.2f ps x %.1f: left after three hand-overs %s" % (tau, s, ["%.3f" % (r["along"][3] / r["along"][0]) for r in R if r["tau_ps"] == tau and r["scale"] == s]))

n = d = 0
for line in open(os.path.join(HERE, "sitting2_found.sha256"), encoding="utf-8-sig"):
    m = re.search(r"([0-9A-Fa-f]{64})", line)
    if m:
        rest = line.replace(m.group(1), " ").split()
        f = [os.path.basename(x) for x in rest if os.path.exists(os.path.join(HERE, os.path.basename(x)))]
        n += 1
        if not f or hashlib.sha256(open(os.path.join(HERE, f[-1]), "rb").read()).hexdigest().lower() != m.group(1).lower():
            d += 1
            print("   differs or missing:", line.strip())
print("\nfiles of the first sitting: %d in the list, %d differ" % (n, d))
print("__pycache__:", [r for r, ds, _ in os.walk(HERE) if "__pycache__" in ds] or "none")
