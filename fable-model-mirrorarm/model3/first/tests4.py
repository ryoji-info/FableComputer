# -*- coding: utf-8 -*-
"""Tests TC2 to TC5 of round 3 (first code).  Written 24 December 2026.
usage   tests4.py cpu2 | cpu5 | lin                 on the processor: the runs that the card is compared with; the linear program (noise at rest, answer to a weak clock)
        tests4.py tc2 | tc3 | tc4 | tc5 ...         on the graphics processor (only through common\\with_gpu.py)
Each writes <name>.json and prints its numbers.  Seeds: 5,900,000,000 + 1,000,000 test + 1,000 job + row."""
import json
import math
import os
import sys
import time

import numpy as np

import cell4 as M
from arms4 import ARM, FR, STRIP, W0_UM

HERE = M.HERE; OLD = os.path.normpath(os.path.join(HERE, "..", "..", "model2", "first", "rows")); A, S = ARM["A85"], ARM["A85S"]; WIDE, SLIM = 1.2088, 0.7912
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); seed = lambda t, j, k: 5900000000 + 1000000 * t + 1000 * j + k
cx = lambda z: [float(np.real(z)), float(np.imag(z))]; deg = lambda z: float(np.degrees(np.angle(z)))


def save(name, d):
    json.dump(d, open(os.path.join(HERE, name + ".json"), "w", encoding="utf-8"), indent=1, allow_nan=False); print(name + ".json", time.strftime("%Y-%m-%d %H:%M:%S"), flush=True)


# ------------------------------------------------------------------ TC2: stored rows of round 2 once more, every new thing off
def stored():
    """[(file, tag, row, stored phasors {key: [read end, slot]}, umax, hmin)]"""
    out = []
    for f, tags in (("tune_A85-G-85.json", ["A85-G-85_c0.185_A_nf", "A85-G-85_c0.185_B_nf", "A85-G-85_c0.185_A_t1_3"]), ("test_A85-G-85_c0.185.json", ["A85-G-85_c0.185_A_n1_5", "A85-G-85_c0.185_B_n2_7"]), ("tune_A40-G-40.json", ["A40-G-40_c0.255_B_nf"]), ("test_A40-G-40_c0.255.json", ["A40-G-40_c0.255_A_n1_9", "A40-G-40_c0.255_B_n2_11"])):
        d = load(OLD, f); t = [r["tag"] for r in d["job"]["rows"]]
        for g in tags:
            k = t.index(g); out.append((f, g, d["job"]["rows"][k], {q: np.array(d[p + "_re"][k]) + 1j * np.array(d[p + "_im"][k]) for q, p in (("Z", "Z"), ("Zr", "Zright"), ("Zl", "Zleft"), ("Y", "Y"), ("Z1", "Z1"))}, d["umax"][k], d["hmin"][k]))
    return out


def same_rows(run, nslots):
    """the stored rows through the new program: as they are (bits), and once more with their bits given as levels 0 and 1 (lam)"""
    st = stored(); c = A.cell(); out = []; keys = [k for k in M.ROW if k not in ("lam",)]; rows = [{k: r[2][k] for k in keys} for r in st]
    for lab, rs in (("bits", [dict(r, bits=r["bits"][:nslots]) for r in rows]), ("levels lambda", [dict(r, bits=None, lam=[float(b) for b in r["bits"][:nslots]]) for r in rows])):
        res = run(M.Job(c, rs, "G", nslots=nslots)); ends = slice(0, 5) if nslots == 17 else slice(0, 4)          # with fewer slots the last read end of the last slot is left out (window of the next slot)
        for k, (f, g, r, z, u, h) in enumerate(st):
            e = dict(given_as=lab, row=g, noise_scale=r["noise_scale"], seed=r["seed"], slots=nslots, **{"largest_difference_" + q: float(np.abs(res[q][k][ends] - z[q][ends][:, :nslots]).max()) for q in z}, lost=bool(res["dead"][k]))
            if nslots == 17:
                e.update(speed=[float(res["umax"][k]), u], density=[float(res["hmin"][k]), h])
            out.append(e); print(json.dumps(e), flush=True)
    print("largest difference of any phasor: %.2e" % max(v for e in out for q, v in e.items() if q.startswith("largest")), "in %.0f s" % res["seconds"]); return out


