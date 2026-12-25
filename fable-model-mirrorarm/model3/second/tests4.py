# -*- coding: utf-8 -*-
"""Tests TC2 to TC5 of the brief (TC1: tc1.py).

through with_gpu.py:   tests4.py run short       TC2 (34 stored rows of round 2 again), TC3 (levels between the bits), TC4 (outputs of the two widths), TC5 (weak clock, nominal clock, two grids; card's side of the comparison)
                       tests4.py run noise       TC4: thermal noise at rest, 5 cases x 2 bits x 2 friction times x 34 rows, 10 slots
without the card:      tests4.py cpu             TC5: the processor's side of the comparison (about 4 min)
                       tests4.py linear          TC4: linear values of the noise at rest (lin4.py), and TC5: linear answers of this code's own step and the direct solution
                       tests4.py read            tables -> logs\\tests4.md, tests4.json
Rows are stored in raw\\."""
import json
import math
import os
import sys
import time

import numpy as np

import arms4 as A

HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "raw"); OLD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "model2", "second", "rows")
BITS = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
NOMINAL = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}; WID = (1.0, 0.7912, 1.2088); FR = (0.85, 0.40); SD = 6900000000; say = A.say
CASES = [(w, None) for w in WID] + [(w, A.GC0) for w in WID[1:]]            # (width, contact): own g_c = 0.5279 W0/W, and as a control the standard arm's g_c


def old_rows():
    """34 rows of round 2: noise-free pair and 8 noisy pairs of A85-G-85 at 0.185, 8 noisy pairs of A40-G-40 at 0.255"""
    out = []
    for f, clk, fr in (("tune_A85-G-85_01.json", 0.185, 0.85), ("tune_A40-G-40_01.json", 0.255, 0.40)):
        for r in json.load(open(os.path.join(OLD, f)))["rows"]:
            if r["clock"] == clk and (r["scale"] == 1 or fr == 0.85):
                out.append((r, A.spec("A85", BITS[r["arm"]], fr, clk, scale=r["scale"], seed=r["seed"], test="TC2", old_file=f, pair=r["pair"], old_arm=r["arm"])))
    return out


def short_rows():
    held = [A.spec("A85", [x] * 3, f, NOMINAL["A85", f], test="TC3") for f in FR for x in (0, 0.25, 0.5, 0.75, 1)]; wide = [A.spec("A85", [x] * 3, f, NOMINAL["A85", f], width=w, test="TC4") for f in FR for w in WID[1:] for x in (0, 1)]
    strip = [A.spec("A85S", [x] * 3, f, c, test="TC5") for f in FR for c in (0.002, NOMINAL["A85S", f]) for x in (0, 1)]; return held + wide, strip


def every_new():
    """rows with everything new in them: strip, shortened clock, widths, levels between the bits that change, noise"""
    return [A.spec("A85S", [0.30, 0.85], 0.85, 0.260, width=1.2088, scale=1, seed=SD + 1), A.spec("A85S", [1.0, 0.15], 0.85, 0.260, width=0.7912, scale=2, seed=SD + 2), A.spec("A85S", [0.55, 0.0], 0.40, 0.375, width=1.2088, scale=1, seed=SD + 3), A.spec("A85S", [0.0, 0.70], 0.40, 0.375, width=0.7912, scale=1, seed=SD + 4)]


TEND = 62.0


def noise_rows():
    """at rest (no clock).  The same 34 seeds for the five cases of one bit and friction time, so that their ratio has little chance in it"""
    return [A.spec("A85S", [b], f, 0.0, width=w, gc=g, scale=1, seed=SD + 1000 * (1 + 2 * i + b) + n, case=c, n=n) for i, f in enumerate(FR) for b in (0, 1) for c, (w, g) in enumerate(CASES) for n in range(34)]


