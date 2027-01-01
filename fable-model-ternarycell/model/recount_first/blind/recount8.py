# -*- coding: utf-8 -*-
"""Blind recount of the first code of Part VIII, round 1.

Written from PLAN8.md (Sections 1.2, 1.3 and 2), result_schema8.md and ROWS8.md alone, before any reader, table or result of the driver was
opened.  Input: first\\rows\\ only.  Output: recount8_first.json (layout of result_schema8.md, section 1, with additions) and
recount8_wrong_reads.json (every wrong read by its place).

usage: recount8.py [output folder]"""
import os
import sys

for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "2"
import json
import math
import platform
import time

import numpy as np
import scipy
from scipy.interpolate import PchipInterpolator

from rows_in import CLOCK, E, FR, Block, joined, read_set, yy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE
KS = [1, 2, 4, 8, 16, 32, 64]
BASE = {"R-SG": {1: 16, 2: 8}, "R-OO": {1: 16, 2: 8}, "U": {1: 8}, "S-SG": {1: 8, 2: 4}, "B2-SG": {1: 8}, "B2-OO": {1: 4}, "A8": {1: 4}}


def c2(z):
    return [float(np.real(z)), float(np.imag(z))]


# ---------------------------------------------------------------------------------------------------------------- step and axis (plan, 1.3)

def frame_of(B):
    """theta and s from the noise-free tuning rows (Block of tune_nf): a_X over counted slots with |g| = 1, state X slot by slot"""
    a, cnt, var = {}, {}, {}
    for X, k, h in (("PH", 0, 1), ("PL", 0, 0), ("NH", 1, 1), ("NL", 1, 0)):
        y, g, H = B.y[:, :, k, E, 1:], B.g[:, :, k, 1:], B.H[:, :, k, 1:]
        m = (np.abs(g) == 1) & (H == h)
        q = y[m] / g[m]
        a[X], cnt[X] = q.mean(), int(m.sum())
        var[X] = float(np.abs(q - q.mean()).max())
    return frame_from(a, cnt, var)


def frame_from(a, cnt=None, var=None):
    S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    th, s = float(np.angle(S)), float(abs(S))
    rot = np.exp(-1j * th) / s
    oH, oL = (a["PH"] + a["NH"]) * rot, (a["PL"] + a["NL"]) * rot
    return dict(a=a, n=cnt, largest_deviation=var, theta=th, s=s, rot=rot, oH=oH, oL=oL)


def frame_json(F):
    d = {"theta_deg": math.degrees(F["theta"]), "step": F["s"], "a": {X: c2(F["a"][X]) for X in ("PH", "PL", "NH", "NL")},
         "zeros": {"H": c2(F["oH"]), "L": c2(F["oL"])}}
    if F["n"]:
        d["slots_per_state"] = F["n"]
        d["largest_deviation_from_the_mean_in_steps"] = {X: F["largest_deviation"][X] / F["s"] for X in F["n"]}
    return d


# ---------------------------------------------------------------------------------------------------------------- reads (plan, 1.3)

def dec_plain(x):
    return np.floor(x + 0.5)


def dec_parity(x, n):
    """the integer of the parity of n nearest to x: n - 2 round((n - x) / 2)"""
    return n - 2 * np.floor((n - x) / 2 + 0.5)


