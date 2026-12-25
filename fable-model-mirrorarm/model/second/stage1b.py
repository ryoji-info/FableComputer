# -*- coding: utf-8 -*-
"""Second sitting, stage 1, tests 1 to 5 again with the extended module (cell2b_gpu.py), the read of part A of the added plan, and test 5 on twice the number of cells.  (Test 6: t6b.py.)

usage (through with_gpu.py):  stage1b.py run held       tests 1 to 4
                              stage1b.py run noise240   test 5, 240 cells (quarter: density form, pressure form) and 480 cells (mirrored arm)
                              stage1b.py run noise480   test 5, quarter cell on 480 cells
       (no card):             stage1b.py read [no5]     tables, writes stage1b.json
Raw data: raw2\\.  Seeds: S = 92 (240 / 480 cells), S = 93 (twice the cells)."""
import json, math, os, sys, time
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False)
import cell2b as B, cell2 as M

RAW = os.path.join(HERE, "raw2"); BIT = (-0.20, 0.40); CLK = [0.060, 0.100, 0.140, 0.200, 0.260, 0.320, 0.400]; RS = (0.0, 57.2, 150.0)
CON = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0)); T3 = 3 * M.SLOT + 1.0
seed = lambda s, i: 700000000 + s * 10000000 + i
q_row = lambda b, A, form, R, **k: M.row(dict(Ss=[BIT[b]] * 3), [("T", 1, A)], form, R, **k)
m_row = lambda lev, A, form, c, **k: M.row(dict(Si=lev), [("TL", 1, -A), ("TR", 1, A)], form, gc=CON[c][0], lc=CON[c][1], **k)
NQ, NM, NF = 224, 64, 160                                                    # rows per state: quarter 240 cells, mirror, quarter 480 cells
HELD_KEYS = ("yr", "yl", "yr_mean", "yl_mean", "wr_mean", "wl_mean", "ar", "br", "al", "bl", "mid", "hr", "hl", "umax", "u40", "low", "charge")
NOISE_KEYS = ("yr", "yr_mean", "yl_mean", "wr_mean", "wl_mean", "ar", "br", "al", "bl", "umax", "u40", "low")


def held():
    J = {}
    J["t12"] = (M.quarter(240), [q_row(b, A, "P", R, end=e) for e in ("density", "pressure") for R in RS for A in CLK for b in (0, 1)] + [q_row(b, 0.4, "V", R) for R in (57.2, 150.0) for b in (0, 1)]
                + [q_row(b, 0.002, "P", 0.0, end=e) for e in ("density", "pressure") for b in (0, 1)] + [q_row(b, 0.12, "P", 0.0, end=e) for e in ("density", "pressure") for b in (0, 1)], 1751, T3)
    J["t3"] = (M.mirror(480), [m_row([BIT[b]] * 3, 0.002, "P", "none") for b in (0, 1)], 1751, T3)
    sw = [-0.2, 0.4, -0.2, 0.4, 0.4]; R4 = []; i = 0
    for c in CON:
        for W in (None, 0.686):
            for A in (0.06, 0.24):
                R4.append(m_row(sw, A, "V", c, W=W, seed=None if W is None else seed(92, 50000 + i))); i += 1
    J["t4"] = (M.mirror(480), R4, 1751, 5 * M.SLOT + 1.0)
    return J


def noise(cells, s, n, forms):
    return [M.row(dict(Ss=[0.0]), R=R, W=1.0, seed=seed(s, 10000 * k + 1000 * j + i), end=e) for k, e in enumerate(forms) for j, R in enumerate(RS) for i in range(n)]


def noise240():
    m = [M.row(dict(Si=[lev]), gc=CON[c][0], lc=CON[c][1], W=1.0, seed=seed(92, 30000 + 100 * j + i)) for j, (c, lev) in enumerate([(c, l) for c in CON for l in (0.0, -0.2, 0.4)]) for i in range(NM)]
    return dict(t5q_density=(M.quarter(240), noise(240, 92, NQ, ("density",)), 1751, 10 * M.SLOT + 1), t5q_pressure=(M.quarter(240), noise(240, 92, NQ, ("density", "pressure"))[3 * NQ:], 1751, 10 * M.SLOT + 1),
                t5m=(M.mirror(480), m, 1751, 10 * M.SLOT + 1))


