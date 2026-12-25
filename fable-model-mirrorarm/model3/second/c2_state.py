# -*- coding: utf-8 -*-
"""Stored state (PLAN3.md, 2.3 with amendments A1, A2, A6): the accumulator ACC and the serial adder SER, with the loop through an ideal stage.  Lane B, stage C part 2.

Steps on the card are run by c2_go.py:
    tunes                 tuning rows of the four sets (8 groups without noise, the same 8 with noise at scale 1; 17 slots; no loop) -> rows\\c2_tune_<set>_NN.json
    freeze                (no card) rows\\c2_choice_<set>.json: axis, thresholds, margins (single-arm rule), spread, F at the three read ends, before any loop row; refuses to change them
    looptest              noise off, s_stage = 0: loop rows against plain rows that are given the ideal bits beforehand -> rows\\c2_loop_<set>_NN.json, rows\\c2_plain_<set>_NN.json
    ACC-85 | ACC-40 | SER-85 | SER-40[:<scale>[:<s_stage>]]      the rows of the plan, one part per noise scale and s_stage; ACC-..:hold_96 the hold of 96 slots
    replay                loop rows with noise again as plain rows with the levels that the stage wrote (an additional test)
without the card:  c2_state.py check
Counting: c2_count.py.

The stage.  At the read end 42.864 of slot k: v[k] = Re( (sum of the arms' y) exp(-i theta) );  x = v[k] + r[k],  r[k] = s_stage x (spread of the set's tuning rows at noise scale 1) x (a standard normal number);
decoded level = number of thresholds below x.  ACC: writes 1 into a for slot k+1 if the level is 1, else 0.  SER: writes 1 into c if the level is at least 2, else 0; for the slots 1 and 9 it writes 0 whatever it decided.
A row that was lost gives no number; the stage then decides level 0 (its slots are not counted).
Stored with every arm row of a group, per slot: stage_v = v, stage_random = r, stage_level = decoded level, stage_written = level written for the next slot (null in the last slot).
Subagent "second, part 2" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import glob
import json
import os
import sys
import time

import numpy as np

import arms4 as A
import ladder as R
import read4 as Q

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "rows"); say = A.say
BSEQ = [int(c) for c in "001011000101001101000010"]                          # Part V, Appendix A.9
SETS = {"ACC-85": dict(S=6, friction=0.85, clock=0.185, arms=("a", "b"), written=0, rule="ACC"), "ACC-40": dict(S=7, friction=0.40, clock=0.255, arms=("a", "b"), written=0, rule="ACC"),
        "SER-85": dict(S=8, friction=0.85, clock=0.185, arms=("a", "b", "c"), written=2, rule="SER"), "SER-40": dict(S=9, friction=0.40, clock=0.255, arms=("a", "b", "c"), written=2, rule="SER")}
NTOGGLE, NHOLD, N96, NWORDS = 32, 16, 4, 64
mine = lambda step: step.split(":")[0] in SETS or step.split(":")[0] in ("tunes", "freeze", "looptest", "replay")


def seed(name, K, C, group, arm):
    return 7000000000 + 10000000 * SETS[name]["S"] + 1000000 * K + 100000 * C + 10 * group + arm


def K_of(kind, scale, s_stage):
    """K and C of the seed formula (notes.md)"""
    k = 1 + 2 * (scale - 1) + s_stage; return dict(toggle=(k, 0), hold=(k + 4, 0), words=(k, 0), hold_96=(9, scale - 1))[kind]


# ================================================================ stored rows
_F = {}
key = lambda r: tuple(r.get(k) for k in ("set", "kind", "noise_scale", "s_stage", "group", "arm"))


def stored():
    for f in sorted(glob.glob(os.path.join(OUT, "c2_*.json"))):
        b = os.path.basename(f)
        if f not in _F and b.split("_")[1] in ("tune", "loop", "plain", "replay") + tuple(SETS):
            _F[f] = {key(r): r for r in A.load(f)["rows"]}
    D = {}
    for f, x in _F.items():
        assert not set(D) & set(x), f; D.update(x)
    return D


def groups_of(D, name, kind, scale, s_stage, n):
    """[[row of each arm] per group], or None if a row is missing"""
    G = [[D.get((name, kind, scale, s_stage, g, a)) for a in SETS[name]["arms"]] for g in range(n)]; return None if any(r is None for g in G for r in g) else G


# ================================================================ tuning and frozen thresholds
def tune_rows(name):
    s = SETS[name]; out = []
    for sc in (0, 1):
        for g in range(8):
            for i, a in enumerate(s["arms"]):
                sd = seed(name, 0, 0, g, i); b = [int(x) for x in np.random.default_rng([sd, 3]).integers(0, 2, A.NSLOT)]; out.append(A.spec("A85", b, s["friction"], s["clock"], scale=sc, seed=sd if sc else None, set=name, kind="tune", s_stage=None, group=g, arm=a, arm_index=i, bits=b, bit_seed=sd))
    return out


def tuned(D, name):
    g0, g1 = groups_of(D, name, "tune", 0, None, 8), groups_of(D, name, "tune", 1, None, 8)
    if g0 is None or g1 is None:
        return None
    D0, D1 = Q.Data(g0), Q.Data(g1); assert np.array_equal(D0.B, D1.B); return D0, D1, Q.tune(D0, D1, np.arange(8))


def freeze():
    D = stored()
    for name, s in SETS.items():
        x = tuned(D, name); fn = os.path.join(OUT, "c2_choice_%s.json" % name)
        if x is None:
            say(name, "no tuning rows: not frozen"); continue
        now = json.loads(json.dumps(dict(set=name, what="ladder read: axis, thresholds and margins of the single-arm rule (amendment A2), spread and F, from the tuning rows, frozen before any loop row of the set was run; the read end 42.864 decides (A1); the spread at 42.864 scales the stage's random number (A6)", clock=s["clock"], read_ends=[x[2][e] for e in R.ENDS]), allow_nan=False))
        if os.path.exists(fn):
            old = json.load(open(fn)); assert {k: v for k, v in old.items() if k != "written"} == now, "the frozen choice of %s is another one" % name; say(name, "choice is frozen already and is the same; SHA-256", A.sha(fn)); continue
        assert not [k for k in D if k[0] == name and k[1] != "tune"], "loop rows of %s exist already" % name
        json.dump(dict(now, written=time.strftime("%Y-%m-%d %H:%M:%S")), open(fn, "w"), indent=1); m = now["read_ends"][1]; say("%s frozen: axis %.1f deg, thresholds %s, margins %s, spread %.5f, F %s; SHA-256 %s" % (name, m["theta_deg"], ["%.4f" % v for v in m["thresholds"]], ["%.4f" % v for v in m["margins"]], m["spread"], ["%.2f" % v for v in m["F"]], A.sha(fn)))


def frozen(name):
    """the frozen entry of the read end 42.864"""
    return [t for t in json.load(open(os.path.join(OUT, "c2_choice_%s.json" % name)))["read_ends"] if t["read_end"] == R.MAIN][0]


# ================================================================ groups of loop rows
def group(name, kind, scale, s_stage, g):
    """one group before the run: levels per arm (the written arm: slot 0 right, place holders after it), seeds, the ideal course"""
    s = SETS[name]; K, C = K_of(kind, scale or 1, s_stage); sd = [seed(name, K, C, g, i) for i in range(len(s["arms"]))]; q = dict(set=name, kind=kind, noise_scale=scale, s_stage=s_stage, group=g, seeds=sd, stage_seed=sd[0])
    if s["rule"] == "ACC":
        n = 97 if kind == "hold_96" else 25; a0 = 1 - g % 2; b = [0] + (BSEQ if kind == "toggle" else [0] * (n - 1)); a = [a0]
        for x in b[:-1]:
            a.append(a[-1] ^ x)
        q.update(nslot=n, lam=[[a0] + [0] * (n - 1), b], ideal=[a, b], start_a=a0)
    else:
        w = [[int(x) for x in np.random.default_rng([sd[i], 3]).integers(0, 2, 16)] for i in (0, 1)]; a, b = [0] + w[0], [0] + w[1]; c = [0]
        for k in range(16):
            c.append(0 if k in (0, 8) else int(a[k] + b[k] + c[k] >= 2))
        q.update(nslot=17, lam=[a, b, [0] * 17], ideal=[a, b, c])
    return q


def arm_rows(G, plain=False):
    """arm rows of these groups; plain: with the ideal levels in every slot, for rows without the loop"""
    out = []
    for q in G:
        s = SETS[q["set"]]
        for i, a in enumerate(s["arms"]):
            out.append(A.spec("A85", q["ideal" if plain else "lam"][i], s["friction"], s["clock"], scale=q["noise_scale"], seed=q["seeds"][i] if q["noise_scale"] else None, set=q["set"], kind=("plain_" if plain else "") + q["kind"], s_stage=q["s_stage"], group=q["group"], arm=a, arm_index=i, ideal_bits=q["ideal"][i], **({} if plain else dict(stage_seed=q["stage_seed"] if q["s_stage"] else None)), **({"start_a": q["start_a"]} if "start_a" in q else {})))
    return out


def run_loop(G):
    """runs the groups (all with the same number of slots) with the loop closed; returns the arm rows with the stage's record, and the facts of the run"""
    import loop4
    n = G[0]["nslot"]; assert all(q["nslot"] == n for q in G); X = arm_rows(G); at = np.cumsum([0] + [len(SETS[q["set"]]["arms"]) for q in G]); T = {q["set"]: frozen(q["set"]) for q in G}; N = np.array([np.random.default_rng([q["stage_seed"], 5]).standard_normal(n) * (q["s_stage"] * T[q["set"]]["spread"]) if q["s_stage"] else np.zeros(n) for q in G])
    rec = [dict(stage_v=[], stage_random=[], stage_level=[], stage_written=[]) for _ in G]

    def stage(s, Y):
        new = {}
        for j, q in enumerate(G):
            t = T[q["set"]]; v = float(R.turn(Y[at[j]:at[j + 1], 1].sum(), t["theta_deg"])); r = float(N[j, s]); x = v + r; lev = int(R.decode(np.array([x if np.isfinite(x) else -np.inf]), t["thresholds"])[0]); s_ = SETS[q["set"]]
            w = int(lev == 1) if s_["rule"] == "ACC" else (0 if s in (0, 8) else int(lev >= 2)); rec[j]["stage_v"].append(v if np.isfinite(v) else None); rec[j]["stage_random"].append(r); rec[j]["stage_level"].append(lev); rec[j]["stage_written"].append(w if s + 1 < n else None)
            if s + 1 < n:
                new[int(at[j]) + s_["written"]] = float(w)
        return new
    k = loop4.Loop(X, n); out = k.run(stage); info = [dict(k.info, m_needed=k.k.T.m_need)]; k.close()
    for j in range(len(G)):
        for i in range(at[j], at[j + 1]):
            out[i].update(rec[j]); out[i]["bits"] = [int(x) for x in out[i]["lam"]]
    say("   loop: %d groups, %d arm rows of %d slots, %.0f s, %d rows lost; largest speed %.4f, lowest density %.4f" % (len(G), len(X), n, info[0]["seconds"], sum(r["lost"] for r in out), max(r["umax"] for r in out), min(r["density_min"] for r in out))); return out, info


