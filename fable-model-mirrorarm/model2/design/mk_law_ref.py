# -*- coding: utf-8 -*-
"""mk_law_ref.py (lane C, round 2): writes law_reference.json once (temporary name, then renamed) from t4_*.json (core.py) and lin2.py."""
import json, os, sys, time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from lin2 import *            # noqa
from lin2 import Lin, held, MC2, M220

out = os.path.join(H, "law_reference.json")
if os.path.exists(out):
    sys.exit("law_reference.json exists already; not written again")
t0 = time.time()
R = {}
for law in ("M", "G"):
    for ke in ("soft", "sharp"):
        p = os.path.join(H, "t4_%s_%s.json" % (law, ke))
        if os.path.exists(p):
            for q in json.load(open(p))["rows"]:
                R[(law, ke, q["clock"], q["cells_per_half"])] = q
val = {}
for law in ("M", "G"):
    e = {}
    for A in (0.02, 0.06, 0.002, 0.10, 0.14):
        c = {n: R[(law, "soft", A, n)] for n in (100, 200, 400) if (law, "soft", A, n) in R}
        fin = c[max(c)]
        e["%.3f" % A] = dict(R2=round(fin["R2"], 5), odd_1THz=round(fin["size_1THz_odd"], 6), even_2THz=round(fin["size_2THz_even"], 6), odd_1THz_re_im=[round(v, 6) for v in fin["y1_odd"]], even_2THz_re_im=[round(v, 6) for v in fin["y2_even"]],
                             cells_per_half=max(c), on_other_grids={str(n): dict(R2=round(c[n]["R2"], 5), odd_1THz=round(c[n]["size_1THz_odd"], 6), even_2THz=round(c[n]["size_2THz_even"], 6)) for n in c if n != max(c)},
                             with_the_sharp_edge_of_K_of_round_1={str(n): dict(R2=round(R[(law, "sharp", A, n)]["R2"], 5), odd_1THz=round(R[(law, "sharp", A, n)]["size_1THz_odd"], 6), even_2THz=round(R[(law, "sharp", A, n)]["size_2THz_even"], 6)) for n in (100, 200) if (law, "sharp", A, n) in R},
                             largest_speed=round(fin["umax"], 5), lowest_density=round(fin["density_min"], 5))
    val[law] = e
dec = {}
for ke in ("soft", "sharp"):
    d = {}
    for nm, row, k in (("no_contact", {}, 0.0), ("kappa_0", dict(gc=0.7258, lc=220.0), 0.0), ("kappa_0.45", dict(gc=0.7258, lc=220.0), 0.45), ("kappa_1", dict(gc=0.7258, lc=220.0), 1.0)):
        z = [Lin(row, n, "mirror", ke, k).free() for n in (100, 200, 400)]
        d[nm] = dict(rate_per_ps=round(z[-1].real / F0, 5), frequency_THz=round(z[-1].imag / (2 * math.pi * F0), 5), on_100_and_200_cells=[round(v.real / F0, 5) for v in z[:2]])
    dec["edge_10_nm" if ke == "soft" else "sharp_edge_of_round_1"] = d
CASES = [("quarter, R = 0, level 0", dict(R=0.0), "quarter"), ("quarter, R = 150 ohm um, level 0", dict(R=150.0), "quarter"), ("M220 (M0 with c220), level 0", held(dict(M220, Si=(0.0, 0.0)), 0), "mirror"), ("M220, bit 0", held(M220, 0), "mirror"), ("M220, bit 1", held(M220, 1), "mirror"),
         ("MC2, bit 0", held(MC2, 0), "mirror"), ("MC2, bit 1", held(MC2, 1), "mirror"), ("mirrored arm of M220 without a contact, level 0", {}, "mirror")]
noi = []
for nm, row, g in CASES:
    e = dict(case=nm)
    for lab, ke, k in (("model of round 2 (kappa 0.45, 10-nm edge)", "soft", 0.45), ("model of round 1 (kappa 0, sharp edge)", "sharp", 0.0)):
        if g == "quarter" and ke == "sharp":
            continue
        v = [Lin(row, n, g, ke, k).noise((0.0, 15.0), 40.0) for n in (200, 400)]
        e[lab] = dict(without_smoothing=round(v[1][0], 6), smoothed_15nm=round(v[1][1], 6), ratio=round(v[1][1] / v[1][0], 4), on_200_cells=[round(x, 6) for x in v[0]])
    if g == "quarter":
        v = Lin(row, 400, g, "soft", 0.0).noise((0.0, 15.0), 40.0, quiet_nm=0.0)
        e["with random stress up to the source end"] = dict(without_smoothing=round(v[0], 6), smoothed_15nm=round(v[1], 6))
    noi.append(e)
