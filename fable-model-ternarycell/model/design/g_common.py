# -*- coding: utf-8 -*-
"""g_common.py (lane design, second sitting, 27 December 2026): what the counted parts G1 to G7 share: frames (axis and step), errors, trims, making and storing arm rows on the card, reading and counting.
Arm rows: g_leap8.run (the first sitting's leap8.py on the card).  Sets: sets8.draw with new kind numbers (the first sitting used 0 and 1), so trits and inputs are new; noise keys: k0 = number of the run (below), k1 = 32 group + 2 cell + arm.
Kind numbers of sets8.draw used here: 2 (G2), 3 (G3), 4 (G4), 5 (G5), 6 (G6), 7 (G7)."""
import json
import math
import os
import sys
import time

import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.special import ndtr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CARD, ROWS = os.path.join(HERE, "card"), os.path.join(HERE, "card", "rows")
from leap8 import CLK, H, L, SLOT, T0, row                                          # noqa
from sets8 import SETS, draw, fr                                                    # noqa

HU, LU_ = (1.00, 0.20, 0.20), (-0.20, 0.20, 0.20)                                    # the chosen unit: weight on the inner gate alone, outer gates at +0.20
SL = lambda lev: 256.7 + 145.0 / math.sqrt(1 + lev)                                  # mV per unit of level (q_d_read.py: through the four gate voltages of Part VII, Table 4; arithmetic)
READ1 = ((42.864, 1),)
# the three classes of q_d_budget.py (its CASES), standard deviations
CLASSES = {"tight": dict(level_mV=2, line=0.01, width=0.005, length=0.005, phase=2, scale=0.005), "middle": dict(level_mV=5, line=0.02, width=0.01, length=0.01, phase=3, scale=0.01), "loose": dict(level_mV=10, line=0.03, width=0.02, length=0.02, phase=5, scale=0.02)}


def now():
    return time.strftime("%Y-%m-%d %H:%M:%S")


def save_json(name, o):
    f = os.path.join(CARD, name)
    json.dump(o, open(f + ".tmp", "w", encoding="utf-8"), indent=1, allow_nan=False)
    os.replace(f + ".tmp", f)


def table(ps):
    return json.load(open(os.path.join(HERE, "tables8.json")))["%.2f_100" % ps]


def clock_table(ps):
    d = json.load(open(os.path.join(HERE, "clock_table8.json")))[str(ps)]
    return dict(g1=d["g_1"], g2=d["g_2"], G=PchipInterpolator(d["u"], d["g"]))


def levels(hi, high=H, low=L):
    """hi [slot] of 0 and 1 -> levels [slot, 3]"""
    return np.where(np.asarray(hi)[:, None] == 1, np.array(high)[None], np.array(low)[None])


def frame(ps, high=H, low=L, reads=READ1, nslot=3, N=100, **kw):
    """axis and step for every read from two held arms without noise (64 bit): (theta, s) arrays, y [H or L, read]"""
    import g_leap8 as gl
    r = gl.run([row(ps, high, [1.0] * nslot), row(ps, low, [1.0] * nslot)], N=N, reads=reads, **kw)
    y = r["y"][:, -1]
    S = y[0] - y[1]
    return np.angle(S), np.abs(S), y, r


# ------------------------------------------------------------------ errors and trims (G3, G4, G6)
def errors(cls, ps, part, groups):
    """standard normal numbers times the class's standard deviations; one generator per group: PCG64([20261227, part, friction (85, 40), class number, group]).  Lengths are cut at +-6 % as in q_d_read.py."""
    c = CLASSES[cls]
    o = {k: [] for k in ("inner_mV", "outer_mV", "line", "width", "eps", "phase_deg", "scale")}
    for g in groups:
        r = np.random.Generator(np.random.PCG64([20261227, 7000 + part, int(round(100 * ps)), list(CLASSES).index(cls), g]))
        o["inner_mV"].append(c["level_mV"] * r.standard_normal((16, 2)))
        o["outer_mV"].append(c["level_mV"] * r.standard_normal((16, 2)))
        o["line"].append(c["line"] * r.standard_normal(16))
        o["width"].append(c["width"] * r.standard_normal((16, 2)))
        o["eps"].append(np.clip(c["length"] * r.standard_normal((16, 2)), -0.06, 0.06))
        o["phase_deg"].append(c["phase"] * r.standard_normal())
        o["scale"].append(c["scale"] * r.standard_normal())
    return {k: np.array(v) for k, v in o.items()}


