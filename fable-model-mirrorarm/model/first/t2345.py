# -*- coding: utf-8 -*-
"""Tests 2 to 5 of the plan's stage 1.      usage:  t2345.py cpu|card 2|3|4|5 [...]       (card: only through with_gpu.py)
2  form V on the quarter cell against the reference's stored states held_swing_N.json (N, clock 0.400, one R, 57.2 and 150 ohm um), wave for unequal bits within 2 %
3  mirrored arm at the clock 0.002 (TL and TR in antiphase, form P, no contact, each bit level held) against the quarter cell with the ideal source end, within 1 %
4  charge of the mirrored arm: constant without a contact; with a contact it changes by the time integral of the shunt current
5  thermal noise at rest, cell 1 um wide: quarter cell against the reference (0, 57.2, 150 ohm um), mirrored arm against the linear value"""
import json
import math
import os
import sys
import time

import numpy as np

import cellmodel as M

HERE = M.HERE
Q, A = M.Geo("quarter"), M.Geo("mirror")
B0, B1 = -0.20, 0.40
qrow = lambda clk, lev, form="P", **kw: dict(form=form, fast={"T": clk}, lv0={"S1": lev}, lv1={"S1": lev}, **kw)
mrow = lambda clk, lev, form="P", **kw: dict(form=form, fast={"TL": -clk, "TR": clk}, lv0={"Si": lev}, lv1={"Si": lev}, **kw)
CON = dict(none=(0.0, 0.0), c50=(0.1650, 50.0), c220=(0.7258, 220.0))


def engine(dev):
    if dev == "cpu":
        import msim
        msim.torch.set_num_threads(2)
        return msim
    import card
    return card