class Reads:
    """reads of K cells of a block (or of outputs put in its place), counted slots only; v in units of 1/unit of a step"""

    def __init__(self, B, F, K, unit, val, z=None, upto=None):
        G = B.G if upto is None else upto
        z = (B.cells() if z is None else z)[:G]
        t = B.t[:G, :, 0]
        Z = joined(z, K)[:, 1:] * F["rot"]
        self.v = Z.real * unit
        self.w = Z.imag * unit
        self.c = joined(t * val[:G], K)[:, 1:]
        self.n = joined((t != 0).astype(int), K)[:, 1:]
        self.d = self.v - self.c
        self.N = self.v.size

    def judge(self, parity, plain=True):
        o = {"reads": int(self.N)}
        d = self.d
        if plain:
            p = dec_plain(self.v)
            bad = p != self.c
            o["wrong_plain"] = int(bad.sum())
            o["lowest_right_plain"] = float(((0.5 - np.abs(d[~bad])) / 0.5).min()) if (~bad).any() else None
            o["nearest_to_a_plain_threshold"] = float(np.abs(self.v - np.floor(self.v) - 0.5).min())
        if parity:
            q = dec_parity(self.v, self.n)
            bad = q != self.c
            o["wrong_parity"] = int(bad.sum())
            o["lowest_right_parity"] = float((1.0 - np.abs(d[~bad])).min()) if (~bad).any() else None
        o["mean_v_minus_c"] = float(d.mean())
        o["rms_v_minus_c"] = float(np.sqrt((d ** 2).mean()))
        o["largest_abs_v_minus_c"] = float(np.abs(d).max())
        o["rms_w"] = float(np.sqrt((self.w ** 2).mean()))
        o["largest_abs_w"] = float(np.abs(self.w).max())
        return o

    def wrong(self, parity):
        """places (read number from 1, slot 1 to 16) of the wrong reads: plain and parity"""
        L = []
        p = dec_plain(self.v)
        q = dec_parity(self.v, self.n) if parity else p
        for i, k in zip(*np.nonzero((p != self.c) | (q != self.c))):
            L.append(dict(read=int(i) + 1, slot=int(k) + 1, v=float(self.v[i, k]), c=float(self.c[i, k]), n=int(self.n[i, k]),
                          plain=float(p[i, k]), parity=float(q[i, k]) if parity else None))
        return L


def value(B, inp):
    """the value q the input stands for, [group, cell, slot]; both arms of a cell must have the same input"""
    x = B.inp[:, :, 0].copy()
    if not np.array_equal(x[:, :, 1:], B.inp[:, :, 1, 1:]):
        raise ValueError("the two arms of a cell have different inputs")
    x[:, :, 0] = 0                                       # slot 0 is not counted
    return {"sign": 2 * x - 1, "on_off": x, "digit": x, "number": (2 * x - 255) / 255}[inp]


def gauss_wrong(reads, half, spread):
    """expected number of wrong reads if v - c were normal with this spread and no offset"""
    return reads * math.erfc(half / spread / math.sqrt(2)) if spread > 0 else 0.0


