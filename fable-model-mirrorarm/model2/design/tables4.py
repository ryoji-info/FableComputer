# -*- coding: utf-8 -*-
"""tables4.py (lane C, round 2): the result files as tables for REPORT.md (text on the screen only).   usage: tables4.py pred | robust <file> | graded | laws"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(H, f), encoding="utf-8"))
w = sys.argv[1]
f3 = lambda v: "-" if v is None else "%.3g" % v
if w == "pred":
    P = L("predictions2.json")
    print("| set | clock the rule chooses (chance with 8 pairs) | nominal clock | read end | wave | F SUM / CARRY / OR at the nominal clock, noise 1 | noise 2 | wrong outputs expected in 1,024 slots, noise 1 | noise 2 |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in P["sets"]:
        n = s["at_the_nominal_clock"]
        a, b = n["noise"].get("1"), n["noise"].get("2")
        ch = ", ".join("%s: %.0f %%" % (k, 100 * v) for k, v in s["chance_of_each_clock"].items())
        F = lambda x: "-" if not x else " / ".join("%.1f" % v for v in x["F"].values())
        W = lambda x: "-" if not x or not x["expected_wrong_in_1024"] else "%.2g" % sum(x["expected_wrong_in_1024"].values()) if sum(x["expected_wrong_in_1024"].values()) >= 0.001 else "under 0.001"
        print("| %s | %s (%s) | %.3f | %.3f | %.4f | %s | %s | %s | %s |" % (s["name"], "none" if s["expected_choice"] is None else "%.3f" % s["expected_choice"], ch, s["nominal_clock"], n["read_end"], n["wave_unequal"], F(a), F(b), W(a), W(b)))
    print()
    print("| set | clock | wave | sizes | speed | density | F SUM / CARRY / OR, noise 1 | own wrong | lost |")
    print("|---|---|---|---|---|---|---|---|---|")
    for s in P["sets"]:
        for c in s["clocks"]:
            if c["read_end"] is None:
                continue
            a = c["noise"].get("1")
            print("| %s | %.3f | %.4f | %.3f, %.3f | %.3f | %.3f | %s | %s | %s |" % (s["name"], c["clock"], c["wave_unequal"], c["size0"], c["size1"], c["speed_noise_free"], c["density_min_noise_free"], "-" if not a else " / ".join("%.1f" % v for v in a["F"].values()), "-" if not a or "wrong" not in a else "%s of %d" % ("/".join(map(str, a["wrong"].values())), 16 * a["pairs_that_lived"]), "-" if not a or "rows_lost" not in a else "%d of %d" % (a["rows_lost"], 2 * a["pairs"])))
elif w == "robust":
    J = L(sys.argv[2])
    r0 = J["rows"][0]
    print("%s at %.2f ps, clock %.3f, %d cells per half (%s)\n" % (J["arm"], J["friction_ps"], J["clock"], J["cells"], sys.argv[2]))
    print("| change | wave | of the chosen | speed | density | linear noise, 1 um | wave over noise, of the chosen | memory |")
    print("|---|---|---|---|---|---|---|---|")
    for q in J["rows"]:
        print("| %s | %.4f | %.3f | %.3f | %.3f | %.5f | %.3f | %.4f |" % (q["name"], q["D_after_change"], q["D_after_change"] / r0["D_after_change"], q["umax"], q["density_min"], q["noise_read_1um"], q["D_over_noise"] / r0["D_over_noise"], max(q["memory"])))
elif w == "graded":
    J = L("graded_response.json")
    for e in J["answers"]:
        print("\n%s at %.2f ps, clock %.3f, wave %.4f; largest departure from a straight line %.3f, slopes %s\n" % (e["arm"], e["friction_ps"], e["clock"], e["wave_unequal"], e["straight_line"]["largest_departure"], " ".join("%.2f" % v for v in e["straight_line"]["local_slopes"])))
        print("| s | Si | So | y | size | phase (degrees) | along the axis of the bits | across | speed | density |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for p in e["points"]:
            print("| %.1f | %+.2f | %+.2f | %+.4f %+.4f i | %.4f | %.1f | %.4f | %+.4f | %.3f | %.3f |" % (p["s"], p["levels"]["Si"], p["levels"]["SoL"], *p["y"], p["size"], p["phase_deg"], p["along_the_axis_of_the_bits"], p["across_it"], p["speed"], p["density_min"]))
elif w == "laws":
    J = L("cmp_laws.json")
    print("| friction | model | arm | largest clock | limit | wave | linear noise, 1 um | wave over noise |")
    print("|---|---|---|---|---|---|---|---|")
    for q in J["rows"]:
        print("| %.2f ps | %s | %s | %.3f | %s | %.4f | %.5f | %.1f |" % (q["friction_ps"], q["model"], q["arm"], q["clock"], q["limit"], q["wave"], q["noise_1um"], q["wave_over_noise"]))
