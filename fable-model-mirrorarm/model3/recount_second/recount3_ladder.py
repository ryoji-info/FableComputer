# -*- coding: utf-8 -*-
"""Recount of the sets 2.0 to 2.3 (C0, HS, G3, G7, ACC, SER) of the second code from the stored outputs y alone.  Rules: reader3.py; readings R1 to R11: notes.md.
Writes part_ladder.json (the sets in the layout of result_schema3.md) and part_ladder_slots.npz (every slot of every test batch)."""
import json, math, os, sys, time

import numpy as np

import reader3 as R

PV = json.load(open(os.path.join(R.M3, "common", "plan3_values.json"), encoding="utf-8"))
J = R.MAIN
FR = {"85": 0.85, "40": 0.40}
CLOCK = {("A85", 0.85): PV["model"]["friction"]["0.85"]["nominal_clock"], ("A85", 0.40): PV["model"]["friction"]["0.40"]["nominal_clock"],
         ("A85S", 0.85): PV["amendments"]["A3_strip_clocks"]["0.85"]["nominal_clock"], ("A85S", 0.40): PV["amendments"]["A3_strip_clocks"]["0.40"]["nominal_clock"]}
TUNING_CLOCKS = {0.85: PV["amendments"]["A3_strip_clocks"]["0.85"]["tuning_clocks"], 0.40: PV["amendments"]["A3_strip_clocks"]["0.40"]["tuning_clocks"]}
B_SEQ = [int(c) for c in "001011000101001101000010"]                          # Part V, Appendix A.9, looked up in part5.md
slots_out = {}

# ------------------------------------------------------------------------------------------------ what each set puts out, from the level
bit = lambda q: (lambda L: (np.asarray(L) >> q) & 1)
OUT = {"HS": {"SUM": lambda L: L == 1, "CARRY": lambda L: L == 2, "OR": lambda L: L >= 1},
       "G3": {"MAJ": lambda L: L >= 2, "SUM": lambda L: (L == 1) | (L == 3), "CARRY": lambda L: L >= 2},
       "G7": {"bit0": bit(0), "bit1": bit(1), "bit2": bit(2)},
       "ACC": {"SUM": lambda L: L == 1}, "SER": {"SUM": lambda L: (L == 1) | (L == 3), "CARRY": lambda L: L >= 2}}


class Batch:
    """the groups of one batch as arrays [group][slot]: true level from the levels that the arms really had, Z, twins, what may be read"""

    def __init__(self, rows, arms, twins):
        self.groups = R.group_rows(rows, arms)
        self.arms = arms
        self.held = np.array([[r["lam"] for r in g] for g in self.groups])                     # [group][arm][slot]
        assert np.isin(self.held, (0.0, 1.0)).all()
        self.held = self.held.astype(int)
        self.level = self.held.sum(1)
        self.n_slot = self.held.shape[2]
        w = np.array([[r["W_over_W0"] for r in g] for g in self.groups])
        y = np.array([[r["y"] for r in g] for g in self.groups])                               # [group][arm][slot][read end]
        self.y = y
        self.Z = (w[:, :, None, None] * y).sum(1)
        self.free = (w[:, :, None, None] * np.array([[twins.of(r) for r in g] for g in self.groups])).sum(1)
        self.may = np.array([[R.readable(g, j) for j in range(3)] for g in self.groups]).transpose(0, 2, 1)   # [group][slot][read end]
        self.count = np.ones(self.n_slot, bool)
        self.count[0] = False
        rs = [r for g in self.groups for r in g]
        self.lost_rows = sum(bool(r["lost"]) for r in rs)
        self.speed = max(r["umax"] for r in rs)
        self.density = min(r["density_min"] for r in rs)
        self.rows = rs

    def use(self, j=J):
        return self.may[:, :, j] & self.count[None]