def run(which):
    if which == "short":
        r, info = A.run_rows([x[1] for x in old_rows()]); A.store("raw", "tc2", r, info); h, s = short_rows(); r, info = A.run_rows(h + s, nslot=3); A.store("raw", "tc345", r, info); r, info = A.run_rows(s, times=2, m=3502, nslot=3); A.store("raw", "tc5_fine", r, info)
        import cell4 as C, cell4_gpu as G
        g = A.geometry("A85S"); k = G.Kernel3(g, [A.model_row(x) for x in every_new()]); o = k.run(TEND, C.log); np.savez(os.path.join(RAW, "tc5_card.npz"), **{n: o[n] for n in g.names() + ("t", "state", "dt")}); say("card's side stored, %d steps, %.0f s" % (o["nsteps"], o["seconds"])); k.close()
    else:
        import torch
        import cell4 as C, cell4_gpu as G
        X = noise_rows(); Z = {}; g = A.geometry("A85S")
        for a in range(0, len(X), A.PER):
            k = G.Kernel3(g, [A.model_row(x) for x in X[a:a + A.PER]]); o = k.run(10 * C.SLOT, C.log); t0 = 30.0; z = []
            while t0 + C.T0 < o["t"][-1] - 0.1:
                z.append(np.stack([C.output(C.phasor(o, k.T, n, t0, t0 + C.T0, 0), g) for n in ("y", "strip")], 1)); t0 += 4 * C.T0
            Z[a] = np.array(z); say("noise at rest: rows %d to %d, %d reads per row, %.0f s, lost %d" % (a, a + k.B - 1, len(z), o["seconds"], int(np.isfinite(C.lost_at(o)).sum()))); k.close()
        np.savez(os.path.join(RAW, "tc4_noise.npz"), Z=np.concatenate([Z[a] for a in sorted(Z)], 1), case=np.array([x["case"] for x in X]), bit=np.array([x["lam"][0] for x in X]), friction=np.array([x["friction_ps"] for x in X]), n=np.array([x["n"] for x in X]), seed=np.array([x["seed"] for x in X]))


def cpu():
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell4 as C
    g = A.geometry("A85S"); o = C.Cell3(g, [A.model_row(x) for x in every_new()]).run(TEND, C.log); np.savez(os.path.join(RAW, "tc5_processor.npz"), **{n: o[n] for n in g.names() + ("t", "state", "dt")}); say("processor's side stored, %d steps, %.0f s" % (o["nsteps"], o["seconds"]))


# ---------------------------------------------------------------- linear answers
def direct(lam, friction, n, strip, width=1.0, kappa=0.45):
    """the linear equations of plan 2, 1.1 to 1.3, solved at the carrier frequency (no time step; h in the middle of a cell, q on its faces; only the profiles of cell4.py are used): phasors per unit clock of
    y at the walls (odd part), and of the mean of h over the last 60 nm (odd part).  strip: with the clock's profile of A85S.  After round 2's chk_linear.py"""
    import cell4 as C
    from scipy.linalg import solve_banded
    g = C.mirror(n, A.LENGTHS, strip=60.0, slit=10.0) if strip else C.mirror(n, A.LENGTHS); lev = {k: v[0] for k, v in A.levels([lam]).items()}; hs, K = g.rest(lev); hf = 1.0 + sum(v * g.WLf[k] for k, v in g.spread(lev).items()); m, mf = np.sqrt(hs), np.sqrt(hf); s = 1j * C.W0; nu = C.NU0 / (1 + s * C.TEE); dx = g.dx; gc = A.GC0 / width; lc = A.LC / C.LU
    p = lambda x: 0.5 * (np.tanh((x + lc / 2) / C.WT) - np.tanh((x - lc / 2) / C.WT)) / lc; xf = g.x[0] - 0.5 * dx + np.arange(n + 1) * dx; Gc, Gf = gc * p(g.x), gc * p(xf); V = (g.W["TR"] * g.share["TR"] - g.W["TL"] * g.share["TL"]) * g.stack.KS1; N = 2 * n + 1; ab = np.zeros((7, N), complex); rhs = np.zeros(N, complex)

    def put(r, c, v):
        ab[3 + r - c, c] += v
    a = m * K
    for i in range(n):
        r = 2 * i + 1; put(r, r, s + Gc[i] * a[i]); put(r, r + 1, 1 / dx); put(r, r - 1, -1 / dx); rhs[r] = Gc[i] * V[i]
    put(0, 0, 1.0); put(N - 1, N - 1, 1.0)
    for f in range(1, n):
        r = 2 * f; put(r, r, s + 1 / A.TAU[friction] + kappa * Gf[f] * C.VF2 / (2 * mf[f])); put(r, r + 1, mf[f] * a[f] / dx); put(r, r - 1, -mf[f] * a[f - 1] / dx); rhs[r] = mf[f] * (V[f] - V[f - 1]) / dx
        for c, sg in ((f, 1.0), (f - 1, -1.0)):
            t = -sg * nu * hs[c] / dx ** 2; put(r, 2 * (c + 1), t / hf[c + 1]); put(r, 2 * c, -t / hf[c])
    x = solve_banded((3, 3), ab, rhs); h = x[1::2]; y = [1.5 * h[-1] - 0.5 * h[-2] - V[-1] / a[-1], 1.5 * h[0] - 0.5 * h[1] - V[0] / a[0]]; c = 60.0 / C.LU / dx; k = int(math.ceil(c - 1e-9)); w = np.clip(c - np.arange(k), 0, 1) / c
    return 0.5 * (y[0] - y[1]), 0.5 * ((h[::-1][:k] * w).sum() - (h[:k] * w).sum())