# ================================================================ steps
def by_set(rows, info, prefix):
    for name in dict.fromkeys(r["set"] for r in rows):
        A.store("rows", prefix + name, [r for r in rows if r["set"] == name], info)


def do_tunes():
    D = stored(); X = [r for n in SETS for r in tune_rows(n) if key(r) not in D]; r, info = A.run_rows(X); by_set(r, info, "c2_tune_")


def test_groups():
    return dict(ACC=[group(n, k, 0, 0, g) for n in ("ACC-85", "ACC-40") for k in ("toggle", "hold") for g in (0, 1)], SER=[group(n, "words", 0, 0, g) for n in ("SER-85", "SER-40") for g in range(4)])


def do_looptest(what):
    G = test_groups()[what]; n = G[0]["nslot"]; a, i1 = run_loop(G); b, i2 = A.run_rows(arm_rows(G, plain=True), nslot=n)
    for r in b:
        r["bits"] = [int(x) for x in r["lam"]]
    by_set(a, i1, "c2_loop_"); by_set(b, i2, "c2_plain_"); compare(what)


def compare(what):
    """loop rows against plain rows of the test, from the files"""
    D = stored(); worst = 0.0; bits = True; num = 0
    for q in test_groups()[what]:
        for a in SETS[q["set"]]["arms"]:
            x, y = D[q["set"], q["kind"], 0, 0, q["group"], a], D[q["set"], "plain_" + q["kind"], 0, 0, q["group"], a]; bits &= x["bits"] == y["bits"] == q["ideal"][SETS[q["set"]]["arms"].index(a)]; num += 1
            worst = max([worst] + [float(np.abs(x[k] - y[k]).max()) for k in ("y", "y_right", "y_left")] + [abs(x[k] - y[k]) for k in ("umax", "density_min")])
    ok = bits and worst < 1e-9; say("LOOP TEST %s: %d arm rows; the levels that the stage wrote are the ideal ones: %s; largest difference of an output, speed or density between loop and plain rows: %.1e: %s (limit 1e-9)" % (what, num, bits, worst, "PASSED" if ok else "FAILED")); return dict(what=what, arm_rows=num, levels_equal=bool(bits), largest_difference=worst, passed=bool(ok))