def tuning(rows, arms, twins, outputs, name):
    """axis, thresholds, margins (A2), rule of 1.1, spread, F, other read ends"""
    n = len(arms)
    free, noisy = (Batch([r for r in rows if r["noise_scale"] == s], arms, twins) for s in (0, 1))
    assert len(free.groups) in (1, 8) and len(noisy.groups) == 8
    q = {}
    for j in range(3):
        u = free.use(j)
        assert u[:, 1:].all(), "a noise-free slot is lost"
        yy = free.y[:, :, 1:, j].ravel()
        bb = free.held[:, :, 1:].ravel()
        fr = R.rule_single_arms(yy, bb, n)
        v0 = R.along(free.Z[:, :, j], fr["theta"])
        lev = free.level
        occ = [dict(level=k, v_min=float(v0[:, 1:][lev[:, 1:] == k].min()), v_max=float(v0[:, 1:][lev[:, 1:] == k].max()), slots=int((lev[:, 1:] == k).sum())) if (lev[:, 1:] == k).any() else dict(level=k, v_min=None, v_max=None, slots=0) for k in range(n + 1)]
        inside = all(o["slots"] == 0 or (o["v_min"] >= fr["L"][o["level"]] - 1e-12 and o["v_max"] <= fr["U"][o["level"]] + 1e-12) for o in occ)
        r11 = R.rule_levels(free.Z[:, 1:, j].ravel(), lev[:, 1:].ravel(), n)
        # spread: the noisy group against the noise-free group of the same number (C0: against the one pair)
        v = R.along(noisy.Z[:, :, j], fr["theta"])
        twin = v0 if len(free.groups) == 8 else np.repeat(v0, 8, 0)
        assert (noisy.held == (free.held if len(free.groups) == 8 else np.repeat(free.held, 8, 0))).all(), "bits of the noise-free and the noisy tuning row differ"
        e = (v - twin)[noisy.use(j)]
        sp = R.rms(e)
        F = [m / sp for m in fr["m"]]
        L0, L1 = R.decode(v0, fr["c"]), R.decode(v, fr["c"])
        q[j] = dict(fr=fr, v0=v0, occ=occ, inside=bool(inside), rule_1_1=r11, spread=sp, F=F, mean_shift=float(e.mean()), slots=int(e.size),
                    wrong_level_free=int((L0 != lev)[free.use(j)].sum()), wrong_free={k: int((f(L0) != f(lev))[free.use(j)].sum()) for k, f in outputs.items()},
                    wrong_level_noisy=int((L1 != noisy.level)[noisy.use(j)].sum()), wrong_noisy={k: int((f(L1) != f(noisy.level))[noisy.use(j)].sum()) for k, f in outputs.items()},
                    lowest_right_noisy=R.lowest_right(v[noisy.use(j)], L1[noisy.use(j)], noisy.level[noisy.use(j)], fr["c"], fr["m"]), spread_by_level=[R.rms((v - twin)[noisy.use(j) & (noisy.level == k)]) for k in range(n + 1)])
    return free, noisy, q


def head(q):
    m = q[J]
    fr = m["fr"]
    return dict(read_end=R.ENDS[J], theta_deg=fr["theta"], thresholds=fr["c"], margins=fr["m"], single_arm=dict(zip(("a0_min", "a0_max", "a1_min", "a1_max"), fr["ends"])),
                level_bounds=[dict(level=k, L=a, U=b) for k, (a, b) in enumerate(zip(fr["L"], fr["U"]))], levels_noise_free=m["occ"], occurred_levels_inside_bounds=m["inside"],
                rule_1_1=None if m["rule_1_1"] is None else dict(theta_deg=m["rule_1_1"]["theta"], thresholds=m["rule_1_1"]["c"], margins=m["rule_1_1"]["m"]),
                spread=m["spread"], F=m["F"], F_min=min(m["F"]), mean_shift_tuning=m["mean_shift"], slots_tuning=m["slots"],
                wrong_noise_free=m["wrong_free"], wrong_level_noise_free=m["wrong_level_free"], wrong_tuning_with_noise=m["wrong_noisy"], wrong_level_tuning_with_noise=m["wrong_level_noisy"], lowest_right_tuning=m["lowest_right_noisy"],
                spread_by_level_tuning=m["spread_by_level"],
                other_read_ends=[dict(read_end=R.ENDS[j], theta_deg=q[j]["fr"]["theta"], margins=q[j]["fr"]["m"], thresholds=q[j]["fr"]["c"], spread=q[j]["spread"], F=q[j]["F"], F_min=min(q[j]["F"]), occurred_levels_inside_bounds=q[j]["inside"], wrong_noise_free=q[j]["wrong_free"],
                                      rule_1_1=None if q[j]["rule_1_1"] is None else dict(theta_deg=q[j]["rule_1_1"]["theta"], margins=q[j]["rule_1_1"]["m"])) for j in (0, 2)])


