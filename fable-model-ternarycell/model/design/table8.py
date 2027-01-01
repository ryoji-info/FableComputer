# -*- coding: utf-8 -*-
"""table8.py (lane design): reads free8_*.npz (rows without noise) and makes
 - clock_table8.json: the table of clock sizes u(g), w(g) of PLAN8 2.1 (d) with g_1, g_2 (monotone interpolation, PCHIP) for each friction time (100 cells per half; the 200-cell table beside it);
 - tables8.json: everything of T0 (2.1), the tables of unequal arms and the trims (2.3), for both grids.
All numbers in steps s = |S|, theta = arg S, S as in PLAN8 1.3 from the four held states.  Read end 42.864."""
import json
import math
import os

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
J = 1                                                                              # read end 42.864
c2 = lambda z: [float(np.real(z)), float(np.imag(z))]
VOLT = lambda lev: 240 + 256.7 * lev + 290.0 * (math.sqrt(1 + lev) - 1)              # mV on an S gate for a level: a n + b sqrt(n) through the four voltages of Part VII, Table 4 (158, 240, 319, 617 mV at -0.20, 0, 0.20, 1.00); arithmetic


def load(ps, N):
    f = os.path.join(HERE, "free8_%02d_%d.npz" % (round(100 * ps), N))
    if not os.path.exists(f):
        return None
    z = np.load(f)
    return dict(y0=z["y0"], y1=z["y1"], u0=z["u0"], h0=z["h0"], u1=z["u1"], h1=z["h1"], yr=z["yr"], gr=z["gr"], m0=json.loads(str(z["meta0"])), m1=json.loads(str(z["meta1"])))


