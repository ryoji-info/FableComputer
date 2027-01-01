# Puts REPORT.md together from report_text.md and tables_for_report.md (make_tables.py), and fills the open places of FOR_THE_PAPER.md once.
import os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); R = lambda f: open(os.path.join(H, f), encoding="utf8").read()
s = R("report_text.md").replace("@TABLES@", R("tables_for_report.md").strip()).replace("@END@", time.strftime("%H:%M")).replace("@ENDCPU@", "10:21").replace("@NSAMPLE@", "775"); assert "@" not in s.replace("@ ", ""), [x for x in s.split() if "@" in x]
open(os.path.join(H, "REPORT.md"), "w", encoding="utf8", newline="\n").write(s)
f = R("FOR_THE_PAPER.md").replace("@NSAMPLE@", "775").replace("@WORST@", "0 in the 12 stored decimals"); assert "@" not in f; open(os.path.join(H, "FOR_THE_PAPER.md"), "w", encoding="utf8", newline="\n").write(f)
print("REPORT.md", len(s), "characters,", len(s.split()), "words; FOR_THE_PAPER.md", len(f.split()), "words")
