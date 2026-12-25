# -*- coding: utf-8 -*-
"""Review, test 7: the way of a row through each driver, from the table to the stored phasor, on short rows (two slots) on the processor.
First code: rows_first.tuning_rows and test_rows -> rows_first.worker (g3_row.main with the new cell) against a run that I set up myself from the plan's numbers.
Second code: drive_rows.tuning_rows and test_rows -> drive_rows.batch (its text with 2 in place of 17 slots) against contact_second.Engine with rows that I set up myself.
So a wrong resistance, noise size, seed, level, bias or clock of a row would show.   usage: t7_drivers_short.py first | second"""
import inspect, json, math, os, sys, time
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review")
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
A = [0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0]; B = [0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 1, 1, 0]
# what the plan says, written down by hand: design, contact, rule, clock, kind, arm, noise size, seed
R_ = {20: 2, 57.2: 5, 100: 6, 150: 7}; C_ = dict(N=[.06, .1, .14, .2, .26, .32, .4], D=[.06, .1, .14, .2, .26, .32])
WANT1 = [("N", 57.2, "B", .32, "t3", "A", .009305, 7000000 + 50000 + 5000 + 3), ("N", 57.2, "A", .20, "t0", "B", .0038, 7100000 + 50000 + 3000 + 500), ("D", 57.2, "B", .26, "t7", "B", .009305, 7200000 + 50000 + 4000 + 507),
         ("N", 150, "B", .40, "t1", "A", .01669, 7000000 + 70000 + 6000 + 1), ("D", 57.2, "B", .14, "nf", "A", 0.0, 0), ("N", 100, "B", .26, "n2_63", "B", 2 * .012873, 8000000 + 60000 + 2000 + 563), ("D", 57.2, "B", .20, "n1_5", "A", .009305, 8100000 + 50000 + 1000 + 5)]


