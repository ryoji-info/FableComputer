# -*- coding: utf-8 -*-
"""d2_write.py (lane C, round 3): analogue_reference.json from d2_tables_85.npz, d2_tables_40.npz (runs, 200 cells per half) and the linear noise at rest (lin3.py, 400 cells, computed here).
usage: d2_write.py <name of the json file> [tables85.npz tables40.npz]"""
import hashlib, json, math, os, sys, time
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
from ana3 import *            # noqa
from ana3 import Tab, Case, grid, symbol, p_symbol_wrong, Phi
from lin3 import sigma_1um
from core3 import A85, NOM, WID0
from scipy.interpolate import CubicSpline
R = lambda v, n=6: [round(float(q), n) for q in np.ravel(v)]
LN = (0.0, 0.25, 0.5, 0.75, 1.0)
name = sys.argv[1]
fil = {0.85: sys.argv[2] if len(sys.argv) > 2 else "d2_tables_85.npz", 0.40: sys.argv[3] if len(sys.argv) > 3 else "d2_tables_40.npz"}
out = dict(status="READY", time=time.strftime("%Y-%m-%d %H:%M:%S") + " JST", made_by="design (lane C)", arm="A85, law G, nominal clocks 0.185 (0.85 ps) and 0.255 (0.40 ps)", grid="200 cells per half (1.92 nm), third slot of rows of three slots, read end 42.864, no noise")
out["how"] = {
    "tables": "one entry per width and friction time. y(lambda) = output of plan 2's 1.5 in the third slot with lambda held; P0 = y(0), P1 = y(1), theta = arg(P1-P0), M = |P1-P0|/2, u(lambda) = Re((y-(P0+P1)/2) exp(-i theta))/M; across = the same with the imaginary part (how far the point lies beside the straight line from P0 to P1, in units of M); Lambda_of_x = level at which u = x (monotone cubic interpolation, PCHIP, of lambda against u).",
    "linear_noise": "root mean square of one quadrature of the read, arm at rest at the level lambda, with the contact of that width; sigma_1um for a strip of 1 um, sigma_arm = sigma_1um / sqrt(0.686 W) at noise scale 1; 400 cells.",
    "cases": "two arms, widths W_A, W_B from the plan (1.2088, 0.7912 for w = 0.7). theta = arg sum W_i (P1_i-P0_i); G_i = W_i M_i cos(theta_i-theta)/a_i; v_unit = smaller G; g_i = v_unit/G_i (1 for uncorrected); v = Re(sum W_i y_i exp(-i theta)); v0 = v with both inputs at x = 0 of the same variant (uncorrected: both levels 0.5); read = (v - v0)/v_unit from the held table values (levels of the grid points by interpolation of the 41 values); y_ideal = a_A x_A + sign_B a_B x_B; thresholds in the read's units: -T, +T (Q3), 0 (Q2).",
    "spread": "spread_in_v = sqrt(sum (W_i sigma_arm_i(lambda_i))^2) at noise scale 1 from the linear noise, per point; spread_in_v_unit the same divided by v_unit; twice this at noise scale 2.",
    "wrong_without_noise": "grid points whose sign (Q2; points with y_ideal = 0 left out) or symbol (Q3) from read differs from that of y_ideal.",
    "expected_wrong_reads": "sum over the grid points of (planned reads per point) x (chance that a Gaussian with the point's spread around read gives another sign or symbol than y_ideal), from the linear noise. Not from rows with noise.",
    "changes": "20 random changes of level per width and friction time: two slots at lambda_before, then lambda_after; difference = read in the slot after the change minus the held value of the table; along = its part along the arm's axis in units of M.",
    "Q1": "one standard arm with the corrected table: v - v0 = M x for held levels, so the threshold r stands at x* = r; width = sigma_arm(lambda(r))/M, linear noise."}
tab, sg = {}, {}
out["tables"], out["changes"] = [], []
for ps in (0.85, 0.40):
    z = np.load(os.path.join(H, fil[ps]))
    tab[ps] = {}
    for W in (1.0, 1.2088, 0.7912):
        q = (z["kind"] == "held") & (np.abs(z["W"] - W) < 1e-9)
        t = tab[ps][W] = Tab(z["Z"][q, 1])
        s1 = np.array([sigma_1um(A85, l, ps, 400, W=W) for l in LN])
        sa = s1 / math.sqrt(WID0 * W)
        sg[ps, W] = CubicSpline(LN, sa)
        out["tables"].append(dict(arm="W%.4f" % W, W_over_W0=W, friction_ps=ps, clock=NOM[ps], P0=R([t.P0.real, t.P0.imag]), P1=R([t.P1.real, t.P1.imag]), theta_deg=round(math.degrees(t.theta), 3), M=round(t.M, 6), u_rises_everywhere=t.rises,
                                  y_re=R(t.y_.real), y_im=R(t.y_.imag), u=R(t.u, 5), across=R(t.across, 5), x=R(G21, 2), Lambda_of_x=R(t.L(G21), 5),
                                  largest_speed=round(float(z["umax"][q].max()), 4), lowest_density=round(float(z["hmin"][q].min()), 4), linear_noise=dict(at_lambda=list(LN), sigma_1um=R(s1), sigma_arm_scale_1=R(sa), in_units_of_M=R(sa / t.M, 5))))
        c = (z["kind"] == "change") & (np.abs(z["W"] - W) < 1e-9)
        held = t.y_[np.round(z["lam"][c] / 0.025).astype(int)]
        d = z["Z"][c, 1] - held
        al = (d * np.exp(-1j * t.theta)).real / t.M
        out["changes"].append(dict(W_over_W0=W, friction_ps=ps, lambda_before=R(z["lam0"][c], 3), lambda_after=R(z["lam"][c], 3), difference_re=R(d.real), difference_im=R(d.imag), along_in_M=R(al, 5), largest_along_in_M=round(float(np.abs(al).max()), 5), rms_along_in_M=round(float(np.sqrt((al ** 2).mean())), 5), largest_abs=round(float(np.abs(d).max()), 6)))
