# -*- coding: utf-8 -*-
"""End checks of part 2 inside this folder: part 1's files are as they were; frozen files and row files have the hashes that were written down when they were made; frozen files are older than the rows that use them; seeds.  Written 24 December 2026.
(The packages and the earlier rounds' folders are checked by part 1's verify4.py.)"""
import hashlib
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__)); P = lambda *p: os.path.join(HERE, *p); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); ok = True; T = lambda f: os.path.getmtime(f)
n = bad = 0
for name, h in re.findall(r"^\| ([\w\\.\-]+) \| \d\d:\d\d:\d\d \| ([0-9a-f]{64}) \|$", open(P("REPORT.md"), encoding="utf-8").read(), re.M):
    n += 1; bad += not (os.path.exists(P(name)) and sha(P(name)) == h)
print("part 1's data files against the hashes in its REPORT.md: %d files, %d changed or missing" % (n, bad)); ok &= n > 40 and not bad
lim = time.mktime((2026, 12, 24, 12, 41, 22, 0, 0, -1)); late = [f for f in os.listdir(HERE) if os.path.isfile(P(f)) and not f.startswith("c2_") and f not in ("notes.md", "REPORT_C2.md") and T(P(f)) > lim] + [f for f in os.listdir(P("rows")) if T(P("rows", f)) > lim]
print("files of part 1 changed after 12:41:22 (start of part 2):", late or "none"); ok &= not late
log = {}
for f in sorted(os.listdir(HERE)):
    if re.match(r"c2_run.*\.log$", f):
        for name, h in re.findall(r"^(c2_rows\\[\w.\-]+\.json): .*sha256 ([0-9a-f]{64})\s*$", open(P(f), encoding="utf-8-sig").read(), re.M):
            assert name not in log; log[name] = h
rows = ["c2_rows\\" + f for f in os.listdir(P("c2_rows")) if f.endswith(".json")]; bad = [f for f in rows if log.get(f) != sha(P(f))]; print("row files of part 2 against the hashes in the logs of the runs: %d files, not as written: %s; in a log but not there: %s" % (len(rows), bad or "none", sorted(set(log) - set(rows)) or "none")); ok &= not bad and set(log) == set(rows)
fr = re.findall(r"^\| `([^`]+)` \| .* \| (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) \| `([0-9a-f]{64})` \|$", open(P("c2_frozen.md"), encoding="utf-8").read(), re.M); bad = [f for f, _, h in fr if sha(P(f)) != h]; print("frozen files: %d, changed since: %s" % (len(fr), bad or "none")); ok &= not bad; when = {f: time.mktime(time.strptime(t, "%Y-%m-%d %H:%M:%S")) for f, t, _ in fr}
first = min(T(P(f)) for f in rows if "\\c2_Q" in f); start = min(time.mktime(time.strptime(json.load(open(P(f), encoding="utf-8"))["time"], "%Y-%m-%d %H:%M:%S")) - json.load(open(P(f), encoding="utf-8"))["seconds_on_the_card"] for f in rows if "\\c2_Q" in f)
print("tables and cases frozen %s, %s, %s; first analogue run began %s" % (*(time.strftime("%H:%M:%S", time.localtime(when[f])) for f in ("c2_tables.json", "c2_tables_strip.json", "c2_cases.json")), time.strftime("%H:%M:%S", time.localtime(start)))); ok &= max(when[f] for f in ("c2_tables.json", "c2_tables_strip.json", "c2_cases.json")) <= start
for s in ("ACC-85", "SER-85", "ACC-40", "SER-40"):
    if "c2_rows\\c2_loop_%s.json" % s in rows:
        d = json.load(open(P("c2_rows", "c2_loop_%s.json" % s), encoding="utf-8")); b = time.mktime(time.strptime(d["time"], "%Y-%m-%d %H:%M:%S")) - d["seconds_on_the_card"]; t = json.load(open(P("c2_loop_test_%s.json" % s), encoding="utf-8")); good = when["c2_cut_%s.json" % s] <= b and time.mktime(time.strptime(t["time"], "%Y-%m-%d %H:%M:%S")) <= b + 1 and t["passed"] and d["job"]["cut_sha256"] == sha(P("c2_cut_%s.json" % s)); ok &= good; print("%s: cut frozen %s, test of the loop passed %s, loop rows began %s: in order: %s" % (s, time.strftime("%H:%M:%S", time.localtime(when["c2_cut_%s.json" % s])), t["time"][11:], time.strftime("%H:%M:%S", time.localtime(b)), good))
seeds = []; total = lost = 0
for f in rows:
    d = json.load(open(P(f), encoding="utf-8")); total += len(d["rows"]); lost += sum(d["lost"]); seeds += [r["seed"] for r in d["rows"] if r["noise_scale"]]
old = [r["seed"] for f in os.listdir(P("rows")) for r in json.load(open(P("rows", f), encoding="utf-8"))["rows"] if r["noise_scale"]]; good = len(set(seeds)) == len(seeds) and not set(seeds) & set(old) and min(seeds) >= 8000000000; ok &= good
print("arm rows of part 2: %d, with noise %d, lost %d; all seeds different, none of part 1's: %s" % (total, len(seeds), lost, good)); print("ALL AS IT SHOULD BE:" if ok else "NOT AS IT SHOULD BE:", bool(ok), time.strftime("%Y-%m-%d %H:%M:%S"))