def tables(ps, N):
    d = load(ps, N)
    if d is None:
        return None
    y0, y1, m0, m1 = d["y0"], d["y1"], d["m0"], d["m1"]
    ix = lambda m, **kw: [i for i, q in enumerate(m) if all(q.get(k) == v for k, v in kw.items())]
    held = {kd + lv: y0[ix(m0, group="held", kind=kd, lev=lv)[0], :, J] for kd in "PN" for lv in "HL"}
    a = {k: v[1:].mean() for k, v in held.items()}
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    th, s = float(np.angle(S)), float(abs(S))
    v = lambda z: np.asarray(z) * np.exp(-1j * th) / s                                # along + i across, in steps
    o = dict(friction_ps=ps, cells_per_half=N, step=s, theta_deg=math.degrees(th), a={k: c2(q) for k, q in a.items()}, zeros=dict(H=c2(v(a["PH"] + a["NH"])), L=c2(v(a["PL"] + a["NL"]))))
    o["mirror"] = {k: float(np.abs(held["N" + k][1:] + held["P" + k][1:]).max() / s) for k in "HL"}
    aX = dict(H=a["PH"], L=a["PL"])
    o["histories"] = {}
    for nm in ("on_off", "sign"):
        e = np.array([v(y0[i, 3, J] - m0[i]["g"][3] * aX[m0[i]["lev"]]) for i in ix(m0, group="hist_" + nm)])
        o["histories"][nm] = dict(largest_along=float(abs(e.real).max()), largest_across=float(abs(e.imag).max()))
    # a weight that changes: cell of trit t1 in slot 1, t2 in slot 2; arms P and N with their level changes
    ch = {(m0[i]["lev"], m0[i]["sg"]): y0[i, 2, J] for i in ix(m0, group="change")}        # first slot after the change
    kindsets = {"+1": ("H", "L"), "-1": ("L", "H"), "0h": ("H", "H"), "0l": ("L", "L")}
    o["weight_change"] = {}
    for sg, nm in ((1.0, "g_plus"), (-1.0, "g_minus")):
        worst, lst = [0.0, 0.0], []
        for q1, (p1, n1) in kindsets.items():
            for q2, (p2, n2) in kindsets.items():
                yP = sg * aX[p2] if p1 == p2 else ch[(p1 + p2, sg)]
                yN = -sg * aX[n2] if n1 == n2 else -ch[(n1 + n2, sg)]                       # N by the mirror
                e = v(yP + yN - sg * (aX[p2] - aX[n2]))
                lst.append([q1, q2, float(e.real), float(e.imag)])
                worst = [max(worst[0], abs(e.real)), max(worst[1], abs(e.imag))]
        o["weight_change"][nm] = dict(largest_along=float(worst[0]), largest_across=float(worst[1]), pairs=lst)
    o["change_arm"] = {k + ("+" if sg > 0 else "-"): c2(v(q - sg * aX[k[1]])) for (k, sg), q in ch.items()}
    # clock sizes
    g = np.round(np.arange(0, 1.0001, 0.05), 10)
    yH, yL = np.zeros(21, complex), np.zeros(21, complex)
    for i in ix(m0, group="size"):
        k = int(round(m0[i]["c"] / 0.05))
        (yH if m0[i]["lev"] == "H" else yL)[k] = y0[i, 3, J]
    yH[-1], yL[-1] = a["PH"], a["PL"]
    uw = v(yH - yL)
    inv = PchipInterpolator(uw.real, g)
    g1, g2 = float(inv(1 / 3)), float(inv(2 / 3))
    gr = d["gr"]
    fu, fw = PchipInterpolator(g, uw.real), PchipInterpolator(g, uw.imag)
    k = np.round(gr[1:] / 0.05).astype(int)
    e = v(d["yr"][0, 1:, J] - d["yr"][1, 1:, J]) - uw[k]
    o["clock_sizes"] = dict(g=g.tolist(), u=uw.real.tolist(), w=uw.imag.tolist(), changing_largest_difference=float(abs(e.real).max()), changing_largest_difference_across=float(abs(e.imag).max()), g_1=g1, g_2=g2,
                            u_at_one_third=float(fu(1 / 3)), u_at_two_thirds=float(fu(2 / 3)), w_at_g1=float(fw(g1)), w_at_g2=float(fw(g2)), y_H=[c2(q) for q in yH], y_L=[c2(q) for q in yL])
    # the weight on the inner gate alone
    o["inner_only"] = []
    for ou in (0.2, 0.6, 1.0):
        p, m = (y0[ix(m0, group="inner", o=ou, si=x)[0], 1:, J].mean() for x in (1.0, -0.2))
        o["inner_only"].append(dict(outer_level=ou, step_fraction=float(abs(p - m) / s), angle_deg=float(np.degrees(np.angle((p - m) / S))), zeros=dict(high=[0.0, 0.0], low=[0.0, 0.0]),
                                    speed=float(max(d["u0"][ix(m0, group="inner", o=ou, si=x)[0]].max() for x in (1.0, -0.2))), density_min=float(min(d["h0"][ix(m0, group="inner", o=ou, si=x)[0]].min() for x in (1.0, -0.2)))))
    hh = [ix(m0, group="held", kind="P", lev=k)[0] for k in "HL"]
    o["speed"], o["density_min"] = float(d["u0"][hh].max()), float(d["h0"][hh].min())
    # unequal arms
    E = [-0.02, -0.01, 0.0, 0.01, 0.02]
    ye = {(e_, k): y1[ix(m1, group="eps", eps=e_, lev=k)[0], 3, J] for e_ in E for k in "HL"}
    o["U_table"] = [dict(kind=kd, level_set=k, eps=e_, g=gg, y=c2(gg * (1 if kd == "P" else -1) * ye[(e_, k)]), speed=float(d["u1"][ix(m1, group="eps", eps=e_, lev=k)[0]].max()), density_min=float(d["h1"][ix(m1, group="eps", eps=e_, lev=k)[0]].min()), lost=False)
                    for kd in "PN" for k in "HL" for e_ in E for gg in (1, -1)]
    o["eps_arm"] = {k: [c2(v(ye[(e_, k)] - ye[(0.0, k)])) for e_ in E] for k in "HL"}
    o["U_cells"] = []
    for eP in E:
        for eN in E:
            for tr, (p, n) in (("+1", "HL"), ("-1", "LH"), ("0 zero-high", "HH"), ("0 zero-low", "LL")):
                z = v(ye[(eP, p)] - ye[(eN, n)])
                o["U_cells"].append(dict(eps_P=eP, eps_N=eN, trit=tr, g=1, v=float(z.real), w=float(z.imag)))
    o["trim"] = []
    for eP in (-0.02, -0.01, 0.01, 0.02):
        for k, nm in (("H", "zero-high"), ("L", "zero-low")):
            ii = ix(m1, group="trim", eps=eP, lev=k)
            x = np.array([m1[i]["d"] for i in ii] + [0.0])
            z = np.array([v(y1[i, 3, J] - ye[(0.0, k)]) for i in ii] + [v(ye[(eP, k)] - ye[(0.0, k)])])
            j = np.argsort(x)
            x, z = x[j], z[j]
            uu = np.array([d["u1"][i].max() for i in ii] + [d["u1"][ix(m1, group="eps", eps=eP, lev=k)[0]].max()])[j]
            hhh = np.array([d["h1"][i].min() for i in ii] + [d["h1"][ix(m1, group="eps", eps=eP, lev=k)[0]].min()])[j]
            f, fi = PchipInterpolator(x, z.real), PchipInterpolator(x, z.imag)
            cr = [i for i in range(len(x) - 1) if z[i].real * z[i + 1].real <= 0]
            r = dict(eps_P=eP, zero=nm, untrimmed=[float(f(0)), float(fi(0))], scan_d=x.tolist(), scan_v=z.real.tolist(), scan_w=z.imag.tolist())
            if cr:
                cr = min(cr, key=lambda i: abs(x[i]))
                d0 = float(brentq(f, x[cr], x[cr + 1]))
                other = "L" if k == "H" else "H"
                zc = v(ye[(0.0, k)] - ye[(0.0, other)]) + 1j * float(fi(d0))                 # arm P trimmed against the nominal N arm at the other levels
                r.update(d=d0, mV=VOLT((1.0 if k == "H" else -0.2) + d0) - VOLT(1.0 if k == "H" else -0.2), w_left=float(fi(d0)), speed=float(PchipInterpolator(x, uu)(d0)), density_min=float(PchipInterpolator(x, hhh)(d0)))
                r["v_plus_cell" if k == "H" else "v_minus_cell"] = float(zc.real)
            else:
                r.update(d=None, w_left=None, speed=None, density_min=None)
            o["trim"].append(r)
    return o


