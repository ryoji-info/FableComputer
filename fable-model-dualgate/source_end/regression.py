# -*- coding: utf-8 -*-
"""Regression: the wrappers with the original conditions (form "both") against the results stored with Part V's package.
For every result in out/first/both, out/second/both, out/second/both_gpu and out/second/both_final that Part V also stores: the largest difference of any stored number."""
import glob
import json
import os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
O1, O2 = os.path.join(os.path.dirname(HERE), "ha"), os.path.join(os.path.dirname(HERE), "va")
worst = 0.0
n = 0


def line(what, dz, du, size, extra=""):
    global worst, n
    worst = max(worst, dz, du); n += 1
    print("%-74s largest difference: wave %.1e (largest wave %.3f), speed %.1e%s" % (what, dz, size, du, extra))


for fn in sorted(glob.glob(os.path.join(HERE, "out", "first", "both", "*.json"))):
    name = os.path.basename(fn)
    if name.startswith(("cell_", "tab_")):
        continue
    a = json.load(open(fn))
    for d in ("res", "r11_out"):
        ref = os.path.join(O1, d, name)
        if os.path.exists(ref):
            b = json.load(open(ref)); assert len(a["runs"]) == len(b["runs"])
            z = lambda r: np.array(r["Zre"]) + 1j * np.array(r["Zim"])
            dz = max(float(np.abs(z(x) - z(y)).max()) for x, y in zip(a["runs"], b["runs"]))
            du = max(float(np.abs(np.array(x["umax"]) - np.array(y["umax"])).max()) for x, y in zip(a["runs"], b["runs"]))
            line("first code, %s (%d rows, %s) against ha/%s (%s)" % (name[:-5], len(a["runs"]), a["device"], d, b.get("device", "?")), dz, du, max(float(np.abs(z(y)).max()) for y in b["runs"]))

fn = os.path.join(HERE, "out", "first", "both", "cell_onset_MC159.json")
if os.path.exists(fn):
    a = json.load(open(fn)); b = json.load(open(os.path.join(O1, "res", "on159.json")))
    dz = du = s = 0.0
    for r in b["runs"]:
        if r["cell"] == "s2_2_2":
            x = [q for q in a["rows"] if q["p"] == r["p"]][0]
            dz = max(dz, float(np.abs(np.array(x["Zabs_per_period"]) - np.array(r["Zabs_per_period"])).max())); du = max(du, abs(x["umax"] - r["umax"])); s = max(s, max(r["Zabs_per_period"]))
    line("first code, single cell, growth of a seed, MC159 against ha/res/on159", dz, du, s, "; onset %.5f (stored %.5f)" % (a["onset_from_0.13_0.15"], json.load(open(os.path.join(O1, "res", "ha3_cal.json")))["s2_2_2"]["onset"]))
for g, N in (("MC99_750", 99), ("MC159_1200", 159)):
    fn = os.path.join(HERE, "out", "first", "both", "cell_states_MC%d.json" % N)
    if os.path.exists(fn):
        a = json.load(open(fn)); b = json.load(open(os.path.join(O1, "cal", "v3_%s_s2_2_2_visc_odd.json" % g)))["A3"]
        dz = du = dp = s = 0.0; m = 0
        for r in b:
            for x in a["rows"]:
                if abs(x["p"] - r["p"]) < 1e-9 and x["seed"] == r["seed"]:
                    m += 1; dz = max(dz, abs(x["Zabs"] - r["Zabs"])); du = max(du, abs(x["umax_whole_run"] - r["umax_whole_run"])); dp = max(dp, abs(x["phase_deg"] - r["phase_deg"])); s = max(s, r["Zabs"])
        line("first code, single cell, %d states, MC%d against ha/cal" % (m, N), dz, du, s, "; phase %.1e deg" % dp)

for sub in ("both", "both_gpu", "both_final"):                     # both_final: repeated later on 20 December, before the control was added to forms.py
    for fn in sorted(glob.glob(os.path.join(HERE, "out", "second", sub, "va_circ_*.json"))):
        name = os.path.basename(fn); ref = os.path.join(O2, name)
        if name.endswith("_tab.json") or not os.path.exists(ref):
            continue
        a, b = json.load(open(fn)), json.load(open(ref))
        dz = du = s = 0.0
        for x, y in zip(a["rows"], b["rows"]):
            assert x["name"] == y["name"] and x["circ"] == y["circ"]
            du = max(du, abs(x["umax_run"] - y["umax_run"]))
            for p, q in zip(x["slots"], y["slots"]):
                dz = max(dz, abs(complex(*p["zh"]) - complex(*q["zh"]))); s = max(s, abs(complex(*q["zh"])))
        line("second code, %s (%d rows, %s%s) against va" % (name[8:-5], len(a["rows"]), a["cfg"].get("device", "cpu"), ", later forms.py" if sub == "both_final" else ""), dz, du, s)
fn = os.path.join(HERE, "out", "second", "both", "cell_single_RM240.json")
if os.path.exists(fn):
    a = json.load(open(fn)); b = json.load(open(os.path.join(O2, "va_cw_D_onset_single_RM240.json")))
    dz = max(abs(x["level"] - y["level"]) for x, y in zip(a["rows"], b["rows"])); du = max(abs(x["umax_run"] - y["umax_run"]) for x, y in zip(a["rows"], b["rows"]))
    dg = max(abs(x[k] - y[k]) for x, y in zip(a["rows"], b["rows"]) for k in ("g_early", "g_mid", "g_late"))
    line("second code, single cell of the single-layer control, %d depths against va" % len(b["rows"]), dz, du, max(y["level"] for y in b["rows"]), "; growth rates %.1e; onset %.4f (Part V: 0.1199)" % (dg, a["onset"]))
print("%d comparisons, largest difference of any wave or speed: %.1e" % (n, worst))
