# -*- coding: utf-8 -*-
"""g_end_checks.py (lane design, second sitting): last checks of the folder.  Writes card\\g_end_checks.json and prints it."""
import glob
import hashlib
import json
import os
import re
import time

H = os.path.dirname(os.path.abspath(__file__))
sha = lambda b: hashlib.sha256(b).hexdigest()
rd = lambda f: open(os.path.join(H, f), "rb").read()
bad = lambda o: (o != o or o in (float("inf"), float("-inf"))) if isinstance(o, float) else any(bad(v) for v in o.values()) if isinstance(o, dict) else any(bad(v) for v in o) if isinstance(o, list) else False
HEAD = b"\n## Second sitting, on the card\n"
WAS = {"REPORT.md": "bd46b1ee51f4fa6f6e0ac0d55b1a8a4f520fb2ba4e95f7ce3e74581a9cda43a5", "FOR_THE_PAPER.md": "c05155f4438f90b519b766cac79aaf56e5a692459c9d5d574680707793e8ad20"}      # from the last lines of the first sitting's notes.md
o = {}
js = [f for f in glob.glob(os.path.join(H, "card", "*.json")) if not f.endswith("g_end_checks.json")]
o["json_files_read"], o["json_files_with_nan_or_infinity"] = len(js), [os.path.basename(f) for f in js if bad(json.load(open(f, encoding="utf-8")))]
lst = re.findall(r"\| ([\w.]+\.(?:json|md)) \| ([0-9a-f]{64}) \|", rd("REPORT.md").split(HEAD)[0].decode("utf-8"))
o["first_sitting_files_as_listed_in_REPORT_md"] = {n: sha(rd(n).split(HEAD)[0] if n == "FOR_THE_PAPER.md" else rd(n)) == s for n, s in lst}
o["text_above_the_new_section_unchanged"] = {n: sha(rd(n).split(HEAD)[0]) == s for n, s in WAS.items()}
o["new_sections"] = {n: rd(n).count(HEAD) for n in WAS}
t0 = time.mktime(time.strptime("2026-12-27 10:23:00", "%Y-%m-%d %H:%M:%S"))
new = [os.path.relpath(os.path.join(p, f), H) for p, _, fs in os.walk(H) for f in fs if os.path.getmtime(os.path.join(p, f)) > t0]
o["files_written_since_10_23_with_other_names_than_the_task_gives"] = sorted(x for x in new if not (os.path.basename(x).startswith("g_") or x.startswith("card") or x in ("notes_g.md", "REPORT_G.md")))
o["pycache_folders"] = [p for p, _, _ in os.walk(H) if p.endswith("__pycache__")]
o["all_right"] = not o["json_files_with_nan_or_infinity"] and all(o["first_sitting_files_as_listed_in_REPORT_md"].values()) and all(o["text_above_the_new_section_unchanged"].values()) and set(o["new_sections"].values()) == {1} and o["files_written_since_10_23_with_other_names_than_the_task_gives"] == ["FOR_THE_PAPER.md", "REPORT.md"] and not o["pycache_folders"]
o["written"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(o, open(os.path.join(H, "card", "g_end_checks.json"), "w"), indent=1)
print(json.dumps(o))
