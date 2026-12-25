# -*- coding: utf-8 -*-
"""Writes ROWS.md: where the rows are and how a row file is laid out, for the recount.  Written 24 December 2026."""
import glob
import os
import time

import numpy as np

import rows3 as R
from cell3 import HERE

KINDS = dict(tune="tuning rows: per clock one noise-free pair and 8 pairs with noise", test="test rows: 64 pairs at noise scale 1 and 64 at scale 2", half="step 4b: 64 pairs at noise scale 0.5", old="variant \"noise of round 1\": 64 pairs at scale 1, noise not smoothed",
             kap1="variant \"kappa 1\": noise-free pair and 64 pairs at scale 1", fine="variant \"twice the cells\" (T9): noise-free pair, 8 tuning pairs, 64 pairs at scale 1")
out = ["# Rows of the first code, round 2, stage A", "", "Written by `make_rows_md.py`, 24 December 2026, %s JST. For the recount: this page and the files in `rows\\` are enough; the driver (`rows3.py`) is not needed." % time.strftime("%H:%M"), "",
       "## Layout of a row file", "",
       "A row file is JSON with a head and lists. Index `k` of every list is the row; the row's description is `job.rows[k]`.", "",
       "- `job`: `set`, `law` (\"M\" or \"G\"), `cells`, `dx`, `lengths_nm` (inner S stretch, gap, outer S stretch per half), `stack_nm`, `k_edge_nm`, `steps_per_half_period`, `dt`, `hold_steps`, `Tset` (150: time before slot 0), `slots` (17), `slot` (58.58, length of a slot), `read_ends` (38.864, 42.864, 46.864, 50.864, 54.864: end of the read period after the start of a slot), `noise_sigma_nm` (15, or 0 for the noise of round 1), `entering_fluid_at_rest` (the rule of the plan's 1.2), `rows`.",
       "- a row: `tag`, `set`, `kind`, `clock`, `arm` (\"A\" or \"B\": the row carries the bits a or the bits b of Appendix C), `pair` (rows A and B with the same `pair`, clock, noise scale and kind belong together), `noise_scale` (0 = no noise), `W_um_equivalent`, `seed`, `bits` (17, slot 0 first; slot 0 is the warm-up), and what is in the cell: `form`, `fast` (clock on each electrode), `lv0`, `lv1` (levels for bit 0 and bit 1), `gc`, `lc` (contact), `kappa`, `tau` (friction time in model units: 3.4359 = 0.85 ps, 1.6169 = 0.40 ps), `W` (0.686).",
       "- phasors, each as two lists `<key>_re` and `<key>_im`, index [row][read end][slot], y = Im(Z exp(i w0 t)) with t from the start of the run:", "",
       "| key | what |", "|---|---|", "| `Z` | **the output of the arm by the read of the plan's 1.5** (odd part of the two ends): the one that counts |", "| `Zright`, `Zleft` | the same read at x = +L and x = -L; Z = (Zright - Zleft)/2 |", "| `Y` | Part VI's y (density at the wall less h_ref), odd part |", "| `Z1` | round 1's read, odd part |", "",
       "- `second_harmonic_even_at_42_864`: [row][slot], size of the even 2-THz part of y at the ends, read period ending 42.864.", "- `umax`, `hmin`: largest fluid speed and lowest density of any node at any time step of the row.",
       "- `lost`, `lost_at`: a node's density reached zero or a number was not finite, and when (time from the start of the run). Phasors whose read period ends after the loss are `null`; slot s (from 0) at read end r ends at 150 + 58.58 s + r.",
       "- Tags: `<set>_c<clock>_<A or B>_<mark>`, mark `nf` = without noise; `t1_k` tuning pair k at scale 1; `n1_k`, `n2_k` test pair at scale 1, 2; `h0.5_k` step 4b; `r1_k` noise of round 1; `k1_k` kappa 1; `ft1_k`, `fn1_k` tuning and test pairs on twice the cells.",
       "- Seeds: 3,000,000,000 + 10,000,000 set + 1,000,000 kind + 10,000 clock + 1,000 scale + 500 arm + pair (`rows3.py`, head).", "",
       "**What is frozen for the test rows of a set at a clock:** axes, thresholds and read end from the tuning rows of the same clock (noise-free pair and 8 pairs in `tune_<set>.json`). Variant \"noise of round 1\": the same frozen values. Variant \"kappa 1\": axes and thresholds from the noise-free pair in its own file, read end of the set's tuning rows at that clock. Variant \"twice the cells\": everything from its own file (tags `nf`, `ft1_k`).", "",
       "**A85-G-40** has the same arm, law, friction time and clocks as **A40-G-40** (lane C: A40 is A85). There is one set of rows, under the name A40-G-40.", "", "## Files", "", "| file | set | what | rows | clocks | noise scales | seeds | rows lost |", "|---|---|---|---|---|---|---|---|"]
for f in sorted(glob.glob(os.path.join(R.ROWS, "*.json"))):
    b = os.path.basename(f)
    if b.startswith("bridge"):
        continue
    d = R.load(f); r = d["job"]["rows"]; s = [x["seed"] for x in r if x["noise_scale"]]
    out.append("| `rows\\%s` | %s | %s | %d | %s | %s | %s | %d |" % (b, d["job"]["set"], KINDS[b.split("_")[0]], len(r), ", ".join("%.3f" % c for c in sorted({x["clock"] for x in r})), ", ".join("%g" % n for n in sorted({x["noise_scale"] for x in r})), "%s to %s" % (format(min(s), ","), format(max(s), ",")) if s else "-", sum(d["lost"])))
out += ["", "`rows\\bridge_<set>.json`: noise-free pairs with one change of the model at a time. Key `variants`: a list; each has `variant`, `law`, `kappa`, `k_edge_nm`, `entering_fluid_at_rest`, `clock`, `rows` (tags of row A and row B) and `Z`, `Z1`, `Y`, each with `re` and `im`, index [row A, row B][read end][slot].", "",
        "`choice_<set>.json`: axes, thresholds, read ends and clock choice of the driver. `result_first.json`: the driver's counts. The recount should open them last."]
open(os.path.join(HERE, "ROWS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("ROWS.md: %d files" % sum(x.startswith("| `rows") for x in out))
