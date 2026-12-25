# -*- coding: utf-8 -*-
"""The tables of the analogue unit (plan 3, 2.4) and, from them, the axis, the zero, the gains and the thresholds of every case.  Written 24 December 2026.
usage (card: only through common\\with_gpu.py)
  c2_tables.py make        41 held levels x 3 widths x 2 friction times on arms A85, no noise, third slot, read end 42.864 -> c2_held_raw.json, c2_tables.json (the six tables, frozen: hash and time go into REPORT_C2.md at once)
  c2_tables.py strip       the same for arms A85S with the two widths of w = 0.7 -> c2_held_raw_strip.json, c2_tables_strip.json
  c2_tables.py zero        held rows at lambda = Lambda_i(x) for x = -1, -0.9 ... 1 of every table (and at lambda = 1/2) -> c2_held_x.json: a test of the inverse, and the measured v0
  c2_tables.py cases       (no card) c2_cases.json: theta, v0, G_A, G_B, v_unit, g_A, g_B and the thresholds of every case (frozen)
  c2_tables.py show        (no card) prints the tables and the cases
Any of the four card commands takes "cpu" as a second word: the same on the processor (sim4.py), written under names that end with _cpu and not frozen."""
import json
import math
import os
import sys

import numpy as np

import cell4 as M
from arms4 import ARM, FR
from c2_common import CLOCK, HERE, READS, RE, Table, WIDTHS, frozen, load, now, run_held, sha, tables, write

LAM = [k / 40 for k in range(41)]; XG = [k / 10 for k in range(-10, 11)]
SETS = dict(make=("A85", (1.0,) + WIDTHS["0.7"], ""), strip=("A85S", WIDTHS["0.7"], "_strip"))


def runner():
    if "cpu" in sys.argv[2:]:
        import sim4
        return sim4.run, "_cpu"
    import card4
    return (lambda job: card4.run(job, two=False)), ""


def make(what):
    run, tail = runner(); name, widths, end = SETS[what]; arm = ARM[name]; sp = [(f, w, l) for f in FR for w in widths for l in LAM]; y, r = run_held(run, arm, sp); raw = os.path.join(HERE, "c2_held_raw%s%s.json" % (end, tail))
    write(raw, dict(what="held levels, no noise, output of the third slot at the three read ends", arm=name, read_ends=READS, rows=[dict(friction_ps=FR[f]["ps"], clock=CLOCK[(name, f)], W_over_W0=w, lam=l, y=[[float(v.real), float(v.imag)] for v in y[k]], umax=float(r["umax"][k]), hmin=float(r["hmin"][k])) for k, (f, w, l) in enumerate(sp)], seconds=r["seconds"], time=now()), 1)
    out = []; n = len(LAM)
    for i in range(0, len(sp), n):
        f, w, _ = sp[i]; z = y[i:i + n, RE]; P0, P1 = z[0], z[-1]; th = np.angle(P1 - P0); m = abs(P1 - P0) / 2; q = (z - (P0 + P1) / 2) * np.exp(-1j * th) / m; d = np.diff(q.real)
        out.append(dict(arm="W%.4f" % w, geometry=name, W_over_W0=w, friction_ps=FR[f]["ps"], clock=CLOCK[(name, f)], g_c=arm.gc0 / w, P0=[float(P0.real), float(P0.imag)], P1=[float(P1.real), float(P1.imag)], theta_deg=float(np.degrees(th)), M=float(m), **{"lambda": LAM}, u=[float(v) for v in q.real], across=[float(v) for v in q.imag], y=[[float(v.real), float(v.imag)] for v in z], rising=bool((d > 0).all()), smallest_step_of_u=float(d.min()), largest_step_of_u=float(d.max()),
                        speed=float(r["umax"][i:i + n].max()), density_min=float(r["hmin"][i:i + n].min())))
        print("%s %.2f ps width %.4f: |P0| %.5f, |P1| %.5f, theta %.3f, M %.6f, u rises %s (steps %.5f to %.5f), largest across %.3f M; speed %.4f density %.4f" % (name, FR[f]["ps"], w, abs(P0), abs(P1), np.degrees(th), m, out[-1]["rising"], d.min(), d.max(), np.abs(q.imag).max(), out[-1]["speed"], out[-1]["density_min"]), flush=True)
    if not all(t["rising"] for t in out):
        sys.exit("u does not rise everywhere: no table frozen")
    t = "c2_tables%s%s.json" % (end, tail)
    write(os.path.join(HERE, t), dict(what="tables of plan 3, 2.4: u(lambda) = Re((y - (P0+P1)/2) exp(-i theta)) / M of held levels, no noise, third slot, read end 42.864", inverse="Lambda(x): monotone cubic interpolation (PCHIP) through the 41 points (u_k, lambda_k)", code="first", cells=arm.cell().N, read_end=READS[RE], raw_sha256=sha(raw), tables=out, time=now()), 1)
    if not tail:
        frozen(t, "the %d tables, arms %s" % (len(out), name))


