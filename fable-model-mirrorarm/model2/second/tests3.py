# -*- coding: utf-8 -*-
"""Tests T1 to T5 and T8 of PLAN2.md, section 2, with rows on the card (T3's linear part: t3_drift.py; T6: t6_decay.py; T7: t7_gpu.py and "t7charge" here).

usage (through with_gpu.py):  tests3.py run held | t5a | t5b | charge
       (no card):             tests3.py read held | t5 | charge       tables, writes tests3_<name>.json
Raw data: raw\\t_<name>.npz (phasors or series)."""
import json, math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_num_threads(2); torch.set_grad_enabled(False)
import cell3 as C

RAW = os.path.join(HERE, "raw"); OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "model", "second", "rows"); MC2 = (255.0, 50.0, 110.0); BIT = (-0.20, 0.40); CLKS = (0.0, -0.20, 0.40)
A_BITS = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]; B_BITS = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]; T3 = 3 * C.SLOT
anti = lambda A: [("TL", 1, -A), ("TR", 1, A)]; ROUND1 = dict(law="M", kappa=0.0, carry=False, sigma=0.0); s5 = 4910000000


def held():
    """T1 (stored noise-free pairs of round 1), T2 (weak clock), T3 (design D and N held), T4 (second harmonic)"""
    J = {}
    J["t1_M220"] = (C.mirror(480, k_edge=0), [C.row(dict(Si=[BIT[b] for b in bits]), anti(0.14), "V", gc=0.7258, lc=220.0, **ROUND1) for bits in (A_BITS, B_BITS)], 1751, 17 * C.SLOT + 1)
    J["t1_MC2"] = (C.mirror(480, MC2, k_edge=0), [C.row(dict(Si=[(-0.30, 0.50)[b] for b in bits], So=[(0.50, 0.05)[b] for b in bits]), anti(0.13), "V", gc=0.8248, lc=250.0, **ROUND1) for bits in (A_BITS, B_BITS)], 1751, 17 * C.SLOT + 1)
    for law in "MG":
        J["t2q_" + law] = (C.quarter(240), [C.row(dict(Ss=[l] * 3), [("T", 1, 0.002)], "P", law=law) for l in CLKS], None, T3)
        J["t2m_" + law] = (C.mirror(480), [C.row(dict(Si=[l] * 3), anti(0.002), f, law=law) for f in "PV" for l in CLKS], None, T3)
        J["t3_" + law] = (C.quarter(240), [C.row(dict(Ss=[l] * 3), [("T", 1, A)], "P", law=law, J=J_) for J_, A in ((0.05975, 0.060), (0.0, 0.060), (0.0, 0.120), (0.05975, 0.002)) for l in CLKS], None, T3)
        J["t4_" + law] = (C.mirror(480), [C.row(dict(Si=[0.0] * 3), anti(A), "V", law=law) for A in (0.02, 0.06)], None, T3)
        J["t4f_" + law] = (C.mirror(960), [C.row(dict(Si=[0.0] * 3), anti(A), "V", law=law) for A in (0.02, 0.06)], None, T3)
    return J


def noise_rows(law, kind, n, first):
    """noise at rest, W = 1 um, no clock"""
    if kind == "q":
        return [C.row(dict(Ss=[0.0]), law=law, R=R, W=1.0, seed=s5 + first + 1000 * k + i) for k, R in enumerate((0.0, 150.0)) for i in range(n)]
    return [C.row(dict(Si=[l]), law=law, gc=0.7258, lc=220.0, W=1.0, seed=s5 + first + 1000 * k + i) for k, l in enumerate(CLKS) for i in range(n)]


def t5a():
    return {"t5_%s_%s_1" % (k, law): (g, noise_rows(law, k, n, 100000 * (2 * i + j)), None, 10 * C.SLOT) for j, law in enumerate("MG") for i, (k, g, n) in enumerate((("q", C.quarter(240), 192), ("m", C.mirror(480), 96)))}


def t5b():
    return {"t5_%s_%s_2" % (k, law): (g, noise_rows(law, k, n, 100000 * (4 + 2 * i + j)), None, 8 * C.SLOT) for j, law in enumerate("MG") if law == "G" for i, (k, g, n) in enumerate((("q", C.quarter(480), 96), ("m", C.mirror(960), 48)))}


