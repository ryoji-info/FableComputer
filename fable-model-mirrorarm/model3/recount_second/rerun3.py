# -*- coding: utf-8 -*-
"""Step 4, proof of the labels by own runs: sample rows are run again on the processor for their first three slots.
  Built from the plan: every number of a row (lengths, contact, g_c = 0.5279 W0/W, levels, clock, friction time, noise width 0.686 W/W0/scale^2 um, seed, strip) is put in here from PLAN3.md / plan3_values.json,
  the levels lambda from the bits' generator or from my own tables; nothing is taken from the row files but the outputs to compare with (loop rows: the levels that the stage wrote).
  Time steps: the driver's array version of the scheme (second\\cell4.py: mirror, row, Cell3.run).  The rows themselves were run with its kernel on the card.
  Read: my own, from the records at the ends (means after 8, 16, 24, 32 steps of h - h_ref and P at the walls, and of h - h_s over the strip): own fit over the carrier period that ends at the read end, formula of plan 2, 1.5.
  No reading function of that module is used.
usage: rerun3.py <A85 | A85S | test> -> rerun3_<job>.json, rerun3_<job>_record.npz, printed log.   A line with a star is a control: one number is changed on purpose, and the stored outputs must NOT come out."""
import json, math, os, sys, time

import numpy as np
import torch

import reader3 as R

sys.path.insert(0, R.SECOND)
import cell4 as C                                                             # model and time step only

torch.set_num_threads(2); torch.set_grad_enabled(False)
JOB = sys.argv[1]; NS = 3
LENGTHS, LC, GC0, W0UM = (240.0, 60.0, 85.0), 160.0, 0.5279, 0.686
LEV = dict(Si=(-0.20, 1.00), SoL=(1.00, 0.20), SoR=(1.00, 0.20)); TAU = {0.85: 3.4359, 0.40: 1.6169}
CLK = {("A85", 0.85): 0.185, ("A85", 0.40): 0.255, ("A85S", 0.85): 0.260, ("A85S", 0.40): 0.375}
F0, NU0, TEE, SLOT = C.F0, C.NU0, C.TEE, C.SLOT; W0, T0 = 2 * math.pi * F0, 1 / F0
rows, _ = R.load("*_[0-9][0-9].json")
IX = {}
for r in rows:
    if r["file"].startswith(("c2_plain", "c2_replay")):
        continue
    if r["set"] == "table":
        k = ("table", r["arm_type"], r["W_over_W0"], r["friction_ps"], r["level_index"])
    elif r["set"] == "zero":
        k = ("zero", r["arm_type"], r["W_over_W0"], r["friction_ps"], r["variant"])
    elif r["kind"] == "analogue":
        k = (r["set"], r["case_index"], r["variant"], r["noise_scale"], r["group"], r["arm"])
    else:
        k = (r["set"], r["kind"], r["noise_scale"], r.get("s_stage"), r["clock"], r["group"], r["arm"], "loop file" if r["file"].startswith("c2_loop") else "")
    assert k not in IX, k
    IX[k] = r

L = []


def add(key, **change):
    """one stored row again.  The numbers come from the plan by the name of the set; `change`: a control"""
    r = IX[key]; s = key[0]; arm = r["arm_type"]
    if s in ("table", "zero"):
        assert arm == key[1]; W, f = key[2], key[3]; sc, seed, clock = 0, None, CLK[arm, f]
    else:
        f = {"85": 0.85, "40": 0.40}[s.split("-")[1]]; assert arm == ("A85S" if s.split("-")[0] in ("HS", "Q3S") else "A85")
        ana = r["kind"] == "analogue"; clock = CLK[arm, f] if ana else key[4]; sc = r["noise_scale"]; seed = r["seed"]
        W = 1.0 if not ana or s.startswith("Q1") or key[1] == {"Q2": 2, "Q3": 1}.get(s.split("-")[0], 9) else (1.2088, 0.7912)["AB".index(r["arm"])]
    v = dict(W=W, tau=TAU[f], clock=clock, gc=GC0 / W, kappa=0.45, noise_W=W, scale=sc, seed=seed, sigma=15.0, lam=None); v.update(change)
    lam = (r["lam"] + [r["lam"][-1]] * 4)[:4] if v["lam"] is None else v["lam"]
    lev = {g: [(1 - x) * a + x * b for x in lam] for g, (a, b) in LEV.items()}
    m = C.row(lev, [("TL", 1, -v["clock"]), ("TR", 1, v["clock"])], "V", law="G", tau=v["tau"], gc=v["gc"], lc=LC, kappa=v["kappa"], carry=True, W=None if not v["scale"] else W0UM * v["noise_W"] / v["scale"] ** 2, seed=v["seed"], sigma=v["sigma"])
    L.append((key, r, m, change, lam))


