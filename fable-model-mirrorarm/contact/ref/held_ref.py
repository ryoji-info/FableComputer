# -*- coding: utf-8 -*-
"""Collects R2: the held bit states of the third program with the contact -> held_ref.json and the tables of REPORT.md (reference subagent, 23 December 2026).

Per design (N, D), form, contact R and clock:  the two phasors Z0 (bit 0, -0.20) and Z1 (bit 1, +0.40) at the five read ends,
    size0, size1 = |Z0|, |Z1|        angle = phase of Z1 against Z0 (deg)        unequal = |Z1 - Z0|, the wave for unequal bits        speed = largest |q/h| over both bits, the whole cell and the whole run
usage: held_ref.py            (reads held_N_100.json, held_N_200.json, held_D_100.json, held_D_200.json and the *_published.json of the finest grid as far as they exist)"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
READS = ["38.864", "42.864", "46.864", "50.864", "54.864"]
FORMS = ("density", "pressure", "R_rest", "R_now")
raw = {}
for d in "ND":
    for N, tail in ((100, ""), (200, ""), (100, "_published"), (200, "_published"), (400, "_published")):
        fn = os.path.join(HERE, "held_%s_%d%s.json" % (d, N, tail))
        if os.path.exists(fn):
            for r in json.load(open(fn))["rows"]:
                raw[d, N, r["form"], r["R"], r["A"], r["sig"]] = r
states = []
for d, N, f, R, A, s in sorted(raw):
    if s != -0.20 or (d, N, f, R, A, 0.40) not in raw:
        continue
    a, b = raw[d, N, f, R, A, -0.20], raw[d, N, f, R, A, 0.40]
    z0, z1 = [np.array([complex(*z) for z in x["Z"]]) for x in (a, b)]
    gone = [x["stopped_at"] for x in (a, b)]
    nn = lambda v: [None if not np.isfinite(x) else float(x) for x in v]
    states.append(dict(design=d, cells=N, form=f, R=R, clock=A, size0=nn(abs(z0)), size1=nn(abs(z1)), phase0_deg=nn(np.degrees(np.angle(z0))), phase1_deg=nn(np.degrees(np.angle(z1))),
                       angle_deg=nn(np.degrees(np.angle(z1 / z0))), unequal=nn(abs(z1 - z0)), speed=max(a["umax"], b["umax"]), speed0=a["umax"], speed1=b["umax"], speed_place_nm=[a["umax_x_nm"], b["umax_x_nm"]],
                       lowest_density=[a["hmin"], b["hmin"]], outflow_share=[a["outflow"], b["outflow"]], density_reaches_zero_at=gone if any(g is not None for g in gone) else None))
idx = {(x["design"], x["cells"], x["form"], x["R"], x["clock"]): x for x in states}
plan = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))
CON = plan["contact_ohm_um"]
L = []
P = L.append
N0 = 200 if any(k[1] == 200 for k in idx) else 100


def fmt(x, j):
    if x["unequal"][j] is None:
        return "no solution"
    return "%.4f / %.4f, %+.1f, **%.4f**" % (x["size0"][j], x["size1"][j], x["angle_deg"][j], x["unequal"][j])


for d, name in (("N", "no drift"), ("D", "drift J = 0.05975")):
    clocks = plan["designs"][d]["held_clocks"]
    for j in (1, 0):
        P("\n**Design %s (%s), density form, read end %s, %d grid cells.** Per entry: size of bit 0 / size of bit 1, phase of bit 1 against bit 0 (degrees), wave for unequal bits.\n" % (d, name, READS[j], N0))
        P("| R (ohm um) | " + " | ".join("clock %.3f" % c for c in clocks) + " |")
        P("|---" * (len(clocks) + 1) + "|")
        for R in CON:
            P("| %g | " % R + " | ".join(fmt(idx[d, N0, "density", R, c], j) if (d, N0, "density", R, c) in idx else "-" for c in clocks) + " |")
    P("\n**Design %s: wave for unequal bits over that at R = 0 and the same clock; in brackets over that at R = 0 and the published clock (%s).** Density form, read end 42.864, %d grid cells.\n" % (d, "0.140" if d == "N" else "0.060", N0))
    P("| R (ohm um) | " + " | ".join("clock %.3f" % c for c in clocks) + " |")
    P("|---" * (len(clocks) + 1) + "|")
    pub = idx.get((d, N0, "density", 0, 0.14 if d == "N" else 0.06))
    for R in CON:
        c_ = []
        for c in clocks:
            x, o = idx.get((d, N0, "density", R, c)), idx.get((d, N0, "density", 0, c))
            if x is None or x["unequal"][1] is None:
                c_.append("no solution" if x else "-")
            else:
                c_.append("%s (%.3f)" % ("%.3f" % (x["unequal"][1] / o["unequal"][1]) if o and o["unequal"][1] else "-", x["unequal"][1] / pub["unequal"][1]))
        P("| %g | " % R + " | ".join(c_) + " |")
    P("\n**Design %s: largest fluid speed (bit 0 / bit 1).** Density form, %d grid cells. Fermi velocity 0.429; Part VI's rule allows 0.386.\n" % (d, N0))
    P("| R (ohm um) | " + " | ".join("clock %.3f" % c for c in clocks) + " |")
    P("|---" * (len(clocks) + 1) + "|")
    for R in CON:
        c_ = []
        for c in clocks:
            x = idx.get((d, N0, "density", R, c))
            c_.append("-" if x is None else "%.3f / %.3f" % (x["speed0"], x["speed1"]) + (" (density reaches zero)" if x["density_reaches_zero_at"] else ""))
        P("| %g | " % R + " | ".join(c_) + " |")
P("\n**Variants at 57.2 ohm um, read end 42.864, %d grid cells: wave for unequal bits, largest speed.**\n" % N0)
P("| design, clock | density form | pressure form | R as h_s(0)^(-1/2) | R as h(0,t)^(-1/2) |")
P("|---|---|---|---|---|")
for d in "ND":
    for c in plan["designs"][d]["held_clocks"]:
        c_ = []
        for f in FORMS:
            x = idx.get((d, N0, f, 57.2, c))
            c_.append("-" if x is None else "no solution" if x["unequal"][1] is None else "%.4f, %.3f" % (x["unequal"][1], x["speed"]))
        P("| %s, %.3f | " % (d, c) + " | ".join(c_) + " |")
P("\n**Pressure form against density form at the published clocks, read end 42.864, %d grid cells: wave for unequal bits.**\n" % N0)
P("| R (ohm um) | N 0.140 density | N 0.140 pressure | D 0.060 density | D 0.060 pressure |")
P("|---|---|---|---|---|")
for R in CON:
    P("| %g | " % R + " | ".join("-" if x is None else "no solution" if x["unequal"][1] is None else "%.4f" % x["unequal"][1] for x in (idx.get((d, N0, f, R, c)) for d, c in (("N", 0.14), ("D", 0.06)) for f in ("density", "pressure"))) + " |")
P("\n**Grid.** Wave for unequal bits (read end 42.864) and largest speed on 100, 200 and 400 cells.\n")
P("| design, clock, form | R | 100 | 200 | 400 | straight-line limit (step to zero, order 2 from the two finest) | speed 100, 200, 400 |")
P("|---|---|---|---|---|---|---|")
for d, c in (("N", 0.12), ("N", 0.14), ("D", 0.06)):
    for f in ("density", "pressure"):
        for R in (0, 57.2):
            x = [idx.get((d, N, f, R, c)) for N in (100, 200, 400)]
            v = [None if y is None else y["unequal"][1] for y in x]
            lim = v[2] + (v[2] - v[1]) / 3 if v[2] and v[1] else None
            P("| %s, %.3f, %s | %g | " % (d, c, f, R) + " | ".join("-" if y is None else "%.5f" % y for y in v) + " | %s | %s |" % ("-" if lim is None else "%.5f" % lim, ", ".join("-" if y is None else "%.4f" % y["speed"] for y in x)))
wg = {}
for d in "ND":
    for f in FORMS:
        v = [(abs(idx[k]["unequal"][1] - idx[(k[0], 100) + k[2:]]["unequal"][1]) / idx[k]["unequal"][1], k[3], k[4]) for k in idx if k[0] == d and k[1] == 200 and k[2] == f and (k[0], 100) + k[2:] in idx and idx[k]["unequal"][1] and idx[(k[0], 100) + k[2:]]["unequal"][1]]
        if v:
            wg[d, f] = max(v)
            P("Largest change of the wave for unequal bits from 100 to 200 cells, design %s, %s: %.2f %% (R %g, clock %.3f); mean %.2f %%.\n" % (d, f, 100 * max(v)[0], max(v)[1], max(v)[2], 100 * np.mean([a[0] for a in v])))
out = dict(note="Held bit states of the third program with the contact, R2 of the reference subagent. Meaning of the keys: held_ref.py and REPORT.md. Lists run over the five read ends.",
           read_ends=[float(r) for r in READS], levels=[-0.20, 0.40], drift_D=0.05975, impedance_unit_ohm_um=169.75, states=states)
fn = os.path.join(HERE, "held_ref.json")
json.dump(out, open(fn, "w"), indent=1)
open(os.path.join(HERE, "held_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
print("SHA-256 of held_ref.json:", hashlib.sha256(open(fn, "rb").read()).hexdigest().upper(), " states:", len(states))
