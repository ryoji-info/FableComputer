# lane check: puts REPORT.md together from report_text.md (written by hand), the tables of make_tables.py and the list of findings.
import json, os, re, time
HERE = os.path.dirname(os.path.abspath(__file__))
txt = open(os.path.join(HERE, "report_text.md"), encoding="utf-8").read()
tab = open(os.path.join(HERE, "out", "tables_check.md"), encoding="utf-8").read()
parts = re.split(r"(?m)^(?=\*\*Table \d+b?\.)", tab); T = {re.match(r"\*\*Table (\d+b?)\.", p).group(1): p.strip() for p in parts if p.startswith("**Table")}
F = json.load(open(os.path.join(HERE, "findings.json"), encoding="utf-8"))["findings"]
rows = ["| id | severity | where | what (short) |", "|---|---|---|---|"]
short = json.load(open(os.path.join(HERE, "short.json"), encoding="utf-8"))
for f in F:
    rows.append(f"| {f['id']} | {f['severity']} | {f['where'].split(';')[0].split(' (')[0]} | {short[f['id']]} |")
used = set()
def rep(m):
    n = m.group(1); used.add(n); return T.get(n, f"**Table {n}.** (its run was not finished when this form was written)")
txt = re.sub(r"\{\{T(\d+b?)\}\}", rep, txt).replace("{{FINDINGS}}", "\n".join(rows)).replace("{{TIME}}", time.strftime("%H:%M"))
n = {s: sum(f["severity"] == s for f in F) for s in ("error", "doubt", "minor", "pending")}
txt = txt.replace("{{NERR}}", str(n["error"])).replace("{{NDOUBT}}", str(n["doubt"])).replace("{{NMINOR}}", str(n["minor"]))
extra = json.load(open(os.path.join(HERE, "report_fill.json"), encoding="utf-8-sig")) if os.path.exists(os.path.join(HERE, "report_fill.json")) else {}
for k, v in extra.items(): txt = txt.replace("{{" + k + "}}", v)
left = re.findall(r"\{\{.*?\}\}", txt); txt = re.sub(r"\{\{[A-Z0-9]+\}\}", "(run not finished when this form was written)", txt)
if left: print("placeholders still open:", left)
open(os.path.join(HERE, "REPORT.md"), "w", encoding="utf-8", newline="\n").write(txt)
print("REPORT.md written;", n, "; tables not used:", sorted(set(T) - used), "; findings without a short text:", [f["id"] for f in F if f["id"] not in short])
