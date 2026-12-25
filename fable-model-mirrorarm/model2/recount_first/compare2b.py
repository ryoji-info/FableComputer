# -*- coding: utf-8 -*-
"""compare2b.py - step 3, second part:
 (a) the driver's keys inside the variants (tuning of 'twice the cells', noise-free pair and axes of 'kappa 1'),
 (b) b_finehalf.json (counts of fine_ and finehalf_P6N-G), lost rows with their times,
 (c) the bridge pairs with one change at a time (rows\\bridge_*.json against one_change_at_a_time),
 (d) wave_unequal_part_VI_read from the stored Part VI read Y,
 (e) which definition gives the driver's sizes, angle and wave to the last digit."""
import json
import os

import numpy as np

import reader2 as R

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
J = lambda p: json.load(open(p, encoding="utf-8"))
mine = {s["name"]: s for s in J(os.path.join(HERE, "recount_first.json"))["sets"]}
drv = J(os.path.join(FIRST, "result_first.json"))["sets"]
b1 = [x for x in J(os.path.join(FIRST, "stageB_first.json"))["B1"] if "name" in x]
worst = {}
n = 0


def cmp(what, x, y, where):
    global n
    n += 1
    if x is None or y is None:
        d = 0.0 if x is y else 9e9
    else:
        d = abs(float(x) - float(y))
    if d > worst.get(what, (-1,))[0]:
        worst[what] = (d, where, x, y)


def cmp_clock(c, q, w):
    for k in ("clock", "read_end", "slots_tuning", "rows_lost_tuning", "admissible"):
        cmp("equal: " + k, c[k], q[k], w)
    for k in ("wrong_tuning", "wrong_noise_free"):
        for o in R.OUT:
            cmp("equal: " + k, c[k][o], q[k][o], w)
    for k in ("margin", "F"):
        for o in R.OUT:
            cmp(k, c[k][o], q[k][o], w)
    for k in ("speed_noise_free", "density_min_noise_free", "speed_with_noise", "density_min_with_noise"):
        cmp(k, c[k], q[k], w)
    for k in ("size0", "size1", "angle_deg", "wave_unequal"):
        cmp(k + " (definition)", c[k], q[k], w)
    cmp_axes(c["axes"], q["axis_deg"], q["threshold"], q["margin"], w)


def cmp_axes(a, deg, c, m, w):
    for o, q in (("SUM", "S"), ("CARRY", "C"), ("OR", "O")):
        cmp("axis", (a["th_" + q] - deg[o] + 180) % 360 - 180, 0.0, w)
        cmp("threshold", a["c_" + q], c[o], w)
        cmp("margin", a["m_" + q], m[o], w)


def cmp_test(t, q, w):
    for k in ("pairs", "slots_planned", "slots_read", "rows_lost", "slots_lost", "read_end"):
        cmp("equal: " + k, t[k], q[k], w)
    for o in R.OUT:
        cmp("equal: wrong", t["wrong"][o], q["wrong"][o], w)
        for k in ("lowest_right", "F", "spread"):
            cmp(k, t[k][o], q[k][o], w)
    for k in ("speed_with_noise", "density_min_with_noise"):
        cmp(k, t[k], q[k], w)


# (a)
for s in drv + b1:
    for t in s["tests"]:
        q = [x for x in mine[s["name"]]["tests"] if (x["clock"], x["noise_scale"], x["variant"]) == (t["clock"], t["noise_scale"], t["variant"])][0]
        w = s["name"] + " " + t["variant"]
        if "tuning" in t:
            cmp_clock(t["tuning"], q["tuning_of_the_variant"], w)
        if "noise_free" in t:
            f = q["noise_free_of_the_variant"]
            cmp("wave_unequal (definition)", t["noise_free"]["wave_unequal"], f["sizes"]["wave_unequal"], w)
            for o in R.OUT:
                cmp("margin", t["noise_free"]["margin"][o], f["margin"][o], w)
            cmp("speed_noise_free", t["noise_free"]["speed"], f["speed"], w)
            cmp("density_min_noise_free", t["noise_free"]["density_min"], f["density_min"], w)
            cmp_axes(t["axes"], f["axis_deg"], f["threshold"], f["margin"], w)
        cmp("equal: number of wrong slots listed", len(t["wrong_slots"]), len(q["wrong_slots_pair_slot_output"]), w)
# (b)
fh = J(os.path.join(FIRST, "b_finehalf.json"))
for f, label in (("fine_P6N-G.json", "twice the cells"), ("finehalf_P6N-G.json", "twice the cells, half the time step of that grid")):
    q = [x for x in mine["P6N-G"]["tests"] if x["variant"] == label][0]
    cmp_clock(fh[f]["tuning"], q["tuning_of_the_variant"], f)
    cmp_test(fh[f]["test"], q, f)
print("lost rows, from the row files (tag, time of the loss, slots of the pair that were read at the read end of the test):")
for s in drv + b1:
    for t in s["tests"]:
        if t["lost_rows"]:
            print("   driver: %s '%s' %s" % (s["name"], t["variant"], t["lost_rows"]))