def test_batch(b, fr, outputs, kind, scale, s_stage, extra=None, tag=""):
    """a batch of test rows with frozen axis and thresholds"""
    use = b.use()
    v = R.along(b.Z[:, :, J], fr["theta"])
    v0 = R.along(b.free[:, :, J], fr["theta"])
    add = np.zeros_like(v) if extra is None else extra
    L = R.decode(v + add, fr["c"])
    known = use & np.isfinite(v0)
    e = (v - v0)[known]
    sp = R.rms(e)
    planned = len(b.groups) * int(b.count.sum())
    t = dict(kind=kind, noise_scale=scale, s_stage=s_stage, groups=len(b.groups), slots_planned=planned, slots_read=int(use.sum()), rows_lost=b.lost_rows, slots_lost=planned - int(use.sum()),
             wrong_level=int((L != b.level)[use].sum()), wrong={k: int((f(L) != f(b.level))[use].sum()) for k, f in outputs.items()},
             lowest_right=R.lowest_right((v + add)[use], L[use], b.level[use], fr["c"], fr["m"]), F=None if sp is None else [m / sp for m in fr["m"]], F_min=None if sp is None else min(fr["m"]) / sp, spread=sp, mean_shift=float(e.mean()) if e.size else None, slots_without_a_twin=int((use & ~np.isfinite(v0)).sum()),
             speed_with_noise=b.speed, density_min_with_noise=b.density, levels_seen=[int((b.level[use] == k).sum()) for k in range(len(b.arms) + 1)])
    if extra is not None and scale:
        t["lowest_right_without_the_stage_number"] = R.lowest_right(v[use], L[use], b.level[use], fr["c"], fr["m"])
        t["wrong_level_without_the_stage_number"] = int((R.decode(v, fr["c"]) != b.level)[use].sum())
    slots_out["%s|%s|%s|%s" % (tag, kind, scale, s_stage)] = np.stack([v, v0, add, L, b.level, use.astype(float)])
    return t, v, L, use


def of(rows, **k):
    return [r for r in rows if all(r[a] == b for a, b in k.items())]


print(time.strftime("%Y-%m-%d %H:%M:%S"), "start")
FILES = {}


def get(pattern, folder=R.ROWS):
    r, f = R.load(pattern, folder)
    assert r, pattern
    FILES.update(f)
    return r


# ------------------------------------------------------------------------------------------------ all noise-free rows of arms with whole bits -> twins
TW = R.Twins()
free_rows = []
for p in ("ref_*.json", "tune_*.json", "c2_tune_*.json", "c2_loop_*.json", "c2_plain_*.json", "c2_ACC-*_05.json"):
    free_rows += [r for r in get(p) if r["noise_scale"] == 0]
for r in free_rows:
    TW.add(r)
print("noise-free rows for the twins: %d; keys %d; keys met again %d, largest difference between two rows with the same key %.2e" % (len(free_rows), len(TW.d), TW.n, TW.worst))
sets = []

