# -*- coding: utf-8 -*-
"""Which row files there are, and which engine made them (for ROWS8.md, Section 1) -> logs\\files8.md"""
import glob, json, os, re
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = {}; n = 0
def runs(x):
    x = sorted(x); out = []
    for v in x:
        if out and v == out[-1][1] + 1:
            out[-1][1] = v
        else:
            out.append([v, v])
    return ", ".join("%d" % a if a == b else "%d to %d" % (a, b) for a, b in out)
for f in sorted(glob.glob(os.path.join(TOP, "rows", "*_g[0-9][0-9].json"))):
    s, part, g = re.match(r"(.+)_(tune0|tune1|test1|test2|twin1)_g(\d\d)\.json", os.path.basename(f)).groups(); d = json.load(open(f, encoding="utf-8")); e = d["engine"]; k = (e["device"], d["runs"][0]["precision"]); T.setdefault((s, part), {}).setdefault(k, []).append(int(g)); n += len(d["rows"]); assert d["set"] == s and d["part"] == part and d["group"] == int(g) and len(d["rows"]) == 32
order = ["R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "U-85", "U-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40", "A8-85", "A8-40"]; P = ["| set | part | groups made on the processor (precision) | groups made on the card in double precision | in single precision |", "|---|---|---|---|---|"]
for s in order:
    for part in ("tune0", "tune1", "test1", "test2", "twin1"):
        x = T.get((s, part))
        if x:
            c = lambda *k: runs(x[k]) if k in x else "-"; pr = "; ".join("%s (%s)" % (runs(v), {"f8": "double", "f4": "single"}[k[1]]) for k, v in x.items() if k[0] == "processor") or "-"; P.append("| %s | `%s` | %s | %s | %s |" % (s, part, pr, c("card", "f8"), c("card", "f4")))
P.append("\n%d files, %d arm rows." % (sum(len(v) for x in T.values() for v in x.values()), n)); t = "\n".join(P); open(os.path.join(TOP, "logs", "files8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)