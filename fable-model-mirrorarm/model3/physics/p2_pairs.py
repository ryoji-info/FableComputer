# -*- coding: utf-8 -*-
"""P2 / P3 (physics check of round 3, second subagent): pairs of arms under one strip that is not held.  Kinetic runs with the electrons' own heat (kin3.py), arms A85S as to be built.
A pair: a normal arm with the bit b and a partner with exchanged clock halves (its clock has the opposite sign) and the opposite bit, both under the same two strips.
The strip's voltage follows the mean of all 2 n arms and acts back on each of them.  The clock's own share on the strip cancels in a pair (kc = 0).
n pairs, k of them with b = 1.  Rows of a group: normal at 0 (n - k), normal at 1 (k), partner at 1 (n - k), partner at 0 (k), with these weights / (2 n).
gam: mV per unit of the mean density of all arms, from the field calculation (charge per unit of density Q, capacitance C_s per arm: 2 n Q / (2 n C_s + load); the formula is checked against p2_field.json).
Printed: strip voltage by level (expected: + and - the same size, equal steps, no common part), step against that of plain arms, power, the constant load of a clock line.
usage: python p2_pairs.py <friction ps> <out stem> [T_end]"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import torch

torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "2")))
from kin3 import NOMS, Arm3, deg

tau, stem = float(sys.argv[1]), sys.argv[2]
T_end = float(sys.argv[3]) if len(sys.argv) > 3 else 10.6
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in json.load(open(os.path.join(HERE, "p2_field.json")))}
Q, Cs = F[46, 1, 0.0, 0.0]["held_charge_aC_per_unit_of_one_arm"], F[46, 1, 0.0, 0.0]["source_fF"]
gam_ = lambda N, CL: N * Q / (N * Cs + CL)
assert abs(gam_(7, 0.2) - F[46, 7, 0.0, 0.2]["mV_per_unit_of_the_mean"]) < 0.02
rows, G = [], []
for n, CL in ((3, 0.2), (3, 0.5), (2, 0.5)):
    for k in range(n + 1):
        g = dict(n=n, k=k, CL=CL, gam=gam_(2 * n, CL), r={})
        for lam, sg, w in ((0.0, 1, n - k), (1.0, 1, k), (1.0, -1, n - k), (0.0, -1, k)):
            if w:
                g["r"][(int(lam), sg)] = len(rows)
                rows.append(dict(lam=lam, A=sg * NOMS[tau], group="n%d c%.1f k%d" % (n, CL, k), weight=w / (2 * n), gam=g["gam"], kc=0.0))
        G.append(g)
a = Arm3(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=2.5)
o = a.run3(T_end=T_end)
S, V = o["S"][:, -1], o["Vs"][:, -1] * 1e3
print("friction %.2f ps, clock +-%.3f, cooling 2.5 ps, %d rows, %.0f s, written %s" % (tau, NOMS[tau], len(rows), o["seconds"], time.strftime("%Y-%m-%d %H:%M:%S")))
r = json.load(open(os.path.join(HERE, "runs_a85s_076_%s_p1.json" % {0.85: "85", 0.40: "40"}[tau])))
q = {v["lam"]: complex(*v["S"][-1]) for v in r["rows"] if v["tc"] == 2.5}
D0 = q[1.0] - q[0.0]
fl = {}
f = os.path.join(HERE, "p2_float_%s.json" % {0.85: "85", 0.40: "40"}[tau])
if os.path.exists(f):
    fl = {(v["load_fF"], v["n"]): v["step_mV"] for v in json.load(open(f))["summary"]}
out = []
for n, CL in ((3, 0.2), (3, 0.5), (2, 0.5)):
    gs = [g for g in G if g["n"] == n and g["CL"] == CL]
    v = np.array([V[list(g["r"].values())[0]] for g in gs])
    st = (v[-1] - v[0]) / n
    com = (v[-1] + v[0]) / 2
    dev = [abs(v[k] - (v[0] + k * st)) / abs(st) for k in range(n + 1)]
    al = [((v[k] - (v[0] + k * st)) / st).real for k in range(n + 1)]
    ideal = 2 * abs(D0) * gs[0]["gam"] / (2 * n)                               # step without the strip's action on the arms
    e = dict(pairs=n, load_fF=CL, level_mV=[[float(z.real), float(z.imag)] for z in v], step_mV=float(abs(st)), step_without_action_mV=float(ideal), step_ratio=float(abs(st) / ideal), step_turn_deg=float(deg(st / (-D0))), common_part_over_step=float(abs(com) / abs(st)), largest_distance_from_line_in_steps=float(max(dev)), along_the_axis_in_steps=float(max(al, key=abs)),
             plain_step_mV=fl.get((CL, n)), power_uW_of_the_gate=[float(sum(o["P"][i, -1] * rows[i]["weight"] for i in g["r"].values()) * 2 * n * 1e6) for g in gs], mean_T=[float(sum(o["T"][i, -1] * rows[i]["weight"] for i in g["r"].values())) for g in gs])
    out.append(e)
    print("%d pairs, %.1f fF: strip by level %s mV ; step %.2f mV (%.2f without the action on the arms, ratio %.3f, turn %+.1f deg)%s ; common part %.4f of a step ; off the line by at most %.4f (along the axis %+.4f) ; clock power of the gate %s uW" % (
        n, CL, "  ".join("%.2f at %.1f" % (abs(z), deg(z)) for z in v), abs(st), ideal, abs(st) / ideal, deg(st / (-D0)), " ; plain arms %.2f mV" % fl[CL, n] if (CL, n) in fl else "", e["common_part_over_step"], max(dev), max(al, key=abs), " ".join("%.1f" % p for p in e["power_uW_of_the_gate"])))
json.dump(dict(tau=tau, T_end=T_end, summary=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, stem + ".json"), "w"), indent=1)
