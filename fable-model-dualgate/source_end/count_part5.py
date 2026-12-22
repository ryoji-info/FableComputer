# -*- coding: utf-8 -*-
"""The first count: every half-adder result read with Part V's own readers, unchanged (../ha/ha_tab.py, ../va/va_tab.py), and compared number by number
with the second count (recount.json, written by recount.py from the read rules alone).
usage: count_part5.py            (run recount.py first)   -> count_part5.json and one line per difference
The second code's reader writes its axis files and tables beside itself and beside the results, so it is run in a temporary folder on copies of them."""
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ha_tab", os.path.join(os.path.dirname(HERE), "ha", "ha_tab.py"))
T = importlib.util.module_from_spec(spec); spec.loader.exec_module(T)
NOISE = {"none": 0, "thermal 0.0038": 1, "twice thermal 0.0076": 2}
NAMES2 = {"CARRY gate": "AND", "CARRY f1": "c2", "CARRY f2": "c3", "OR gate": "OR", "SUM gate": "XOR", "SUM f1": "s3", "SUM f2": "s4"}
out = {}
for form in ("density", "pressure", "both_end"):
    T.RES = os.path.join(HERE, "out", "first", form)
    names = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(T.RES, "*_f0*.json")) if "ha1" in f or "scan" in f)
    for r in T.ha1(names):
        out["%s/first/%s/%d" % (form, r["job"], NOISE[r["noise"]])] = dict(
            rows=r["seeds"], slots=r["n"], umax=r["umax"], dead=r["dead"], unit=r["L1"], axis=r["theta1"],
            wrong={"CARRY gate": r["carry_gate"], "CARRY f1": r["carry_f1"], "CARRY f2": r["carry_f2"], "OR gate": r["or_gate"], "SUM gate": r["sum_gate"], "SUM f1": r["sum_f1"], "SUM f2": r["sum_f2"]},
            lowest={"CARRY gate": r["lows"]["CARRY gate"], "CARRY f2": r["lows"]["CARRY after 2 f"], "OR gate": r["lows"]["OR gate"], "SUM gate": r["lows"]["SUM gate"], "SUM f2": r["lows"]["SUM after 2 f"]})
    tmp = tempfile.TemporaryDirectory(); D = tmp.name
    for f in glob.glob(os.path.join(HERE, "out", "second", form, "va_circ_A_*.json")):
        shutil.copy(f, D)
    shutil.copy(os.path.join(os.path.dirname(HERE), "va", "va_tab.py"), D)
    files = [f for f in sorted(glob.glob(os.path.join(D, "va_circ_A_*.json")), key=lambda f: (os.path.basename(f)[8:12] != "A_n0", f)) if not f.endswith("_tab.json")]
    for f in files:
        p = subprocess.run([sys.executable, "-B", "va_tab.py", f], cwd=D, capture_output=True, text=True, encoding="utf-8", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if p.returncode:
            print("reader failed:", f, p.stderr[-400:]); continue
        tab = json.load(open(f[:-5] + "_tab.json"))
        tab = tab.get("circuits", tab) if isinstance(tab, dict) else tab
        tag = os.path.basename(f)[8:-5]
        for o in (tab.values() if isinstance(tab, dict) else tab):
            if not isinstance(o, dict) or o.get("kind") != "HA":
                continue
            g = out.setdefault("%s/second/%s/%d" % (form, tag, round(o["noise"] / 0.00384)), dict(rows=0, slots=0, umax=0.0, dead=0, unit=o["L1"], axis=o["phi_deg"], wrong={k: 0 for k in NAMES2}, lowest={}))
            g["rows"] += 1; g["slots"] += o["cells"]["AND"]["n"]; g["umax"] = max(g["umax"], o["umax"]); g["dead"] += int(o["bad"])
            for k, c in NAMES2.items():
                g["wrong"][k] += o["cells"][c]["wrong"]
    tmp.cleanup()
json.dump(out, open(os.path.join(HERE, "count_part5.json"), "w", newline="\n"), indent=1)
second = {}
for r in json.load(open(os.path.join(HERE, "recount.json"))):
    for nA, t in r["noise"].items():
        if r["form"] in ("density", "pressure", "both_end"):
            second["%s/%s/%s/%s" % (r["form"], r["code"], r["job"], nA)] = (r, t)
diff = 0; numbers = 0
for k in sorted(set(out) | set(second)):
    if k not in out or k not in second:
        print("only in one count:", k); diff += 1; continue
    a, (r, t) = out[k], second[k]
    pairs = [("rows", a["rows"], t["rows"]), ("slots", a["slots"], t["slots"]), ("dead", a["dead"], t["dead"]), ("umax", a["umax"], t["umax"]), ("unit", a["unit"], r["unit"]), ("axis", a["axis"], r["axis_deg"])]
    pairs += [("wrong " + q, v, t["wrong"][q]) for q, v in a["wrong"].items()] + [("lowest " + q, v, t["lowest"][q]) for q, v in a["lowest"].items()]
    for q, x, y in pairs:
        numbers += 1
        if y is None or abs(x - y) > 1e-9:
            print("DIFFERENT", k, q, x, y); diff += 1
print("%d cases, %d numbers compared, %d differences" % (len(out), numbers, diff))
