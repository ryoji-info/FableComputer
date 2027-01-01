# -*- coding: utf-8 -*-
"""g_d3sum.py: summary of D3 (d) of lane err's second sitting (card\\d3all.jsonl): for every pair (network trained with the errors
switched on from the first step, its control of the same seed and size), the loss under every kind of error and the difference
draw by draw (the draws of a kind have the same seeds for every network), with its standard error over the 20 draws.
usage: PY_VENV -B -X utf8 g_d3sum.py      -> card\\d3_summary.md, card\\d3_summary.json    (processor; reads the store only)
Label: a small ternary network (one program); networks of 4 blocks of width 256 trained on the series' own papers."""
import os, json, time, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card")
st = {}
p = os.path.join(CARD, "d3all.jsonl")
if os.path.exists(p):
    for l in open(p, encoding="utf-8"):
        if l.strip():
            r = json.loads(l); st[r["key"]] = r
nets = sorted({r["network"] for r in st.values()})
kinds = []
for r in st.values():
    if r["errors"] not in kinds:
        kinds.append(r["errors"])
PAIRS = [(a, a.replace("t4c", "t4a")) for a in nets if a.startswith("t4c") and a.replace("t4c", "t4a") in nets]
out = dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), pairs=[])
md = ["# D3 (d): training with the errors switched on from the first step (A8 noise of 10 dB, nominal scale), against controls", "",
      "Made by g_d3sum.py at %s from `card\\d3all.jsonl`. **Label: a small ternary network (one program)**: networks of 4 blocks of width 256 (the first sitting's size) trained on the card on the series' own papers, 3,300 steps, the first sitting's recipe; not the 27-billion-parameter model of the request. Loss in nats per byte on all 475 held-out windows (121,600 positions); 20 draws of the errors, the same seeds for every network; difference = noisy-trained minus control, draw by draw, +- its standard error (sd over the draws / root 20). 'last' = the state after 3,300 steps, 'best' = the state with the lowest clean selection loss." % time.strftime("%Y-%m-%d %H:%M:%S"), ""]
for c, a in PAIRS:
    md += ["## %s (control) against %s (trained with A8 at 10 dB from the first step)" % (c, a), "", "| test | control | trained with noise | difference | what the error costs the control |", "|---|---|---|---|---|"]
    pr = dict(control=c, noisy=a, rows=[])
    cl = st.get("%s | none" % c)
    for k in kinds:
        rc, ra = st.get("%s | %s" % (c, k)), st.get("%s | %s" % (a, k))
        if not rc or not ra:
            continue
        x, y = np.array(rc["losses"]), np.array(ra["losses"])
        d = y - x
        se = float(d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else 0.0
        cost = float(x.mean() - cl["loss"]["mean"]) if cl else None
        pr["rows"].append(dict(test=k, control=float(x.mean()), noisy=float(y.mean()), difference=float(d.mean()), standard_error=se, cost_to_control=cost, draws=len(d)))
        md.append("| %s | %.4f | %.4f | %+.4f +- %.4f | %s |" % (k, x.mean(), y.mean(), d.mean(), se, ("%+.4f" % cost) if cost is not None else "-"))
    md.append("")
    out["pairs"].append(pr)
open(os.path.join(CARD, "d3_summary.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(out, open(os.path.join(CARD, "d3_summary.json"), "w", encoding="utf-8"), indent=1)
print(len(PAIRS), "pairs;", nets)
