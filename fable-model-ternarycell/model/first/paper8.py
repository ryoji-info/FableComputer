# -*- coding: utf-8 -*-
"""Builds FOR_THE_PAPER.md: the text (paper_text.md) with its numbers put in from the result files, two tables, and the list of claims with label, file and key.  Written 27 December 2026 (second sitting).
Every number of the text, of the tables and of the claims is fetched from a file by a key; nothing is typed by hand.  In paper_text.md and in CLAIMS a number is written {format|file:key}, for example {.4f|T0[friction_ps=0.85].step}; without a file name the file is result8_first.json.
A key is a path: names joined by dots, [n] for a place in a list, [name=value] for the entry of a list with that value.  Statements like "no read was wrong" are checked by the entries of ZERO (the numbers under these keys have to be 0).
usage: paper8.py"""
import math
import os
import re

import rows8 as W
from rows8 import HERE, now, sha

_files = {}


def load(f):
    return _files.setdefault(f, W.jload(HERE, f))


def at(key):
    f, p = key.split(":", 1) if ":" in key else ("result8_first.json", key); d = load(f)
    for part in re.findall(r"\[[^\]]*\]|[^.\[\]]+", p):
        if part[0] != "[":
            d = d[part]
        elif part[1] == "*":                                          # [*0.85]: a name with a dot in it
            d = d[part[2:-1]]
        elif "=" in part:
            k, v = part[1:-1].split("=", 1); hit = [x for x in d if str(x[k]) == v]; assert len(hit) == 1, (key, part, len(hit)); d = hit[0]
        else:
            d = d[int(part[1:-1])]
    return d


def number(m):
    fmt, key = m.group(1), m.group(2); f = lambda k: at(k.strip()); e = {"abs": abs, "max": max, "min": min, "sum": sum, "sqrt": math.sqrt, "round": round}
    if key.startswith("="):                                           # {fmt|= python expression with `key` in backquotes}
        x = eval(re.sub(r"`([^`]*)`", lambda q: "f(%r)" % q.group(1), key[1:]), dict(e, f=f, sets=lambda *n: [at("sets[name=%s]" % q) for q in n]))
    else:
        x = f(key)
    if fmt == "sci":
        a, b = ("%.1e" % x).split("e"); return "%s × 10^%d" % (a, int(b))
    return ("%" + fmt) % x if fmt != "," else format(x, ",")


def fill(t):
    return re.sub(r"\{([^|{}]+)\|([^{}]+)\}", number, t)


def keys(t):
    """the files and keys that a text takes its numbers from"""
    out = []
    for m in re.finditer(r"\{[^|{}]+\|([^{}]+)\}", t):
        for k in re.findall(r"`([^`]*)`", m.group(1)) if m.group(1).startswith("=") else [m.group(1)]:
            out.append(k if ":" in k else "result8_first.json:" + k)
    return list(dict.fromkeys(out))


def table_a():
    S = {s["name"]: {p["K"]: {t["noise_scale"]: t for t in p.get("tests", [])} for p in s["per_K"]} for s in at("sets")}; L = ["| K | reads per set | sign input, plain: F; wrong | sign input, parity: F; wrong | on or off, plain: F; wrong | sign, weights that change (half as many reads), parity: F; wrong |", "|---|---|---|---|---|---|"]
    for K in (1, 4, 16, 32, 64):
        g = lambda n, d: "%s; %s" % (", ".join("%.1f" % S["%s-%s" % (n, f)][K][1]["F_%s_from_rms" % d] for f in ("85", "40")), ", ".join("%d" % S["%s-%s" % (n, f)][K][1]["wrong_" + d] for f in ("85", "40"))); L.append("| %d | %s | %s | %s | %s | %s |" % (K, format(S["R-SG-85"][K][1]["reads"], ","), g("R-SG", "plain"), g("R-SG", "parity"), g("R-OO", "plain"), g("S-SG", "parity")))
    return "**Table A.** Rows of K cells at thermal noise, first code. F is half the distance between two counts over the spread of the test rows; first the number for 0.85 ps, then the one for 0.40 ps.\n\n" + "\n".join(L)


def table_b():
    S = {s["name"]: {p["K"]: p for p in s["per_K"]} for s in at("sets")}; L = ["| input of a slot | bits | decoding | reads | wrong | F |", "|---|---|---|---|---|---|"]
    for name, bits, n, d in (("burst on or off", 1, "R-OO", "plain"), ("sign of the burst", 1, "R-SG", "plain"), ("sign of the burst", 1, "R-SG", "parity"), ("four sizes from zero", 2, "B2-OO", "plain"), ("two sizes with signs", 2, "B2-SG", "plain"), ("two sizes with signs", 2, "B2-SG", "parity")):
        t = [S["%s-%s" % (n, f)][16]["tests"][0] for f in ("85", "40")]; assert t[0]["noise_scale"] == 1 and t[0]["reads"] == t[1]["reads"]; L.append("| %s | %d | %s | %s | %s | %s |" % (name, bits, d, format(t[0]["reads"], ","), "; ".join("%d" % x["wrong_" + d] for x in t), "; ".join("%.1f" % x["F_%s_from_rms" % d] for x in t)))
    a = [S["A8-" + f][16] for f in ("85", "40")]; L.append("| 8-bit value as a size with a sign | 8 | none, not rounded | %d | - | %s dB |" % (a[0]["reads"], "; ".join("%.1f" % x["ratio_dB_with_noise"] for x in a)))
    return "**Table B.** Ways to put an input on the clock, on a row of 16 cells at thermal noise, first code (0.85; 0.40 ps). For the two-bit inputs F is counted in thirds of a step; the last line gives the ratio of signal to error.\n\n" + "\n".join(L)


if __name__ == "__main__":
    import paper_claims as P
    for k in P.ZERO:
        assert at(k) == 0, "not zero: %s = %r" % (k, at(k))
    text = open(os.path.join(HERE, "paper_text.md"), encoding="utf-8").read().strip(); body = fill(text).replace("TABLE_A", table_a()).replace("TABLE_B", table_b()); words = len([w for w in re.sub(r"(?m)^\|.*$|^#.*$", "", body).split() if re.search(r"\w", w)]); L = [body, "", "## Claims", "", "Label of all: *in-model, one code* (Part VII's first code as extended here), until the second code and the recounts are there; where another label is needed it is said. Every number was put in by `paper8.py` from the key named after it (`result8_first.json`, SHA-256 `%s`, unless another file is named)." % sha(os.path.join(HERE, "result8_first.json")), ""]
    for i, (t, label, more) in enumerate(P.CLAIMS, 1):
        ks = keys(t) + [k if ":" in k else "result8_first.json:" + k for k in more]; same = {}
        for k in ks:
            f, p = k.split(":", 1); same.setdefault(f, []).append(p)
        L.append("%d. %s (%s) Source: %s." % (i, fill(t), label, "; ".join("`%s`: %s" % (f, ", ".join("`%s`" % p for p in v)) for f, v in same.items())))
    open(os.path.join(HERE, "FOR_THE_PAPER.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("FOR_THE_PAPER.md: %d words of text without the tables, %d claims, %d keys that must be zero are zero, %s" % (words, len(P.CLAIMS), len(P.ZERO), now()))
