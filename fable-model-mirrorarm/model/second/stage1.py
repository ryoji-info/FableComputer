# -*- coding: utf-8 -*-
"""Stage 1, tests 1 to 5 of the plan (test 6: t6_devices.py).

usage (through with_gpu.py):  stage1.py run a      tests 1 to 4 (held states of the quarter cell, form V, mirror at a small clock, charge)
                              stage1.py run b      test 5 (thermal noise at rest: quarter cell and mirrored arm)
       (no card):             stage1.py read       tables, writes stage1.json"""
import json, math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False)
import cell2 as M

RAW = os.path.join(HERE, "raw"); BIT = (-0.20, 0.40); CLK = [0.060, 0.100, 0.140, 0.200, 0.260, 0.320, 0.400]
CON = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0)); T3 = 3 * M.SLOT + 1.0
seed = lambda i: 700000000 + 90 * 10000000 + i
q_row = lambda b, A, form, R, **k: M.row(dict(Ss=[BIT[b]] * 3), [("T", 1, A)], form, R, **k)
m_row = lambda lev, A, form, c, **k: M.row(dict(Si=lev), [("TL", 1, -A), ("TR", 1, A)], form, gc=CON[c][0], lc=CON[c][1], **k)


def jobs_a():
    J = {}
    J["t12_quarter"] = (M.quarter(240), [q_row(b, A, "P", R) for R in (0.0, 57.2, 150.0) for A in CLK for b in (0, 1)] + [q_row(b, 0.4, "V", R) for R in (57.2, 150.0) for b in (0, 1)] + [q_row(b, 0.002, "P", 0.0) for b in (0, 1)], T3)
    J["t3_mirror"] = (M.mirror(480), [m_row([BIT[b]] * 3, 0.002, "P", "none") for b in (0, 1)], T3)
    sw = [-0.2, 0.4, -0.2, 0.4, 0.4]; R4 = []; i = 0
    for c in CON:
        for W in (None, 0.686):
            for A in (0.06, 0.24):
                R4.append(m_row(sw, A, "V", c, W=W, seed=None if W is None else seed(5000 + i))); i += 1
    J["t4_charge"] = (M.mirror(480), R4, 5 * M.SLOT + 1.0)
    return J


T5 = [("quarter", R, lev) for R in (0.0, 57.2, 150.0) for lev in (0.0,)] + [("mirror", c, lev) for c in CON for lev in (0.0, -0.2, 0.4)]
NQ, NM = 224, 64


def jobs_b():
    q = [M.row(dict(Ss=[0.0]), R=R, W=1.0, seed=seed(1000 * j + i)) for j, R in enumerate((0.0, 57.2, 150.0)) for i in range(NQ)]
    m = [M.row(dict(Si=[lev]), gc=CON[c][0], lc=CON[c][1], W=1.0, seed=seed(10000 + 100 * j + i)) for j, (c, lev) in enumerate([(c, l) for c in CON for l in (0.0, -0.2, 0.4)]) for i in range(NM)]
    return dict(t5_quarter=(M.quarter(240), q, 10 * M.SLOT + 1), t5_mirror=(M.mirror(480), m, 10 * M.SLOT + 1))


def jobs_c():
    """the pressure form of the source end: held states, and test 5 again"""
    q = [M.row(dict(Ss=[0.0]), R=R, W=1.0, seed=seed(20000 + 1000 * j + i), end="pressure") for j, R in enumerate((0.0, 57.2, 150.0)) for i in range(NQ)]
    h = [q_row(b, A, "P", R, end="pressure") for R in (0.0, 57.2) for A in CLK for b in (0, 1)] + [q_row(b, A, "P", R, end=e) for R, A in ((0.0, 0.12), (150.0, 0.4)) for e in ("density", "pressure") for b in (0, 1)] + [q_row(b, 0.4, "V", 150.0, end="pressure") for b in (0, 1)] + [q_row(b, 0.002, "P", 0.0, end="pressure") for b in (0, 1)]
    return dict(t1_pressure=(M.quarter(240), h, T3), t5_pressure=(M.quarter(240), q, 10 * M.SLOT + 1))


def run(which):
    import cell2_gpu as G
    for name, (g, R, tend) in dict(a=jobs_a, b=jobs_b, c=jobs_c)[which]().items():
        k = G.Kernel2(g, R); o = k.run(tend, M.log); d = dict(t=o["t"], dt=o["dt"], finite=o["finite"], x0speed=o["x0speed"], through=o["through_contact"], seconds=o["seconds"])
        keep = ("yr", "yl", "yr_mean", "yl_mean", "wr_mean", "wl_mean", "umax", "uav", "low", "charge") if which == "a" or name == "t1_pressure" else ("yr", "yr_mean", "yl_mean", "wr_mean", "wl_mean")
        np.savez(os.path.join(RAW, name + ".npz"), **d, **{x: o[x] for x in keep}); M.log("%s: %d rows, %d steps, %.0f s, finite %s, largest speed %.4f" % (name, len(R), o["nsteps"], o["seconds"], o["finite"].all(), o["umax"].max())); k.close()