def linear():
    import torch
    torch.set_num_threads(2); torch.set_grad_enabled(False)
    import cell4 as C, lin4 as L
    out = dict(noise=[], answer=[])
    for f in FR:
        for b in (0, 1):
            d = {n: np.array(direct(b, f, n, True)) for n in (1000, 2000, 4000)}; ex = d[4000] + (d[4000] - d[2000]) / 3; q = dict(friction_ps=f, bit=b, direct_wall=[ex[0].real, ex[0].imag], direct_strip=[ex[1].real, ex[1].imag], order=float(math.log2(abs(d[2000][1] - d[1000][1]) / abs(d[4000][1] - d[2000][1]))))
            for t in (1, 2):
                a = L.Lin(A.geometry("A85S", t), A.model_row(A.spec("A85S", [b], f, 1.0)), clock=True); s = a.answer_strip(); w = a.answer(); q["own_strip_%d" % t] = [0.5 * (s[0] - s[1]).real, 0.5 * (s[0] - s[1]).imag]; q["own_wall_cell_%d" % t] = [0.5 * (w[0] - w[1]).real, 0.5 * (w[0] - w[1]).imag]
            out["answer"].append(q); say("linear answer", json.dumps(q))
            for w in WID:
                a = L.Lin(A.geometry("A85S"), A.model_row(A.spec("A85S", [b], f, 0.0, width=w, scale=1, seed=1)), sources=True); r, s = a.noise(), a.noise(strip=True); out["noise"].append(dict(friction_ps=f, bit=b, width=w, wall=r["read"], strip=s["read"], shares_wall=r["shares"], shares_strip=s["shares"])); say("linear noise", json.dumps(out["noise"][-1]))
    json.dump(out, open(os.path.join(RAW, "tc_linear.json"), "w"), indent=1)


# ---------------------------------------------------------------- tables
sz = lambda z: "%.4f, %.2f" % (abs(z), math.degrees(np.angle(z)))


def newest(name):
    import glob
    return A.load(sorted(glob.glob(os.path.join(RAW, name + "_[0-9][0-9].json")))[-1])["rows"]


