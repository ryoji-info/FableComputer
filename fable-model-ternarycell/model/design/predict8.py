# -*- coding: utf-8 -*-
"""predict8.py (lane design, Part VIII round 1): predictions8.json for the two codes (PLAN8 Section 4, point 1).
How: outputs without noise from the design program (tables8.json: 100 and 200 cells per half), thermal noise of one arm to first order (noise8_*.json from adj8.py), arms independent.  Every set is drawn M = 2,000 groups long with the plan's rules
(sets8.draw, stream 2, which no run uses); every read gets its fixed deviation and its spread, and the chance of a wrong read from the normal distribution.  Expected numbers = chance times reads of the set; the ranges hold 95 % of 4,000 drawn sets.
"first" and "second": step and axis of Part VII's two codes for the same arm (p7codes.json, their sets HS-85 and HS-40), the noise of an arm in units of density from the design program, everything else from the design program."""
import hashlib
import json
import math
import os
import sys
import time

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sets8 import draw, fr                                                         # noqa

T = json.load(open(os.path.join(HERE, "tables8.json")))
P7 = json.load(open(os.path.join(HERE, "p7codes.json")))
Q = lambda x: ndtr(-x)
M = 2000
BASE = {"R-SG": (16, 8), "R-OO": (16, 8), "U": (8, 0), "S-SG": (8, 4), "B2-SG": (8, 0), "B2-OO": (4, 0), "A8": (4, 0)}
FULL = {"R-SG": (64, 32), "R-OO": (64, 32), "U": (32, 0), "S-SG": (32, 16), "B2-SG": (32, 0), "B2-OO": (16, 0), "A8": (16, 0)}


def noise(ps, N):
    f = os.path.join(HERE, "noise8_%02d_%d.json" % (round(100 * ps), N))
    return json.load(open(f)) if os.path.exists(f) else None


class Prog:
    """one program's arm at one friction time: everything in steps"""

    def __init__(s, name, ps):
        s.name, s.ps = name, ps
        N = 200 if name == "design_200" else 100
        t = s.t = T["%.2f_%d" % (ps, N)]
        n100 = noise(ps, 100)
        s.step, s.theta = t["step"], t["theta_deg"]
        k = 1.0                                                                    # noise in units of density relative to 100 cells
        g = sorted({q["g"] for q in n100["rows"] if q["eps"] == 0})
        val = {(q["lev"], q["g"], q["eps"]): q["along"] for q in n100["rows"]}
        s.ratio = {("H", 1.0): 1.0, ("L", 1.0): 1.0, ("H", 0.0): 1.0, ("L", 0.0): 1.0}
        if name == "design_200" and noise(ps, 200):
            for q in noise(ps, 200)["rows"]:
                s.ratio[(q["lev"], q["g"])] = q["along"] / val[(q["lev"], q["g"], 0.0)]
        if name in ("first", "second"):
            s.step, s.theta = P7[str(ps)][name]["step"], P7[str(ps)][name]["theta_deg"]
        s.sig = {}
        for lev in "HL":
            f = PchipInterpolator(g, [val[(lev, x, 0.0)] for x in g])
            r0, r1 = s.ratio[(lev, 0.0)], s.ratio[(lev, 1.0)]
            s.sig[lev] = lambda x, f=f, r0=r0, r1=r1: f(x) * (r0 + (r1 - r0) * x) / s.step
        s.sig_eps = {lev: {e: (val[(lev, 1.0, e)] * s.ratio[(lev, 1.0)] / s.step) for e in (-0.02, -0.01, 0.0, 0.01, 0.02)} for lev in "HL"}
        c = t["clock_sizes"]
        s.u = PchipInterpolator(c["g"], c["u"])
        s.inv = PchipInterpolator(c["u"], c["g"])
        s.g1, s.g2 = c["g_1"], c["g_2"]
        s.D = {lev: dict(zip((-0.02, -0.01, 0.0, 0.01, 0.02), [q[0] for q in t["eps_arm"][lev]])) for lev in "HL"}
        s.ch = {k_: v[0] for k_, v in t["change_arm"].items()}                       # "HL+": arm that went from H to L, g = +1


