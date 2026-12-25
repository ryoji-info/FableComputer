# -*- coding: utf-8 -*-
"""The ladder read of plan 3 (section 1.1 with the amendments A1 and A2), written from the plan's text.  Needs numpy only; it knows nothing of the cell or of the driver.  Written 24 December 2026.

An arm row is given by its output y (complex) in every slot at one read end, its bit in every slot and its width.  A group is one arm row for every arm of the set.
  Z[group, slot] = sum over the arms of w_i y_i,  w_i = W_i / W0;     v = Re(Z exp(-i theta));     slot 0 is the warm-up and is not counted.
  rule_A2    axis, thresholds and margins from the single arms (used for every count)
  rule_11    axis, thresholds and margins from the levels that occurred (reported beside)
  decode     level = number of thresholds below v
  tally      wrong levels, wrong outputs, spread, F, lowest right level of a set of groups"""
import numpy as np

THETA = np.arange(0.0, 360.0, 0.5)
_ROT = np.exp(-1j * np.deg2rad(THETA))

# the outputs of a set as functions of the level
HALF = {"SUM": lambda k: k == 1, "CARRY": lambda k: k == 2, "OR": lambda k: k >= 1}
THREE = {"MAJ": lambda k: k >= 2, "SUM": lambda k: (k == 1) | (k == 3), "CARRY": lambda k: k >= 2}
SEVEN = {"bit0": lambda k: (k & 1) == 1, "bit1": lambda k: (k >> 1 & 1) == 1, "bit2": lambda k: (k >> 2 & 1) == 1}
OUTPUTS = {2: HALF, 3: THREE, 7: SEVEN}


def rot(theta):
    return np.exp(-1j * np.deg2rad(theta))


def total(Y, w=None):
    """Z of the groups: Y[group, arm, slot], w[arm]"""
    Y = np.asarray(Y); return Y.sum(1) if w is None else np.einsum("gas,a->gs", Y, np.asarray(w, float))


def rule_A2(y, bit, n):
    """y, bit: every counted slot of every arm row of the noise-free tuning groups (any shape); n: number of (equal) arms of the set.
    theta: the first step of 0.5 degrees with the largest smallest margin"""
    y, bit = np.asarray(y).ravel(), np.asarray(bit).ravel(); assert np.isfinite(y).all() and set(np.unique(bit)) == {0, 1}
    p0, p1 = (np.real(np.outer(_ROT, y[bit == b])) for b in (0, 1)); a0n, a0x, a1n, a1x = p0.min(1), p0.max(1), p1.min(1), p1.max(1)
    j = np.arange(n + 1); L, U = (np.outer(a1, j) + np.outer(a0, n - j) for a1, a0 in ((a1n, a0n), (a1x, a0x)))
    m = (L[:, 1:] - U[:, :-1]) / 2; k = int(np.argmax(m.min(1)))
    return dict(theta=float(THETA[k]), c=(U[k, :-1] + L[k, 1:]) / 2, m=m[k].copy(), L=L[k].copy(), U=U[k].copy(), single=dict(a0_min=float(a0n[k]), a0_max=float(a0x[k]), a1_min=float(a1n[k]), a1_max=float(a1x[k])), slots=[int((bit == 0).sum()), int((bit == 1).sum())])


def rule_11(Z, true, n):
    """the rule of section 1.1 on the levels that occurred; None if one of the levels 0 ... n is missing"""
    Z, true = np.asarray(Z).ravel(), np.asarray(true).ravel()
    if set(np.unique(true)) != set(range(n + 1)):
        return None
    lo, hi = np.zeros((len(THETA), n + 1)), np.zeros((len(THETA), n + 1))
    for j in range(n + 1):
        p = np.real(np.outer(_ROT, Z[true == j])); lo[:, j], hi[:, j] = p.min(1), p.max(1)
    m = (lo[:, 1:] - hi[:, :-1]) / 2; k = int(np.argmax(m.min(1)))
    return dict(theta=float(THETA[k]), c=(lo[k, 1:] + hi[k, :-1]) / 2, m=m[k].copy())


def decode(v, c):
    """number of thresholds below v"""
    return (np.asarray(v)[..., None] > np.asarray(c)).sum(-1)


