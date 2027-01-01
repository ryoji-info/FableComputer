# -*- coding: utf-8 -*-
"""g_fixedtab.py: the fixed errors (unequal arms, budgets, the codes' sets U) on the three networks side by side (second sitting of lane
err, second subagent, 19:36).  usage: PY_VENV -B -X utf8 g_fixedtab.py  -> card\\fixed_three.md (reads stores only)
Label: a small ternary network (one program)."""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card"); O = os.path.join(HERE, "out")


def jl(p):
    d = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                try:
                    r = json.loads(l); d[r["key"]] = r
                except ValueError:
                    pass
    return d


first = {}
for n in sorted(os.listdir(O)):
    if n.startswith("d1_cases_ternary") and n.endswith(".jsonl"):
        first.update(jl(os.path.join(O, n)))
g1b = jl(os.path.join(CARD, "g1b_cases.jsonl"))
e6, e8 = jl(os.path.join(CARD, "eval_t6x384.jsonl")), jl(os.path.join(CARD, "eval_t8x512.jsonl"))
IDS = ["D16 0.85 ps arms 0.5 % unequal, no trim", "D16 0.85 ps arms 2.0 % unequal, no trim", "D16 0.40 ps arms 2.0 % unequal, no trim", "D16 0.85 ps budget middle, no trim",
       "D16 0.85 ps budget middle, trimmed", "D16 0.85 ps code first, set U", "D16 0.40 ps code first, set U", "D16 0.85 ps code second, set U", "D16 0.40 ps code second, set U",
       "D16 0.85 ps arms 2.0 % unequal, no trim, kinetic hot noise", "D16 0.40 ps arms 2.0 % unequal, no trim, kinetic hot noise",
       "A8 0.85 ps arms 0.5 % unequal, no trim", "A8 0.85 ps arms 2.0 % unequal, no trim", "A8 0.40 ps arms 2.0 % unequal, no trim", "A8 0.85 ps budget middle, no trim",
       "A8 0.85 ps budget middle, trimmed", "A8 0.40 ps budget loose, no trim", "A8 0.85 ps code first, set U", "A8 0.40 ps code second, set U"]


def cell(r):
    if not r or "kl" not in r:
        return "-"
    return "%.2g +- %.1g; %.2f %%" % (r["kl"]["mean"], r["kl"]["sd"], 100 * (1 - r["same_top"]["mean"]))


md = ["# Fixed errors on the three networks (KL +- sd over 20 patterns; top byte changed)", "",
      "Label: a small ternary network (one program); three small networks trained on the series' own papers. Rounded reads: 4 windows (512 positions); A8: 8 windows (1,024). Small network: first sitting (processor) or this sitting (`card\\g1b_cases.jsonl`); larger: this sitting (`card\\eval_<net>.jsonl`).", "",
      "| case | 4 x 256 | 6 x 384 | 8 x 512 |", "|---|---|---|---|"]
for i in IDS:
    s = first.get(i) if (first.get(i) and "kl" in first.get(i)) else g1b.get(i)
    md.append("| %s | %s | %s | %s |" % (i, cell(s), cell(e6.get("case " + i)), cell(e8.get("case " + i))))
open(os.path.join(CARD, "fixed_three.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
print("\n".join(md[4:]))
