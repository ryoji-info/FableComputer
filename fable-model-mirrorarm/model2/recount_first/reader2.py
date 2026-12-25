# -*- coding: utf-8 -*-
"""reader2.py - my reader for half-adder rows, round 2 (recount of the first code).

Written on 24 December 2026 from two texts only:
  * Part VI, Appendix C, "The read rules", rules 1 to 9 (and Section 6.1 for the order of the input pairs,
    Section 6.2 for the words: spread, figure of merit F, lowest right level; Table 5's caption for sizes, angle, wave);
  * PLAN2.md, sections 1.5 (the output of a mirrored arm is the odd part of its two ends) and 1.6 (the rules).
Nothing is imported or copied from the driver (first\\*.py) or from the package's recount.

Words used here
  a, b      bits of the arms A and B in a slot; slot 0 warms up and is not counted, slots 1..16 are counted
  Z_A, Z_B  output phasors of the arms; Z_D = Z_A - Z_B, Z_P = Z_A + Z_B
  cal       axis (radian), threshold c, margin m of SUM, CARRY, OR at one read end, from the noise-free pair
  a slot is READ if in both arms the read period of that slot ended before the arm's row was lost
"""
import json
import math

import numpy as np

# Part VI, Section 6.1: "(a,b), slot 0 to 16"
PAIRS = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0),
         (1, 1), (1, 1), (0, 0)]
A_BITS = [p[0] for p in PAIRS]
B_BITS = [p[1] for p in PAIRS]
# Part VI, Section 6.2 / plan2_values.json
READ_ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]
SLOT = 58.58
OUT = ("SUM", "CARRY", "OR")

a16 = np.array(A_BITS[1:])
b16 = np.array(B_BITS[1:])
TRUTH = {"SUM": (a16 ^ b16).astype(bool), "CARRY": (a16 & b16).astype(bool), "OR": (a16 | b16).astype(bool)}


# ----------------------------------------------------------------------------------------------------------- files
def cplx(re, im):
    """nested lists with None -> complex array with nan"""
    f = lambda x: np.array([[[np.nan if v is None else v for v in s] for s in e] for e in x], dtype=float)
    return f(re) + 1j * f(im)


def load(path, key="Z"):
    """All rows of a file as a list of dicts: the row's description, Z[read end][slot], where it is valid, umax, hmin."""
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    job = d["job"]
    Z = cplx(d[key + "_re"], d[key + "_im"])
    n = len(job["rows"])
    assert Z.shape == (n, 5, 17), (path, Z.shape, n)
    out = []
    for k, r in enumerate(job["rows"]):
        lost, at = bool(d["lost"][k]), d["lost_at"][k]
        ends = np.array([[job["Tset"] + SLOT * s + e for s in range(17)] for e in READ_ENDS])
        before = np.ones((5, 17), bool) if not lost else (ends <= at)
        there = np.isfinite(Z[k])
        out.append(dict(desc=r, Z=Z[k], before=before, there=there, ok=before & there, umax=d["umax"][k], hmin=d["hmin"][k],
                        lost=lost, lost_at=at, index=k, file=path))
    return job, out


def pick(rows, **want):
    """rows whose description has these values"""
    res = []
    for r in rows:
        if all(r["desc"].get(k) == v for k, v in want.items()):
            res.append(r)
    return res


def pairs(rows):
    """[(row A, row B)] by the number of the pair; every pair must be complete"""
    A = {r["desc"]["pair"]: r for r in rows if r["desc"]["arm"] == "A"}
    B = {r["desc"]["pair"]: r for r in rows if r["desc"]["arm"] == "B"}
    assert len(A) + len(B) == len(rows), "a pair number is used twice"
    assert sorted(A) == sorted(B), "a pair is not complete"
    return [(A[k], B[k]) for k in sorted(A)]


# ------------------------------------------------------------------------------------------- Appendix C, rules 2 to 5
def scan(zp, high):
    """rules 4 and 5: axis in steps of 0.5 degrees with the largest gap between the smallest v of the slots `high`
    and the largest v of all other slots; returns axis, threshold, margin"""
    best = None
    for k in range(720):
        th = math.radians(0.5 * k)
        v = (zp * np.exp(-1j * th)).real
        lo, hi = v[high].min(), v[~high].max()
        if best is None or lo - hi > best[0]:
            best = (lo - hi, th, 0.5 * (lo + hi))
    return best[1], best[2], 0.5 * best[0]


def calibrate(za, zb):
    """noise-free pair at one read end, 16 counted slots -> axes, thresholds, margins"""
    zd, zp = za - zb, za + zb
    s10 = (a16 == 1) & (b16 == 0)
    th = float(np.angle(zd[s10].mean()))
    v = np.abs((zd * np.exp(-1j * th)).real)
    lo, hi = v[a16 != b16].min(), v[a16 == b16].max()
    cal = {"SUM": (th, 0.5 * (lo + hi), 0.5 * (lo - hi))}
    cal["CARRY"] = scan(zp, TRUTH["CARRY"])
    cal["OR"] = scan(zp, TRUTH["OR"])
    return {k: tuple(float(x) for x in t) for k, t in cal.items()}


def project(za, zb, cal):
    zd, zp = za - zb, za + zb
    return {"SUM": (zd * np.exp(-1j * cal["SUM"][0])).real, "CARRY": (zp * np.exp(-1j * cal["CARRY"][0])).real,
            "OR": (zp * np.exp(-1j * cal["OR"][0])).real}