out["lambda"] = R(LAM, 3)
out["cases"] = []
for ps in (0.85, 0.40):
    todo = [("Q2", 0.7, 1, G11), ("Q2", 0.7, -1, G11), ("Q2", 0.5, 1, G11), ("Q3 5x5", 0.7, 1, G5), ("Q3 5x5", 0.5, 1, G5), ("Q3 9x9", 0.7, 1, G9)]
    for what, w, sB, g in todo:
        for cor in (True, False):
            if what == "Q3 9x9" and not cor:
                continue
            c = Case(tab[ps], w, cor, sB)
            xA, xB = grid(g)
            y, rd = c.ideal(xA, xB), c.read(xA, xB)
            sp = np.sqrt(sum((W * sg[ps, W](c.lam(i, x))) ** 2 for i, (W, x) in enumerate(zip(c.W, (xA, xB)))))
            su = sp / c.vu
            if what == "Q2":
                use = np.abs(y) > 1e-9
                bad = use & (np.sign(rd) != np.sign(y))
                pw = lambda k: np.where(use, Phi(-np.sign(y) * rd / (k * su)), 0.0)
                reads = {1: 8, 2: 8}
            else:
                use = np.ones(len(y), bool)
                bad = symbol(rd, c.T) != symbol(y, c.T)
                pw = lambda k: p_symbol_wrong(rd, c.T, k * su, symbol(y, c.T))
                reads = {1: 40, 2: 8} if what == "Q3 5x5" else {1: 4}
            rec = dict(set=what, friction_ps=ps, w=w, sign_B=sB, variant="corrected" if cor else "uncorrected", W_over_W0=list(c.W), theta_deg=round(math.degrees(c.theta), 3), v0=round(c.v0, 6), v_unit=round(c.vu, 6), G=R(c.G), g=R(c.g), T=round(c.T, 6), threshold_low_v=round(c.v0 - c.T * c.vu, 6), threshold_high_v=round(c.v0 + c.T * c.vu, 6),
                       points_counted=int(use.sum()), spread_in_v_mean=round(float(np.sqrt((sp ** 2).mean())), 6), spread_in_v_unit_mean=round(float(np.sqrt((su ** 2).mean())), 5), largest_deviation_of_read_from_ideal=round(float(np.abs(rd - y).max()), 5), rms_deviation_of_read_from_ideal=round(float(np.sqrt(((rd - y) ** 2).mean())), 5),
                       wrong_without_noise=[dict(x_A=float(a), x_B=float(b), y_ideal=round(float(q), 5), read=round(float(r), 5)) for a, b, q, r, k in zip(xA, xB, y, rd, bad) if k], wrong_points_without_noise=int(bad.sum()),
                       expected_wrong_reads={"scale_%d" % k: dict(reads=int(n * use.sum()), wrong=round(float((n * pw(k)).sum()), 2)) for k, n in reads.items()},
                       x_A=R(xA, 3), x_B=R(xB, 3), y_ideal=R(y, 5), read=R(rd, 5), spread_in_v_unit=R(su, 5))
            out["cases"].append(rec)
            print("%-6s %.2f ps w %.1f sign %+d %-11s theta %.2f v0 %+.5f v_unit %.5f g %.4f %.4f; read off the ideal by at most %.4f, rms %.4f; spread %.4f; wrong points without noise %d of %d; expected wrong %s" % (
                what, ps, w, sB, rec["variant"], rec["theta_deg"], c.v0, c.vu, c.g[0], c.g[1], rec["largest_deviation_of_read_from_ideal"], rec["rms_deviation_of_read_from_ideal"], rec["spread_in_v_unit_mean"], rec["wrong_points_without_noise"], rec["points_counted"], json.dumps(rec["expected_wrong_reads"])))
out["Q1"] = []
for ps in (0.85, 0.40):
    t = tab[ps][1.0]
    th = [-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3]
    out["Q1"].append(dict(friction_ps=ps, thresholds=[dict(r=round(r, 4), x_star=round(r, 4), width_scale_1=round(float(sg[ps, 1.0](t.L(r)) / t.M), 5), width_scale_2=round(float(2 * sg[ps, 1.0](t.L(r)) / t.M), 5)) for r in th], M=round(t.M, 6)))
    print("Q1 %.2f ps: width in x at the five thresholds, scale 1: %s" % (ps, [q["width_scale_1"] for q in out["Q1"][-1]["thresholds"]]))
for t in out["tables"]:
    print("table W %.4f %.2f ps: theta %.2f M %.5f rises %s; u at 0.25, 0.5, 0.75: %.4f %.4f %.4f; Lambda at -0.5, 0, 0.5: %.4f %.4f %.4f; linear noise/M %s" % (t["W_over_W0"], t["friction_ps"], t["theta_deg"], t["M"], t["u_rises_everywhere"], t["u"][10], t["u"][20], t["u"][30], t["Lambda_of_x"][5], t["Lambda_of_x"][10], t["Lambda_of_x"][15], t["linear_noise"]["in_units_of_M"]))
for c in out["changes"]:
    print("changes W %.4f %.2f ps: along the axis at most %.5f M, rms %.5f M" % (c["W_over_W0"], c["friction_ps"], c["largest_along_in_M"], c["rms_along_in_M"]))
p = os.path.join(H, name)
assert not os.path.exists(p), name + " is written once"
json.dump(out, open(p + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
os.rename(p + ".tmp", p)
print("sha256", hashlib.sha256(open(p, "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
