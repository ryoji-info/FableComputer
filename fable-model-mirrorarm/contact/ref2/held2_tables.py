# -*- coding: utf-8 -*-
"""R2: puts the held states of held2.py together -> held2_ref.json (result_schema.md, part 1) and held2_tables.md (reference subagent, second part, 23 December 2026).
Compared with one R for both bits: ref/held_ref.json (57.2, 100, 150, 200 ohm um) and the 65 ohm um rows of this part.  Read end 42.864 (index 1), as the reports of this morning.
Also: check of the grid (200 against 400 cells), check against the linear solution at the smallest clock, check against this morning's R_rest rows (the law with a = 0.5 at 57.2)."""
import glob
import hashlib
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
parts = [os.path.join(HERE, n) for n in ("held2_N_200.json", "held2_D_200.json", "held2_N_400_published.json", "held2_D_400_published.json") if os.path.exists(os.path.join(HERE, n))]
P = [J(p) for p in parts]
rows = [r for p in P for r in p["rows"]]
out = dict(code="ref", cells=200, cells_note="rows with 'cells': 400 are the finer grid at the published clocks", read_ends=P[0]["read_ends"], steps_per_period={os.path.basename(f): p["steps_per_period"] for f, p in zip(parts, P)},
           note="Held states of the reference (third program, density form), contact law R(bit) = R x (rest density)^(-law); speeds: umax in the grid cells over the read slot, umax_run_faces on the cell faces over the whole run; meaning: held2.py", rows=rows)
json.dump(out, open(os.path.join(HERE, "held2_ref.json"), "w"), indent=1)
held = {(x["design"], x["R"], x["clock"]): x for x in J(C, "ref", "held_ref.json")["states"] if x["form"] == "density" and x["cells"] == 200}
rrest = {(x["design"], x["clock"]): x for x in J(C, "ref", "held_ref.json")["states"] if x["form"] == "R_rest" and x["cells"] == 200}
X = {(r["design"], r["R"], r["law"], r["clock"], r["cells"], r["bit"]): r for r in rows}
q = 1


def st(d, R, a, c, n=200):
    """Z0, Z1, speed; None where the state does not exist"""
    if a == 0 and R != 65:
        x = held[d, float(R), c]
        if x["unequal"][q] is None:
            return None
        return [x["size%d" % b][q] * np.exp(1j * np.radians(x["phase%d_deg" % b][q])) for b in (0, 1)] + [x["speed"]]
    p = [X[d, float(R), a, c, n, b] for b in (0, 1)]
    if any(r["failed"] for r in p):
        return None
    return [complex(*r["Z"][q]) for r in p] + [max(r["umax"] for r in p)]


L = []
for d in "ND":
    if not any(r["design"] == d and r["cells"] == 200 for r in rows):
        continue
    clocks = sorted({r["clock"] for r in rows if r["design"] == d and r["cells"] == 200})
    L += ["", "**%s.** Wave for unequal bits (bold), in brackets over the value with one R for both bits; below it the sizes of bit 0 and bit 1 and the phase of bit 1 against bit 0." % ("N, no drift" if d == "N" else "D, drift 0.05975"), "",
          "| contact | " + " | ".join("clock %.3f" % c for c in clocks) + " |", "|---" * (len(clocks) + 1) + "|"]
    for a in (0.0, 0.26, 0.5):
        for R in (57.2, 65.0, 100.0, 150.0, 200.0):
            t = []
            for c in clocks:
                s, o = st(d, R, a, c), st(d, R, 0.0, c)
                if s is None:
                    t.append("no state")
                    continue
                D = abs(s[1] - s[0])
                t.append("**%.4f**%s<br>%.3f / %.3f, %+.1f°" % (D, "" if a == 0 else " (%.2f)" % (D / abs(o[1] - o[0])), abs(s[0]), abs(s[1]), np.degrees(np.angle(s[1] / s[0]))))
            L.append("| %g%s | " % (R, "" if a == 0 else ", a = %g" % a) + " | ".join(t) + " |")
    L += ["", "Largest fluid speed at the clock %.3f (grid cells, read slot; for one R at 57.2, 100, 150, 200 the stored speed on the cell faces): " % clocks[-1]
          + "; ".join("%g%s: %.3f" % (R, "" if a == 0 else ", a = %g" % a, st(d, R, a, clocks[-1])[2]) for a in (0.0, 0.26, 0.5) for R in (57.2, 65.0, 100.0, 150.0, 200.0) if st(d, R, a, clocks[-1])) + "."]
chk = []
L += ["", "**Finer grid** (400 against 200 cells):", "", "| design, contact, clock | 200 cells: sizes, wave for unequal bits | 400 cells | difference of the wave for unequal bits |", "|---|---|---|---|"]
for k in sorted({(r["design"], r["R"], r["law"], r["clock"]) for r in rows if r["cells"] == 400}, reverse=True):
    if (k[0], k[1], k[2], k[3], 200, 0) not in X and k[3] == 0.12:
        a4 = st(*k, 400)
        L.append("| %s, %g, a = %g, %.3f | (not run) | %.4f %.4f, %.5f | |" % (*k, abs(a4[0]), abs(a4[1]), abs(a4[1] - a4[0])))
        continue
    a2, a4 = st(*k), st(*k, 400)
    chk.append(abs(a2[1] - a2[0]) / abs(a4[1] - a4[0]) - 1)
    L.append("| %s, %g, a = %g, %.3f | %.4f %.4f, %.5f | %.4f %.4f, %.5f | %+.2f %% |" % (*k, abs(a2[0]), abs(a2[1]), abs(a2[1] - a2[0]), abs(a4[0]), abs(a4[1]), abs(a4[1] - a4[0]), 100 * chk[-1]))
if os.path.exists(os.path.join(HERE, "r3_tables.json")):
    lin = {(x["design"], x["R"], x["law"]): x for x in J(HERE, "r3_tables.json")["cases"]}
    w = []
    for (d, R, a), x in lin.items():
        s = st(d, R, a, 0.06) if any(r["design"] == d and r["cells"] == 200 for r in rows) else None
        if s:
            w.append((abs(s[1] - s[0]) / 0.06 / x["unequal"] - 1, d, R, a))
    L += ["", "**Against the linear solution** at the smallest clock 0.060, wave for unequal bits per unit clock: held over linear minus 1 between %+.1f %% (%s, %g, a = %g) and %+.1f %% (%s, %g, a = %g), %d cases." % (100 * min(w)[0], *min(w)[1:], 100 * max(w)[0], *max(w)[1:], len(w))]
v = []
for (d, c), x in rrest.items():
    if (d, 57.2, 0.5, c, 200, 0) in X:
        s = st(d, 57.2, 0.5, c)
        v.append(max(abs(s[b] / (x["size%d" % b][q] * np.exp(1j * np.radians(x["phase%d_deg" % b][q]))) - 1) for b in (0, 1)))
L += ["", "**Against this morning's rows** with the law a = 0.5 at 57.2 ohm um (held_ref.json, form R_rest): %d states, phasors within %.1e." % (len(v), max(v))]
open(os.path.join(HERE, "held2_tables.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("\n".join(L))
print("held2_ref.json: %d rows, SHA-256 %s" % (len(rows), hashlib.sha256(open(os.path.join(HERE, "held2_ref.json"), "rb").read()).hexdigest()))