if JOB in ("A85", "test"):
    n = 0
    for f, q in ((0.85, "85"), (0.40, "40")):
        ck = CLK["A85", f]
        for W, i in ((1.0, 13), (1.2088, 0), (1.2088, 27), (0.7912, 40), (0.7912, 8)):
            add(("table", "A85", W, f, i))
        if JOB == "test":
            add(("G3-" + q, "random", 1, None, ck, 0, "a", "")); add(("table", "A85", 1.2088, f, 27), gc=GC0); continue
        add(("zero", "A85", 1.0, f, "corrected"))
        add(("G3-" + q, "tune", 0, None, ck, 3, "b", "")); add(("G3-" + q, "tune", 1, None, ck, 3, "b", ""))
        add(("G3-" + q, "random", 1, None, ck, 0, "a", "")); add(("G3-" + q, "random", 2, None, ck, 63, "p", ""))
        add(("G3-" + q, "program_mode_1", 1, None, ck, 5, "p", "")); add(("G3-" + q, "program_mode_2", 2, None, ck, 16, "a", ""))
        add(("G7-" + q, "random", 1, None, ck, 63, "g", "")); add(("G7-" + q, "random", 2, None, ck, 1, "d", ""))
        add(("ACC-" + q, "toggle", 1, 1, ck, 0, "a", "")); add(("ACC-" + q, "toggle", 2, 1, ck, 6, "b", "")); add(("ACC-" + q, "hold", 2, 0, ck, 15, "a", "")); add(("ACC-" + q, "hold_96", 2, 1, ck, 3, "a", ""))
        add(("SER-" + q, "words", 1, 0, ck, 7, "c", "")); add(("SER-" + q, "words", 2, 1, ck, 63, "b", ""))
        add(("Q1-" + q, 0, "corrected", 1, 127, "A")); add(("Q1-" + q, 0, "corrected", 2, 63, "A"))
        add(("Q2-" + q, 0, "corrected", 1, 60, "A")); add(("Q2-" + q, 0, "corrected", 1, 60, "B")); add(("Q2-" + q, 1, "corrected", 2, 0, "B")); add(("Q2-" + q, 1, "uncorrected", 1, 30, "B")); add(("Q2-" + q, 2, "corrected", 2, 9, "A"))
        add(("Q3-" + q, 0, "corrected", 1, 0, "A")); add(("Q3-" + q, 0, "corrected", 1, 0, "B")); add(("Q3-" + q, 0, "corrected", 2, 12, "A")); add(("Q3-" + q, 1, "uncorrected", 1, 62, "B")); add(("Q3G-" + q, 0, "corrected", 1, 20, "B"))
        # controls
        k = ("Q3-" + q, 0, "corrected", 1, 0, "A")
        add(("table", "A85", 1.2088, f, 27), gc=GC0); add(("table", "A85", 0.7912, f, 8), tau=TAU[0.40 if f == 0.85 else 0.85]); add(("table", "A85", 1.0, f, 13), clock=ck + 0.005); add(("table", "A85", 1.0, f, 13), kappa=0.0); add(k, noise_W=1.0); add(k, noise_W=0.7912); add(k, scale=2); add(k, seed=1)