def read():
    res = {}; P = []; p = P.append; have = lambda f: os.path.exists(os.path.join(RAW, f))
    if have("tc2_01.json"):
        new = newest("tc2"); W = {}; p("### TC2: every new thing switched off: 34 stored rows of round 2 run again (17 slots, read ends 38.864, 42.864, 46.864)\n\n| rows | largest difference of an output y | of the largest speed, the lowest density |\n|---|---|---|")
        for (o, _), n in zip(old_rows(), new):
            assert o["seed"] == n["seed"] and o["pair"] == n["pair"] and o["arm"] == n["old_arm"]; z = np.array(o["Z"], float)[:, :3]; d = (float(np.abs(z[..., 0] + 1j * z[..., 1] - n["y"]).max()), abs(o["umax"] - n["umax"]), abs(o["density_min"] - n["density_min"])); k = (o["set"], o["scale"]); W[k] = [max(a, b) for a, b in zip(W.get(k, (0, 0, 0)), d)] + [W.get(k, (0, 0, 0, 0))[-1] + 1 if k in W else 1]
        for k, v in W.items():
            p("| %s, noise scale %g, %d rows | %.1e | %.1e, %.1e |" % (k[0], k[1], v[3], v[0], v[1], v[2]))
        res["TC2"] = dict(rows=len(new), largest_difference_y=max(v[0] for v in W.values()), largest_difference_speed_density=max(max(v[1:3]) for v in W.values())); res["TC2"]["passed"] = res["TC2"]["largest_difference_y"] < 2e-12; p("\n%s (the stored numbers have 12 decimals)\n" % ("PASSED" if res["TC2"]["passed"] else "FAILED"))
    if have("tc345_01.json"):
        X = newest("tc345"); T = [x for x in X if x["test"] == "TC3"]; p("### TC3: held output of A85 at levels between the bits (no noise, third slot, read end 42.864, nominal clock)\n\n| friction (ps), clock | lambda | y (re, im) | size | phase (deg) | u along the axis of the bits (-1 at bit 0, +1 at bit 1); across it | largest speed | lowest density |\n|---|---|---|---|---|---|---|---|"); res["TC3"] = []
        for f in FR:
            r = [x for x in T if x["friction_ps"] == f]; y = np.array([x["y"][2, 1] for x in r]); d = y[-1] - y[0]; u = (y - 0.5 * (y[0] + y[-1])) * np.exp(-1j * np.angle(d)) / (0.5 * abs(d))
            for x, a, b in zip(r, y, u):
                p("| %.2f, %.3f | %.2f | %.5f, %.5f | %.4f | %.2f | %+.4f; %+.4f | %.4f | %.4f |" % (f, x["clock"], x["lam"][0], a.real, a.imag, abs(a), math.degrees(np.angle(a)), b.real, b.imag, x["umax"], x["density_min"])); res["TC3"].append(dict(friction_ps=f, clock=x["clock"], **{"lambda": x["lam"][0]}, y=[a.real, a.imag], size=abs(a), phase_deg=math.degrees(np.angle(a)), u=b.real, u_across=b.imag, umax=x["umax"], density_min=x["density_min"]))
        p("\n### TC4, first part: outputs of the two bits for arms of another width (g_c = 0.5279 W0/W; no noise, third slot, read end 42.864)\n\n| friction (ps) | width / W0 | g_c | bit 0: size, phase (deg) | bit 1: size, phase (deg) | difference of the two bits: size, phase | the same over the standard arm's | largest speed | lowest density |\n|---|---|---|---|---|---|---|---|---|"); res["TC4_outputs"] = []
        for f in FR:
            ref = None
            for w in WID:
                r = [x for x in X if x["friction_ps"] == f and x["W_over_W0"] == w and x["arm_type"] == "A85" and x["lam"][0] in (0, 1) and x["test"] in ("TC3", "TC4")]; y = {int(x["lam"][0]): x["y"][2, 1] for x in r}; d = y[1] - y[0]; ref = ref or abs(d)
                p("| %.2f | %.4f | %.4f | %s | %s | %s | %.4f | %.4f | %.4f |" % (f, w, r[0]["g_c"], sz(y[0]), sz(y[1]), sz(d), abs(d) / ref, max(x["umax"] for x in r), min(x["density_min"] for x in r))); res["TC4_outputs"].append(dict(friction_ps=f, width=w, g_c=r[0]["g_c"], y0=[y[0].real, y[0].imag], y1=[y[1].real, y[1].imag], difference=abs(d), over_standard=abs(d) / ref))
    if have("tc4_noise.npz") and have("tc_linear.json"):
        d = np.load(os.path.join(RAW, "tc4_noise.npz")); lin = json.load(open(os.path.join(RAW, "tc_linear.json")))["noise"]; Z = d["Z"]; p("\n### TC4, second part: thermal noise of the read at rest (no clock, noise scale 1; rms per quadrature; 34 rows, %d reads per row, %d reads per value)\n" % (Z.shape[0], Z.shape[0] * 34)); res["TC4_noise"] = []
        p("The width changes two things: the strength of every random term (sqrt(W0/W)) and the contact (g_c). To take them apart every row was run three times with the same random numbers: as the standard arm, as the arm of width W with the standard g_c (only the strength differs), and as the arm of width W with its own g_c.\n\n| read | friction (ps) | bit | width / W0 | rms (linear value; ratio) | over the standard arm | the same with the standard g_c; sqrt(W0/W); ratio of the two | what the other g_c changes: rows (one deviation), linear theory |\n|---|---|---|---|---|---|---|---|")
        for q, name in ((0, "wall"), (1, "strip")):
            for f in FR:
                for b in (0, 1):
                    S = {c: np.sqrt((np.abs(Z[:, (d["case"] == c) & (d["friction"] == f) & (d["bit"] == b), q]) ** 2).mean() / 2) for c in range(5)}; per = {c: (np.abs(Z[:, (d["case"] == c) & (d["friction"] == f) & (d["bit"] == b), q]) ** 2).mean(0) for c in range(5)}; l0 = [x for x in lin if x["friction_ps"] == f and x["bit"] == b]
                    for c, w in enumerate(WID):
                        l = [x for x in l0 if x["width"] == w][0][name]; l1 = [x for x in l0 if x["width"] == 1.0][0][name]; row = dict(read=name, friction_ps=f, bit=b, width=w, rms=float(S[c]), linear=l, over_standard=float(S[c] / S[0]))
                        if c:
                            u = S[c + 2] / S[0]; s = math.sqrt(1 / w); v = S[c] / S[c + 2]; jk = np.array([math.sqrt(np.delete(per[c], i).mean() / np.delete(per[c + 2], i).mean()) for i in range(34)]); e = math.sqrt(33 * jk.var()); row.update(standard_gc_over_standard=float(u), sqrt_W0_over_W=s, ratio=float(u / s), gc_effect=float(v), gc_effect_deviation=e, gc_effect_linear=l / l1 / s)
                            p("| %s | %.2f | %d | %.4f | %.6f (%.6f; %.3f) | %.4f | %.4f; %.4f; %.5f | %.4f (%.4f), %.4f |" % (name, f, b, w, S[c], l, S[c] / l, S[c] / S[0], u, s, u / s, v, e, l / l1 / s))
                        else:
                            p("| %s | %.2f | %d | %.4f | %.6f (%.6f; %.3f) | 1 | | |" % (name, f, b, w, S[c], l, S[c] / l))
                        res["TC4_noise"].append(row)
        ok = all(abs(r["ratio"] - 1) < 0.03 for r in res["TC4_noise"] if "ratio" in r); chance = 0.5 / math.sqrt(Z.shape[0] * 34); ok2 = all(abs(r["rms"] / r["linear"] - 1) < 0.03 + 2 * chance for r in res["TC4_noise"]); res["TC4_passed"] = bool(ok and ok2); p("\nStandard g_c against sqrt(W0/W) within 3 %%: %s. All values within 3 %% + 2 deviations (one deviation %.4f) of the linear value: %s." % (ok, chance, ok2))
    if have("tc5_fine_01.json") and have("tc_linear.json"):
        X = [x for x in newest("tc345") if x["test"] == "TC5"]; F = newest("tc5_fine"); L = json.load(open(os.path.join(RAW, "tc_linear.json")))["answer"]; p("\n### TC5, first part: the strip read at the clock 0.002 (per unit clock: size, phase in degrees), third slot, read end 42.864\n\n| friction (ps) | bit | direct linear solution | rows, normal grid: difference of the phasor | rows, twice the cells: difference | linear answer of the code's own step on the normal grid: difference |\n|---|---|---|---|---|---|"); res["TC5_weak"] = []; res["TC5_wall"] = []
        for l in L:
            c = lambda v: complex(*v); pick = lambda S, k: [x for x in S if x["friction_ps"] == l["friction_ps"] and x["lam"][0] == l["bit"] and x["clock"] == 0.002][0][k][2, 1] / 0.002; e = c(l["direct_strip"]); y1, y2, o = pick(X, "y"), pick(F, "y"), c(l["own_strip_1"]); q = dict(friction_ps=l["friction_ps"], bit=l["bit"], direct=l["direct_strip"], rows=[abs(y1 / e - 1), abs(y2 / e - 1)], own_step=abs(o / e - 1), wall_direct=l["direct_wall"], wall_rows=abs(pick(X, "y_wall") / c(l["direct_wall"]) - 1)); res["TC5_weak"].append(q)
            p("| %.2f | %d | %s | %s; %.2f %% | %s; %.2f %% | %.2f %% |" % (l["friction_ps"], l["bit"], sz(e), sz(y1), 100 * q["rows"][0], sz(y2), 100 * q["rows"][1], 100 * q["own_step"]))
        p("\nThe two bits together (difference of the two phasors, per unit clock): %s.\n" % "; ".join("%.2f ps: direct %.4f, rows %.4f (%+.2f %%), twice the cells %.4f (%+.2f %%)" % (f, *(lambda a, b, c: (a, b, 100 * (b / a - 1), c, 100 * (c / a - 1)))(abs(complex(*[l for l in L if l["friction_ps"] == f and l["bit"] == 1][0]["direct_strip"]) - complex(*[l for l in L if l["friction_ps"] == f and l["bit"] == 0][0]["direct_strip"])), *(abs(np.diff([[x for x in S if x["friction_ps"] == f and x["lam"][0] == b and x["clock"] == 0.002][0]["y"][2, 1] for b in (0, 1)])[0]) / 0.002 for S in (X, F)))) for f in FR))
        p("### TC5, second part: the strip read against the wall read of the same rows (arm A85S, third slot, read end 42.864)\n\n| friction (ps) | clock | bit | strip: size, phase | wall: size, phase | strip over wall: size, phase | on twice the cells: strip over wall |\n|---|---|---|---|---|---|---|")
        for x in X:
            z = [y for y in F if y["friction_ps"] == x["friction_ps"] and y["clock"] == x["clock"] and y["lam"] == x["lam"]][0]; a, b = x["y"][2, 1], x["y_wall"][2, 1]; r, r2 = a / b, z["y"][2, 1] / z["y_wall"][2, 1]; p("| %.2f | %.3f | %d | %s | %s | %s | %s |" % (x["friction_ps"], x["clock"], x["lam"][0], sz(a), sz(b), sz(r), sz(r2))); res["TC5_wall"].append(dict(friction_ps=x["friction_ps"], clock=x["clock"], bit=x["lam"][0], strip=[a.real, a.imag], wall=[b.real, b.imag], ratio=abs(r), phase=math.degrees(np.angle(r)), strip_fine=[z["y"][2, 1].real, z["y"][2, 1].imag]))
        for f in FR:
            for c in (0.002, NOMINAL["A85S", f]):
                r = {int(x["lam"][0]): x for x in X if x["friction_ps"] == f and x["clock"] == c}; s, w = (abs(r[1][k][2, 1] - r[0][k][2, 1]) for k in ("y", "y_wall")); p("%s- %.2f ps, clock %.3f: difference of the two bits %.5f (strip), %.5f (wall): the strip read is %.1f %% smaller." % ("\n" if f == 0.85 and c == 0.002 else "", f, c, s, w, 100 * (1 - s / w))); res.setdefault("TC5_difference", []).append(dict(friction_ps=f, clock=c, strip=s, wall=w))
    if have("tc5_card.npz") and have("tc5_processor.npz"):
        import cell4 as C
        a, b = dict(np.load(os.path.join(RAW, "tc5_card.npz"))), dict(np.load(os.path.join(RAW, "tc5_processor.npz"))); g = A.geometry("A85S"); tb = C.Tables(g, [A.model_row(x) for x in every_new()]); p("\n### TC5, third part: card against processor, rows with every new thing (strip, shortened clock, width, levels between the bits that change, noise), %.0f time units\n\n| row | largest difference of a recorded number | of the state at the end | of the strip read, of the wall read | cells of the extremes the same |\n|---|---|---|---|---|" % TEND); res["TC5_card"] = []
        for i, x in enumerate(every_new()):
            n = [k for k in g.names() if k not in ("ium", "ilow")]; d1 = max(float(np.abs(a[k][:, i] - b[k][:, i]).max()) for k in n); d2 = float(np.abs(a["state"][i] - b["state"][i]).max()); r = []
            for k in ("strip", "y"):
                u, v = (C.output(C.reads(dict(q, dt=float(q["dt"])), tb, 1, names=(k,), ends=A.ENDS)[k], g)[i, 0] for q in (a, b)); r.append(float(np.abs(u - v).max()))
            same = float(np.mean((a["ium"][:, i] == b["ium"][:, i]) & (a["ilow"][:, i] == b["ilow"][:, i]))); res["TC5_card"].append(dict(record=d1, state=d2, strip=r[0], wall=r[1], same_cells=same)); p("| %.2f ps, width %.4f, lambda %s, noise scale %g | %.1e | %.1e | %.1e, %.1e | %.4f of the blocks |" % (x["friction_ps"], x["W_over_W0"], " to ".join("%.2f" % v for v in x["lam"]), x["noise_scale"], d1, d2, r[0], r[1], same))
        res["TC5_card_passed"] = all(max(q["record"], q["state"], q["strip"], q["wall"]) < 1e-9 for q in res["TC5_card"]); p("\n%s (limit 1e-9)" % ("PASSED" if res["TC5_card_passed"] else "FAILED"))
    json.dump(res, open(os.path.join(HERE, "tests4.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "tests4.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    a = sys.argv[1:]
    run(a[1]) if a[0] == "run" else dict(cpu=cpu, linear=linear, read=read)[a[0]]()
