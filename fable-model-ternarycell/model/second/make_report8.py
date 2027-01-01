# -*- coding: utf-8 -*-
"""Puts REPORT.md together: report_text8.md, in which a line {{file}} is replaced by the text of that file; files in logs\\ that are not named there and exist are added at the end of the tables."""
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(HERE, f), encoding="utf-8").read(); t = rd("report_text8.md"); named = re.findall(r"^\{\{(.+?)\}\}$", t, re.M)
for f in named:
    t = t.replace("{{%s}}" % f, rd(f).strip() if os.path.exists(os.path.join(HERE, f)) else "(not there yet: %s)" % f)
more = [f for f in ("logs\\tests8.md", "logs\\t0.md", "logs\\sets8.md") if f not in named and os.path.exists(os.path.join(HERE, f))]
if more:
    t = t.rstrip() + "\n\n## Tables so far\n\n" + "\n\n".join(rd(f).strip() for f in more)
t = t.rstrip() + "\n\nPut together at %s.\n" % time.strftime("%H:%M:%S on %d %B %Y"); open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8").write(t); print("REPORT.md: %d characters" % len(t))
for src, dst in (("rows_text8.md", "ROWS8.md"), ("paper_text8.md", "FOR_THE_PAPER.md")):      # the same for ROWS8.md and FOR_THE_PAPER.md (second sitting)
    if os.path.exists(os.path.join(HERE, src)):
        r = rd(src)
        for f in re.findall(r"^\{\{(.+?)\}\}$", r, re.M):
            r = r.replace("{{%s}}" % f, rd(f).strip())
        open(os.path.join(HERE, dst), "w", encoding="utf-8").write(r.rstrip() + "\n"); print(dst + ": %d characters" % len(r))