def simulate(p, name, table=True):
    """deviation without noise [M, 16, 16], variance at scale 1, nonzero trits, count: all in steps (or for B2 also in steps)"""
    typ = name[:-3]
    tab = dict(g1=p.g1, g2=p.g2, G=p.inv)
    dev, var, nz, cnt = [], [], [], []
    for k in range(M):
        d = draw(name, 2, k, tab)
        hi, g, t, q, eps = d["hi"][:, :, 1:], d["g"][:, 1:], d["t"][:, 1:], d["q"][:, 1:].astype(float), d["eps"]
        ag, sg = np.abs(g), np.sign(g)
        if typ == "U":
            sH = np.array([[p.sig_eps["H"][round(e, 4)] for e in r] for r in eps])[:, :, None]
            sL = np.array([[p.sig_eps["L"][round(e, 4)] for e in r] for r in eps])[:, :, None]
            D = np.where(hi == 1, np.array([[p.D["H"][round(e, 4)] for e in r] for r in eps])[:, :, None], np.array([[p.D["L"][round(e, 4)] for e in r] for r in eps])[:, :, None])
            v = np.where(hi == 1, sH, sL) ** 2
            e_ = sg * (D[:, 0] - D[:, 1])
        else:
            v = np.where(hi == 1, p.sig["H"](ag)[:, None], p.sig["L"](ag)[:, None]) ** 2
            e_ = np.zeros_like(g)
        val = q / 3.0 if typ.startswith("B2") else q
        if typ in ("B2-SG", "B2-OO", "A8"):
            e_ = t * (sg * p.u(ag) - val)
        if typ == "S-SG":
            h0 = d["hi"]
            for a, s_ in ((0, 1.0), (1, -1.0)):
                a0, a1 = h0[:, a, :-1], h0[:, a, 1:]
                e_ = e_ + s_ * (np.where((a0 == 1) & (a1 == 0), np.where(sg > 0, p.ch["HL+"], p.ch["HL-"]), 0) + np.where((a0 == 0) & (a1 == 1), np.where(sg > 0, p.ch["LH+"], p.ch["LH-"]), 0))
        dev.append(e_)
        var.append(v.sum(1))
        nz.append(t != 0)
        cnt.append(t * val)
    return tuple(np.array(x) for x in (dev, var, nz, cnt))


