# -*- coding: utf-8 -*-
"""Stored state (plan 3, 2.3, with A1, A2, A6): the accumulator ACC (a <- a XOR b) and the serial adder SER with a carry register, closed by an ideal stage.  Written 24 December 2026.
usage (tune, test, run, twin: only through common\\with_gpu.py)
  c2_loop.py tune <set> ...      8 groups without noise and the same 8 at scale 1, random bits, no loop -> c2_rows\\c2_tune_<set>.json, then the frozen cut c2_cut_<set>.json (axis, thresholds, margins by the single-arm rule at 42.864; spread)
  c2_loop.py test <set> ...      the test of the loop -> c2_loop_test_<set>.json; ends with code 1 if it fails, so that nothing after it runs
  c2_loop.py run <set> ...       the loop rows -> c2_rows\\c2_loop_<set>.json; ACC also the hold of 96 slots -> c2_rows\\c2_loop96_<set>.json; refuses to run without a passed test
  c2_loop.py twin <set> ...      the same levels without noise and without the loop (every different row of levels once) -> c2_rows\\c2_twin_<set>.json (and c2_twin96_<set>.json): v without noise for spread, F and lowest right
  c2_loop.py all <set> ...       the four of them one after the other
  c2_loop.py count               reads the row files alone, writes c2_loops.json, prints the counts
Sets: ACC-85, ACC-40, SER-85, SER-40.

The stage.  At the stop after the read end of slot k (loop4.run_loop) it has y of every arm at 42.864: v = Re(sum of y exp(-i theta)); decision value d = v + s_stage x spread x n, n a Gaussian number of the group's own generator; level = number of thresholds below d.
  ACC: arms a (register), b (input).  The stage writes a[k+1] = 1 if the level is 1, else 0.  Slot 0: a = start value, b = 0, not counted; slots 1 ... 24: b = Part V's sequence (toggle) or 0 (hold).  Long hold: 97 slots.
  SER: arms a, b (words, lowest bit first, slots 1-8 and 9-16), c (carry).  The stage writes c[k+1] = 1 if the level is 2 or 3, else 0; but c = 0 in the slots 1 and 9 whatever it decided.  Slot 0: a = b = c = 0, not counted.
Until the stage writes it, the level of a register slot is 0.5; after a run no 0.5 may be left (checked)."""
import json
import os
import sys

import numpy as np

import cell4 as M
import ladder4 as L
from arms4 import ARM, FR
from c2_common import CLOCK, HERE, NSLOT, RE, READ, READS, ROWS, check_new, frozen, load, now, num, row_seed, rows_of, set_seed, sha, store, write
from loop4 import run_loop

SEQ = [0, 0, 1, 0, 1, 1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 0, 0, 1, 0]       # Part V, Appendix A.9
assert "".join(map(str, SEQ)) == json.load(open(os.path.join(HERE, "..", "common", "plan3_values.json"), encoding="utf-8"))["amendments"]["A6_loops"]["ACC"]["b_sequence_found_by_design_in_Part_V_A9"]
SETS = {"ACC-85": ("ACC", "0.85"), "ACC-40": ("ACC", "0.40"), "SER-85": ("SER", "0.85"), "SER-40": ("SER", "0.40")}
ARMS = dict(ACC="ab", SER="abc"); REG = dict(ACC=0, SER=2); NG = 8
CASE = {"tune": 0, ("toggle", 0): 1, ("toggle", 1): 2, ("hold", 0): 3, ("hold", 1): 4, ("hold_96", 1): 5, ("words", 0): 1, ("words", 1): 2}
OUT = dict(ACC=L.HALF, SER=L.THREE); ARMA = ARM["A85"]


# ------------------------------------------------------------------ tuning rows and the frozen cut (as part 1's rows4.one_cut)
def arm_row(S, a, bits, scale, seed, **lab):
    kind, fr = SETS[S]
    return dict(ARMA.row(CLOCK[("A85", fr)], lam=[float(x) for x in bits], fr=fr, noise=scale, seed=seed), set=S, arm=ARMS[kind][a], arm_number=a, W_over_W0=1.0, friction_ps=FR[fr]["ps"], clock=CLOCK[("A85", fr)], noise_scale=scale, **lab)


