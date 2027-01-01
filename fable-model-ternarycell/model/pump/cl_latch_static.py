# COPY of part8\cloud\part8-cloud-rtd-pair\rtd-pair\runs-rtd\scripts\latch_static.py (record of the author's cloud task), made 2026-12-27 for lane pump; unchanged except this line; pkg= as in cl_pairread.py.
# -*- coding: utf-8 -*-
"""Two of Part IV's diodes in series on one supply (the latch form): its stable states against the supply level.
Diode law: Part IV's (rtdiv.variant(0.9333, 1.667, 2.218), a quarter of the device per diode), contact 12 ohm per diode.
usage: python3 -I latch_static.py pkg=<folder of fable-model-parametron>
"""
import sys
args = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
sys.path.insert(0, args["pkg"])
sys.dont_write_bytecode = True
import numpy as np
import cellbase
import rtdiv
IV = rtdiv.variant(*cellbase.IV)
AREA = float(args.get("area", "0.25"))
RHO = 0.012 / (AREA / 0.25)          # kohm, contact scales with 1/area


def idiode(v):
    """current (mA) of one diode with its contact in series, against the voltage across both (solve by bisection on the junction voltage)"""
    v = np.asarray(v, float)
    u = np.linspace(-0.2, 2.6, 28001)
    i = AREA * rtdiv.J(u, IV)
    vt = u + RHO * i                      # total voltage, monotonic? not necessarily; here it is (rho small)
    return np.interp(v, vt, i)


f = rtdiv.features(IV)
print("diode (a quarter of the device, area factor %.3f): peak %.2f mA at %.3f V, valley %.2f mA at %.3f V, steepest slope %.2f mS" %
      (AREA, AREA * f["Jp"], f["Vp"], AREA * f["Jv"], f["Vv"], AREA * f["g_min"]))
vx = np.linspace(0.0, 2.6, 26001)
print(" supply V | stable levels of the middle node (V) | step between the outer two (mV) | current (mA) | power (mW)")
for VL in (1.30, 1.40, 1.50, 1.55, 1.60, 1.65, 1.70, 1.80, 1.90, 2.00, 2.10, 2.20):
    m = vx <= VL
    x = vx[m]
    g = idiode(VL - x) - idiode(x)        # net current into the node
    s = np.where(np.sign(g[:-1]) != np.sign(g[1:]))[0]
    st = []
    for k in s:
        # stable if net current falls with the node voltage
        if g[k] > 0 and g[k + 1] <= 0:
            st.append(0.5 * (x[k] + x[k + 1]))
    cur = [float(idiode(v)) for v in st]
    step = (st[-1] - st[0]) * 1e3 if len(st) > 1 else 0.0
    print("  %.2f   | %s | %7.0f | %s | %s" % (VL, ", ".join("%.3f" % v for v in st), step, ", ".join("%.2f" % c for c in cur), ", ".join("%.2f" % (c * VL) for c in cur)))
