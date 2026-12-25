# -*- coding: utf-8 -*-
"""Tables of the report from result_first.json (and the row files where a table needs a smaller number of pairs).  numpy only.
usage: tables2.py            prints all tables
main_table(), tuning_tables(), test_table(), part_vi_table(), quarter_table(), noise_table(), card_table() return text"""
import glob, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rows2_first as F
R = None; PUB = dict(N=0.140, D=0.060); T3 = lambda d, f="%.2f", sep=" / ": sep.join("-" if d[k] is None else f % d[k] for k in F.OUT3)


def sets():
    global R
    if R is None:
        R = json.load(open(os.path.join(HERE, "result_first.json"), encoding="utf-8"))
    return R["sets"]


at = lambda s, clk: [c for c in s["clocks"] if c["clock"] == clk][0]
best = lambda s: at(s, s["chosen_clock"])
bare = lambda d: at([s for s in sets() if s["design"] == d and s["R"] == 0][0], PUB[d])
test = lambda s, sc: ([t for t in s["test"] if t["noise_scale"] == sc] or [None])[0]
contact = lambda s: "none" if s["R"] == 0 else "%g" % s["R"] if not s["law"] else "%g, law %g (%.2f / %.2f)" % (s["R"], s["law"], s["R_bit0"], s["R_bit1"])
wrong = lambda t: "not run" if t is None else "%s of %d" % (T3(t["wrong"], "%d"), t["slots"]) + ("" if not t["rows_failed"] else " (%d rows failed)" % t["rows_failed"])