def tune_rows(S):
    kind, fr = SETS[S]; n = len(ARMS[kind]); out = []
    for scale in (0, 1):
        for g in range(NG):
            b = np.random.default_rng(set_seed(kind, fr, 0, 0, g)).integers(0, 2, (n, NSLOT))
            out += [arm_row(S, a, b[a], scale, row_seed(kind, fr, 0, 1, g, a) if scale else 0, tag="%s_tune_%s_g%d_%s" % (S, "n1" if scale else "nf", g, ARMS[kind][a]), kind="tune", group=g) for a in range(n)]
    return out


def tune(S):
    import card4
    name = "c2_tune_" + S
    if not os.path.exists(os.path.join(ROWS, name + ".json")):
        rows = tune_rows(S); check_new(rows); job = M.Job(ARMA.cell(), rows, "G", nslots=NSLOT); store(name, "tuning rows of the set %s (no loop), first code, round 3" % S, ARMA, job, card4.run(job, two=False))
    freeze(S)


def one_cut(S, e):
    d, y = rows_of("c2_tune_" + S); kind, fr = SETS[S]; n = len(ARMS[kind]); R = d["rows"]; sel = lambda s: [i for i, r in enumerate(R) if r["noise_scale"] == s]; nf, t = sel(0), sel(1); assert not any(d["lost"][i] for i in nf) and [(R[i]["group"], R[i]["arm_number"]) for i in nf] == [(R[i]["group"], R[i]["arm_number"]) for i in t] == [(g, a) for g in range(NG) for a in range(n)]
    lev = np.array([R[i]["levels"] for i in nf]); assert (lev == np.array([R[i]["levels"] for i in t])).all() and set(np.unique(lev)) == {0, 1}; b = lev.astype(int).reshape(NG, n, NSLOT)[:, :, 1:]; Y, Yn = (y[k, e].reshape(NG, n, NSLOT)[:, :, 1:] for k in (nf, t)); cut = L.rule_A2(Y, b, n); true = b.sum(1); Z0 = L.total(Y)
    r0 = L.tally(cut, Z0, true); occ = L.occurred(r0["v"], true, n); r = L.tally(cut, L.total(np.nan_to_num(Yn)), true, np.isfinite(Yn).all(1), Z0); x = L.rule_11(Z0, true, n); fl = lambda a: [float(v) for v in a]
    return dict(read_end=READS[e], theta_deg=cut["theta"], thresholds=fl(cut["c"]), margins=fl(cut["m"]), smallest_margin=float(cut["m"].min()), single_arm=dict(cut["single"], slots_bit0=cut["slots"][0], slots_bit1=cut["slots"][1]), level_bounds=[dict(level=j, L=float(cut["L"][j]), U=float(cut["U"][j])) for j in range(n + 1)], levels_noise_free=occ, occurred_levels_inside_bounds=L.inside(occ, cut),
                rule_1_1=dict(theta_deg=x["theta"], thresholds=fl(x["c"]), margins=fl(x["m"])) if x else None, spread=r["spread"], mean_shift=r["mean_shift"], F=r["F"], F_min=min(r["F"]), wrong_noise_free=dict(r0["wrong"], level=r0["wrong_level"]), slots_noise_free=r0["slots"], wrong_tuning=dict(r["wrong"], level=r["wrong_level"]), slots_tuning=r["slots"], rows_lost_tuning=sum(d["lost"][i] for i in t),
                speed_noise_free=max(d["umax"][i] for i in nf), density_min_noise_free=min(d["hmin"][i] for i in nf), speed_with_noise=max(d["umax"][i] for i in t), density_min_with_noise=min(d["hmin"][i] for i in t))