def first():
    import rows_first as R1
    T = R1.Table(os.path.join(REV, "table_first.json")); tune = {r["tag"]: r for r in R1.tuning_rows(T)}
    test = {r["tag"]: r for r in R1.test_rows(T, [dict(design=d, contact=R, rule="B", clock=c) for d, R, c in (("N", 100.0, .26), ("D", 57.2, .20))])}
    tags = ["%s_%s_%s" % (R1.name(d, float(R), rule, c), arm, k) for d, R, rule, c, k, arm, _, _ in WANT1]; rows = [tune.get(t) or test[t] for t in tags]
    jf = os.path.join(REV, "t7_first.job.json"); json.dump(dict(cell="G1", N=99, npp=400, Tset=60.0, nslots=2, feed="top", rows=rows), open(jf, "w")); R1.worker(jf, os.path.join(REV, "t7_first.json"))
    d = json.load(open(os.path.join(REV, "t7_first.json"))); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"])
    # my own set-up
    import contact_first as F, g_lib as L, ha_engine as E
    n = len(WANT1); Ts = 60.0; NF = E.F0 * (1 + 0.25 * np.linspace(-1, 1, 256)); lev = np.array([[(-0.2, 0.4)[b] for b in (A if w[5] == "A" else B)[:2]] for w in WANT1]); clk = np.array([w[3] for w in WANT1])
    ph = [np.random.default_rng(w[7]).uniform(0, 2 * np.pi, 256) for w in WANT1]
    def sig(t):
        x = np.clip((t - Ts - 51.0) / 6.0, 0, 1); e = 0.5 * (1 - np.cos(np.pi * x)); s = lev[:, 0][None] + e[:, None] * (lev[:, 1] - lev[:, 0])[None]; return np.stack([s, 0 * s], -1)[:, :, None, :]
    def gsw(t):
        tl = t - Ts; j = np.floor(tl / 58.58); p = tl - 58.58 * j; on = 0.8 * 58.58
        w = np.where(p < 4, 0.5 * (1 - np.cos(np.pi * p / 4)), np.where(p < on - 4, 1.0, np.where(p < on, 0.5 * (1 - np.cos(np.pi * (on - p) / 4)), 0.0))) * ((tl >= 0) & (j < 2))
        g = np.zeros((len(t), n, 1, 3)); g[:, :, 0, 2] = clk[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g
    def inp(t):
        return np.stack([w[6] / 16 * np.sin(2 * np.pi * NF[None] * t[:, None] + p[None]).sum(1) for w, p in zip(WANT1, ph)], 1)[:, :, None]
    s = F.CSim(99, 400, ["G1"] * n, J=[0.05975 if w[0] == "D" else 0.0 for w in WANT1], sig0=np.stack([lev[:, 0], 0 * lev[:, 0]], -1)[:, None, :], sig=sig, gsw=gsw, inp=inp, C=1, visc=True, dec=2, yref=True, R=[float(w[1]) for w in WANT1], form="density", ends="wave", graph=False, **L.mat([True] * n, n))
    s.run(int(math.ceil((Ts + 2 * 58.58 + 1.0) / s.dt))); t, y = s.series(); y = y[:, :, 0]
    Z2 = np.array([[[L.ph(t, y, E.W0, Ts + j * 58.58 + r, 1)[i] for j in range(2)] for r in (38.864, 42.864, 46.864, 50.864, 54.864)] for i in range(n)])
    print("first driver against my own set-up, 2 slots: largest difference of a phasor per row, and of the largest speed")
    for i, w in enumerate(WANT1):
        print("  %-28s seed %d size %.6f: %.1e, %.1e" % (tags[i], rows[i]["seed"], rows[i]["noiseA"], np.abs(Z[i] - Z2[i]).max(), abs(d["umax"][i] - s.umax_np()[i, 0])), "| wave %.4f %.4f" % (abs(Z[i, 1, 0]), abs(Z[i, 1, 1])))


WANT2 = [("N", 57.2, "B", .32, "x1", 3, "A", .009403, 9000000 + 50000 + 5000 + 30), ("N", 57.2, "A", .20, "x1", 1, "B", .00384, 9100000 + 50000 + 3000 + 11), ("D", 57.2, "B", .26, "x1", 8, "B", .009403, 9200000 + 50000 + 4000 + 81),
         ("N", 150, "B", .40, "x1", 2, "A", .016865, 9000000 + 70000 + 6000 + 20), ("D", 57.2, "", .14, "nf", 0, "A", 0.0, None), ("N", 100, "B", .26, "x2", 64, "B", 2 * .013009, 10000000 + 60000 + 4000 + 641), ("D", 57.2, "B", .20, "x1", 6, "A", .009403, 10100000 + 50000 + 2000 + 60)]


def second():
    import drive_rows as R2, contact_second as S
    T = R2.table(os.path.join(REV, "table_second.json")); rr = {}
    for r in R2.tuning_rows(T) + R2.test_rows(T, {("N", 100): .26, ("D", 57.2): .20}):
        rr[(r["design"], r["contact"], r["rule"], r["clock"], r["what"], r["kind"], r["pair"], r["arm"])] = r
    rows = [rr[(w[0], w[1], w[2], w[3], "test" if (w[8] or 0) >= 10000000 else "tune", w[4], w[5], w[6])] for w in WANT2]
    jf = os.path.join(REV, "t7_second.job.json"); json.dump(dict(m=1751, rows=rows), open(jf, "w"))
    src = inspect.getsource(R2.batch); assert src.count("n = 17;") == 1; ns = dict(R2.__dict__); exec(src.replace("n = 17;", "n = 2;"), ns); ns["batch"](jf, "cpu")
    d = json.load(open(os.path.join(REV, "t7_second.json")))["rows"]
    mine = [dict(cell=S.P.G1(), J=0.059611 if w[0] == "D" else 0.0, l1=[(-0.2, 0.4)[b] for b in (A if w[6] == "A" else B)], l2=[0.0] * 17, clk=dict(amp=w[3], mode="tg", win=True), noise=dict(amp=w[7], seed=w[8]) if w[7] else None, edge="E6", x=1.0, R=float(w[1])) for w in WANT2]
    e = S.Engine(mine, dev="cpu", m=1751); res = e.run(2 * 58.58 + 1.0); Z2, um, uf = S.read_rows(e, res, 2)
    print("second driver against my own set-up with contact_second.Engine, 2 slots: largest difference of a phasor per row, and of the largest speed")
    for i, w in enumerate(WANT2):
        z = np.array(d[i]["Z"]); z = z[..., 0] + 1j * z[..., 1]
        print("  %s seed %s size %.6f: %.1e, %.1e | wave %.4f %.4f" % (w[:7], rows[i]["seed"], rows[i]["noise"], np.abs(z - Z2[i]).max(), abs(d[i]["umax"] - um[i]), abs(z[0, 1]), abs(z[1, 1])))


if __name__ == "__main__":
    dict(first=first, second=second)[sys.argv[1]]()
