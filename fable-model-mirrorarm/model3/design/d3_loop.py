# -*- coding: utf-8 -*-
"""d3_loop.py (lane C, round 3): the loops of PLAN3 2.3 in this program (leap.py): the ideal stage reads the set at its read end, adds s_stage times the set's spread (scale 1), decodes with the frozen thresholds and sets the register arm for the next slot.
usage: d3_loop.py <acc|ser|hold96> <out stem> <seed> <rows per friction time, noise scale and s_stage> [one other value of s_stage, for a test of the counting]
Frozen reads (read end, theta, thresholds, spread) for two and three arms: d3_pool_read.json (from the pool rows of the same program, without the loop).
acc     two arms a, b; a <- (level 1).  25 slots, the first is not counted: b = 0 there.  Two rows of three are toggle rows (b = Part V's 24 slots), one is a hold row (b = 0).  Half of the rows start with a = 1.
hold96  97 slots, b = 0
ser     three arms a, b, c; c <- (level >= 2), and 0 before the first bit of a word.  17 slots: slot 0 is not counted (random bits), slots 1 to 8 are the first word, 9 to 16 the second."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3_rows import *            # noqa
from d3_rows import HERE, N, RE, the_arm
from leap import runl
from core3 import theta_of
SEQ = [int(c) for c in "001011000101001101000010"]

if __name__ == "__main__":
    job, stem, seed, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    rng = np.random.default_rng(seed)
    pr = json.load(open(os.path.join(HERE, "d3_pool_read.json"), encoding="utf-8"))
    na = 3 if job == "ser" else 2
    S = dict(acc=25, hold96=97, ser=17)[job]
    grp, lam = [], []
    for ps in (0.85, 0.40):
        for sc in (1, 2):
            for ss in ((float(sys.argv[5]),) if len(sys.argv) > 5 else (1,) if job == "hold96" else (0, 1)):
                for r in range(n):
                    if job == "ser":
                        l = rng.integers(0, 2, (3, S))
                        l[2, 1:] = 0
                        kind = "words"
                    else:
                        kind = "toggle" if job == "acc" and r % 3 < 2 else "hold"
                        l = np.zeros((2, S), int)
                        l[0, 0] = r % 2 if job == "hold96" else ((r // 3 + r) % 2 if kind == "toggle" else (r // 3) % 2)       # half of the toggle rows and half of the hold rows start with a = 1
                        if kind == "toggle":
                            l[1, 1:] = SEQ
                    grp.append(dict(ps=ps, scale=sc, s_stage=ss, kind=kind, group=len(grp)))
                    lam += list(l)
    lam = np.array(lam, float)
    G = len(grp)
    rd = [pr["%.2f" % g["ps"]]["n%d" % na] for g in grp]
    ir = np.array([RE.index(q["read_end"]) for q in rd])
    th = np.array([np.radians(q["theta_deg"]) for q in rd])
    C = np.array([q["thresholds"] for q in rd])
    sp = np.array([q["spread"] for q in rd])
    ss = np.array([g["s_stage"] for g in grp])
    V, D, RN = np.full((G, S), np.nan), np.full((G, S), -1), np.zeros((G, S))
    cur = lam.copy()

    def level_of(s, y):
        Z = y.reshape(G, na, 3).sum(1)[np.arange(G), ir]
        V[:, s] = (Z * np.exp(-1j * th)).real
        RN[:, s] = rng.standard_normal(G) * ss * sp
        D[:, s] = ((V[:, s] + RN[:, s])[:, None] > C).sum(1)
        return D[:, s]

    def decide(s, y):
        d = level_of(s, y)
        nx = cur[:, s + 1].copy().reshape(G, na)
        if na == 2:
            nx[:, 0] = d == 1
        else:
            nx[:, 2] = 0 if s + 1 in (1, 9) else d >= 2
        cur[:, s + 1] = nx.ravel()
        return cur[:, s + 1]

    ds, tt = [], []
    for g in grp:
        for k in range(na):
            ds.append(the_arm("A85", g["ps"]))
            tt.append(theta_of(g["scale"]))
    o = runl(ds, lam, N=N, theta=np.array(tt), seed=seed + 1000, hold=4, every=4, reads=RE, log=10000, decide=decide)
    level_of(S - 1, o["y"][:, S - 1])
    held = o["lam"].reshape(G, na, S).round().astype(int)
    true = held.sum(1)
    # the read that is stored must give the decisions that were taken
    Zc = (o["y"].reshape(G, na, S, 3).sum(1)[np.arange(G), :, ir] * np.exp(-1j * th)[:, None]).real
    print("stored reads against the reads in the loop: largest difference %.1e; decisions repeated: %s" % (np.nanmax(np.abs(Zc - V)), bool((((V + RN)[:, :, None] > C[:, None]).sum(-1) == D).all())))
    res = []
    for ps in (0.85, 0.40):
        for sc in (1, 2):
            for s_ in sorted(set(ss)):
                for kind in sorted(set(g["kind"] for g in grp)):
                    q = np.array([g["ps"] == ps and g["scale"] == sc and g["s_stage"] == s_ and g["kind"] == kind for g in grp])
                    if not q.any():
                        continue
                    k = slice(1, S)
                    wl = (D[q][:, k] != true[q][:, k])
                    r = dict(friction_ps=ps, noise_scale=sc, s_stage=int(s_), kind=kind, rows=int(q.sum()), slots=int(wl.size), wrong_level=int(wl.sum()), rows_lost=int(np.isfinite(o["dead"].reshape(G, na)[q]).any(1).sum()))
                    sp_ = V[q][:, k] + RN[q][:, k]
                    c_ = C[q][:, None, :]
                    m_ = np.array([x["margins"] for x, z in zip(rd, q) if z])[:, None, :]
                    r["smallest_distance_of_a_right_read_from_a_threshold_in_margins"] = float((np.abs(sp_[:, :, None] - c_) / m_)[~wl].min())
                    if na == 2:
                        w = (D[q][:, k] == 1) != (held[q][:, 0, k] ^ held[q][:, 1, k]).astype(bool)
                        idl = (held[q][:, 0, :1] + np.cumsum(held[q][:, 1], 1)) % 2              # ideal a after slot k
                        r.update(updates=int(w.size), wrong_updates=int(w.sum()), reads_against_ideal_wrong=int(((D[q][:, k] == 1) != idl[:, k]).sum()))
                    else:
                        sw = (D[q][:, k] % 2) != (true[q][:, k] % 2)
                        cw = (D[q][:, k] >= 2) != (true[q][:, k] >= 2)
                        ww = np.stack([(sw[:, j:j + 8] | cw[:, j:j + 8]).any(1) for j in (0, 8)], 1)
                        # whole words by whole numbers
                        a, b = held[q][:, 0, k], held[q][:, 1, k]
                        p2 = 2 ** np.arange(8)
                        val = lambda x, j: (x[:, j:j + 8] * p2).sum(1)
                        got = np.stack([val(D[q][:, k] % 2, j) + 256 * (D[q][:, k][:, j + 7] >= 2) for j in (0, 8)], 1)
                        want = np.stack([val(a, j) + val(b, j) for j in (0, 8)], 1)
                        r.update(sum_bits=int(sw.size), wrong_sum_bits=int(sw.sum()), carries=int(cw.size), wrong_carries=int(cw.sum()), words=int(ww.size), wrong_words=int(ww.any() and ww.sum()), words_whose_value_is_wrong=int((got != want).sum()))
                    res.append(r)
                    print(r, flush=True)
    np.savez_compressed(stem + ".npz", y=o["y"], lam=o["lam"], umax=o["umax"], hmin=o["hmin"], dead=o["dead"], V=V, D=D, RN=RN, **{"g_" + k: np.array([g[k] for g in grp]) for k in grp[0]})
    json.dump(dict(made_by="d3_loop.py", job=job, time=time.strftime("%Y-%m-%d %H:%M:%S"), cells_per_half=N, frozen_reads=pr, results=res), open(stem + ".json", "w", encoding="utf-8"), indent=1)
    print("%s: %d groups of %d slots, %.0f s, done %s" % (job, G, S, o["seconds"], time.strftime("%H:%M:%S")))
