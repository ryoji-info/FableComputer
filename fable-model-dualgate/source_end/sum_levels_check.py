# -*- coding: utf-8 -*-
"""Second, separately written count of the numbers of sum_levels.py: axis and unit from Part V's own readers (count_part5.json; for the stored rows the readers are
run here), levels taken with numpy straight from the result files.  Prints the largest difference from sum_levels.log."""
import importlib.util
import json
import os
import re
import subprocess
import sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(H)
spec = importlib.util.spec_from_file_location("ha_tab", os.path.join(PACK, "ha", "ha_tab.py")); T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
cnt = json.load(open(os.path.join(H, "count_part5.json")))
CELL1 = dict(g=7, f1=10, f2=11); CELL2 = dict(g="XOR", f1="s3", f2="s4")
got = []
for p, x in (("0.1407", "0.95"), ("0.1259", "0.85")):
    for form in ("as stored", "density", "pressure"):
        lev = {k: [] for k in CELL1}; ne = []
        for job in ["ha1_x%s_f0" % x] + (["ha1x_x0.95_f0_s12"] if x == "0.95" else []) + ["r11_ha1_x%s_f0_s64" % x]:
            if form == "as stored":
                T.RES = os.path.join(PACK, "ha", "r11_out" if job.startswith("r11") else "res"); q = T.ha1([job])[0]; th, unit = q["theta1"], q["L1"]
                fn = os.path.join(T.RES, job + ".json")
            else:
                q = cnt["%s/first/%s/1" % (form, job)]; th, unit = q["axis"], q["unit"]; fn = os.path.join(H, "out", "first", form, job + ".json")
            for r in json.load(open(fn))["runs"]:
                if abs(r["noiseA"] - 0.0038) > 1e-9:
                    continue
                Z = (np.array(r["Zre"]) + 1j * np.array(r["Zim"])) * np.exp(-1j * np.radians(th)) / unit
                s = np.array(r["sets"]); same = s[:, 0] == s[:, 1]
                for k, c in CELL1.items():
                    lev[k] += list(-Z[c].real[same])
                ne += list(Z[11].real[~same])
        got.append((p, form, "first", lev, ne))
        lev = {k: [] for k in CELL2}; ne = []
        D = os.path.join(PACK, "va") if form == "as stored" else os.path.join(H, "out", "second", form)
        for tag in (["A_th_p0.1407_a", "A_th_p0.1407_b"] if p == "0.1407" else ["A_th_p0.1259"]):
            if form == "as stored":
                tab = json.load(open(os.path.join(D, "va_circ_%s_tab.json" % tag))); tab = tab.get("circuits", tab) if isinstance(tab, dict) else tab
                o = [v for v in (tab.values() if isinstance(tab, dict) else tab) if isinstance(v, dict) and v.get("kind") == "HA"][0]; th, unit = o["phi_deg"], o["L1"]
            else:
                q = cnt["%s/second/%s/1" % (form, tag)]; th, unit = q["axis"], q["unit"]
            rows = json.load(open(os.path.join(D, "va_circ_%s.json" % tag)))["rows"]
            for ci in sorted({r["ci"] for r in rows}):
                R = {r["name"]: r for r in rows if r["ci"] == ci}
                if "XOR" not in R:
                    continue
                same = np.array(R["a"]["bits"]) == np.array(R["b"]["bits"])
                z = lambda n: (np.array([complex(*s["zh"]) for s in R[n]["slots"]]) * np.exp(-1j * np.radians(th)) / unit).real
                for k, c in CELL2.items():
                    lev[k] += list(-z(c)[same])
                ne += list(z("s4")[~same])
        got.append((p, form, "second", lev, ne))