else:
    for f, q in ((0.85, "85"), (0.40, "40")):
        ck = CLK["A85S", f]; T3 = {"85": (0.236, 0.26, 0.267), "40": (0.338, 0.375, 0.38)}[q]
        for W, i in ((1.2088, 0), (1.2088, 27), (0.7912, 40), (0.7912, 8)):
            add(("table", "A85S", W, f, i))
        add(("zero", "A85S", 0.7912, f, "corrected"))
        for c in T3:
            add(("HS-" + q, "tune", 0, None, c, 2, "a", "")); add(("HS-" + q, "tune", 1, None, c, 5, "b", ""))
        add(("HS-" + q, "random", 1, None, ck, 0, "a", "")); add(("HS-" + q, "random", 1, None, ck, 63, "b", "")); add(("HS-" + q, "random", 2, None, ck, 31, "a", ""))
        add(("Q3S-" + q, 0, "corrected", 0, 1, "A")); add(("Q3S-" + q, 0, "corrected", 1, 62, "A")); add(("Q3S-" + q, 0, "corrected", 1, 62, "B")); add(("Q3S-" + q, 0, "corrected", 2, 12, "B"))
        k = ("Q3S-" + q, 0, "corrected", 1, 62, "A")
        add(("table", "A85S", 1.2088, f, 27), gc=GC0); add(("table", "A85S", 0.7912, f, 8), clock=ck + 0.005); add(k, noise_W=1.0); add(k, scale=2)
strip = dict(strip=60.0, slit=10.0) if JOB == "A85S" else {}
g = C.mirror(518, LENGTHS, **strip)
t0 = time.time(); k = C.Cell3(g, [m for _, _, m, _, _ in L]); print("%s  %s: %d rows (%d of them controls), %d cells of %.4f nm, steps per half carrier period %d (needed %d)" % (time.strftime("%H:%M:%S"), JOB, len(L), sum(bool(c) for *_, c, _ in L), g.n, g.dx * C.LU, k.T.m, k.T.m_need), flush=True)
o = k.run(NS * SLOT - 0.5, lambda *a: print(*a, flush=True))
np.savez_compressed(os.path.join(R.HERE, "rerun3_%s_record.npz" % JOB), t=o["t"], dt=o["dt"], **{n: o[n] for n in ("ar", "br", "al", "bl", "umax", "low") + (("sr", "sl") if strip else ())}, labels=[str(x[0]) + " | " + str(x[3]) for x in L])
print("run done %s, %.0f s" % (time.strftime("%H:%M:%S"), time.time() - t0), flush=True)

# ------------------------------------------------------------------------------------------------ my own read
KS = lambda h, d: ((1 + C.G10 * d / 10 * math.sqrt(h)) / math.sqrt(1 + 2 * C.G10 * d / 10 * math.sqrt(h)) / ((1 + C.G10) / math.sqrt(1 + 2 * C.G10))) ** 2 / h       # plan 2, 1.3; under an S gate of the stack 5/5/5 d_eff = 2.5 nm
KS1 = KS(1.0, 2.5)


def window(t):
    e = 0.8 * SLOT; return np.where((t <= 0) | (t >= e), 0.0, 0.5 * (1 - np.cos(math.pi * np.minimum(np.minimum(t, e - t), 4.0) / 4.0)))


def phasor(te, dt, x, end, late):
    """x: means over the samples after 8, 16, 24, 32 steps of the block that ends at te (late: half a step later).  Constant, 1 THz, 2 THz; the basis functions are averaged over the same four samples"""
    s = te[:, None] - 8 * dt * np.array([3, 2, 1, 0])[None] + (0.5 * dt if late else 0.0); mid = s.mean(1); u = (mid >= end - T0) & (mid < end)
    A = np.stack([np.ones(u.sum())] + [f(j * W0 * s[u]).mean(1) for j in (1, 2) for f in (np.sin, np.cos)], 1); c = np.linalg.lstsq(A, x[u], rcond=None)[0]; return c[1] + 1j * c[2]


