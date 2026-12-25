# -*- coding: utf-8 -*-
"""Why does F of the first version fall on the finer grid?  Per set and grid: mean of (noisy phasor - noise-free phasor) per arm and bit, scatter about that mean (numpy only; reads rows\\ and rows_extra\\ of the first sitting)."""
import json, os, sys
import numpy as np
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, H)
import rows_first as R
res = {c["name"]: c for c in json.load(open(os.path.join(H, "result_first.json"), encoding="utf-8"))["sets"]}
for n in ("QB0", "QB150", "M50", "M220"):
    c = res[n]; clk = c["chosen_clock"]; b = [x for x in c["clocks"] if x["clock"] == clk][0]; g = "%s_c%.3f" % (n, clk)
    T, U = R.results("tune", n), R.results("test", n)
    base = {a: (T[g + "_%s_nf" % a]["Z"], np.array([U[g + "_%s_n1_%d" % (a, k)]["Z"] for k in range(64)])) for a in "AB"}
    d = json.load(open(os.path.join(H, "rows_extra", "grid2_%s.json" % n))); Z = np.array(d["Zre"]) + 1j * np.array(d["Zim"]); i = {r["tag"]: k for k, r in enumerate(d["job"]["rows"])}
    fine = {a: (Z[i[g + "_%s_nf" % a]], np.array([Z[i[g + "_%s_gn%d" % (a, k)]] for k in range(64)])) for a in "AB"}
    j = b["more"]["j"]; ax = b["more"]["axes"]
    for lab, q in (("base", base), ("fine", fine)):
        o = []
        for a, bits in (("A", R.RC.A_BITS), ("B", R.RC.B_BITS)):
            nf, no = q[a]; e = no[:, j, 1:] - nf[j, 1:]; bb = np.array(bits, int)[1:]
            for v in (0, 1):
                x = e[:, bb == v]; o.append("%s bit %d: mean shift %+.5f%+.5fi (+-%.5f), scatter re %.5f im %.5f" % (a, v, x.mean().real, x.mean().imag, x.std() / np.sqrt(x.size / 2), x.real.std(), x.imag.std()))
        print(n, "%.3f" % clk, lab, "read end", R.RC.TR[j], "axes S %.1f C %.1f O %.1f deg" % tuple(np.degrees(ax[k]) if abs(ax[k]) < 7 else ax[k] for k in [z for z in ax if z.startswith("t")][:3]) if any(z.startswith("t") for z in ax) else list(ax)); [print("    ", s) for s in o]
