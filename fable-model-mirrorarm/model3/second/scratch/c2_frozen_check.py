# -*- coding: utf-8 -*-
"""Every file of part 2 as it stands now against the SHA-256 that the program printed into its log at the moment it wrote the file: the frozen tables, cases and thresholds, and all row files.  Also the order in time: tables before the
first analogue row, cases before the first row of a grid, thresholds before the first loop row.   -> logs\\c2_frozen_check.txt
Subagent of part 2 that took the folder over at 17:46 (Claude Opus 5.6)."""
import glob
import hashlib
import json
import os
import re
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = []; text = ""


def say(t):
    OUT.append(t); print(t)


sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
for f in glob.glob(os.path.join(HERE, "logs", "c2_*.log")):
    b = open(f, "rb").read(); text += b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace") + "\n"
want = {}
for m in re.finditer(r"frozen in (c2_\w+\.json), SHA-256 ([0-9a-f]{64})", text):
    want.setdefault(m[1], set()).add(m[2])
for m in re.finditer(r"((?:ACC|SER)-\d\d) frozen: .*?SHA-256 ([0-9a-f]{64})", text):
    want.setdefault(os.path.join("rows", "c2_choice_%s.json" % m[1]), set()).add(m[2])
for m in re.finditer(r"(?m)^\| `(c2_tables(?:_A85S)?\.json)` \|.*?`([0-9a-f]{64})` \|$", open(os.path.join(HERE, "scratch", "c2_state_1251", "REPORT_C2.md"), encoding="utf-8").read()):
    want.setdefault(m[1], set()).add(m[2])                                      # the tables were frozen without the card (no log); their hashes stand in the report since 12:34:51 (copy of the report of 12:51)
n0 = len(want); say("frozen files (%d): %s" % (n0, "; ".join("%s %s" % (k, "as frozen" if {sha(os.path.join(HERE, k))} == v else "CHANGED") for k, v in sorted(want.items()))))
rows = {}
for m in re.finditer(r"stored (c2_\S+\.json), (\d+) rows, SHA-256 ([0-9a-f]{64})", text):
    rows[m[1]] = (int(m[2]), m[3])
have = {os.path.basename(f) for f in glob.glob(os.path.join(HERE, "rows", "c2_*.json"))} - {os.path.basename(k) for k in want}; bad = [k for k, (n, h) in rows.items() if k not in have or sha(os.path.join(HERE, "rows", k)) != h or len(json.load(open(os.path.join(HERE, "rows", k)))["rows"]) != n]
say("row files: %d in the logs of the runs with number of rows and SHA-256, %d in the folder; not in a log: %s; different now: %s; arm rows in all: %d" % (len(rows), len(have), sorted(have - set(rows)) or "none", bad or "none", sum(n for n, _ in rows.values())))
at = lambda f: time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(os.path.join(HERE, f)))); first = lambda p: min(re.findall(r"\[(\d\d:\d\d:\d\d)\] (?:%s)" % p, text)); a = (json.load(open(os.path.join(HERE, "c2_tables.json")))["frozen_at"][11:], first("zero part"), json.load(open(os.path.join(HERE, "c2_cases.json")))["frozen_at"][11:], first("Q3-85 part"), max(at(os.path.join("rows", "c2_choice_%s.json" % s)) for s in ("ACC-85", "ACC-40", "SER-85", "SER-40")), first("loop test ACC"), first("ACC-85 1:0"))
say("order in time: tables frozen %s < first analogue row (v0) %s < cases frozen %s < first row of a grid %s: %s; thresholds of the four sets frozen %s <= loop test %s < first loop rows that are counted %s: %s" % (*a[:4], a[0] < a[1] < a[2] < a[3], *a[4:], a[4] <= a[5] < a[6]))
open(os.path.join(HERE, "logs", "c2_frozen_check.txt"), "w", encoding="utf-8").write("\n".join(OUT) + "\n"); raise SystemExit(1 if bad or have - set(rows) or any("CHANGED" in x for x in OUT) else 0)
