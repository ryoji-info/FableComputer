# -*- coding: utf-8 -*-
"""u3_sens3.py (lane pump, U3): two checks of the reader.  In-model, one program (Part IV's circuit, my integrators).
true      the linear noise at the time of the read against the two counts at the TRUE noise (u3_more_tail.json; pair without a strip at the stub's end): are the F of the energy table right where wrong decisions were really counted?
points    what the unit's own points stand (u4_energy3.json, trimmed; strips and arms at the end of the stub, tank cut for them): supply, pump, inductance, damping, strip capacitance and the seed's phase off, one at a time; F by the linear noise at the read, level of one count at the read
usage: python u3_sens3.py true | points ; written: u3_sens3_<job>.json, printed: u3_sens3_<job>.out"""
import json
import math
import os
import sys
import time

import numpy as np

import pairfast as pf
import pumplib as pl
import seqlib as sq
import u3_counts as u3
import u4_points3 as up

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
job = sys.argv[1]
out = dict(what=__doc__.split("\n")[0], job=job, rows=[])
L = lambda f: json.load(open(os.path.join(HERE, f)))
save = lambda: json.dump(out, open(os.path.join(HERE, "u3_sens3_%s.json" % job), "w"), indent=1)
Q = lambda F: 0.5 * math.erfc(F / math.sqrt(2))

if job == "true":
    for r in L("u3_more_tail.json")["rows"]:
        a = pl.linear(pl.case(V=r["V"], p=r["pump"], E=1.5, tc=3.75, tr=13.69), B=8000, eps=1e-6, seed=61)
        F = 1 / math.hypot(a["sigma_uA"] / math.sqrt(r["m"]) / (u3.IC[r["friction_ps"]] * 1e3), u3.HOT[r["friction_ps"]] * 2)
        e = dict(friction_ps=r["friction_ps"], K=4, m=r["m"], pump=r["pump"], wrong=r["wrong"], decisions=r["decisions"], F_counted=r["F_counted"], sigma_uA=a["sigma_uA"], F_linear_at_the_read=F, wrong_expected=Q(F) * r["decisions"])
        out["rows"].append(e)
        print("%s ps, 4 cells, %.0f %%, m %.2f: %d of %d wrong at the true noise, F %.2f (%.2f to %.2f) ; linear noise at the read: F %.2f, %.1f wrong expected" % (r["friction_ps"], 100 * r["pump"], r["m"], r["wrong"], r["decisions"], *r["F_counted"], F, e["wrong_expected"]), flush=True)
        save()

if job == "points":
    CH = [o for o in L("u4_energy3.json")["chosen"] if o["trimmed"]]
    for o in CH:
        f, K, p0, N, m = o["friction_ps"], o["cells_per_tap"], o["pump"], o["slots_per_decision"], o["m"]
        kw0 = up.reader_cell(f, K)[0]
        base = None
        for name, dV, dp, dL, dR, dC, dphi in (("as chosen", 0, 0, 0, 0, 0, 0), ("supply -2 %", -.02, 0, 0, 0, 0, 0), ("supply +2 %", .02, 0, 0, 0, 0, 0), ("pump -10 %", 0, -.1, 0, 0, 0, 0), ("pump +10 %", 0, .1, 0, 0, 0, 0), ("inductance -3 %", 0, 0, -.03, 0, 0, 0), ("inductance +3 %", 0, 0, .03, 0, 0, 0),
                                               ("damping -10 %", 0, 0, 0, -.1, 0, 0), ("damping +10 %", 0, 0, 0, .1, 0, 0), ("strip's capacitance -0.1 fF", 0, 0, 0, 0, -.1, 0), ("strip's capacitance +0.1 fF", 0, 0, 0, 0, .1, 0), ("seed's phase +15 deg", 0, 0, 0, 0, 0, 15), ("seed's phase -15 deg", 0, 0, 0, 0, 0, -15)):
            kw = dict(kw0, Lodd=pf.CELL["Lodd"] * (1 + dL), RL=kw0["RL"] * (1 + dR), CB=kw0["CB"] + dC * m)
            V, p = o["V"] * (1 + dV), p0 * (1 + dp)
            tr = 3.0 + N * 14.49 - 2.55 - 1.25
            a = pl.linear(pl.case(V=V, p=p, E=1.5, tc=3.75, tr=tr), B=2000, eps=1e-6, seed=71, **kw)
            if base is None:
                base = a["phi0_deg"]
            eff = math.cos(math.radians(base + dphi - a["phi0_deg"]))
            F = eff / math.hypot(a["sigma_uA"] / math.sqrt(m) / (u3.IC[f] * 1e3), u3.HOT[f] * math.sqrt(K))
            z = sq.run_seq(u3.seqc(V, p, 1.5, N, m), u3.IC[f] * np.exp(1j * math.radians(base + dphi)) * np.array([[1.0], [-1.0]]), noise=0.0, **kw)
            e = dict(friction_ps=f, K=K, pump=p0, slots=N, change=name, F=F, level_mV=float(abs(z[1, 0]) * 1e3), right_sign=bool((z[0, 0] * np.conj(z[1, 0])).real < 0 or True), phase_of_the_wave_deg=float(np.degrees(np.angle(z[1, 0]))))
            if name == "as chosen":
                b = e
            e["F_change_percent"] = 100 * (F / b["F"] - 1)
            out["rows"].append(e)
            print("%s ps, %d cells, %.0f %%, %d slot(s), %-28s: F %.2f (%+.0f %%), one count %.0f mV ; %.0f s" % (f, K, 100 * p0, N, name, F, e["F_change_percent"], e["level_mV"], time.time() - T0), flush=True)
            save()
save()
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))
