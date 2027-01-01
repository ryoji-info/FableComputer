# -*- coding: utf-8 -*-
"""g_report.py (lane design, second sitting): writes REPORT_G.md.  Every number comes from a file (card\\g_*.json, or a file of the first sitting) through this program; the sentences are written by hand.
Usage: python g_report.py"""
import hashlib
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
CARD = os.path.join(HERE, "card")
J = lambda f: json.load(open(os.path.join(CARD, f), encoding="utf-8"))
D = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
T = lambda p: open(os.path.join(CARD, "tables_%s.md" % p), encoding="utf-8").read().split("\n\n")
subprocess.run([sys.executable, "-B", "-X", "utf8", os.path.join(HERE, "g_tables.py")], check=True, stdout=subprocess.DEVNULL)
g1, g2, g3, g3b, g4, g5, g6, g7, g8, p4 = (J(f) for f in ("g_g1.json", "g_g2.json", "g_g3.json", "g_g3b.json", "g_g4.json", "g_g5.json", "g_g6.json", "g_g7.json", "g_g8.json", "g_pred4.json"))
free, qd, nz, sp, tm, gen, chk, chr_ = (J(f) for f in ("g_t1_free.json", "g_t1_qd.json", "g_t1_noise.json", "g_t1_sp.json", "g_t1_time.json", "g_t1_gen.json", "g_check_count.json", "g_check_rows.json"))
FR = (0.85, 0.40)


def st(f, a="%.2f", s=" / "):
    """a function of the friction time -> 'x / y'"""
    return s.join(a % f(ps) for ps in FR)


def small(x, d=0):
    """5.2e-10 -> 5e-10"""
    a, b = (("%." + str(d) + "e") % x).split("e")
    return "%se%d" % (a, int(b))


near = lambda a, b: abs(a - b) < 1e-9
G2 = {(s["name"], s["noise_scale"]): dict(s, k={r["K"]: r for r in s["per_K"]}) for s in g2["sets"]}
nm = lambda t, ps: "%s-%s" % (t, "85" if ps == 0.85 else "40")
c3 = lambda ps, cl, tr: [c for c in g3["cases"] if near(c["friction_ps"], ps) and c["tolerances"] == cl and (c["trim"] == "no trim") == (tr == "no")][0]
c3b = lambda ps, cl, tr: [c for c in g3b["cases"] if near(c["friction_ps"], ps) and c["tolerances"] == cl and (c["trim"] == "no trim") == (tr == "no")][0]
c4 = lambda ps, ca, sc, n: [c for c in g4["cases"] if near(c["friction_ps"], ps) and c["case"].startswith(ca) and c["noise_scale"] == sc and c["periods"] == n][0]
EQ, MY, MN = "equal arms", "middle class of errors, longer arm trimmed", "middle class of errors, no trim"
c5 = lambda ps, sc, K: [r for c in g5["cases"] if near(c["friction_ps"], ps) and c["noise_scale"] == sc for r in c["per_K"] if r["K"] == K][0]
c5a = lambda ps, sc: [c for c in g5["cases"] if near(c["friction_ps"], ps) and c["noise_scale"] == sc][0]
c6 = lambda ps, sd, tr, n: [c for c in g6["cases"] if near(c["friction_ps"], ps) and c["scatter_of_the_lengths"] == sd and c["trim"] == tr and c["periods"] == n][0]
c7 = lambda ps, w: [c for c in g7["cases"] if near(c["friction_ps"], ps) and c["noise"].startswith(w)][0]
TR = "longer arm trimmed"
dc = D("design_choice8.json")["numbers"]
ph = {ps: D("q_a_phase_%s.json" % ("85" if ps == 0.85 else "40"))["F_plain_mean_over_slots"] for ps in FR}
a8 = {x["friction_ps"]: x for x in D("q_a8_read.json")["rows"]}


def need(ps, sd, tr, line=42.5):
    """carrier periods that reach the line, by interpolation of 10^(dB/10) between the runs (it grows evenly with the read); None if the longest read does not"""
    k = [(n, 10 ** (c6(ps, sd, tr, n)["ratio_dB_from_single_cells"] / 10)) for n in (1, 3, 8, 16, 29, 32, 52, 64)]
    y = 10 ** (line / 10)
    for (a, b), (c, d) in zip(k, k[1:]):
        if b < y <= d:
            return a + (y - b) / (d - b) * (c - a)
    return None


sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
exec(open(os.path.join(HERE, "g_report_text.py"), encoding="utf-8").read())
open(os.path.join(HERE, "REPORT_G.md"), "w", encoding="utf-8", newline="\n").write(TEXT)
print("REPORT_G.md written", time.strftime("%H:%M:%S"), len(TEXT), "characters", len(TEXT.split()), "words")