def zero():
    """every table: held at Lambda(x) for the 21 values of x, and at lambda = 1/2"""
    run, tail = runner(); out = []
    for name, file in (("A85", "c2_tables%s.json" % tail), ("A85S", "c2_tables_strip%s.json" % tail)):
        if not os.path.exists(os.path.join(HERE, file)):
            continue
        T = tables(file); sp = []; lab = []
        for (ps, w), t in T.items():
            sp += [("%.2f" % ps, w, float(l)) for l in t.Lam(XG)] + [("%.2f" % ps, w, 0.5)]; lab += [(ps, w, x) for x in XG] + [(ps, w, None)]
        y, r = run_held(run, ARM[name], sp)
        for k, (ps, w, x) in enumerate(lab):
            t = T[(ps, w)]; u = float(t.u_of(y[k, RE])); out.append(dict(arm=name, friction_ps=ps, W_over_W0=w, x=x, lam=sp[k][2], y=[float(y[k, RE].real), float(y[k, RE].imag)], u=u, u_minus_x=None if x is None else u - x, lam_linear=None if x is None else float(t.Lam_linear(x))))
        for (ps, w), t in T.items():
            e = [o for o in out if (o["arm"], o["friction_ps"], o["W_over_W0"]) == (name, ps, w)]; print("%s %.2f ps width %.4f: held at Lambda(x), largest |u - x| %.1e; at x = 0 %+.1e; u at lambda 1/2 %+.5f; Lambda by straight lines differs by at most %.1e" % (name, ps, w, max(abs(o["u_minus_x"]) for o in e if o["x"] is not None), [o["u_minus_x"] for o in e if o["x"] == 0][0], [o["u"] for o in e if o["x"] is None][0], max(abs(o["lam"] - o["lam_linear"]) for o in e if o["x"] is not None)), flush=True)
    write(os.path.join(HERE, "c2_held_x%s.json" % tail), dict(what="held rows, no noise, third slot, read end 42.864, at lambda = Lambda(x) of the frozen tables; x null: lambda = 1/2 (all inputs at 0, uncorrected)", rows=out, time=now()), 1)


def one_case(T, H, name, fr, w, variant):
    """theta, zero, gains, thresholds of a pair of arms (plan 2.4, "Read of a set, and the gain of each input")"""
    ps = FR[fr]["ps"]; W = WIDTHS[w]; t = [T[(ps, x)] for x in W]; a = [math.sqrt(float(w)), math.sqrt(1 - float(w))]; th = float(np.angle(sum(x * (q.P1 - q.P0) for x, q in zip(W, t)))); x0 = 0 if variant == "corrected" else None
    y0 = [complex(*[o for o in H if (o["arm"], o["friction_ps"], o["W_over_W0"], o["x"]) == (name, ps, x, x0)][0]["y"]) for x in W]; v0 = float(np.real(sum(x * y for x, y in zip(W, y0)) * np.exp(-1j * th)))
    G = [x * q.M * math.cos(q.theta - th) / b for x, q, b in zip(W, t, a)]; unit = min(G); g = [unit / v if variant == "corrected" else 1.0 for v in G]; TT = (a[0] + a[1]) / 3
    return dict(arm=name, friction_ps=ps, clock=CLOCK[(name, fr)], w=float(w), variant=variant, widths=list(W), a=a, theta_deg=math.degrees(th), v0=v0, G=G, v_unit=unit, g=g, T=TT, thresholds=[v0 - TT * unit, v0 + TT * unit], middle_of_the_bits=float(np.real(sum(x * (q.P0 + q.P1) / 2 for x, q in zip(W, t)) * np.exp(-1j * th))))


