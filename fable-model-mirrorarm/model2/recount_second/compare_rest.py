# -*- coding: utf-8 -*-
"""Rest of step 3: what compare.py left out.
  1  held states of B1 (every law, design, series resistance): recount_held.json (first subagent, from the stored records) against stageB_second.json, held_150_ohm_um and held_more
  2  the bridge runs: recount_second.json against the table of section 4 in the driver's REPORT.md (it has no other file with these numbers), to the digits printed there
  3  the same rows with the two other reads (Z_plan: round 1's; Z_part6: Part VI's y): read again here with second_reading.py's rules against result_second.json, same_rows_with_other_reads
    compare_rest.py  -> compare_rest.json, printed log"""
import json, math, os, re, time
from second_reading import everything, group, freeze, count, sizes_of, smaller, READ_ENDS, SEC, HERE, number

J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); H, S, M, R = J(HERE, "recount_held.json"), J(SEC, "stageB_second.json"), J(HERE, "recount_second.json"), J(SEC, "result_second.json"); res = {}


def show(name, d, bad):
    res[name] = dict(numbers=len(d), largest_difference=max(d), different=bad); print("%s: %d numbers, largest difference %.1e, %d differ" % (name, len(d), max(d), len(bad))); [print("     ", *b) for b in bad[:12]]


# 1 ---------------------------------------------------------------------------------------------- held states
d, bad = [], []; key = {("N", 0.12): "N", ("D", 0.06): "D", ("N", 0.06): "N at the clock of D", ("N", 0.14): "N at 0.140"}
for t in S["held_more"]:
    k = "%s %s R=%g" % (t["law"], key.get((t["design"], t["clock"]), t["design"]), t["R_ohm_um"])
    if k not in H: bad.append((k, "not in the recount")); continue
    q = H[k]["all_read_ends"]["42.864"]
    for a, b, w in ((q["sizes"][0], t["size0"], "size0"), (q["sizes"][1], t["size1"], "size1"), (q["angle_deg"], t["angle_deg"], "angle"), (q["wave_unequal"], t["wave_unequal"], "wave"), (H[k]["umax"][0], t["speeds"][0], "speed 0"), (H[k]["umax"][1], t["speeds"][1], "speed 1"), (min(H[k]["density_min"]), t["density_min"], "density")):
        d.append(abs(a - b)); (abs(a - b) > 1e-8) and bad.append((k, w, a, b))
for n in "ND":
    t = S["held_150_ohm_um"][n]; k = "G %s R=150" % n; q = H[k]["all_read_ends"]["42.864"]
    for a, b, w in ((q["sizes"][0], t["sizes"][0], "size0"), (q["sizes"][1], t["sizes"][1], "size1"), (q["angle_deg"], t["angle_deg"], "angle"), (q["wave_unequal"], t["wave_unequal"], "wave"), (max(H[k]["umax"]), max(t["speeds"]), "speed"), (min(H[k]["density_min"]), t["density_min"], "density")):
        d.append(abs(a - b)); (abs(a - b) > 1e-8) and bad.append(("150 ohm um " + k, w, a, b))
show("held states of B1 (%d entries of the driver)" % (len(S["held_more"]) + 2), d, bad); print("     held states in the recount: %d; law G with 150 ohm um: N %.5f, D %.5f = 1/%.1f and 1/%.1f of the ideal end's %.4f, %.4f" % (len(H), *(S["held_150_ohm_um"][n]["wave_unequal"] for n in "ND"), *(H["G %s R=0" % n]["all_read_ends"]["42.864"]["wave_unequal"] / S["held_150_ohm_um"][n]["wave_unequal"] for n in "ND"), *(H["G %s R=0" % n]["all_read_ends"]["42.864"]["wave_unequal"] for n in "ND")))