def count_set(name, F, inp, unit=1, parity=True, frame_name=None, Ks=KS):
    fam, fr = name.rsplit("-", 1)
    rows = read_set(name)
    nf, n1 = Block(rows, "tune_nf"), Block(rows, "tune_n1")
    T = {1: Block(rows, "test_n1"), 2: Block(rows, "test_n2")}
    if F is None:
        F = frame_of(nf)
        frame_name = name
    out = {"name": name, "friction_ps": FR[fr], "clock": CLOCK[fr], "input": inp, "size": "full", "frame_from": frame_name,
           "unit": {1: "step", 3: "third of a step"}[unit]}
    out.update(frame_json(F))
    if frame_name != name:
        out["own_tuning_rows_for_comparison"] = {k: v for k, v in frame_json(frame_of(nf)).items() if k in ("theta_deg", "step", "zeros")}
    m0 = nf.g[..., 1:] == 0
    if m0.any():
        y0 = np.abs(nf.y[:, :, :, E, 1:][m0])
        out["largest_y_at_g_0"] = float(y0.max())
        out["largest_y_at_g_0_in_steps"] = float(y0.max() / F["s"])
        out["slots_with_g_0"] = int(m0.sum())
    out["arm_rows"] = len(rows)
    out["rows_lost"] = int(sum(bool(r["lost"]) for r in rows))
    out["speed_noise_free"], out["density_min_noise_free"] = float(nf.um.max()), float(nf.hm.min())
    out["seconds_per_arm_row"] = float(np.mean([r["_engine"]["seconds_of_one_thread"] / r["_job_n"] for r in rows])) if "_job_n" in rows[0] else None
    out["groups"] = {"tune_nf": nf.G, "tune_n1": n1.G, "test_n1": T[1].G, "test_n2": T[2].G}
    assert np.array_equal(nf.t, n1.t) and np.array_equal(nf.g, n1.g) and np.array_equal(nf.H, n1.H)
    qn = value(nf, inp)
    per, wrong = [], []
    for K in Ks:
        if nf.G * 16 < K:                                # no tuning read of this K
            sp, R0, ntr = None, None, 0
        else:
            R0, R1 = Reads(nf, F, K, unit, qn), Reads(n1, F, K, unit, qn)
            dv, dw = R1.v - R0.v, R1.w - R0.w
            sp, ntr = float(np.sqrt((dv ** 2).mean())), int(dv.size)
        e = {"K": K, "tuning_reads": ntr, "spread": sp, "spread_chance_error": sp / math.sqrt(2 * ntr) if sp else None,
             "spread_across": float(np.sqrt((dw ** 2).mean())) if sp else None, "F_plain": 0.5 / sp if sp else None,
             "F_parity": 1.0 / sp if (sp and parity) else None, "tests": [], "tests_base": []}
        for ns in (1, 2):
            if T[ns].G * 16 < K:
                continue
            q = value(T[ns], inp)
            R = Reads(T[ns], F, K, unit, q)
            if K >= 32 and R.N < 64:
                continue
            o = {"noise_scale": ns, "groups": T[ns].G}
            o.update(R.judge(parity))
            if sp:
                o["gauss_wrong_plain"] = gauss_wrong(R.N, 0.5, ns * sp)
                if parity:
                    o["gauss_wrong_parity"] = gauss_wrong(R.N, 1.0, ns * sp)
            o["speed_with_noise"], o["density_min_with_noise"] = float(T[ns].um.max()), float(T[ns].hm.min())
            e["tests"].append(o)
            for x in R.wrong(parity):
                wrong.append(dict(set=name, noise_scale=ns, K=K, **x))
            gb = BASE[fam][ns]
            Rb = Reads(T[ns], F, K, unit, q, upto=gb) if gb * 16 >= K else None
            if Rb is not None and not (K >= 32 and Rb.N < 64):
                b = {"noise_scale": ns, "groups": gb}
                b.update(Rb.judge(parity))
                e["tests_base"].append(b)
        if R0 is not None:
            j = R0.judge(parity)
            e["noise_free"] = j
            e["noise_on_tuning_groups"] = R1.judge(parity)
        key = "wrong_parity" if parity else "wrong_plain"
        t1 = [o for o in e["tests"] if o["noise_scale"] == 1]
        if t1 and R0 is not None:
            e["works"] = bool(e["noise_free"][key] == 0 and t1[0][key] == 0 and out["rows_lost"] == 0)
            e["works_plain"] = bool(e["noise_free"]["wrong_plain"] == 0 and t1[0]["wrong_plain"] == 0 and out["rows_lost"] == 0)
        elif t1:                                         # no tuning read of this K: the noise-free condition has no read
            e["works"] = bool(t1[0][key] == 0 and out["rows_lost"] == 0)
            e["works_note"] = "no noise-free read of this K (the tuning groups are too few)"
        per.append(e)
    out["per_K"] = per
    return out, wrong, F, (nf, n1, T)


# ---------------------------------------------------------------------------------------------------------------- T0 (plan, 2.1)