def main_table():
    o = ["| design | contact in ohm um (law: exponent, value for bit 0 / bit 1) | noise rule, size A_n | chosen clock, note | wave for unequal bits | share of the wave without a contact at the published clock | smaller F of SUM and CARRY (tuning rows) | largest fluid speed (tuning, thermal) | wrong SUM / CARRY / OR, noise x 1 | noise x 2 | step 4b: half the noise | a quarter | works |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in sets():
        x = best(s); w0 = bare(s["design"])["wave_unequal"]; q1, q2 = test(s, 0.5), test(s, 0.25)
        o.append("| %s | %s | %s, %.6f | %.3f%s | %.4f | %.1f %% | %.2f | %.3f | %s | %s | %s | %s | %s |" % (
            s["design"], contact(s), s["noise_rule"], s["A_n"], s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else "", x["wave_unequal"], 100 * x["wave_unequal"] / w0, min(x["F"]["SUM"], x["F"]["CARRY"]), x["speed_thermal"],
            wrong(test(s, 1)), wrong(test(s, 2)), wrong(q1) if q1 else "", wrong(q2) if q2 else "", {True: "yes", False: "NO", None: "not tested"}[s["works"]]))
    return "\n".join(o)


def tuning_tables():
    o = []
    for s in sets():
        w0 = bare(s["design"])["wave_unequal"]
        o += ["", "**Design %s, contact %s, noise rule %s (A_n = %.6f).** Chosen: %.3f%s." % (s["design"], contact(s) + ("" if s["R"] == 0 else " ohm um"), s["noise_rule"], s["A_n"], s["chosen_clock"], " (%s)" % s["chosen_note"] if s["chosen_note"] else ""), "",
              "| clock | read end | sizes bit 0, bit 1 | angle | wave for unequal bits (share) | margins SUM / CARRY / OR | F SUM / CARRY / OR | wrong of %d | lowest right | fluid speed, thermal (noise-free) | slowest wave | admissible |" % s["clocks"][0]["slots_tuning"], "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for x in s["clocks"]:
            o.append("| %.3f%s | %.3f | %.4f, %.4f | %+.1f | %.4f (%.1f %%) | %s | %s | %s | %s | %.4f (%.4f) | %.3f | %s |" % (x["clock"], " *" if x["clock"] == s["chosen_clock"] else "", x["read_end"], x["size0"], x["size1"], x["angle_deg"], x["wave_unequal"], 100 * x["wave_unequal"] / w0,
                     T3(x["margin"], "%.4f"), T3(x["F"]), T3(x["wrong_tuning"], "%d"), T3(x["more"]["lowest_right"]), x["speed_thermal"], x["speed_noise_free"], x["slowest_wave"], "yes" if x["admissible"] else "no: " + x["why_not"]))
    return "\n".join(o)


def test_table():
    import noise_factor as NF
    fac = {(n, m): x[0] for k in ("test", "quarter") for n, c, m, x in NF.table(k)[1]}
    o = ["| design | contact | rule | clock | noise | pairs | slots | wrong SUM / CARRY / OR | share of wrong SUM | lowest right SUM / CARRY / OR | F SUM / CARRY / OR | largest fluid speed | rows that failed | factor of the noise at the drain |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in sets():
        for t in s["test"]:
            o.append("| %s | %s | %s | %.3f | %g x (%.6f) | %d | %d | %s | %.2f %% | %s | %s | %.4f | %d | %.2f |" % (s["design"], contact(s), s["noise_rule"], s["chosen_clock"], t["noise_scale"], t["A_n"], t["pairs"], t["slots"], T3(t["wrong"], "%d"), 100.0 * t["wrong"]["SUM"] / t["slots"],
                     T3(t["lowest_right"], "%.3f"), T3(t["F"]), t["speed"], t["rows_failed"], fac[s["name"], t["noise_scale"]]))
    return "\n".join(o)


def part_vi_table():
    """without a contact: the counts with the stored pairs of this code alone (20, 10, 32, 32) and with all pairs, next to the numbers of Part VI's text (published ends) and of its Table B10 (corrected ends)"""
    ch = json.load(open(os.path.join(HERE, "choice.json"), encoding="utf-8"))["sets"]; Dt, D = F.results("tune"), F.results("test")
    txt = {("D", 0.060): {1: ("0 / 0 / 0 of 320", "11.72 / 11.83 / 11.82", 0.377), 2: ("0 / 0 / 0 of 160", "6.47 / 6.28 / 6.27", 0.388), 3: ("0 / 0 / 0 of 512", "4.05 / 3.95 / 3.94", 0.411), 4: ("1 / 3 / 0 of 512", "3.07 / 3.05 / 3.05", 0.434)},
           ("N", 0.140): {1: ("0 / 0 / 0 of 320", "15.33 / 15.68 / 15.68", 0.390), 2: ("0 / 0 / 0 of 160", "7.31 / 7.32 / 7.32", 0.404), 3: ("0 / 0 / 0 of 512", "5.27 / 5.22 / 5.22", 0.418), 4: ("0 / 0 / 0 of 512", "3.75 / 3.83 / 3.83", 0.439)}}
    b10 = json.load(open(os.path.join(F.PACK, "control", "source_rows", "read.json"), encoding="utf-8"))["first"]; key = {("D", 0.060): "D", ("N", 0.140): "C", ("N", 0.120): "N"}; fm = lambda v, f="%.2f": " / ".join(f % x for x in v)
    o = ["| design, clock | noise | Part VI's text, published ends: wrong, F, speed | Part VI's Table B10, corrected ends, same seeds (control/source_rows/read.json) | here, the same stored pairs | here, all pairs |", "|---|---|---|---|---|---|"]
    for c in ch:
        if c["R"] != 0:
            continue
        for m in (1, 2, 3, 4):
            n0 = {1: 20, 2: 10, 3: 32, 4: 32}[m]; a, b = F.count(Dt, D, c, "n%d" % m, n0), F.count(Dt, D, c, "n%d" % m, F.NP[m]); p = txt.get((c["design"], c["chosen_clock"]), {}).get(m)
            sh = lambda x: "%s of %d; %s; %.3f" % (T3(x["wrong"], "%d"), x["slots"], T3(x["F"]), x["speed"])
            w = b10[key[c["design"], c["chosen_clock"]]]["density"]["test"][m - 1]
            o.append("| %s, %.3f | %d x | %s | %s | %s | %s |" % (c["design"], c["chosen_clock"], m, "%s; %s; %.3f" % p if p else "no test rows at this clock in the text", "%s of %d; %s; %.3f" % (fm(w["wrong"], "%d"), w["n"], fm(w["F"]), w["umax"]), sh(a), sh(b)))
    return "\n".join(o)


def noise_table():
    """spread of the three outputs in the test rows (rule 7) per unit of noise, to see whether the answer to the noise is linear and how it changes with contact and clock"""
    o = ["| design | contact | clock | noise | spread SUM / CARRY / OR | the same divided by the noise size |", "|---|---|---|---|---|---|"]
    for s in sets():
        for t in s["test"]:
            o.append("| %s | %s | %.3f | %g x | %s | %s |" % (s["design"], contact(s), s["chosen_clock"], t["noise_scale"], T3(t["more"]["spread"], "%.5f"), T3({k: v / t["A_n"] for k, v in t["more"]["spread"].items()}, "%.3f")))
    return "\n".join(o)


def card_table():
    o = ["| job | rows | seconds of the run | seconds per row | written |", "|---|---|---|---|---|"]; tot = 0
    order = dict(tune=0, test=1, quarter=2)
    for f in sorted([f for f in glob.glob(os.path.join(HERE, "rows", "*.json")) if not f.endswith(".job.json")], key=lambda f: (order[os.path.basename(f).split("_")[0]], f)):
        d = json.load(open(f, encoding="utf-8")); n = len(d["job"]["rows"]); tot += d["seconds"]; o.append("| %s | %d | %.0f | %.2f | %s |" % (os.path.basename(f), n, d["seconds"], d["seconds"] / n, time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f)))))
    o.append("| all rows with noise | | %.0f | | |" % tot); return "\n".join(o)


if __name__ == "__main__":
    for t, f in (("all sets", main_table), ("tuning rows", tuning_tables), ("test rows", test_table), ("without a contact against Part VI", part_vi_table), ("answer to the noise", noise_table), ("card", card_table)):
        print("\n## %s\n" % t); print(f())