def cpu2():
    import sim4
    save("tc2_cpu", same_rows(sim4.run, 3))


def tc2():
    import card4
    save("tc2_card", same_rows(card4.run, 17))


# ------------------------------------------------------------------ TC3: levels between the bits, held
def held(arm, rows, k=1, nslots=3, **kw):
    import card4
    rows = [dict(r, lam=[float(r["lam"])] * nslots) for r in rows]; job = M.Job(arm.cell(k), rows, "G", nslots=nslots, npp=400 * k, dec=2 * k, **kw); r = card4.run(job, two=False); assert not r["dead"].any(); return r


def tc3():
    out = []
    for fr in FR:
        lams = (0.0, 0.25, 0.5, 0.75, 1.0); r = held(A, [A.row(FR[fr]["clock"], lam=x, fr=fr) for x in lams]); z = r["Z"][:, 1, 2]; p0, p1 = z[0], z[-1]; th = np.angle(p1 - p0); m = abs(p1 - p0) / 2
        for k, x in enumerate(lams):
            u = float(np.real((z[k] - (p0 + p1) / 2) * np.exp(-1j * th)) / m); e = dict(friction_ps=FR[fr]["ps"], clock=FR[fr]["clock"], lam=x, y=cx(z[k]), size=float(abs(z[k])), phase_deg=deg(z[k]), u=u, across=float(np.imag((z[k] - (p0 + p1) / 2) * np.exp(-1j * th)) / m), umax=float(r["umax"][k]), hmin=float(r["hmin"][k]), all_read_ends=[cx(v) for v in r["Z"][k, :3, 2]])
            out.append(e); print("| %.2f ps | %.3f | %.2f | %.4f | %.2f | %+.4f | %+.4f | %.4f | %.4f |" % (e["friction_ps"], e["clock"], x, e["size"], e["phase_deg"], u, e["across"], e["umax"], e["hmin"]), flush=True)
        print("   %s ps: P1 - P0: size %.4f, phase %.2f; M %.4f" % (fr, abs(p1 - p0), np.degrees(th), m))
    save("tc3", out)


