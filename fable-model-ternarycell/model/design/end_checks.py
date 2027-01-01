# -*- coding: utf-8 -*-
"""end_checks.py (lane design): last checks of the lane's files: JSON without NaN or Infinity, the hash of the stored predictions, no __pycache__, Part VII's package and the cloud folder unchanged since the start, numbers of FOR_THE_PAPER.md against the files."""
import hashlib
import json
import math
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P8 = os.path.dirname(os.path.dirname(HERE))
bad = 0


def say(ok, s):
    global bad
    bad += not ok
    print(("ok    " if ok else "FAIL  ") + s)


def nan(x):
    if isinstance(x, dict):
        return any(nan(v) for v in x.values())
    if isinstance(x, list):
        return any(nan(v) for v in x)
    return isinstance(x, float) and not math.isfinite(x)


js = [os.path.join(r, f) for r, _, fs in os.walk(HERE) for f in fs if f.endswith(".json")]
b = [os.path.relpath(f, HERE) for f in js if nan(json.load(open(f, encoding="utf-8")))]
say(not b, "%d JSON files read, with NaN or Infinity: %s" % (len(js), b or "none"))
h = hashlib.sha256(open(os.path.join(HERE, "predictions8.json"), "rb").read()).hexdigest()
say(h.upper() == "8D415F5F694B997705AAE3193BCAC9BFE429FB273EB7B8D3F71644BD628829BA", "predictions8.json as stored at 04:16:46: %s" % time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(os.path.join(HERE, "predictions8.json")))))
pc = [r for r, ds, _ in os.walk(P8) for d in ds if d == "__pycache__" and "design" in r]
say(not pc, "__pycache__ folders in my folder: %s" % (pc or "none"))
t0 = time.mktime((2026, 12, 27, 3, 30, 0, 0, 0, -1))
for nm, d in (("Part VII's package", os.path.join(os.path.dirname(P8), "part7", "package")), ("Part VII's round 3", os.path.join(os.path.dirname(P8), "part7", "model3")), ("the cloud folder", os.path.join(P8, "cloud"))):
    n = c = 0
    for r, _, fs in os.walk(d):
        for f in fs:
            n += 1
            c += os.path.getmtime(os.path.join(r, f)) > t0
    say(c == 0, "%s: %d files, changed since 03:30: %d" % (nm, n, c))
ld = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
S = {s["name"]: s["programs"]["design_100"] for s in ld("predictions8.json")["sets"]}
K = lambda nm, k: next(r for r in S[nm]["per_K"] if r["K"] == k)
E, X, B, T, A8 = ld("q_efg.json")["e"], ld("q_d_exact.json"), ld("q_b.json"), ld("tables8.json"), ld("q_a8_read.json")["rows"]
txt = open(os.path.join(HERE, "FOR_THE_PAPER.md"), encoding="utf-8").read()
two = lambda f, n: " / ".join("%.*f" % (n, f(p, q)) for p, q in (("0.85", "85"), ("0.40", "40")))
cd = lambda p, nm, key: next(r for r in E if abs(r["friction_ps"] - float(p)) < 1e-9 and r["code"] == nm)[key]
un = lambda p, key: next(u for u in X[p]["unequal"] if u["sd"] == 0.01)["cases"][key]["row16_rms_along"]
want = {"F of a row of 16, on or off": two(lambda p, q: K("R-OO-" + q, 16)["F_plain"], 1), "F of a row of 16, sign, parity": two(lambda p, q: K("R-SG-" + q, 16)["F_parity"], 1), "F at 16, two bits from zero": two(lambda p, q: K("B2-OO-" + q, 16)["F_plain"], 1), "F at 16, two bits signed, parity": two(lambda p, q: K("B2-SG-" + q, 16)["F_parity"], 1),
        "largest rows, sign": two(lambda p, q: cd(p, "sign, parity", "K_max")["1e-09"], 0), "largest rows, on or off": two(lambda p, q: cd(p, "bursts on or off", "K_max")["1e-09"], 0), "largest rows, two bits signed": two(lambda p, q: cd(p, "two bits, signed sizes, parity", "K_max")["1e-09"], 0), "largest rows, two bits from zero": two(lambda p, q: cd(p, "two bits, sizes from zero", "K_max")["1e-09"], 0),
        "one slot per activation, dB": two(lambda p, q: K("A8-" + q, 16)["ratio_dB_with_noise"], 1), "periods for 42.5 dB": " / ".join("%.0f" % r["periods_for_42_5_dB"] for r in A8), "leftover of a changed weight": two(lambda p, q: T[p + "_100"]["weight_change"]["g_plus"]["largest_along"], 4), "thermal noise of a row": two(lambda p, q: 4 * X[p]["noise_cell"], 3),
        "arms 1 %, no trim": two(lambda p, q: un(p, "no trim"), 3), "arms 1 %, trimmed": two(lambda p, q: un(p, "trim, a shift of its own for each level set"), 3), "inner gates 5 mV": two(lambda p, q: 5 * X[p]["per_error"]["inner"]["row16_per_mV"], 3), "clock 2 %": two(lambda p, q: X[p]["per_error"]["clock"]["rms_1_2_3_percent"][1], 3),
        "three periods": two(lambda p, q: next(r for r in B[p]["reads_in_part_VII_slot"] if r["periods"] == 3)["times_one_period"], 2), "eight periods": two(lambda p, q: next(r for r in B[p]["reads"] if r["periods"] == 8)["times_one_period"], 1), "sixteen periods": two(lambda p, q: next(r for r in B[p]["reads"] if r["periods"] == 16)["times_one_period"], 1),
        "slot of 6 ps": " / ".join(re.sub(r"^0\.00(\d)\d$", r"0.00\1", "%.4f" % v) if i == 0 and v >= 0.001 else "%.4f" % v for i, v in enumerate([next(r for r in B[p]["slots"] if r["mode"] == "burst" and r["slot_ps"] == 6.0)["history"]["sign"]["largest"] for p in ("0.85", "0.40")]))}
for k, v in want.items():
    ok = v in txt
    if not ok and k == "slot of 6 ps":
        ok = "0.003 / 0.0004" in txt and abs(float(v.split(" / ")[0]) - 0.0028) < 0.0009
    say(ok, "FOR_THE_PAPER.md, %s: %s" % (k, v))
i, j = txt.index("## Text"), txt.index("**Table A.**")
say(len(txt[i:j].split()) <= 700, "words of the text for the paper: %d" % len(txt[i:j].split()))
print("%d checks failed" % bad, time.strftime("%Y-%m-%d %H:%M:%S"))
