# -*- coding: utf-8 -*-
"""Markdown tables for REPORT.md, every number taken from recount_second.json and (for the comparison) from ..\\second\\result_second.json; nothing typed by hand.  Writes tables.md."""
import json, os

H = os.path.dirname(os.path.abspath(__file__)); OUT = ("SUM", "CARRY", "OR")
mine = json.load(open(os.path.join(H, "recount_second.json"), encoding="utf-8")); drv = json.load(open(os.path.join(H, "..", "second", "result_second.json"), encoding="utf-8")); D = {s["name"]: s for s in drv["sets"] + drv["sets_with_the_pressure_kept_at_the_source_end"]}
L = []
w = L.append
t3 = lambda d, p="%d": "-" if d is None else " / ".join("-" if d[n] is None else p % d[n] for n in OUT)

w("### Table 1. Per set: confirmed or differs\n")
w("| set | chosen clock, read end | tuning rows (counts, margins, F) | test rows, noise x 1: wrong SUM / CARRY / OR of 1,024 | step 4b, noise x 0.5 | test rows, noise x 2: wrong of slots read, recount | the same, driver | works |")
w("|---|---|---|---|---|---|---|---|")
for s in mine["sets"]:
    n = s["name"]; d = D[n]; c = next(x for x in s["clocks"] if x["clock"] == s["chosen_clock"]); T = {t["noise_scale"]: t for t in s["test"]}; E = {t["noise_scale"]: t for t in d["test"]}
    same = lambda a, b: a["wrong"] == b["wrong"] and a["slots"] == b["slots"] and a["rows_failed"] == b["rows_failed"]
    x2, y2 = T[2], E[2]; dc = next(x for x in d["clocks"] if x["clock"] == d["chosen_clock"])
    w("| %s | %.3f, %.3f: %s | %s | %s: %s | %s | %s of %d%s | %s of %d%s | %s, %s |" % (n, s["chosen_clock"], c["read_end"], "confirmed" if (d["chosen_clock"], dc["read_end"]) == (s["chosen_clock"], c["read_end"]) else "DIFFERS",
      "confirmed" if all(x["wrong_tuning"] == y["wrong_tuning"] and x["admissible"] == y["admissible"] for x, y in zip(s["clocks"], d["clocks"])) else "DIFFERS",
      t3(T[1]["wrong"]), "confirmed" if same(T[1], E[1]) else "DIFFERS", "not run, not needed" if 0.5 not in T else "%s: %s" % (t3(T[0.5]["wrong"]), "confirmed" if same(T[0.5], E[0.5]) else "DIFFERS"),
      *((t3(x2["wrong"]), x2["decided"], ", %d rows failed" % x2["rows_failed"] if x2["rows_failed"] else " (no failed row)", t3(y2["wrong"]), y2["slots"], ": differs" if y2["rows_failed"] else ": confirmed") if x2["decided"] else ("nothing can be read, 0", 1024, ", all 128 rows failed", "nothing can be read, 0", 1024, ": confirmed")), "yes" if s["works"] else "no", "confirmed" if d.get("works") == s["works"] else "DIFFERS"))

w("\n### Table 2. The chosen clock (noise-free pair and the 8 tuning pairs)\n")
w("| set | clock | read end | size bit 0 / bit 1 | angle, deg | wave for unequal bits | margin SUM / CARRY / OR | F SUM / CARRY / OR | wrong of 128 | largest speed without / with noise / 40-fs average with noise |")
w("|---|---|---|---|---|---|---|---|---|---|")
for s in mine["sets"]:
    c = next(x for x in s["clocks"] if x["clock"] == s["chosen_clock"])
    w("| %s | %.3f | %.3f | %.4f / %.4f | %.2f | %.4f | %s | %s | %s | %.3f / %.3f / %.3f |" % (s["name"], c["clock"], c["read_end"], c["size0"], c["size1"], c["angle_deg"], c["wave_unequal"], t3(c["margin"], "%.4f"), t3(c["F"], "%.2f"), t3(c["wrong_tuning"]), c["speed_noise_free"], c["speed_thermal"], c["speed_thermal_40fs"]))

w("\n### Table 3. Every tuning clock\n")
w("| set | clock | read end | wave for unequal bits | F SUM / CARRY / OR | wrong of 128 | speed without noise | admissible |")
w("|---|---|---|---|---|---|---|---|")
for s in mine["sets"]:
    for c in s["clocks"]:
        w("| %s | %.3f%s | %.3f | %.4f | %s | %s | %.4f | %s |" % (s["name"], c["clock"], " (chosen)" if c["clock"] == s["chosen_clock"] else "", c["read_end"], c["wave_unequal"], t3(c["F"], "%.2f"), t3(c["wrong_tuning"]), c["speed_noise_free"], "yes" if c["admissible"] else "no: " + c["why_not"]))

w("\n### Table 4. Test rows, recount\n")
w("| set | noise | slots read | wrong SUM / CARRY / OR | lowest right level SUM / CARRY / OR | F SUM / CARRY / OR | spread SUM / CARRY / OR | largest speed | failed rows |")
w("|---|---|---|---|---|---|---|---|---|")
for s in mine["sets"]:
    for t in s["test"]:
        w("| %s | x %g | %d of %d | %s | %s | %s | %s | %s | %d |" % (s["name"], t["noise_scale"], t["decided"], t["slots"], t3(t["wrong"]) if t["decided"] else "-", t3(t["lowest_right"], "%.3f"), t3(t["F"], "%.2f"), t3(t["spread"], "%.5f"), "-" if t["speed"] is None else "%.3f" % t["speed"], t["rows_failed"]))

w("\n### Table 5. The batches in which rows failed (all at noise x 2): both readings\n")
w("| set | failed rows of 128 | pairs without a failed arm | recount: slots read, wrong, F | driver: slots read, wrong, F | half of F at noise x 1 |")
w("|---|---|---|---|---|---|")
for s in mine["sets"]:
    T = {t["noise_scale"]: t for t in s["test"]}; E = {t["noise_scale"]: t for t in D[s["name"]]["test"]}; t, e = T[2], E[2]
    if t["rows_failed"]:
        w("| %s | %d | %d | %d: %s; F %s | %d: %s; F %s | %s |" % (s["name"], t["rows_failed"], t["pairs_without_a_failed_arm"], t["decided"], t3(t["wrong"]) if t["decided"] else "-", t3(t["F"], "%.2f"), e["slots"], t3(e["wrong"]), t3(e["F"], "%.2f"), t3({n: v / 2 for n, v in T[1]["F"].items()}, "%.2f")))
open(os.path.join(H, "tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))
