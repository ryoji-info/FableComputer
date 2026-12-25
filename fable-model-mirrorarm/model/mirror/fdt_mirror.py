# -*- coding: utf-8 -*-
"""C1: writes fdt_mirror.json, the linear thermal noise of the read of a mirrored arm (lane C, 23 December 2026).  Method and definitions: lin.py, sigma()."""
import json
import os
import time

import numpy as np

from lin import *            # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
CON = {"none": 0.0, "c50": 50.0, "c220": 220.0}
t0 = time.time()


def one_end(sig_i, gc, lc, X=40.0):
    """rms per quadrature of y(+L) alone and of the even part [y(+L)+y(-L)]/2: a current into one end is half an odd and half an even wave"""
    c = Half(sig_i, 0.0, MAIN, gc, lc, passive=True)
    x, w = fgrid(X)
    s = 1j * W0 * x
    o, e = c.answer(s, "odd"), c.answer(s, "even")
    cf = np.abs(o["cf"]) ** 2
    out = []
    for Z in ((o["ZD"] + e["ZD"]).real / 2, e["ZD"].real / 2):
        f = Z * cf
        out.append(math.sqrt(4 * THETA1 * F0 * float((w * f * w_read(x)).sum() + f[-1] / (math.pi ** 2 * X))))
    return out


rows, tab = [], {}
for name, lc in CON.items():
    gc = {"none": 0.0, "c50": 0.1650, "c220": 0.7258}[name]
    for lev, tag in ((0.0, "level0"), (-0.20, "bit0"), (0.40, "bit1")):
        a = sigma("mirror", lev, gc=gc, lc=lc, detail=True)
        b = sigma("mirror", lev, gc=gc, lc=lc, dx=0.0004, X=60.0)
        m = sigma("mirror", lev, gc=gc, lc=lc, passive=False)
        e1, ev = one_end(lev, gc, lc)
        rows.append(dict(contact=name, l_c_nm=lc, g_c=gc, Si=lev, state=tag, sigma=a["sigma"], sigma_at_W_0p686=a["sigma"] / math.sqrt(0.686), share_of_the_frequencies_above_40_f0=a["tail"], smallest_ReZ=a["smallest_ReZ"],
                         check_finer_steps_and_60_f0=b / a["sigma"], with_the_models_own_stress=m, one_end_y_right_alone=e1, even_part_of_the_two_ends=ev))
        tab.setdefault(name, {})[tag] = a["sigma"]
        print("%-5s Si %+.2f: %.6f (W 0.686: %.6f)  finer/this %.6f  model's own stress %.6f  one end %.6f  even part %.6f  %.0f s" % (name, lev, a["sigma"], a["sigma"] / math.sqrt(0.686), b / a["sigma"], m, e1, ev, time.time() - t0), flush=True)
q = {("%+.2f" % l): {("%g" % R): sigma("quarter", l, R=R) for R in (0.0, 57.2, 150.0)} for l in (0.0, -0.20, 0.40)}
print("quarter cell, level 0, R = 0:", q["+0.00"]["0"], " over sqrt 2:", q["+0.00"]["0"] / math.sqrt(2))
out = dict(
    what="Linear thermal noise of the read of a mirrored arm, for lanes A and B (plan, sections 2 and 4). Lane C, own program lin.py / fdt_mirror.py. One program; nothing here was run in time.",
    made=time.strftime("%Y-%m-%d %H:%M:%S"),
    definition=["output y = [y(+L) - y(-L)]/2 with y(+-L) = h - h_ref at the two closed ends; read phasor Z over one carrier period, y = Im(Z exp(i w0 t)); the number is the root mean square per quadrature, sqrt(<|Z|^2>/2)",
                "cell width W = 1 um, 353 K; for another width multiply by 1/sqrt(W in um): 1.2074 at 0.686 um",
                "at rest (no clock), linear, no drift; main cell's lengths (136.056 / 85.290 / 136.056 nm on each side); level on Si as given, SoL = SoR = 0; side contact of the plan's section 3 with its own thermal noise (R_c 150 ohm um, W 0.686 um for g_c)",
                "method: fluctuation-dissipation theorem as in ..\\contact\\ref\\noise_fdt.py. A current I/2 into the right end and -I/2 into the left end does the work V I, V the odd part of the terminal potential phi - P/m; one-sided density of V: 4 theta Re(V/I). Friction, viscosity and the shunt all sit in Re(V/I), so all three noises are in the number",
                "read as in noise_fdt.py, reading 'pres', 'wave': the density at the wall that belongs to the wave, V/(m K + nu^ s/m). A code that reads the density of the last grid cell sees in addition the random stress right at the wall, which grows with the resolution and is no property of the wave",
                "stress at the density steps: passive form (1/m) d(m P)/dx, as in noise_fdt.py; the theorem put on the model's own dP/dx is given beside it (it is not strictly valid at a density step; at level 0 the two are the same)",
                "without a contact the odd wave has a node of the potential in the middle: the number is the quarter cell's at R = 0 divided by sqrt(2) (both rows of this file show it)"],
    theta_1um=THETA1, sigma=tab, rows=rows, check_quarter_cell=dict(note="same program, quarter cell; reference (noise_fdt.json, sigma, pres, wave): level +0.00: 0.008232, 0.006870, 0.005795 at R = 0, 57.2, 150 ohm um", values=q))
fn = os.path.join(HERE, "fdt_mirror.json")
json.dump(out, open(fn + ".tmp", "w", encoding="utf-8"), indent=1)
os.replace(fn + ".tmp", fn)
print("written", fn, "%.0f s" % (time.time() - t0))
