# -*- coding: utf-8 -*-
"""Set C0 = test TC1: the ladder read (ladder4.py) on round 2's stored rows of A85-G-85 at 0.185 and A40-G-40 at 0.255, beside Part VI's read on the same rows.  Written 24 December 2026.  No new run.
Rows (read only): ..\\..\\model2\\first\\rows\\tune_<set>.json (noise-free pair, 8 pairs at scale 1) and test_<set>_c<clock>.json (64 pairs at scale 1, 64 at scale 2).  All pairs carry the same bits (Part VI, Appendix C).
Part VI's read: once as stored in round 2's result_first.json (at the read end that round 2 chose), once more here at 42.864 with the functions of the package's recount\\recount.py.
usage: c0.py    writes c0_first.json and prints the tables"""
import hashlib
import importlib.util
import json
import os
import time

import numpy as np

import ladder4 as L

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.normpath(os.path.join(HERE, "..", "..", "model2", "first")); ROWS = os.path.join(OLD, "rows")
_s = importlib.util.spec_from_file_location("recount", os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "recount", "recount.py")); RC = importlib.util.module_from_spec(_s); _s.loader.exec_module(RC)
ENDS = [38.864, 42.864, 46.864]; SHA = dict([("tune_A85-G-85.json", "20695bb3"), ("test_A85-G-85_c0.185.json", "bd9465ac"), ("tune_A40-G-40.json", "a2443014"), ("test_A40-G-40_c0.255.json", "1c5380b3")])
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))


def table(name):
    """tag -> (y[read end, slot], bits, umax, hmin, lost) of a row file of round 2"""
    f = os.path.join(ROWS, name); assert hashlib.sha256(open(f, "rb").read()).hexdigest().startswith(SHA[name]), "the row file is not the one that round 2's report names"
    d = load(f); Z = np.array(d["Z_re"], float) + 1j * np.array(d["Z_im"], float); assert d["job"]["read_ends"][:3] == ENDS
    return {r["tag"]: dict(y=Z[k][:3], bits=np.array(r["bits"]), u=d["umax"][k], h=d["hmin"][k], lost=d["lost"][k], seed=r["seed"], noise=r["noise_scale"], arm=r["arm"], pair=r["pair"]) for k, r in enumerate(d["job"]["rows"])}


def pairs(D, g, mark, n):
    r = [[D["%s_%s_%s" % (g, a, mark if n is None else "%s_%d" % (mark, k))] for a in "AB"] for k in range(1 if n is None else n)]
    return dict(Y=np.array([[x["y"][:, 1:] for x in p] for p in r]).transpose(2, 0, 1, 3), bits=np.array([[x["bits"][1:] for x in p] for p in r]), u=max(x["u"] for p in r for x in p), h=min(x["h"] for p in r for x in p), lost=sum(x["lost"] for p in r for x in p))          # Y[read end, pair, arm, slot]


def part_VI(nf, rows, e):
    """Part VI's read (Appendix C) on the same rows at the read end number e: margins, F, wrong"""
    P = lambda Y: (np.concatenate([[0], Y[0] - Y[1]]), np.concatenate([[0], Y[0] + Y[1]])); ax = RC.axes(*P(nf["Y"][e, 0])); c = RC.count(ax, P(nf["Y"][e, 0]), [P(y) for y in rows["Y"][e]]); k = ("SUM", "CARRY", "OR")
    return dict(margin=dict(zip(k, [float(ax["m_S"]), float(ax["m_C"]), float(ax["m_O"])])), F=dict(zip(k, map(float, c["F"]))), spread=dict(zip(k, map(float, c["spread"]))), wrong=dict(zip(k, c["wrong"])), lowest_right=dict(zip(k, map(float, c["lowest"]))))