te, dt = o["t"], float(o["dt"]); q = 1j * W0; nus = NU0 * q / (1 + q * TEE); rep = []
for i, (key, r, m, ch, lam) in enumerate(L):
    dr, dw = [], []
    ck = [a for e, _, a, *_ in m["fast"] if e == "TR"][0]
    for s in range(NS):
        for e, re_ in enumerate(R.ENDS):
            end = s * SLOT + re_; z = []
            for side, sgn in ((("ar", "br", "sr"), 1.0), (("al", "bl", "sl"), -1.0)):
                hs = 1 + (1 - lam[s]) * 1.00 + lam[s] * 0.20; mm = math.sqrt(hs); K = KS(hs, 2.5)
                aw = 0.0 if strip else sgn * ck * KS1 / (mm * K)                                       # swing of h_ref at the wall (form V); none where the clock's profile has ended
                tt = np.linspace(end - T0, end, 2001)[:-1]; a_ = 2j * np.mean(aw * window(tt - s * SLOT) * np.sin(W0 * tt) * np.exp(-1j * W0 * tt))
                wall = (mm * K * phasor(te, dt, o[side[0]][:, i], end, True) - mm / hs * phasor(te, dt, o[side[1]][:, i], end, True) - mm / hs * nus * a_) / (mm * K + mm / hs * nus)
                z.append((phasor(te, dt, o[side[2]][:, i], end, False), wall) if strip else (wall, wall))
            dr += [abs(z[0][0] - r["y_right"][s, e]), abs(z[1][0] - r["y_left"][s, e])]
            if strip and "y_wall" in r:
                dw.append(abs((z[0][1] - z[1][1]) / 2 - r["y_wall"][s, e]))
    x = dict(row=" ".join(str(v) for v in key), control={a: b for a, b in ch.items()}, outputs=len(dr), largest=float(max(dr)), rms=float(np.sqrt(np.mean(np.square(dr)))), wall=float(max(dw)) if dw else None)
    if len(r["lam"]) == 3:                                                     # whole rows: largest speed and lowest density to the last digit
        u = te < 3 * SLOT - 0.5; x["speed"] = abs(float(o["umax"][:, i].max()) - r["umax"]); x["density"] = abs(float(o["low"][:, i].min()) - r["density_min"])
    else:
        sl = np.minimum(((te - 16 * dt) // SLOT).astype(int), NS); us, ls = r.get("umax_slots"), r.get("density_min_slots")
        if us:
            x["speed"] = max(abs(float(o["umax"][sl == s, i].max()) - us[s]) for s in range(NS - 1)); x["density"] = max(abs(float(o["low"][sl == s, i].min()) - ls[s]) for s in range(NS - 1))
    rep.append(x)
    print("%s %-62s %-24s %d outputs, largest difference %.1e, rms %.1e%s%s" % ("*" if ch else " ", x["row"], ch if ch else "", x["outputs"], x["largest"], x["rms"], "" if x["wall"] is None else ", wall read %.1e" % x["wall"], "" if "speed" not in x else "; speed %.1e density %.1e" % (x["speed"], x["density"])))
a, b = [x["largest"] for x in rep if not x["control"]], [x["largest"] for x in rep if x["control"]]
print("\n%s  %s: %d rows as the plan has them, %d outputs: largest difference %.2e; %d controls: smallest of their largest differences %.2e; %.0f s" % (time.strftime("%Y-%m-%d %H:%M:%S"), JOB, len(a), sum(x["outputs"] for x in rep if not x["control"]), max(a), len(b), min(b), time.time() - t0))
json.dump(dict(job=JOB, finished=time.strftime("%Y-%m-%d %H:%M:%S"), rows=rep), open(os.path.join(R.HERE, "rerun3_%s.json" % JOB), "w", encoding="utf-8"), indent=1)
