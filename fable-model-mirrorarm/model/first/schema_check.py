# -*- coding: utf-8 -*-
"""Do result2_first.json and held2_first.json have every key of common\\result_schema.md, with numbers as numbers?"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); load = lambda n: json.load(open(os.path.join(H, n), encoding="utf-8")); num = (int, float); bad = []
O3 = ("SUM", "CARRY", "OR")


def need(o, where, **k):
    for key, typ in k.items():
        if key not in o:
            bad.append("%s: no %s" % (where, key))
        elif not isinstance(o[key], typ) or (isinstance(o[key], bool) and typ in (num, int)):
            bad.append("%s: %s is %r" % (where, key, o[key]))


N = type(None); r = load("result2_first.json"); need(r, "result", code=str, made_by=str, sets=list)
for s in r["sets"] + r["extra_sets_pressure_kept"]:
    w = s["name"]; need(s, w, geometry=str, design=(str, N), contact=(str, N), R_ohm_um=num + (N,), form=str, noise=str, W_um=num, clocks=list, chosen_clock=num, chosen_note=str, test=list, works=bool)
    for c in s["clocks"]:
        x = "%s %.3f" % (w, c["clock"]); need(c, x, clock=num, read_end=num, size0=num, size1=num, angle_deg=num, wave_unequal=num, margin=dict, F=dict, wrong_tuning=dict, slots_tuning=int, wrong_noise_free=dict, speed_thermal=num, speed_noise_free=num, rows_failed=int, admissible=bool, why_not=str)
        for k in ("margin", "F", "wrong_tuning", "wrong_noise_free"):
            need(c[k], x + " " + k, **{q: num for q in O3})
    for c in s["test"]:
        x = "%s test %g" % (w, c["noise_scale"]); need(c, x, noise_scale=num, W_um=num, pairs=int, slots=int, wrong=dict, lowest_right=dict, F=dict, speed=num + (N,), rows_failed=int)
        for k in ("wrong", "lowest_right", "F"):
            need(c[k], x + " " + k, **{q: num for q in O3})
h = load("held2_first.json"); need(h, "held", code=str, rows=list)
for i, s in enumerate(h["rows"]):
    w = "held %d" % i; need(s, w, geometry=str, design=(str, N), contact=(str, N), R_ohm_um=num + (N,), form=str, clock=num, bit=int, cells=int, Z=list, second_harmonic=dict, umax=num, failed=bool)
    if s["geometry"] == "mirror":
        need(s, w, Z_ends=dict)
    if len(s["Z"]) != 5 or any(len(z) != 2 for z in s["Z"]):
        bad.append(w + ": Z has another shape")
print("sets %d (+ %d extra), held rows %d; departures from result_schema.md: %s" % (len(r["sets"]), len(r["extra_sets_pressure_kept"]), len(h["rows"]), bad or "none"))
