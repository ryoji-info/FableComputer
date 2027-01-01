# -*- coding: utf-8 -*-
"""P2 (physics check of round 3): several arms A85S (as to be built, lengths x 0.76) under one strip that is NOT held at a fixed potential.  Kinetic runs with the electrons' own heat (kin3.py).
The strip's voltage follows the charge of all arms under it (mV per unit of density that all arms have in common, and share of the clock's voltage: p2_field.json, strip 46 nm, slit 8 nm, no space between the arms) and acts back on every arm.
Arms of a group: n arms, k of them at bit 1; the n - k arms with bit 0 are equal and are one row with the weight (n - k)/n, the k others one row with the weight k/n.
Loads 0, 0.2, 0.5, 1 fF ; n = 1, 2, 3, 7 ; reference: the strip held.
Printed: voltage of the strip, how far it is from a straight line in k, what the strip's voltage does to the arms (wave, power, heat).
usage: python p2_float.py <friction ps> <out stem> [tc] [loads]"""
import json
import math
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
tc = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
loads = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else [0.0, 0.2, 0.5, 1.0]
F = {(r["strip_nm"], r["n"], r["gap_nm"], r["load_fF"]): r for r in json.load(open(os.path.join(HERE, "p2_field.json")))}
rows, G = [], []


def add(name, n, k, load):
    r = F[(46, max(n, 1), 0.0, load)] if n else None
    gam, kc = (r["mV_per_unit_of_the_mean"], r["clock_share"]) if n else (0.0, 0.0)
    g = dict(name=name, n=n, k=k, load=load, gam=gam, kc=kc, rows={})
    for b, w in ((0, (n - k) / n if n else 1 - k), (1, k / n if n else k)):
        if w > 0:
            g["rows"][b] = len(rows)
            rows.append(dict(lam=float(b), A=NOMS[tau], group=name, weight=w, gam=gam, kc=kc))
    G.append(g)


add("held 0", 0, 0, None)
add("held 1", 0, 1, None)
for c in loads:
    for n, ks in ((1, (0, 1)), (2, (1,)), (3, (1, 2)), (7, (1, 3, 5))) if c == 0 else ((1, (0, 1)), (2, (0, 1, 2)), (3, (0, 1, 2, 3)), (7, (0, 3, 7))):
        for k in ks:
            add("c%.1f n%d k%d" % (c, n, k), n, k, c)

a = Arm3(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=tc)
o = a.run3(T_end=10.6)
print("friction %.2f ps, clock %.3f, cooling %.1f ps, %d rows, %.0f s, written %s" % (tau, NOMS[tau], tc, len(rows), o["seconds"], time.strftime("%Y-%m-%d %H:%M:%S")))
S, Y, V = o["S"][:, -1], o["Y"][:, -1], o["Vs"][:, -1] * 1e3
clk = 2 * a.u1 * 0.11668 * NOMS[tau] * 1e3
g0, g1 = [q for q in G if q["name"] == "held 0"][0]["rows"][0], [q for q in G if q["name"] == "held 1"][0]["rows"][1]
D0 = S[g1] - S[g0]
print("strip held: bit 0 %.4f at %.1f deg, bit 1 %.4f at %.1f deg, wave for unequal bits %.4f ; power %.1f %.1f uW" % (abs(S[g0]), deg(S[g0]), abs(S[g1]), deg(S[g1]), abs(D0), o["P"][g0, -1] * 1e6, o["P"][g1, -1] * 1e6))
res = {}
print("group: strip voltage (mV peak, phase) | the same without its action on the arms | arms: strip mean of bit 0, bit 1 | power uW")
for g in G:
    if not g["n"]:
        continue
    i = list(g["rows"].values())[0]
    k, n = g["k"], g["n"]
    est = -g["gam"] * ((n - k) * S[g0] + k * S[g1]) / n + g["kc"] * clk
    res[(g["load"], n, k)] = dict(V=V[i], est=est, S={b: S[j] for b, j in g["rows"].items()}, P={b: o["P"][j, -1] * 1e6 for b, j in g["rows"].items()}, T={b: o["T"][j, -1] for b, j in g["rows"].items()})
    q = res[(g["load"], n, k)]
    print("  %.1f fF, n %d, k %d: %6.2f at %6.1f | %6.2f at %6.1f | %s | %s ; T %s K" % (g["load"], n, k, abs(V[i]), deg(V[i]), abs(est), deg(est), "  ".join("bit %d %.4f at %.1f" % (b, abs(v), deg(v)) for b, v in q["S"].items()), " ".join("%.1f" % v for v in q["P"].values()), " ".join("%.0f" % v for v in q["T"].values())))
print("summary per load and n: step of the strip per level (mV) with and without the action on the arms ; largest distance of a level from the straight line, in steps ; wave for unequal bits of single arms against the held strip ; phase of the step against the held strip")
out = []
for c in loads:
    for n in (1, 2, 3, 7):
        lo, hi = (res[(c, 1, 0)], res[(c, 1, 1)]) if c == 0 or n == 1 else (res[(c, n, 0)], res[(c, n, n)])
        st = (hi["V"] - lo["V"]) / n
        ste = (hi["est"] - lo["est"]) / n
        dev = [abs(q["V"] - (lo["V"] + k * st)) / abs(st) for (c_, n_, k), q in res.items() if c_ == c and n_ == n]
        dal = [((q["V"] - (lo["V"] + k * st)) / st).real for (c_, n_, k), q in res.items() if c_ == c and n_ == n]
        D = [(k, q["S"][1] - q["S"][0]) for (c_, n_, k), q in res.items() if c_ == c and n_ == n and len(q["S"]) == 2]
        Dn = hi["S"][1] - lo["S"][0]
        e = dict(load_fF=c, n=n, step_mV=abs(st), step_without_action_mV=abs(ste), step_ratio=abs(st) / abs(ste), step_turn_deg=float(deg(st / ste)), largest_distance_from_line_in_steps=max(dev), along_the_axis_in_steps=max(dal, key=abs), all_equal_bits_wave=abs(Dn), held_wave=abs(D0),
                 mixed_groups=[dict(k=k, wave_for_unequal_bits=abs(v), against_held=abs(v) / abs(D0)) for k, v in D], power_uW=[list(lo["P"].values())[0], list(hi["P"].values())[0]], T=[list(lo["T"].values())[0], list(hi["T"].values())[0]],
                 V_levels=[[k, abs(q["V"]), float(deg(q["V"]))] for (c_, n_, k), q in res.items() if c_ == c and n_ == n])
        out.append(e)
        print("  %.1f fF, n %d: step %6.2f mV (%6.2f), ratio %.3f, turn %+.1f deg ; off the line by at most %.3f (along the axis %+.3f) ; all arms at 1 minus all at 0: %.4f (held %.4f) ; mixed groups %s ; power %.1f %.1f uW" % (
            c, n, abs(st), abs(ste), abs(st) / abs(ste), deg(st / ste), max(dev), max(dal, key=abs), abs(Dn), abs(D0), " ".join("k%d %.4f" % (k, abs(v)) for k, v in D), *e["power_uW"]))
json.dump(dict(tau=tau, tc=tc, clock=NOMS[tau], clock_mV=clk, held=dict(S0=[S[g0].real, S[g0].imag], S1=[S[g1].real, S[g1].imag], P_uW=[o["P"][g0, -1] * 1e6, o["P"][g1, -1] * 1e6]), summary=out, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, stem + ".json"), "w"), indent=1)