log = [l for l in open(os.path.join(H, "sum_levels.log"), encoding="utf-8").read().splitlines() if l.strip() and "lowest SUM" not in l]
worst = 0.0; n = 0
for l, (p, form, code, lev, ne) in zip(log, got):
    assert l.startswith(p) and form in l and " %s " % code in l, l
    a = [float(v) for v in re.findall(r"(-?\d+\.\d+) \+- (\d+\.\d+)", l) for v in v]
    b = [v for k in ("g", "f1", "f2") for v in (np.mean(lev[k]), np.std(lev[k], ddof=1))] + [np.mean(ne), np.std(ne, ddof=1)]
    worst = max(worst, max(abs(x - y) for x, y in zip(a, b))); n += len(b)
    print("%s %-9s %-6s a=b: " % (p, form, code), "  ".join("%.3f +- %.3f (%.2f)" % (np.mean(lev[k]), np.std(lev[k], ddof=1), np.mean(lev[k]) / np.std(lev[k], ddof=1)) for k in ("g", "f1", "f2")), "| slots", len(lev["f2"]))
print("%d numbers compared with sum_levels.log (printed there with two decimals): largest difference %.4f" % (n, worst))
# the lowest SUM after two followers, rows of Table 3, right or wrong: the same numbers once more, from the arrays of this script's own readers
want = {k: v for k, v in json.load(open(os.path.join(H, "sum_levels.json"))).items() if k.startswith("lowest/")}
worst = 0.0
for key, w in want.items():
    _, p, form, code = key.split("/"); x = {"0.1259": "0.85", "0.1407": "0.95", "0.1555": "1.05"}[p]; v = []
    if code == "first":
        for job in ["ha1_x%s_f0" % x] + (["ha1x_x%s_f0_s12" % x] if x != "0.85" else []):
            if form == "as stored":
                T.RES = os.path.join(PACK, "ha", "res"); q = T.ha1([job])[0]; th, unit = q["theta1"], q["L1"]; fn = os.path.join(T.RES, job + ".json")
            else:
                q = cnt["%s/first/%s/1" % (form, job)]; th, unit = q["axis"], q["unit"]; fn = os.path.join(H, "out", "first", form, job + ".json")
            for r in json.load(open(fn))["runs"]:
                if abs(r["noiseA"] - 0.0038) < 1e-9:
                    z = ((np.array(r["Zre"][11]) + 1j * np.array(r["Zim"][11])) * np.exp(-1j * np.radians(th)) / unit).real; s = np.array(r["sets"])
                    v += list(z * np.where(s[:, 0] == s[:, 1], -1, 1))
    else:
        D = os.path.join(PACK, "va") if form == "as stored" else os.path.join(H, "out", "second", form)
        for tag in (["A_th_p0.1407_a", "A_th_p0.1407_b"] if x == "0.95" else ["A_th_p" + p]):
            if form == "as stored":
                tab = json.load(open(os.path.join(D, "va_circ_%s_tab.json" % tag))); tab = tab.get("circuits", tab) if isinstance(tab, dict) else tab
                o = [q for q in (tab.values() if isinstance(tab, dict) else tab) if isinstance(q, dict) and q.get("kind") == "HA"][0]; th, unit = o["phi_deg"], o["L1"]
            else:
                q = cnt["%s/second/%s/1" % (form, tag)]; th, unit = q["axis"], q["unit"]
            rows = json.load(open(os.path.join(D, "va_circ_%s.json" % tag)))["rows"]
            for ci in sorted({r["ci"] for r in rows}):
                R = {r["name"]: r for r in rows if r["ci"] == ci}
                if "XOR" in R:
                    z = (np.array([complex(*s["zh"]) for s in R["s4"]["slots"]]) * np.exp(-1j * np.radians(th)) / unit).real
                    v += list(z * np.where(np.array(R["a"]["bits"]) == np.array(R["b"]["bits"]), -1, 1))
    v = sorted(v); assert len(v) == w["slots"], (key, len(v), w["slots"])
    worst = max([worst, abs(v[0] - w["lowest"])] + [abs(x - y) for x, y in zip(v[1:4], w["next"])])
print("lowest SUM after two followers, %d cases of 4 numbers each: largest difference %.1e" % (len(want), worst))