def plan_of(name):
    """[(label, groups)]: the parts of a set, in the order in which they are run"""
    if SETS[name]["rule"] == "ACC":
        return [("%d:%d" % (sc, st), [group(name, "toggle", sc, st, g) for g in range(NTOGGLE)] + [group(name, "hold", sc, st, g) for g in range(NHOLD)]) for sc in (1, 2) for st in (0, 1)] + [("hold_96", [group(name, "hold_96", 0, 0, g) for g in (0, 1)] + [group(name, "hold_96", sc, 1, g) for sc in (1, 2) for g in range(N96)])]
    return [("%d:%d" % (sc, st), [group(name, "words", sc, st, g) for g in range(NWORDS)]) for sc in (1, 2) for st in (0, 1)]


def replay_rows(D):
    """17 arm rows per set: the first loop groups with noise (scale 1, s_stage 1), with the levels that the stage wrote"""
    out = []
    for name in SETS:
        kind = "toggle" if SETS[name]["rule"] == "ACC" else "words"; n = 0
        for g in range(8 if kind == "toggle" else 5):
            for a in SETS[name]["arms"]:
                r = D.get((name, kind, 1, 1, g, a))
                if r is not None:
                    out.append(A.spec("A85", r["lam"], r["friction_ps"], r["clock"], scale=1, seed=r["seed"], set=name, kind="replay_" + kind, s_stage=1, group=g, arm=a, arm_index=r["arm_index"], bits=r["bits"])); n += 1
    return out


