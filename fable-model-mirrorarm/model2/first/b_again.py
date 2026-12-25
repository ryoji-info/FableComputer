# -*- coding: utf-8 -*-
"""Stage B: tests repeated by the third subagent on what it takes over (rule 14).  Written 24 December 2026.  Writes only b_again_*.json.
  b_again.py count     files only: waves, F, wrong outputs and lost rows of B1 counted again from the row files with functions written here from the text of Part VI, Appendix C (no function of rows3.py or of the package's recount)
  b_again.py cpu M|G   processor: rows of B1, among them noisy ones and the lost one, run again with sim3.py (numpy) and compared with the stored phasors, which come from the graphics card
  b_again.py card      graphics card, only through common\\with_gpu.py: the known onset (law M, R = 0, sharp edge, pump at full depth from t = 0, start wave 0.002) on 99 and 159 cells, run B's cell and cell W with the pump at x 1.0:
                       a run of the whole nonlinear state from rest, the rate read from its own phasors as they come (no matrix, no difference of two runs)"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = os.path.join(HERE, "b_rows"); what = sys.argv[1]; stamp = lambda: time.strftime("%Y-%m-%d %H:%M:%S")
read = lambda f: json.load(open(f, encoding="utf-8")); arr = lambda d, k: np.array(d[k + "_re"], float) + 1j * np.array(d[k + "_im"], float)


def ports(D, tagA, tagB, j):
    a, b = D[tagA], D[tagB]; return a["Z"][j][1:] - b["Z"][j][1:], a["Z"][j][1:] + b["Z"][j][1:]


def gap(v, one):
    return v[one].min() - v[~one].max()


def rules(ZD, ZP, a, b):
    """rules 3 to 5: axes, thresholds, margins"""
    ths = np.angle(ZD[(a == 1) & (b == 0)].mean()); vs = np.abs((ZD * np.exp(-1j * ths)).real); ne = a != b; lo, hi = vs[~ne].max(), vs[ne].min(); r = dict(tS=ths, cS=(lo + hi) / 2, mS=(hi - lo) / 2)
    for k, one in (("C", (a == 1) & (b == 1)), ("O", (a == 1) | (b == 1))):
        t = np.radians(np.arange(0, 360, 0.5)); g = [gap((ZP * np.exp(-1j * x)).real, one) for x in t]; i = int(np.argmax(g)); v = (ZP * np.exp(-1j * t[i])).real; r["t" + k], r["m" + k], r["c" + k] = t[i], g[i] / 2, (v[one].min() + v[~one].max()) / 2
    return r


def decide(r, ZD, ZP):
    return [(ZD * np.exp(-1j * r["tS"])).real, (ZP * np.exp(-1j * r["tC"])).real, (ZP * np.exp(-1j * r["tO"])).real]


def many(r, nf, pairs, a, b):
    """rule 7 over the slots that were read"""
    v0 = decide(r, *nf); dev, wrong, n = [[], [], []], [0, 0, 0], 0; T = [a != b, (a == 1) & (b == 1), (a == 1) | (b == 1)]; low = [9.0] * 3
    for ZD, ZP in pairs:
        ok = np.isfinite(ZD); n += int(ok.sum()); v = decide(r, ZD, ZP)
        for q, k in enumerate("SCO"):
            x = np.abs(v[0]) if q == 0 else v[q]; d = x > r["c" + k]; w = (d != T[q]) & ok; wrong[q] += int(w.sum()); dev[q] += list((v[q] - v0[q])[ok]); low[q] = min([low[q]] + [float(y) for y in np.abs(x - r["c" + k])[ok & ~w] / r["m" + k]])
    return dict(F=[float(r["m" + k] / np.sqrt(np.mean(np.square(x)))) for k, x in zip("SCO", dev)], wrong=wrong, slots=n, lowest=low)


def table(f):
    d = read(os.path.join(ROWS, f)); Z = arr(d, "Z"); return {r["tag"].split("_", 2)[2]: dict(Z=Z[k], bits=np.array(r["bits"][1:]), u=d["umax"][k], h=d["hmin"][k], lost=d["lost"][k], at=d["lost_at"][k]) for k, r in enumerate(d["job"]["rows"])}


def count():
    out = []; have = {x["name"]: x for x in read(os.path.join(HERE, "b_B1.json"))["sets"]}
    for n, c in (("P6N-M", "0.120"), ("P6N-G", "0.120"), ("P6D-M", "0.060"), ("P6D-G", "0.060")):
        T = table("tune_%s.json" % n)
        for kind, f, t, m in (("", "test_%s_c%s.json" % (n, c), "t1", "n1"), ("twice the cells", "fine_%s.json" % n, "ft1", "fn1"), ("half the time step", "half_%s.json" % n, "t1", "n1")):
            if not os.path.exists(os.path.join(ROWS, f)):
                continue
            D = table(f); U = dict(T, **D) if not kind else D; a, b = U["A_nf"]["bits"], U["B_nf"]["bits"]; best = None
            for j in range(5):
                nf = ports(U, "A_nf", "B_nf", j); r = rules(*nf, a, b); q = many(r, nf, [ports(U, "A_%s_%d" % (t, k), "B_%s_%d" % (t, k), j) for k in range(8)], a, b)
                if best is None or min(q["F"][:2]) > min(best[2]["F"][:2]):
                    best = (j, r, q, nf)
            j, r, q, nf = best; e = many(r, nf, [ports(U, "A_%s_%d" % (m, k), "B_%s_%d" % (m, k), j) for k in range(64)], a, b); z = U["B_nf"]["Z"][j][1:]; z0, z1 = z[b == 0].mean(), z[b == 1].mean(); lost = [[k, v["at"]] for k, v in D.items() if v["lost"]]
            x = dict(set=n, variant=kind, read_end=[38.864, 42.864, 46.864, 50.864, 54.864][j], sizes=[abs(z0), abs(z1)], angle_deg=float(np.degrees(np.angle(z1 / z0))), wave_unequal=abs(z1 - z0), margin=[r["mS"], r["mC"], r["mO"]], F_tuning=q["F"], wrong_tuning=q["wrong"], F_test=e["F"], wrong_test=e["wrong"], slots_read=e["slots"], lowest_right=e["lowest"], rows_lost=lost,
                     speed=[max(U["A_nf"]["u"], U["B_nf"]["u"]), max(v["u"] for k, v in D.items() if "_%s_" % m in k)], density=[min(U["A_nf"]["h"], U["B_nf"]["h"]), min(v["h"] for k, v in D.items() if "_%s_" % m in k)]); out.append(x)
            o = [y for y in have[n]["tests"] if y["variant"] == kind][0]; k3 = ("SUM", "CARRY", "OR"); dF = max(abs(p - o["F"][k]) for p, k in zip(e["F"], k3)); x["largest_difference_of_F_to_the_driver"] = dF; x["same_wrong_and_slots_as_the_driver"] = e["wrong"] == [o["wrong"][k] for k in k3] and e["slots"] == o["slots_read"]
            print("%s %-18s| read %.3f | %.4f, %.4f, %.1f deg, wave %.4f | margins %.4f %.4f %.4f | F tuning %.2f %.2f %.2f | F test %.2f %.2f %.2f | wrong %s of %d | lost %s | speed %.4f / %.4f | density %.3f / %.3f | driver: F differs by %.1e, counts equal: %s" % (n, kind, x["read_end"], *x["sizes"], x["angle_deg"], x["wave_unequal"], *x["margin"], *q["F"], *e["F"], e["wrong"], e["slots"], lost, *x["speed"], *x["density"], dF, x["same_wrong_and_slots_as_the_driver"]))
    json.dump(dict(what="B1 counted again from the row files, rules of Part VI's Appendix C written anew", time=stamp(), rows=out), open(os.path.join(HERE, "b_again_count.json"), "w", encoding="utf-8"), indent=1)


def cpu(law):
    import b_rows as R1
    import cell3 as M
    import sim3
    N, D = ("P6N-" + law, "0.120"), ("P6D-" + law, "0.060"); pick = [(N, "tune", "A_nf"), (N, "tune", "B_nf"), (N, "test", "A_n1_0"), (N, "test", "B_n1_63"), (D, "tune", "A_nf"), (D, "test", "B_n1_7")] + ([(N, "test", "B_n1_14")] if law == "G" else []); rows, want = [], []
    for (n, c), k, m in pick:
        d = read(os.path.join(ROWS, "tune_%s.json" % n if k == "tune" else "test_%s_c%s.json" % (n, c))); tag = "%s_c%s_%s" % (n, c, m); i = [r["tag"] for r in d["job"]["rows"]].index(tag); rows.append(d["job"]["rows"][i]); want.append(dict(Z=arr(d, "Z")[i], u=d["umax"][i], h=d["hmin"][i], lost=d["lost"][i], at=d["lost_at"][i]))
    job = M.Job(R1.SETS[0].cell(1), rows, law, nslots=17, npp=400, dec=2); r = sim3.run(job); out = []
    for i, (x, w) in enumerate(zip(rows, want)):
        ok = np.isfinite(w["Z"]); df = float(np.abs(r["Z"][i] - w["Z"])[ok].max()) if ok.any() else None;   # a lost row has no stored phasor: only its flag and its time are compared
        out.append(dict(tag=x["tag"], seed=x["seed"], slots_compared=int(ok[0].sum()), largest_difference_of_Z=df, umax=[float(r["umax"][i]), w["u"]], density_min=[float(r["hmin"][i]), w["h"]], lost=[bool(r["dead"][i]), w["lost"]], lost_at=[None if np.isnan(r["dead_t"][i]) else float(r["dead_t"][i]), w["at"]])); print(out[-1], flush=True)
    json.dump(dict(what="rows of B1 on the processor against the stored rows of the graphics card, law " + law, time=stamp(), seconds=r["seconds"], rows=out), open(os.path.join(HERE, "b_again_cpu_%s.json" % law), "w", encoding="utf-8"), indent=1)


def fit(Z, dt, a, b):
    """slope of ln|Z| over the periods a ... b - 1, per ps"""
    x = (np.arange(a, b) + 0.5) * dt; y = np.log(np.abs(Z[a:b])); x = x - x.mean(); return float((x * y).sum() / (x * x).sum())


def card():
    import b_card as C
    import b_closed as K
    import b_pump as B
    from cell3 import PS, TC
    out = []; ps = [0.140, 0.143, 0.145, 0.147, 0.150]
    for N, npp in ((99, 750), (159, 1200)):
        rows = [B.row5(p, 0, e) for e in ("both", "density") for p in ps]; job = C.steady(B.part5(N, 0.0), rows, "M", npp, ramp=1e-9); Z, U, H, dead = B.from_rest(job); mid = (np.arange(79) + 0.5) * TC; u = np.nonzero((mid > 200) & (mid < 315))[0]
        for i, e in enumerate(("both", "density")):
            g = [fit(z, TC * PS, u[0], u[-1] + 1) for z in Z[5 * i:5 * i + 5]]; k = [j for j in range(4) if g[j] < 0 <= g[j + 1]]; on = ps[k[0]] - g[k[0]] * (ps[k[0] + 1] - ps[k[0]]) / (g[k[0] + 1] - g[k[0]]) if k else None
            out.append(dict(case="known onset", source_end=e, cells=N, p=ps, rate_per_ps=g, onset_p=on, Z=[B.cx(z) for z in Z[5 * i:5 * i + 5]])); print("known onset, %s, %d cells: %.4f | rates %s" % (e, N, on or np.nan, " ".join("%+.4f" % x for x in g)), flush=True)
    for name in ("run_B", "cell_W"):
        c, row, d, npp = K.build(name)
        for law in "MG":
            job = C.steady(c, [row(1.0)] * 2, law, npp); s = job.start(0); eng = C.Engine(job, None, 0.0); st = eng.dev(s); eng.go(st, 0, 2 * npp * 60); base = st.cpu().numpy(); base[1, 0] += 1e-4 * np.sin(np.pi / 2 * c.x / c.L); st = eng.dev(base); Z = []
            for k in range(40):
                r = eng.go(st, 2 * npp * (60 + k), 2 * npp); y = 0.5 * (r["y"][..., 0] - r["y"][..., 1]); Z.append(C.phasor(r["t"], y[:, 1] - y[:, 0]))
            Z = np.array(Z); g = fit(Z, TC * PS, 20, 40); out.append(dict(case="rate from the difference of two whole runs", cell=name, law=law, cells=c.N, npp=npp, scale=1.0, rate_per_ps=g, Z=B.cx(Z))); print("%s, law %s, x 1.0: %+.4f per ps (periods 20 to 39), %+.4f (10 to 19)" % (name, law, g, fit(Z, TC * PS, 10, 20)), flush=True)
    json.dump(dict(what="known onset and rates at full voltages, run again", time=stamp(), rows=out), open(os.path.join(HERE, "b_again_card.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)


if __name__ == "__main__":
    dict(count=count, cpu=lambda: cpu(sys.argv[2]), card=card)[what]()