def t0(fr):
    rows = read_set("T0-" + fr)
    by = {}
    for r in rows:
        by.setdefault(r["what"], []).append(r)
    held, A = {}, {}
    for r in by["a"]:
        X = r["kind"] + r["levels"][0]
        assert len(set(r["levels"])) == 1 and len(set(r["g"])) == 1
        held[(X, r["g"][0])] = yy(r)
    a = {}
    for X in ("PH", "PL", "NH", "NL"):
        a[X] = np.concatenate([held[(X, 1.0)][1:] / 1.0, held[(X, -1.0)][1:] / -1.0]).mean()
    F = frame_from(a)
    rot, s = F["rot"], F["s"]
    o = {"friction_ps": FR[fr], "clock": CLOCK[fr]}
    o.update(frame_json(F))
    # (a) mirror
    o["mirror"] = {L: float(np.abs(held[("N" + L, 1.0)][1:] + held[("P" + L, 1.0)][1:]).max() / s) for L in "HL"}
    o["mirror_g_minus"] = {L: float(np.abs(held[("N" + L, -1.0)][1:] + held[("P" + L, -1.0)][1:]).max() / s) for L in "HL"}
    o["sign_test_y_of_minus_g_plus_y"] = {X: float(np.abs(held[(X, 1.0)][1:] + held[(X, -1.0)][1:]).max() / s) for X in a}
    # (b) histories: third slot against the held value (third counted slot) of the same g, zero for g = 0
    H = {"on_off": [], "sign": []}
    hist = set()
    for r in by["b"]:
        X, g = r["kind"] + r["levels"][0], r["g"]
        fam = "on_off" if "on_off" in r["tag"] else "sign"
        ref = 0.0 if g[3] == 0 else held[(X, g[3])][3]
        z = (yy(r)[3] - ref) * rot
        H[fam].append((abs(z.real), abs(z.imag), abs(z), g[3], X))
        hist.add((fam, X, tuple(g[1:])))
    o["histories"] = {f: {"rows": len(H[f]), "largest_along": float(max(x[0] for x in H[f])), "largest_across": float(max(x[1] for x in H[f])),
                          "largest_size": float(max(x[2] for x in H[f])),
                          "largest_size_at_g_0": float(max([x[2] for x in H[f] if x[3] == 0], default=0.0))} for f in H}
    o["histories_different_rows"] = len(hist)
    # (c) weight changes: cells of all pairs of the four cell states
    ch = {}
    for r in by["c"]:
        assert r["levels"][0] == r["levels"][1] and len(set(r["g"])) == 1
        ch[(r["kind"], r["levels"][1] + r["levels"][2], r["g"][0])] = yy(r)[2]
    state = {"+1": "HL", "-1": "LH", "zero-high": "HH", "zero-low": "LL"}
    o["weight_change"] = {}
    for gs, gn in ((1.0, "g_plus"), (-1.0, "g_minus")):
        al, ac, worst = 0, 0, None
        for fn, f in state.items():
            for tn, t in state.items():
                z = ch[("P", f[0] + t[0], gs)] + ch[("N", f[1] + t[1], gs)]
                ref = held[("P" + t[0], gs)][3] + held[("N" + t[1], gs)][3]
                e = (z - ref) * rot
                if abs(e.real) > al:
                    al, worst = abs(e.real), fn + " to " + tn
                ac = max(ac, abs(e.imag))
        o["weight_change"][gn] = {"largest_along": float(al), "largest_across": float(ac), "worst_along": worst, "pairs_of_cell_states": 16}
    # (d) clock sizes
    size, chg = {}, {}
    for r in by["d"]:
        if r["tag"].startswith("size"):
            assert r["levels"][0] == {"P": "H", "N": "L"}[r["kind"]] and len(set(r["g"])) == 1
            size[(r["kind"], round(r["g"][0], 4))] = yy(r)[3]
        else:
            chg.setdefault(r["tag"].split()[-1], {})[r["kind"]] = (np.array(r["g"]), yy(r))
    gg = [round(0.05 * i, 2) for i in range(21)]
    zz = np.array([size[("P", g)] + size[("N", g)] for g in gg]) * rot
    u, w = zz.real, zz.imag
    dif, difw, per = [], [], []
    for k in sorted(chg):
        gP, yP = chg[k]["P"]
        gN, yN = chg[k]["N"]
        assert np.array_equal(gP, gN)
        z = (yP + yN) * rot
        ix = [gg.index(round(x, 4)) for x in gP]
        e = np.array([z[j] - (u[ix[j]] + 1j * w[ix[j]]) for j in range(1, 17)])
        dif.append(float(np.abs(e.real).max()))
        difw.append(float(np.abs(e.imag).max()))
        per.append(dict(row=k, largest_along=dif[-1], largest_across=difw[-1], largest_size=float(np.abs(e).max())))
    o["clock_sizes"] = {"g": gg, "u": [float(x) for x in u], "w": [float(x) for x in w], "changing_largest_difference": max(dif),
                        "changing_largest_difference_across": max(difw), "changing_largest_size": max(p["largest_size"] for p in per), "changing_rows": per}
    G = PchipInterpolator(u, gg)
    U = PchipInterpolator(gg, u)

    def solve(target):
        a_, b_ = 0.0, 1.0
        for _ in range(200):
            m = (a_ + b_) / 2
            a_, b_ = (m, b_) if U(m) < target else (a_, m)
        return (a_ + b_) / 2
    o["clock_sizes"]["g_1"], o["clock_sizes"]["g_2"] = float(G(1 / 3)), float(G(2 / 3))
    o["clock_sizes"]["g_1_by_solving_u_of_g"], o["clock_sizes"]["g_2_by_solving_u_of_g"] = solve(1 / 3), solve(2 / 3)
    o["clock_sizes"]["u_of_one_third"], o["clock_sizes"]["u_of_two_thirds"] = float(U(1 / 3)), float(U(2 / 3))
    # (e) weight on the inner S gate alone
    inn = {}
    for r in by["e"]:
        X = r["kind"] + r["levels"][0]
        gl = r["gate_levels"]
        assert gl["H"]["SoL"] == gl["H"]["SoR"] == gl["L"]["SoL"] == gl["L"]["SoR"] and gl["H"]["Si"] == 1.0 and gl["L"]["Si"] == -0.2
        inn.setdefault(gl["H"]["SoL"], {})[X] = yy(r)[3] / r["g"][3]
    o["inner_only"] = []
    for lev in sorted(inn):
        f = frame_from(inn[lev])
        o["inner_only"].append({"outer_level": lev, "step_fraction": f["s"] / s, "angle_deg": math.degrees(float(np.angle(np.exp(1j * (f["theta"] - F["theta"]))))),
                                "zeros_in_nominal_steps": {"H": c2((inn[lev]["PH"] + inn[lev]["NH"]) * rot), "L": c2((inn[lev]["PL"] + inn[lev]["NL"]) * rot)},
                                "zeros": {"H": c2(f["oH"]), "L": c2(f["oL"])},
                                "plus_cell_along_across_in_nominal_steps": c2((inn[lev]["PH"] + inn[lev]["NL"]) * rot)})
    o["speed_held"], o["density_min_held"] = float(max(r["umax"] for r in by["a"])), float(min(r["hmin"] for r in by["a"]))
    o["speed"], o["density_min"] = float(max(r["umax"] for r in rows)), float(min(r["hmin"] for r in rows))
    o["arm_rows"], o["rows_lost"] = len(rows), int(sum(bool(r["lost"]) for r in rows))
    return o, (u, w, gg, G), F, held


