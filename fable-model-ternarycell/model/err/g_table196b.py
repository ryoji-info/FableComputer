# -*- coding: utf-8 -*-
# g_table196b.py: copied from g_table196.py (first subagent of this sitting) by the second subagent (about 17:05 JST, by the file's time); changed: the case list is
# card\g_cases2.json (files as they stand at 17:00), re-runs under "<id> | files of 17:00" are used where the numbers changed, and the new
# cases (kinetic noise of hot arms, G1c; physics' final form) stand in a second table beside the case they replace.
"""g_table196b.py: one table of all 196 cases of the first sitting's list on its own network (net\\ternary.npz), each marked as run by
the first sitting (processor) or on the card (this sitting), or placed by its rate; then the new cases.
usage: PY_VENV -B -X utf8 g_table196b.py      -> card\\g1b_table196.md, card\\g1b_table196.json      (processor; reads stores only)
Label: a small ternary network (one program)."""
import os, json, time

HERE = os.path.dirname(os.path.abspath(__file__)); CARD = os.path.join(HERE, "card"); O = os.path.join(HERE, "out")


def jl(p):
    d = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); d[r["key"]] = r
    return d


def f(x, n=3):
    if x is None:
        return "-"
    if x == 0:
        return "0"
    a = abs(x)
    return ("%.*e" % (n - 1, x)) if (a < 1e-3 or a >= 1e5) else ("%.*g" % (n, x))


first = {}
for n in sorted(os.listdir(O)):
    if n.startswith("d1_cases_ternary") and n.endswith(".jsonl"):
        for k, v in jl(os.path.join(O, n)).items():
            first[k] = dict(v, store="out\\" + n)
card = {k: dict(v, store="card\\g1b_cases.jsonl") for k, v in jl(os.path.join(CARD, "g1b_cases.jsonl")).items()}
G = json.load(open(os.path.join(CARD, "g_cases2.json"), encoding="utf-8"))
NUMCH = ("sigma_row", "sigma_cell", "rate_normal_estimate", "table of U", "eps_rms", "cell_rms")
rows = []
for c in G["cases"]:
    k = c["id"]
    r1, r2, r3 = first.get(k), card.get(k), card.get(k + " | files of 17:00")
    changed = c.get("origin", "").startswith("first sitting's list, changed") and any(w in c["origin"] for w in NUMCH)
    note = ""
    if r3 is not None and "kl" in r3:
        who, r = "card (this sitting; numbers of the files of 17:00)", r3
        if r1 is not None and "kl" in r1:
            note = "first sitting with the numbers of then: KL %s, top changed %.2f %%" % (f(r1["kl"]["mean"]), 100 * (1 - r1["same_top"]["mean"]))
    elif r1 is not None and "kl" in r1 and not changed:
        who, r = "first sitting (processor)", r1
    elif r2 is not None and "kl" in r2:
        who, r = "card (this sitting)", r2
    elif r2 is not None:
        who, r = "placed (card list): " + r2["not_run"].split(":")[0], r2
    elif r1 is not None:
        who, r = "placed (first sitting): " + r1["not_run"].split(":")[0], r1
    else:
        who, r = "not done", {}
    size = ("sigma of a read %s steps, rate %s (normal estimate)" % (f(c["sigma_row"]), f(c["rate_normal_estimate"]))) if c["kind"] == "reads" else ("sigma_cell %s, %s dB" % (f(c["sigma_cell"]), f(c["nominal_dB"]))) if c["kind"] == "analogue" else c["what"]
    rows.append(dict(id=k, new=bool(c.get("new")), kinetic_of=c.get("kinetic_of"), kind=c["kind"], version=c.get("version"), friction_ps=c.get("friction_ps"), size=size, rate=c.get("rate_normal_estimate"), run_by=who, note=note,
                     kl=r.get("kl"), same_top=r.get("same_top"), loss_added=r.get("loss_added"), wrong_reads=r.get("wrong_reads"), reads=r.get("reads"), expected_wrong_reads=r.get("expected_wrong_reads"),
                     positions=r.get("positions"), draws=r.get("draws"), store=r.get("store"), source=c.get("source"), label=c.get("label"), origin=c.get("origin"),
                     engine=r.get("engine", "processor (PY_SYS, PyTorch 2.6.0+cpu)" if (r is r1 and r1 is not None) else None)))