# ------------------------------------------------------------------------------------------------ 2.2: G3, G7
for name, arms in (("G3-85", "abp"), ("G3-40", "abp"), ("G7-85", "abcdefg"), ("G7-40", "abcdefg")):
    q3, fr_ps = name[:2], FR[name[3:]]
    ck = CLOCK["A85", fr_ps]
    outputs = OUT[q3]
    T = of(get("tune_%s_*.json" % name), set=name, kind="tune", friction_ps=fr_ps, clock=ck)
    free, noisy, q = tuning(T, list(arms), TW, outputs, name)
    S = dict(name=name, arm="A85", friction_ps=fr_ps, clock=ck, law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=free.groups[0][i]["W_over_W0"]) for i, a in enumerate(arms)], **head(q),
             speed_noise_free=free.speed, density_min_noise_free=free.density, speed_tuning_with_noise=noisy.speed, density_min_tuning_with_noise=noisy.density, rows_lost_tuning=free.lost_rows + noisy.lost_rows, tests=[])
    X = of(get("test_%s_*.json" % name), set=name, friction_ps=fr_ps, clock=ck)
    for kind in ("random", "program_mode_1", "program_mode_2") if q3 == "G3" else ("random",):
        for sc in (1, 2):
            b = Batch(of(X, kind=kind, noise_scale=sc), list(arms), TW)
            t, v, L, use = test_batch(b, q[J]["fr"], outputs, kind, sc, None, tag=name)
            if kind.startswith("program"):
                a_, b_, p_ = b.held[:, 0], b.held[:, 1], b.held[:, 2]
                gate, want = L >= 2, np.where(p_ == 1, a_ | b_, a_ & b_) == 1
                change = np.zeros_like(use)
                change[:, 1:] = p_[:, 1:] != p_[:, :-1]
                t.update(slots_AND=int((use & (p_ == 0)).sum()), slots_OR=int((use & (p_ == 1)).sum()), wrong_AND=int((gate != want)[use & (p_ == 0)].sum()), wrong_OR=int((gate != want)[use & (p_ == 1)].sum()),
                         first_slots_after_a_change=dict(slots=int((use & change).sum()), wrong=int((gate != want)[use & change].sum())))
            S["tests"].append(t)
    S["works"] = not any(S["wrong_noise_free"].values()) and S["rows_lost_tuning"] == 0 and not any(any(t["wrong"].values()) or t["rows_lost"] for t in S["tests"] if t["noise_scale"] == 1) and not any(S["wrong_tuning_with_noise"].values())
    sets.append(S)

# ------------------------------------------------------------------------------------------------ 2.1: HS
for name in ("HS-85", "HS-40"):
    fr_ps = FR[name[3:]]
    outputs = OUT["HS"]
    T = of(get("tune_%s_*.json" % name), set=name, kind="tune", friction_ps=fr_ps)
    X = of(get("test_%s_*.json" % name), set=name, friction_ps=fr_ps, kind="random", clock=CLOCK["A85S", fr_ps])
    clocks = []
    for ck in TUNING_CLOCKS[fr_ps]:
        free, noisy, q = tuning(of(T, clock=ck), ["a", "b"], TW, outputs, name)
        c = dict(clock=ck, **head(q), speed_noise_free=free.speed, density_min_noise_free=free.density, speed_with_noise=noisy.speed, density_min_with_noise=noisy.density, rows_lost_tuning=free.lost_rows + noisy.lost_rows)
        clocks.append(c)
        if ck == CLOCK["A85S", fr_ps]:
            keep = q, c, free
    q, c, free = keep
    S = dict(name=name, arm="A85S", friction_ps=fr_ps, clock=c["clock"], nominal_clock=c["clock"], law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=free.groups[0][i]["W_over_W0"]) for i, a in enumerate("ab")], **{k: v for k, v in c.items() if k not in ("clock", "speed_with_noise", "density_min_with_noise")}, clocks=clocks, tests=[])
    for sc in (1, 2):
        t, *_ = test_batch(Batch(of(X, noise_scale=sc), ["a", "b"], TW), q[J]["fr"], outputs, "random", sc, None, tag=name)
        S["tests"].append(t)
    S["works"] = not any(S["wrong_noise_free"].values()) and S["rows_lost_tuning"] == 0 and not any(any(t["wrong"].values()) or t["rows_lost"] for t in S["tests"] if t["noise_scale"] == 1) and not any(S["wrong_tuning_with_noise"].values())
    sets.append(S)


# ------------------------------------------------------------------------------------------------ 2.0: C0, round 2's rows
SEQ = "00 00 01 00 10 00 11 01 01 10 01 11 10 10 11 11 00".split()             # Part VI, Section 6.1
SEQ = {"A": [int(s[0]) for s in SEQ], "B": [int(s[1]) for s in SEQ]}