for a, b in ((3, 4), (5, 6)):
    k = "model of round 2 (kappa 0.45, 10-nm edge)"
    noi.append(dict(case=("M220" if a == 3 else "MC2") + ", root mean square of the two bits", **{k: {q: round(math.sqrt((noi[a][k][q] ** 2 + noi[b][k][q] ** 2) / 2), 6) for q in ("without_smoothing", "smoothed_15nm")}}))
J = dict(
    status="READY", made=time.strftime("%Y-%m-%d %H:%M:%S"), by="lane C (design), round 2; one program (core.py in time, lin2.py linear)",
    model="PLAN2.md, section 1, friction time 0.85 ps, 353 K. Laws M and G as 1.1, contact as 1.2, edge of the stiffness as 1.3, noise as 1.4, read as 1.5.",
    T4_second_harmonic=dict(
        definition=["Mirrored arm, Part VI's lengths 136.056 / 85.290 / 136.056 nm per half, stack 5/5/5, no contact, all levels 0, clock on TL (-1) and TR (+1), form V, held, no noise; row from rest at the start of slot 0; third slot; read period of one carrier period that ends 42.864 after the start of that slot; 0.85 ps; 10-nm edge of K.",
                    "Phasor of a quantity g(t) at n THz: 2i/T0 x integral over the read period of g(t) exp(-i n w0 (t + 150)) dt, with t from the start of slot 0 (so a sine of the carrier has the phasor 1). Sizes do not depend on this choice of the time origin.",
                    "odd_1THz = |y1(+L) - y1(-L)| / 2, y1 the 1-THz phasor of y (PLAN2 1.5; Part VI's y = h - h_ref at the wall gives the same to 1e-4).",
                    "even_2THz = |y2(+L) + y2(-L)| / 2, y2 the 2-THz phasor of the density at the wall (extrapolated from the last two grid cells with 1.5 and -0.5; the fast voltage has no 2-THz part).",
                    "R2 = even_2THz / odd_1THz^2."],
        values_law_M=val["M"], values_law_G=val["G"],
        ratio_G_over_M={k: round(val["G"][k]["R2"] / val["M"][k]["R2"], 4) for k in val["M"]},
        note="The plan asks for the clocks 0.020 and 0.060; 0.002, 0.100 and 0.140 are given beside them. 'cells_per_half' names the grid of the value."),
    T6_free_decay=dict(
        definition=["Free odd wave (density odd, flow even about x = 0) of the mirrored 5/5/5 arm with Part VI's lengths at rest, all levels 0, 0.85 ps; contact c220: l_c = 220 nm, g_c = 0.7258.",
                    "Complex frequency s of the undriven linear equations on the staggered grid without numerical smoothing (lin2.py, Lin.free); rate_per_ps = Re s / 0.24735 (amplitude, not power). The same under both laws, because a small wave at rest is the same.",
                    "Gamma(x) = kappa G_c(x) v_F^2 / (2 m_s)."],
        round_1_gain_subagent={"no_contact": -0.763, "kappa_0": -0.823, "kappa_1": -1.025}, **dec),
    T5_linear_noise_of_the_read=dict(
        definition=["Root mean square per quadrature of the phasor y of the read (one carrier period; PLAN2 1.5) at rest, no clock, cell 1 um wide, 353 K. Mirror: odd part of the two ends. Other widths: divide by the square root of W in um.",
                    "Linear equations on the staggered grid without numerical smoothing (lin2.py, Lin.noise; 400 cells per half or per quarter cell; frequencies up to 40 THz and a tail). Sources: random force with 1/tau + Gamma, random stress, random current of the side contact or random voltage of the series contact, strengths by the fluctuation-dissipation theorem.",
                    "without_smoothing: every grid cell has its own random numbers. smoothed_15nm: unit white noise smoothed along x with a Gaussian of standard deviation 15 nm (raw numbers beyond both ends, long waves keep their strength), then multiplied by the local strength.",
                    "Quarter cell: at x = 0 the normal stress is kept, phi - (m/h) P = - Z q + V_n (the form behind the reference values 0.008232 and 0.005795 of round 1); no random stress within 15 nm of x = 0. With random stress up to x = 0 the numbers are nearly the same (given).",
                    "The model's viscous force is P_x and not (m P)_x / m. Where the density has steps (levels) this is not a pure loss, so these numbers differ by up to 2 % from the fluctuation-dissipation formula used for fdt_mirror.json of round 1."],
        values=noi),
    seconds=round(time.time() - t0, 1))
tmp = out + ".tmp"
json.dump(J, open(tmp, "w", encoding="utf-8"), indent=1, allow_nan=False)
os.replace(tmp, out)
print("written", out, J["made"])
print(json.dumps(dict(T4={l: {k: (v["R2"], v["odd_1THz"], v["even_2THz"], v["cells_per_half"]) for k, v in val[l].items()} for l in val}, T6=dec), indent=0))
for e in noi:
    print(e["case"], {k[:16]: (v["without_smoothing"], v["smoothed_15nm"], v.get("ratio")) for k, v in e.items() if isinstance(v, dict)})
