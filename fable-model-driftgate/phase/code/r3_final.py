# Round 3: assemble r3\R3.md and r3\r3.json from the md_*.md and rec_*.json pieces in r3\runs\.
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
R3D = os.path.join(HERE, "..", "r3"); RUNS = os.path.join(R3D, "runs")
head = ("# Part VI, round 3, second code (phase folder): the common matrix R0-R7 and B1-B3\n\n"
        "Every number is in-model (Part V's second code with the mass factor, G1 at 240 cells, viscous, J_th = 0.119222, the "
        "repaired edge E6 unless a row says EH) unless marked; nothing is built. Counts are counts. Job files, results and reads "
        "are in `r3\\runs\\` (cfg_A.json / arm_A.json / read_A.json; cfg_B.json / arm_B.json / read_B.json; b1.json; b2.json).\n\n")
parts = [p for p in ("md_R0.md", "md_A.md", "md_B.md", "md_B12.md") if os.path.exists(os.path.join(RUNS, p))]
txt = head + "\n".join(open(os.path.join(RUNS, p), encoding="utf-8").read() for p in parts)
open(os.path.join(R3D, "R3.md"), "w", encoding="utf-8").write(txt)
rec = []
for p in ("rec_R0.json", "rec_A.json", "rec_B.json", "rec_B12.json"):
    q = os.path.join(RUNS, p)
    if os.path.exists(q):
        rec += json.load(open(q))
for r in rec:                       # the keys of BRIEF5: item, design, case
    r.setdefault("design", None); r.setdefault("case", None)
json.dump(rec, open(os.path.join(R3D, "r3.json"), "w"), indent=1)
print("R3.md from", parts, "; r3.json records", len(rec))
