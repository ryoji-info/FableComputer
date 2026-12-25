# -*- coding: utf-8 -*-
"""Tests of what stage B adds to the kernel (b_tools.py): the two further forms of the source end, against the processor; runs cut into periods against one run.

usage:  b_test.py cpu                     the processor's side: b_raw\\btest_cpu.npz
        b_test.py card (with_gpu.py)      the card's side and the comparison: b_test.json"""
import json, os, sys, time

import numpy as np

from b_tools import C, Fade, HERE, Periods, RAWB

G_ = C.quarter(240, (109.967, 68.936, 109.967), stack=(2.0, 2.0, 2.0), k_edge=10); M_ = 1760; KEYS = ("yr", "yr_mean", "yl", "ar", "br", "al", "bl", "umax", "low", "charge")


def rows(law):
    """Part V's pump at two depths and two ends of the contact, two friction times, begun with a density wave"""
    return [C.row(dict(Ss=[0.0]), [("Ss", 2, p, 0.0), ("Sd", 2, p, 180.0)], "P", law=law, R=R, tau=C.TAUS[t], env=("on", "on")) for p, R, t in ((0.14, 0.0, "85"), (0.24, 0.0, "40"), (0.14, 57.2, "85"), (0.24, 150.0, "85"))]


def start(rows):
    s = C.Tables(G_, rows, M_).first(); s[:, 0, :240] += 0.02 * np.sin(0.5 * np.pi * G_.x / (240 * G_.dx)); return s


CASES = [(law, form) for law in "MG" for form in ("own", "control", "fade")]; KW = dict(own={}, control=dict(ctl=1), fade=dict(wid=0.01))


def cpu():
    out = {}
    for law, form in CASES:
        R = rows(law); s = start(R); e = Fade(G_, R, m=M_, wid=0.01, state=s) if form == "fade" else C.Cell3(G_, R, m=M_, branch="in" if form == "control" else None, state=s)
        o = e.run((2 * M_ // C.BLK - 0.5) * C.BLK * e.dt); C.log("%s %s: %d steps, %.0f s" % (law, form, o["nsteps"], o["seconds"]))
        for k in KEYS + ("state", "x0speed"):
            out["%s_%s_%s" % (law, form, k)] = o[k]
    np.savez(os.path.join(RAWB, "btest_cpu.npz"), **out)


def card():
    d = np.load(os.path.join(RAWB, "btest_cpu.npz")); T = []; print("| law | source end | largest difference card - processor over one carrier period: record; state at the end | one run of 4 half periods against 4 runs of one: record; state |\n|---|---|---|---|")
    for law, form in CASES:
        R = rows(law); s = start(R); k = Periods(G_, R, M_, state=s, **KW[form]); o = k.run(2); a = max(float(np.abs(o[q] - d["%s_%s_%s" % (law, form, q)]).max()) for q in KEYS); b = float(np.abs(k.get() - d["%s_%s_state" % (law, form)]).max())
        k.put(s); o4 = k.run(4); e4 = k.get(); k.put(s); P = [k.run(1) for _ in range(4)]; u = max(float(np.abs(np.concatenate([p[q] for p in P]) - o4[q]).max()) for q in KEYS); v = float(np.abs(k.get() - e4).max()); k.close()
        T.append(dict(law=law, form=form, record=a, state=b, cut_record=u, cut_state=v)); print("| %s | %s | %.1e; %.1e | %.1e; %.1e |" % (law, form, a, b, u, v), flush=True)
    ok = all(t["record"] < 1e-10 and t["state"] < 1e-10 and t["cut_record"] < 1e-10 and t["cut_state"] < 1e-10 for t in T); C.save(os.path.join(HERE, "b_test.json"), dict(rows=T, passed=ok, written=time.strftime("%Y-%m-%d %H:%M:%S"))); print("PASSED" if ok else "FAILED")


if __name__ == "__main__":
    dict(cpu=cpu, card=card)[sys.argv[1]]()