# ---------------------------------------------------------------------------------------------------------------- U (plan, 2.3)

EPS = (-0.02, -0.01, 0.0, 0.01, 0.02)
STATE = {"+1": ("H", "L"), "-1": ("L", "H"), "0 zero-high": ("H", "H"), "0 zero-low": ("L", "L")}


def u_set(fr, F):
    name = "U-" + fr
    rows = read_set(name)
    rot = F["rot"]
    tab, tj = {}, []
    for r in rows:
        if r["what"] != "table":
            continue
        assert len(set(r["levels"])) == 1 and len(set(r["g"])) == 1 and not r.get("gate_levels")
        k = (r["kind"], r["levels"][0], round(r["eps"], 4), int(r["g"][0]))
        assert k not in tab
        tab[k] = yy(r)[3]
        tj.append({"friction_ps": FR[fr], "kind": k[0], "level_set": k[1], "eps": k[2], "g": k[3], "y": c2(tab[k]), "speed": r["umax"],
                   "density_min": r["hmin"], "lost": bool(r["lost"])})
    assert len(tab) == 40
    cells = []
    for eP in EPS:
        for eN in EPS:
            for tr, (lP, lN) in STATE.items():
                for g in (1, -1):
                    z = (tab[("P", lP, eP, g)] + tab[("N", lN, eN, g)]) * rot
                    cells.append({"friction_ps": FR[fr], "eps_P": eP, "eps_N": eN, "trit": tr, "g": g, "v": float(z.real), "w": float(z.imag)})
    # trim: arm P with its inner gate shifted by d, arm N nominal
    T = {}
    for r in rows:
        if r["what"] != "trim":
            continue
        L = r["levels"][0]
        nom = {"H": 1.0, "L": -0.2}[L]
        gl = r.get("gate_levels")
        d = (gl[L]["Si"] - nom) if gl else 0.0
        if gl:
            assert gl["H"]["SoL"] == gl["H"]["SoR"] == 0.2 and gl["L"]["SoL"] == gl["L"]["SoR"] == 1.0
            assert abs((gl["H"]["Si"] - 1.0) - (gl["L"]["Si"] + 0.2)) < 1e-12
        T.setdefault((round(r["eps"], 4), L), {})[round(d, 10)] = (yy(r)[3], r["umax"], r["hmin"], bool(r["lost"]))
    trim = []
    for eP in (-0.02, -0.01, 0.01, 0.02):
        for zero, L in (("zero-high", "H"), ("zero-low", "L")):
            D = T[(eP, L)]
            ds = np.array(sorted(D))
            zN = tab[("N", L, 0.0, 1)]
            vv = np.array([((D[d][0] + zN) * rot) for d in ds])
            scan = [i for i, d in enumerate(ds) if abs(d / 0.025 - round(d / 0.025)) < 1e-6]
            sg = np.sign(vv.real[scan])
            nch = int((np.diff(sg) != 0).sum())
            e = {"friction_ps": FR[fr], "eps_P": eP, "zero": zero, "scan_points": len(scan), "sign_changes_in_the_scan": nch,
                 "v_untrimmed": float(vv.real[list(ds).index(0.0)]), "w_untrimmed": float(vv.imag[list(ds).index(0.0)])}
            if nch == 0:
                e.update({"d": None, "smallest_abs_v_in_range": float(np.abs(vv.real).min())})
                trim.append(e)
                continue
            # every root in the range: from a monotone curve through the scan alone, with the stored row nearest to it
            roots = []
            for q in np.nonzero(np.diff(sg) != 0)[0]:
                lo, hi = ds[scan[q]], ds[scan[q + 1]]
                coarse = [i for i in scan if lo - 0.0751 <= ds[i] <= hi + 0.0751]
                f = PchipInterpolator(ds[coarse], vv.real[coarse])
                a_, b_, fa = lo, hi, float(f(lo))
                for _ in range(100):
                    m = (a_ + b_) / 2
                    if (float(f(m)) > 0) == (fa > 0):
                        a_ = m
                    else:
                        b_ = m
                ins = [k for k in range(len(ds)) if lo <= ds[k] <= hi]
                j = min(ins, key=lambda k: abs(vv.real[k]))
                roots.append({"d_from_the_scan_alone": (a_ + b_) / 2, "bracket": [float(lo), float(hi)], "stored_points_in_the_bracket": len(ins),
                              "nearest_stored_d": float(ds[j]), "v_there": float(vv.real[j]), "w_there": float(vv.imag[j]),
                              "slope_v_per_unit_of_level": float(f.derivative()((a_ + b_) / 2)), "_j": j})
            best = min(roots, key=lambda r: abs(r["d_from_the_scan_alone"]))     # the smallest shift that does it
            j = best["_j"]
            for r in roots:
                del r["_j"]
            d = float(ds[j])
            yP = {}
            for M in "HL":
                Q = T[(eP, M)]
                near = min(Q, key=lambda q: abs(q - d))
                yP[M] = (Q[near][0], near)
            e.update({"d": d, "v_left": float(vv.real[j]), "w_left": float(vv.imag[j]), "speed": D[ds[j]][1], "density_min": D[ds[j]][2],
                      "roots_in_the_range": roots,
                      "v_plus_cell": float(((yP["H"][0] + tab[("N", "L", 0.0, 1)]) * rot).real), "w_plus_cell": float(((yP["H"][0] + tab[("N", "L", 0.0, 1)]) * rot).imag),
                      "v_minus_cell": float(((yP["L"][0] + tab[("N", "H", 0.0, 1)]) * rot).real), "w_minus_cell": float(((yP["L"][0] + tab[("N", "H", 0.0, 1)]) * rot).imag),
                      "d_of_the_rows_used_for_the_two_cells": [yP["H"][1], yP["L"][1]]})
            trim.append(e)
    # counted rows
    B = Block(rows, "test_n1")
    q = value(B, "sign")
    ztab = np.zeros((B.G, 16, 17), complex)
    for g in range(B.G):
        for c in range(16):
            for k, kn in enumerate("PN"):
                for s in range(17):
                    ztab[g, c, s] += tab[(kn, "LH"[B.H[g, c, k, s]], round(B.eps[g, c, k], 4), int(B.g[g, c, k, s]))]
    cnt = {"name": name, "friction_ps": FR[fr], "clock": CLOCK[fr], "weights": "resident", "input": "sign", "size": "full", "frame_from": "R-SG-" + fr,
           "groups": B.G, "arm_rows": B.n_rows, "rows_lost": int(B.lost.sum()), "per_K": []}
    ev, ec = np.unique(np.round(B.eps, 4), return_counts=True)
    cnt["eps_drawn"] = {("%+.2f" % a): int(b) for a, b in zip(ev, ec)}
    cnt["eps_mean"], cnt["eps_std"] = float(B.eps.mean()), float(B.eps.std())
    wrong = []
    for K in (1, 2, 4, 8, 16, 32):
        e = {"K": K, "tests": [], "tests_base": [], }
        for key, up in (("tests", B.G), ("tests_base", BASE["U"][1])):
            R, R0 = Reads(B, F, K, 1, q, upto=up), Reads(B, F, K, 1, q, z=ztab, upto=up)
            if K >= 32 and R.N < 64:
                continue
            o = {"noise_scale": 1, "groups": up}
            o.update(R.judge(True))
            o["speed_with_noise"], o["density_min_with_noise"] = float(B.um[:up].max()), float(B.hm[:up].min())
            o["rms_v_minus_v_of_the_table"] = float(np.sqrt(((R.v - R0.v) ** 2).mean()))
            e[key].append(o)
            n0 = R0.judge(True)
            if key == "tests":
                e["noise_free"] = n0
                for x in R.wrong(True):
                    wrong.append(dict(set=name, noise_scale=1, K=K, **x))
                for x in R0.wrong(True):
                    wrong.append(dict(set=name, noise_scale=0, K=K, **x))
            else:
                e["noise_free_base"] = n0
        if e["tests"]:
            e["works"] = bool(e["noise_free"]["wrong_parity"] == 0 and e["tests"][0]["wrong_parity"] == 0 and cnt["rows_lost"] == 0)
            e["works_plain"] = bool(e["noise_free"]["wrong_plain"] == 0 and e["tests"][0]["wrong_plain"] == 0 and cnt["rows_lost"] == 0)
        cnt["per_K"].append(e)
    return tj, cells, trim, cnt, wrong