def freeze(S):
    f = os.path.join(HERE, "c2_cut_%s.json" % S); d = json.loads(json.dumps(dict(set=S, arms=len(ARMS[SETS[S][0]]), clock=CLOCK[("A85", SETS[S][1])], tuning_rows_sha256=sha(os.path.join(ROWS, "c2_tune_%s.json" % S)), ends=[one_cut(S, e) for e in range(3)])))
    if os.path.exists(f):
        old = load(f); old.pop("frozen_at"); assert old == d, "the cut is there with other numbers"; print("c2_cut_%s.json is there with the same numbers" % S)
    else:
        write(f, dict(d, frozen_at=now()), 1); frozen("c2_cut_%s.json" % S, "axis, thresholds, margins, spread of %s" % S)
    x = d["ends"][RE]; print("%s: theta %.1f, thresholds %s, margins %s, spread %.5f, F %s; inside the bounds %s; wrong without noise %s of %d, at scale 1 %s of %d; speed %.4f, density %.4f" % (S, x["theta_deg"], np.round(x["thresholds"], 5), np.round(x["margins"], 5), x["spread"], np.round(x["F"], 2), x["occurred_levels_inside_bounds"], x["wrong_noise_free"], x["slots_noise_free"], x["wrong_tuning"], x["slots_tuning"], x["speed_noise_free"], x["density_min_noise_free"]), flush=True)


def cut_of(S):
    return load(HERE, "c2_cut_%s.json" % S)["ends"][RE]


# ------------------------------------------------------------------ groups of the loop
def make_group(S, kind, scale, s_stage, g, nslots, start=None, words=None, part=None, case=None):
    """one group: what its arms carry, the stage's random numbers (unit normal), its seeds"""
    k, fr = SETS[S]; part = part or k; case = CASE[(kind, s_stage)] if case is None else case; rng = np.random.default_rng(set_seed(part, fr, case, scale, g)); n = len(ARMS[k]); lev = np.zeros((n, nslots))
    if k == "ACC":
        lev[0, 0] = start; lev[0, 1:] = 0.5
        if kind == "toggle":
            lev[1, 1:] = SEQ
    else:
        w = rng.integers(0, 2, (2, 2, 8)) if words is None else np.array(words)       # [word][operand a, b][bit, lowest first]
        lev[0, 1:9], lev[0, 9:17], lev[1, 1:9], lev[1, 9:17] = w[0, 0], w[1, 0], w[0, 1], w[1, 1]; lev[2, 1:] = 0.5; words = w.tolist()
    return dict(kind=kind, noise_scale=scale, s_stage=s_stage, number=g, start=start, words=words, lev=lev, normal=rng.standard_normal(nslots), seeds=[row_seed(part, fr, case, scale, g, a) if scale else 0 for a in range(n)])


def groups_of(S, long=False):
    k, fr = SETS[S]
    if long:
        return [make_group(S, "hold_96", z, 1, g, 97, start=1 - g % 2) for z in (1, 2) for g in range(4)]
    if k == "ACC":                                                    # half of the rows start with a = 1 (even numbers, as in Part V)
        out = [make_group(S, kind, 0, 0, g, 25, start=1 - g % 2) for kind in ("toggle", "hold") for g in range(2)]
        return out + [make_group(S, kind, z, s, g, 25, start=1 - g % 2) for z in (1, 2) for s in (0, 1) for kind, m in (("toggle", 32), ("hold", 16)) for g in range(m)]
    return [make_group(S, "words", 0, 0, g, 17) for g in range(8)] + [make_group(S, "words", z, s, g, 17) for z in (1, 2) for s in (0, 1) for g in range(64)]


def loop_rows(S, G):
    k = SETS[S][0]; out = []
    for i, g in enumerate(G):
        for a, name in enumerate(ARMS[k]):
            out.append(arm_row(S, a, g["lev"][a], g["noise_scale"], g["seeds"][a], tag="%s_%s_n%d_s%d_g%d_%s" % (S, g["kind"], g["noise_scale"], g["s_stage"], g["number"], name), kind=g["kind"], group=i, s_stage=g["s_stage"], level_set_by="stage" if a == REG[k] else "input"))
    return out


