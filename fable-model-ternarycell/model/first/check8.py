# -*- coding: utf-8 -*-
"""Second reader: every count of the sets once more from the row files, with plain loops and Python's own numbers, written from the plan's text (PLAN8, 1.2, 1.3 and 2).  It imports nothing of the driver.  Written 27 December 2026.
usage: check8.py            reads rows\\<set>\\*.json and sets_first.json, prints the differences, writes check8.json
It also checks the rows against the plan: slot 0 (factor +1, the levels of slot 1), the level sets of the trits, the alternation of the zero cells, the factors of the inputs, 32 rows per group, all seeds different."""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); ROWS = os.path.join(HERE, "rows"); load = lambda f: json.load(open(f, encoding="utf-8")); SETS = ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40", "S-SG-85", "S-SG-40", "B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40"); END = 1          # read end 42.864
bad, seeds, biggest = [], [], [0.0]


def note(cond, text):
    if not cond:
        bad.append(text)


def same(a, b, text):
    if a is None or b is None:
        note(a is None and b is None, text + ": one is missing"); return
    d = abs(a - b); biggest[0] = max(biggest[0], d); note(d < 1e-9, "%s: %r and %r" % (text, a, b))


def levels(kind, trit, zero_high):
    if trit == 0:
        return "H" if zero_high else "L"
    return "H" if (trit == 1) == (kind == "P") else "L"


def read_rows(name):
    out = {}
    for f in sorted(os.listdir(os.path.join(ROWS, name))):
        if f.endswith(".json"):
            for r in load(os.path.join(ROWS, name, f))["rows"]:
                k = (r["what"], r["group"], r["cell"], r["kind"]); note(k not in out, "%s %s is there twice" % (name, k)); out[k] = r
                if r["noise_scale"]:
                    seeds.append(r["seed"])
    return out


def check_rows(name, rows, table):
    sw, two = name.startswith("S-"), name.startswith("B2")
    for (what, g, c, kind), r in rows.items():
        t, lv, f, x = r["trit"], r["levels"], r["g"], r["input"]; w = "%s %s group %d cell %d %s" % (name, what, g, c, kind)
        note(len(t) == len(lv) == len(f) == len(x) == 17 and f[0] == 1.0 and lv[0] == lv[1] and x[0] is None, w + ": slot 0"); note(r["noise_scale"] == {"tune_nf": 0, "tune_n1": 1, "test_n1": 1, "test_n2": 2}[what] and r["eps"] == 0.0 and not r["lost"], w + ": noise, length or lost")
        if not sw:
            note(len(set(t)) == 1 and len(set(lv)) == 1, w + ": the weight moves"); before = sum(1 for d in range(1, c) if rows[what, g, d, kind]["trit"][1] == 0); note(lv[1] == levels(kind, t[1], before % 2 == 0), w + ": level set")
        for k in range(1, 17):
            if sw:
                note(lv[k] == levels(kind, t[k], (c + k) % 2 == 0), w + ": level set in slot %d" % k)
            if two:
                m = {0: 0.0, 1: table["g_1"], 2: table["g_2"], 3: 1.0}[abs(x[k])]; want = m if "OO" in name else math.copysign({1: table["g_1"], 3: 1.0}[abs(x[k])], x[k])
            else:
                want = float(x[k]) if "OO" in name else 2.0 * x[k] - 1.0
            note(f[k] == want, w + ": factor in slot %d" % k)
        o = rows.get((what, g, c, "N" if kind == "P" else "P")); note(o is not None and o["g"] == f and o["trit"] == t and o["input"] == x, w + ": the other arm of the cell")
    for (what, g) in {(k[0], k[1]) for k in rows}:
        note(sum(1 for k in rows if k[:2] == (what, g)) == 32, "%s %s group %d has not 32 rows" % (name, what, g))


y_of = lambda r, k: complex(r["y_re"][END][k], r["y_im"][END][k]) if r["y_re"][END][k] is not None else None


def axis(rows):
    s = {}
    for (what, g, c, kind), r in rows.items():
        if what == "tune_nf":
            for k in range(1, 17):
                if abs(r["g"][k]) == 1.0:
                    s.setdefault(kind + r["levels"][k], []).append(y_of(r, k) / r["g"][k])
    a = {k: complex(math.fsum(v.real for v in x) / len(x), math.fsum(v.imag for v in x) / len(x)) for k, x in s.items()}; S = ((a["PH"] + a["NL"]) - (a["PL"] + a["NH"])) / 2
    return math.atan2(S.imag, S.real), abs(S)