# ---------------------------------------------------------------------------------------------------------------- B2 without the table, A8

def b2_without_table(name, tabl, Ks=(1, 2, 4, 8, 16)):
    """the noise-free read of the same rows if the factors were |d| / 3: +1 cell gives u + i w at |g|, -1 cell minus that, a zero cell nothing
    (the mirror N = -P); an odd function of g.  By arithmetic from the table of 2.1 (d)."""
    u, w, gg, _ = tabl
    U = PchipInterpolator(gg, u)
    rows = read_set(name)
    out = {}
    for what in ("tune_nf", "test_n1"):
        B = Block(rows, what)
        d = value(B, "digit")
        t = B.t[:, :, 0]
        v = t * np.sign(d) * U(np.abs(d) / 3) * 3
        L = []
        for K in Ks:
            V, C, n = joined(v, K)[:, 1:], joined(t * d, K)[:, 1:], joined((t != 0).astype(int), K)[:, 1:]
            o = {"K": K, "reads": int(V.size), "largest_error_thirds": float(np.abs(V - C).max()), "rms_error_thirds": float(np.sqrt(((V - C) ** 2).mean())),
                 "wrong_plain_noise_free": int((dec_plain(V) != C).sum())}
            if name.startswith("B2-SG"):
                o["wrong_parity_noise_free"] = int((dec_parity(V, n) != C).sum())
            L.append(o)
        out[what] = L
    return out