for f in sorted(os.listdir(os.path.join(FIRST, "b_rows")) + os.listdir(os.path.join(FIRST, "rows"))):
    if f.startswith("bridge"):
        continue
    p = os.path.join(FIRST, "b_rows" if "P6" in f else "rows", f)
    d = J(p)
    for k, x in enumerate(d["lost"]):
        if x:
            t = d["lost_at"][k]
            print("   mine:   %s %s lost at %.4f = %.3f units after the start of slot %d; hmin %s umax %s" % (f, d["job"]["rows"][k]["tag"], t, (t - 150) % 58.58, int((t - 150) // 58.58), d["hmin"][k], d["umax"][k]))
# (c)
for s in drv[:2]:
    b = J(os.path.join(FIRST, "rows", "bridge_%s.json" % s["name"]))
    assert len(b["variants"]) == len(s["one_change_at_a_time"])
    for v, d in zip(b["variants"], s["one_change_at_a_time"]):
        assert v["variant"] == d["variant"] and v["rows"][0].endswith("_A_nf") and v["rows"][1].endswith("_B_nf")
        Z = np.array(v["Z"]["re"]) + 1j * np.array(v["Z"]["im"])
        Z1 = np.array(v["Z1"]["re"]) + 1j * np.array(v["Z1"]["im"])
        j = R.READ_ENDS.index(d["read_end"])
        q = R.noise_free(Z[0, j, 1:], Z[1, j, 1:])
        w = "bridge %s '%s'" % (s["name"], v["variant"])
        for o in R.OUT:
            cmp("margin", d["margin"][o], q["cal"][o][2], w)
            cmp("equal: wrong", 0, q["wrong"][o], w)
        for k in ("size0", "size1", "angle_deg", "wave_unequal"):
            cmp(k + " (definition)", d[k], q["sizes"][k], w)
        cmp("speed_noise_free", d["speed"], max(v["umax"]), w)
        cmp("density_min_noise_free", d["density_min"], min(v["hmin"]), w)
        print("   %-70s wave %.4f margin of SUM %.4f speed %.4f density %.4f read end %.3f" % (w, q["sizes"]["wave_unequal"], q["cal"]["SUM"][2], max(v["umax"]), min(v["hmin"]), d["read_end"]))
# (d) and (e)
names = ["mean of the sizes, both arms (mine)", "size of the mean phasor, both arms", "mean of the sizes, arm A", "size of the mean phasor, arm A",
         "mean of the sizes, arm B", "size of the mean phasor, arm B"]
dev = {k: 0.0 for k in names}
dw = {k: 0.0 for k in ("mean |Z_A - Z_B| over unequal bits (mine)", "distance of the mean phasors, both arms", "distance of the mean phasors, arm A", "distance of the mean phasors, arm B",
                       "|mean of Z_D signed|")}
da = {k: 0.0 for k in ("both arms (mine)", "arm A", "arm B")}
for s in drv + b1:
    folder = "b_rows" if s["name"].startswith("P6") else "rows"
    name = s.get("same_rows_as", s["name"])
    job, rows = R.load(os.path.join(FIRST, folder, "tune_%s.json" % name))
    joby, rowsy = R.load(os.path.join(FIRST, folder, "tune_%s.json" % name), key="Y")
    for c in s["clocks"]:
        j = R.READ_ENDS.index(c["read_end"])
        g = lambda rr, arm: [r for r in rr if r["desc"]["arm"] == arm and r["desc"]["clock"] == c["clock"] and r["desc"]["noise_scale"] == 0][0]["Z"][j, 1:]
        za, zb = g(rows, "A"), g(rows, "B")
        a, b = R.a16.astype(bool), R.b16.astype(bool)
        z, bit = np.concatenate([za, zb]), np.concatenate([a, b])
        cases = [np.abs(z), None, np.abs(za), None, np.abs(zb), None]
        for i, (x, y) in enumerate(((z, bit), (z, bit), (za, a), (za, a), (zb, b), (zb, b))):
            v = [np.abs(x[~y]).mean(), np.abs(x[y]).mean()] if i % 2 == 0 else [abs(x[~y].mean()), abs(x[y].mean())]
            dev[names[i]] = max(dev[names[i]], abs(v[0] - c["size0"]), abs(v[1] - c["size1"]))
        ne = a != b
        sign = np.where(a[ne], 1, -1)
        for k, v in zip(dw, (np.abs((za - zb)[ne]).mean(), abs(z[bit].mean() - z[~bit].mean()), abs(za[a].mean() - za[~a].mean()), abs(zb[b].mean() - zb[~b].mean()),
                             abs(((za - zb)[ne] * sign).mean()))):
            dw[k] = max(dw[k], abs(v - c["wave_unequal"]))
        for k, v in zip(da, (np.angle(z[bit].mean() / z[~bit].mean()), np.angle(za[a].mean() / za[~a].mean()), np.angle(zb[b].mean() / zb[~b].mean()))):
            da[k] = max(da[k], abs(np.degrees(v) - c["angle_deg"]))
        ya, yb = g(rowsy, "A"), g(rowsy, "B")
        for k, v in (("mean", np.abs((ya - yb)[ne]).mean()), ("arm B", abs(yb[b].mean() - yb[~b].mean()))):
            cmp("wave by Part VI's read, definition '%s'" % k, c["wave_unequal_part_VI_read"], v, "%s %.3f" % (s["name"], c["clock"]))
print("\n%d numbers compared; largest differences:" % n)
for k, v in worst.items():
    print("   %-52s %.3g   at %s  (%s, %s)" % (k, v[0], v[1], v[2], v[3]))
print("\nlargest difference of the driver's sizes from each definition:", {k: float("%.2g" % v) for k, v in dev.items()})
print("largest difference of the driver's wave from each definition:", {k: float("%.2g" % v) for k, v in dw.items()})
print("largest difference of the driver's angle from each definition:", {k: float("%.2g" % v) for k, v in da.items()})