def round2(pattern):
    import glob
    out = []
    for p in sorted(glob.glob(os.path.join(R.ROWS2, pattern))):
        x = json.load(open(p, encoding="utf-8"))
        assert tuple(x["read_ends"][:3]) == R.ENDS
        FILES["round 2: " + os.path.basename(p)] = dict(sha256=R.sha(p), finished=x["finished"], rows=len(x["rows"]), slot=x["slot"])
        for r in x["rows"]:
            y = (R.cplx(r["Z_ends"]["right"]) - R.cplx(r["Z_ends"]["left"])) / 2
            assert np.abs(y - R.cplx(r["Z"])).max() < 1e-11
            out.append(dict(set=r["set"], what=r["what"], clock=r["clock"], noise_scale=r["scale"], group=r["pair"], arm=r["arm"], W_over_W0=1.0, friction_ps=x["sets"][r["set"]]["friction_ps"] if "friction_ps" in x["sets"][r["set"]] else r["friction_ps"], arm_type="A85", seed=r["seed"],
                            lam=[float(b) for b in SEQ[r["arm"]]], y=y[:, :3], lost=r["lost"], loss=math.inf if r["lost_at"] is None else r["lost_at"], slot_len=x["slot"], umax=r["umax"], density_min=r["density_min"]))
    return out


def part_six(free, noisy_batches, j):
    """Part VI's read, Appendix C, rules 2 to 7, at read end j"""
    A, B = free.held[0][0][1:], free.held[0][1][1:]
    yA, yB = free.y[0][0][1:, j], free.y[0][1][1:, j]
    D, P = yA - yB, yA + yB
    is_ = dict(SUM=A != B, CARRY=(A & B) == 1, OR=(A | B) == 1)
    th = math.degrees(np.angle(D[(A == 1) & (B == 0)].mean()))
    x = np.abs(R.along(D, th))
    fr = dict(SUM=(th, (x[is_["SUM"]].min() + x[~is_["SUM"]].max()) / 2, (x[is_["SUM"]].min() - x[~is_["SUM"]].max()) / 2))
    for o in ("CARRY", "OR"):
        best = max(((lambda v: v[is_[o]].min() - v[~is_[o]].max())(R.along(P, t)), -t) for t in R.ANGLES)
        t = -best[1]
        v = R.along(P, t)
        fr[o] = (float(t), (v[is_[o]].min() + v[~is_[o]].max()) / 2, best[0] / 2)
    out = []
    for b in noisy_batches:
        q = {}
        for o in ("SUM", "CARRY", "OR"):
            t, c, m = fr[o]
            port = (b.y[:, 0, 1:, j] - b.y[:, 1, 1:, j]) if o == "SUM" else (b.y[:, 0, 1:, j] + b.y[:, 1, 1:, j])
            v, v0, may = R.along(port, t), R.along(D if o == "SUM" else P, t), b.may[:, 1:, j]
            h = np.abs(v) if o == "SUM" else v
            d = h > c
            s = R.rms((v - v0[None])[may])
            good = (d == is_[o][None]) & may
            q[o] = dict(wrong=int(((d != is_[o][None]) & may).sum()), F=float(m / s), spread=s, lowest_right=float((np.abs(h - c)[good] / m).min()))
        out.append(q)
    return {o: dict(theta_deg=float(a), threshold=float(c), margin=float(m)) for o, (a, c, m) in fr.items()}, out