if __name__ == "__main__":
    out = {}
    for ps in (0.85, 0.40):
        for N in (100, 200):
            t = tables(ps, N)
            if t is None:
                continue
            out["%.2f_%d" % (ps, N)] = t
            c = t["clock_sizes"]
            print("%.2f ps, %d cells: step %.5f, axis %.3f deg, zeros %s; mirror %.1e; histories on/off %.5f, sign %.5f; weight change %.5f / %.5f; speed %.4f density %.4f" % (
                ps, N, t["step"], t["theta_deg"], np.abs(np.array([t["zeros"]["H"], t["zeros"]["L"]])).max(), max(t["mirror"].values()), t["histories"]["on_off"]["largest_along"], t["histories"]["sign"]["largest_along"],
                t["weight_change"]["g_plus"]["largest_along"], t["weight_change"]["g_plus"]["largest_across"], t["speed"], t["density_min"]))
            print("   clock sizes u: %s" % " ".join("%.4f" % x for x in c["u"]))
            print("               w: %s" % " ".join("%+.4f" % x for x in c["w"]))
            print("   g_1 %.5f g_2 %.5f; u(1/3) %.4f u(2/3) %.4f; changing sizes: largest difference %.5f along %.5f across" % (c["g_1"], c["g_2"], c["u_at_one_third"], c["u_at_two_thirds"], c["changing_largest_difference"], c["changing_largest_difference_across"]))
            print("   inner gate alone: " + "; ".join("outer %.1f: %.4f of the step, %.2f deg, speed %.3f density %.3f" % (q["outer_level"], q["step_fraction"], q["angle_deg"], q["speed"], q["density_min"]) for q in t["inner_only"]))
            for k in "HL":
                print("   arm of length 1 + eps at %s against the nominal arm (along, across), eps -2 .. +2 %%: %s" % (k, "  ".join("%+.4f %+.4f" % tuple(q) for q in t["eps_arm"][k])))
            for q in t["trim"]:
                print("   trim eps %+.2f %-9s untrimmed %+.4f: %s" % (q["eps_P"], q["zero"], q["untrimmed"][0], "no zero within the range (v from %+.4f to %+.4f)" % (q["scan_v"][0], q["scan_v"][-1]) if q["d"] is None else "d %+.4f (%+.1f mV), w left %+.4f, speed %.3f, density %.3f" % (q["d"], q["mV"], q["w_left"], q["speed"], q["density_min"])))
    json.dump(out, open(os.path.join(HERE, "tables8.json"), "w"), indent=1)
    ct = {}
    for ps in (0.85, 0.40):
        k = "%.2f_100" % ps
        if k in out:
            c = out[k]["clock_sizes"]
            ct[str(ps)] = dict(g=c["g"], u=c["u"], w=c["w"], g_1=c["g_1"], g_2=c["g_2"], cells_per_half=100)
    json.dump(ct, open(os.path.join(HERE, "clock_table8.json"), "w"), indent=1)