class Stage:
    """decide(k, y) of loop4.run_loop for all groups of a job"""

    def __init__(self, S, G, nslots):
        self.k = SETS[S][0]; c = cut_of(S); self.rot = L.rot(c["theta_deg"]); self.c = np.array(c["thresholds"]); self.spread = c["spread"]; self.n = len(ARMS[self.k]); self.ns = nslots; self.G = len(G)
        self.add = np.array([g["s_stage"] * self.spread * np.asarray(g["normal"]) + np.asarray(g.get("forced", np.zeros(nslots))) for g in G]); self.v = np.full((self.G, nslots), np.nan); self.level = np.full((self.G, nslots), -1); self.written = np.full((self.G, nslots), -1)

    def __call__(self, k, y):
        v = np.real(y.reshape(self.G, self.n).sum(1) * self.rot); lev = L.decode(v + self.add[:, k], self.c); self.v[:, k], self.level[:, k] = v, lev
        if k + 1 >= self.ns:
            return None
        w = (lev == 1) if self.k == "ACC" else (lev >= 2) & (k + 1 not in (1, 9)); self.written[:, k] = w; lam = np.full(self.G * self.n, np.nan); lam[REG[self.k]::self.n] = w; return lam

    def groups(self, G):
        """per group: what the stage saw and did, slot by slot (null: nothing)"""
        return [dict(group=i, kind=g["kind"], noise_scale=g["noise_scale"], s_stage=g["s_stage"], number=g["number"], start=g["start"], words=g["words"], v=[None if not np.isfinite(x) else float(x) for x in self.v[i]], stage_number=[float(x) for x in self.add[i]], stage_unit_normal=[float(x) for x in g["normal"]], decoded_level=[int(x) for x in self.level[i]], written_for_next_slot=[int(x) if x >= 0 else None for x in self.written[i]]) for i, g in enumerate(G)]


def logic(S, g):
    """the levels that the group must get if every decision without noise is right; 'forced' adds whole levels in named slots (test only)"""
    k = SETS[S][0]; lev = np.array(g["lev"], float); ns = lev.shape[1]; jump = g.get("jump", {})
    for s in range(ns - 1):
        t = int(lev[:, s].sum()) + jump.get(s, 0); lev[REG[k], s + 1] = (t == 1) if k == "ACC" else (t >= 2) and s + 1 not in (1, 9)
    return lev


