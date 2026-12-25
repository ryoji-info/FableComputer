# -*- coding: utf-8 -*-
"""Stage B: writes the table of the data files (size, time, SHA-256) into REPORT_B.md between the two marks.  Written 24 December 2026.  usage: b_files.py"""
import glob
import hashlib
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(HERE, "REPORT_B.md"); A, B = "<!-- files: begin -->", "<!-- files: end -->"
names = ["stageB_first.json", "ROWS_B.md"] + sorted(os.path.relpath(x, HERE) for x in glob.glob(os.path.join(HERE, "b_rows", "*.json"))) + sorted(os.path.relpath(x, HERE) for x in glob.glob(os.path.join(HERE, "b_*.json")) + glob.glob(os.path.join(HERE, "b_*.npz")))
o = [A, "| file | bytes | last written (JST) | SHA-256 |", "|---|---|---|---|"]
for n in names:
    p = os.path.join(HERE, n); o.append("| `%s` | %s | %s | `%s` |" % (n, format(os.path.getsize(p), ","), time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(p))), hashlib.sha256(open(p, "rb").read()).hexdigest()))
o.append(B); s = open(f, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; a, b = s.index(A), s.index(B) + len(B); s = s[:a] + nl.join(o) + s[b:]; open(f, "w", encoding="utf-8", newline="").write(s); print("%d files, %s" % (len(names), time.strftime("%H:%M:%S")))
