# -*- coding: utf-8 -*-
"""Second reader for set U (PLAN8, 2.3): table, trim and counted rows once more from the row files with plain loops; it imports check8.py (the second reader) and nothing of the driver.  Written 27 December 2026.
usage: check_u8.py       compares with u_first.json, writes check_u8.json"""
import cmath
import json
import math
import os
import time

import check8 as C

HERE = C.HERE; say = []


def note(cond, text):
    if not cond:
        say.append(text)


def main():
    U = C.load(os.path.join(HERE, "u_first.json"))["U"]; worst, reads = 0.0, 0
    for name, own in (("U-85", "R-SG-85"), ("U-40", "R-SG-40")):
        fr = 0.85 if name == "U-85" else 0.4; theta, s = C.axis(C.read_rows(own)); st = lambda z: z * cmath.exp(-1j * theta) / s; folder = os.path.join(C.ROWS, name); held, test, trim = {}, {}, {}
        for f in sorted(os.listdir(folder)):
            for r in C.load(os.path.join(folder, f))["rows"]:
                y = [complex(a, b) for a, b in zip(r["y_re"][1], r["y_im"][1])]
                if r["what"] == "table":
                    note(len(set(r["levels"])) == 1 and len(set(r["g"])) == 1 and "gate_levels" not in r, "table row"); held[r["kind"], r["levels"][0], r["eps"], int(r["g"][0])] = (y[3], r)
                elif r["what"] == "trim":
                    d = r["gate_levels"]["H"]["Si"] - 1.0 if "gate_levels" in r else 0.0; note("gate_levels" not in r or abs(r["gate_levels"]["L"]["Si"] + 0.2 - d) < 1e-12, "trim row: the same shift at both level sets"); trim[r["levels"][0], r["eps"], round(d, 10)] = (y[3], r); note(r["kind"] == "P" and r["g"] == [1.0] * 4, "trim row")
                else:
                    note(r["what"] == "test_n1" and r["noise_scale"] == 1 and not r["lost"], "counted row"); test[r["group"], r["cell"], r["kind"]] = (y, r)
        note(len(held) == 40, name + ": 40 held rows"); G = max(k[0] for k in test); note(len(test) == 32 * G, name + ": 32 rows per group")
        for x in U["table"]:
            if x["friction_ps"] == fr:
                worst = max(worst, abs(complex(*x["y"]) - held[x["kind"], x["level_set"], x["eps"], x["g"]][0]))
        lv = {"+1": "HL", "-1": "LH", "0 zero-high": "HH", "0 zero-low": "LL"}
        for x in U["cells"]:
            if x["friction_ps"] == fr:
                a, b = lv[x["trit"]]; z = st(held["P", a, x["eps_P"], x["g"]][0] + held["N", b, x["eps_N"], x["g"]][0]); worst = max(worst, abs(z.real - x["v"]), abs(z.imag - x["w"]))
        for x in U["trim"]:
            if x["friction_ps"] == fr:
                a = "H" if x["zero"] == "zero-high" else "L"; v = lambda q: st(q + held["N", a, 0.0, 1][0]); scan = sorted((d, v(q[0]).real) for (l, e, d), q in trim.items() if l == a and e == x["eps_P"] and abs(round(d * 40) - d * 40) < 1e-7)          # the 21 points of the scan
                note(len(scan) == 21 and scan[0][0] == -0.25 and scan[-1][0] == 0.25, "scan of the trim"); change = any(p[1] * q[1] <= 0 for p, q in zip(scan, scan[1:]))
                if x["d"] is None:
                    note(not change, "%s %s: a zero was missed" % (name, x))
                else:
                    note(change, "%s: no zero in the scan" % name); z = v(trim[a, x["eps_P"], round(x["d"], 10)][0]); note(abs(z.real) < 1e-8 and abs(z.imag - x["w_left"]) < 1e-12, "%s %s: the trimmed cell is not at zero" % (name, x))
                    p, m = (st(trim[l, x["eps_P"], round(x["d"], 10)][0] + held["N", o, 0.0, 1][0]).real for l, o in ("HL", "LH")); worst = max(worst, abs(p - x["v_plus_cell"]), abs(m - x["v_minus_cell"]))
        entry = [c for c in U["counted"] if c["name"] == name][0]
        for (g, c, k), (y, r) in test.items():                        # the rows against the plan
            t = r["trit"][1]; before = sum(1 for d in range(1, c) if test[g, d, k][1]["trit"][1] == 0); note(set(r["levels"]) == {C.levels(k, t, before % 2 == 0)} and set(r["trit"]) == {t} and r["g"][0] == 1.0 and all(r["g"][i] == 2 * r["input"][i] - 1 for i in range(1, 17)) and r["eps"] in (-0.02, -0.01, 0.0, 0.01, 0.02), "%s group %d cell %d %s" % (name, g, c, k))
        for p in entry["per_K"]:
            K = p["K"]; res = {}
            for mode in ("noise", "table"):
                plain = par = 0; d = []
                for first in range(0, 16 * G // K):
                    for i in range(1, 17):
                        z, cnt, n = 0j, 0, 0
                        for m in range(first * K, first * K + K):
                            for k in "PN":
                                y, r = test[m // 16 + 1, m % 16 + 1, k]; z += y[i] if mode == "noise" else held[k, r["levels"][i], r["eps"], int(r["g"][i])][0]
                            t = r["trit"][i]; n += t != 0; cnt += t * int(r["g"][i])
                        v = st(z).real; plain += math.floor(v + 0.5) != cnt; par += C.nearest_of_parity(v, n) != cnt; d.append(v - cnt)
                res[mode] = (plain, par, math.sqrt(math.fsum(x * x for x in d) / len(d)), math.fsum(d) / len(d), len(d)); reads += len(d)
            for mode, e in (("noise", p["tests"][0]), ("table", p["noise_free"])):
                r = res[mode]; note((r[0], r[1], r[4]) == (e["wrong_plain"], e["wrong_parity"], e["reads"]), "%s K %d %s: %s" % (name, K, mode, r)); worst = max(worst, abs(r[2] - e["rms_v_minus_c"]), abs(r[3] - e["mean_v_minus_c"]))
        print(name, "done; complaints so far", len(say), flush=True)
    note(worst < 1e-9, "a number differs by %.1e" % worst); text = "U-85, U-40: table, cells, trims and %d reads counted again with plain loops; largest difference of a number %.1e; %d complaints" % (reads, worst, len(say)); json.dump(dict(passed=not say, detail=text, complaints=say[:50], time=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "check_u8.json"), "w", encoding="utf-8"), indent=1); print(text, say[:5])


if __name__ == "__main__":
    main()