for name, r2, fr_ps in (("C0-85", "A85-G-85", 0.85), ("C0-40", "A40-G-40", 0.40)):
    ck = CLOCK["A85", fr_ps]
    outputs = OUT["HS"]
    T = [r for r in round2("tune_%s_*.json" % r2) if r["clock"] == ck and r["what"] == "tune"]
    X = [r for r in round2("test_%s_*.json" % r2) if r["clock"] == ck and r["what"] == "test"]
    tw = R.Twins()
    for r in T:
        if r["noise_scale"] == 0:
            tw.add(r)
    free, noisy, q = tuning(T, ["A", "B"], tw, outputs, name)
    S = dict(name=name, rows_of="%s at %.3f (round 2)" % (r2, ck), arm="A85", friction_ps=fr_ps, clock=ck, law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=1.0) for a in "AB"], **head(q), speed_noise_free=free.speed, density_min_noise_free=free.density, speed_tuning_with_noise=noisy.speed, density_min_tuning_with_noise=noisy.density, rows_lost_tuning=free.lost_rows + noisy.lost_rows, tests=[])
    batches = [noisy] + [Batch(of(X, noise_scale=sc), ["A", "B"], tw) for sc in (1, 2)]
    for sc, b in zip((1, 2), batches[1:]):
        t, *_ = test_batch(b, q[J]["fr"], outputs, "part_VI_sequence", sc, None, tag=name)
        S["tests"].append(t)
    S["part_VI_read"] = []
    for j in (0, 1):
        fr6, o = part_six(free, batches, j)
        S["part_VI_read"].append(dict(read_end=R.ENDS[j], round_2_chose_this_read_end=j == 0, frozen=fr6, tuning=o[0], test_scale_1=o[1], test_scale_2=o[2]))
    # do round 2's and round 3's noise-free rows give the same outputs for the same history?
    d = [abs(tw.d[k][J] - TW.d[k][J]) for k in tw.d if k in TW.d]
    S["round_2_against_round_3_noise_free"] = dict(keys_in_both=len(d), keys_of_round_2=len(tw.d), largest_difference=float(max(d)))
    S["works"] = not any(S["wrong_noise_free"].values()) and S["rows_lost_tuning"] == 0 and not any(any(t["wrong"].values()) or t["rows_lost"] for t in S["tests"] if t["noise_scale"] == 1) and not any(S["wrong_tuning_with_noise"].values())
    sets.append(S)


# ------------------------------------------------------------------------------------------------ 2.3: stored state
def stage_numbers(b):
    """the stage's random numbers as stored; the same list must stand in every arm row of a group"""
    x = np.array([[r["stage_random"] for r in g] for g in b.groups], float)
    assert (x == x[:, :1]).all()
    return x[:, 0]


def where(mask, b):
    return [[b.groups[g][0]["group"], int(k)] for g, k in np.argwhere(mask)]


