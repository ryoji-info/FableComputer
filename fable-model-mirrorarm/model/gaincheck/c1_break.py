# -*- coding: utf-8 -*-
"""Attempts to break claim 1: run B's closed cell and the free-stack cell with a wire at each end.  Every line: rate of the odd wave (closed cell) and gain in one slot, for one change at a time."""
import json
import sys
import time
import warnings

from c1_slot import *

warnings.filterwarnings("ignore")
part = sys.argv[1]
ne, p = (5, 4, 3), 4
res = {}


def show(title, cells, slot=True, rate=True, nset=14, **kw):
    t = time.time()
    k = dict(dict(ne=ne, p=p), **kw)
    g, d = slot_gain(cells, log=False, **k) if slot else ([None] * len(cells), None)
    if rate:
        rr = [dict(c, dr=[(e, h, a, ph, "cw") for e, h, a, ph, _ in c["dr"]]) for _, c in cells]
        r, d = floquet(rr, nset=nset, nkry=6, **k)
    else:
        r = [None] * len(cells)
    print("%s   (elements %s degree %d, steps per period %d, %.0f s)" % (title, k["ne"], k["p"], d.npp, time.time() - t), flush=True)
    for (n, c), a, b in zip(cells, g, r):
        print("   %-40s %s %s" % (n, "rate %8.4f turn %4.0f speed %.3f" % (b["rate"], b["turn"], b["speed"]) if b else "", "| slot: gain %.3f / %.3f speed %.3f at %4.0f nm, t %4.1f %s" % (*a["gain_38.864"], a["speed"], a["place"], a["time"], "DEAD" if a["dead"] else "") if a else ""), flush=True)
        res.setdefault(title, {})[n] = dict(slot=a, rate=b)
    json.dump(res, open("c1_break_%s.json" % part, "w"), indent=1)


def P_form(row):
    """the same cell with the other form of the fast voltage; amplitude so that the potential in the middle of the pumped gate is the same"""
    gS = stack(row["stack"])[0]
    n = 1 + row["lev"]["T"]
    f = float(stiff(1.0, gS)) / (math.sqrt(n) * float(stiff(n, gS)))
    return dict(row, form="P", dr=[(e, h, a * f, ph, w) for e, h, a, ph, w in row["dr"]])


if part == "a":
    for kw in (0, 20):
        c = cellB(kw=kw)
        show("run B, step of K %d nm: lengths" % kw, [("base", c)] + [("all lengths x %.2f" % f, scaled(c, f)) for f in (0.98, 1.02, 0.96, 1.04)] +
             [("length %d x %.2f" % (i + 1, f), dict(c, len=tuple(v * (f if j == i else 1) for j, v in enumerate(c["len"])))) for i in range(3) for f in (0.98, 1.02)])
    c = cellB(kw=20)
    show("run B: friction, viscosity, step width, form of the voltage",
         [("friction %.2f ps" % q, dict(c, tau=TAU * q / 0.85)) for q in (0.40, 0.60, 1.0)] + [("friction 0.40 ps, no pump", dict(cellB(0, kw=20), tau=TAU * 0.4 / 0.85))] + [("viscosity x %.1f" % q, dict(c, nu0=NU0 * q)) for q in (0.5, 2.0)] +
         [("step of K over %d nm" % q, cellB(kw=q)) for q in (10, 40, 60)] + [("form P (sharp step)", P_form(cellB(kw=0))), ("form P (20 nm)", P_form(c))] +
         [("density level %.3f" % q, dict(c, lev={"T": q})) for q in (0.20, 0.25)] + [("top gate at %.1f nm" % q, dict(c, stack=(q, 6, 50))) for q in (26.6, 29.4)] + [("S gates at %.1f nm" % q, dict(c, stack=(28, q, 50))) for q in (5.7, 6.3)])
elif part == "b":
    cs = [("run B sharp", cellB(kw=0)), ("run B 20 nm", cellB(kw=20)), ("run B 20 nm x 1.10", cellB(1.1, kw=20))]
    show("smoothing at the faces x 0.5", cs, sdiss=0.5)
    show("smoothing at the faces x 2 (half the time step)", cs, sdiss=2.0, cfl=0.5)
    show("half the time step", cs, cfl=0.5)
    show("degree 3", cs, ne=(8, 6, 4), p=3)
    show("degree 6", cs, ne=(4, 3, 2), p=6)
elif part == "c":
    for name, f in (("free stack", cellFree), ("fixed stack", cellFixed)):
        c = f(0.9, kw=20)
        show("wire at each end, %s, pump x 0.9, step of K 20 nm" % name,
             [("no pump", f(0, kw=20)), ("base", c), ("pump x 0.8", f(0.8, kw=20)), ("pump x 1", f(1.0, kw=20))] + [("all lengths x %.2f" % q, scaled(c, q)) for q in (0.98, 1.02)] +
             [("friction 0.40 ps", dict(c, tau=TAU * 0.4 / 0.85)), ("friction 0.40 ps, no pump", dict(f(0, kw=20), tau=TAU * 0.4 / 0.85)), ("form P", P_form(c))] +
             [("%g ohm um at each end" % q, dict(c, load=dict(c["load"], R=q))) for q in (20.0, 100.0, 200.0)] + [("wire's capacitance x %.1f" % q, dict(c, load=dict(c["load"], X=c["load"]["X"] * q))) for q in (1.5, 2.0)] +
             [("density kept at the wire's end, no head", dict(c, load=dict(c["load"], stress="density")))], rate=False)
elif part == "d":
    cs = [("run B sharp", cellB(kw=0)), ("run B 20 nm", cellB(kw=20)), ("run B 20 nm x 1.10", cellB(1.1, kw=20))]
    show("long run: 60 periods before the growth is read", cs, slot=False, nset=60)