class Trim:
    """shift of the inner gate of the longer arm of a cell, so that it reads along the axis as the shorter arm does (method of q_d_read.py: read of an arm against its length and the shift, by interpolation); a shift for each level set; the largest shift is 0.4.
    The table is made on the card: lengths -6 % to +6 % in steps of 0.5 %, shifts 0 to 0.4 in steps of 0.025, without noise, 64 bit."""

    def __init__(s, ps, high=H, low=L, reads=READ1, j=0, **kw):
        import g_leap8 as gl
        th, st, y0, _ = frame(ps, high, low, reads, **kw)
        s.E, s.D = np.round(np.arange(-0.06, 0.0601, 0.005), 10), np.round(np.arange(0, 0.4001, 0.025), 10)
        rows = [row(ps, (lv[0] + d, lv[1], lv[2]), [1.0, 1.0], eps=e) for lv in (high, low) for e in s.E for d in s.D]
        r = gl.run(rows, reads=reads, **kw)
        s.umax, s.hmin, s.lost = float(r["umax"].max()), float(r["hmin"].min()), int(np.isfinite(r["dead"]).sum())
        v = (r["y"][:, -1, j] * np.exp(-1j * th[j]) / st[j]).reshape(2, len(s.E), len(s.D))
        s.v = dict(H=v[0], L=v[1])
        s.Df = np.round(np.arange(0, 0.40001, 0.0025), 10)
        s.f0 = {k: PchipInterpolator(s.E, s.v[k][:, 0].real) for k in "HL"}
        s.R = {k: RegularGridInterpolator((s.E, s.Df), PchipInterpolator(s.D, s.v[k].real, axis=1)(s.Df)) for k in "HL"}

    def shift(s, k, el, es):
        """arrays of lengths el >= es -> (shift, found)"""
        el, es = np.ravel(el), np.ravel(es)
        t = s.R[k](np.stack([np.repeat(el[:, None], len(s.Df), 1), np.repeat(s.Df[None], len(el), 0)], -1)) - s.f0[k](es)[:, None]
        up = t >= 0
        i = np.argmax(up, 1)
        i1 = np.maximum(i, 1)
        n = np.arange(len(el))
        a, b = t[n, i1 - 1], t[n, i1]
        d = np.where(i == 0, 0.0, s.Df[i1 - 1] + (s.Df[i1] - s.Df[i1 - 1]) * np.clip(-a / np.where(b == a, 1, b - a), 0, 1))
        ok = up.any(1)
        return np.where(ok, d, 0.4), ok

    def cells(s, eps, hi):
        """eps [.., cell, 2], hi [.., cell, 2] (level set of each arm) -> shift of the inner gate of each arm [.., cell, 2] and how many cells had no shift within 0.4"""
        e, h = eps.reshape(-1, 2), hi.reshape(-1, 2)
        lo = np.argmax(e, 1)                                                          # the longer arm
        n = np.arange(len(e))
        el, es, k = e[n, lo], e[n, 1 - lo], h[n, lo]
        dH, okH = s.shift("H", el, es)
        dL, okL = s.shift("L", el, es)
        d = np.zeros_like(e)
        d[n, lo] = np.where(k == 1, dH, dL)
        ok = np.where(k == 1, okH, okL)
        return d.reshape(eps.shape), int((~ok).sum())


# ------------------------------------------------------------------ arm rows of groups
def group_rows(ps, D, scale, k0, groups, high=H, low=L, eps=None, width=None, dinner=None, douter=None, line=None, held=0):
    """rows of leap8 for the groups D (list of sets8.draw): order group, cell, arm (P, N).  dinner, douter: level errors [group, cell, arm]; line: clock size errors [group, cell].  held = n: n slots with the clock factor + (1 + line) in place of the inputs (levels of slot 1)"""
    rows = []
    for i, (g, d) in enumerate(zip(groups, D)):
        for c in range(16):
            q = 1.0 if line is None else 1.0 + line[i, c]
            gg = q * np.ones(held) if held else q * d["g"][c]
            for a in (0, 1):
                lv = levels(d["hi"][c, a][:1].repeat(held) if held else d["hi"][c, a], high, low)
                if dinner is not None:
                    lv = lv + np.array([dinner[i, c, a], douter[i, c, a], douter[i, c, a]])[None]
                e = d["eps"][c, a] if eps is None else eps[i, c, a]
                rows.append(dict(row(ps, lv, gg, "PN"[a], e, scale=scale, width=0.0 if width is None else width[i, c, a]), key=(k0, 32 * g + 2 * c + a)))
    return rows


def make(name, rows, groups, nread, meta, say=True, **kw):
    """runs the rows (order group, cell, arm) and stores card\\rows\\<name>.npz; nothing is run if the file exists"""
    f = os.path.join(ROWS, name + ".npz")
    if os.path.exists(f):
        return False
    import g_leap8 as gl
    r = gl.run(rows, **kw)
    G, S = len(groups), r["y"].shape[1]
    sh = lambda a: a.reshape((G, 16, 2) + a.shape[1:])
    y = sh(r["y"])
    if kw.get("real") == "float":
        y = y.astype(np.complex64)
    info = dict(program="g_leap8.py", engine="card (NVIDIA graphics processor)", number_format="32 bit" if kw.get("real") == "float" else "64 bit", generator="Philox 4x32-10, Box-Muller, 32 bit", key="k0 = %d, k1 = 32 group + 2 cell + arm" % rows[0]["key"][0], made=now(), seconds=r["seconds"], seconds_card=r["seconds_card"], steps=r["steps"], steps_per_period=r["npp"], **meta)
    np.savez(f + ".tmp.npz", y=y, umax=sh(r["umax"]).astype(np.float32), hmin=sh(r["hmin"]).astype(np.float32), dead=sh(r["dead"]), groups=np.array(groups), info=json.dumps(info))
    os.replace(f + ".tmp.npz", f)
    if say:
        print("%s %s: %d rows of %d slots, %s, %.1f s (card %.1f s), lost %d, speed %.3f, density %.3f" % (time.strftime("%H:%M:%S"), name, len(rows), S, info["number_format"], r["seconds"], r["seconds_card"], int(np.isfinite(r["dead"]).sum()), r["umax"].max(), r["hmin"].min()), flush=True)
    return True