# ------------------------------------------------------------------ TC4: another width
def lin():
    """linear program: noise of the read at rest for the widths (wall read and strip read), answer to a weak clock"""
    from lin4 import Lin
    old = load(HERE, "..", "..", "model2", "first", "lin_arms.json"); old = {x["set"]: x for x in old}; noise, ans = [], []
    for fr, name in (("0.85", "A85-G-85"), ("0.40", "A40-G-40")):
        for arm in (A, S):
            for w in (1.0, SLIM, WIDE):
                for own in ((True,) if w == 1.0 else (True, False)):
                    for b in (0, 1):
                        g = arm.gc0 / (w if own else 1.0); L = Lin(arm.cell(), 4 * arm.cell().N, lev=arm.lv[b], gc=g, lc=arm.lc, kappa=0.45, tau=FR[fr]["tau"]); r = L.rms(W=W0_UM * w, read="strip" if arm.has_strip else "wall")
                        e = dict(arm=arm.name, friction_ps=FR[fr]["ps"], width=w, g_c=g, g_c_of_this_width=own, bit=b, rms=r); noise.append(e)
                        if arm is S:
                            e["rms_wall_read"] = L.rms(W=W0_UM * w)
                        elif w == 1.0:
                            e["round_2"] = old[name]["rms_1um"][b] / math.sqrt(W0_UM); assert abs(r / e["round_2"] - 1) < 1e-9
        for b in (0, 1):                                              # steady answer of the strip arm and of the arm to a weak clock, per unit clock
            for arm in (A, S):
                v = [Lin(arm.cell(), f * arm.cell().N, lev=arm.lv[b], gc=arm.gc0, lc=arm.lc, kappa=0.45, tau=FR[fr]["tau"]) for f in (2, 4, 8)]
                e = dict(arm=arm.name, friction_ps=FR[fr]["ps"], bit=b, cells=[L.n for L in v], wall=[cx(L.answer(arm.el)) for L in v]); ans.append(e)
                if arm.has_strip:
                    e["strip"] = [cx(L.answer(arm.el, "strip")) for L in v]
                print(arm.name, fr, "bit", b, "answer per unit clock, wall:", " ".join("%.5f %.3f deg" % (abs(complex(*x)), deg(complex(*x))) for x in e["wall"]), "; strip:", " ".join("%.5f %.3f deg" % (abs(complex(*x)), deg(complex(*x))) for x in e.get("strip", [])), flush=True)
    for e in noise:
        s = [x for x in noise if x["arm"] == e["arm"] and x["friction_ps"] == e["friction_ps"] and x["bit"] == e["bit"] and x["width"] == 1.0][0]; e["over_the_standard_arm"] = e["rms"] / s["rms"]; e["of_the_width_alone"] = 1 / math.sqrt(e["width"]); e["of_g_c"] = e["over_the_standard_arm"] / e["of_the_width_alone"]
        print("%-5s %.2f ps width %.4f g_c %.4f bit %d: rms per quadrature %.6f, over the standard arm %.4f = %.4f (width) x %.4f (g_c)%s" % (e["arm"], e["friction_ps"], e["width"], e["g_c"], e["bit"], e["rms"], e["over_the_standard_arm"], e["of_the_width_alone"], e["of_g_c"], "; wall read %.6f" % e["rms_wall_read"] if "rms_wall_read" in e else ""), flush=True)
    save("lin_first", dict(noise=noise, answer=ans))