def decide(v, cal):
    return {"SUM": np.abs(v["SUM"]) > cal["SUM"][1], "CARRY": v["CARRY"] > cal["CARRY"][1], "OR": v["OR"] > cal["OR"][1]}


# ---------------------------------------------------------------------------------------------------- rules 6 and 7
def noise_free(za, zb):
    """rule 6, with the sizes: everything of the noise-free pair at one read end (arrays of the 16 counted slots)"""
    cal = calibrate(za, zb)
    v0 = project(za, zb, cal)
    d = decide(v0, cal)
    wrong = {o: int((d[o] != TRUTH[o]).sum()) for o in OUT}
    z = np.concatenate([za, zb])
    bit = np.concatenate([a16, b16]).astype(bool)
    m0, m1 = z[~bit].mean(), z[bit].mean()
    sizes = dict(size0=float(np.abs(z[~bit]).mean()), size1=float(np.abs(z[bit]).mean()),
                 angle_deg=float(np.degrees(np.angle(m1 / m0))),
                 wave_unequal=float(np.abs((za - zb)[a16 != b16]).mean()),
                 distance_of_the_mean_phasors=float(abs(m1 - m0)),
                 largest_wave_for_equal_bits=float(np.abs((za - zb)[a16 == b16]).max()),
                 spread_of_the_slots_of_one_bit=float(max(np.abs(z[~bit] - m0).max(), np.abs(z[bit] - m1).max())))
    return dict(cal=cal, v0=v0, wrong=wrong, sizes=sizes)


def count(prs, j, cal, v0):
    """rule 7 for a list of pairs at the read end number j with frozen axes, thresholds and margins; v0 = noise-free v.
    Wrong outputs only over the slots that were read before a loss (PLAN2, 1.6)."""
    ZA = np.array([p[0]["Z"][j, 1:] for p in prs])
    ZB = np.array([p[1]["Z"][j, 1:] for p in prs])
    ok = np.array([p[0]["ok"][j, 1:] & p[1]["ok"][j, 1:] for p in prs])
    v = project(ZA, ZB, cal)
    dec = decide(v, cal)
    res = dict(pairs=len(prs), slots_planned=int(ok.size), slots_read=int(ok.sum()), slots_lost=int((~ok).sum()),
               rows_lost=int(sum(r["lost"] for p in prs for r in p)), wrong={}, lowest_right={}, spread={}, F={}, mean_shift={},
               wrong_slots=[])
    for o in OUT:
        th, c, m = cal[o]
        x = v[o]
        right = (dec[o] == TRUTH[o][None, :])
        bad = ok & ~right
        res["wrong"][o] = int(bad.sum())
        dist = np.abs((np.abs(x) if o == "SUM" else x) - c)
        good = ok & right
        res["lowest_right"][o] = float(dist[good].min() / m) if good.any() else None
        dv = (x - v0[o][None, :])[ok]
        s = float(np.sqrt(np.mean(dv ** 2))) if dv.size else None
        res["spread"][o] = s
        res["F"][o] = float(m / s) if s else None
        res["mean_shift"][o] = float(dv.mean()) if dv.size else None
        for i, k in zip(*np.nonzero(bad)):
            res["wrong_slots"].append([prs[i][0]["desc"]["pair"], int(k) + 1, o])
    um = [r["umax"] for p in prs for r in p]
    hm = [r["hmin"] for p in prs for r in p]
    res["speed_with_noise"] = max((float(x) for x in um if x is not None), default=None)
    res["density_min_with_noise"] = min((float(x) for x in hm if x is not None), default=None)
    kept = [r for p in prs for r in p if not r["lost"]]
    res["speed_with_noise_rows_not_lost"] = max((float(r["umax"]) for r in kept), default=None)
    res["density_min_with_noise_rows_not_lost"] = min((float(r["hmin"]) for r in kept), default=None)
    return res


# ------------------------------------------------------------------------------------------------------- rules 8 and 9
def tune(nf_pair, prs):
    """rule 8 for one clock: all five read ends, the chosen one, and the numbers of the clock"""
    A, B = nf_pair
    ends = []
    for j in range(5):
        nf = noise_free(A["Z"][j, 1:], B["Z"][j, 1:])
        c = count(prs, j, nf["cal"], nf["v0"])
        ends.append(dict(read_end=READ_ENDS[j], nf=nf, count=c))
    key = [min(e["count"]["F"]["SUM"], e["count"]["F"]["CARRY"]) for e in ends]
    j = int(np.argmax(key))
    return ends, j


def admissible(nf_pair, chosen, prs, speed=0.36, density=0.45):
    """PLAN2, 1.6: (i) no output wrong without noise, (ii) speed, (iii) density, both without noise, (iv) no tuning row lost"""
    um = max(float(r["umax"]) for r in nf_pair)
    hm = min(float(r["hmin"]) for r in nf_pair)
    why = []
    w = chosen["nf"]["wrong"]
    if any(w[o] > 0 or chosen["nf"]["cal"][o][2] <= 0 for o in OUT):
        why.append("an output is wrong without noise")
    if any(r["lost"] for r in nf_pair):
        why.append("a noise-free row was lost")
    if um > speed:
        why.append("speed without noise %.4f over %.2f" % (um, speed))
    if hm < density:
        why.append("density without noise %.4f under %.2f" % (hm, density))
    n = sum(r["lost"] for p in prs for r in p)
    if n:
        why.append("%d tuning rows with noise were lost" % n)
    return (not why), "; ".join(why), um, hm