def noise480():
    r = noise(480, 93, NF, ("density", "pressure"))
    return dict(t5f_density=(M.quarter(480), r[:3 * NF], 3502, 8 * M.SLOT + 1), t5f_pressure=(M.quarter(480), r[3 * NF:], 3502, 8 * M.SLOT + 1))


def run(which):
    import cell2b_gpu as G
    for name, (g, R, m, tend) in dict(held=held, noise240=noise240, noise480=noise480)[which]().items():
        k = G.Kernel2B(g, R, m=m); o = k.run(tend, M.log); tb = k.T; keep = HELD_KEYS if which == "held" else NOISE_KEYS
        d = dict(t=o["t"], dt=o["dt"], finite=o["finite"], x0speed=o["x0speed"], through=o["through_contact"], seconds=o["seconds"], hw=tb.hw, kw=tb.kw, sw=tb.sw, m=m, cells=g.n)
        f = os.path.join(RAW, name + ".npz"); np.savez(f + ".tmp.npz", **d, **{x: o[x].astype(np.float64 if which == "held" else np.float32) for x in keep}); os.replace(f + ".tmp.npz", f)
        M.log("%s: %d rows on %d cells, %d steps of %.3e, %.0f s, finite %s, largest speed %.4f, 40-fs average %.4f, smallest density %.3f" % (name, len(R), g.n, o["nsteps"], o["dt"], o["seconds"], bool(o["finite"].all()), np.nanmax(o["umax"]), np.nanmax(o["u40"]), np.nanmin(o["low"]))); k.close()


class Tab:
    """what the reads need of a stored file"""

    def __init__(self, d):
        self.hw, self.kw, self.sw = d["hw"], d["kw"], d["sw"]; self.nl = self.hw.shape[1]


def load(name):
    d = dict(np.load(os.path.join(RAW, name + ".npz"))); d["dt"] = float(d["dt"]); return d, Tab(d)


pair = lambda z: dict(size0=float(abs(z[0])), size1=float(abs(z[1])), angle_deg=float(np.degrees(np.angle(z[1] / z[0]))), unequal=float(abs(z[1] - z[0])))


