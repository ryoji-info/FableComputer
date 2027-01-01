# -*- coding: utf-8 -*-
"""p3_scale8.py (lane physics, Part VIII): how the scale of a row on strips that are not held depends on the data, read from the kinetic runs k2 (cl_k2_85.json, cl_k2_40.json; the cloud task's program run here).
Sign input with zero cells split evenly: the arms of a row depend on the count alone (compositions A 1, A 4, A 16; D is count 4 made in another way).  Bursts on or off: B 4 = count 4 with the 12 other bursts off.
For a reader set on the scale at count 4 with all bursts on: error of a count (steps) at the other compositions; for bursts on or off the scale is taken as linear in the share of arms that have their burst (inferred), worst case and rms over random data.
written: p3_scale8.json ; printed: p3_scale8.out"""
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(8)
out = []
for t, t2 in (("0.85", "85"), ("0.40", "40")):
    f = os.path.join(HERE, "cl_k2_%s.json" % t2)
    if not os.path.exists(f):
        print(t, "not run yet")
        continue
    d = json.load(open(f))
    for load in d["loads"]:
        r = {q["comp"]: complex(*q["read"]) / q["count"] for q in d["rows"] if q["load"] == load}
        v = {q["comp"]: q["strip_mV"] / q["count"] for q in d["rows"] if q["load"] == load}
        s0 = r["A 4"]
        ax = np.conj(s0) / abs(s0)
        al = {k: (z * ax).real / abs(s0) for k, z in r.items()}                  # scale along the row's own axis, over that of A 4
        sh = d["n_arms"] * d["C_src_fF"] / (d["n_arms"] * d["C_src_fF"] + load)
        e = dict(friction_ps=t, load_fF=load, share_of_the_free_voltage=sh, scale_at_count_4=abs(s0), turn_deg=math.degrees(np.angle(s0)), scale_over_that_at_count_4=al, strip_mV_per_count=v["A 4"],
                 sign_input_error_at_count_16_steps=16 * (al["A 16"] - 1), sign_input_same_count_other_cells_steps=4 * (al["D"] - 1))
        # bursts on or off: the scale falls with the share of arms without a burst; B 4 has 12 of 16 cells off
        slope = (1 - al["B 4"]) / 0.75
        t_ = rng.integers(-1, 2, (200000, 16))
        b = rng.integers(0, 2, (200000, 16))
        c = (t_ * b).sum(1)
        off = 1 - b.mean(1)
        err = c * (1 - slope * off)                                             # read with the scale of "all on" set to 1
        k = (err * c).sum() / (c * c).sum()                                     # best single scale
        dv = err / k - c
        e["on_or_off_scale_lost_with_12_of_16_off"] = 1 - al["B 4"]
        e["on_or_off_rms_error_random_steps"], e["on_or_off_largest_error_random_steps"] = float(np.sqrt((dv ** 2).mean())), float(np.abs(dv).max())
        out.append(e)
        print("%s ps, %4.0f fF (the strip follows %3.0f %%): scale %.4f, turned %+.1f deg ; %.3f mV per count ; sign input: count 16 off by %+.3f steps, count 4 made of other cells by %+.4f ; bursts on or off: scale %.1f %% smaller with 12 of 16 off ; random data with one best scale: rms %.3f, largest %.3f steps" % (
            t, load, 100 * sh, abs(s0), e["turn_deg"], v["A 4"], e["sign_input_error_at_count_16_steps"], e["sign_input_same_count_other_cells_steps"], 100 * e["on_or_off_scale_lost_with_12_of_16_off"], e["on_or_off_rms_error_random_steps"], e["on_or_off_largest_error_random_steps"]))
json.dump(dict(rows=out, written=time.strftime("%Y-%m-%d %H:%M:%S"), label="kinetic check (one program); random data: arithmetic"), open(os.path.join(HERE, "p3_scale8.json"), "w"), indent=1)
