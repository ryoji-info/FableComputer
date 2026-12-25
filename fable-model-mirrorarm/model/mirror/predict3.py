# -*- coding: utf-8 -*-
"""C3, second sitting: predictions for the sets with noise of lanes A and B, from this lane's own noisy rows (nr_M, nr_M2, nr_C, nr_C2, nr_Q; programs mir3.py and noisy2.py, 100 cells per half),
made before any count of A or B is known to this lane (lane C).    usage: predict3.py <out.json>

How:
- wave, axes, thresholds and margins from the noise-free pair (Part VI, Appendix C, rules 1 to 5);
- noise of one arm in bit b along the axis of the unequal bits from the rows with noise and the clock on: root mean square over all slots of all rows that lived;
- expected wrong outputs in 64 pairs = 64 x sum over the 16 slots of the chance that Gaussian noise carries the noise-free projection of the slot over the threshold (SUM: 1 if |v| > c;  CARRY, OR: 1 if v > c);
  variance of a port = sum of the variances of the two arms; at noise 2 the noise measured in own rows at noise 2 is used where such rows exist, otherwise twice the noise at 1 (said in "noise_from");
- F = margin / spread, as Appendix C, from all own rows of that noise;
- read end = largest smaller F of SUM and CARRY;  clock by rule 9 with the plan's part B: outputs right without noise, no row failed, speed of the noise-free pair at most 0.36, then the largest smaller F of SUM and CARRY;
- chance of each clock: 4,000 draws of 8 own pairs per clock (with replacement) decided by the same rule; so it includes the chance of the sample and of a lost row;
- lost rows (density reaches zero): share of own rows, carried to the 128 rows of 64 pairs."""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules
from par import READS

H = os.path.dirname(os.path.abspath(__file__))
Qf = lambda d: 0.5 * math.erfc(d / math.sqrt(2))
AB = rules.AB
rng = np.random.default_rng(7)
DATA = {}                                                                     # (set, clock) -> dict(quiet, noisy {scale: list of arrays}, speeds)
SRC = [("nr_M", "nr_M_in.json"), ("nr_M2", "nr_M2_in.json"), ("nr_C", "nr_C_in.json"), ("nr_C2", "nr_C2_in.json"), ("nr_Q", "nr_Q2_in.json"), ("nr_Q3", "nr_Q3_in.json")]
# nr_Q was made with the end of the quarter cell that loses rows by itself (see REPORT.md): of it only QB0 at noise 1 is used; nr_Q3 (75 cells) has the repaired end
KEEP = lambda stem, name, sc: (name == "QB0" and sc == 1.0) if stem == "nr_Q" else True
CELLS = {}
used = []
for stem, inp in SRC:
    if not os.path.exists(os.path.join(H, stem + ".json")):
        continue
    used.append(stem)
    R, P = json.load(open(os.path.join(H, stem + ".json"))), np.load(os.path.join(H, stem + ".npz"))
    for x in json.load(open(os.path.join(H, inp), encoding="utf-8-sig")):
        label = "QB0 (75 cells)" if stem == "nr_Q3" and x["name"] == "QB0" else x["name"]
        if stem == "nr_Q" and x["name"] != "QB0":
            continue
        Z, dead, um, ua, hm = P[x["name"] + "_Z"].astype(complex), P[x["name"] + "_dead"], P[x["name"] + "_umax"], P[x["name"] + "_uavg"], P[x["name"] + "_hmin"]
        per = 2 * (1 + x["pairs"] * len(x["scales"]))
        for c, A in enumerate(x["clocks"]):
            s = slice(c * per, (c + 1) * per)
            pair = lambda v: np.stack([v[s][0::2], v[s][1::2]], 1)            # (pair, arm, ...)
            z, d, u, a, h = [pair(v) for v in (Z, np.isfinite(dead), um, ua, hm)]
            CELLS[label] = R["cells"]
            q = DATA.setdefault((label, A), dict(quiet=z[0], speed=float(u[0].max()), speed40=float(a[0].max()), hmin=float(h[0].min()), noisy={}))
            for i, sc in enumerate(x["scales"]):
                if not KEEP(stem, x["name"], float(sc)):
                    continue
                k = slice(1 + i * x["pairs"], 1 + (i + 1) * x["pairs"])
                q["noisy"].setdefault(float(sc), []).append((z[k], d[k], u[k], a[k], h[k]))
