# -*- coding: utf-8 -*-
"""A second count of the half adder's results, written from the read rules alone (../MODEL.md, section 9), not from Part V's readers
(../ha/ha_tab.py, ../va/va_tab.py).  Standard library only.  The right answers are not typed in: they follow from the circuit as it stands in the
result file (who feeds whom, which link is the NOT), by taking majorities level by level; a check compares them with the truth table.

usage: recount.py            counts every half-adder result in ../ha and ../va (Part V as stored) and in out/first/<form>, out/second/<form>;
                             writes recount.json and prints one line per job and noise level"""
import cmath
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
CEILING = 0.429


def majority_logic(sources, links, ncell, nslot):
    """sources: {cell: [bits]}, links: [(from, to, phase in degrees)]; returns {cell: [+1/-1 per slot]}"""
    val = {c: [1 if b > 0 else -1 for b in bits] for c, bits in sources.items()}
    todo = [c for c in range(ncell) if c not in val]
    while todo:
        done = []
        for c in todo:
            inn = [(a, ph) for a, b, ph in links if b == c]
            assert inn, "cell without input"
            if all(a in val for a, _ in inn):
                out = []
                for j in range(nslot):
                    s = sum(val[a][j] * (1 if abs(ph % 360 - 270) < 1 else -1) for a, ph in inn)      # 270 deg passes the bit, 450 deg (= 90) inverts it
                    assert s != 0
                    out.append(1 if s > 0 else -1)
                val[c] = out; done.append(c)
        assert done
        todo = [c for c in todo if c not in done]
    return val


def tally():
    return dict(rows=0, slots=0, umax=0.0, umax_cell=None, dead=0, wrong={}, lowest={}, wrong_by_input={}, levels={})


def add(t, outputs, levels, truth, a, b, umax, cellname, dead):
    n = len(a)
    t["rows"] += 1; t["slots"] += n; t["dead"] += int(dead)
    for c, u in umax.items():
        if not u <= t["umax"]:
            t["umax"] = u; t["umax_cell"] = cellname[c]
    for name, c in outputs.items():
        w = t["wrong"].setdefault(name, 0); low = t["lowest"].get(name)
        for j in range(n):
            right = levels[c][j] * truth[c][j]
            if dead or not math.isfinite(right) or right <= 0:
                w += 1
                if name.startswith("SUM"):
                    k = "%d%d" % (a[j] > 0, b[j] > 0); t["wrong_by_input"][k] = t["wrong_by_input"].get(k, 0) + 1
            elif low is None or right < low:
                low = right
        t["wrong"][name] = w; t["lowest"][name] = low


def truth_table(outputs, truth, a, b):
    for j in range(len(a)):
        x, y = a[j] > 0, b[j] > 0
        want = {"CARRY": x and y, "SUM": x != y, "OR": x or y}
        for name, c in outputs.items():
            assert (truth[c][j] > 0) == want[name.split()[0]], "truth table"


OUT1 = {"CARRY gate": 4, "CARRY f1": 8, "CARRY f2": 9, "OR gate": 5, "SUM gate": 7, "SUM f1": 10, "SUM f2": 11}
NAME1 = "a b T F AND OR F2 XOR C1 C2 S1 S2".split()


def first(fn, jobs):
    """first code: axis and unit from the noise-free row of the same file, cell 0 (input a)"""
    d = json.load(open(fn))
    if d.get("C") != 12:
        return None
    job = None
    for jd in jobs:
        p = os.path.join(jd, d["job"] + ".json")
        if os.path.exists(p):
            job = json.load(open(p)); break
    assert job and len(job["rows"]) == len(d["runs"])
    zero = [r for r in d["runs"] if r["noiseA"] == 0][0]
    bits = [s[0] for s in zero["sets"]]
    m = sum(b * complex(x, y) for b, x, y in zip(bits, zero["Zre"][0], zero["Zim"][0])) / len(bits)
    unit, turn = abs(m), cmath.exp(-1j * cmath.phase(m))
    groups = {}
    for r, jr in zip(d["runs"], job["rows"]):
        assert r["noiseA"] == jr["noiseA"] and r["p"] == jr["p"] and r["sets"] == jr["sets"]
        n = d["nslots"]
        truth = majority_logic({s[2]: s[0] for s in jr["streams"]}, [(l[0], l[1], ph) for l, ph in zip(job["links"], jr["deg"])], 12, n)
        a, b = [s[0] for s in r["sets"]], [s[1] for s in r["sets"]]
        truth_table(OUT1, truth, a, b)
        lev = [[(complex(x, y) * turn).real / unit for x, y in zip(r["Zre"][c], r["Zim"][c])] for c in range(12)]
        t = groups.setdefault(round(r["noiseA"] / 0.0038), tally())
        add(t, OUT1, lev, truth, a, b, dict(enumerate(r["umax"])), NAME1, r["dead"])
    return dict(code="first", job=d["job"], grid="MC%d" % d["N"], p=d["runs"][0]["p"], device=d.get("device"), axis_deg=math.degrees(cmath.phase(m)), unit=unit, noise=groups)


NAMES2 = {"CARRY gate": "AND", "CARRY f1": "c2", "CARRY f2": "c3", "OR gate": "OR", "SUM gate": "XOR", "SUM f1": "s3", "SUM f2": "s4"}


