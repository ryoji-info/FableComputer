# -*- coding: utf-8 -*-
"""u4_line_pump.py (lane pump, U4): (1) the pump current of an unloaded pair at finer steps in both integrators (which reading is right: 6.51 or 6.27 mA at 0.94 V, 25 %) ; (2) what the pump gives a line pair with its load (cells of u2_load2.json).
written: u4_line_pump.json, printed: u4_line_pump.out"""
import json, math, os, time
import numpy as np
import p4_cellbase as cb, p4_fdtd3 as fd, p4_rtdiv as rt
import u4_points as up
import u2_load as ul
HERE = os.path.dirname(os.path.abspath(__file__))
out = dict(what=__doc__.split("\n")[0], steps=[], line=[])
for dt in (0.0025, 0.001, 0.0005):
    r = up.pump_of(0.94, 0.25, 0.0542, dt=dt)
    out["steps"].append(dict(engine="mine", dt_fs=dt * 1e3, **r))
    print("mine    step %.2f fs: %.3f mA at the pump, %+.4f mW, %.2f mA direct" % (dt * 1e3, r["pump_mA"], r["pump_real_mW"], r["direct_mA"]), flush=True)
for dt in (0.0025, 0.00125):
    f = fd.PairFabric(1, 1, N=4, dt=dt, iv=rt.variant(*cb.IV), **cb.CELL_F)
    h = np.array([1.0, -1.0]).reshape(1, 1, 2)
    w = fd.W0 * 1.076
    n0, n1, a2, a0 = int(40 / dt), int(round((40 + 20 / 1.076) / dt)), 0.0, 0.0
    for i in range(n1):
        t = (i + 1) * dt
        v = np.array([[0.94 * 0.5 * (1 - math.cos(math.pi * min(t / 3.0, 1.0))) * (1 + 0.25 * math.cos(2 * w * t + 0.25 * math.pi))]])
        f.step(v, -0.0542 * h * math.cos(w * t))
        if i >= n0:
            I = float(np.asarray(f.supply_current(v))[0, 0])
            a2 += I * np.exp(-1j * (2 * w * t + 0.25 * math.pi)); a0 += I
    I2 = 2 * a2 / (n1 - n0)
    out["steps"].append(dict(engine="Part IV", dt_fs=dt * 1e3, pump_mA=abs(I2), pump_real_mW=0.5 * 0.235 * I2.real, direct_mA=a0 / (n1 - n0)))
    print("Part IV step %.2f fs: %.3f mA at the pump, %+.4f mW, %.2f mA direct" % (dt * 1e3, abs(I2), 0.5 * 0.235 * I2.real, a0 / (n1 - n0)), flush=True)
for q in json.load(open(os.path.join(HERE, "u2_load2.json")))["rows"]:
    if q.get("works"):
        kw = dict(GL=q["load_mS"], CL=q["load_fF"], **ul.cell_with(q["load_mS"], q["load_fF"]))
        r = up.pump_of(q["V"], 0.25, 0.1, dt=0.001, **kw)
        out["line"].append(dict(friction_ps=q["friction_ps"], cells=q["cells"], V=q["V"], **r))
        print("line pair, %s ps, %d cells, %.3f V: pump %.2f mA, %.3f mVA, %+.4f mW ; level %.0f mV ; common to the pads %.0f mV at the pump" % (q["friction_ps"], q["cells"], q["V"], r["pump_mA"], r["pump_mVA"], r["pump_real_mW"], r["level_mV"], r["pads_common_at_the_pump_mV"]), flush=True)
json.dump(out, open(os.path.join(HERE, "u4_line_pump.json"), "w"), indent=1)
print("written", time.strftime("%Y-%m-%d %H:%M:%S"))