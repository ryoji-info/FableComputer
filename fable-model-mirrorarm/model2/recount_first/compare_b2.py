# -*- coding: utf-8 -*-
"""compare_b2.py - step 6, second part: everything else of stage B that has phasors or responses stored beside a rate, an onset or a gain.
Also the loaded cell again (compare_b.py paired its rows wrongly there: a wrong filter of mine)."""
import json
import os
import time

import numpy as np

from growth_fn import crossing, cz, powers, slope                                 # noqa: E402  (the functions of growth2.py, which itself would run and write again)

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
J = lambda n: json.load(open(os.path.join(F, n), encoding="utf-8"))
drv = J("stageB_first.json")
print("compare_b2.py", time.strftime("%Y-%m-%d %H:%M:%S"))
W = {}


def note(kind, a, b, where):
    if a is None or b is None:
        d = 0.0 if a is None and b is None else float("inf")
    else:
        d = abs(a - b)
    n, w, q = W.get(kind, (0, -1.0, ""))
    W[kind] = (n + 1, max(w, d), where if d > w else q)


def gains(resp):
    """resp[0] = [re d0, re d90], resp[1] = [im d0, im d90] or [[re d0, im d0], [re d90, im d90]]: the singular values are the same (transpose)"""
    s = np.linalg.svd(np.array(resp, float), compute_uv=False)
    return float(s[0]), float(s[1])


# ------------------------------------------------------------------ 1. the known case
print("\n1. b_known.json: slope of ln|Z| over the periods named there, first crossing on the pumps 0.138 ... 0.150")
for r in J("b_known.json")["rows"]:
    a, b = r["periods"]
    rate = [slope(cz(z), a, b)[0] for z in r["Z"]]
    for x, y, p in zip(rate, r["rate_per_ps"], r["p"]):
        note("known case, rates", x, y, "%s %d cells p %.3f" % (r["form"], r["cells"], p))
    c, l, i = crossing(r["p"], rate)
    note("known case, onset (straight line)", l, r["onset"][0], "%s %d" % (r["form"], r["cells"]))
    print("   form %-8s %3d cells, %4d steps per half period: onset mine %.5f (line) %.5f (cubic), driver %.5f; Part V's package %s; rates from %+.4f to %+.4f"
          % (r["form"], r["cells"], r["npp"], l, c, r["onset"][0], r["part_V_package"], rate[0], rate[-1]))
d = {(r["form"], r["cells"]): r for r in drv["B2_known_case"]}
for r in J("b_known.json")["rows"]:
    note("known case, onset in stageB_first.json", r["onset"][0], d[(r["form"], r["cells"])]["onset"][0], r["form"])

# ------------------------------------------------------------------ 2. the refined onsets of B2 from the matrix values
print("\n2. b_onset.json and b_beyond.json: onset from the stored rates (matrix), own interpolation")
O = {}
for r in J("b_onset.json")["rows"]:
    k = (r["law"], r["friction_ps"], r["R_ohm_um"], r["source_end"])
    pts = sorted({(q[0], q[1], q[3]) for lst in (r.get("refinements") or []) for q in lst})
    if not pts:
        O[k] = None
        print("   %-32s no refinement stored; onset in the file %s" % (k, r.get("onset_p")))
        continue
    c, l, i = crossing([q[0] for q in pts], [q[1] for q in pts])
    um = None if c is None else float(np.interp(c, [q[0] for q in pts], [q[2] for q in pts]))
    O[k] = (c, l, um)
    print("   %-32s mine %s (line %s), speed %s; file %s, speed %s" % (k, c and round(c, 5), l and round(l, 5), um and round(um, 4), r["onset_p"] and round(r["onset_p"], 5), r["umax_at_onset"] and round(r["umax_at_onset"], 4)))
    note("refined onset", l, r["onset_p"], str(k))
for e in drv["B2"] + drv["B2_with_both_conditions_at_all_times"]:
    k = (e["law"], e["friction_ps"], e["R_ohm_um"], e["source_end"])
    for a in e.get("above_0_36", []):
        c, l, i = crossing([q["p"] for q in a["rows"]], [q["rate_per_ps"] for q in a["rows"]])
        print("   %-32s above 0.36, %d cells: mine %s (line %s), file %s; followed to p = %s; largest rate %+.3f" % (k, a["cells"], c and round(c, 5), l and round(l, 5), a["onsets"], a["followed_to_p"], max(q["rate_per_ps"] for q in a["rows"])))
        note("onset above 0.36", l, a["onsets"][0] if a["onsets"] else None, str(k))