for q in DATA.values():
    q["noisy"] = {k: [np.concatenate([w[i] for w in v]) for i in range(5)] for k, v in q["noisy"].items()}


def values(ax, z):
    """projections of the ports, z (.., 2, 16)"""
    D, S = z[..., 0, :] - z[..., 1, :], z[..., 0, :] + z[..., 1, :]
    return {k: ((D if k == "SUM" else S) * np.exp(-1j * ax[k]["axis"])).real for k in ("SUM", "CARRY", "OR")}


ONE = dict(SUM=rules.SUM, CARRY=rules.CAR, OR=rules.ORR)


def expected(ax, zq, s):
    v0, out = values(ax, zq), {}
    for k in v0:
        c, v, p = ax[k]["c"], v0[k], 0.0
        for i in range(16):
            sg = math.hypot(s[AB[i, 0]], s[AB[i, 1]])
            above = Qf((c - v[i]) / sg) + (Qf((c + v[i]) / sg) if k == "SUM" else 0.0)
            p += (1 - above) if ONE[k][i] else above
        out[k] = 64 * p
    return out


def look(q, sc, j):
    """noise of one arm, F and counts of the own rows at noise sc, read end j"""
    zq = q["quiet"][:, 1:, j]
    ax = rules.axes(zq[0], zq[1])
    z, d, u, a, h = q["noisy"][sc]
    ok = ~d.any(1)
    b = AB.T                                                                    # (2, 16) bits of the arms
    turn = np.exp(-1j * np.angle(np.concatenate([zq[0][b[0] == 1], zq[1][b[1] == 1]]).mean() - np.concatenate([zq[0][b[0] == 0], zq[1][b[1] == 0]]).mean()))
    live = ~d                                                                   # single rows that lived
    e = (z[:, :, 1:, j] - zq[None]) * turn
    s = []
    for v in (0, 1):
        m = live[:, :, None] & (b == v)[None]
        s.append(float(np.sqrt((e.real[m] ** 2).mean())) if m.any() else float("nan"))
    v0, v1 = values(ax, zq), values(ax, z[ok][:, :, 1:, j])
    F, wrong = {}, {}
    for k in v0:
        w = v1[k]
        F[k] = float(ax[k]["m"] / math.sqrt(((w - v0[k][None]) ** 2).mean())) if len(w) else None
        dec = np.abs(w) > ax[k]["c"] if k == "SUM" else w > ax[k]["c"]
        wrong[k] = int((dec != (ONE[k] == 1)[None]).sum())
    return ax, zq, s, F, wrong, ok


def choose(name, clocks, idx=None):
    """clock and read end by rule 9 (part B); idx: draws of pairs per clock"""
    best = None
    for A in clocks:
        q = DATA[(name, A)]
        z, d, u, a, h = q["noisy"][1.0]
        k = np.arange(len(z)) if idx is None else idx[A]
        if d[k].any() or q["speed"] > 0.36:
            continue
        for j in range(5):
            zq = q["quiet"][:, 1:, j]
            ax = q.setdefault("ax", {}).setdefault(j, rules.axes(zq[0], zq[1]))
            if min(ax["SUM"]["m"], ax["CARRY"]["m"]) <= 0:
                continue
            sp = q.setdefault("sq", {})
            if j not in sp:
                v0, v1 = values(ax, zq), values(ax, z[:, :, 1:, j])
                sp[j] = {x: ((v1[x] - v0[x][None]) ** 2).mean(1) for x in ("SUM", "CARRY")}
            F = min(ax[x]["m"] / math.sqrt(sp[j][x][k].mean()) for x in ("SUM", "CARRY"))
            if best is None or F > best[0]:
                best = (F, A, j)
    return best


sets = []
LOSS = []
for n in ("loss_200_0.json", "loss_100_0.json", "loss_100_30.json", "loss_200_30.json"):
    if os.path.exists(os.path.join(H, n)):
        LOSS += [{k: v for k, v in r.items() if not k.startswith("reads") and k != "quiet_wall"} for r in json.load(open(os.path.join(H, n)))["rows"]]