for name, arms in (("ACC-85", "ab"), ("ACC-40", "ab"), ("SER-85", "abc"), ("SER-40", "abc")):
    q3, fr_ps = name[:3], FR[name[4:]]
    ck = CLOCK["A85", fr_ps]
    outputs = OUT[q3]
    T = of(get("c2_tune_%s_*.json" % name), set=name, kind="tune", friction_ps=fr_ps, clock=ck)
    free, noisy, q = tuning(T, list(arms), TW, outputs, name)
    fr = q[J]["fr"]
    S = dict(name=name, arm="A85", friction_ps=fr_ps, clock=ck, law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=free.groups[0][i]["W_over_W0"]) for i, a in enumerate(arms)], **head(q),
             speed_noise_free=free.speed, density_min_noise_free=free.density, speed_tuning_with_noise=noisy.speed, density_min_tuning_with_noise=noisy.density, rows_lost_tuning=free.lost_rows + noisy.lost_rows, tests=[], tests_without_noise=[])
    X = of(get("c2_%s_*.json" % name), set=name, friction_ps=fr_ps, clock=ck)
    X0 = of(get("c2_loop_%s_*.json" % name), set=name, friction_ps=fr_ps, clock=ck)
    kinds = [("toggle", X), ("hold", X), ("hold_96", X), ("toggle", X0), ("hold", X0)] if q3 == "ACC" else [("words", X), ("words", X0)]
    for kind, src in kinds:
        for sc in (0, 1, 2):
            for ss in (0, 1):
                rr = of(src, kind=kind, noise_scale=sc, s_stage=ss)
                if not rr:
                    continue
                b = Batch(rr, list(arms), TW)
                N = stage_numbers(b)
                t, v, L, use = test_batch(b, fr, outputs, kind, sc, ss, extra=N, tag=name + ("" if src is X else " loop file"))
                H = b.held
                every = b.may[:, :, J]
                if q3 == "ACC":
                    dec = (L == 1).astype(int)
                    want = H[:, 0] ^ H[:, 1]                                  # from the bits really held
                    start = H[:, 0, 0]
                    ideal = np.zeros_like(H[:, 0])
                    ideal[:, 0] = start
                    for k in range(1, b.n_slot):
                        ideal[:, k] = ideal[:, k - 1] ^ H[:, 1, k - 1]
                    ideal_next = ideal ^ H[:, 1]
                    bad = dec != want
                    off = dec != ideal_next
                    last = np.zeros_like(use)
                    last[:, -1] = True
                    first = np.zeros_like(use)
                    first[:, 0] = True
                    t.update(updates=int(use.sum()), wrong_updates=int((bad & use).sum()), slot_0=dict(updates=int((every & first).sum()), wrong=int((bad & every & first).sum())), last_slot_decided_not_written=dict(updates=int((use & last).sum()), wrong=int((bad & use & last).sum())),
                             reads_against_ideal_sequence=dict(reads=int(use.sum()), wrong=int((off & use).sum())), rows_with_an_error=int(((bad & every).any(1) | (off & every).any(1)).sum()), register_differs_from_ideal=int((H[:, 0] != ideal).sum()),
                             starts_with_a_1=int((start == 1).sum()), where_wrong=where(bad & every, b))
                else:
                    s_, c_ = ((L == 1) | (L == 3)).astype(int), (L >= 2).astype(int)
                    a_, b_, h_ = H[:, 0], H[:, 1], H[:, 2]
                    s_held, c_held = a_ ^ b_ ^ h_, ((a_ + b_ + h_) >= 2).astype(int)
                    s_ex, c_ex = np.zeros_like(a_), np.zeros_like(a_)
                    for first in (1, 9):
                        for g in range(len(b.groups)):
                            total = sum(int(a_[g, first + i]) << i for i in range(8)) + sum(int(b_[g, first + i]) << i for i in range(8))
                            carry = 0
                            for i in range(8):
                                s_ex[g, first + i] = (total >> i) & 1
                                carry = (int(a_[g, first + i]) + int(b_[g, first + i]) + carry) >> 1
                                c_ex[g, first + i] = carry
                            assert carry == total >> 8
                    word_bad = np.stack([((s_ != s_ex)[:, f:f + 8].any(1) | (c_ != c_ex)[:, f + 7]) for f in (1, 9)], 1)
                    word_bad_held = np.stack([((s_ != s_held)[:, f:f + 8].any(1) | (c_ != c_held)[:, f + 7]) for f in (1, 9)], 1)
                    word_all = np.stack([use[:, f:f + 8].all(1) for f in (1, 9)], 1)
                    wr = np.zeros(17, bool)
                    wr[[1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15]] = True
                    t.update(sum_bits=int(use.sum()), wrong_sum_bits=int((s_ != s_held)[use].sum()), wrong_sum_bits_against_the_exact_sum=int((s_ != s_ex)[use].sum()), carries_decided=int(use.sum()), carries_written=int((use & wr[None]).sum()), wrong_carries=int((c_ != c_held)[use].sum()), wrong_carries_written=int((c_ != c_held)[use & wr[None]].sum()),
                             wrong_carries_against_the_exact_sum=int((c_ != c_ex)[use].sum()), words=int(word_all.sum()), wrong_words=int((word_bad & word_all).sum()), wrong_words_against_the_bits_held=int((word_bad_held & word_all).sum()), rows_with_an_error=int(((s_ != s_held) | (c_ != c_held))[:, 1:].any(1).sum()),
                             slot_0_level_wrong=int((L != b.level)[:, 0].sum()), where_wrong=where(((s_ != s_held) | (c_ != c_held)) & use, b))
                (S["tests"] if sc else S["tests_without_noise"]).append(t)
    er = (lambda t: t["wrong_updates"] + t["slot_0"]["wrong"] + t["reads_against_ideal_sequence"]["wrong"] + t["rows_lost"]) if q3 == "ACC" else (lambda t: t["wrong_sum_bits"] + t["wrong_carries"] + t["wrong_words"] + t["rows_lost"])
    S["works"] = not any(S["wrong_noise_free"].values()) and S["rows_lost_tuning"] == 0 and not any(S["wrong_tuning_with_noise"].values()) and not any(er(t) for t in S["tests"] if t["noise_scale"] == 1) and not any(er(t) for t in S["tests_without_noise"])
    sets.append(S)

