# -*- coding: utf-8 -*-
"""Stage B: compares the tables of REPORT_B.md (sections 1, 2, 3, 8) with the numbers in stageB_first.json.  Written 24 December 2026 by the third subagent.  Reads files only.   prints every difference larger than the rounding"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(os.path.join(H, "stageB_first.json"), encoding="utf-8")); T = open(os.path.join(H, "REPORT_B.md"), encoding="utf-8").read(); bad = n = 0


def check(what, text, value, digits):
    global bad, n
    n += 1; t = text.replace("*", "").replace("+", "").strip()
    if abs(float(t) - value) > 0.5001 * 10 ** -digits:
        bad += 1; print("DIFFERS %s: report %s, file %.6f" % (what, t, value))


# B1
for s in D["B1"][:4]:
    row = [l for l in T.splitlines() if l.startswith("| **%s** " % s["name"])][0]; c = [x.strip() for x in row.split("|")[1:-1]]; k = s["clocks"][0]; e = s["tests"][0]; a, b = c[1].split(",")
    check(s["name"] + " size0", a, k["size0"], 4); check(s["name"] + " size1", b, k["size1"], 4); check("angle", c[2], k["angle_deg"], 1); check("wave", c[3], k["wave_unequal"], 4); check("margin", c[4], k["margin"]["SUM"], 4)
    for t, q in zip(c[5].replace("*", "").split("/"), ("SUM", "CARRY", "OR")):
        check(s["name"] + " F " + q, t, e["F"][q], 2)
    u = c[8].split("/"); check(s["name"] + " speed", u[0], k["speed_noise_free"], 3); check(s["name"] + " speed with noise", u[1], e["speed_with_noise"], 3); print(s["name"], "wrong", e["wrong"], "read", e["slots_read"], "lost", e["rows_lost"], "admissible", k["admissible"], "works", s["works"], "| report:", c[6], c[7])
print("held:", json.dumps(D["B1"][4])[:900])
# B2
for form, head in (("B2", "**Rate per ps of the least damped small disturbance"), ("B2_with_both_conditions_at_all_times", "**The same for \"both\"**")):
    part = T[T.index(head):]; part = part[part.index("| law, ps, R |"):]; part = part[:part.index("\n\n")].splitlines()[2:]
    for e in D[form]:
        name = "%s %.2f, %g" % (e["law"], e["friction_ps"], e["R_ohm_um"]); row = [l for l in part if l.startswith("| %s |" % name)]; assert len(row) == 1, name; c = [x.strip() for x in row[0].split("|")[2:-1]]; assert len(c) == len(e["rows"])
        for t, x in zip(c, e["rows"]):
            m = re.match(r"([+-]\d+\.\d+)(?: \((\d+\.\d+)\))?(?: (\*+))?$", t.replace("\\", "")); assert m, t; check("%s %s p %.2f rate" % (form, name, x["p"]), m[1], x["rate_per_ps"], 3)
            if m[2]:
                check("%s %s p %.2f speed" % (form, name, x["p"]), m[2], x["umax"], 3)
            mark = "**" if x["lost"] else "*" if x["umax_run_from_rest"] > 0.429 else None
            if (m[3] or None) != mark and x["p"] > 0:
                bad += 1; print("MARK", form, name, x["p"], m[3], mark)
        print(form, name, "onset", e["onset_p"], "speed", e["umax_at_onset"])
# B3
names = {"run_B": "run B", "cell_W": "cell W"}
for e in D["B3"]:
    nm = names.get(e["cell"])
    if not nm:
        print(e["cell"], e["name_in_the_file"], e["law"], "rates", [(x["scale"], round(x["rate_per_ps"], 3), round(x["umax"], 3)) for x in e["rates"]], "gains", [(x["scale"], round(x["gain_largest"], 2), round(x["gain_smallest"], 2)) for x in e["one_slot"]], "input 0.002", [(x["scale"], round(x["gain_largest"], 2)) for x in e.get("one_slot_with_input_0_002") or []]); continue
    col = 3 if e["law"] == "M" else 6; rows = [[x.strip() for x in l.split("|")[1:-1]] for l in T.splitlines() if l.startswith("| %s | " % nm)]
    for x in e["rates"]:
        r = [c for c in rows if c[1] == "rate" and float(c[2]) == x["scale"]][0][col]; m = re.match(r"([+-]\d+\.\d+)(?: \((\d+\.\d+)\))?", r.replace("*", "")); check("%s %s rate at %g" % (nm, e["law"], x["scale"]), m[1], x["rate_per_ps"], 3)
        if m[2]:
            check("%s %s speed at %g" % (nm, e["law"], x["scale"]), m[2], x["umax"], 3)
    for x in e["one_slot"]:
        r = [c for c in rows if c[1].startswith("gain") and float(c[2]) == x["scale"]][0][col].replace("*", "").split("/"); check("%s %s gain at %g" % (nm, e["law"], x["scale"]), r[0], x["gain_largest"], 2); check("%s %s least gain at %g" % (nm, e["law"], x["scale"]), r[1], x["gain_smallest"], 2)
print("%d numbers compared, %d differ" % (n, bad))