def load(prefix):
    """all files card\\rows\\<prefix>*.npz in order of their first group: y [group, cell, arm, slot, read], groups, lost, umax, hmin, infos"""
    import glob
    fs = sorted(glob.glob(os.path.join(ROWS, prefix + "*.npz")), key=lambda f: int(np.load(f)["groups"][0]))
    z = [np.load(f) for f in fs]
    if not z:
        raise FileNotFoundError(prefix)
    return dict(y=np.concatenate([q["y"] for q in z]), groups=np.concatenate([q["groups"] for q in z]), umax=max(float(q["umax"].max()) for q in z), hmin=min(float(q["hmin"].min()) for q in z), lost=sum(int(np.isfinite(q["dead"]).sum()) for q in z),
                info=[json.loads(str(q["info"])) for q in z], files=[os.path.basename(f) for f in fs])


# ------------------------------------------------------------------ reads and counts
def join(a, K):
    """a [group, cell, slot] -> sums over K cells [read rows, slot]; no arm row twice"""
    G, _, S = a.shape
    if K <= 16:
        return a.reshape(G * (16 // K), K, S).sum(1)
    m = K // 16
    return a[:G // m * m].reshape(G // m, m * 16, S).sum(1)


def rel(ms):
    """relative chance error of a root mean square from independent rows: ms [row] mean squares"""
    return float(0.5 * ms.std(ddof=1) / ms.mean() / math.sqrt(len(ms))) if len(ms) > 1 else float("nan")


def counts(z, z0, C, N, Ks, f=1.0, parity=True):
    """z, z0 [group, cell, slot]: read of every cell in steps with noise and without (complex); C [group, cell, slot] the count it stands for, N [..] 1 where the trit is not zero.  f: 3 for counts in thirds of a step.
    Chance errors come from the scatter between independent read rows (a read row = K cells over all its slots); chance_independent = 1 / sqrt(2 reads)."""
    out = []
    for K in Ks:
        Z, Z0, c, n = (join(x, K) for x in (z, z0, C, N))
        if Z.shape[0] == 0:
            continue
        v, v0, c = Z.real * f, Z0.real * f, np.round(c * f, 9)
        d, e0, e = v - v0, v0 - c, v - c
        sp, fx, tot = math.sqrt((d ** 2).mean()), math.sqrt((e0 ** 2).mean()), math.sqrt((e ** 2).mean())
        r = dict(K=K, read_rows=int(Z.shape[0]), reads=int(v.size), spread=sp, spread_chance=rel((d ** 2).mean(1)) if Z.shape[0] > 1 else None, chance_independent=1 / math.sqrt(2 * v.size), F_plain=0.5 / sp, F_parity=1 / sp, spread_across=math.sqrt(((Z.imag - Z0.imag) ** 2).mean()) * f,
                 fixed_error=fx, fixed_error_chance=rel((e0 ** 2).mean(1)) if fx > 0 and Z.shape[0] > 1 else None, rms_v_minus_c=tot, rms_v_minus_c_chance=rel((e ** 2).mean(1)) if Z.shape[0] > 1 else None, mean_v_minus_c=float(e.mean()), largest=float(np.abs(e).max()), F_plain_total=0.5 / tot, F_parity_total=1 / tot)
        for nm, lim in (("plain", 0.5), ("parity", 1.0)):
            if nm == "parity" and not parity:
                continue
            dec = (lambda x: np.floor(x + 0.5)) if nm == "plain" else (lambda x: n - 2 * np.floor((n - x) / 2 + 0.5))
            w, w0 = np.round(dec(v)) != np.round(c), np.round(dec(v0)) != np.round(c)
            r["wrong_" + nm], r["wrong_%s_noise_free" % nm] = int(w.sum()), int(w0.sum())
            r["rows_with_a_wrong_%s_read" % nm] = int(w.any(1).sum())
            r["normal_estimate_" + nm] = float((ndtr(-(lim - e0) / sp) + ndtr(-(lim + e0) / sp)).sum())        # expected number of wrong reads if the noise is normal with this spread, given the fixed errors of these very rows
            r["lowest_right_" + nm] = float(((lim - np.abs(e))[~w]).min() / lim)
        out.append(r)
    return out


def poisson_range(m):
    """95 % range of a count with mean m"""
    from scipy.stats import poisson
    return [int(poisson.ppf(0.025, m)), int(poisson.ppf(0.975, m))]