json.dump(dict(sets=sets, files={k: v["sha256"] for k, v in FILES.items()}, twins=dict(rows=len(free_rows), keys=len(TW.d), met_again=TW.n, largest_difference=TW.worst)), open(os.path.join(R.HERE, "part_ladder.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
np.savez_compressed(os.path.join(R.HERE, "part_ladder_slots.npz"), **slots_out)

# ------------------------------------------------------------------------------------------------ print
f = lambda x, p="%.4f": "-" if x is None else " ".join(p % v for v in x) if isinstance(x, (list, tuple)) else p % x
for s in sets:
    print("\n%s  arm %s  %.2f ps  clock %.3f   works %s   lost tuning rows %d" % (s["name"], s["arm"], s["friction_ps"], s["clock"], s["works"], s["rows_lost_tuning"]))
    for c in s.get("clocks", [s]):
        print("  clock %.3f theta %.1f | c %s | m %s | spread %.6f | F %s | inside %s | free u %.4f h %.4f | wrong free %s level %d; noisy tuning %s level %d lowest %.3f" % (c["clock"], c["theta_deg"], f(c["thresholds"]), f(c["margins"], "%.5f"), c["spread"], f(c["F"], "%.2f"), c["occurred_levels_inside_bounds"], c["speed_noise_free"], c["density_min_noise_free"], c["wrong_noise_free"], c["wrong_level_noise_free"], c["wrong_tuning_with_noise"], c["wrong_level_tuning_with_noise"], c["lowest_right_tuning"]))
        print("     levels seen %s | rule 1.1 %s" % (" ".join("%d:%d" % (o["level"], o["slots"]) for o in c["levels_noise_free"]), None if c["rule_1_1"] is None else "theta %.1f m %s" % (c["rule_1_1"]["theta_deg"], f(c["rule_1_1"]["margins"], "%.5f"))))
        for o in c["other_read_ends"]:
            print("     read end %.3f theta %.1f m %s spread %.6f F_min %.2f" % (o["read_end"], o["theta_deg"], f(o["margins"], "%.5f"), o["spread"], o["F_min"]))
    for t in s["tests"] + s.get("tests_without_noise", []):
        x = {k: v for k, v in t.items() if k in ("wrong_AND", "wrong_OR", "slots_AND", "slots_OR", "first_slots_after_a_change", "updates", "wrong_updates", "slot_0", "reads_against_ideal_sequence", "rows_with_an_error", "sum_bits", "wrong_sum_bits", "wrong_sum_bits_against_the_exact_sum", "carries_decided", "carries_written", "wrong_carries", "wrong_carries_against_the_exact_sum", "words", "wrong_words", "where_wrong")}
        print("  %-15s x%s s %s groups %d read %d/%d lost %d | wrong level %d %s | lowest %s | spread %s F %s | u %.3f h %.3f | no twin %d %s" % (t["kind"], t["noise_scale"], t["s_stage"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["wrong_level"], t["wrong"], f(t["lowest_right"], "%.4f"), f(t["spread"], "%.6f"), f(t["F"], "%.2f") if t["noise_scale"] else "-", t["speed_with_noise"], t["density_min_with_noise"], t["slots_without_a_twin"], x if x else ""))
    if "part_VI_read" in s:
        print("  round 2 against round 3, noise-free:", s["round_2_against_round_3_noise_free"])
        for p in s["part_VI_read"]:
            print("  Part VI's read at %.3f:" % p["read_end"], " | ".join("%s F %s wrong %s" % (n, "/".join("%.2f" % p[n][o]["F"] for o in ("SUM", "CARRY", "OR")), "/".join("%d" % p[n][o]["wrong"] for o in ("SUM", "CARRY", "OR"))) for n in ("tuning", "test_scale_1", "test_scale_2")))
print("\n", time.strftime("%Y-%m-%d %H:%M:%S"), "part_ladder.json written, SHA-256", R.sha(os.path.join(R.HERE, "part_ladder.json")))
