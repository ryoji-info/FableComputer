# -*- coding: utf-8 -*-
"""g_g1c.py: G1c of lane err's second sitting: every case of the first sitting that used Part VII's noise of hot arms (F = 24 / 16)
beside the same case with lane physics' kinetic noise (F = 18.0 / 12.1; a cell 0.0278 / 0.0413 steps), on the first sitting's network.
usage: PY_VENV -B -X utf8 g_g1c.py      -> card\\g1c_kinetic.md, card\\g1c_kinetic.json    (processor; reads stores only)
Label: a small ternary network (one program): 4 blocks of width 256, trained on the series' own papers; not the 27-billion-parameter
model of the request."""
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
        first.update(jl(os.path.join(O, n)))
card = jl(os.path.join(CARD, "g1b_cases.jsonl"))
cs = {c["id"]: c for c in json.load(open(os.path.join(CARD, "g_cases2.json"), encoding="utf-8"))["cases"]}


def res(k):
    for r in (card.get(k + " | files of 17:00"), first.get(k), card.get(k)):
        if r is not None and ("kl" in r or "not_run" in r):
            return r
    return None


def cell(r, c):
    if r is None:
        return "not run yet"
    if "not_run" in r:
        e = r.get("expected_wrong_reads")
        return "placed (%s%s)" % (r["not_run"].split(":")[0], ("; %s wrong reads expected in %s" % (f(e), f(float(r["reads"])))) if e is not None else "")
    s = "KL %s +- %s; top %.2f +- %.2f %%" % (f(r["kl"]["mean"]), f(r["kl"]["sd"], 1), 100 * (1 - r["same_top"]["mean"]), 100 * r["same_top"]["sd"])
    if c["kind"] != "analogue" and r.get("reads"):
        s += "; wrong %s of %s" % (f(float(r["wrong_reads"]), 3), f(float(r["reads"])))
    return s


def size(c):
    if c["kind"] == "reads":
        return "rate %s" % f(c["rate_normal_estimate"])
    if c["kind"] == "analogue":
        return "sigma_cell %s (%s dB)" % (f(c["sigma_cell"]), f(c["nominal_dB"]))
    return "sigma_cell %s" % f(c["sigma_cell"])


rows = []
for k, c in cs.items():
    if c.get("kinetic_of"):
        o = cs.get(c["kinetic_of"])
        rows.append(dict(old=c["kinetic_of"], new=k, old_size=size(o) if o else "-", new_size=size(c), old_result=cell(res(c["kinetic_of"]), o) if o else "-", new_result=cell(res(k), c)))
md = ["# G1c. Cases with Part VII's noise of hot arms (F = 24 / 16) and with lane physics' kinetic noise (F = 18.0 / 12.1)", "",
      "Made by g_g1c.py at %s. Label: **a small ternary network (one program)**, the first sitting's network (4 blocks of width 256, trained on the series' own papers; not the 27-billion-parameter model of the request). KL per byte from the clean output, +- sd over 20 draws; top = share of the 2,048 positions (512 for fixed errors of rounded reads, 1,024 for A8 with fixed errors) whose most likely next byte changed. Old: the first sitting (processor) or this sitting's card runs of G1b; new: card, this sitting (`card\\g1b_cases.jsonl`). Noise of the new cases: physics\\REPORT.md (10:22:04), P2. Lane arch's published reader: its stored spread split into the hot arms' part and the rest (inferred)." % time.strftime("%Y-%m-%d %H:%M:%S"), "",
      "| case with Part VII's hot arms | size | result | case with kinetic noise | size | result |", "|---|---|---|---|---|---|"]
for r in rows:
    md.append("| %s | %s | %s | %s | %s | %s |" % (r["old"], r["old_size"], r["old_result"], r["new"].replace(r["old"], "(same)"), r["new_size"], r["new_result"]))
open(os.path.join(CARD, "g1c_kinetic.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
json.dump(dict(what=__doc__, time=time.strftime("%Y-%m-%d %H:%M:%S"), rows=rows), open(os.path.join(CARD, "g1c_kinetic.json"), "w", encoding="utf-8"), indent=1)
print(len(rows), "pairs;", sum(1 for r in rows if not r["new_result"].startswith("not run")), "new ones run or placed")
