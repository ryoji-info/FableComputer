# -*- coding: utf-8 -*-
"""TC1 = set C0 of PLAN3.md, 2.0: the ladder read on round 2's stored rows of A85-G-85 at 0.185 and A40-G-40 at 0.255 (tuning and test rows, noise scales 1 and 2), beside Part VI's read on the same rows
(numbers of round 2's result_second.json at its frozen read end 38.864, and the same rules worked out here again at 38.864 and at 42.864).   No card.
-> c0.json (the two SETs for result3_second.json) and logs\\tc1.md"""
import glob
import json
import os

import numpy as np

import ladder as R
import read4 as Q

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "model2", "second")
BITS = dict(A=[0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0], B=[0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0])
SETS = (("A85-G-85", 0.85, 0.185), ("A40-G-40", 0.40, 0.255)); OUT = ("SUM", "CARRY", "OR")


def rows(name, clock):
    """{(what, scale): [[row A, row B], ...]} in the form of read4.Data, from round 2's files"""
    d = {}
    for f in sorted(glob.glob(os.path.join(OLD, "rows", "*_%s_*.json" % name))):
        if os.path.basename(f).startswith(("tune_", "test_")):
            for r in json.load(open(f, encoding="utf-8"))["rows"]:
                if r["clock"] == clock and r["what"] in ("tune", "test"):
                    z = np.array(r["Z"], float)[:, :3]; d.setdefault((r["what"], r["scale"]), {}).setdefault(r["pair"], {})[r["arm"]] = dict(y=z[..., 0] + 1j * z[..., 1], bits=BITS[r["arm"]], lost_at=r["lost_at"], umax=r["umax"], density_min=r["density_min"], seed=r["seed"])
    return {k: [[p["A"], p["B"]] for _, p in sorted(v.items())] for k, v in d.items()}


# ---------------------------------------------------------------- Part VI's read (Appendix C, rules 1 to 9), written here again: difference and sum of the two arms as two ports
def part6(D0, e):
    y = D0.Y[0, :, e, 1:]; a, b = D0.B[0, 0, 1:], D0.B[0, 1, 1:]; d, s = y[0] - y[1], y[0] + y[1]; ne = a != b; th = np.degrees(np.angle(d[(a == 1) & (b == 0)].mean())); v = np.abs(R.turn(d, th)); one, zero = v[ne].min(), v[~ne].max(); ax = dict(SUM=(th, 0.5 * (one + zero), 0.5 * (one - zero)))
    for name, hi in (("CARRY", (a == 1) & (b == 1)), ("OR", (a == 1) | (b == 1))):
        best = None
        for t in R.THETA:
            v = R.turn(s, t); gap = v[hi].min() - v[~hi].max()
            if best is None or gap > 2 * best[2]:
                best = (t, 0.5 * (v[hi].min() + v[~hi].max()), 0.5 * gap)
        ax[name] = best
    return ax


def part6_count(ax, D0, D, e):
    y0, y = D0.Y[0, :, e, 1:], D.Y[:, :, e, 1:]; a, b = D.B[:, 0, 1:], D.B[:, 1, 1:]; ok = D.ok[:, e, 1:]; F, w, m = {}, {}, {}
    for o, (th, c, mm) in ax.items():
        sg = -1.0 if o == "SUM" else 1.0; v0, v = R.turn(y0[0] + sg * y0[1], th), R.turn(y[:, 0] + sg * y[:, 1], th); s = np.sqrt(np.mean((v - v0[None])[ok] ** 2)); F[o], m[o] = float(mm / s), float(mm); x = np.abs(v) if o == "SUM" else v
        w[o] = int((((x > c) != (dict(SUM=a != b, CARRY=(a & b) == 1, OR=(a | b) == 1)[o])) & ok).sum())
    return dict(F=F, wrong=w, margin=m)


