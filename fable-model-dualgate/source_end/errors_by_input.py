# -*- coding: utf-8 -*-
"""Where do the wrong SUMs fall?  The count of Part V, Section 5.6, for the forms of the source end, made twice:
  A  from recount.json (recount.py: own reading of the read rules, standard library only)
  B  from the result files with numpy; axis and unit from Part V's own readers (count_part5.json; for the stored rows the reader runs here)
Part V counted the five large batches of the full half adder on 2/2/2 in the first code: 440 wrong SUM outputs at the gate and after each follower, 326 with inputs
(0, 0), 111 with (1, 1) and 3 with unequal inputs, these at 0.85 times the onset with twice thermal noise.
usage: errors_by_input.py        writes errors_by_input.json"""
import importlib.util
import json
import os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(H)
FIVE = ["r11_ha1_x0.85_f0_s64", "r11_ha1_x0.95_f0_s64", "r11_ha1_x1.05_f0_s64", "r11_ha1long_x0.95_f0", "r11_ha1_x0.95_f0_MC159_s16"]
spec = importlib.util.spec_from_file_location("ha_tab", os.path.join(PACK, "ha", "ha_tab.py")); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
REC = {(r["form"], r["code"], r["job"]): r for r in json.load(open(os.path.join(H, "recount.json")))}
CNT = json.load(open(os.path.join(H, "count_part5.json")))
res = {}; differ = 0; numbers = 0
for form in ("as stored", "density", "pressure"):
    total = {}; missing = []
    for job in FIVE:
        r = REC.get((form, "first", job))
        if r is None:
            missing.append(job); continue
        if form == "as stored":
            T.RES = os.path.join(PACK, "ha", "r11_out"); q = T.ha1([job])[0]; th, unit = q["theta1"], q["L1"]; fn = os.path.join(T.RES, job + ".json")
        else:
            q = CNT["%s/first/%s/1" % (form, job)]; th, unit = q["axis"], q["unit"]; fn = os.path.join(H, "out", "first", form, job + ".json")
        mine = {1: {}, 2: {}}
        for run in json.load(open(fn))["runs"]:
            nA = int(round(run["noiseA"] / 0.0038))
            if nA == 0:
                continue
            s = np.array(run["sets"]) > 0; want = s[:, 0] != s[:, 1]
            for c in (7, 10, 11):
                z = ((np.array(run["Zre"][c]) + 1j * np.array(run["Zim"][c])) * np.exp(-1j * np.radians(th)) / unit).real
                bad = ~(np.where(want, z, -z) > 0)
                for a, b in s[bad]:
                    k = "%d%d" % (a, b); mine[nA][k] = mine[nA].get(k, 0) + 1
        for nA in (1, 2):
            theirs = r["noise"][str(nA)]["wrong_by_input"]
            for k in ("00", "01", "10", "11"):
                numbers += 1; differ += theirs.get(k, 0) != mine[nA].get(k, 0)
                if mine[nA].get(k, 0):
                    total.setdefault("equal " + k if k in ("00", "11") else "unequal", {}).setdefault("%s, %s" % (job, "thermal" if nA == 1 else "twice thermal"), 0)
                    total["equal " + k if k in ("00", "11") else "unequal"]["%s, %s" % (job, "thermal" if nA == 1 else "twice thermal")] += mine[nA][k]
    n = {k: sum(v.values()) for k, v in total.items()}
    res[form] = dict(wrong=sum(n.values()), by_input=n, unequal_where=total.get("unequal", {}), missing=missing)
    print("%-9s wrong SUM outputs in %d of the five large batches: %d | %s | unequal inputs: %s%s" % (form, 5 - len(missing), sum(n.values()), n, total.get("unequal", {}), " | NOT IN YET: " + ", ".join(missing) if missing else ""))
json.dump(res, open(os.path.join(H, "errors_by_input.json"), "w", newline="\n"), indent=1)
print("%d numbers counted in both ways, %d differ" % (numbers, differ))