def read(no5=False):
    out = {}; P = print
    # ------------------------------------------------ test 1
    old = {(float(r["contact"]), r["clock"], r["bit"], r["variant"]): r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "second", "raw", "held_240.json")))["rows"] if r["design"] == "N"}
    d, tb = load("t12"); z = {n: v[:, 2, :, 0] for n, v in B.reads(d, tb, 3, slots=(2,)).items()}; late = d["t"] >= 2 * M.SLOT; i = 0; T = []
    P("### Test 1: the contact test's held states (contact/second/raw/held_240.json, design N) from the extended module, on the card; third slot\n")
    for e, v in (("density", "main"), ("pressure", "pressure form")):
        worst = [0.0, 0.0]; n = 0; miss = 0
        for R in RS:
            for A in CLK:
                for b in (0, 1):
                    r = old.get((R, A, b, v))
                    if r is None:
                        miss += 1; i += 1; continue
                    zo = np.array([complex(*x) for x in r["Z"][2]]); dz = float(np.abs(z["part6"][i] - zo).max()); du = abs(float(d["umax"][late, i].max()) - r["umax"]); worst = [max(worst[0], dz), max(worst[1], du)]; n += 1
                    T.append(dict(end=e, R=R, clock=A, bit=b, difference=dz, speed_new=float(d["umax"][late, i].max()), speed_stored=r["umax"])); i += 1
        P("- source end, form %s: %d stored states (%d of mine have no stored partner), largest difference of a read phasor (Part VI's read, five read ends) %.1e; largest difference of the largest fluid speed %.4f (the stored one is of the whole run, mine of the third slot)" % (e, n, miss, *worst))
        out.setdefault("1", {})[e] = dict(states=n, largest_difference=worst[0], largest_speed_difference=worst[1])
    out["1"]["passed"] = all(out["1"][e]["largest_difference"] < 1e-6 for e in ("density", "pressure")); P("- " + ("PASSED" if out["1"]["passed"] else "FAILED"))
    # the reads against each other on noise-free rows
    P("\nRead of part A on these noise-free states, against Part VI's y (density of the last cell), five read ends, sizes of the difference:\n\n| rows | formula as written | the same without the clock's swing at the wall | first sitting's read (stress over the density of the moment) |\n|---|---|---|---|")
    S = []; idx = [(e, R, A, b) for e in ("density", "pressure") for R in RS for A in CLK for b in (0, 1)]
    for lab, f in (("R = 0, clocks up to 0.140", lambda e, R, A, b: R == 0 and A <= 0.14), ("R = 0, clocks 0.200 to 0.400", lambda e, R, A, b: R == 0 and A > 0.14), ("57.2 ohm um, all clocks", lambda e, R, A, b: R == 57.2), ("150 ohm um, all clocks", lambda e, R, A, b: R == 150.0)):
        s = [k for k, x in enumerate(idx) if f(*x)]; v = [float(np.abs(z[n][s] - z["part6"][s]).max()) for n in ("plan", "plan_y", "wave")]; S.append(dict(rows=lab, plan=v[0], plan_y=v[1], wave=v[2])); P("| %s | %.4f | %.4f | %.4f |" % (lab, *v))
    c = B.NUS / (tb.kw[0, 0, 0] + B.NUS); out["reads"] = dict(rows=S, factor_of_the_clocks_swing=[c.real, c.imag]); P("\nFactor of the clock's swing at the wall in the formula as written: nu s / (K + nu s) = %.4f %+.4f i, size %.4f" % (c.real, c.imag, abs(c)))
    # ------------------------------------------------ test 2
    ref = {(r["R"], r["swing"]): r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref2", "held_swing_N.json")))["rows"] if r["law"] == 0.0 and r["clock"] == 0.4}; T = []
    P("\n### Test 2: form V, clock 0.400, one R, against the reference's held_swing_N.json (another program, 100 cells); read end 42.864, third slot\n\n| R | program, read | sizes bit 0, bit 1 | angle (deg) | wave for unequal bits | against the reference | largest fluid speed |\n|---|---|---|---|---|---|---|")
    for R in (57.2, 150.0):
        r = ref[R, "voltage"]; P("| %g | reference | %.4f, %.4f | %.3f | %.5f | | %.4f |" % (R, r["size0"], r["size1"], r["angle_deg"], r["unequal"], r["speed"]))
        for n in ("part6", "plan"):
            p = pair(z[n][i:i + 2, 1]); sp = float(d["umax"][late, i:i + 2].max()); rel = p["unequal"] / r["unequal"] - 1; T.append(dict(R=R, read=n, relative_difference=rel, speed=sp, **p)); P("| %g | this code, %s | %.4f, %.4f | %.3f | %.5f | %+.2f %% | %.4f |" % (R, dict(part6="Part VI's read", plan="read of part A")[n], p["size0"], p["size1"], p["angle_deg"], p["unequal"], 100 * rel, sp))
        i += 2
    out["2"] = dict(rows=T, passed=all(abs(t["relative_difference"]) < 0.02 for t in T)); P("\n- " + ("PASSED" if out["2"]["passed"] else "FAILED"))
    # ------------------------------------------------ test 3
    m, tm = load("t3"); zm = {n: v[:, 2] for n, v in B.reads(m, tm, 3, slots=(2,)).items()}; T = []
    P("\n### Test 3: mirrored arm, clock 0.002 on TL and TR in antiphase, form P, no contact, against the quarter cell without a contact; third slot, five read ends\n\n| bit | read | size per unit clock, arm | quarter, density form | difference | quarter, pressure form | difference | even part / odd part |\n|---|---|---|---|---|---|---|---|")
    for b in (0, 1):
        for n in ("part6", "plan"):
            a = 0.5 * (zm[n][b, :, 0] - zm[n][b, :, 1]); ev = 0.5 * (zm[n][b, :, 0] + zm[n][b, :, 1]); q = [z[n][i + 2 * k + b] for k in (0, 1)]; rel = [float(np.abs(a - x).max() / np.abs(x).min()) for x in q]
            T.append(dict(bit=b, read=n, difference_density=rel[0], difference_pressure=rel[1], even_over_odd=float(np.abs(ev).max() / np.abs(a).min()))); P("| %d | %s | %.4f | %.4f | %.2f %% | %.4f | %.2f %% | %.1e |" % (b, n, abs(a[1]) / 0.002, abs(q[0][1]) / 0.002, 100 * rel[0], abs(q[1][1]) / 0.002, 100 * rel[1], T[-1]["even_over_odd"]))
    i += 4; out["3"] = dict(rows=T, passed_density_form=all(t["difference_density"] < 0.01 for t in T), passed_pressure_form=all(t["difference_pressure"] < 0.01 for t in T))
    P("\n- against the contact test's main form (density kept while fluid flows out): %s; against the pressure form: %s" % tuple("PASSED" if out["3"][k] else "FAILED" for k in ("passed_density_form", "passed_pressure_form")))
    # ------------------------------------------------ bridge clocks without noise
    k0 = {(e, R, A, b): j for j, (e, R, A, b) in enumerate(idx)}; Q = []
    for nm, R, A in (("QB0", 0.0, 0.12), ("QB150", 150.0, 0.4)):
        for e in ("density", "pressure"):
            s = [i + 2 * (e == "pressure") + b for b in (0, 1)] if nm == "QB0" else [k0[e, R, A, b] for b in (0, 1)]; Q.append(dict(set=nm, end=e, speed=float(d["umax"][late][:, s].max()), **pair(z["plan"][s, 1]))); q = Q[-1]
            P("- %s, form %s: sizes %.4f, %.4f, angle %.2f deg, wave for unequal bits %.4f, speed %.4f" % (nm, e, q["size0"], q["size1"], q["angle_deg"], q["unequal"], q["speed"]))
    out["bridge_clocks"] = Q
    # ------------------------------------------------ test 4
    c, _ = load("t4"); g = M.mirror(480); T = []; j = 0; q0 = 480 * g.dx + BIT[0] * float(g.W["Si"].sum() * g.dx)
    P("\n### Test 4: total charge of a mirrored arm; five slots, bit on Si switching -0.2, 0.4, -0.2, 0.4, 0.4, form V; charge at the start %.6f (length units at density 1)\n\n| contact | noise | clock | largest change of the charge | change at the end | time integral of the shunt current | difference |\n|---|---|---|---|---|---|---|" % q0)
    for name in CON:
        for W in (None, 0.686):
            for A in (0.06, 0.24):
                q = c["charge"][:, j]; bad = ~(c["low"][:, j] > 0) | ~np.isfinite(q); k = int(np.argmax(bad)) if bad.any() else len(q); x = dict(contact=name, noise=W is not None, clock=A, failed_at=float(c["t"][k]) if bad.any() else None, largest_change=float(np.abs(q[:k] - q0).max()))
                if not bad.any():
                    x.update(change_at_end=float(q[-1] - q0), integral=float(c["through"][j]), difference=float(q[-1] - q0 - c["through"][j]))
                    P("| %s | %s | %.3f | %.3e | %+.9f | %+.9f | %.1e |" % (name, "thermal" if W else "none", A, x["largest_change"], x["change_at_end"], x["integral"], x["difference"]))
                else:
                    P("| %s | %s | %.3f | %.3e (up to t = %.2f, slot %d) | row failed there: density at zero | | |" % (name, "thermal" if W else "none", A, x["largest_change"], x["failed_at"], int(x["failed_at"] // M.SLOT)))
                T.append(x); j += 1
    out["4"] = dict(rows=T, passed=all(("difference" not in x or abs(x["difference"]) < 1e-10) and (x["contact"] != "none" or x["largest_change"] < 1e-10) for x in T)); P("\n- " + ("PASSED" if out["4"]["passed"] else "FAILED"))
    if not no5:
        out["5"] = test5(P)
    M.save(os.path.join(HERE, "stage1b.json"), out)


def rms(d, tb, sel, comb, first=30.0, every=4):
    """rms per quadrature of the read phasors; comb: function of (right, left) phasors; {read: rms}, number of reads, neighbour correlation"""
    t0 = first; Z = {}; sub = type("T", (), dict(hw=tb.hw[sel], kw=tb.kw[sel], sw=tb.sw[sel], nl=tb.nl))(); e = {k: (v[:, sel] if isinstance(v, np.ndarray) and v.ndim == 2 else v) for k, v in d.items()}
    while t0 + M.T0 < d["t"][-1] - 0.1:
        for n in ("plan", "wave", "cell"):
            z = B.phasor(e, sub, n, t0, t0 + M.T0, 0); Z.setdefault(n, []).append(comb(z[:, 0], z[:, 1]))
        t0 += every * M.T0
    Z = {n: np.array(v) for n, v in Z.items()}; a = Z["plan"]; return {n: float(math.sqrt((np.abs(v) ** 2).mean() / 2)) for n, v in Z.items()}, a.size, float(abs((a[1:] * a[:-1].conj()).mean()) / (np.abs(a) ** 2).mean())


def test5(P):
    ref = {0.0: 0.008232, 57.2: 0.006870, 150.0: 0.005795}; T = []
    P("\n### Test 5: thermal noise at rest, no clock, W = 1 um, level 0; rms per quadrature of the read phasor over one carrier period (read of part A); reads 4 carrier periods apart, the first 30 time units left out\n\n| cell, source end | grid cells | R or contact, level | this code | reference | ratio | one standard deviation of the sample | reads | density of the last cell | passed (3 % + 2 standard deviations) |\n|---|---|---|---|---|---|---|---|---|---|")
    val = {}
    for name, e, n in (("t5q_density", "density", NQ), ("t5q_pressure", "pressure", NQ), ("t5f_density", "density", NF), ("t5f_pressure", "pressure", NF)):
        if not os.path.exists(os.path.join(RAW, name + ".npz")):
            continue
        d, tb = load(name)
        for j, R in enumerate(RS):
            v, N, lag = rms(d, tb, slice(j * n, (j + 1) * n), lambda a, b: a); err = 0.5 / math.sqrt(N); good = abs(v["plan"] / ref[R] - 1) < 0.03 + 2 * err; val[e, int(d["cells"]), R] = (v["plan"], err)
            T.append(dict(geometry="quarter", end=e, cells=int(d["cells"]), R=R, rms=v["plan"], rms_first_sittings_read=v["wave"], rms_last_cell=v["cell"], reference=ref[R], ratio=v["plan"] / ref[R], chance=err, reads=N, neighbour_correlation=lag, passed=good))
            P("| quarter, %s | %d | %g | %.6f | %.6f | %.4f | %.4f | %d | %.6f | %s |" % (e, d["cells"], R, v["plan"], ref[R], v["plan"] / ref[R], err, N, v["cell"], "yes" if good else "NO"))
        del d
    if os.path.exists(os.path.join(RAW, "t5m.npz")):
        d, tb = load("t5m"); fd = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "fdt_mirror.json")))["sigma"]; j = 0
        for c in CON:
            for lev, nm in ((0.0, "level0"), (-0.2, "bit0"), (0.4, "bit1")):
                v, N, lag = rms(d, tb, slice(j * NM, (j + 1) * NM), lambda a, b: 0.5 * (a - b)); err = 0.5 / math.sqrt(N); r = fd[c][nm]; good = abs(v["plan"] / r - 1) < 0.03 + 2 * err; j += 1
                T.append(dict(geometry="mirror", contact=c, level=lev, cells=480, rms=v["plan"], rms_first_sittings_read=v["wave"], rms_last_cell=v["cell"], reference=r, ratio=v["plan"] / r, chance=err, reads=N, passed=good))
                P("| mirrored arm | 480 | %s, %+.2f | %.6f | %.6f (lane C) | %.4f | %.4f | %d | %.6f | %s |" % (c, lev, v["plan"], r, v["plan"] / r, err, N, v["cell"], "yes" if good else "NO"))
    G = []
    for (e, n, R), (v, err) in val.items():
        if n == 240 and (e, 480, R) in val:
            w, er2 = val[e, 480, R]; s = math.hypot(err, er2); G.append(dict(end=e, R=R, ratio_480_over_240=w / v, chance=s, passed=abs(w / v - 1) < 0.03 + 2 * s)); P("- twice the cells, form %s, R = %g: 480 cells over 240 cells %.4f (standard deviation %.4f): %s" % (e, R, w / v, s, "passed" if G[-1]["passed"] else "FAILED"))
    return dict(rows=T, grids=G, passed={k: all(t["passed"] for t in T if f(t)) for k, f in (("quarter density", lambda t: t.get("end") == "density"), ("quarter density R=0", lambda t: t.get("end") == "density" and t["R"] == 0), ("quarter density R>0", lambda t: t.get("end") == "density" and t["R"] > 0), ("quarter pressure", lambda t: t.get("end") == "pressure"), ("mirror", lambda t: t["geometry"] == "mirror"))}, grids_passed=all(g["passed"] for g in G) if G else None)


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else read(len(sys.argv) > 2)