# 2 ---------------------------------------------------------------------------------------------- bridge
d, bad = [], []; lines = [l for l in open(os.path.join(SEC, "REPORT.md"), encoding="utf-8") if re.match(r"\| (M220|MC2)-M-85 \| (round 1's model|\+ )", l)]; name = {"round 1's model": "bridge0", "+ 10-nm edge of K": "bridge1", "+ contact of 1.2, kappa 0.45": "bridge2", "+ kappa 1": "bridge3"}
for l in lines:
    c = [x.strip() for x in l.strip().strip("|").split("|")]; q = next(b for s in M["sets"] if s["name"] == c[0] for b in s["bridge"] if b["what"] == name[c[1]]); v = [c[2]] + c[3].split(",") + [c[4], c[5]] + c[6].split("/") + [c[7], c[8]]; mine = [q["read_end"], q["size0"], q["size1"], q["angle_deg"], q["wave_unequal"], q["margin"]["SUM"], q["margin"]["CARRY"], q["margin"]["OR"], q["speed_noise_free"], q["density_min_noise_free"]]
    for a, b in zip(mine, v):
        b = b.strip(); n = len(b.split(".")[1]) if "." in b else 0; e = abs(a - float(b)); d.append(e * 10 ** n); (e > 0.5000001 * 10 ** -n) and bad.append((c[0], c[1], a, b))
show("bridge runs, table in REPORT.md (%d lines; differences in units of the last digit printed, 0.5 = rounding)" % len(lines), d, bad)

# 3 ---------------------------------------------------------------------------------------------- the two other reads
D = everything("rows"); whole = 0
for read in ("Z_plan", "Z_part6"):
    d, bad = [], []
    for r in D.values():
        r["y"] = [[number(p) for p in s] for s in r[read]]
    for s in R["same_rows_with_other_reads"][read]:
        n = s["name"]; keep = {}
        for c in s["clocks"]:
            if c["read_end"] is None: continue
            free, noisy = group(D, n, "tune", 0, c["clock"])[0], group(D, n, "tune", 1, c["clock"]); top = None
            for e in range(5):
                f = freeze(*free, e); q = count(f, noisy, e) if f else None
                if q and (top is None or smaller(q) > smaller(top[2])): top = (e, f, q)
            keep[c["clock"]] = top; whole += 1; (READ_ENDS[top[0]] != c["read_end"]) and bad.append((n, c["clock"], "read end", READ_ENDS[top[0]], c["read_end"])); x = [(sizes_of(free[1], top[0])["wave_unequal"], c["wave_unequal"], "wave")] + [(top[2][o]["F"], c["F"][o], "F " + o) for o in ("SUM", "CARRY", "OR")]
            for a, b, w in x: d.append(abs(a - b)); (abs(a - b) > 1e-7) and bad.append((n, c["clock"], w, a, b))
        for t in s["tests"]:
            v = t["variant"]; what = {"": "test", "noise of round 1": "r1noise", "kappa 1": "kappa1", "twice the cells": "finetest"}.get(v)
            if what is None: print("     variant not read here:", n, v); continue
            e, f, _ = keep[t["clock"]]
            if what == "kappa1": f = freeze(*group(D, n, "kappa1", 0, t["clock"])[0], e)
            if what == "finetest":
                top = None
                for e2 in range(5):
                    f2 = freeze(*group(D, n, "finetune", 0, t["clock"])[0], e2); q2 = count(f2, group(D, n, "finetune", 1, t["clock"]), e2)
                    if top is None or smaller(q2) > smaller(top[2]): top = (e2, f2, q2)
                e, f, _ = top
            P = group(D, n, what, t["noise_scale"], t["clock"]); q = count(f, P, e)
            for o in ("SUM", "CARRY", "OR"):
                whole += 1; (q[o]["wrong"] != t["wrong"][o] or q[o]["n"] != t["slots_read"]) and bad.append((n, t["clock"], t["noise_scale"], v, "wrong " + o, q[o]["wrong"], t["wrong"][o], q[o]["where"])); d.append(abs(q[o]["F"] - t["F"][o])); (d[-1] > 1e-7) and bad.append((n, t["clock"], t["noise_scale"], v, "F " + o, q[o]["F"], t["F"][o]))
                if q[o]["wrong"]: print("     %s, read %s, clock %g, noise x %g %s: %d wrong %s at (pair, slot) %s; driver %d" % (n, read, t["clock"], t["noise_scale"], v, q[o]["wrong"], o, q[o]["where"], t["wrong"][o]))
    show("rows of stage A with the read " + read, d, bad)
print("%d whole numbers among them" % whole); res["written"] = time.strftime("%Y-%m-%d %H:%M:%S"); json.dump(res, open(os.path.join(HERE, "compare_rest.json"), "w", encoding="utf-8"), indent=1, default=str); print(res["written"])