for name in ("M50", "M220", "MC1", "MC2", "QB0", "QB150", "QV150", "QB0 (75 cells)"):
    clocks = sorted(A for n, A in DATA if n == name)
    if not clocks:
        continue
    if 1.0 not in DATA[(name, clocks[0])]["noisy"]:
        q = DATA[(name, clocks[0])]
        w = q["noisy"][2.0]
        sets.append(dict(name=name, clocks=[dict(clock=clocks[0], noise={"2": dict(own_pairs=len(w[1]), own_rows_lost=int(w[1].sum()), own_rows=int(w[1].size))})]))
        print("== %s: noise 2: %d of %d rows lost" % (name, w[1].sum(), w[1].size))
        continue
    b = choose(name, clocks)
    n1 = {A: len(DATA[(name, A)]["noisy"][1.0][0]) for A in clocks if 1.0 in DATA[(name, A)]["noisy"]}
    draws, NDR = {}, 4000
    for _ in range(NDR):
        r = choose(name, clocks, {A: rng.integers(0, n1[A], 8) for A in n1})
        draws[r[1] if r else None] = draws.get(r[1] if r else None, 0) + 1
    note = ""
    if b is None:                                                               # none admissible: best one anyway (fewest lost, then F)
        note = "none admissible, best one anyway"
        for A in clocks:
            for j in range(5):
                Fj = look(DATA[(name, A)], 1.0, j)[3]
                if Fj["SUM"] and Fj["CARRY"] and (b is None or min(Fj["SUM"], Fj["CARRY"]) > b[0]):
                    b = (min(Fj["SUM"], Fj["CARRY"]), A, j)
    rec = dict(name=name, cells_per_half=CELLS[name], expected_choice=b[1] if b else None, expected_read_end=READS[b[2]] if b else None, note=note, chance_of_each_choice={("%.3f" % k if k else "none admissible"): v / NDR for k, v in sorted(draws.items(), key=lambda t: -t[1])}, clocks=[])
    for A in clocks:
        q = DATA[(name, A)]
        j = b[2] if b and b[1] == A else None
        if j is None:                                                           # best read end of this clock, all rows that lived
            Fj = []
            for i in range(5):
                F = look(q, 1.0, i)[3]
                Fj.append(min(F["SUM"], F["CARRY"]) if F["SUM"] and F["CARRY"] else -1)
            j = int(np.argmax(Fj))
        ax, zq, s, F, wrong, ok = look(q, 1.0, j)
        z0 = np.concatenate([zq[0][AB[:, 0] == 0], zq[1][AB[:, 1] == 0]]).mean()
        z1 = np.concatenate([zq[0][AB[:, 0] == 1], zq[1][AB[:, 1] == 1]]).mean()
        w = q["noisy"][1.0]
        c = dict(clock=A, read_end=READS[j], size0=abs(z0), size1=abs(z1), angle_deg=math.degrees(np.angle(z1 / z0)), wave_unequal=abs(z1 - z0), margin={k: ax[k]["m"] for k in ax}, speed_noise_free=q["speed"], speed_noise_free_40fs=q["speed40"], lowest_density_noise_free=q["hmin"],
                 admissible_without_noise=bool(min(ax[k]["m"] for k in ax) > 0 and q["speed"] <= 0.36), noise={})
        for sc in (1.0, 2.0):
            if sc in q["noisy"]:
                ax, zq, s2, F2, wr, ok = look(q, sc, j)
                w = q["noisy"][sc]
                nr = w[1].size
                x = dict(noise_from="own rows at this noise", one_arm_along_the_axis=s2, F=F2, own_pairs=len(ok), own_rows_lost=int(w[1].sum()), own_wrong_in_pairs_that_lived=wr, own_slots_that_lived=int(16 * ok.sum()),
                         expected_rows_lost_of_128=128 * float(w[1].mean()), expected_pairs_lost_of_64=64 * float(1 - ok.mean()), expected_wrong_in_1024_if_no_row_is_lost=expected(ax, zq, s2) if np.isfinite(s2).all() and w[1].mean() < 0.3 else expected(ax, zq, [sc * v for v in s]) if np.isfinite(s).all() else None, wrong_expected_from="rows at this noise" if np.isfinite(s2).all() and w[1].mean() < 0.3 else "noise at 1, times %g" % sc,
                         speed_largest=float(w[2].max()), speed_largest_40fs=None if w[1].any() else float(w[3].max()), lowest_density_of_rows_that_lived=float(w[4][~w[1]].min()) if (~w[1]).any() else None)
            else:
                x = dict(noise_from="twice the noise at 1 (not run)", one_arm_along_the_axis=[2 * v for v in s], F={k: F[k] / 2 if F[k] else None for k in F}, expected_wrong_in_1024_if_no_row_is_lost=expected(ax, zq, [2 * v for v in s]) if np.isfinite(s).all() else None, expected_rows_lost_of_128=None)
            c["noise"]["%g" % sc] = x
        rec["clocks"].append(c)
    if b:
        c = [v for v in rec["clocks"] if v["clock"] == b[1]][0]
        n1_, n2_ = c["noise"]["1"], c["noise"]["2"]
        t1 = sum(n1_["expected_wrong_in_1024_if_no_row_is_lost"].values())
        rec["expected_works"] = "no, rows are lost" if n1_["expected_rows_lost_of_128"] > 3 else "yes" if t1 < 0.2 and n1_["expected_rows_lost_of_128"] == 0 else "no" if t1 > 3 else "open"
        rec["at_the_chosen_clock"] = c
    sets.append(rec)
    print("== %s: clock by rule 9 %s, read end %s %s | chance of each choice with 8 pairs: %s | works: %s" % (name, rec["expected_choice"], rec["expected_read_end"], note, " ".join("%s: %.2f" % t for t in rec["chance_of_each_choice"].items()), rec.get("expected_works")))
    for c in rec["clocks"]:
        a, b2 = c["noise"]["1"], c["noise"]["2"]
        fm = lambda x: "none" if x is None else " ".join("-" if v is None else "%.3g" % v for v in x.values())
        print("   A %.3f read %.3f D %.4f (%.3f %.3f, %.1f deg) margins %s speed %.4f lowest h %.3f | noise 1: F %s lost %s of %d rows, wrong expected %s | noise 2 (%s): F %s, lost %s of 128 expected, wrong expected %s, own %s" % (
            c["clock"], c["read_end"], c["wave_unequal"], c["size0"], c["size1"], c["angle_deg"], " ".join("%.4f" % v for v in c["margin"].values()), c["speed_noise_free"], c["lowest_density_noise_free"],
            fm(a["F"]), a["own_rows_lost"], 2 * a["own_pairs"], fm(a["expected_wrong_in_1024_if_no_row_is_lost"]), "run" if b2["noise_from"].startswith("own") else "scaled", fm(b2["F"]),
            "-" if b2["expected_rows_lost_of_128"] is None else "%.0f" % b2["expected_rows_lost_of_128"], fm(b2["expected_wrong_in_1024_if_no_row_is_lost"]), "-" if "own_wrong_in_pairs_that_lived" not in b2 else "%s of %d" % (list(b2["own_wrong_in_pairs_that_lived"].values()), b2["own_slots_that_lived"])))