def charge():
    """T7, first part: total charge of a mirrored arm against the time integral of the current through the contact"""
    sw = [-0.2, 0.4, -0.2, 0.4, 0.4]; J = {}
    for law in "MG":
        R = [C.row(dict(Si=sw), anti(A), "V", law=law, gc=gc, lc=220.0, W=W, seed=None if W is None else s5 + 900000 + 100 * "MG".index(law) + i + 2 * k + 4 * m) for i, A in enumerate((0.06, 0.18)) for k, W in enumerate((None, 0.686)) for m, gc in enumerate((0.0, 0.7258))]
        J["t7c_" + law] = (C.mirror(480), R, None, 5 * C.SLOT)
    return J


def run(which):
    import cell3_gpu as G
    for name, (g, R, m, tend) in dict(held=held, t5a=t5a, t5b=t5b, charge=charge)[which]().items():
        k = G.Kernel3(g, R, m=m); o = k.run(tend, C.log); tb = k.T; keep = C.NAMES if which != "t5a" and which != "t5b" else ("ar", "br", "al", "bl", "yr_mean", "yl_mean", "umax", "low")
        d = dict(t=o["t"], dt=o["dt"], through=o["through_contact"], seconds=o["seconds"], hw=tb.hw, kw=tb.kw, sw=tb.sw, use=np.array(tb.use), nl=tb.nl, m=tb.m, cells=g.n, blocks=k.parts, mirror=g.mirror, x0speed=o["x0speed"], dx=g.dx, charge0=np.array([(1.0 + tb.L[i, :, 0] @ tb.WG).sum() * g.dx for i in range(len(R))]))
        f = os.path.join(RAW, "t_%s.npz" % name); np.savez(f + ".tmp.npz", **d, **{x: o[x].astype(np.float32 if which.startswith("t5") else np.float64) for x in keep}); os.replace(f + ".tmp.npz", f)
        C.log("%s: law %s, %d rows on %d cells (%d blocks per row), m %d (needed %d), %d steps, %.0f s; lost %d; largest speed %.4f, lowest density %.4f" % (name, tb.law, len(R), g.n, k.parts, tb.m, tb.m_need, o["nsteps"], o["seconds"], np.isfinite(C.lost_at(o)).sum(), np.nanmax(o["umax"]), np.nanmin(o["low"]))); k.close()


class Tab:
    def __init__(self, d):
        self.hw, self.kw, self.sw, self.use, self.nl, self.env = d["hw"], d["kw"], d["sw"], d["use"].tolist(), int(d["nl"]), ("slot", "slot")


def load(name):
    d = dict(np.load(os.path.join(RAW, "t_%s.npz" % name))); d["dt"] = float(d["dt"]); return d, Tab(d), type("G", (), dict(mirror=bool(d["mirror"])))()


def zread(name, slots=(2,), nslot=3):
    d, tb, g = load(name); z = C.reads(d, tb, nslot, slots=slots); return d, tb, g, {k: C.output(v, g) for k, v in z.items()}


dB = lambda x: 20 * math.log10(x)


