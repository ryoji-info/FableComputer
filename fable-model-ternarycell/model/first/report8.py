# -*- coding: utf-8 -*-
"""Builds REPORT.md: report_head_final.md (answers first; its numbers are put in from the result files by paper8.fill), the tables of result8.py, report_tail.md (method, not done, rule breaks); and FOR ROWS8.md the table of what is there.
Written 27 December 2026; second sitting: numbers by key, two small tables of the answers.
usage: report8.py        (after result8.py json, extra8.py, noise8.py)"""
import os
import re

import paper8 as F
import result8 as Q
from rows8 import HERE, now, sha

read = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read().strip()


def rowtable(d):
    S = {s["name"]: {p["K"]: p for p in s["per_K"]} for s in d["sets"]}; L = []
    for n, what, dec in (("R-SG", "sign, held weights", "plain"), ("R-SG", "sign, held weights", "parity"), ("S-SG", "sign, weights change", "plain"), ("S-SG", "sign, weights change", "parity"), ("R-OO", "on or off, held weights", "plain")):
        for f in ("85", "40"):
            c = []
            for K in (1, 16, 32, 64):
                t = {x["noise_scale"]: x for x in S[n + "-" + f][K]["tests"]}; c.append("%.1f; %s" % (t[1]["F_%s_from_rms" % dec], ", ".join(("**%d**" if t[q]["wrong_" + dec] else "%d") % t[q]["wrong_" + dec] + " of {:,}".format(t[q]["reads"]) if q in t else "-" for q in (1, 2))))
            L.append("| %s-%s, %s, %s | %s |" % (n, f, what, dec, " | ".join(c)))
    return "\n".join(L)


def utable(d):
    L = []
    for c in d["U"]["counted"]:
        a = {x["K"]: x for x in c["from_the_table_with_random_draws"]}
        for p in c["per_K"]:
            if p["K"] >= 8:
                t, n, q = p["tests"][0], p["noise_free"], a[p["K"]]; L.append("| %s | %d | %d (%d) | %.3f; %.3f; %.3f | %d | %d | %.3f; %s; %s |" % (c["name"], p["K"], t["reads"], t["reads"] // 16, t["rms_v_minus_c"], n["rms_v_minus_c"], p["spread_of_the_noise"], t["wrong_plain"], t["wrong_parity"], q["rms_noise_free"], "%.2g %%" % (100 * q["wrong_plain_with_noise"]), "%.1e" % q["wrong_parity_with_noise"] if q["wrong_parity_with_noise"] else "0 of {:,}".format(q["reads"])))
    return "\n".join(L)


def state(d):
    """table for ROWS8.md: which groups are there"""
    L = ["| set | size | groups that are there | arm rows | lost |", "|---|---|---|---|---|"]
    for s in d["sets"]:
        L.append("| %s | %s | %s | %d | %d |" % (s["name"], s["size"], ", ".join("%s %d" % x for x in s["groups"].items()), s["arm_rows"], s["rows_lost"]))
    for c in d["U"]["counted"]:
        L.append("| %s | %s | test_n1 %d (and the held rows of table and trim) | %d | %d |" % (c["name"], c["size"], c["independent_rows_of_16"], c["arm_rows"], c["rows_lost"]))
    return "State on %s:\n\n" % now()[:16] + "\n".join(L)


if __name__ == "__main__":
    d = Q.get("result8_first.json"); fine = ""
    if Q.have("fine8.json"):
        fine = "- **The grid** of the noise: " + "; ".join("at %.2f ps a cell's rms at noise scale 1 on 428 cells is %.4f of that grid's step (%d reads), %.3f times that on 214 cells (chance %.3f)" % (x["friction_ps"], x["per_K"][0]["rms_v_minus_c"], x["per_K"][0]["reads"], x["ratio_to_214_cells"], x["chance_of_the_ratio"]) for x in Q.get("fine8.json")["friction"]) + " (an addition, `fine8.json`). So F does not hang on the grid within that chance."
    notdone = read("report_notdone.md"); head = F.fill(read("report_head_final.md").replace("ROWTABLE", rowtable(d)).replace("UTABLE", utable(d)).replace("FINE", fine)); assert "{" not in head, re.findall(r"\{[^}]*\}", head)[:3]
    t = head.strip() + "\n\n## Tables\n\nMade by `result8.py` from `result8_first.json` (%s, SHA-256 `%s`). Steps are the step s of the set; spread, F, v and c are defined in the plan, 1.3.\n\n" % (d["time"], sha(os.path.join(HERE, "result8_first.json"))) + Q.tables(d) + "\n\n" + F.fill(read("report_tail.md").replace("NOTDONE", notdone)) + "\n"
    open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8", newline="\n").write(t); print("REPORT.md", len(t.split()), "words", now())
    r = read("ROWS8.md"); s = state(d); r = r.replace("STATE_OF_THE_SETS", "<!-- state -->\n" + s + "\n<!-- end of state -->") if "STATE_OF_THE_SETS" in r else re.sub(r"(?s)<!-- state -->.*<!-- end of state -->", lambda m: "<!-- state -->\n" + s + "\n<!-- end of state -->", r); open(os.path.join(HERE, "ROWS8.md"), "w", encoding="utf-8", newline="\n").write(r + "\n"); print("ROWS8.md", now())