print("   runs with a start wave of 0.002 from rest:")
for r in J("b_onset.json")["runs_with_a_wave_of_0_002"]:
    best = None
    for a in range(30, 71):
        for b in (75, 76, 77, 78):
            if b - a < 6:
                continue
            q = [slope(cz(z), a, b)[0] for z in r["Z"]]
            if any(v is None for v in q):
                continue
            e = max(abs(x - y) for x, y in zip(q, r["rate_per_ps"]))
            if best is None or e < best[0]:
                best = (e, a, b, q)
    c, l, i = crossing(r["p"], best[3])
    print("     law %s, %-8s window of the file: periods %d to %d (its rates equal mine within %.1e); onset mine %s, file %.5f" % (r["law"], r["source_end"], best[1], best[2], best[0], l and round(l, 5), r["onset_with_a_wave_of_0_002"]))
    note("onset with a wave of 0.002", l, r["onset_with_a_wave_of_0_002"], r["law"] + r["source_end"])

# ------------------------------------------------------------------ 3. twice the cells
print("\n3. twice the cells (b_B3_*_fine.json)")
for f, name in (("b_B3_cell_W_fine.json", "cell_W"), ("b_B3_law_G_closed_fine.json", "law_G_cell")):
    for l in J(f)["laws"]:
        e = [q for q in drv["B3"] if q["cell"] == name and q["law"] == l["law"]][0]["twice_the_cells"]
        for r, s in zip(l["rates"], e["rates"]):
            zs, zw = cz(r["Z_sine_start"]), cz(r["Z_wave_start"])
            s1, d1 = slope(zs, 20, 39)
            m = s1 if d1 < 0.02 else powers(zw, 0, 19, 2)[0]
            note("twice the cells, rates", m, s["rate_per_ps"], "%s %s %.2f" % (name, l["law"], r["scale"]))
            assert r["scale"] == s["scale"]
            print("   rate %s %s scale %.2f: mine %+.4f, driver %+.4f" % (name, l["law"], r["scale"], m, s["rate_per_ps"]))
        for r, s in zip(l["one_slot"], e["one_slot"]):
            Y = [cz(y) for y in r["Y"]]
            k = [i for i, t in enumerate(r["read_ends_after_the_start_of_the_slot"]) if abs(t - 38.864) < 1e-6][0]
            q = [(Y[i][k] - Y[0][k]) / r["input_a"] for i in (1, 2)]
            g = gains([[z.real for z in q], [z.imag for z in q]])
            note("twice the cells, largest gain", g[0], s["gain_largest"], "%s %s %.2f" % (name, l["law"], r["scale"]))
            note("twice the cells, smallest gain", g[1], s["gain_smallest"], "%s %s %.2f" % (name, l["law"], r["scale"]))
            print("   gain %s %s scale %.2f: mine %.4f / %.4f, driver %.4f / %.4f" % (name, l["law"], r["scale"], g[0], g[1], s["gain_largest"], s["gain_smallest"]))

# ------------------------------------------------------------------ 4. input 0.002
print("\n4. input 0.002 beside 0.01 (b_small.json: only responses are stored, no phasors)")
S = J("b_small.json")["rows"]
for e in drv["B3"]:
    if "one_slot_with_input_0_002" not in e:
        continue
    c = [q for q in S if q["cell"] == e["name_in_the_file"]][0]
    for b in e["one_slot_with_input_0_002"]:
        a = [q for q in c["one_slot"] if q["law"] == e["law"] and abs(q["scale"] - b["scale"]) < 1e-9 and q["input_a"] == 0.002][0]
        g = gains(a["response"])
        o = [q for q in e["one_slot"] if abs(q["scale"] - b["scale"]) < 1e-9][0]
        note("input 0.002, largest gain", g[0], b["gain_largest"], "%s %s %.2f" % (e["cell"], e["law"], b["scale"]))
        note("input 0.002, smallest gain", g[1], b["gain_smallest"], "%s %s %.2f" % (e["cell"], e["law"], b["scale"]))
        print("   %-10s law %s scale %.2f: mine %.4f / %.4f, driver %.4f / %.4f; with input 0.01: %.4f / %.4f" % (e["cell"], e["law"], b["scale"], g[0], g[1], b["gain_largest"], b["gain_smallest"], o["gain_largest"], o["gain_smallest"]))

