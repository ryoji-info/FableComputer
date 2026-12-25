# -*- coding: utf-8 -*-
"""A made-up arm in place of the step program, to try the chain of this part's programs before any real run (no number from here is a result).  Written 24 December 2026.
run(job, two, after): dictionary with the keys of card4.run.  The output of a slot follows its level at once: y = P0 + (P1 - P0) s(lam) + across + noise of a given size along both quadratures.
All files go into c2_dry\\ (use(): sets the folders of c2_common and of the module that is tried)."""
import os

import numpy as np

import cell4 as M

HERE = M.HERE; DRY = os.path.join(HERE, "c2_dry")
SIGMA = 0.0060
POINTS = {"0.85": (0.6177 * np.exp(-1j * np.deg2rad(147.03)), 0.6826 * np.exp(-1j * np.deg2rad(90.58))), "0.40": (0.6301 * np.exp(-1j * np.deg2rad(146.66)), 0.6610 * np.exp(-1j * np.deg2rad(108.55)))}


def y_of(lam, fr, width, scale, seed, strip=False):
    P0, P1 = POINTS[fr]; f = (1 + 0.02 * (width - 1)) * (0.93 if strip else 1.0); s = lam ** 1.3 / (lam ** 1.3 + (1 - lam) ** 1.1); y = f * (P0 + (P1 - P0) * (s - 0.16j * 4 * lam * (1 - lam)))
    if scale:
        g = np.random.default_rng(int(seed)); y = y + scale * SIGMA / np.sqrt(width) * (g.standard_normal(y.shape) + 1j * g.standard_normal(y.shape))
    return y


def all_y(job):
    fr = ["0.85" if abs(t - M.TAU["85"]) < 1e-9 else "0.40" for t in job.tau]
    return np.array([y_of(np.array(r["lam"], float), f, r["W"] / 0.686, r["noise"], r["seed"], job.NY == 7) for r, f in zip(job.rows, fr)])


def run(job, two=False, after=None, lose=None):
    """after: called as card4 does after every chunk; here the reader is this module's own (see loop below)"""
    y = all_y(job); B = job.B; out = np.repeat(y[:, None], 5, 1); dead = np.zeros(B, bool); t = np.full(B, np.nan)
    if lose:                                                          # lose = {row: slot}: a row that is lost in the middle of a slot
        for b, k in lose.items():
            dead[b] = True; t[b] = job.Tset + k * M.SLOT + 10.0
    return dict(Z=out, S=out, umax=np.full(B, 0.35), hmin=np.full(B, 0.47), dead=dead, dead_t=t, seconds=0.0, state=y)


def run_loop(run_, job, decide, e=1, lose=None, **kw):
    """as loop4.run_loop: slot by slot, the level of slot k + 1 is written after the read of slot k"""
    seen = []
    for k in range(job.nslots):
        y = all_y(job)[:, k].copy()
        if lose:
            for b, s in lose.items():
                if k >= s:
                    y[b] = np.nan
        seen.append(y); lam = decide(k, y)
        if lam is not None and k + 1 < job.nslots:
            for b, x in enumerate(np.asarray(lam, float)):
                if np.isfinite(x):
                    r = job.rows[b]; r["lam"] = list(r["lam"]); r["lam"][k + 1] = float(x)
    r = run(job, lose=lose); r["read"] = np.array(seen); return r


def use(*modules):
    """point the folders of the modules at c2_dry"""
    os.makedirs(DRY, exist_ok=True)
    for m in modules:
        if hasattr(m, "HERE"):
            m.HERE = DRY
        if hasattr(m, "ROWS"):
            m.ROWS = os.path.join(DRY, "c2_rows")
    f = os.path.join(DRY, "REPORT_C2.md")
    if not os.path.exists(f):
        open(f, "w", encoding="utf-8").write("dry\n<!-- frozen files above -->\n")
