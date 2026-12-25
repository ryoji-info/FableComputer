# -*- coding: utf-8 -*-
"""The tests 1 to 5 of the plan's stage 1 with the modules of the second sitting (cell2.py, card2.py or msim2.py): the read of the added part A.
usage:  t_second.py card|cpu 1|2|3|4|5a|5b|5c [...]     (card: only through with_gpu.py)       writes t_second_<n>_<device>.json
1  the contact test's held states of this code (quarter cell; R = 0, 57.2, 150 ohm um): Part VI's read y must be the stored one; beside it the read of part A
2  form V, quarter cell, against the reference's held_swing_N.json at the clock 0.400
3  mirrored arm at the clock 0.002 against the quarter cell with the ideal source end
4  charge of the mirrored arm (card: in pieces of 8000 steps)
5a thermal noise at rest, quarter cell, base grid and twice the cells;  5b mirrored arm, base grid;  5c mirrored arm, twice the cells"""
import json
import math
import os
import sys
import time

import numpy as np

import cell2 as M2
import cellmodel as M

HERE = M.HERE; Q, A = M.Geo("quarter"), M.Geo("mirror"); B0, B1 = -0.20, 0.40; CON = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0))
qrow = lambda clk, lev, form="P", **kw: dict(form=form, fast={"T": clk}, lv0={"S1": lev}, lv1={"S1": lev}, **kw)
mrow = lambda clk, lev, form="P", **kw: dict(form=form, fast={"TL": -clk, "TR": clk}, lv0={"Si": lev}, lv1={"Si": lev}, **kw)
load = lambda p: json.load(open(p, encoding="utf-8"))


def engine(dev):
    if dev == "cpu":
        import msim2
        msim2.torch.set_num_threads(2); return msim2
    import card2
    return card2


def store(n, dev, d):
    d.update(test=n, device=dev, modules="second sitting: cell2.py, " + ("msim2.py" if dev == "cpu" else "card2.py"), time=time.strftime("%Y-%m-%d %H:%M:%S")); json.dump(d, open(os.path.join(HERE, "t_second_%s_%s.json" % (n, dev)), "w"), indent=1)
    print("test %s (%s, second sitting): %s" % (n, dev, "passed" if d["passed"] else "FAILED"), flush=True)


def t1(X, dev):
    old = [r for r in load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "first", "held_first.json"))["rows"] if r["design"] == "N" and r["contact"] in (0, 57.2, 150) and r["cells"] == 99 and r["variant"] in ("density", "pressure")]
    job = M2.Job(Q, [dict(form="P", fast={"T": r["clock"]}, lv0={"S1": r["level"]}, lv1={"S1": r["level"]}, R=r["R_used"], end=r["variant"]) for r in old], nslots=3); r = X.run(job); Zo = np.array([[complex(*z) for z in w["Z"]] for w in old]); add = M2.expected_difference(job)[:, :, 2]
    Y, Z = r["Y"][:, :, 2], r["Z"][:, :, 2]; d = float(np.abs(Y - Zo).max()); du = float(np.abs(r["umax"] - np.array([v["umax"] for v in old])).max()); C = np.array([v["clock"] for v in old])
    print("%d held rows: Part VI's read against the stored phasors %.1e, largest speed %.1e; read of part A less Part VI's read: largest %.5f (%.4f of the clock); less the clock's swing at the wall x nu^ s/(K + nu^ s): %.5f" % (len(old), d, du, np.abs(Z - Y).max(), (np.abs(Z - Y).max(1) / C).max(), np.abs(Z - Y - add).max()))
    key = sorted({(v["contact"], v["variant"], v["clock"]) for v in old}); un = []
    for k in key:
        i = [n for n, v in enumerate(old) if (v["contact"], v["variant"], v["clock"]) == k]
        if len(i) == 2:
            un.append(dict(R=k[0], end=k[1], clock=k[2], unequal_y=float(abs(Y[i[0], 1] - Y[i[1], 1])), unequal_A=float(abs(Z[i[0], 1] - Z[i[1], 1]))))
    print("wave for unequal bits at 42.864, part A over Part VI: smallest %.5f, largest %.5f" % (min(u["unequal_A"] / u["unequal_y"] for u in un), max(u["unequal_A"] / u["unequal_y"] for u in un)))
    store("1", dev, dict(rows=len(old), distance_y=d, distance_speed=du, unequal=un, largest_left=float(np.abs(Z - Y - add).max()), passed=bool(d < 1e-6 and not r["dead"].any())))