def test(S):
    """loop rows against rows without the loop that are given their bits beforehand: without noise and s_stage = 0; the same with a made-up wrong decision; the same with noise in the arms and in the stage"""
    import card4
    f = os.path.join(HERE, "c2_loop_test_%s.json" % S)
    if os.path.exists(f):
        print(os.path.basename(f), "is there already"); assert load(f)["passed"]; return
    k = SETS[S][0]; ns = 25 if k == "ACC" else 17; gap = float(np.mean(np.diff(cut_of(S)["thresholds"]))); mk = lambda kind, z, s, no, **kw: make_group(S, kind, z, s, no, ns, part="test", case=list(SETS).index(S), **kw); zero = [[[0] * 8] * 2] * 2; full = [[[1] * 8, [1] + [0] * 7]] * 2
    if k == "ACC":
        G = [mk("toggle", 0, 0, 0, start=1), mk("toggle", 0, 0, 1, start=0), mk("hold", 0, 0, 2, start=1), mk("hold", 0, 0, 3, start=0), mk("hold", 0, 0, 4, start=0), mk("toggle", 0, 0, 5, start=1)] + [mk("toggle", 1, 1, 6 + i, start=i % 2) for i in range(3)] + [mk("toggle", 2, 1, 9, start=1)]; jumps = {4: {5: 1}, 5: {11: 1}}
    else:
        G = [mk("words", 0, 0, i) for i in range(3)] + [mk("words", 0, 0, 3, words=full), mk("words", 0, 0, 4, words=zero), mk("words", 0, 0, 5, words=zero)] + [mk("words", 1, 1, 6 + i) for i in range(3)] + [mk("words", 2, 1, 9)]; jumps = {4: {3: 1}, 5: {3: 2}}
    for i, j in jumps.items():
        G[i]["jump"] = j; G[i]["forced"] = np.zeros(ns)
        for s, x in j.items():
            G[i]["forced"][s] = x * gap
    want = [logic(S, g) for g in G]; st = Stage(S, G, ns); rows = loop_rows(S, G); r0 = [dict(r) for r in rows]; job = M.Job(ARMA.cell(), rows, "G", nslots=ns); r1 = run_loop(lambda j, **kw: card4.run(j, two=False, **kw), job, st)
    got = np.array([r["lam"] for r in job.rows]).reshape(len(G), -1, ns); pre = [dict(r, lam=[float(x) for x in want[i // len(ARMS[k])][i % len(ARMS[k])]]) for i, r in enumerate(r0)]; r2 = card4.run(M.Job(ARMA.cell(), pre, "G", nslots=ns), two=False); d = np.abs(r1["Z"] - r2["Z"]).max((1, 2)).reshape(len(G), -1).max(1); same = [bool((got[i] == want[i]).all()) for i in range(len(G))]
    v_end = np.real(r1["Z"][:, RE].reshape(len(G), -1, ns).sum(1) * st.rot); out = []
    for i, g in enumerate(G):
        e = dict(kind=g["kind"], noise_scale=g["noise_scale"], s_stage=g["s_stage"], start=g["start"], words=g["words"], made_up_level_added_in_slot=g.get("jump"), levels_as_known_beforehand=same[i], largest_difference_of_the_outputs=float(d[i]), v_in_the_loop_against_v_after_the_run=float(np.abs(st.v[i] - v_end[i]).max()), register=[int(x) for x in got[i][REG[k]]], decoded=[int(x) for x in st.level[i]]); out.append(e); print(json.dumps({q: e[q] for q in list(e)[:8] if q != "words"}), "register", "".join(map(str, e["register"])), flush=True)
    ok = all(same) and float(d.max()) == 0.0 and all(e["v_in_the_loop_against_v_after_the_run"] < 1e-14 for e in out) and not (r1["dead"].any() or r2["dead"].any())
    write(f, dict(set=S, what="loop rows against rows without the loop that are given the same bits beforehand (bits from the logic alone)", rows=out, largest_difference_of_the_outputs=float(d.max()), of_the_state=float(np.abs(r1["state"] - r2["state"]).max()), passed=ok, time=now()), 1); print("%s: test of the loop %s; largest difference of an output %.1e, of the end state %.1e" % (S, "PASSED" if ok else "FAILED", d.max(), np.abs(r1["state"] - r2["state"]).max()), flush=True)
    if not ok:
        sys.exit(1)


def run(S):
    import card4
    assert load(HERE, "c2_loop_test_%s.json" % S)["passed"]
    for long in ((False, True) if SETS[S][0] == "ACC" else (False,)):
        name = "c2_loop%s_%s" % ("96" if long else "", S)
        if os.path.exists(os.path.join(ROWS, name + ".json")):
            print(name, "is there already"); continue
        G = groups_of(S, long); ns = G[0]["lev"].shape[1]; rows = loop_rows(S, G); check_new(rows); st = Stage(S, G, ns); job = M.Job(ARMA.cell(), rows, "G", nslots=ns); r = run_loop(lambda j, **kw: card4.run(j, two=False, **kw), job, st)
        lost = np.repeat(r["dead"].reshape(len(G), -1).any(1), len(ARMS[SETS[S][0]])); lam = np.array([x["lam"] for x in job.rows]); assert set(np.unique(lam[~lost])) <= {0.0, 1.0}, "a register slot was never written"
        store(name, "loop rows of the set %s, first code, round 3" % S, ARMA, job, r, ("s_stage", "level_set_by"), dict(set=S, stage=dict(theta_deg=cut_of(S)["theta_deg"], thresholds=cut_of(S)["thresholds"], spread_of_the_tuning_rows=cut_of(S)["spread"], read_end=READ), cut_sha256=sha(os.path.join(HERE, "c2_cut_%s.json" % S))), st.groups(G))


def twin(S):
    """every different row of levels of the loop rows once more, without noise and without the loop"""
    import card4
    for end in (("", "96") if SETS[S][0] == "ACC" else ("",)):
        name = "c2_twin%s_%s" % (end, S)
        if os.path.exists(os.path.join(ROWS, name + ".json")):
            print(name, "is there already"); continue
        d = load(ROWS, "c2_loop%s_%s.json" % (end, S)); lev = sorted({tuple(r["levels"]) for r in d["rows"]}); rows = [arm_row(S, 0, x, 0, 0, tag="%s_twin%s_%d" % (S, end, i), kind="twin", group=i) for i, x in enumerate(lev)]; job = M.Job(ARMA.cell(), rows, "G", nslots=len(lev[0])); store(name, "every different row of levels of c2_loop%s_%s.json, without noise and without the loop" % (end, S), ARMA, job, card4.run(job, two=False), (), dict(set=S))


# ------------------------------------------------------------------ counting (row files and the frozen cut)
def read_loop(S, end=""):
    d, y = rows_of("c2_loop%s_%s" % (end, S)); k = SETS[S][0]; n = len(ARMS[k]); R = d["rows"]; G = d["groups"]; ns = d["job"]["slots"]; assert [(r["group"], r["arm_number"]) for r in R] == [(g, a) for g in range(len(G)) for a in range(n)] and [g["group"] for g in G] == list(range(len(G)))
    t, yt = rows_of("c2_twin%s_%s" % (end, S)) if os.path.exists(os.path.join(ROWS, "c2_twin%s_%s.json" % (end, S))) else (None, None); lev = np.array([r["levels"] for r in R]); out = dict(G=G, Y=y.reshape(len(G), n, 3, ns), lev=lev.reshape(len(G), n, ns), u=np.array(d["umax"]).reshape(len(G), n), h=np.array(d["hmin"]).reshape(len(G), n), lost=np.array(d["lost"]).reshape(len(G), n), tags=[r["tag"] for r in R])
    if t:
        at = {tuple(r["levels"]): i for i, r in enumerate(t["rows"])}; out["Y0"] = yt[[at[tuple(x)] for x in lev]].reshape(len(G), n, 3, ns)
    return out


def score(S, D, kind, scale, s_stage):
    """one test: the groups of a kind, a noise scale and an s_stage"""
    k, fr = SETS[S]; c = cut_of(S); C, m = np.array(c["thresholds"]), np.array(c["margins"]); sel = [i for i, g in enumerate(D["G"]) if (g["kind"], g["noise_scale"], g["s_stage"]) == (kind, scale, s_stage)]
    if not sel:
        return None
    G = [D["G"][i] for i in sel]; lev = np.round(D["lev"][sel]).astype(int); y = D["Y"][sel][:, :, RE]; ok = np.isfinite(y).all(1); ns = lev.shape[2]; v = np.real(np.nan_to_num(y).sum(1) * L.rot(c["theta_deg"])); add = np.array([g["stage_number"] for g in G]); dv = v + add; got = L.decode(dv, C); true = lev.sum(1); cnt = ok.copy(); cnt[:, 0] = False
    stored = np.array([g["decoded_level"] for g in G]); wr = np.array([[-1 if x is None else x for x in g["written_for_next_slot"]] for g in G]); vs = np.array([[np.nan if x is None else x for x in g["v"]] for g in G]); reg = lev[:, REG[k]]; same = bool((got == stored)[ok].all()); followed = bool((wr[:, :-1] == reg[:, 1:])[ok[:, :-1]].all())
    bad = cnt & (got != true); right = cnt & (got == true); dd = np.abs(dv[..., None] - C); near = dd.argmin(-1); low = np.take_along_axis(dd, near[..., None], -1)[..., 0] / m[near]
    e = dict(kind=kind, noise_scale=scale, s_stage=s_stage, groups=len(G), slots_planned=int(cnt.size - len(G)), slots_read=int(cnt.sum()), rows_lost=int(D["lost"][sel].sum()), slots_lost=int(cnt.size - len(G) - cnt.sum()), wrong_level=int(bad.sum()), wrong={q: int(((f(got) != f(true)) & cnt).sum()) for q, f in OUT[k].items()}, lowest_right=float(low[right].min()), speed_with_noise=float(D["u"][sel].max()), density_min_with_noise=float(D["h"][sel].min()),
             slots_per_level=np.bincount(true[cnt], minlength=len(C) + 1).tolist(), decisions_as_stored=same, levels_written_as_decided=followed, largest_difference_of_v_stored_and_v_from_y=float(np.abs(vs - v)[ok].max()), stage_number_rms=float(np.sqrt(np.mean(add[cnt] ** 2))))
    if "Y0" in D:
        v0 = np.real(D["Y0"][sel][:, :, RE].sum(1) * L.rot(c["theta_deg"])); sp = float(np.sqrt(np.mean((v - v0)[cnt] ** 2))); sd = float(np.sqrt(np.mean((dv - v0)[cnt] ** 2))); e.update(spread=sp if scale else 0.0, F=[float(x / sp) for x in m] if scale else None, F_min=float(m.min() / sp) if scale else None, spread_with_the_stage=sd if scale else 0.0, F_min_with_the_stage=float(m.min() / sd) if scale else None, mean_shift=float((v - v0)[cnt].mean()))
    if k == "ACC":
        a, b = lev[:, 0], lev[:, 1]; s = (got == 1).astype(int); start = np.array([g["start"] for g in G]); ideal = np.zeros((len(G), ns + 1), int); ideal[:, 0] = start
        for q in range(ns):
            ideal[:, q + 1] = ideal[:, q] ^ b[:, q]
        assert (a[:, 0] == start).all() and (b[:, 0] == 0).all() and all((b[i, 1:] == (SEQ if kind == "toggle" else 0)).all() for i in range(len(G)))
        wu = cnt & (s != (a ^ b)); rd = cnt & (s != ideal[:, 1:]); rg = cnt & (a != ideal[:, :-1])
        e.update(updates=int(cnt.sum()), wrong_updates=int(wu.sum()), updates_written_from_counted_slots=int(cnt[:, :-1].sum()), wrong_updates_written_from_counted_slots=int(wu[:, :-1].sum()), first_writes=int(ok[:, 0].sum()), wrong_first_writes=int((ok[:, 0] & (s[:, 0] != start)).sum()), reads_against_ideal_sequence=dict(reads=int(cnt.sum()), wrong=int(rd.sum())), register_against_ideal_sequence=dict(slots=int(cnt.sum()), wrong=int(rg.sum())), rows_with_an_error=int((rd | rg).any(1).sum()), rows_starting_with_a_1=int(start.sum()),
                 wrong_update_slots=[[sel[i], int(q), int(true[i, q]), int(got[i, q])] for i, q in np.argwhere(wu)])
    else:
        s = ((got == 1) | (got == 3)).astype(int); ca = (got >= 2).astype(int); si, co = np.zeros((len(G), ns), int), np.zeros((len(G), ns), int)
        for i, g in enumerate(G):
            for w in (0, 1):
                A, B = g["words"][w]; q = slice(1 + 8 * w, 9 + 8 * w); assert (lev[i, 0, q] == A).all() and (lev[i, 1, q] == B).all(); tot = sum(z << j for j, z in enumerate(A)) + sum(z << j for j, z in enumerate(B)); si[i, q] = [(tot >> j) & 1 for j in range(8)]; car = 0; cs = []
                for p, z in zip(A, B):
                    car = int(p + z + car >= 2); cs.append(car)
                assert cs[-1] == tot >> 8; co[i, q] = cs
        assert (lev[:, :, 0] == 0).all() and (lev[:, 2][:, [1, 9]] == 0).all(); ws, wc = cnt & (s != si), cnt & (ca != co); word = lambda x: x[:, 1:].reshape(len(G), 2, 8); last = word(wc)[:, :, 7]; ww = word(ws).any(2) | last; full = word(cnt).all(2); wrt = np.ones((len(G), ns), bool); wrt[:, [0, 8, 16]] = False
        e.update(sum_bits=int(cnt.sum()), wrong_sum_bits=int(ws.sum()), carries_decided=int(cnt.sum()), carries_written=int((cnt & wrt).sum()), wrong_carries=int(wc.sum()), wrong_carries_written=int((wc & wrt).sum()), words=int(full.sum()), wrong_words=int((ww & full).sum()), wrong_sum_bits_against_the_held_bits=int((cnt & (s != true % 2)).sum()), wrong_carries_against_the_held_bits=int((cnt & (ca != (true >= 2))).sum()), sums_with_a_last_carry=int(co[:, [8, 16]].sum()), carries_that_are_1=int(co.sum()))
    return e


def full(S):
    k, fr = SETS[S]; z = load(HERE, "c2_cut_%s.json" % S); x = z["ends"][RE]; T = []
    if os.path.exists(os.path.join(ROWS, "c2_loop_%s.json" % S)):
        D = read_loop(S); T += [score(S, D, kind, n, s) for n, s in ((0, 0), (1, 0), (1, 1), (2, 0), (2, 1)) for kind in (("toggle", "hold") if k == "ACC" else ("words",))]
    if os.path.exists(os.path.join(ROWS, "c2_loop96_%s.json" % S)):
        D = read_loop(S, "96"); T += [score(S, D, "hold_96", n, 1) for n in (1, 2)]
    T = [t for t in T if t]; bad = lambda t: t["rows_lost"] + sum(t["wrong"].values()) + (t["wrong_updates"] + t["reads_against_ideal_sequence"]["wrong"] + t["wrong_first_writes"] if k == "ACC" else t["wrong_sum_bits"] + t["wrong_carries"] + t["wrong_words"]); good = lambda q: all(bad(t) == 0 for t in q) if q else None; base = not x["wrong_noise_free"]["level"]
    return dict(name=S, arm="A85", friction_ps=FR[fr]["ps"], clock=z["clock"], law="G", kappa=0.45, noise_sigma_nm=15, W_um=0.686, cells=214, loop="a <- SUM" if k == "ACC" else "c <- CARRY, 0 before each word", arms=[dict(name=a, W_over_W0=1.0) for a in ARMS[k]], **{q: x[q] for q in ("read_end", "theta_deg", "thresholds", "margins", "smallest_margin", "single_arm", "level_bounds", "levels_noise_free", "occurred_levels_inside_bounds", "rule_1_1", "spread", "F", "F_min", "wrong_noise_free", "slots_noise_free", "wrong_tuning", "slots_tuning", "rows_lost_tuning", "speed_noise_free", "density_min_noise_free", "speed_with_noise", "density_min_with_noise")},
                other_read_ends=[{q: z["ends"][e][q] for q in ("read_end", "theta_deg", "margins", "spread", "F_min")} for e in (0, 2)], frozen_at=z["frozen_at"], input_sequence="".join(map(str, SEQ)) if k == "ACC" else None, tests=T, works=bool(base and good([t for t in T if t["noise_scale"] <= 1])) if T else None, works_with_s_stage={str(s): bool(base and good([t for t in T if t["noise_scale"] == 1 and t["s_stage"] == s])) for s in (0, 1)} if T else None)


def count():
    out = [full(S) for S in SETS if os.path.exists(os.path.join(HERE, "c2_cut_%s.json" % S))]; out = json.loads(json.dumps(out)); json.dump(dict(sets=out, time=now()), open(os.path.join(HERE, "c2_loops.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
    for s in out:
        print("%s works %s %s; margins %s spread %.5f F %s" % (s["name"], s["works"], s["works_with_s_stage"], np.round(s["margins"], 4), s["spread"], np.round(s["F"], 2)))
        for t in s["tests"]:
            what = "updates %d wrong %d; first writes %d wrong %d; reads %s; register %s; rows with an error %d" % (t["updates"], t["wrong_updates"], t["first_writes"], t["wrong_first_writes"], t["reads_against_ideal_sequence"], t["register_against_ideal_sequence"], t["rows_with_an_error"]) if "updates" in t else "sum bits %d wrong %d; carries %d (written %d) wrong %d; words %d wrong %d" % (t["sum_bits"], t["wrong_sum_bits"], t["carries_decided"], t["carries_written"], t["wrong_carries"], t["words"], t["wrong_words"])
            print("   %-8s scale %d s_stage %d groups %d slots %d of %d lost %d | wrong level %d %s | %s | spread %s F %s with the stage %s lowest right %.3f; as stored %s, followed %s, v %.1e" % (t["kind"], t["noise_scale"], t["s_stage"], t["groups"], t["slots_read"], t["slots_planned"], t["rows_lost"], t["wrong_level"], t["wrong"], what, "%.5f" % t["spread"] if t.get("spread") else "-", "%.2f" % t["F_min"] if t.get("F_min") else "-", "%.2f" % t["F_min_with_the_stage"] if t.get("F_min_with_the_stage") else "-", t["lowest_right"], t["decisions_as_stored"], t["levels_written_as_decided"], t["largest_difference_of_v_stored_and_v_from_y"]))
    return out


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""; print("==== c2_loop", " ".join(sys.argv[1:]), now(), flush=True)
    if what == "count":
        count()
    elif what in ("tune", "test", "run", "twin", "all", "freeze"):
        for s_ in sys.argv[2:]:
            for w in (("tune", "test", "run", "twin") if what == "all" else (what,)):
                globals()[w](s_)
    else:
        sys.exit(__doc__)