WORDS = [
    "All numbers are for grids of about 100 cells per half of a mirrored arm (100 cells per quarter cell; QB150 and QV150: 75). The loss of rows (density reaches zero) grows on finer grids and with the noise.",
    "Noise 1: M50 and M220 give no wrong output (M50 with a chance of about 2 in 100 of one or more among 3,072 decisions), MC1 and MC2 none, QB0 none; QB150 and QV150 fail (F about 2 and 1).",
    "Clock by rule 9: M50 0.140 (3 in 4) or 0.100; M220 0.100 or 0.140, about even; MC1 0.120, or 0.140 if by chance no tuning row is lost there; MC2 0.165 or 0.150; the differences of F between these clocks are smaller than the chance of 8 pairs.",
    "MC1: at 0.140 about 1 row in 20 is lost at 100 cells per half, all at 200 cells; at 0.120 none of 64 at 100 cells, 6 of 16 within 5 slots at 200 cells. On 200 cells or more per half rule 9 should choose 0.100 or find no admissible clock.",
    "Noise 2: on 100 cells per half nearly every row of every mirrored set is lost before its 16 slots are over (M50 at 0.100: 18 of 32; all others 28 to 32 of 32), so the count at noise 2 will show the loss of rows and not F. The numbers of wrong outputs for noise 2 below hold only if no row is lost.",
    "QB0 at noise 2: 9 of 32 rows lost on 75 cells; the wrong outputs of the rows that live should be about 0.01 to 0.1 in 1,024 slots."]
json.dump(dict(note="Predictions of lane C for the sets with noise of lanes A and B. One program. No count of A or B was known to this lane when this was written.", made=time.strftime("%Y-%m-%d %H:%M:%S"), in_words=WORDS, from_files=used, method=__doc__, W_um=0.686, sets=sets, loss_of_rows=LOSS), open(sys.argv[1], "w", encoding="utf-8"), indent=1)