old = [r for r in rows if not r["new"]]; new = [r for r in rows if r["new"]]
cnt = {}
for r in old:
    k = r["run_by"].split(": ")[0]; cnt[k] = cnt.get(k, 0) + 1
md = ["# All 196 cases of the first sitting's list on its own network, and the new cases", "",
      "Made by g_table196b.py at %s. Label: **a small ternary network (one program)**: 4 blocks of width 256, 2.75 million parameters, trained on the series' own papers; not the 27-billion-parameter model of the request, and what holds for it need not hold for 27 billion parameters. KL = mean KL divergence per byte from the clean output (+- standard deviation over the draws); top = share of positions whose most likely next byte changed (+- sd). Case list: `card\\g_cases2.json` (files as they stand at 17:00 JST). For rates above about 1.6e-2 the count of wrong reads is the rate times the reads (an expectation, check finding E14)." % time.strftime("%Y-%m-%d %H:%M:%S"),
      "", "Counts of the 196: " + "; ".join("%s %d" % (k, v) for k, v in sorted(cnt.items())) + ".", "",
      "| # | case | kind | size of the error | run by | wrong reads counted | KL | top byte changed | positions x draws |", "|---|---|---|---|---|---|---|---|---|"]


def line(i, r):
    kl = "%s +- %s" % (f(r["kl"]["mean"]), f(r["kl"]["sd"], 1)) if isinstance(r["kl"], dict) else "-"
    top = "%.2f +- %.2f %%" % (100 * (1 - r["same_top"]["mean"]), 100 * r["same_top"]["sd"]) if isinstance(r["same_top"], dict) else "-"
    wr = ("%d of %s" % (r["wrong_reads"], f(float(r["reads"])))) if (r.get("wrong_reads") is not None and r.get("reads")) else (("%s expected in %s" % (f(r["expected_wrong_reads"]), f(float(r["reads"])))) if r.get("expected_wrong_reads") is not None else "-")
    pd = "%s x %s" % (r["positions"], r["draws"]) if r.get("positions") else "-"
    who = r["run_by"] + ((" [" + r["note"] + "]") if r["note"] else "")
    return "| %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (i, r["id"], r["kind"], r["size"], who, wr, kl, top, pd)


for i, r in enumerate(old, 1):
    md.append(line(i, r))
md += ["", "**New cases** (not among the 196): the kinetic noise of hot arms from physics\\REPORT.md, P2 (a cell 0.0278 / 0.0413 steps, F = 18.0 / 12.1) in place of Part VII's F = 24 / 16 (task G1c; column 'in place of'), and the other cases of physics' final form (rows of 16 hot cells read over three periods, the middle budget, the strip as a line taken as a normal error of every read: inferred).", "",
       "| # | case | in place of | size of the error | run by | wrong reads counted | KL | top byte changed | positions x draws |", "|---|---|---|---|---|---|---|---|---|"]
for i, r in enumerate(new, 1):
    kl = "%s +- %s" % (f(r["kl"]["mean"]), f(r["kl"]["sd"], 1)) if isinstance(r["kl"], dict) else "-"
    top = "%.2f +- %.2f %%" % (100 * (1 - r["same_top"]["mean"]), 100 * r["same_top"]["sd"]) if isinstance(r["same_top"], dict) else "-"
    wr = ("%d of %s" % (r["wrong_reads"], f(float(r["reads"])))) if (r.get("wrong_reads") is not None and r.get("reads")) else (("%s expected in %s" % (f(r["expected_wrong_reads"]), f(float(r["reads"])))) if r.get("expected_wrong_reads") is not None else "-")
    pd = "%s x %s" % (r["positions"], r["draws"]) if r.get("positions") else "-"
    md.append("| %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (i, r["id"], r["kinetic_of"] or "-", r["size"], r["run_by"], wr, kl, top, pd))
open(os.path.join(CARD, "g1b_table196.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), counts_of_the_196=cnt, cases=old, new_cases=new), open(os.path.join(CARD, "g1b_table196.json"), "w", encoding="utf-8"), indent=1, allow_nan=False)
print(cnt, "new:", len(new), "of them run:", sum(1 for r in new if r["kl"] is not None))