def store(n, dev, d):
    d.update(test=n, device=dev, time=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(d, open(os.path.join(HERE, "t%d_%s.json" % (n, dev)), "w"), indent=1)
    print("test %d (%s): %s" % (n, dev, "passed" if d["passed"] else "FAILED"), flush=True)


def test2(dev):
    X = engine(dev); ref = [r for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contact", "ref2", "held_swing_N.json"), encoding="utf-8"))["rows"] if r["law"] == 0 and r["R"] in (57.2, 100.0, 150.0)]
    want = [(r["R"], r["clock"], r["swing"]) for r in ref]; ends = ("density", "pressure")
    rows = [qrow(c, lv, "V" if s == "voltage" else "P", R=R, end=e) for e in ends for R, c, s in want for lv in (B0, B1)]
    r = X.run(M.Job(Q, rows, nslots=3)); z = r["Z"][:, 1, 2].reshape(2, len(want), 2); u = r["umax"].reshape(2, len(want), 2).max(-1); out = []
    print("read end 42.864, third slot; reference: third program, 100 cells\n| R | clock | form | source end | sizes bit 0, 1 | angle | wave for unequal bits | reference | ratio | speed (reference) |\n|---|---|---|---|---|---|---|---|---|---|")
    for i, w in enumerate(ref):
        for e in (0, 1):
            a, b = z[e, i]; d = abs(b - a); f = "V" if w["swing"] == "voltage" else "P"
            out.append(dict(R=w["R"], clock=w["clock"], form=f, end=ends[e], size0=abs(a), size1=abs(b), angle_deg=float(np.degrees(np.angle(b / a))), unequal=d, reference=w["unequal"], ratio=d / w["unequal"], speed=u[e, i], reference_speed=w["speed"]))
            if w["clock"] in (0.14, 0.32, 0.4):
                print("| %g | %.3f | %s | %s | %.4f, %.4f | %.2f | %.5f | %.5f | %.4f | %.4f (%.4f) |" % (w["R"], w["clock"], f, ends[e], abs(a), abs(b), out[-1]["angle_deg"], d, w["unequal"], d / w["unequal"], u[e, i], w["speed"]))
    m = [x for x in out if x["clock"] == 0.4 and x["form"] == "V" and x["end"] == "density" and x["R"] in (57.2, 150.0)]
    store(2, dev, dict(rows=out, asked=m, passed=bool(all(abs(x["ratio"] - 1) < 0.02 for x in m)), seconds=r["seconds"]))


def test3(dev):
    X = engine(dev); out = []; a = X.run(M.Job(Q, [qrow(0.002, lv, f) for f in "PV" for lv in (B0, B1, 0.0)], nslots=3)); done = {}
    for wall in ("flux", "ghost"):
        done[wall] = X.run(M.Job(A, [mrow(0.002, lv, f) for f in "PV" for lv in (B0, B1, 0.0)], nslots=3, wall=wall))
    b = done["flux"]
    for i, (f, lv) in enumerate([(f, lv) for f in "PV" for lv in (B0, B1, 0.0)]):
        for j in (0, 1):
            zq, zm = a["Z"][i, j, 2] / 0.002, b["Z"][i, j, 2] / 0.002
            out.append(dict(form=f, level=lv, read_end=M.TR5[j], quarter=[zq.real, zq.imag], mirror=[zm.real, zm.imag], size_ratio=abs(zm) / abs(zq), distance=abs(zm - zq) / abs(zq)))
            if j == 1:
                print("form %s, level %+.2f: per unit clock, quarter %.5f at %.3f deg, mirror %.5f at %.3f deg; ratio of the sizes %.5f, distance %.5f of the size; even part of the two ends %.1e" % (
                    f, lv, abs(zq), np.degrees(np.angle(zq)), abs(zm), np.degrees(np.angle(zm)), abs(zm) / abs(zq), abs(zm - zq) / abs(zq), abs(b["Zr"][i, j, 2] + b["Zl"][i, j, 2]) / 2 / 0.002))
    d = np.abs(done["flux"]["Z"] - done["ghost"]["Z"])[:, :2, 2].max() / 0.002
    un = [abs(x["Z"][1, 1, 2] - x["Z"][0, 1, 2]) / 0.002 for x in (a, b)]
    print("wave for unequal bits per unit clock, form P: quarter %.5f, mirror %.5f, ratio %.4f\nthe two ways to close an end (flux / ghost): largest distance %.1e per unit clock" % (un[0], un[1], un[1] / un[0], d))
    P = [x for x in out if x["form"] == "P" and x["level"] != 0]
    store(3, dev, dict(rows=out, unequal_ratio=un[1] / un[0], flux_against_ghost=float(d), passed=bool(max(x["distance"] for x in P) < 0.01)))


def test4(dev):
    """strong clock, switching bits, 6 slots; no noise and thermal noise"""
    ns = 6; bits = [0, 1, 0, 1, 1, 0]; X = engine(dev); rows = []
    for c in ("none", "c50", "c220"):
        for n in (0.0, 1.0):
            rows.append(dict(form="V", fast={"TL": -0.18, "TR": 0.18}, lv0={"Si": B0}, lv1={"Si": B1}, bits=bits, gc=CON[c][0], lc=CON[c][1], noise=n, seed=791000000 + len(rows), what="%s, noise %g" % (c, n)))
    what = [r.pop("what") for r in rows]; res = {}
    rest = [float((1 + M.Job(A, [r], nslots=ns).LV[0, 0] @ M.Job(A, [r], nslots=ns).WS)[1:-1].sum()) for r in rows[:1]]
    for wall in ("flux", "ghost"):
        job = M.Job(A, rows, nslots=ns, wall=wall)
        if dev == "cpu":
            s = X.MSim(job); tr = []; k = np.zeros(1); q0 = None; qi = []
            s.go(8); q0 = s.charge() - s.qin                              # charge at the start = charge now less what came in (exact for the scheme to rounding)
            while s.n < job.nsteps:
                s.go(min(800, job.nsteps - s.n)); tr.append(s.charge()); qi.append(s.qin.copy())
            tr, qi = np.array(tr), np.array(qi)
        else:
            st, n0, tr, qi, tot = None, 0, [], [], np.zeros(job.B); w = np.full(A.NN, A.dx); w[[0, -1]] /= 2
            h0 = 1.0 + job.levels(0) @ job.WS[:, 1:-1]; q0 = h0 @ w
            step = 8000
            while n0 < job.nsteps:
                r = X.run(job, nsteps=min(step, job.nsteps - n0), state=st, n0=n0); st = r["state"]; n0 += step; tot = tot + r["qin"]; tr.append(st[:, 0] @ w); qi.append(tot.copy())
            tr, qi = np.array(tr), np.array(qi)
        res[wall] = [dict(what=what[i], start=float(q0[i]), largest_change=float(np.abs(tr[:, i] - q0[i]).max()), came_in_largest=float(np.abs(qi[:, i]).max()), largest_miss=float(np.abs(tr[:, i] - q0[i] - qi[:, i]).max())) for i in range(job.B)]
        print("end nodes by %s; clock 0.180, form V, bits %s, %d slots" % (wall, bits, ns))
        for x in res[wall]:
            print("   %-15s charge %.9f, largest change %.3e; largest charge that came in through the contact (sum over the steps) %.3e; largest difference of the two %.1e" % (x["what"], x["start"], x["largest_change"], x["came_in_largest"], x["largest_miss"]))
    f = res["flux"]
    store(4, dev, dict(rows=res, passed=bool(all(x["largest_miss"] < 1e-11 for x in f) and all(x["largest_change"] < 1e-11 for x in f[:2]))))


def rest(X, geo, states, copies, seed0, W=1.0, noise=1.0, nslots=17, **kw):
    """copies of every state at rest; returns per state: rms per quadrature, its relative chance error (from the scatter between the copies), number of reads, failed rows, speeds, lowest density"""
    rows = [dict(s, noise=noise, W=W, seed=seed0 + i * copies + c) for i, s in enumerate(states) for c in range(copies)]
    job = M.Job(geo, rows, nslots=nslots, **kw); r = X.run(job); out = []
    for i, s in enumerate(states):
        k = slice(i * copies, (i + 1) * copies); Z = r["Z"][k]; ok = ~r["dead"][k]; v = (np.abs(Z[ok]) ** 2 / 2).mean(axis=(1, 2)) * W / noise ** 2          # mean square per quadrature of each copy, brought to 1 um
        rms = math.sqrt(v.mean()) if ok.any() else float("nan")
        out.append(dict(rms=rms, chance=float(v.std(ddof=1) / math.sqrt(len(v)) / (2 * v.mean())) if ok.sum() > 1 else None, copies=copies, slots=int(ok.sum()) * nslots, reads=int(ok.sum()) * nslots * 5, rows_failed=int((~ok).sum()),
                        speed_node=float(r["umax"][k][ok].max()) if ok.any() else None, speed_mean=float(r["umean"][k][ok].max()) if ok.any() else None, lowest_density=float(r["hmin"][k].min())))
    return out, r["seconds"]


REF5 = {0: 0.008232, 57.2: 0.006870, 150: 0.005795}


def test5(dev, base=790100000):
    X = engine(dev); lin = json.load(open(os.path.join(HERE, "lin_noise.json"))); out = dict(rows=[]); t0 = time.time(); sd = base

    def go(group, geo, states, names, target, copies, W=1.0, noise=1.0, **kw):
        """target: linear value for 1 um"""
        nonlocal sd
        o, sec = rest(X, geo, states, copies, sd, W=W, noise=noise, **kw); sd += len(states) * copies
        print(group)
        for nm, x, t in zip(names, o, target):
            x.update(nm, group=group, cell=geo.kind, W_um=W, noise=noise, hold=kw.get("hold", M.HOLD), target=t, ratio=x["rms"] / t); x["passed"] = bool(abs(x["ratio"] - 1) < 0.03 + (x["chance"] or 0) and x["rows_failed"] == 0)
            print("   %-52s %.6f +- %.6f, linear value %.6f, ratio %.4f +- %.4f; %d slots, %d reads; failed %d; largest speed at a node %.3f, mean over 32 steps %.3f; lowest density %.3f" % (
                ", ".join("%s %s" % kv for kv in nm.items()), x["rms"], x["rms"] * (x["chance"] or 0), t, x["ratio"], x["ratio"] * (x["chance"] or 0), x["slots"], x["reads"], x["rows_failed"], x["speed_node"] or 0, x["speed_mean"] or 0, x["lowest_density"]), flush=True)
        out["rows"].extend(o)
        return [x["passed"] for x in o]
    print("rest, no clock, 353 K; rms per quadrature of the read phasor, brought to 1 um; copies of 17 slots with five reads each; the random numbers are held for 8 steps unless said otherwise")
    RS = list(REF5); lq = {(x["R"], x["level"]): x["model"] for x in lin["quarter"]}; lm = {(x["contact"], x["level"]): x["model"] for x in lin["mirror"]}; P = {}
    for end in ("density", "pressure"):
        P[end] = go("quarter cell, level 0, 1 um, %s kept while fluid flows out; against the reference" % end, Q, [qrow(0, 0.0, R=R, end=end) for R in RS], [dict(R=R, level=0.0, end=end) for R in RS], [REF5[R] for R in RS], 256)
    st = [(c, l) for c in CON for l in (0.0, B0, B1)]
    P["mirror"] = go("mirrored arm, 1 um; against the own linear value (lin_noise.json)", A, [mrow(0, l, gc=CON[c][0], lc=CON[c][1]) for c, l in st], [dict(contact=c, level=l) for c, l in st], [lm[k] for k in st], 128)
    for end in ("density", "pressure"):
        ql = [(R, l) for R in RS for l in (B0, B1)]
        go("quarter cell, bit levels, 1 um, %s kept; against the own linear value" % end, Q, [qrow(0, l, R=R, end=end) for R, l in ql], [dict(R=R, level=l, end=end) for R, l in ql], [lq[k] for k in ql], 128)
    for hold in (1, 2, 32):
        go("quarter cell, level 0, 1 um, density kept, random numbers held for %d step%s" % (hold, "s" * (hold > 1)), Q, [qrow(0, 0.0, R=R) for R in RS], [dict(R=R, level=0.0, end="density") for R in RS], [REF5[R] for R in RS], 64, hold=hold)
    go("quarter cell, level 0, 1 um, density kept, with a random stress at the drain node too", Q, [qrow(0, 0.0, R=R) for R in RS], [dict(R=R, level=0.0, end="density") for R in RS], [REF5[R] for R in RS], 64, stress_at_wall=True)
    go("mirrored arm, no contact, level 0, 1 um, with a random stress at the two end nodes too", A, [mrow(0, 0.0)], [dict(contact="none", level=0.0)], [lm["none", 0.0]], 64, stress_at_wall=True)
    for n in (1.0, 2.0):
        go("quarter cell, bit levels, 0.686 um, %g times thermal, density kept" % n, Q, [qrow(0, l, R=R) for R in (0, 150) for l in (B0, B1)], [dict(R=R, level=l, end="density") for R in (0, 150) for l in (B0, B1)], [lq[R, l] for R in (0, 150) for l in (B0, B1)], 64, W=0.686, noise=n)
        go("mirrored arm, bit levels, 0.686 um, %g times thermal" % n, A, [mrow(0, l, gc=CON[c][0], lc=CON[c][1]) for c in ("none", "c220") for l in (B0, B1)], [dict(contact=c, level=l) for c in ("none", "c220") for l in (B0, B1)], [lm[c, l] for c in ("none", "c220") for l in (B0, B1)], 64, W=0.686, noise=n)
    out.update(passed_density=all(P["density"]), passed_pressure=all(P["pressure"]), passed_mirror=all(P["mirror"]), seconds=time.time() - t0); out["passed"] = out["passed_density"] and out["passed_mirror"]
    print("quarter cell, density kept: %s; pressure kept: %s; mirrored arm: %s" % tuple("passed" if out[k] else "FAILED" for k in ("passed_density", "passed_pressure", "passed_mirror")))
    store(5, dev, out)

if __name__ == "__main__":
    dev = sys.argv[1]
    for n in sys.argv[2:]:
        t = time.time(); print("---------------- test %s on the %s, %s" % (n, "processor" if dev == "cpu" else "graphics processor", time.strftime("%H:%M:%S")), flush=True)
        {"2": test2, "3": test3, "4": test4, "5": test5}[n](dev); print("%.0f s" % (time.time() - t), flush=True)