def load(name):
    return dict(np.load(os.path.join(RAW, name + ".npz")))


def Zs(d, key, slot):
    """[row][read end] of one key at one slot"""
    t, f = M.mean_read(key, d["t"], float(d["dt"])); return np.stack([M.fit(t, d[key], slot * M.SLOT + e - M.T0, slot * M.SLOT + e)[0] / f for e in M.RT], 1)


def pair(z0, z1):
    return dict(size0=abs(z0), size1=abs(z1), angle_deg=float(np.degrees(np.angle(z1 / z0))), unequal=abs(z1 - z0))


def read():
    out = {}
    # ---- test 1
    old = {(float(r["contact"]), r["clock"], r["bit"], r["variant"]): r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "second", "raw", "held_240.json")))["rows"] if r["design"] == "N"}
    d = load("t12_quarter"); z = Zs(d, "yr", 2); w = Zs(d, "wr_mean", 2); zm = Zs(d, "yr_mean", 2); i = 0; T = []; late = d["t"] >= 2 * M.SLOT
    print("Test 1: held states of the contact test (contact/second/raw/held_240.json, design N) from the new module; read end 42.864 of the third slot")
    print("   R     clock | bit 0: new (Part VI's read), stored, difference | bit 1 | wave for unequal bits: new, stored | read at the wall minus Part VI's read | speed new, stored")
    for R in (0.0, 57.2, 150.0):
        for A in CLK:
            a = [old[R, A, b, "main"] for b in (0, 1)]; zo = np.array([[complex(*v) for v in x["Z"][2]] for x in a]); zn = z[i:i + 2]; dz = np.abs(zn - zo).max(1); wn = w[i:i + 2]
            un, uo = abs(zn[1, 1] - zn[0, 1]), abs(zo[1, 1] - zo[0, 1]); sp = [float(d["umax"][late, i + b].max()) for b in (0, 1)]
            T.append(dict(R=R, clock=A, largest_difference=float(dz.max()), unequal_new=un, unequal_stored=uo, unequal_wall_read=abs(wn[1, 1] - wn[0, 1]), largest_wall_minus_part6=float(np.abs(wn - zn).max()), speed_new=sp, speed_stored=[x["umax"] for x in a]))
            print("  %5.1f  %.3f | %.6f %.6f %.1e | %.6f %.6f %.1e | %.6f %.6f | %.1e | %.5f %.5f  %.5f %.5f" % (R, A, abs(zn[0, 1]), abs(zo[0, 1]), dz[0], abs(zn[1, 1]), abs(zo[1, 1]), dz[1], un, uo, np.abs(wn - zn).max(), sp[0], a[0]["umax"], sp[1], a[1]["umax"])); i += 2
    out["1"] = dict(rows=T, largest_difference=max(t["largest_difference"] for t in T), largest_wall_minus_part6=max(t["largest_wall_minus_part6"] for t in T), largest_speed_difference=max(abs(a - b) for t in T for a, b in zip(t["speed_new"], t["speed_stored"])))
    out["1"]["passed"] = out["1"]["largest_difference"] < 1e-6
    print("  largest difference of a read phasor %.1e, of a speed %.1e; largest effect of the read at the wall %.1e; %s" % (out["1"]["largest_difference"], out["1"]["largest_speed_difference"], out["1"]["largest_wall_minus_part6"], "PASSED" if out["1"]["passed"] else "FAILED"))
    T = []; print("  the same for the contact test's pressure form of the source end (used for rows with noise at R = 0, see test 5)"); wp = Zs(dp0 := load("t1_pressure"), "wr_mean", 2); zq = Zs(dp0, "yr", 2); n = 0
    for R in (0.0, 57.2):
        for A in CLK:
            a = [old[R, A, b, "pressure form"] for b in (0, 1)]; zo = np.array([[complex(*v) for v in x["Z"][2]] for x in a]); T.append(dict(R=R, clock=A, largest_difference=float(np.abs(zq[n:n + 2] - zo).max()), unequal=abs(zq[n + 1, 1] - zq[n, 1]))); n += 2
    print("  28 held states, R = 0 and 57.2, largest difference of a read phasor %.1e" % max(x["largest_difference"] for x in T)); out["1"]["pressure_form"] = T; Q = []
    for nm, R, A in (("QB0", 0.0, 0.12), ("QB150", 150.0, 0.4)):
        for e in ("density", "pressure"):
            p = pair(wp[n, 1], wp[n + 1, 1]); p5 = pair(zq[n, 1], zq[n + 1, 1]); late_ = dp0["t"] >= 2 * M.SLOT; p["speed"] = float(dp0["umax"][late_, n:n + 2].max()); p["unequal_part6_read"] = p5["unequal"]; Q.append(dict(set=nm, end=e, **p)); n += 2
            print("  %-5s R %5.1f clock %.3f, form P, source end %-8s: sizes %.4f %.4f, angle %.2f deg, wave for unequal bits %.5f (Part VI's read %.5f), speed %.4f" % (nm, R, A, e, p["size0"], p["size1"], p["angle_deg"], p["unequal"], p5["unequal"], p["speed"]))
    out["1"]["two_forms_at_the_bridge_clocks"] = Q
    # ---- test 2
    ref = {(r["R"], r["swing"]): r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref2", "held_swing_N.json")))["rows"] if r["law"] == 0.0 and r["clock"] == 0.4}; T = []
    print("Test 2: form V, clock 0.400, one R, against the reference's held_swing_N.json (100 cells, another program); read end 42.864, third slot")
    for R in (57.2, 150.0):
        n = pair(z[i, 1], z[i + 1, 1]); r = ref[R, "voltage"]; n["speed"] = float(max(d["umax"][late, i:i + 2].max(0))); rel = n["unequal"] / r["unequal"] - 1; T.append(dict(R=R, new=n, reference={k: r[k] for k in ("size0", "size1", "angle_deg", "unequal", "speed")}, relative_difference=rel))
        for nm, x in (("this code", n), ("reference", r)):
            print("  %5.1f %s: sizes %.6f %.6f, angle %.4f deg, wave for unequal bits %.6f, speed %.4f" % (R, nm, x["size0"], x["size1"], x["angle_deg"], x["unequal"], x["speed"]))
        print("        difference in the wave for unequal bits %+.2f %%; largest difference of the two sizes %.4f" % (100 * rel, max(abs(n[k] - r[k]) for k in ("size0", "size1")))); i += 2
    out["2"] = dict(rows=T, passed=all(abs(t["relative_difference"]) < 0.02 for t in T)); print("  " + ("PASSED" if out["2"]["passed"] else "FAILED"))
    # ---- test 3
    m = load("t3_mirror"); odd = lambda key_r, key_l: 0.5 * (Zs(m, key_r, 2) - Zs(m, key_l, 2)); y, yw = odd("yr", "yl"), odd("wr_mean", "wl_mean"); even = 0.5 * (Zs(m, "yr", 2) + Zs(m, "yl", 2)); T = []
    print("Test 3: mirrored arm, clock 0.002 on TL and TR in antiphase, form P, no contact, against the quarter cell with the ideal source end")
    for b in (0, 1):
        a, c = y[b], z[i + b]; rel = float(np.abs(a - c).max() / np.abs(c).min()); T.append(dict(bit=b, mirror=[a[1].real, a[1].imag], quarter=[c[1].real, c[1].imag], largest_relative_difference=rel, wall_read=float(np.abs(yw[b] - w[i + b]).max() / np.abs(c).min()), even_over_odd=float(np.abs(even[b]).max() / np.abs(a).min())))
        print("  bit %d: size per unit clock %.5f (quarter %.5f), angle between them %.3f deg, largest relative difference over the five read ends %.3f %%; even part / odd part %.1e" % (b, abs(a[1]) / 0.002, abs(c[1]) / 0.002, np.degrees(np.angle(a[1] / c[1])), 100 * rel, T[-1]["even_over_odd"]))
    out["3"] = dict(rows=T, passed=all(t["largest_relative_difference"] < 0.01 for t in T)); print("  against the source end as the contact test has it (form density): " + ("PASSED" if out["3"]["passed"] else "FAILED"))
    f = json.load(open(os.path.join(RAW, "t3_forms.json"))); y0 = 0.5 * (Zs(m, "yr", 0) - Zs(m, "yl", 0))[:, :2]; zi = np.array([[complex(*v) for v in r] for r in f["in"]]); e = np.abs(y0 - zi).max(1) / np.abs(zi).min(1)
    dp = load("t1_pressure"); zp = Zs(dp, "yr", 2); e2 = np.abs(y - zp[38:40]).max(1) / np.abs(zp[38:40]).min(1)
    print("  against a quarter cell with density imposed and no stress at x = 0 in both directions of the flow (what the odd wave of the arm has there; first slot, read ends 38.864 and 42.864): %.3f %%, %.3f %%" % tuple(100 * e))
    print("  against the quarter cell with the contact test's pressure form (third slot, five read ends): %.3f %%, %.3f %%" % tuple(100 * e2))
    out["3"].update(no_stress_both_directions=e.tolist(), pressure_form=e2.tolist(), passed_with_the_same_condition_at_x0=bool(e.max() < 0.01 and e2.max() < 0.01))
    # ---- test 4
    c = load("t4_charge"); T = []; j = 0; print("Test 4: total charge of a mirrored arm (rest: %.6f length units at density 1), five slots, bit on Si switching -0.2, 0.4, -0.2, 0.4, 0.4, clocks 0.060 and 0.240, form V" % (2 * M.LCELL / M.LU))
    for name in CON:
        for W in (None, 0.686):
            for A in (0.06, 0.24):
                q = c["charge"][:, j]; q0 = 480 * M.mirror(480).dx + BIT[0] * float(M.mirror(480).W["Si"].sum() * M.mirror(480).dx); ent = float(q[-1] - q0); th = float(c["through"][j]); T.append(dict(contact=name, noise=W is not None, clock=A, charge_start=q0, largest_change=float(np.abs(q - q0).max()), change_at_end=ent, integral_of_the_shunt_current=th, difference=ent - th))
                print("  %-4s %-8s clock %.3f: largest change of the charge %.3e; at the end %+.9f, time integral of the shunt current %+.9f, difference %.1e" % (name, "noise" if W else "no noise", A, T[-1]["largest_change"], ent, th, ent - th)); j += 1
    for j, x in enumerate(T):
        if not bool(c["finite"][j]):
            k = int(np.argmax(~(c["low"][:, j] > 0) | ~np.isfinite(c["charge"][:, j]))); x.update(failed_at=float(c["t"][k]), largest_change=float(np.abs(c["charge"][:k, j] - x["charge_start"]).max()), change_at_end=None, difference=None)
            print("  the row %s, noise %s, clock %.3f ended at t = %.2f (slot %d): a grid cell ran out of density (smallest density %.3f a block before). Up to there the charge changed by %.1e" % (x["contact"], x["noise"], x["clock"], c["t"][k], int(c["t"][k] // M.SLOT), c["low"][k - 1, j], x["largest_change"]))
    out["4"] = dict(rows=T, rows_failed=[x for x in T if "failed_at" in x], passed=all((x["difference"] is None or abs(x["difference"]) < 1e-10) and (x["contact"] != "none" or x["largest_change"] < 1e-10) for x in T)); print("  " + ("PASSED" if out["4"]["passed"] else "FAILED"))
    # ---- test 5
    if os.path.exists(os.path.join(RAW, "t5_quarter.npz")):
        out["5"] = test5()
    M.save(os.path.join(HERE, "stage1.json"), out)


def rms(d, sel, keys, first=30.0, every=4):
    """root mean square per quadrature of the read phasors of the rows sel; windows of one carrier period, one in `every`; keys: [(key, weight)]; number of reads"""
    t0 = first; Z = []; sets = {k: M.mean_read(k, d["t"], float(d["dt"])) for k, _ in keys}
    while t0 + M.T0 < d["t"][-1] - 0.1:
        Z.append(sum(w * M.fit(sets[k][0], d[k][:, sel], t0, t0 + M.T0)[0] / sets[k][1] for k, w in keys)); t0 += every * M.T0
    Z = np.array(Z); s = math.sqrt((np.abs(Z) ** 2).mean() / 2); return s, Z.size, abs((Z ** 2).mean()) / (np.abs(Z) ** 2).mean(), Z


def test5():
    ref = {0.0: 0.008232, 57.2: 0.006870, 150.0: 0.005795}; lin = {(r["R"], r["fluid"]): r["rms"] for r in json.load(open(os.path.join(HERE, "lin2_study.json"))) if (r["fluid"] == "in" and not r["wall_face"] and r["faces_left_out_at_source"] == 0) or (r["fluid"] == "out" and r["faces_left_out_at_source"] == 10)}
    print("Test 5: thermal noise at rest, no clock, W = 1 um; rms per quadrature of the read phasor over one carrier period; reads 4 carrier periods apart, the first 30 time units left out")
    d = load("t5_quarter"); T = []; ok = []
    for j, R in enumerate((0.0, 57.2, 150.0)):
        sel = slice(j * NQ, (j + 1) * NQ); s, n, c, Z = rms(d, sel, [("wr_mean", 1.0)]); s2 = rms(d, sel, [("yr_mean", 1.0)])[0]; s3 = rms(d, sel, [("yr", 1.0)])[0]; err = 0.5 / math.sqrt(n); lag = abs((Z[1:] * Z[:-1].conj()).mean()) / (np.abs(Z) ** 2).mean()
        good = abs(s / ref[R] - 1) < 0.03 + 2 * err; ok.append(good); L = [lin[R, x]["wave"] for x in ("in", "out")]
        T.append(dict(geometry="quarter", R=R, level=0.0, rms=s, reference=ref[R], ratio=s / ref[R], reads=n, chance=err, circular=c, neighbour_correlation=lag, rms_last_cell=s2, rms_last_cell_one_sample_per_block=s3, linear_in=L[0], linear_out=L[1], linear_cell_in=lin[R, "in"]["cell"], passed=good))
        print("  quarter R %5.1f: %.6f, reference %.6f, ratio %.4f (one standard deviation of the sample %.4f, %d reads); my linear value %.6f (fluid flowing in), %.6f (out); density of the last cell %.6f (linear %.6f) %s" % (R, s, ref[R], s / ref[R], err, n, L[0], L[1], s2, lin[R, "in"]["cell"], "passed" if good else "FAILED"))
    P5 = []; d = load("t5_pressure"); print("  the same with the contact test's pressure form of the source end")
    for j, R in enumerate((0.0, 57.2, 150.0)):
        sel = slice(j * NQ, (j + 1) * NQ); s, n, c, Z = rms(d, sel, [("wr_mean", 1.0)]); s2 = rms(d, sel, [("yr_mean", 1.0)])[0]; err = 0.5 / math.sqrt(n); good = abs(s / ref[R] - 1) < 0.03 + 2 * err; P5.append(good)
        T.append(dict(geometry="quarter", end="pressure", R=R, level=0.0, rms=s, reference=ref[R], ratio=s / ref[R], reads=n, chance=err, rms_last_cell=s2, passed=good))
        print("  quarter R %5.1f: %.6f, reference %.6f, ratio %.4f (%.4f, %d reads); density of the last cell %.6f %s" % (R, s, ref[R], s / ref[R], err, n, s2, "passed" if good else "FAILED"))
    okq = list(ok); ok = []; d = load("t5_mirror"); Lm = {(r["contact"], r["level"]): r for r in json.load(open(os.path.join(HERE, "lin2_mirror.json")))}; F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "fdt_mirror.json")
    fd = json.load(open(F))["sigma"] if os.path.exists(F) else None; j = 0
    for c in CON:
        for lev, nm in ((0.0, "level0"), (-0.2, "bit0"), (0.4, "bit1")):
            sel = slice(j * NM, (j + 1) * NM); s, n, _, Z = rms(d, sel, [("wr_mean", 0.5), ("wl_mean", -0.5)]); s2 = rms(d, sel, [("yr_mean", 0.5), ("yl_mean", -0.5)])[0]; ev = rms(d, sel, [("wr_mean", 0.5), ("wl_mean", 0.5)])[0]; err = 0.5 / math.sqrt(n)
            r = fd[c][nm] if fd else Lm[c, lev]["odd"]["wave"]; good = abs(s / r - 1) < 0.03 + 2 * err; ok.append(good)
            T.append(dict(geometry="mirror", contact=c, level=lev, rms=s, reference=r, ratio=s / r, my_linear=Lm[c, lev]["odd"]["wave"], reads=n, chance=err, rms_last_cells=s2, even_part=ev, even_linear=Lm[c, lev]["even_wave"], passed=good)); j += 1
            print("  mirror %-4s level %+.2f: %.6f, lane C's linear value %.6f, ratio %.4f (%.4f, %d reads); my linear value %.6f; last cells %.6f; even part %.6f (linear %.6f) %s" % (c, lev, s, r, s / r, err, n, Lm[c, lev]["odd"]["wave"], s2, ev, Lm[c, lev]["even_wave"], "passed" if good else "FAILED"))
    print("  quarter cell, source end as in the contact test: %s; pressure form: %s; mirrored arm: %s" % tuple("PASSED" if all(x) else "FAILED at " + ", ".join(n for n, y in zip(nm, x) if not y) for x, nm in ((okq, ("R = 0", "57.2", "150")), (P5, ("R = 0", "57.2", "150")), (ok, [str(i) for i in range(9)]))))
    return dict(rows=T, passed_density_form=[bool(x) for x in okq], passed_pressure_form=[bool(x) for x in P5], passed_mirror=bool(all(ok)))


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True); run(sys.argv[2]) if sys.argv[1] == "run" else read()