def main():
    res = {s["name"]: s for s in json.load(open(os.path.join(OLD, "result_second.json"), encoding="utf-8"))["sets"]}; out = []; P = []; p = P.append
    p("| rows | read end | read | margin (SUM / CARRY / OR; ladder: level 1, level 2) | F on the tuning rows | F on the test rows, scale 1; scale 2 | wrong SUM / CARRY / OR, scale 1; scale 2 |\n|---|---|---|---|---|---|---|")
    for name, fr, clk in SETS:
        g = rows(name, clk); D0, D1 = Q.Data(g["tune", 0]), Q.Data(g["tune", 1]); free = np.zeros(D1.G, int); T = Q.tune(D0, D1, free); X = {s: Q.Data(g["test", s]) for s in (1, 2)}; m = T[R.MAIN]; old = res[name]; oc = [c for c in old["clocks"] if c["clock"] == clk][0]; ot = {t["noise_scale"]: t for t in old["tests"] if t["variant"] == "" and t["clock"] == clk}
        tests = []; more = {}
        for s, D in X.items():
            for e in R.ENDS:
                v0 = np.repeat(R.turn(D0.Z[:, Q.E[e]], T[e]["theta_deg"]), D.G, 0); t, _ = Q.test(D, T, OUT, v0, e); more[s, e] = t
            tests.append(dict(dict(kind="random", noise_scale=s, s_stage=None), **more[s, R.MAIN]))
        P6 = {e: part6(D0, Q.E[e]) for e in R.ENDS}; C6 = {(s, e): part6_count(P6[e], D0, X[s], Q.E[e]) for s in X for e in R.ENDS}; T6 = {e: part6_count(P6[e], D0, D1, Q.E[e]) for e in R.ENDS}
        tr = lambda d, f: " / ".join(f % d[o] for o in OUT)
        for e in R.ENDS:
            if e == oc["read_end"]:
                p("| %s at %.3f | %.3f | Part VI's, round 2's result file | %s | %s | %s; %s | %s; %s |" % (name, clk, e, tr(oc["margin"], "%.4f"), tr(oc["F"], "%.2f"), tr(ot[1]["F"], "%.2f"), tr(ot[2]["F"], "%.2f"), tr(ot[1]["wrong"], "%d"), tr(ot[2]["wrong"], "%d")))
            p("| | %.3f | Part VI's, worked out here | %s | %s | %s; %s | %s; %s |" % (e, tr(T6[e]["margin"], "%.4f"), tr(T6[e]["F"], "%.2f"), tr(C6[1, e]["F"], "%.2f"), tr(C6[2, e]["F"], "%.2f"), tr(C6[1, e]["wrong"], "%d"), tr(C6[2, e]["wrong"], "%d")))
            t = T[e]; p("| | %.3f%s | ladder, rule of A2 | %s | %s | %s; %s | %s; %s |" % (e, " (decides)" if e == R.MAIN else "", " / ".join("%.4f" % x for x in t["margins"]), " / ".join("%.2f" % x for x in t["F"]), " / ".join("%.2f" % x for x in more[1, e]["F"]), " / ".join("%.2f" % x for x in more[2, e]["F"]), tr(more[1, e]["wrong"], "%d"), tr(more[2, e]["wrong"], "%d")))
            p("| | %.3f | ladder, rule of 1.1 (levels that occurred) | %s | | | |" % (e, " / ".join("%.4f" % x for x in t["rule_1_1"]["margins"])))
        works = bool(m["wrong_level_noise_free"] == 0 and min(m["margins"]) > 0 and max(tests[0]["wrong"].values()) == 0 and tests[0]["rows_lost"] == 0 and not D1.lost)
        out.append(dict(name="C0: " + name, arm="A85", friction_ps=fr, clock=clk, law="G", kappa=0.45, arms=[dict(name="a", W_over_W0=1.0), dict(name="b", W_over_W0=1.0)], rows_of=name + " (round 2, second code)", **{k: v for k, v in m.items()}, speed_noise_free=D0.umax, density_min_noise_free=D0.low, rows_lost_tuning=len(D1.lost), tests=tests, works=works,
                        other_read_ends=[{k: T[e][k] for k in ("read_end", "theta_deg", "margins", "spread", "F", "F_min")} for e in R.ENDS if e != R.MAIN],
                        part_VI_read=dict(read_end=oc["read_end"], margin=oc["margin"], F_tuning=oc["F"], F=ot[1]["F"], wrong=ot[1]["wrong"], F_scale_2=ot[2]["F"], wrong_scale_2=ot[2]["wrong"], source="model2\\second\\result_second.json"),
                        part_VI_read_at_42864=dict(margin=T6[R.MAIN]["margin"], F_tuning=T6[R.MAIN]["F"], F=C6[1, R.MAIN]["F"], wrong=C6[1, R.MAIN]["wrong"], F_scale_2=C6[2, R.MAIN]["F"], wrong_scale_2=C6[2, R.MAIN]["wrong"], source="Part VI's rules worked out again by tc1.py on the same rows")))
        chk = max([abs(T6[oc["read_end"]][a][o] - oc[b][o]) for a, b in (("margin", "margin"), ("F", "F")) for o in OUT] + [abs(C6[s, oc["read_end"]]["F"][o] - ot[s]["F"][o]) for s in (1, 2) for o in OUT]); print(name, "Part VI's read worked out here against round 2's result file at", oc["read_end"], ": largest difference", chk, "; tuning rows lost", len(D1.lost))
        q = T[oc["read_end"]]; print("   ladder over Part VI's margin at the same read end (smaller one of each):", min(q["margins"]) / min(oc["margin"].values()), " at 42.864:", min(m["margins"]) / min(T6[R.MAIN]["margin"].values()), " smallest F of the test rows, scale 1, ladder over Part VI's:", min(more[1, oc["read_end"]]["F"]) / min(ot[1]["F"].values()), min(more[1, R.MAIN]["F"]) / min(C6[1, R.MAIN]["F"].values()))
        print("   works", works, "levels", m["levels_noise_free"], "inside", m["occurred_levels_inside_bounds"], "lowest right", [t["lowest_right"] for t in tests], "wrong level", [t["wrong_level"] for t in tests])
    json.dump(out, open(os.path.join(HERE, "c0.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "tc1.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    main()