def t2(X, dev):
    ref = [r for r in load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref2", "held_swing_N.json"))["rows"] if r["law"] == 0 and r["R"] in (57.2, 100.0, 150.0) and r["clock"] == 0.4]
    r = X.run(M2.Job(Q, [qrow(w["clock"], lv, "V" if w["swing"] == "voltage" else "P", R=w["R"]) for w in ref for lv in (B0, B1)], nslots=3)); out = []
    for i, w in enumerate(ref):
        a, b = (r[k][2 * i:2 * i + 2, 1, 2] for k in ("Z", "Y")); out.append(dict(R=w["R"], form="V" if w["swing"] == "voltage" else "P", unequal_A=float(abs(a[1] - a[0])), unequal_y=float(abs(b[1] - b[0])), reference=w["unequal"], ratio_A=float(abs(a[1] - a[0]) / w["unequal"]), ratio_y=float(abs(b[1] - b[0]) / w["unequal"]), speed=float(r["umax"][2 * i:2 * i + 2].max()), reference_speed=w["speed"]))
        print("R %5g form %s: wave for unequal bits %.5f (part A), %.5f (Part VI's read), reference %.5f; ratios %.4f, %.4f; speed %.4f (%.4f)" % (w["R"], out[-1]["form"], out[-1]["unequal_A"], out[-1]["unequal_y"], w["unequal"], out[-1]["ratio_A"], out[-1]["ratio_y"], out[-1]["speed"], w["speed"]))
    m = [x for x in out if x["form"] == "V" and x["R"] in (57.2, 150.0)]; store("2", dev, dict(rows=out, passed=bool(len(m) == 2 and all(abs(x[k] - 1) < 0.02 for x in m for k in ("ratio_A", "ratio_y")))))


def t3(X, dev):
    st = [(f, lv) for f in "PV" for lv in (B0, B1, 0.0)]; b = X.run(M2.Job(A, [mrow(0.002, lv, f) for f, lv in st], nslots=3)); out = []
    for end in ("density", "pressure"):
        a = X.run(M2.Job(Q, [qrow(0.002, lv, f, end=end) for f, lv in st], nslots=3))
        for i, (f, lv) in enumerate(st):
            for k in ("Z", "Y"):
                q, m = a[k][i, 1, 2] / 0.002, b[k][i, 1, 2] / 0.002; out.append(dict(source_end=end, form=f, level=lv, read="part A" if k == "Z" else "Part VI", quarter=[q.real, q.imag], mirror=[m.real, m.imag], distance=float(abs(m - q) / abs(q))))
        for k in ("part A", "Part VI"):
            print("quarter cell with the %s kept, %s: distance of the mirrored arm from it, form P, bit 0, bit 1, level 0: %s; form V: %s" % (end, k, *[", ".join("%.2f %%" % (100 * x["distance"]) for x in out if x["source_end"] == end and x["read"] == k and x["form"] == f) for f in "PV"]))
    ok = {e: max(x["distance"] for x in out if x["source_end"] == e and x["form"] == "P" and x["level"] != 0) < 0.01 for e in ("density", "pressure")}
    store("3", dev, dict(rows=out, passed_density_kept=bool(ok["density"]), passed_pressure_kept=bool(ok["pressure"]), passed=bool(ok["density"]), note="asked: form P, each bit level; passed = with the contact test's form of the ideal source end (density kept while fluid flows out)")); print("   with the pressure kept: %s" % ("passed" if ok["pressure"] else "FAILED"))


def t4(X, dev):
    ns = 6; bits = [0, 1, 0, 1, 1, 0]; what = [(c, n) for c in CON for n in (0.0, 1.0)]
    job = M2.Job(A, [dict(form="V", fast={"TL": -0.18, "TR": 0.18}, lv0={"Si": B0}, lv1={"Si": B1}, bits=bits, gc=CON[c][0], lc=CON[c][1], noise=n, seed=796000000 + i) for i, (c, n) in enumerate(what)], nslots=ns)
    st, n0, tr, qi, tot = None, 0, [], [], np.zeros(job.B); w = np.full(A.NN, A.dx); w[[0, -1]] /= 2; q0 = (1.0 + job.levels(0) @ job.WS[:, 1:-1]) @ w
    while n0 < job.nsteps:
        r = X.run(job, nsteps=min(8000, job.nsteps - n0), state=st, n0=n0); st = r["state"]; n0 += 8000; tot = tot + r["qin"]; tr.append(st[:, 0] @ w); qi.append(tot.copy())
    tr, qi = np.array(tr), np.array(qi); out = []
    for i, (c, n) in enumerate(what):
        o = dict(contact=c, noise=n, start=float(q0[i]), largest_change=float(np.abs(tr[:, i] - q0[i]).max()), came_in_largest=float(np.abs(qi[:, i]).max()), largest_miss=float(np.abs(tr[:, i] - q0[i] - qi[:, i]).max())); out.append(o)
        print("contact %-4s noise %g: charge at the start %.6f, largest change %.3e, largest charge that came in through the contact %.3e, largest difference of the two %.1e" % (c, n, o["start"], o["largest_change"], o["came_in_largest"], o["largest_miss"]))
    store("4", dev, dict(rows=out, clock=0.18, form="V", bits=bits, passed=bool(all(x["largest_miss"] < 1e-11 for x in out) and all(x["largest_change"] < 1e-11 for x in out[:2]))))


REF5 = {0: 0.008232, 57.2: 0.006870, 150: 0.005795}


def rest(X, geo, k, states, target, copies, seed0, **kw):
    """copies of every state at rest, 17 slots, five reads each, 1 um wide, thermal; k: grid factor"""
    g = geo if k == 1 else M.Geo(geo.kind, N=k * geo.N); rows = [dict(s, noise=1.0, W=1.0, seed=seed0 + i * copies + c) for i, s in enumerate(states) for c in range(copies)]
    r = X.run(M2.Job(g, rows, npp=400 * k, dec=2 * k, hold=8 * k, **kw), chunk=800 * k); out = []
    for i, t in enumerate(target):
        q = slice(i * copies, (i + 1) * copies); o = dict(cells=g.N, copies=copies, reads=copies * 85, rows_failed=int(r["dead"][q].sum()), target=t, speed_any_node=float(r["umax"][q].max()), speed_40fs=float(r["umean"][q].max()), lowest_density=float(r["hmin"][q].min()))
        for name in ("Z", "Y"):
            v = (np.abs(r[name][q]) ** 2 / 2).mean(axis=(1, 2)); o[name] = dict(rms=math.sqrt(v.mean()), chance=float(v.std(ddof=1) / math.sqrt(copies) / 2 / v.mean()), ratio=math.sqrt(v.mean()) / t)
        o["passed"] = bool(o["rows_failed"] == 0 and abs(o["Z"]["ratio"] - 1) < 0.03 + o["Z"]["chance"]); out.append(o)
    return out, r["seconds"]


def t5(X, dev, what):
    lane_c = load(os.path.join(HERE, "..", "mirror", "fdt_mirror.json")) if os.path.exists(os.path.join(HERE, "..", "mirror", "fdt_mirror.json")) else None; own = load(os.path.join(HERE, "lin_noise.json")); lm = {(x["contact"], x["level"]): x["model"] for x in own["mirror"]}; out = []; sd = {"5a": 795000000, "5b": 795100000, "5c": 795200000}[what]

    def show(name, o, extra=""):
        print("%-48s %3d cells: part A %.6f, ratio %.4f +- %.4f; Part VI's y %.6f, ratio %.4f; %d reads, failed %d; speed any node %.3f, 40-fs mean %.3f %s: %s" % (name, o["cells"], o["Z"]["rms"], o["Z"]["ratio"], o["Z"]["chance"] * o["Z"]["ratio"], o["Y"]["rms"], o["Y"]["ratio"], o["reads"], o["rows_failed"], o["speed_any_node"], o["speed_40fs"], extra, "passed" if o["passed"] else "FAILED"), flush=True)
    if what == "5a":
        for k, C in ((1, 256), (2, 128)):
            for end in ("density", "pressure"):
                o, sec = rest(X, Q, k, [qrow(0, 0.0, R=R, end=end) for R in REF5], list(REF5.values()), C, sd); sd += 1000
                for R, x in zip(REF5, o):
                    x.update(geometry="quarter", R=R, level=0.0, end=end, grid_factor=k); show("quarter, R = %g, level 0, %s kept" % (R, end), x)
                out += o
        g = {(x["R"], x["end"], x["grid_factor"]): x["Z"] for x in out}; pairs = [(R, e, g[R, e, 2]["rms"] / g[R, e, 1]["rms"], math.hypot(g[R, e, 2]["chance"], g[R, e, 1]["chance"])) for R in REF5 for e in ("density", "pressure")]
        for R, e, a, b in pairs:
            print("two grids, R = %g, %s kept: 198 over 99 cells %.4f +- %.4f: %s" % (R, e, a, b, "passed" if abs(a - 1) < 0.03 + b else "FAILED"))
        store(what, dev, dict(rows=out, two_grids=[dict(R=R, end=e, ratio=a, chance=b, passed=bool(abs(a - 1) < 0.03 + b)) for R, e, a, b in pairs], passed=bool(all(x["passed"] for x in out if x["end"] == "density") and all(abs(a - 1) < 0.03 + b for _, e, a, b in pairs if e == "density")),
                                 passed_pressure_kept=bool(all(x["passed"] for x in out if x["end"] == "pressure") and all(abs(a - 1) < 0.03 + b for _, e, a, b in pairs if e == "pressure"))))
    else:
        k = 1 if what == "5b" else 2; st = [(c, l) for c in CON for l in (0.0, B0, B1)]; o, sec = rest(X, A, k, [mrow(0, l, gc=CON[c][0], lc=CON[c][1]) for c, l in st], [lm[s] for s in st], 128 if k == 1 else 96, sd)
        for (c, l), x in zip(st, o):
            v = lane_c["sigma"][c][{0.0: "level0", B0: "bit0", B1: "bit1"}[l]] if lane_c else None; x.update(geometry="mirror", contact=c, level=l, grid_factor=k, own_linear=lm[c, l], lane_C_linear=v, ratio_to_lane_C=x["Z"]["rms"] / v if v else None); show("mirror, contact %s, level %+.2f" % (c, l), x, "; over lane C's value %.4f" % x["ratio_to_lane_C"] if v else "")
        out = o; two = []
        if k == 2:
            b = {(x["contact"], x["level"]): x["Z"] for x in load(os.path.join(HERE, "t_second_5b_%s.json" % dev))["rows"]}
            for (c, l), x in zip(st, o):
                a, e = x["Z"]["rms"] / b[c, l]["rms"], math.hypot(x["Z"]["chance"], b[c, l]["chance"]); two.append(dict(contact=c, level=l, ratio=a, chance=e, passed=bool(abs(a - 1) < 0.03 + e))); print("two grids, contact %s, level %+.2f: 396 over 198 cells %.4f +- %.4f: %s" % (c, l, a, e, "passed" if two[-1]["passed"] else "FAILED"))
        store(what, dev, dict(rows=out, two_grids=two, lane_C_file=bool(lane_c), passed=bool(all(x["passed"] for x in out) and all(x["passed"] for x in two))))


if __name__ == "__main__":
    dev = sys.argv[1]; X = engine(dev)
    for n in sys.argv[2:]:
        t = time.time(); print("---------------- test %s, second sitting, on the %s, %s" % (n, "processor" if dev == "cpu" else "graphics processor", time.strftime("%H:%M:%S")), flush=True)
        t5(X, dev, n) if n[0] == "5" else {"1": t1, "2": t2, "3": t3, "4": t4}[n](X, dev); print("%.0f s" % (time.time() - t), flush=True)
