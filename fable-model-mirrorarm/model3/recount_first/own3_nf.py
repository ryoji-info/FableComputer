# -*- coding: utf-8 -*-
"""own3_nf.py - noise-free stored rows against my own program (own3.py): do the stored rows follow the plan's equations, also in what is new in
round 3 (width, levels between the bits, strip read, clock that ends before the arm's end)?

usage: own3_nf.py cases <A85|A85S> [cells] [npp]     stored rows of 5 slots, plan's values, and with one wrong value at a time"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own3 as O  # noqa: E402
import reader3 as R  # noqa: E402

FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
TAU = {0.85: 3.4359, 0.40: 1.6169}
NS = 5


def rows_of(arm, fr):
    """noise-free stored rows of this arm: (label, width, clock, levels of the first NS slots, stored y[read end][slot])"""
    ft = "85" if fr == 0.85 else "40"
    out = []
    if arm == "A85":
        d = R.Rows(os.path.join(FIRST, "rows", "tune_G3-%s.json" % ft))
        for k in d.find(noise_scale=0)[:4]:
            out.append((d.desc[k]["tag"], 1.0, d.desc[k]["clock"], d.desc[k]["levels"][:NS], d.y[k][:, :NS]))
        for f in ("c2_Q3_%s_w0.7_cor.json", "c2_Q3_%s_w0.5_cor.json"):
            d = R.Rows(os.path.join(FIRST, "c2_rows", f % ft))
            for k in d.find(noise_scale=0):
                out.append((d.desc[k]["tag"], d.desc[k]["W_over_W0"], d.desc[k]["clock"], d.desc[k]["levels"][:NS], d.y[k][:, :NS]))
    else:
        d = R.Rows(os.path.join(FIRST, "rows", "tune_HS-%s.json" % ft))
        for c in sorted({r["clock"] for r in d.desc}):
            for k in d.find(noise_scale=0, clock=c)[:3]:
                out.append((d.desc[k]["tag"], 1.0, c, d.desc[k]["levels"][:NS], d.y[k][:, :NS]))
        d = R.Rows(os.path.join(FIRST, "c2_rows", "c2_Q3S_%s_w0.7_cor.json" % ft))
        for k in d.find(noise_scale=0):
            out.append((d.desc[k]["tag"], d.desc[k]["W_over_W0"], d.desc[k]["clock"], d.desc[k]["levels"][:NS], d.y[k][:, :NS]))
    return out


def rows_for(sel, fr, **change):
    r = []
    for label, w, c, lam, _ in sel:
        q = dict(clock=c, tau=TAU[fr], gc=0.5279 / w, lam=lam, noise=0.0, W=0.686 * w, kappa=0.45)
        for k, v in change.items():
            q[k] = v(q, w) if callable(v) else v
        r.append(q)
    return r


def compare(Z, sel, end=1):
    """largest and rms difference over the slots 1 ... of one read end, in per cent of the size"""
    st = np.array([s[4] for s in sel])
    a, b = Z[:, end, 1:], st[:, end, 1:]
    d = np.abs(a - b) / np.abs(b).mean()
    return 100 * d.max(), 100 * np.sqrt((d ** 2).mean())


if __name__ == "__main__":
    arm = sys.argv[2]
    N = int(sys.argv[3]) if len(sys.argv) > 3 else 214
    npp = int(sys.argv[4]) if len(sys.argv) > 4 else 400
    strip = dict(strip=60.0, slit=10.0) if arm == "A85S" else {}
    res = []
    for fr in (0.85, 0.40):
        sel = rows_of(arm, fr)
        cases = [("as the plan says", {}, strip)]
        if N == 214:
            cases += [("other friction time", dict(tau=TAU[0.40 if fr == 0.85 else 0.85]), strip), ("clock 2 % larger", dict(clock=lambda q, w: 1.02 * q["clock"]), strip),
                      ("contact of the standard arm for every width", dict(gc=0.5279), strip), ("contact g_c the other way round (0.5279 W/W0)", dict(gc=lambda q, w: 0.5279 * w), strip),
                      ("levels taken as (x + 1)/2 instead of the table", None, strip)]
            if arm == "A85S":
                cases += [("clock ends 60 nm before the end", {}, dict(strip=60.0, slit=0.0)), ("clock ends 80 nm before the end", {}, dict(strip=60.0, slit=20.0)), ("mean over the last 50 nm", {}, dict(strip=60.0, slit=10.0, read_width=50.0)),
                          ("clock over the whole arm, wall read (A85)", {}, {}), ("wall read of the strip arm", {}, "wall")]
        for name, ch, st in cases:
            if ch is None:                                                                      # uncorrected levels for the analogue rows
                d = {r["tag"]: r for f in (["c2_Q3_%s_w0.7_cor.json", "c2_Q3_%s_w0.5_cor.json"] if arm == "A85" else ["c2_Q3S_%s_w0.7_cor.json"]) for r in R.Rows(os.path.join(FIRST, "c2_rows", f % ("85" if fr == 0.85 else "40"))).desc}
                sel2 = [(s[0], s[1], s[2], [(x + 1) / 2 for x in d[s[0]]["x_of_slot"][:NS]] if s[0] in d else s[3], s[4]) for s in sel]
                rr = rows_for(sel2, fr)
            else:
                rr = rows_for(sel, fr, **ch)
            r = O.run(rr, N=N, npp=npp, **(strip if st == "wall" else st))
            Z = r["wall"] if st == "wall" else r["Z"]
            m = [compare(Z, sel, e) for e in range(3)]
            res.append(dict(arm=arm, friction=fr, cells=N, case=name, largest=[x[0] for x in m], rms=[x[1] for x in m]))
            print("%-4s %.2f ps, %d cells, %2d rows of %d slots | %-52s | largest difference at 38.864 / 42.864 / 46.864: %6.2f %6.2f %6.2f %% ; rms %5.2f %5.2f %5.2f %% | %.0f s %s"
                  % (arm, fr, N, len(sel), NS, name, *[x[0] for x in m], *[x[1] for x in m], r["seconds"], time.strftime("%H:%M:%S")), flush=True)
            if name == "as the plan says":
                # the change that the width makes: mine against stored, for the held bits it is in the tables; here row by row the wave between arms of other widths
                np.savez(os.path.join(HERE, "own3_nf_%s_%s_%d.npz" % (arm, "85" if fr == 0.85 else "40", N)), Z=Z, stored=np.array([s[4] for s in sel]), width=np.array([s[1] for s in sel]), clock=np.array([s[2] for s in sel]),
                         lam=np.array([s[3] for s in sel]))
            json.dump(res, open(os.path.join(HERE, "own3_nf_%s_%d.json" % (arm, N)), "w"), indent=1)
