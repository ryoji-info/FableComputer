# -*- coding: utf-8 -*-
"""A second reading of the row files, written from the rules 1 to 9 of Part VI's Appendix C alone: no function of recount.py and no function or tag of rows2_first.py is used; the rows are found
by their fields kind, design, R, law, rule, clock, arm, scale and pair.  It compares every number with result_first.json (numpy only).
usage: reread.py [result file]"""
import glob, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RES = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "result_first.json"), encoding="utf-8"))
ENDS = [38.864, 42.864, 46.864, 50.864, 54.864]; LIMIT, VF, K3 = 0.386, 0.429, ("SUM", "CARRY", "OR"); row = {}; n = nd = 0; worst = 0.0
for f in sorted(glob.glob(os.path.join(HERE, "rows", "*.json"))):
    if f.endswith(".job.json"):
        continue
    d = json.load(open(f, encoding="utf-8"))
    for i, r in enumerate(d["job"]["rows"]):
        k = (r["kind"], r["design"], r["R"], r["law"], r["rule"], r["clock"], r["scale"], r["pair"], r["arm"]); assert k not in row, k
        z = np.array(d["Zre"][i], float) + 1j * np.array(d["Zim"][i], float); bad = bool(d["dead"][i]) or not np.isfinite(z).all()
        row[k] = dict(z=np.where(np.isfinite(z), z, 0), u=d["umax"][i], bad=bad, slow=min(d["slow0"][i], d["slow1"][i]), bits=r["bits"], noise=r["noiseA"], J=r["J"])


def cmp(what, a, b, tol=1e-9):
    global n, nd, worst
    n += 1; same = a == b if None in (a, b) or isinstance(a, str) else abs(a - b) <= tol * max(1.0, abs(b)); nd += not same
    if not same:
        print("DIFFERENT", what, a, b)
    elif isinstance(a, float):
        worst = max(worst, abs(a - b) / max(1.0, abs(b)))


def widest(v, one):
    """rules 4 and 5: the axis, in steps of 0.5 degrees, with the widest gap; (margin, axis, threshold)"""
    best = None
    for i in range(720):
        th = math.radians(0.5 * i); p = v.real * math.cos(th) + v.imag * math.sin(th); lo, hi = p[~one].max(), p[one].min()
        if best is None or hi - lo > best[0]:
            best = (hi - lo, th, 0.5 * (hi + lo))
    return 0.5 * best[0], best[1], best[2]


def rules(zd, zp, a, b):
    """rules 3 to 5 on the noise-free pair"""
    th = np.angle(zd[(a == 1) & (b == 0)].mean()); p = np.abs((zd * np.exp(-1j * th)).real); big, small = p[a != b].min(), p[a == b].max()
    return [(0.5 * (big - small), th, 0.5 * (big + small)), widest(zp, (a + b) == 2), widest(zp, (a + b) >= 1)]


levels = lambda ax, zd, zp: [(z * np.exp(-1j * q[1])).real for z, q in zip((zd, zp, zp), ax)]
port = lambda x, y, e: (x["z"][e][1:] - y["z"][e][1:], x["z"][e][1:] + y["z"][e][1:])                       # rule 2, slots 1 to 16
top = lambda rows: max([x["u"] for x in rows if not x["bad"]], default=None)


def counts(ax, base, noisy, a, b):
    """rule 7: base = noise-free ports, noisy = list of ports"""
    truth = [a != b, (a + b) == 2, (a + b) >= 1]; v0 = levels(ax, *base); wrong, low, sq, m = [0, 0, 0], [None] * 3, [0.0] * 3, 0
    for p in noisy:
        v = levels(ax, *p); m += len(a)
        for q in range(3):
            x = np.abs(v[q]) if q == 0 else v[q]; good = (x > ax[q][2]) == truth[q]; wrong[q] += int((~good).sum()); sq[q] += float(((v[q] - v0[q]) ** 2).sum())
            if good.any():
                y = float((np.abs(x - ax[q][2]) / ax[q][0])[good].min()); low[q] = y if low[q] is None else min(low[q], y)
    return wrong, low, [ax[q][0] / math.sqrt(sq[q] / m) for q in range(3)], m


