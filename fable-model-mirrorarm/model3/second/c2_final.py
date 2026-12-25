# -*- coding: utf-8 -*-
"""One call that makes everything anew from the stored rows, in this order:  c2_count.py (counts -> c2_result3_second.json), the finishing step below, the second and the third count, the side tables, the row check, the schema check, the
facts, the report.      c2_final.py [quick]        quick: only the counts, the finishing step, the extra tables and the report

Finishing step (written before any row of Q1 was run): in every threshold entry of Q1, c2_count.py's additional key `wrong_side` (reads on the other side of the threshold than their x) also counts the reads whose x lies exactly on the
threshold (x = 0 at r = 0).  They are neither right nor wrong.  Here they are taken out and given apart: `reads_with_x_on_the_threshold`.  No other number is changed.
Subagent of part 2 that took the folder over at 17:46 (round 3, 24 December 2026, Claude Opus 5.6)."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); FN = os.path.join(HERE, "c2_result3_second.json")


def run(name, *a, out=None):
    p = subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, name)] + list(a), capture_output=True, text=True, encoding="utf-8"); t = p.stdout.strip().splitlines(); print("%-34s exit %d  %s" % (name, p.returncode, t[-1][:230] if t else ""), flush=True)
    if p.returncode:
        print(p.stdout[-1500:], p.stderr[-3000:])
    if out:
        open(os.path.join(HERE, "logs", out), "w", encoding="utf-8").write(p.stdout.strip() + "\n")
    return p.returncode


def finish():
    d = json.load(open(FN, encoding="utf-8"))
    for q in d["analogue"]["Q1"]:
        for t in q["thresholds"]:
            if "reads_with_x_on_the_threshold" in t:
                continue
            low = up = on = 0
            for x, s in zip(q["per_x"], t["share_above"]):
                n = int(round(s * x["reads"]))
                if abs(x["x"] - t["r"]) < 1e-9:
                    on += x["reads"]
                elif x["x"] < t["r"]:
                    low += n
                else:
                    up += x["reads"] - n
            t["wrong_side"] = low + up; t["reads_with_x_on_the_threshold"] = on
    json.dump(d, open(FN + ".tmp", "w"), indent=1, allow_nan=False); os.replace(FN + ".tmp", FN)


if __name__ == "__main__":
    bad = run("c2_count.py"); finish(); quick = "quick" in sys.argv[1:]
    if not quick:
        R = json.load(open(FN, encoding="utf-8")); have = [s["name"] for s in R["sets"] if s["name"][:3] in ("ACC", "SER") and s["tests"]]; sets = sorted({f.split("_")[1] for f in os.listdir(os.path.join(HERE, "rows")) if f.startswith("c2_Q") and not f.startswith("c2_Q1")}) + have
        bad += run("c2_recheck.py") + run(os.path.join("scratch", "c2_own_check.py"), *sets, out="c2_own_check.txt")
        for s in ("c2_held_changing.py", "c2_other_threshold.py", "c2_stage_numbers.py", "c2_stage_noise.py", "c2_arms_independent.py", "c2_rows_check.py", "c2_schema_check.py", "c2_facts.py"):
            bad += run(os.path.join("scratch", s))
    bad += run("c2_extra.py") + run("c2_build_report.py"); print("exit codes other than 0: %d" % bad); sys.exit(1 if bad else 0)
