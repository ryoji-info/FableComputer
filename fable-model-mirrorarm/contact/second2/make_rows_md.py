# -*- coding: utf-8 -*-
"""Writes ROWS.md: where the rows of the second code are and how a row file is laid out.  The list of files is made from the files themselves.
usage: python make_rows_md.py"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import drive2 as D2

T = []; p = T.append
A, B = "".join(map(str, D2.BITS["A"])), "".join(map(str, D2.BITS["B"]))
p("""# The row files of the second code (folder second2)

Written by `make_rows_md.py` from the files themselves. All rows with noise, and the noise-free pairs that belong to them, are in the folder `rows`.

## Files

- `rows/tune_NN.json`: step 3, tuning rows (all sets, all clocks): for each set and clock one noise-free pair and 8 pairs with the noise size of the set.
- `rows/test_NN.json`: step 4, test rows at the chosen clock.
- `rows/less_NN.json`: step 4b, rows with half and with a quarter of the noise size (only for the sets that needed it).
- `rows/<name>.job.json`: the list of rows that the batch was asked for. `rows/<name>.log`: what the batch printed.
- `rows/choice.json`: per set the clock, read end, axes, thresholds and margins as frozen from the tuning rows, before any test row was run.
- A set can be spread over two files. The file name says nothing about the set: every row carries its own names.

## Layout of a row file

JSON, one object. The keys at the top: `job`, `device`, `engine`, `cells` (240 grid cells), `m` (1751 time steps per half carrier period), `dt`, `nsteps`, `seconds_run`, `finished`, `read_ends`, `slot` (length of a slot in model time units), and `rows`, a list. Every entry of `rows` is one arm of one pair:

| key | what it is |
|---|---|
| `set` | name of the set, e.g. `N_57.2`, `N_65_law0.5`, `N_57.2_ruleA`; see the table below |
| `design`, `R`, `law`, `rule` | N or D; contact in ohm um at the rest density 1; exponent of the contact law (0: one R for both bits); noise rule B or A |
| `J` | drift in model units (0 or 0.059611) |
| `clock` | size of the clock |
| `what` | `tune`, `test` or `less` |
| `scale` | the noise in units of the set's noise size: 0 (noise-free), 1, 2, 3, 4, 0.5, 0.25 |
| `noise` | the noise size of this row, `scale` times the set's `A_n` |
| `pair` | number of the pair, from 1; 0 for the noise-free pair |
| `arm` | A or B. The two rows with the same set, clock, what, scale and pair are the two arms of one half adder |
| `seed` | seed of the noise; arm B has the seed of arm A plus 1; null without noise |
| `Z` | `Z[k][j]` = [real part, imaginary part] of the drain wave of the density (in units of the rest density) in slot k = 0 ... 16 at read end j = 0 ... 4. It is the phasor of the fit over the carrier period that ends at the read end (function `slot_phasors` of the package's `phase/code/r3core.py`, as Part VI reads it) |
| `umax` | largest fluid speed in the grid cells over the 17 slots, in units of 2.3312e6 m/s; `umax_slot`: the same slot by slot; `umax_run`: with the last bit of the run after slot 16; `umax_x0`: at x = 0 itself |
| `density_min` | smallest density in the grid cells after any time step, in units of the rest density without a gate level |
| `failed` | true if a density was ever 1e-6 or less, or a number is not finite |""")
p("\nRead ends j = 0 ... 4, in model time units after the start of the slot: %s. Slot 0 is not counted; slots 1 to 16 are." % ", ".join("%.3f" % x for x in D2.R.TR))
p("\nBits, slot 0 to 16. Arm A: %s. Arm B: %s. Level of the source-side S gate: bit 0 is %.2f, bit 1 is +%.2f. In arm A the bit is a, in arm B it is b." % (" ".join(A), " ".join(B), D2.LEV[0], D2.LEV[1]))
p("The ports of a pair are Z_A - Z_B (SUM) and Z_A + Z_B (CARRY and OR), slot by slot.")
p("\n## Sets\n\n| set | design, contact, law, noise rule | noise size `A_n` | clocks of the tuning rows | chosen clock, read end | rows: tuning; test; step 4b | files |\n|---|---|---|---|---|---|---|")
D = {}
for f in D2.files():
    for r in D2.load(D2.OUT, f)["rows"]:
        x = D.setdefault(r["set"], {}); x.setdefault(r["what"], []).append((r["scale"], f))
fz = D2.load(D2.OUT, "choice.json")["sets"] if os.path.exists(os.path.join(D2.OUT, "choice.json")) else {}
for n, s in D2.SETS.items():
    x = D.get(n, {}); fs = sorted({f for w in x.values() for _, f in w}); num = lambda w: len(x.get(w, []))
    sc = lambda w: ", ".join("%d at %g x" % (sum(1 for q, _ in x[w] if q == m), m) for m in sorted({q for q, _ in x.get(w, [])}, reverse=w == "less")) or "none"
    p("| `%s` | %s, %g ohm um, exponent %g, rule %s | %.6f | %s | %s | %s; %s; %s | %s |" % (n, s["design"], s["R"], s["law"], s["rule"], s["A_n"], ", ".join("%.3f" % c for c in s["clocks"]), "%.3f, %.3f" % (fz[n]["clock"], fz[n]["read_end"]) if n in fz else "-", sc("tune"), sc("test"), sc("less"), ", ".join("`%s`" % f for f in fs)))
p("\nSeeds (arm A): the formulas of `common/plan_values.json`, keys `seeds` and `seeds_added`; written out in `drive2.py`, function `seeds`. The sets without a contact repeat Part VI's own seeds.")
p("\n## Files with their size, number of rows and SHA-256\n\n| file | finished | rows | bytes | SHA-256 |\n|---|---|---|---|---|")
for f in D2.files() + (["choice.json"] if fz else []):
    b = open(os.path.join(D2.OUT, f), "rb").read(); d = json.loads(b)
    p("| `rows/%s` | %s | %s | %d | %s |" % (f, d.get("finished") or d.get("written"), len(d["rows"]) if "rows" in d else "-", len(b), hashlib.sha256(b).hexdigest()))
p("""
## Read them in five lines

    import json, numpy as np
    rows = json.load(open("rows/tune_01.json", encoding="utf-8"))["rows"]
    z = {(r["set"], r["clock"], r["what"], r["scale"], r["pair"], r["arm"]): np.array(r["Z"])[..., 0] + 1j * np.array(r["Z"])[..., 1] for r in rows}
    ZA, ZB = z["N_0", 0.12, "tune", 0, 0, "A"], z["N_0", 0.12, "tune", 0, 0, "B"]        # [slot 0 ... 16][read end 0 ... 4]
    ZD, ZP = (ZA - ZB)[1:, 1], (ZA + ZB)[1:, 1]                                             # counted slots, read end 42.864

`drive2.py read` reads all of them with the functions of the package's `recount/recount.py`; `read_again.py` is a second read, written from the text of Part VI's Appendix C.
Held states without noise are in `held2_second.json` (raw: `raw/held2.json`), the small clock in `small2_second.json` (raw: `raw/small2.json`).""")
open(os.path.join(HERE, "ROWS.md"), "w", encoding="utf-8").write("\n".join(T) + "\n"); print("ROWS.md written: %d files, %d rows" % (len(D2.files()), sum(len(w) for x in D.values() for w in x.values())))