def read_held():
    out = {}; P = print
    P("### T1: round 1's stored noise-free pairs again (law M, sharp K, kappa 0, round 1's contact rule); 17 slots, five read ends\n\n| pair | largest difference of a phasor: round 1's read / plan_y / Part VI's y | largest speed, stored and now | lowest density, stored and now |\n|---|---|---|---|")
    T = []
    for name, f, st, clk in (("t1_M220", "tune_01.json", "M220", 0.14), ("t1_MC2", "tune_02_MC2.json", "MC2", 0.13)):
        d, tb, g, z = zread(name, range(17), 17); rows = [r for r in json.load(open(os.path.join(OLD, f)))["rows"] if r["set"] == st and r["clock"] == clk and r["scale"] == 0]; rows.sort(key=lambda r: r["arm"]); c = lambda v: np.array(v, float)[..., 0] + 1j * np.array(v, float)[..., 1]
        w = [max(float(np.abs(z[a][i] - c(r[b])).max()) for i, r in enumerate(rows)) for a, b in (("plan", "Z"), ("y", "Z_plan_y"), ("part6", "Z_part6"))]; um, lo = C.extremes(d); so = [max(r["umax"] for r in rows), min(r["density_min"] for r in rows)]
        T.append(dict(pair=st, clock=clk, difference_plan=w[0], difference_y=w[1], difference_part6=w[2], speed=[so[0], float(um.max())], density=[so[1], float(lo.min())])); P("| %s at %.3f | %.1e / %.1e / %.1e | %.6f, %.6f | %.6f, %.6f |" % (st, clk, *w, so[0], um.max(), so[1], lo.min()))
    out["T1"] = dict(rows=T, passed=all(max(t["difference_plan"], t["difference_y"], t["difference_part6"]) < 1e-4 for t in T)); P("\n" + ("PASSED" if out["T1"]["passed"] else "FAILED"))
    P("\n### T2: clock 0.002, third slot, five read ends; law G against law M: |difference of the phasors| / |phasor| in %, read of 1.5 and Part VI's y; read ends 38.864 to 46.864 (window on) and all five\n\n| cell | level | size per unit clock at 42.864, law M, law G | read of 1.5: three ends, five ends | Part VI's y: three ends, five ends |\n|---|---|---|---|---|"); T = []
    for n, lab in (("t2m_", "mirrored M0, no contact"), ("t2q_", "quarter cell, ideal source end, form P")):
        zm, zg = zread(n + "M")[3], zread(n + "G")[3]
        for i in range(len(zm["y"])):
            v = []
            for k in ("y", "part6"):
                a, b = zm[k][i, 2], zg[k][i, 2]; e = 100 * np.abs(b - a) / np.abs(a); v += [float(e[:3].max()), float(e.max())]
            q = lab + ("" if "quarter" in lab else ", form " + "PV"[i // 3]); T.append(dict(cell=q, level=CLKS[i % 3], difference_percent=v, size_M=float(abs(zm["y"][i, 2, 1]) / 0.002), size_G=float(abs(zg["y"][i, 2, 1]) / 0.002))); P("| %s | %+.2f | %.4f, %.4f | %.3f, %.3f | %.3f, %.3f |" % (q, CLKS[i % 3], T[-1]["size_M"], T[-1]["size_G"], *v))
    out["T2"] = dict(rows=T, passed_level_0=all(t["difference_percent"][0] < 0.1 for t in T if t["level"] == 0), passed_bit_levels=all(t["difference_percent"][0] < 0.1 for t in T)); P("\nwithin 0.1 %% at the three read ends inside the window: level 0 %s; with the bit levels %s" % (out["T2"]["passed_level_0"], out["T2"]["passed_bit_levels"]))
    P("\n### T3 in time: quarter cell, ideal source end, form P, third slot, read end 42.864\n\n| law | drift, clock | sizes at the levels -0.20, +0.40 | angle (deg) | wave for unequal bits: read of 1.5; Part VI's y | largest speed | lowest density |\n|---|---|---|---|---|---|---|"); T = []; an = {}
    for law in "MG":
        d, tb, g, z = zread("t3_" + law); um, lo = C.extremes(d)
        for i, (J_, A) in enumerate(((0.05975, 0.060), (0.0, 0.060), (0.0, 0.120), (0.05975, 0.002))):
            a, b = z["y"][3 * i + 1, 2], z["y"][3 * i + 2, 2]; p = z["part6"][3 * i + 1:3 * i + 3, 2, 1]; k = slice(3 * i + 1, 3 * i + 3); an[law, J_, A] = z["part6"][3 * i:3 * i + 3, 2, 1] / A
            T.append(dict(law=law, J=J_, clock=A, size0=float(abs(a[1])), size1=float(abs(b[1])), angle_deg=float(np.degrees(np.angle(b[1] / a[1]))), unequal=[float(x) for x in np.abs(b - a)], unequal_part6=float(abs(p[1] - p[0])), umax=float(um[k].max()), density_min=float(lo[k].min())))
            t = T[-1]; P("| %s | %.5f, %.3f | %.4f, %.4f | %.2f | %.4f; %.4f | %.4f | %.4f |" % (law, J_, A, t["size0"], t["size1"], t["angle_deg"], t["unequal"][1], t["unequal_part6"], t["umax"], t["density_min"]))
    zq = {law: zread("t2q_" + law)[3]["part6"][:, 2, 1] / 0.002 for law in "MG"}; ref = dict(G=(2.61, 2.59, 1.53), M=(6.25, 7.01, 2.47)); gain = {}
    P("\nGain of a weak clock (0.002) at J = 0.05975 against no drift (0.002, density kept at the source end), third slot, Part VI's y, in dB, at the levels 0, -0.20, +0.40:")
    for law in "GM":
        v = [dB(abs(an[law, 0.05975, 0.002][i]) / abs(zq[law][i])) for i in range(3)]; gain[law] = v; P("- law %s: %s; reference (dlaw.py) %s; differences %s" % (law, " / ".join("%.3f" % x for x in v), " / ".join("%.2f" % x for x in ref[law]), " / ".join("%+.3f" % (x - y) for x, y in zip(v, ref[law]))))
    D = {t["law"]: t["unequal"][1] for t in T if t["J"] and t["clock"] == 0.060}; out["T3"] = dict(rows=T, gain_dB=gain, gain_passed=all(abs(x - y) < 0.15 for x, y in zip(gain["G"], ref["G"])), design_D=D, design_D_passed=0.322 * 0.98 <= D["G"] <= 0.326 * 1.02)
    P("\nLaw G: gains within 0.15 dB: %s; design D held, wave for unequal bits %.4f (0.322 to 0.326, 2 %%): %s. Law M: %.4f (Part VI 0.398)" % (out["T3"]["gain_passed"], D["G"], out["T3"]["design_D_passed"], D["M"]))
    P("\n### T4: second harmonic, M220's lengths, no contact, levels 0, form V, third slot, period ending 42.864\n\n| cells | law | clock | odd 1-THz part of y | even 2-THz part of y: Part VI's y; read of 1.5 | R2 (Part VI's y) | R2 (read of 1.5) |\n|---|---|---|---|---|---|---|"); T = []; t1 = 2 * C.SLOT + 42.864
    for n, cells in (("t4_", 480), ("t4f_", 960)):
        for law in "MG":
            d, tb, g = load(n + law)
            for i, A in enumerate((0.02, 0.06)):
                v = {}
                for k in ("part6", "y"):
                    a, b = C.phasor(d, tb, k, t1 - C.T0, t1, 2, 1)[i], C.phasor(d, tb, k, t1 - C.T0, t1, 2, 2)[i]; v[k] = (abs(a[0] - a[1]) / 2, abs(b[0] + b[1]) / 2)
                r = {k: x[1] / x[0] ** 2 for k, x in v.items()}; T.append(dict(cells=cells, law=law, clock=A, odd=v["part6"][0], even2=v["part6"][1], even2_read=v["y"][1], R2=r["part6"], R2_read=r["y"])); P("| %d | %s | %.2f | %.5f | %.6f; %.6f | %.4f | %.4f |" % (cells, law, A, v["part6"][0], v["part6"][1], v["y"][1], r["part6"], r["y"]))
    out["T4"] = dict(rows=T, ratio_G_over_M={str(A): [t for t in T if t["cells"] == 480 and t["law"] == "G" and t["clock"] == A][0]["R2"] / [t for t in T if t["cells"] == 480 and t["law"] == "M" and t["clock"] == A][0]["R2"] for A in (0.02, 0.06)}); P("\nR2 of law G over R2 of law M: %s" % out["T4"]["ratio_G_over_M"])
    P("\n### T8: read of 1.5 against Part VI's y on these noise-free rows, largest difference of a phasor\n\n| rows | five read ends | round 1's main read, for comparison |\n|---|---|---|"); T = []
    for n, lab, sl, ns in (("t1_M220", "M220 at 0.140, 17 slots, law M", range(17), 17), ("t1_MC2", "MC2 at 0.130, 17 slots, law M", range(17), 17), ("t3_M", "quarter cell, clocks 0.060 and 0.120, law M", (2,), 3), ("t3_G", "the same, law G", (2,), 3), ("t2m_G", "mirrored arm, clock 0.002, law G", (2,), 3)):
        z = zread(n, sl, ns)[3]; v = [float(np.nanmax(np.abs(z[k] - z["part6"]))) for k in ("y", "plan")]; T.append(dict(rows=lab, difference=v[0], difference_plan=v[1])); P("| %s | %.5f | %.5f |" % (lab, *v))
    out["T8"] = T; C.save(os.path.join(HERE, "tests3_held.json"), out)


def rms(d, tb, sel, comb, first=30.0, every=4):
    """rms per quadrature of the read phasors, their number, correlation of neighbours"""
    Z = []; t0 = first; sub = type("T", (), dict(hw=tb.hw[sel], kw=tb.kw[sel], sw=tb.sw[sel], nl=tb.nl, use=tb.use, env=tb.env))(); e = {k: (v[:, sel] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in d.items()}
    while t0 + C.T0 < d["t"][-1] - 0.1:
        z = C.phasor(e, sub, "y", t0, t0 + C.T0, 0); Z.append(comb(z[:, 0], z[:, 1])); t0 += every * C.T0
    a = np.array(Z); return float(math.sqrt((np.abs(a) ** 2).mean() / 2)), a.size, float(abs((a[1:] * a[:-1].conj()).mean()) / (np.abs(a) ** 2).mean())


def linear5():
    """the code's own linear values for the rows of T5, and without smoothing"""
    import lin3 as L
    fn = os.path.join(HERE, "t5_linear.json")
    if os.path.exists(fn):
        return json.load(open(fn))
    out = []
    for law in "MG":
        for n in (240, 480):
            for R in (0.0, 150.0):
                for br in ("in", "out"):
                    for sg in (15.0, 0.0):
                        a = L.Lin(C.quarter(n), C.row(dict(Ss=[0.0]), law=law, R=R, W=1.0, seed=1, sigma=sg), branch=br, sources=True).noise(); out.append(dict(cell="q", law=law, cells=n, R=R, branch=br, sigma=sg, rms=a["read"], shares=a["shares"])); C.log(str(out[-1]))
        for n in (480, 960):
            for lev in CLKS:
                for kap in (0.45, 0.0):
                    for sg in (15.0, 0.0):
                        if (n == 960 and (sg == 0 or kap == 0)) or (kap == 0 and lev and sg):
                            continue
                        a = L.Lin(C.mirror(n), C.row(dict(Si=[lev]), law=law, gc=0.7258, lc=220.0, kappa=kap, carry=kap > 0, W=1.0, seed=1, sigma=sg), sources=True).noise(); out.append(dict(cell="m", law=law, cells=n, level=lev, kappa=kap, sigma=sg, rms=a["read"], shares=a["shares"], even=a["even"])); C.log(str(out[-1]))
    C.save(fn, out); return out


def read_t5():
    lin = linear5(); P = print; T = []; f = lambda **k: [x["rms"] for x in lin if all(x.get(a) == b for a, b in k.items())]; REF = {("q", 0.0): 0.008232, ("q", 150.0): 0.005795, ("m", 0.0): 0.005795}
    P("### T5: thermal noise at rest, no clock, W = 1 um, smoothing 15 nm; rms per quadrature of the read of 1.5 over one carrier period; reads 4 periods apart, the first 30 time units left out\n\n| cell | law | grid cells | R or level | rows | own linear value (fluid at x = 0 flowing in / out) | rows over linear | one standard deviation | passed (3 %% + 2 deviations) | linear value over that without smoothing | over round 1's value |\n|---|---|---|---|---|---|---|---|---|---|---|" .replace("%%", "%"))
    for k in ("q", "m"):
        for law in "MG":
            for g in (1, 2):
                fn = "t5_%s_%s_%d" % (k, law, g)
                if not os.path.exists(os.path.join(RAW, "t_%s.npz" % fn)):
                    continue
                d, tb, geo = load(fn); vals = (0.0, 150.0) if k == "q" else CLKS; n = d["ar"].shape[1] // len(vals); nc = int(d["cells"])
                for j, v in enumerate(vals):
                    r, N, lag = rms(d, tb, slice(j * n, (j + 1) * n), (lambda a, b: a) if k == "q" else (lambda a, b: 0.5 * (a - b))); err = 0.5 / math.sqrt(N)
                    if k == "q":
                        l2, l0 = [f(cell="q", law=law, cells=nc, R=v, branch=b, sigma=15.0)[0] for b in ("in", "out")], [f(cell="q", law=law, cells=nc, R=v, branch=b, sigma=0.0)[0] for b in ("in", "out")]; lo, hi = min(l2), max(l2); ok = (lo * (0.97 - 2 * err) <= r <= hi * (1.03 + 2 * err)); lm = 0.5 * (lo + hi); s = " / ".join("%.6f" % x for x in l2); rs = " / ".join("%.4f" % (a / b) for a, b in zip(l2, l0))
                    else:
                        l2 = f(cell="m", law=law, cells=nc, level=v, kappa=0.45, sigma=15.0); l0 = f(cell="m", law=law, cells=nc, level=v, kappa=0.45, sigma=0.0); lm = l2[0]; ok = abs(r / lm - 1) < 0.03 + 2 * err; s = "%.6f" % lm; rs = "%.4f" % (lm / l0[0]) if l0 else "-"
                    ro = REF.get((k, v)); T.append(dict(cell=k, law=law, cells=nc, value=v, rms=r, linear=l2, ratio=r / lm, chance=err, reads=N, neighbour_correlation=lag, passed=bool(ok), over_round_1=None if ro is None else lm / ro)); P("| %s | %s | %d | %s | %.6f | %s | %.4f | %.4f (%d reads) | %s | %s | %s |" % ("quarter" if k == "q" else "mirror, c220, kappa 0.45", law, nc, "%g ohm um" % v if k == "q" else "%+.2f" % v, r, s, r / lm, err, N, "yes" if ok else "NO", rs, "%.4f" % (lm / ro) if ro else "-"))
    k0 = [x for x in lin if x["cell"] == "m" and x["kappa"] == 0.0 and x["sigma"] == 15.0 and x["level"] == 0.0]; P("\nMirrored arm, level 0, kappa 0 and round 1's contact rule, linear, smoothed: %s; over round 1's 0.005795: %s" % (["%.6f" % x["rms"] for x in k0], ["%.4f" % (x["rms"] / 0.005795) for x in k0]))
    ok = all(t["passed"] for t in T); P("\n" + ("PASSED" if ok else "FAILED")); C.save(os.path.join(HERE, "tests3_t5.json"), dict(rows=T, passed=ok)); sys.stdout.flush(); sys.exit(0 if ok else 3)


def read_charge():
    P = print; T = []; P("### T7, charge: mirrored arm (M220's lengths), five slots, bits switching, kappa 0.45; charge in length units at density 1\n\n| law | clock | noise | contact | largest change of the charge | change at the end | time integral of the current through the contact | difference |\n|---|---|---|---|---|---|---|---|")
    for law in "MG":
        d, tb, g = load("t7c_" + law); i = 0
        for A in (0.06, 0.18):
            for W in (None, 0.686):
                for gc in (0.0, 0.7258):
                    q, q0 = d["charge"][:, i], float(d["charge0"][i]); x = dict(law=law, clock=A, noise=W is not None, contact=gc, largest=float(np.abs(q - q0).max()), end=float(q[-1] - q0), integral=float(d["through"][i])); x["difference"] = x["end"] - x["integral"]; T.append(x); i += 1; P("| %s | %.2f | %s | %s | %.3e | %+.9f | %+.9f | %.1e |" % (law, A, "thermal" if W else "none", "c220" if gc else "none", x["largest"], x["end"], x["integral"], x["difference"]))
    ok = all(abs(t["difference"]) < 1e-9 and (t["contact"] or t["largest"] < 1e-9) for t in T); P("\n" + ("PASSED" if ok else "FAILED")); C.save(os.path.join(HERE, "tests3_charge.json"), dict(rows=T, passed=ok)); sys.stdout.flush(); sys.exit(0 if ok else 3)


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else dict(held=read_held, t5=read_t5, charge=read_charge)[sys.argv[2]]()
