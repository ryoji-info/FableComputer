# -*- coding: utf-8 -*-
"""Counts of a set from its stored arm rows, with the ladder read (ladder.py; PLAN3.md 1.1, 2, amendments A1 and A2).

    D = Data(rows_by_group)          rows_by_group = [[row of arm 1, row of arm 2, ...], ...]; a row has y [slot][read end] (complex), bits, lost_at (None: not lost), umax, density_min, W_over_W0 (its weight in the read, 1.1; 1 if it is not there)
    T = tune(D0, D1, free)           axis, thresholds, margins, spread, F at the three read ends from the noise-free (D0) and the noisy (D1) tuning groups; free[g] = noise-free group with the bits of noisy group g
    t = test(D, T, outputs, ref)     counts of test groups with the frozen thresholds of T at the read end 42.864
OUTPUTS: name of an output -> function of the level and of the number of arms.
Subagent "second" of round 3, 24 December 2026 (Claude Opus 5.6)."""
import numpy as np

import ladder as R

E = {e: i for i, e in enumerate(R.ENDS)}
OUTPUTS = dict(SUM=lambda j: j % 2 == 1, CARRY=lambda j: j >= 2, OR=lambda j: j >= 1, MAJ=lambda j: j >= 2, bit0=lambda j: (j & 1) == 1, bit1=lambda j: (j >> 1 & 1) == 1, bit2=lambda j: (j >> 2 & 1) == 1)
num = lambda x: None if x is None or not np.isfinite(x) else float(x)
lst = lambda a: [num(x) for x in np.asarray(a, float)]


class Data:
    def __init__(self, groups, weights=None):
        self.rows = groups; self.G, self.n = len(groups), len(groups[0]); self.w = np.array([float(r.get("W_over_W0", 1.0)) for r in groups[0]]) if weights is None else np.asarray(weights, float); self.K = len(groups[0][0]["bits"])
        self.Y = np.array([[r["y"].T for r in g] for g in groups]); self.B = np.array([[r["bits"] for r in g] for g in groups])                    # Y[group][arm][read end][slot], B[group][arm][slot]
        la = np.array([[np.inf if r["lost_at"] is None else r["lost_at"] for r in g] for g in groups]); ends = np.arange(self.K)[None, :] * R.SLOT + np.array(R.ENDS)[:, None]                          # [read end][slot]
        self.ok = (ends[None] <= la.min(1)[:, None, None] - 0.05) & np.isfinite(self.Y).all(1); self.count = np.arange(self.K) >= 1                # [group][read end][slot]; slot 0 is not counted
        self.level = self.B.sum(1); self.Z = np.tensordot(self.w, np.nan_to_num(self.Y), (0, 1)); self.lost = [r for g in groups for r in g if r["lost_at"] is not None]
        self.umax, self.low = max(r["umax"] for g in groups for r in g), min(r["density_min"] for g in groups for r in g)

    def ok_(self, e):
        return self.ok[:, e] & self.count[None]


def tune(D0, D1, free):
    """thresholds of the single-arm rule and what belongs to it, at every read end"""
    n, c = D0.n, D0.count; out = {}; assert not D0.lost and np.all(D0.w == 1.0)
    for end, e in E.items():
        r = R.rule_A2(D0.Y[:, :, e][:, :, c], D0.B[:, :, c], n); v0 = R.turn(D0.Z[:, e], r["theta_deg"]); v1 = R.turn(D1.Z[:, e], r["theta_deg"]); ok1 = D1.ok_(e); s = R.spread(v1, v0[free], ok1); lev, v = D0.level[:, c], v0[:, c]; occ = []
        for j in range(n + 1):
            x = v[lev == j]; occ.append(dict(level=j, v_min=num(x.min()) if x.size else None, v_max=num(x.max()) if x.size else None, slots=int(x.size)))
        inside = all(o["slots"] == 0 or (o["v_min"] >= r["L"][o["level"]] - 1e-12 and o["v_max"] <= r["U"][o["level"]] + 1e-12) for o in occ); r11 = R.rule_11(D0.Z[:, e][:, c], lev, n); F = np.asarray(r["margins"]) / s; q = dict(ok=ok1)
        out[end] = dict(read_end=end, theta_deg=r["theta_deg"], thresholds=lst(r["thresholds"]), margins=lst(r["margins"]), single_arm=dict(zip(("a0_min", "a0_max", "a1_min", "a1_max"), r["single"])), level_bounds=[dict(level=j, L=num(r["L"][j]), U=num(r["U"][j])) for j in range(n + 1)],
                        levels_noise_free=occ, occurred_levels_inside_bounds=bool(inside), rule_1_1=None if r11 is None else dict(theta_deg=r11["theta_deg"], thresholds=lst(r11["thresholds"]), margins=lst(r11["margins"])), spread=s, F=lst(F), F_min=float(F.min()),
                        wrong_level_noise_free=int((R.decode(v, r["thresholds"]) != lev).sum()), wrong_level_tuning=int(((R.decode(v1, r["thresholds"]) != D1.level) & q["ok"]).sum()), slots_tuning=int(ok1.sum()),
                        lowest_right_tuning=num(R.lowest_right(v1, D1.level, r["thresholds"], r["margins"], ok1)))
    return out


def wrong_outputs(dec, lev, outputs, ok):
    return {o: int(((OUTPUTS[o](dec) != OUTPUTS[o](lev)) & ok).sum()) for o in outputs}


def test(D, T, outputs, v0=None, end=R.MAIN):
    """counts with frozen thresholds; v0: noise-free v of the same slots [group][slot] on the frozen axis (NaN: not known), for spread and F of these rows"""
    e = E[end]; t = T[end]; v = R.turn(D.Z[:, e], t["theta_deg"]); ok = D.ok_(e); dec = R.decode(v, t["thresholds"]); lev = D.level; bad = (dec != lev) & ok; planned = D.G * int(D.count.sum()); s = None
    if v0 is not None:
        k = ok & np.isfinite(v0); s = R.spread(v, np.nan_to_num(v0), k)
    F = None if not s else lst(np.asarray(t["margins"]) / s); th = np.asarray(t["thresholds"]); m = np.asarray(t["margins"]); wrong = []
    for g, k in zip(*np.where(bad)):
        a, b = sorted((int(lev[g, k]), int(dec[g, k]))); wrong.append(dict(group=int(g), slot=int(k), true_level=int(lev[g, k]), decoded_level=int(dec[g, k]), v=float(v[g, k]), thresholds_passed_wrongly=lst(th[a:b])))
    return dict(groups=D.G, slots_planned=planned, slots_read=int(ok.sum()), rows_lost=len(D.lost), slots_lost=planned - int(ok.sum()), wrong_level=int(bad.sum()), wrong=wrong_outputs(dec, lev, outputs, ok), lowest_right=num(R.lowest_right(v, lev, th, m, ok)),
                F=F, F_min=None if F is None else min(F), spread=s, speed_with_noise=D.umax, density_min_with_noise=D.low, wrong_slots=wrong, slots_per_level=[int(((lev == j) & ok).sum()) for j in range(D.n + 1)]), dict(v=v, dec=dec, ok=ok, bad=bad)