def do_replay(n):
    D = stored(); X = [r for r in replay_rows(D) if len(r["lam"]) == n]; r, info = A.run_rows(X, nslot=n); by_set(r, info, "c2_replay_"); compare_replay()


def compare_replay():
    D = stored(); worst = 0.0; n = 0
    for k, r in D.items():
        if k[1].startswith("replay_"):
            x = D[(k[0], k[1][7:]) + k[2:]]; n += 1; assert x["lam"] == r["lam"] and x["seed"] == r["seed"]; worst = max([worst] + [float(np.abs(x[q] - r[q]).max()) for q in ("y", "y_right", "y_left")] + [abs(x[q] - r[q]) for q in ("umax", "density_min")])
    say("REPLAY: %d loop rows with noise run again as plain rows with the levels that the stage wrote: largest difference %.1e: %s (limit 1e-9)" % (n, worst, "PASSED" if worst < 1e-9 else "FAILED")); return dict(arm_rows=n, largest_difference=worst, passed=bool(worst < 1e-9))


def parts(step):
    p = step.split(":"); D = stored(); have = lambda q: (q["set"], q["kind"], q["noise_scale"], q["s_stage"], q["group"], SETS[q["set"]]["arms"][0]) in D; missing = lambda G: [q for q in G if not have(q)]
    if step == "tunes":
        n = len([r for n in SETS for r in tune_rows(n) if key(r) not in D]); return [("tuning rows, %d" % n, A.seconds(n) + 4, do_tunes)] if n else []
    if step == "freeze":
        return [("freeze", 3.0, freeze)]
    if step == "looptest":
        out = []
        for w, G in test_groups().items():
            if missing(G):
                out.append(("loop test " + w, 2 * A.seconds(len(arm_rows(G)), G[0]["nslot"]) + 8, lambda w=w: do_looptest(w)))
        return out
    if step == "replay":
        X = [r for r in replay_rows(D) if key(r) not in D]; return [("replay, %d rows of %d slots" % (sum(len(r["lam"]) == n for r in X), n), A.seconds(sum(len(r["lam"]) == n for r in X), n) + 5, lambda n=n: do_replay(n)) for n in (25, 17) if any(len(r["lam"]) == n for r in X)]
    name = p[0]; assert os.path.exists(os.path.join(OUT, "c2_choice_%s.json" % name)), "no frozen choice for " + name; out = []

    def job(G):
        def f():
            r, info = run_loop(G); by_set(r, info, "c2_")
        return f
    for label, G in plan_of(name):
        if (len(p) == 1 or label.startswith(":".join(p[1:]))) and missing(G):
            G = missing(G); out.append(("%s %s, %d groups" % (name, label, len(G)), A.seconds(len(arm_rows(G)), G[0]["nslot"]) + 6, job(G)))
    return out


def check():
    sd = [r["seed"] for n in SETS for r in tune_rows(n) if r["seed"]]; tot = 2 * len(sd)
    for n in SETS:
        for label, G in plan_of(n):
            X = arm_rows(G); sd += [r["seed"] for r in X if r["seed"]]; tot += len(X); kinds = {}
            for q in G:
                kinds.setdefault((q["kind"], q["noise_scale"], q["s_stage"]), []).append(q)
            print(n, label, len(X), "arm rows;", "; ".join("%s scale %d s_stage %d: %d groups, start a = 1 in %s" % (*k, len(v), sum(q.get("start_a", 0) for q in v)) for k, v in kinds.items()))
            q = G[0]; print("     first group, ideal course:", ["".join(map(str, x)) for x in q["ideal"]])
    print("arm rows in all (tuning, loop)", tot, "; seeds", len(sd), "different", len(set(sd)), "from", min(sd), "to", max(sd))


if __name__ == "__main__":
    dict(check=check, freeze=freeze, compare=lambda: [compare(w) for w in ("ACC", "SER")] + [compare_replay()])[sys.argv[1]]()
