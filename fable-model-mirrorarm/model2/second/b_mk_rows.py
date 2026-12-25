# -*- coding: utf-8 -*-
"""writes ROWS_B.md from the row files of part B1 (folder b_rows)"""
import glob, hashlib, json, os, time

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "b_rows"); sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); T = []; S = {}
for f in sorted(glob.glob(os.path.join(OUT, "*.json")), key=os.path.getmtime):
    b = os.path.basename(f)
    if b.startswith("choice"):
        continue
    d = json.load(open(f, encoding="utf-8")); g = {}; S.update(d["sets"])
    for r in d["rows"]:
        g.setdefault((r["set"], r["what"], r["scale"]), []).append(r)
    for (s, w, c), x in g.items():
        sd = [r["seed"] for r in x if r["seed"] is not None]; T.append("| `%s` | %s | %s | %g | %s | %d | %d | %d | %s | %s |" % (b, s, w, c, ", ".join("%.3f" % k for k in sorted({r["clock"] for r in x})), len({r["pair"] for r in x}), len(x), sum(r["lost"] for r in x), "%d ... %d" % (min(sd), max(sd)) if sd else "-", sha(f)))
C = ["| `%s` | %s | %s |" % (os.path.basename(f), sha(f), json.load(open(f, encoding="utf-8"))["written"]) for f in sorted(glob.glob(os.path.join(OUT, "choice*.json")))]
P = """# Rows of the second code, round 2, stage B, part B1 (Part VI's published quarter cell)

Made by `b_mk_rows.py` on %s from the row files themselves. All row files are in `model2\\second\\b_rows`.

## How a row file is laid out

As stage A's files (`ROWS.md`, first section), with these differences, because the cell is a quarter cell and not a mirrored arm:

- `Z[slot][read end] = [re, im]` is the phasor y at the drain, the closed right end of the cell, by the read of PLAN2.md, 1.5 (**the read that decides**), fitted over the carrier period that ends at the read end. y(t) = Im(Z exp(i w0 t)), t from the start of slot 0. `Z_plan` and `Z_part6` are the same rows with round 1's main read and with Part VI's y (density of the last grid cell minus h_ref).
- `Z_ends.left` is the same formula at the source end. It has no use here. `Z2_even` has none either.
- The bit of a slot sets the level of the S gate at the source, `Ss`: bit 0 -0.20, bit 1 +0.40 (`sets[...].levels`). The clock is the 1-THz voltage on the top gate `T`, in form P (`sets[...].form`), with the amplitude `clock`.
- `sets[...].J` is the drift, `R` the resistance in the path of the wave (0 here), `stack` the three distances (nm).
- `design`: "Part VI, design N" (no drift, clock 0.120) or "Part VI, design D" (drift 0.05975, clock 0.060).

17 slots; slot 0 is the warm-up slot and is not counted. Inputs of the slots 0 to 16 (Part VI, Appendix C):

- arm A: 0 0 0 0 1 0 1 0 0 1 0 1 1 1 1 1 0
- arm B: 0 0 1 0 0 0 1 1 1 0 1 1 0 0 1 1 0

Ports: difference Z_A - Z_B (SUM: size against the threshold) and sum Z_A + Z_B (CARRY and OR: projections on their axes).

Every set has one clock, the published one. Read end, axes and thresholds were frozen from the tuning rows (noise-free pair and 8 pairs) in `b_rows\\choice_<set>.json` before any test row of the set was run.

## Seeds

    seed = 5,000,000,000 + 20,000,000 x S + 1,000,000 x kind + 10 x pair + (0 for arm A, 1 for arm B)

S: P6N-M 8, P6N-G 9, P6D-M 10, P6D-G 11. kind: 0 tuning, 1 test at scale 1. (Stage A used S = 0 to 7.)

## Which rows are where

| file | set | what | noise scale | clocks | pairs | rows | rows lost | seeds from ... to | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|
%s

| frozen choice | SHA-256 | written |
|---|---|---|
%s
""" % (time.strftime("%Y-%m-%d %H:%M"), "\n".join(T), "\n".join(C))
open(os.path.join(HERE, "ROWS_B.md"), "w", encoding="utf-8").write(P); print(P)