def cases():
    H = load(HERE, "c2_held_x.json")["rows"]; out = []; q1 = []; T = {"A85": tables()}
    if os.path.exists(os.path.join(HERE, "c2_tables_strip.json")):
        T["A85S"] = tables("c2_tables_strip.json")
    for fr in FR:
        out += [one_case(T["A85"], H, "A85", fr, w, v) for w in ("0.7", "0.5") for v in ("corrected", "uncorrected")] + ([one_case(T["A85S"], H, "A85S", fr, "0.7", "corrected")] if "A85S" in T else [])
        t = T["A85"][(FR[fr]["ps"], 1.0)]; y0 = complex(*[o for o in H if (o["arm"], o["friction_ps"], o["W_over_W0"], o["x"]) == ("A85", FR[fr]["ps"], 1.0, 0)][0]["y"]); v0 = float(np.real(y0 * np.exp(-1j * t.theta))); r = [-2 / 3, -1 / 3, 0.0, 1 / 3, 2 / 3]
        q1.append(dict(arm="A85", friction_ps=FR[fr]["ps"], clock=CLOCK[("A85", fr)], theta_deg=math.degrees(t.theta), v0=v0, M=t.M, r=r, thresholds=[v0 + x * t.M for x in r], v0_in_u=float(t.u_of(y0))))
    write(os.path.join(HERE, "c2_cases.json"), dict(what="axis, measured zero, gains and thresholds of every case of plan 3, 2.4, from the frozen tables and the held rows at x = 0 (no row with noise used)", tables_sha256=sha(os.path.join(HERE, "c2_tables.json")), tables_strip_sha256=sha(os.path.join(HERE, "c2_tables_strip.json")) if "A85S" in T else None, held_x_sha256=sha(os.path.join(HERE, "c2_held_x.json")), pairs=out, Q1=q1, time=now()), 1)
    frozen("c2_cases.json", "axis, zero, gains, thresholds of every case")


def show():
    for n in ("c2_tables.json", "c2_tables_strip.json"):
        if os.path.exists(os.path.join(HERE, n)):
            for t in load(HERE, n)["tables"]:
                print(n, t["arm"], t["friction_ps"], "P0", np.round(t["P0"], 6), "P1", np.round(t["P1"], 6), "theta %.4f M %.6f" % (t["theta_deg"], t["M"])); print("   u:", " ".join("%+.4f" % v for v in t["u"]))
    if os.path.exists(os.path.join(HERE, "c2_cases.json")):
        for c in load(HERE, "c2_cases.json")["pairs"]:
            print("%-5s %.2f ps w %.1f %-11s theta %.4f v0 %+.6f G %.6f %.6f v_unit %.6f g %.5f %.5f T %.5f thresholds %+.6f %+.6f; middle of the bits %+.6f" % (c["arm"], c["friction_ps"], c["w"], c["variant"], c["theta_deg"], c["v0"], *c["G"], c["v_unit"], *c["g"], c["T"], *c["thresholds"], c["middle_of_the_bits"]))
        for c in load(HERE, "c2_cases.json")["Q1"]:
            print("Q1 %.2f ps theta %.4f v0 %+.6f (u %+.1e) M %.6f thresholds %s" % (c["friction_ps"], c["theta_deg"], c["v0"], c["v0_in_u"], c["M"], np.round(c["thresholds"], 6)))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    print("==== c2_tables", what, now(), flush=True)
    if what in ("make", "strip"):
        make(what)
    elif what in ("zero", "cases", "show"):
        globals()[what]()
    else:
        sys.exit(__doc__)