def read(rows, what, first_cell, K, slot, theta, s, unit):
    """v, count and number of non-zero cells of one read; cells are numbered through all groups from 0"""
    Z, c, n = 0j, 0, 0
    for m in range(first_cell, first_cell + K):
        g, cell = m // 16 + 1, m % 16 + 1; p, q = rows[what, g, cell, "P"], rows[what, g, cell, "N"]; Z += y_of(p, slot) + y_of(q, slot); x = p["input"][slot]; t = p["trit"][slot]; n += t != 0; c += t * (x if unit == 3 or unit == "b" else 2 * x - 1)
    v = (Z.real * math.cos(theta) + Z.imag * math.sin(theta)) / s
    return (v * 3 if unit == 3 else v), c, n


def nearest_of_parity(v, n):
    b = int(math.floor(v)); return min((x for x in range(b - 3, b + 5) if (x - n) % 2 == 0), key=lambda x: abs(x - v))


def main(file="sets_first.json", names=SETS):
    F = load(os.path.join(HERE, file)); done, reads = [], 0; tab = load(os.path.join(HERE, "table8.json"))["tables"]; axes = {}
    for name in names:
        e = [x for x in F["sets"] if x["name"] == name]
        if not e:
            continue
        e = e[0]; rows = read_rows(name); fr = {"85": "0.85", "40": "0.40"}[name[-2:]]; check_rows(name, rows, tab[fr]); own = name if name[0] in "RS" else ("R-OO" if "OO" in name else "R-SG") + name[-3:]; axes[own] = axes.get(own) or axis(rows if own == name else read_rows(own)); th, s = axes[own]; unit = 3 if name.startswith("B2") else "b" if "OO" in name else "s"
        same(math.degrees(th), e["theta_deg"], name + " theta"); same(s, e["step"], name + " step"); groups = {w: max(k[1] for k in rows if k[0] == w) for w in {k[0] for k in rows}}
        for p in e["per_K"]:
            K = p["K"]
            for what in ("tune_nf", "tune_n1", "test_n1", "test_n2"):
                entry = p.get("noise_free") if what == "tune_nf" else p.get("tuning_with_noise") if what == "tune_n1" else next((t for t in p["tests"] if t["noise_scale"] == int(what[-1])), None)
                if entry is None or what not in groups:
                    continue
                wp = wq = 0; d, sp, low1, low2 = [], [], 9.0, 9.0
                for f in range(0, groups[what] * 16 // K):
                    for k in range(1, 17):
                        v, c, n = read(rows, what, f * K, K, k, th, s, unit); a, b = math.floor(v + 0.5), nearest_of_parity(v, n); wp += a != c; wq += b != c; d.append(v - c)
                        if a == c:
                            low1 = min(low1, 1 - 2 * abs(v - c))
                        if b == c:
                            low2 = min(low2, 1 - abs(v - c))
                        if what == "tune_n1":
                            sp.append(v - read(rows, "tune_nf", f * K, K, k, th, s, unit)[0])
                w = "%s K %d %s" % (name, K, what); reads += len(d); oo = "OO" in name; note(wp == entry["wrong_plain"] and (entry["wrong_parity"] is None if oo else wq == entry["wrong_parity"]), "%s: wrong %d, %d here and %s, %s in the driver" % (w, wp, wq, entry["wrong_plain"], entry["wrong_parity"]))          # parity: signed inputs only
                if what == "tune_n1":
                    r = math.sqrt(math.fsum(x * x for x in sp) / len(sp)); same(r, p["spread"], w + " spread"); same(0.5 / r, p["F_plain"], w + " F plain"); same(None if oo else 1 / r, p["F_parity"], w + " F parity"); note(len(sp) == p["tuning_reads"], w + " reads")
                else:
                    note(len(d) == entry["reads"], w + " reads"); same(max(abs(x) for x in d), entry["largest_abs_v_minus_c"], w + " largest"); same(math.sqrt(math.fsum(x * x for x in d) / len(d)), entry["rms_v_minus_c"], w + " rms"); same(math.fsum(d) / len(d), entry["mean_v_minus_c"], w + " mean")
                    if what != "tune_nf":
                        same(low1, entry["lowest_right_plain"], w + " lowest right plain"); same(None if oo else low2, entry["lowest_right_parity"], w + " lowest right parity")
        done.append("%s (%d rows)" % (name, len(rows))); print(done[-1], "differences so far", len(bad), flush=True)
    note(len(set(seeds)) == len(seeds), "seeds are not all different"); text = "%s: %d reads counted again with plain loops; largest difference of a number %.1e; rows against the plan and seeds (%d, all different): %d complaints" % (", ".join(done), reads, biggest[0], len(set(seeds)), len(bad))
    json.dump(dict(passed=not bad, detail=text, complaints=bad[:50], time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "check8.json" if file == "sets_first.json" else "check8_base.json"), "w", encoding="utf-8"), indent=1); print(text, bad[:10])


if __name__ == "__main__":
    main(*([sys.argv[1], sys.argv[2:]] if len(sys.argv) > 2 else []))          # check8.py sets_base.json S-SG-85 ...: these sets alone, against another file of the driver
