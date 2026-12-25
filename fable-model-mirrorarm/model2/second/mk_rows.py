# -*- coding: utf-8 -*-
"""Writes ROWS.md: where the rows are, how a row file is laid out, which rows belong to which set, clock, noise scale and seed.   usage: mk_rows.py"""
import glob, json, os, time

HERE = os.path.dirname(os.path.abspath(__file__)); P = []; p = P.append
p("""# Rows of the second code, round 2, stage A

Made by `mk_rows.py` on %s from the row files themselves. All row files are in `model2\\second\\rows`. SHA-256 of every file: `REPORT.md`, section 7.

## How a row file is laid out

A row file is one JSON object: `code`, `module`, `finished` (time), `read_ends` (the five read ends, measured from the start of a slot), `slot` (length of a slot, 58.581193853837874 time units), `slots` (17), `runs` (what ran on the card), `sets` (all numbers of the sets in the file: lengths, contact, levels per bit, electrodes of the clock, law, friction time), and `rows`. A row is

| Key | Meaning |
|---|---|
| `set`, `what`, `clock`, `scale`, `pair`, `arm` | which row it is. `what`: `tune` (tuning rows), `test`, `less` (step 4b), `r1noise` (test with round 1's noise), `kappa1` (kappa = 1), `finetune` / `finetest` (T9, twice the cells), `bridge0` to `bridge3` (one change of the model at a time). `scale`: 0 no noise, 1 thermal noise of a cell 0.686 um wide, 2 of one 0.1715 um wide, 0.5 of one 2.744 um wide. `arm`: "A" or "B" of the half adder |
| `seed`, `W_um` | seed of the row's random numbers and width of the cell (null without noise) |
| `lost`, `lost_at` | the density of a grid cell reached zero, or a number was not finite; time of the loss from the start of slot 0 (null: not lost) |
| `umax`, `density_min` | largest fluid speed and lowest density of any grid cell at any time (up to the loss); `umax_slots`, `density_min_slots`: the same per slot |
| `Z` | **the read that decides** (PLAN2.md, 1.5): `Z[slot][read end] = [re, im]`, the phasor y of the arm's output = [y(right end) - y(left end)]/2, fitted over the carrier period that ends at the read end. Time origin of the phasor: y(t) = Im(Z exp(i w0 t)) with t from the start of slot 0 |
| `Z_plan` | the same rows with round 1's main read |
| `Z_part6` | the same rows with Part VI's y (density of the last grid cell minus h_ref) |
| `Z_ends` | the read of 1.5 at the two ends apart: `right`, `left` |
| `Z2_even` | even part of the two ends at 2 THz, read of 1.5, over the same period |
| `charge_change`, `cells`, `kappa`, `k_edge_nm`, `noise_sigma_nm`, `law`, `friction_ps`, `design` | what they say |

Slot 0 is the warm-up slot and is not counted. Inputs of the slots 0 to 16 (Part VI, Appendix C):

- arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0
- arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0

The bit of a slot sets the levels of the S gates (`sets[...].levels`: {gate: [level at bit 0, level at bit 1]}). Ports: difference Z_A - Z_B (SUM: size against the threshold) and sum Z_A + Z_B (CARRY and OR: projections on their axes). The clock of a set is the amplitude on TR; TL has the opposite sign.

The clock, read end, axes and thresholds of the test rows are frozen in `rows\\choice_<set>.json` before any test row of the set was run (`clocks.own choice` and `clocks.nominal`; `j` = index of the read end; `th_S`, `th_C`, `th_O` in degrees; `c_...` thresholds; `m_...` margins). The axes come from the noise-free pair of the tuning rows of that clock.

A lost row counts up to its loss: a slot of a pair is read if its read end lies before the loss of both arms.

## Seeds

    seed = 5,000,000,000 + 20,000,000 x S + 1,000,000 x kind + 10,000 x (index of the clock in the set's list; 50 for a nominal clock that is not in the list) + 10 x pair + (0 for arm A, 1 for arm B)

S: M220-M-85 0, MC2-M-85 1, M220-G-85 2, MC2-G-85 3, A85-G-85 4, A40-G-40 5, MC2-G-40 6, A85-G-40 7. kind: 0 tuning, 1 test at scale 1, 2 test at scale 2, 3 step 4b, 4 test with round 1's noise, 5 kappa 1, 6 and 7 T9 (tuning, test).

## Which rows are where
""" % time.strftime("%d December %Y, %H:%M"))
p("| file | set | what | noise scale | clocks | pairs | rows | rows lost | seeds from ... to |\n|---|---|---|---|---|---|---|---|---|"); n = 0; seeds = []
for f in sorted(glob.glob(os.path.join(HERE, "rows", "*.json")), key=os.path.getmtime):
    b = os.path.basename(f)
    if b.startswith("choice"):
        continue
    g = {}
    for r in json.load(open(f, encoding="utf-8"))["rows"]:
        g.setdefault((r["set"], r["what"], r["scale"]), []).append(r); n += 1; seeds += [r["seed"]] if r["seed"] is not None else []
    for (s, w, c), x in g.items():
        q = [r["seed"] for r in x if r["seed"] is not None]; p("| `%s` | %s | %s | %g | %s | %d | %d | %d | %s |" % (b, s, w, c, ", ".join("%.3f" % v for v in sorted({r["clock"] for r in x})), len({r["pair"] for r in x}), len(x), sum(r["lost"] for r in x), "%d ... %d" % (min(q), max(q)) if q else "-"))
p("\n%d rows in all; %d seeds, all different: %s." % (n, len(seeds), "yes" if len(seeds) == len(set(seeds)) else "NO"))
p("\nRows of the tests (no half adder; T1 to T5, T7, side runs) are in `raw\\*.npz` as time series, one file per batch: `t` time, `ar`, `br`, `al`, `bl` (means of h - h_ref and of P on the right and on the left wall face), `yr`, `yl` (Part VI's y), `umax`, `low`, `charge`, one column per row. `tests3.py` (functions `held`, `t5a`, `t5b`, `charge`) says which row is which.")
open(os.path.join(HERE, "ROWS.md"), "w", encoding="utf-8", newline="\n").write("\n".join(P) + "\n"); print("ROWS.md: %d rows, %d seeds" % (n, len(seeds)))