def occurred(v, true, n):
    """the levels that occurred: smallest and largest v, number of slots"""
    out = []
    for j in range(n + 1):
        x = v[true == j]; out.append(dict(level=j, v_min=float(x.min()) if len(x) else None, v_max=float(x.max()) if len(x) else None, slots=int(len(x))))
    return out


def inside(occ, cut, tol=1e-12):
    """test of A2: every level that occurred lies inside [L_j, U_j] (tol: rounding of the sums)"""
    return all(o["slots"] == 0 or (o["v_min"] >= cut["L"][o["level"]] - tol and o["v_max"] <= cut["U"][o["level"]] + tol) for o in occ)


def tally(cut, Z, true, ok=None, Z0=None, outputs=None):
    """Z, true, ok, Z0: [group, counted slot].  ok: every arm of the group was read there; Z0: the same slots without noise.  Slots that were not read are left out of every count."""
    Z, true = np.asarray(Z), np.asarray(true); ok = np.ones(Z.shape, bool) if ok is None else np.asarray(ok); outputs = outputs or OUTPUTS[len(cut["c"])]
    v = np.real(np.where(ok, Z, 0) * rot(cut["theta"])); got = decode(v, cut["c"]); c, m = np.asarray(cut["c"]), np.asarray(cut["m"]); bad = (got != true) & ok; right = (got == true) & ok
    d = np.abs(v[..., None] - c); near = d.argmin(-1); low = np.take_along_axis(d, near[..., None], -1)[..., 0] / m[near]
    out = dict(slots=int(ok.sum()), wrong_level=int(bad.sum()), wrong={k: int(((f(got) != f(true)) & ok).sum()) for k, f in outputs.items()}, lowest_right=float(low[right].min()) if right.any() else None, got=got, v=v, bad=bad)
    if Z0 is not None:
        v0 = np.real(np.asarray(Z0) * rot(cut["theta"])); e = (v - v0)[ok]; out["spread"] = float(np.sqrt(np.mean(e ** 2))); out["mean_shift"] = float(e.mean()); out["F"] = [float(x) for x in m / out["spread"]]; out["v0"] = v0
    return out


if __name__ == "__main__":                                           # the reader on made-up outputs with a known answer
    rng = np.random.default_rng(1); n = 3; P0, P1 = 0.6 * np.exp(0.3j), 0.65 * np.exp(1.3j); b = rng.integers(0, 2, (40, n, 16)); Y = np.where(b == 1, P1, P0); cut = rule_A2(Y, b, n); t = b.sum(1)
    d = abs(P1 - P0); print("constant outputs: theta %.1f (arg of P1 - P0 %.3f), margins %s (half of |P1 - P0| cos of the rest of the angle: %.6f)" % (cut["theta"], np.degrees(np.angle(P1 - P0)) % 360, cut["m"], d / 2 * np.cos(np.deg2rad(cut["theta"]) - np.angle(P1 - P0))))
    s = 0.02; N = s * (rng.standard_normal((40, n, 16)) + 1j * rng.standard_normal((40, n, 16))); r = tally(cut, total(Y + N), t, None, total(Y)); print("with noise of %.3f per arm and quadrature: spread %.4f (expected %.4f), wrong levels %d of %d, F %s; levels found %s" % (s, r["spread"], s * n ** 0.5, r["wrong_level"], r["slots"], np.round(r["F"], 2), np.bincount(r["got"].ravel())))
    x = rule_11(total(Y), t, n); print("rule of 1.1: theta %.1f, margins %s; same as rule A2 here: %s" % (x["theta"], x["m"], np.allclose(x["m"], cut["m"]) and x["theta"] == cut["theta"])); print("levels inside the bounds:", inside(occurred(np.real(total(Y) * rot(cut["theta"])), t, n), cut))
    z = total(Y).copy(); z[3, 5] += 10 * d * np.exp(1j * np.angle(P1 - P0)); r = tally(cut, z, t); print("one slot pushed far up: wrong levels %d, place %s, decoded %d, true %d" % (r["wrong_level"], np.argwhere(r["bad"]).tolist(), r["got"][3, 5], t[3, 5]))