def tc4():
    """noise at rest (no clock): in every job the five cases have the same 64 seeds, so that their ratios are nearly free of chance; and the noise-free outputs of the two bits"""
    import card4
    ref = {(e["friction_ps"], e["width"], e["g_c_of_this_width"], e["bit"]): e for e in load(HERE, "lin_first.json")["noise"] if e["arm"] == "A85"}; out = []; n = 64; cases = [(1.0, True), (SLIM, True), (WIDE, True), (SLIM, False), (WIDE, False)]; tend = 900.0; reads = np.arange(60.0, tend - 1, 3 * M.TC)
    for j, (fr, b) in enumerate((f, b) for f in FR for b in (0, 1)):
        rows = [dict(A.row(0.0, lam=[float(b)], fr=fr, width=w, noise=1.0, seed=seed(4, j, k)), **({} if own else dict(gc=A.gc0))) for w, own in cases for k in range(n)]
        r = card4.run(M.Job(A.cell(), rows, "G", nslots=1, env="steady", reads=reads, tend=tend), two=False); v = (np.abs(r["Z"]) ** 2 / 2).reshape(len(cases), n, -1); base = v[0].mean(); assert not r["dead"].any()
        for i, (w, own) in enumerate(cases):
            e = ref[(FR[fr]["ps"], w, own, b)]; rms = math.sqrt(v[i].mean()); per = v[i].mean(1); chance = float(per.std(ddof=1) / math.sqrt(n) / v[i].mean() / 2); q = math.sqrt(v[i].mean() / base); d = per / per.mean() - v[0].mean(1) / base; dq = float(d.std(ddof=1) / math.sqrt(n) / 2)
            x = dict(friction_ps=FR[fr]["ps"], bit=b, width=w, g_c=float(rows[i * n]["gc"]), g_c_of_this_width=own, rows=n, reads=int(v.shape[2]), rms=rms, linear=e["rms"], over_linear=rms / e["rms"], chance=chance, over_the_standard_arm=q, chance_of_the_ratio=dq, width_alone=1 / math.sqrt(w), over_width_alone=q * math.sqrt(w), linear_of_g_c=e["of_g_c"], over_width_and_g_c=q * math.sqrt(w) / e["of_g_c"], seconds=r["seconds"]); out.append(x)
            print("%.2f ps bit %d width %.4f g_c %.4f%s: rms %.6f (linear %.6f, ratio %.4f, chance %.4f); over the standard arm %.4f (chance %.4f) = %.4f x %.4f; the part of g_c in the linear program %.4f; quotient %.4f" % (x["friction_ps"], b, w, x["g_c"], "" if own else " (of the standard arm)", rms, e["rms"], x["over_linear"], chance, q, dq, x["width_alone"], x["over_width_alone"], x["linear_of_g_c"], x["over_width_and_g_c"]), flush=True)
    free = []
    for fr in FR:
        rows = [A.row(FR[fr]["clock"], lam=float(b), fr=fr, width=w) for w in (1.0, SLIM, WIDE) for b in (0, 1)]; r = held(A, rows); z = r["Z"][:, 1, 2]
        for i, w in enumerate((1.0, SLIM, WIDE)):
            p0, p1 = z[2 * i], z[2 * i + 1]; x = dict(friction_ps=FR[fr]["ps"], clock=FR[fr]["clock"], width=w, g_c=rows[2 * i]["gc"], P0=cx(p0), P1=cx(p1), size=[float(abs(p0)), float(abs(p1))], phase_deg=[deg(p0), deg(p1)], theta_deg=deg(p1 - p0), wave_unequal=float(abs(p1 - p0)), umax=float(r["umax"][2 * i:2 * i + 2].max()), hmin=float(r["hmin"][2 * i:2 * i + 2].min())); free.append(x)
            print("| %.2f ps | %.4f | %.4f | %.4f, %.2f | %.4f, %.2f | %.4f, %.2f | %.4f, %.4f |" % (x["friction_ps"], w, x["g_c"], abs(p0), deg(p0), abs(p1), deg(p1), x["wave_unequal"], x["theta_deg"], x["umax"], x["hmin"]), flush=True)
    save("tc4", dict(noise_at_rest=out, noise_free=free))


# ------------------------------------------------------------------ TC5: the strip read
def rows5():
    """rows with every new thing: strip, levels between the bits, another width, noise, both friction times, two slots"""
    r = [S.row(0.26, lam=[0.3, 0.85, 0.1], fr="0.85", width=SLIM, noise=1.0, seed=seed(5, 0, 0)), S.row(0.375, lam=[1.0, 0.45, 0.0], fr="0.40", width=WIDE, noise=2.0, seed=seed(5, 0, 1)), S.row(0.267, lam=[0.0, 1.0, 0.5], fr="0.85", noise=1.0, seed=seed(5, 0, 2)), S.row(0.26, lam=[0.0, 1.0, 0.5], fr="0.85"), S.row(0.38, lam=[0.62, 0.0, 1.0], fr="0.40", width=SLIM)]
    return M.Job(S.cell(), r, "G", nslots=3)


KEYS5 = ("S", "Sr", "Sl", "SE", "Z", "Zr", "Zl", "Y", "state", "umax", "hmin", "qin")


def cpu5():
    import sim4
    r = sim4.run(rows5()); np.savez(os.path.join(HERE, "tc5_cpu.npz"), **{k: r[k] for k in KEYS5}); print("tc5_cpu.npz: %.0f s, largest speed %s, lowest density %s, lost %s, |S| at 42.864 %s" % (r["seconds"], np.round(r["umax"], 4), np.round(r["hmin"], 4), r["dead"], np.round(np.abs(r["S"][:, 1]), 4).tolist()), time.strftime("%H:%M:%S"))