def rows_of(a, K):
    if K <= 16:
        return a.reshape(M, 16 // K, K, 16).sum(2)                                   # [group, row, slot]
    m = K // 16
    return a[:M // m * m].reshape(M // m, m * 16, 16).sum(1)[:, None]


def rng95(rate, G, reads, rng):
    """rate: expected wrong reads of each drawn unit (group or joined groups); G units per set"""
    if G < 1:
        return None
    mu = rng.choice(rate, (4000, G)).sum(1)
    c = rng.poisson(mu)
    return [int(np.percentile(c, 2.5)), int(np.percentile(c, 97.5))]


def per_set(name, progs):
    typ, ps = name[:-3], fr(name)
    Ks = (1, 2, 4, 8, 16) if typ.startswith("B2") else ((16, 64) if typ == "A8" else (1, 2, 4, 8, 16, 32, 64) if typ != "U" else (1, 2, 4, 8, 16, 32))
    unit = 1 / 3 if typ.startswith("B2") else 1.0
    out = dict(name=name, friction_ps=ps, unit="third of a step" if unit < 1 else "step", programs={})
    for p in progs:
        dev, var, nz, cnt = simulate(p, name)
        rng = np.random.Generator(np.random.PCG64([20261227, 900, 7]))
        o = dict(step=p.step, theta_deg=p.theta, zeros=dict(H=[0.0, 0.0], L=[0.0, 0.0]), per_K=[])
        for K in Ks:
            e, v1 = rows_of(dev, K), rows_of(var, K)
            if typ == "A8":
                c = rows_of(cnt, K)
                n0, n1 = float(np.sqrt((e ** 2).mean())), float(np.sqrt((e ** 2 + v1).mean()))
                sig = float((c ** 2).mean())
                o["per_K"].append(dict(K=K, rms_e_noise_free=n0, rms_e_with_noise=n1, ratio_dB_noise_free=10 * math.log10(sig / n0 ** 2) if n0 > 0 else None, ratio_dB_with_noise=10 * math.log10(sig / n1 ** 2),
                                       reads=dict(base=BASE[typ][0] * 16 * 16 // K, full=FULL[typ][0] * 16 * 16 // K)))
                continue
            sp = float(np.sqrt(v1.mean())) / unit
            q = dict(K=K, spread=sp, F_plain=0.5 / sp, F_parity=1.0 / sp, rms_v_minus_c=float(np.sqrt((e ** 2 + v1).mean())) / unit, rms_v_minus_c_noise_free=float(np.sqrt((e ** 2).mean())) / unit,
                     largest_v_minus_c_noise_free=float(np.abs(e).max()) / unit, wrong_noise_free_share=dict(plain=float((np.abs(e) / unit > 0.5).mean()), parity=float((np.abs(e) / unit > 1.0).mean())), expected_wrong=[])
            for i, sc in ((0, 1), (1, 2)):
                if BASE[typ][i] == 0:
                    continue
                s_ = np.sqrt(v1) * sc
                pr = {nm: Q((h * unit - e) / s_) + Q((h * unit + e) / s_) for nm, h in (("plain", 0.5), ("parity", 1.0))}
                for size, G in (("base", BASE[typ][i]), ("full", FULL[typ][i])):
                    U = G if K <= 16 else G // (K // 16)
                    reads = U * 16 * (16 // K if K <= 16 else 1)
                    r = dict(noise_scale=sc, size=size, groups=G, reads=reads)
                    for nm in pr:
                        if nm == "parity" and typ in ("R-OO", "B2-OO"):
                            continue
                        rate = pr[nm].reshape(len(pr[nm]), -1).sum(1)
                        r[nm] = float(rate.mean() * U)
                        r[nm + "_95"] = rng95(rate, U, reads, rng)
                    q["expected_wrong"].append(r)
            o["per_K"].append(q)
        if typ.startswith("B2"):
            o["g_1"], o["g_2"] = p.g1, p.g2
            if typ == "B2-SG":
                e13 = (p.u(1 / 3) - 1 / 3) * 3
                o["without_table"] = dict(error_of_a_cell_thirds=dict(d1=float(e13)), note="g = |d|/3: u(1/3) in place of 1/3")
            else:
                o["without_table"] = dict(error_of_a_cell_thirds=dict(d1=float((p.u(1 / 3) - 1 / 3) * 3), d2=float((p.u(2 / 3) - 2 / 3) * 3)))
            rng2 = np.random.Generator(np.random.PCG64([20261227, 901]))
            o["without_table"]["wrong_share_noise_free"] = {}
            for K in Ks:
                t_ = rng2.integers(-1, 2, (200000 // K, K))
                d_ = np.array([-3, -1, 1, 3])[rng2.integers(0, 4, t_.shape)] if typ == "B2-SG" else rng2.integers(0, 4, t_.shape)
                er = (t_ * (np.sign(d_) * p.u(np.abs(d_) / 3) * 3 - d_)).sum(1)
                o["without_table"]["wrong_share_noise_free"][str(K)] = dict(plain=float((abs(er) > 0.5).mean()), **({"parity": float((abs(er) > 1.0).mean())} if typ == "B2-SG" else {}))
        out["programs"][p.name] = o
    return out


def codes_T0():
    """what T0 and the tables should give in the codes: the range of the two grids of the design program"""
    r = {}
    for ps in ("0.85", "0.40"):
        a, b = T[ps + "_100"], T[ps + "_200"]
        k = str(float(ps))
        rng = lambda f: sorted([f(a), f(b)])
        r[ps] = dict(step={c: P7[k][c]["step"] for c in ("first", "second")}, theta_deg={c: P7[k][c]["theta_deg"] for c in ("first", "second")}, zeros="0 to rounding", mirror="0 to rounding", largest_y_at_g_0="below 0.0001 steps", histories="below 0.0001 steps, both inputs",
                     weight_change_along=rng(lambda t: t["weight_change"]["g_plus"]["largest_along"]), weight_change_across=rng(lambda t: t["weight_change"]["g_plus"]["largest_across"]), g_1=rng(lambda t: t["clock_sizes"]["g_1"]), g_2=rng(lambda t: t["clock_sizes"]["g_2"]),
                     inner_only=[dict(outer_level=a["inner_only"][i]["outer_level"], step_fraction=rng(lambda t: t["inner_only"][i]["step_fraction"]), angle_deg=rng(lambda t: t["inner_only"][i]["angle_deg"])) for i in range(3)],
                     one_arm_longer_along={lev: {str(e): rng(lambda t: t["eps_arm"][lev][j][0]) for j, e in enumerate((-0.02, -0.01, 0.0, 0.01, 0.02))} for lev in "HL"},
                     trim_d=[dict(eps_P=x["eps_P"], zero=x["zero"], d=None if x["d"] is None or y["d"] is None else sorted([x["d"], y["d"]]), w_left=None if x["d"] is None or y["d"] is None else sorted([x["w_left"], y["w_left"]])) for x, y in zip(a["trim"], b["trim"])])
    return r


if __name__ == "__main__":
    t0 = time.time()
    names = ["design_100"] + (["design_200"] if all("%.2f_200" % q in T for q in (0.85, 0.40)) else []) + ["first", "second"]
    P = {ps: [Prog(n, ps) for n in names] for ps in (0.85, 0.40)}
    sets = []
    for typ in ("R-SG", "R-OO", "U", "S-SG", "B2-SG", "A8", "B2-OO"):
        for q in ("85", "40"):
            sets.append(per_set("%s-%s" % (typ, q), P[fr("%s-%s" % (typ, q))]))
            s = sets[-1]
            for nm, o in s["programs"].items():
                if typ == "A8":
                    print("%-9s %-10s step %.4f axis %.2f  " % (s["name"], nm, o["step"], o["theta_deg"]) + "; ".join("K %d: rms e %.4f -> %.4f steps, %.2f dB with noise (%.1f without)" % (r["K"], r["rms_e_noise_free"], r["rms_e_with_noise"], r["ratio_dB_with_noise"], r["ratio_dB_noise_free"]) for r in o["per_K"]))
                else:
                    print("%-9s %-10s step %.4f axis %.2f  F_plain " % (s["name"], nm, o["step"], o["theta_deg"]) + " ".join("%d:%.2f" % (r["K"], r["F_plain"]) for r in o["per_K"]) + "   expected wrong at K 16: " + "; ".join(
                        "%s scale %d of %d: plain %.3g %s%s" % (r["size"], r["noise_scale"], r["reads"], r["plain"], r["plain_95"], ", parity %.2g" % r["parity"] if "parity" in r else "") for r in [x for x in o["per_K"] if x["K"] == 16][0]["expected_wrong"]))
            sys.stdout.flush()
    out = dict(what="Predictions of lane design for the two codes, PLAN8 Section 4 point 1. Label: in-model, one program (the design program). No folder of a code was opened.", made_by="lane design, Claude Opus 5.6", written=time.strftime("%Y-%m-%d %H:%M:%S JST"),
               method=__doc__, read_end=42.864, clocks={"0.85": 0.260, "0.40": 0.375},
               chance_error_of_F="A code takes spread_K from its tuning reads: 4 groups are 64 reads of K = 16 (chance error 9 %), 32 of K = 32 (12 %), 16 of K = 64 (18 %), 1,024 of K = 1 (2.2 %). A measured F outside these errors around the numbers here would contradict them.",
               expected_in_the_codes=codes_T0(), lost_rows="None expected at noise scale 1. At scale 2 and 0.40 ps a lost row is possible in the second code: in Part VII one of its 960 new rows went down to a density of 0.0044 there and recovered (its REPORT.md, point 7).",
               T0_and_tables=T, noise={"%.2f_%d" % (ps, N): noise(ps, N) for ps in (0.85, 0.40) for N in (100, 200) if noise(ps, N)}, part_VII_codes=P7, sets=sets, programs=dict(design_100="design program, 100 cells per half (3.85 nm)", design_200="design program, 200 cells per half", first="expected in Part VII's first code",
               second="expected in Part VII's second code"))
    # the design program's own rows with noise that exist at this moment (random rows, plan's sets, test groups 0 ...), as a check of the noise to first order
    import glob
    import read8
    out["own_rows"] = {}
    for nm in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40"):
        if glob.glob(os.path.join(HERE, "rows", nm + "_t1_s1_g*.npz")):
            d = read8.load(nm, 1, 1.0)
            out["own_rows"][nm] = dict(noise_scale=1, groups=len(d["groups"]), rows_lost=d["lost"], speed=d["umax"], density_min=d["hmin"], per_K=read8.counts(nm, d, fr(nm), (1, 2, 4, 8, 16, 32, 64)))
            print(nm, len(d["groups"]), "groups of own rows: F_plain", " ".join("%d:%.2f" % (r["K"], r["F_plain"]) for r in out["own_rows"][nm]["per_K"]), "wrong plain", [r["wrong_plain"] for r in out["own_rows"][nm]["per_K"]])
    f = os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else "predictions8_try.json")
    txt = json.dumps(out, indent=1, allow_nan=False)
    open(f, "w", encoding="utf-8").write(txt)
    print("written %s, %.0f s, SHA-256 %s, %s" % (f, time.time() - t0, hashlib.sha256(open(f, "rb").read()).hexdigest(), time.strftime("%H:%M:%S")))