def one(name, arm, fr, clock, old):
    T, S = table("tune_%s.json" % name), table("test_%s_c%.3f.json" % (name, clock)); g = "%s_c%.3f" % (name, clock); nf, tn = pairs(T, g, "nf", None), pairs(T, g, "t1", 8); tests = {n: pairs(S, g, "n%d" % n, 64) for n in (1, 2)}
    assert all((p["bits"] == nf["bits"][0]).all() for p in (tn, *tests.values())); true = nf["bits"][0].sum(0); ends = []
    for e in range(3):
        cut = L.rule_A2(nf["Y"][e, 0], nf["bits"][0], 2); Z0 = L.total(nf["Y"][e]); r = L.tally(cut, Z0, true[None]); t = L.tally(cut, L.total(tn["Y"][e]), np.repeat(true[None], 8, 0), None, np.repeat(Z0, 8, 0)); ends.append((cut, r, t, L.rule_11(Z0, true[None], 2), L.occurred(r["v"], true[None], 2)))
    cut, r, t, r11, occ = ends[1]; f = lambda a: [float(x) for x in a]; res = []; six = [x for x in load(OLD, "result_first.json")["sets"] if x["name"] == name][0]; ck = [x for x in six["clocks"] if x["clock"] == clock][0]
    for n, p in tests.items():
        q = L.tally(cut, L.total(p["Y"][1]), np.repeat(true[None], 64, 0), None, np.repeat(L.total(nf["Y"][1]), 64, 0)); o = [x for x in six["tests"] if x["clock"] == clock and x["noise_scale"] == n and not x["variant"]][0]; now = part_VI(nf, p, 1)
        res.append(dict(kind="random", noise_scale=n, s_stage=None, groups=64, slots_planned=1024, slots_read=q["slots"], rows_lost=p["lost"], slots_lost=1024 - q["slots"], wrong_level=q["wrong_level"], wrong=q["wrong"], lowest_right=q["lowest_right"], F=q["F"], spread=q["spread"], speed_with_noise=p["u"], density_min_with_noise=p["h"],
                        part_VI_read=dict(as_stored_in_round_2=dict(read_end=o["read_end"], F=o["F"], wrong=o["wrong"], lowest_right=o["lowest_right"], spread=o["spread"]), at_42_864=dict(F=now["F"], wrong=now["wrong"], lowest_right=now["lowest_right"], spread=now["spread"]))))
    t6 = part_VI(nf, tn, 1)
    d = dict(name="C0, " + g.replace("_c", " at "), rows_of=name, arm=arm, friction_ps=fr, clock=clock, law="G", kappa=0.45, arms=[dict(name=a, W_over_W0=1.0) for a in "ab"], read_end=ENDS[1], theta_deg=cut["theta"], thresholds=f(cut["c"]), margins=f(cut["m"]), single_arm=cut["single"],
             level_bounds=[dict(level=j, L=float(cut["L"][j]), U=float(cut["U"][j])) for j in range(3)], levels_noise_free=occ, occurred_levels_inside_bounds=L.inside(occ, cut), rule_1_1=dict(theta_deg=r11["theta"], thresholds=f(r11["c"]), margins=f(r11["m"])), spread=t["spread"], F=t["F"], F_min=min(t["F"]),
             wrong_noise_free=dict(r["wrong"], level=r["wrong_level"]), wrong_tuning=dict(t["wrong"], level=t["wrong_level"]), slots_tuning=t["slots"], rows_lost_tuning=tn["lost"], speed_noise_free=nf["u"], density_min_noise_free=nf["h"],
             other_read_ends=[dict(read_end=ENDS[e], theta_deg=ends[e][0]["theta"], margins=f(ends[e][0]["m"]), spread=ends[e][2]["spread"], F_min=min(ends[e][2]["F"])) for e in (0, 2)], tests=res,
             part_VI_read=dict(as_stored_in_round_2=dict(read_end=ck["read_end"], margin=ck["margin"], F=ck["F"], wrong=ck["wrong_tuning"], slots=ck["slots_tuning"]), at_42_864=dict(margin=t6["margin"], F=t6["F"], wrong=t6["wrong"], slots=128)), new_runs=False)
    d["works"] = bool(r["wrong_level"] == 0 and res[0]["wrong_level"] == 0 and res[0]["rows_lost"] == 0 and nf["lost"] == 0); return d