def second_axis(files):
    """second code: axis from the source of the noise-free plain row (first 8 slots), unit = median |level| of its first follower; per depth and grid"""
    ax = {}
    for fn in files:
        d = json.load(open(fn)); cfg = d["cfg"]
        if cfg.get("cell", "222") != "222" or not cfg["tag"].startswith("A_n0"):
            continue
        for ci, c in enumerate(cfg["circuits"]):
            if c.get("kind") == "ref" and not c.get("noise"):
                rr = {r["name"]: r for r in d["rows"] if r["ci"] == ci}
                z = [complex(*s["zh"]) for s in rr["s"]["slots"][:8]]
                turn = sum(b * x for b, x in zip(rr["s"]["bits"][:8], z))
                turn = turn.conjugate() / abs(turn)
                lv = sorted(abs((complex(*s["zh"]) * turn).real) for s in rr["c1"]["slots"][:8])
                ax[(round(c["p"], 6), cfg.get("nc", 240))] = (turn, 0.5 * (lv[3] + lv[4]))
    return ax


def second(fn, ax):
    d = json.load(open(fn)); cfg = d["cfg"]
    if cfg.get("cell", "222") != "222" or not any(c.get("kind") == "HA" for c in cfg["circuits"]):
        return None
    groups = {}; p = None
    for ci, c in enumerate(cfg["circuits"]):
        if c.get("kind") != "HA":
            continue
        key = (round(c["p"], 6), cfg.get("nc", 240))
        if key not in ax:
            return None
        turn, unit = ax[key]; p = c["p"]
        name = [x["name"] for x in c["cells"]]; n = cfg["nslots"]
        truth = majority_logic({i: x["bits"] for i, x in enumerate(c["cells"]) if "bits" in x},
                               [(name.index(s), i, ph) for i, x in enumerate(c["cells"]) for s, _, ph in x.get("ins", [])], len(name), n)
        rr = {r["name"]: r for r in d["rows"] if r["ci"] == ci}
        outs = {k: name.index(v) for k, v in NAMES2.items()}
        a, b = rr["a"]["bits"], rr["b"]["bits"]
        truth_table(outs, truth, a, b)
        lev = [[(complex(*s["zh"]) * turn).real / unit if s else float("nan") for s in rr[x]["slots"]] for x in name]
        t = groups.setdefault(round(c.get("noise", 0) / 0.00384), tally())
        add(t, outs, lev, truth, a, b, {i: rr[x]["umax_run"] for i, x in enumerate(name)}, name, any(r["bad"] for r in rr.values()))
    return dict(code="second", job=cfg["tag"], grid="RM%d" % cfg.get("nc", 240), p=p, device=cfg.get("device", "cpu"), axis_deg=-math.degrees(cmath.phase(turn)), unit=unit, noise=groups)


def main():
    res = []
    jobs = [os.path.join(PACK, "ha", x) for x in ("jobs", "r11_jobs")]
    sets = [("as stored", [os.path.join(PACK, "ha", x) for x in ("res", "r11_out")], os.path.join(PACK, "va"))]
    for f in ("both", "density", "pressure", "both_end"):
        sets.append((f, [os.path.join(HERE, "out", "first", f)], os.path.join(HERE, "out", "second", f)))
    for form, firsts, sec in sets:
        for fd in firsts:
            for fn in sorted(glob.glob(os.path.join(fd, "*ha1*_f0*.json"))):
                if os.path.basename(fn).startswith("tab_"):
                    continue
                r = first(fn, jobs)
                if r:
                    r.update(form=form, file=os.path.relpath(fn, HERE).replace("\\", "/")); res.append(r)
            for fn in sorted(glob.glob(os.path.join(fd, "r11_scan*.json"))):
                r = first(fn, jobs); r.update(form=form, file=os.path.relpath(fn, HERE).replace("\\", "/")); res.append(r)
        files = [f for f in sorted(glob.glob(os.path.join(sec, "va_circ_A_*.json"))) if not f.endswith("_tab.json")]
        ax = second_axis(files)
        for fn in files:
            r = second(fn, ax)
            if r:
                r.update(form=form, file=os.path.relpath(fn, HERE).replace("\\", "/")); res.append(r)
    for r in res:
        for nA, t in sorted(r["noise"].items()):
            t["margin_pct"] = 100 * (1 - t["umax"] / CEILING)
            w, lo = t["wrong"], t["lowest"]
            print("%-9s %-6s %-28s %-5s p %.4f noise x%d rows %3d slots %4d | wrong CARRY %d/%d/%d OR %d SUM %d/%d/%d | umax %.4f (%s) margin %5.1f %% | lowest right: CARRY %.2f; %.2f  OR %.2f  SUM %.2f; %.2f; %.2f%s" % (
                r["form"], r["code"], r["job"], r["grid"], r["p"], nA, t["rows"], t["slots"], w["CARRY gate"], w["CARRY f1"], w["CARRY f2"], w["OR gate"], w["SUM gate"], w["SUM f1"], w["SUM f2"],
                t["umax"], t["umax_cell"], t["margin_pct"], lo["CARRY gate"], lo["CARRY f2"], lo["OR gate"], lo["SUM gate"], lo["SUM f1"], lo["SUM f2"], "  DEAD ROWS %d" % t["dead"] if t["dead"] else ""))
    json.dump(res, open(os.path.join(HERE, "recount.json"), "w", newline="\n"), indent=1)
    print("%d results counted; written: recount.json" % len(res))


if __name__ == "__main__":
    main()