# ------------------------------------------------------------------ 5. the loaded cell
print("\n5. the loaded cell")
L = J("b_load_rates.json")["rows"]
G = J("b_B3_law_G_loaded_with_load.json")["laws_with_load"]
for e in drv["B3"]:
    if e["name_in_the_file"] != "law_G_loaded":
        continue
    for b in e["rates"]:
        a = [q for q in L if q["law"] == e["law"] and abs(q["scale"] - b["scale"]) < 1e-9][0]
        z = cz(a["Z_sine_start"])
        s1, d1 = slope(z, 20, 39)
        s2 = slope(z, 40, min(59, len(z) - 1))[0] if len(z) > 45 else None
        early = powers(z, 2, 14, 2)
        if b["rate_from_phasors_periods_20_to_39"] is not None:
            note("loaded cell, slope 20-39", s1, b["rate_from_phasors_periods_20_to_39"], "%s %.2f" % (e["law"], b["scale"]))
            note("loaded cell, slope - matrix", s1, b["rate_per_ps"], "%s %.2f" % (e["law"], b["scale"]))
        print("   law %s scale %.2f: slope 20-39 mine %+.4f (points within %.3f), 40-59 %s; two powers from the periods 2-14 %+.4f (turns %.3f, misfit %.1e); driver %+.4f (slope %s)"
              % (e["law"], b["scale"], s1, d1, s2 and "%+.4f" % s2, early[0], early[1], early[2], b["rate_per_ps"], b["rate_from_phasors_periods_20_to_39"]))
    g = [q for q in G if q["law"] == e["law"]][0]
    rows = [(r, 0.002) for r in g["one_slot_with_load"]] + [(r, 0.01) for r in g["one_slot_with_load_input_0_01"]]
    for b in e["one_slot"]:
        r = [q for q, a in rows if abs(q["scale"] - b["scale"]) < 1e-9 and a == b["input_a"]][0]
        assert r["input_a"] == b["input_a"]
        Y = [cz(y) for y in r["Y"]]
        k = [i for i, t in enumerate(r["read_ends_after_the_start_of_the_slot"]) if abs(t - 38.864) < 1e-6][0]
        q = [(Y[i][k] - Y[0][k]) / r["input_a"] for i in (1, 2)]
        v = gains([[z.real for z in q], [z.imag for z in q]])
        note("loaded cell, largest gain", v[0], b["gain_largest"], "%s %.2f %g" % (e["law"], b["scale"], b["input_a"]))
        note("loaded cell, smallest gain", v[1], b["gain_smallest"], "%s %.2f %g" % (e["law"], b["scale"], b["input_a"]))
    print("   law %s: largest gains %s" % (e["law"], ["%.2f/%g: %.4f" % (b["scale"], b["input_a"], b["gain_largest"]) for b in e["one_slot"]]))

# ------------------------------------------------------------------ 6. second program, third scheme, force that keeps the momentum
print("\n6. rates of the other programs of that folder from their phasors, slope over the periods 20 to 39")
for f in ("b_indep2.json", "b_indep2g_G.json", "b_indep2g_M.json", "b_cons.json", "b_spec.json"):
    big = []
    for r in J(f)["rows"]:
        z = cz(r["Z"])
        s1, d1 = slope(z, 20, 39)
        note(f, s1, r["rate_per_ps"], str({k: r[k] for k in ("p", "R", "end", "ps", "law", "scale", "cells", "force") if k in r}))
        if (s1 is None) != (r["rate_per_ps"] is None) or (s1 is not None and abs(s1 - r["rate_per_ps"]) > 1e-6):
            big.append((r.get("p", r.get("scale")), r.get("law"), s1, r["rate_per_ps"], d1))
    print("   %-18s %3d rows, %d without a rate (pumped state lost); other than mine by more than 1e-6: %s" % (f, len(J(f)["rows"]), sum(r["rate_per_ps"] is None for r in J(f)["rows"]), big[:6]))
second = {}
for f in ("b_indep2.json", "b_indep2g_G.json", "b_indep2g_M.json"):
    for r in J(f)["rows"]:
        z = cz(r["Z"])
        if not np.isfinite(z).all():
            continue
        s1, d1 = slope(z, 20, 39)
        if s1 is None or d1 > 0.02:
            s1 = powers(z, 4, 39, 2)[0]
        second.setdefault((r["law"], r["ps"], r["R"], r["end"], round(r["p"], 4)), []).append((r["cells"], r["steps_per_period"], r["filter"], s1, r["pumped_state_lost"]))
print("   second program (finest grid of each) beside the table of B2, rates whose difference is over 0.05 per ps:")
table = {}
for e in drv["B2"] + drv["B2_with_both_conditions_at_all_times"]:
    for r in e["rows"]:
        table[(e["law"], e["friction_ps"], e["R_ohm_um"], e["source_end"], round(r["p"], 4))] = r["rate_per_ps"]
n = 0
dd = []
for k, v in sorted(second.items()):
    if k in table:
        q = max(v)
        dd.append(q[3] - table[k])
        n += 1
        if abs(q[3] - table[k]) > 0.05:
            print("      %-42s second program %+.4f (%d cells), table %+.4f, difference %+.4f; all grids %s" % (k, q[3], q[0], table[k], q[3] - table[k], [(c[0], round(c[3], 3)) for c in sorted(v)]))
print("   compared %d of the table's %d rows; median of the difference %+.4f, 90 of 100 within %.4f" % (n, len(table), float(np.median(dd)), float(np.quantile(np.abs(dd), 0.9))))

print("\nhow many were compared, largest difference:")
for k, v in W.items():
    print("   %-42s %4d   %.3g   (%s)" % (k, v[0], v[1], v[2]))