def tc5():
    import card4
    D = np.load(os.path.join(HERE, "tc5_cpu.npz")); r = card4.run(rows5()); out = dict(card_against_processor={k: float(np.abs(r[k] - D[k]).max()) for k in KEYS5}); print("card against processor, five rows of three slots, largest differences:", json.dumps(out["card_against_processor"]), flush=True)
    ans = {(e["arm"], e["friction_ps"], e["bit"]): e for e in load(HERE, "lin_first.json")["answer"]}; weak, strong = [], []
    for k in (1, 2, 3):                                               # weak clock against the linear answer, on three grids
        for fr in FR:
            for arm in (S, A):
                r = held(arm, [arm.row(0.002, lam=float(b), fr=fr) for b in (0, 1)], k)
                for b in (0, 1):
                    for read in (("strip", "wall") if arm is S else ("wall",)):
                        z = r["S" if read == "strip" else "Z"][b, 1, 2] / 0.002; e = ans[(arm.name, FR[fr]["ps"], b)][read]; v = [complex(*x) for x in e]; ref = v[-1] + (v[-1] - v[-2]) / 3; x = dict(arm=arm.name, read=read, friction_ps=FR[fr]["ps"], bit=b, cells=214 * k, answer=float(abs(z)), phase_deg=deg(z), linear=float(abs(ref)), linear_phase_deg=deg(ref), difference=float(abs(z - ref) / abs(ref))); weak.append(x)
                        print("weak clock: %-5s %-5s %.2f ps bit %d, %d cells: %.5f %.3f deg per unit clock; linear %.5f %.3f deg; difference %.5f of it" % (arm.name, read, x["friction_ps"], b, x["cells"], x["answer"], x["phase_deg"], x["linear"], x["linear_phase_deg"], x["difference"]), flush=True)
    for fr in FR:                                                     # the strip read against the wall read of the same run
        cl = [0.002] + STRIP[fr]["clocks"]; r = held(S, [S.row(c, lam=float(b), fr=fr) for c in cl for b in (0, 1)]); s, w = r["S"][:, 1, 2], r["Z"][:, 1, 2]
        for i, c in enumerate(cl):
            f = 1 / c if c == 0.002 else 1.0; s0, s1, w0, w1 = (x * f for x in (s[2 * i], s[2 * i + 1], w[2 * i], w[2 * i + 1])); x = dict(friction_ps=FR[fr]["ps"], clock=c, strip=[cx(s0), cx(s1)], wall=[cx(w0), cx(w1)], size_strip=[float(abs(s0)), float(abs(s1))], size_wall=[float(abs(w0)), float(abs(w1))], phase_strip_less_wall_deg=[deg(s0 / w0), deg(s1 / w1)], strip_over_wall=[float(abs(s0 / w0)), float(abs(s1 / w1))], wave_strip=float(abs(s1 - s0)), wave_wall=float(abs(w1 - w0)), wave_strip_over_wall=float(abs(s1 - s0) / abs(w1 - w0)), umax=[float(v) for v in r["umax"][2 * i:2 * i + 2]], hmin=[float(v) for v in r["hmin"][2 * i:2 * i + 2]]); strong.append(x)
            print("| %.2f ps | %.3f | %.4f, %.4f | %.4f, %.4f | %.4f, %.4f | %.4f / %.4f = %.4f | %.4f | %.4f |" % (x["friction_ps"], c, *x["size_strip"], *x["size_wall"], *x["strip_over_wall"], x["wave_strip"], x["wave_wall"], x["wave_strip_over_wall"], max(x["umax"]), min(x["hmin"])), flush=True)
    out.update(weak_clock=weak, strip_against_wall=strong); save("tc5", out)


if __name__ == "__main__":
    for w in sys.argv[1:]:
        t = time.time(); print("====", w, time.strftime("%H:%M:%S"), flush=True); globals()[w](); print("%s: %.0f s" % (w, time.time() - t), flush=True)