if __name__ == "__main__":
    out = [one("A85-G-85", "A85", 0.85, 0.185, "A85-G-85"), one("A40-G-40", "A85", 0.40, 0.255, "A40-G-40")]; js = json.dumps(dict(code="first", made_by="driver", time=time.strftime("%Y-%m-%d %H:%M:%S"), sets=out), indent=1, allow_nan=False); open(os.path.join(HERE, "c0_first.json"), "w", encoding="utf-8").write(js)
    p3 = lambda d, f: " / ".join(f % d[k] for k in ("SUM", "CARRY", "OR")); fl = lambda a, f="%.4f": ", ".join(f % x for x in a)
    for d in out:
        six = d["part_VI_read"]; print("\n**%s** theta %.1f, thresholds %s, margins %s (rule of 1.1: theta %.1f, %s); spread %.5f, F %s; levels %s; inside the bounds: %s; no noise: wrong %s; tuning: wrong %s of %d" % (d["name"], d["theta_deg"], fl(d["thresholds"]), fl(d["margins"], "%.5f"), d["rule_1_1"]["theta_deg"], fl(d["rule_1_1"]["margins"], "%.5f"), d["spread"], fl(d["F"], "%.2f"),
              ["%d: %.4f to %.4f (%d)" % (x["level"], x["v_min"], x["v_max"], x["slots"]) for x in d["levels_noise_free"]], d["occurred_levels_inside_bounds"], d["wrong_noise_free"], d["wrong_tuning"], d["slots_tuning"]))
        print("   bounds:", ["%d: %.4f to %.4f" % (x["level"], x["L"], x["U"]) for x in d["level_bounds"]], "single arm", {k: round(v, 5) for k, v in d["single_arm"].items()})
        print("   other read ends:", [(x["read_end"], x["theta_deg"], fl(x["margins"], "%.5f"), "spread %.5f F_min %.2f" % (x["spread"], x["F_min"])) for x in d["other_read_ends"]])
        print("   Part VI's read, tuning: stored (read end %.3f) margins %s, F %s;  at 42.864 margins %s, F %s" % (six["as_stored_in_round_2"]["read_end"], p3(six["as_stored_in_round_2"]["margin"], "%.5f"), p3(six["as_stored_in_round_2"]["F"], "%.2f"), p3(six["at_42_864"]["margin"], "%.5f"), p3(six["at_42_864"]["F"], "%.2f")))
        for t in d["tests"]:
            a, b = t["part_VI_read"]["as_stored_in_round_2"], t["part_VI_read"]["at_42_864"]
            print("   scale %d: %d slots, rows lost %d; ladder: wrong level %d, SUM / CARRY / OR %s, F %s, spread %.5f, lowest right %.3f | Part VI, stored (%.3f): F %s, wrong %s | Part VI at 42.864: F %s, wrong %s, spread %s, lowest right %s" % (t["noise_scale"], t["slots_read"], t["rows_lost"], t["wrong_level"], p3(t["wrong"], "%d"), fl(t["F"], "%.2f"), t["spread"], t["lowest_right"], a["read_end"], p3(a["F"], "%.2f"), p3(a["wrong"], "%d"), p3(b["F"], "%.2f"), p3(b["wrong"], "%d"), p3(b["spread"], "%.5f"), p3(b["lowest_right"], "%.3f")))
        print("   works:", d["works"])
    print("c0_first.json sha256", hashlib.sha256(open(os.path.join(HERE, "c0_first.json"), "rb").read()).hexdigest(), time.strftime("%H:%M:%S"))