for s in RES["sets"]:
    me = (s["design"], s["R"], s["law"], s["noise_rule"]); lab = "%s %g law %g rule %s" % me; per = {}
    for c in s["clocks"]:
        clk = c["clock"]; t = "%s clock %.3f" % (lab, clk); get = lambda sc, p, arm: row[("tune",) + me + (clk, sc, p, arm)]
        A, B = get(0, 0, "A"), get(0, 0, "B"); a, b = np.array(A["bits"][1:]), np.array(B["bits"][1:]); T = [(get(1, p, "A"), get(1, p, "B")) for p in range(8)]; every = [x for pr in T for x in pr]
        assert A["noise"] == B["noise"] == 0 and all(x["noise"] == s["A_n"] and x["bits"] == y["bits"] for pr in T for x, y in zip(pr, (A, B))) and sum(k[:6] == ("tune",) + me + (clk,) for k in row) == 18
        res = []
        for e in range(5):                                                                                      # rule 8
            ax = rules(*port(A, B, e), a, b); res.append((e, ax) + counts(ax, port(A, B, e), [port(x, y, e) for x, y in T], a, b))
        e, ax, w, low, F, m = max(res, key=lambda x: min(x[4][0], x[4][1])); zb = B["z"][e][1:]; z0, z1 = zb[b == 0].mean(), zb[b == 1].mean(); slow = min(A["slow"], B["slow"]); bad = sum(x["bad"] for x in every + [A, B]); ut = top(every)
        good = min(x[0] for x in ax) > 0 and ut is not None and ut <= LIMIT and (A["J"] == 0 or slow >= VF) and bad == 0; per[clk] = (min(F[0], F[1]), good, e, ax, A, B)            # rules 6 and 9
        for what, x, y in ((" read end", ENDS[e], c["read_end"]), (" size0", float(abs(z0)), c["size0"]), (" size1", float(abs(z1)), c["size1"]), (" angle", math.degrees(np.angle(z1 / z0)), c["angle_deg"]), (" wave", float(abs(z1 - z0)), c["wave_unequal"]), (" slots", m, c["slots_tuning"]),
                           (" speed thermal", ut, c["speed_thermal"]), (" speed noise-free", top([A, B]), c["speed_noise_free"]), (" slowest wave", slow, c["slowest_wave"]), (" failed", bad, c["rows_failed"]), (" admissible", int(good), int(c["admissible"]))):
            cmp(t + what, x, y)
        w0 = [int((((np.abs(v) if q == 0 else v) > ax[q][2]) != tr).sum()) for q, (v, tr) in enumerate(zip(levels(ax, *port(A, B, e)), (a != b, (a + b) == 2, (a + b) >= 1)))]
        for q, k in enumerate(K3):
            for what, x, y in ((" margin ", float(ax[q][0]), c["margin"][k]), (" F ", float(F[q]), c["F"][k]), (" wrong ", w[q], c["wrong_tuning"][k]), (" wrong without noise ", w0[q], c["wrong_noise_free"][k]), (" lowest right ", low[q], c["more"]["lowest_right"][k])):
                cmp(t + what + k, x, y)
    ok = [c for c in per if per[c][1]]; best = max(ok or per, key=lambda c: per[c][0]); cmp(lab + " chosen clock", best, s["chosen_clock"])
    cmp(lab + " note", "; ".join(([] if ok else ["none admissible, best one anyway"]) + (["at the end of the list"] if best == max(per) and len(per) > 1 else [])), s["chosen_note"]); _, _, e, ax, A, B = per[best]; a, b = np.array(A["bits"][1:]), np.array(B["bits"][1:]); first = None
    for x in s["test"]:
        sc = x["noise_scale"]; kind = "quarter" if sc < 1 else "test"; t = "%s test x %g" % (lab, sc); P = sorted(k[7] for k in row if k[:7] == (kind,) + me + (best, sc) and k[8] == "A"); T = [tuple(row[(kind,) + me + (best, sc, p, arm)] for arm in "AB") for p in P]
        every = [y for pr in T for y in pr]; assert len({y["noise"] for y in every}) == 1 and all(y["bits"] == z["bits"] for pr in T for y, z in zip(pr, (A, B))); w, low, F, m = counts(ax, port(A, B, e), [port(y, z, e) for y, z in T], a, b); first = sum(w) if sc == 1 else first
        for what, y, z in ((" pairs", len(T), x["pairs"]), (" slots", m, x["slots"]), (" noise", every[0]["noise"], x["A_n"]), (" speed", top(every), x["speed"]), (" failed", sum(y["bad"] for y in every), x["rows_failed"])):
            cmp(t + what, y, z)
        for q, k in enumerate(K3):
            for what, y, z in ((" wrong ", w[q], x["wrong"][k]), (" F ", float(F[q]), x["F"][k]), (" lowest right ", low[q], x["lowest_right"][k])):
                cmp(t + what + k, y, z)
    cmp(lab + " works", None if not s["test"] else str(bool(min(x[0] for x in ax) > 0 and first == 0)), None if s["works"] is None else str(s["works"]))
print("second reading of the row files (Appendix C, rules 1 to 9): %d rows, %d sets; %d numbers compared, different %d; largest relative difference of the others %.1e" % (len(row), len(RES["sets"]), n, nd, worst))