def a8(fr, F):
    name = "A8-" + fr
    rows = read_set(name)
    N, T = Block(rows, "test_n1"), Block(rows, "twin_nf")
    assert np.array_equal(N.t, T.t) and np.array_equal(N.g, T.g) and np.array_equal(N.H, T.H)
    q = value(N, "number")
    out = {"name": name, "friction_ps": FR[fr], "clock": CLOCK[fr], "weights": "resident", "input": "number", "size": "full", "frame_from": "R-SG-" + fr,
           "arm_rows": len(rows), "rows_lost": int(sum(bool(r["lost"]) for r in rows)), "per_K": [], "per_K_base": []}
    for key, up in (("per_K", N.G), ("per_K_base", BASE["A8"][1])):
        for K in ([1, 2, 4, 8, 16, 32, 64] if key == "per_K" else [16, 64]):
            if up * 16 < K:
                continue
            Rn, R0 = Reads(N, F, K, 1, q, upto=up), Reads(T, F, K, 1, q, upto=up)
            sig = float((Rn.c ** 2).mean())
            o = {"K": K, "groups": up, "reads": int(Rn.N), "rms_sum": math.sqrt(sig)}
            for nm, R in (("noise_free", R0), ("with_noise", Rn)):
                ms = float((R.d ** 2).mean())
                o["rms_e_" + nm], o["mean_e_" + nm], o["largest_abs_e_" + nm] = math.sqrt(ms), float(R.d.mean()), float(np.abs(R.d).max())
                o["ratio_dB_" + nm] = 10 * math.log10(sig / ms)
            o["rms_noise_part"] = float(np.sqrt(((Rn.v - R0.v) ** 2).mean()))
            out[key].append(o)
    out["speed_with_noise"], out["density_min_with_noise"] = float(N.um.max()), float(N.hm.min())
    return out


# ---------------------------------------------------------------------------------------------------------------- all

def main():
    t_start = time.time()
    res = {"code": "first", "made_by": "recount", "time": time.strftime("%Y-%m-%d %H:%M:%S"), "python": platform.python_version(),
           "libraries": {"numpy": np.__version__, "scipy": scipy.__version__}, "device": "processor", "program": "recount8.py, rows_in.py",
           "rows_manifest": json.load(open(os.path.join(HERE, "manifest_rows.json"), encoding="utf-8"))["sha256_of_the_sorted_list"],
           "blind": "written and stored before any reader, table or result of the driver was opened", "T0": [], "sets": [], "U": {"table": [], "cells": [], "trim": [], "counted": []},
           "tables": {}}
    wrong, frames, tabs = [], {}, {}
    for fr in ("85", "40"):
        o, tabl, F0, held = t0(fr)
        res["T0"].append(o)
        tabs[fr] = tabl
    for fam, inp, par in (("R-SG", "sign", True), ("R-OO", "on_off", False), ("S-SG", "sign", True)):
        for fr in ("85", "40"):
            o, w, F, _ = count_set("%s-%s" % (fam, fr), None, inp, 1, par)
            o["weights"] = "swapped" if fam == "S-SG" else "resident"
            res["sets"].append(o)
            wrong += w
            frames["%s-%s" % (fam, fr)] = F
    for fam, ref, par in (("B2-SG", "R-SG", True), ("B2-OO", "R-OO", False)):
        for fr in ("85", "40"):
            nm, rf = "%s-%s" % (fam, fr), "%s-%s" % (ref, fr)
            o, w, F, _ = count_set(nm, frames[rf], "digit", 3, par, frame_name=rf, Ks=[1, 2, 4, 8, 16])
            o["weights"] = "resident"
            cs = [x for x in res["T0"] if x["friction_ps"] == FR[fr]][0]["clock_sizes"]
            o["g_1"], o["g_2"] = cs["g_1"], cs["g_2"]
            o["without_table"] = b2_without_table(nm, tabs[fr])
            res["sets"].append(o)
            wrong += w
    for fr in ("85", "40"):
        res["sets"].append(a8(fr, frames["R-SG-" + fr]))
        tj, cells, trim, cnt, w = u_set(fr, frames["R-SG-" + fr])
        res["U"]["table"] += tj
        res["U"]["cells"] += cells
        res["U"]["trim"] += trim
        res["U"]["counted"].append(cnt)
        wrong += w
    res["seconds"] = round(time.time() - t_start, 1)
    p = os.path.join(OUT, "recount8_first.json")
    json.dump(res, open(p, "w", encoding="utf-8"), indent=1, allow_nan=False)
    json.dump({"what": "every read that a decoding of the plan gets wrong (places counted from 1)", "made_by": "recount", "code": "first", "wrong": wrong},
              open(os.path.join(OUT, "recount8_wrong_reads.json"), "w", encoding="utf-8"), indent=0, allow_nan=False)
    print("stored", p, "in", res["seconds"], "s;", len(wrong), "wrong reads listed")


if __name__ == "__main__":
    main()
