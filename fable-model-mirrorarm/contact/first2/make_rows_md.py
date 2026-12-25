# -*- coding: utf-8 -*-
"""Writes ROWS.md: where the rows with noise are, how a row file is laid out, which rows belong to which set.  Reads the row files only (no numpy)."""
import collections, glob, hashlib, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); files = [f for f in sorted(glob.glob(os.path.join(HERE, "rows", "*.json"))) if not f.endswith(".job.json")]; out = []; per = collections.OrderedDict(); tab = []
order = {"tune": 0, "test": 1, "quarter": 2}
for f in sorted(files, key=lambda f: (order[os.path.basename(f).split("_")[0]], f)):
    raw = open(f, "rb").read(); d = json.loads(raw); n = os.path.basename(f); rows = d["job"]["rows"]
    tab.append("| `rows/%s` | %d | %s | %.0f | %d | %s | `%s` |" % (n, len(rows), d["device"], d["seconds"], sum(map(bool, d["dead"])), time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(f))), hashlib.sha256(raw).hexdigest()))
    for i, r in enumerate(rows):
        k = (r["design"], r["R"], r["law"], r["rule"], r["clock"]); q = per.setdefault(k, collections.OrderedDict()); q.setdefault((r["kind"], r["scale"], r["noiseA"]), []).append((n, i, r["arm"], r["pair"], r["seed"], r.get("src")))


def span(v):
    """rows by file: index ranges"""
    by = collections.OrderedDict()
    for n, i, *_ in v:
        by.setdefault(n, []).append(i)
    t = []
    for n, q in by.items():
        q = sorted(q); a = [[q[0], q[0]]]
        for i in q[1:]:
            if i == a[-1][1] + 1:
                a[-1][1] = i
            else:
                a.append([i, i])
        t.append("%s: %s" % (n.replace(".json", ""), ", ".join("%d" % x if x == y else "%d-%d" % (x, y) for x, y in a)))
    return "; ".join(t)


def seeds(v):
    t = []
    for arm in "AB":
        s = sorted(x[4] for x in v if x[2] == arm); a = [[s[0], s[0]]]
        for i in s[1:]:
            if i == a[-1][1] + 1:
                a[-1][1] = i
            else:
                a.append([i, i])
        t.append("%s %s" % (arm, ", ".join("%d" % x if x == y else "%d-%d" % (x, y) for x, y in a)))
    return "; ".join(t)


out.append("""# Where the rows with noise are, and how a row file is laid out

Written by `make_rows_md.py` from the row files. First code of Part VI with a contact at the source end, steps 3, 4 and 4b of the plan. All files are in `rows/`.

- `tune_<i>.json`: tuning rows (step 3). `test_<i>.json`: test rows (step 4). `quarter_<i>.json`: rows with half and a quarter of the noise size (step 4b).
- `<name>.job.json` is the job that made `<name>.json`. The same job is stored again inside the result under `job`.

## One file

A JSON object. With B rows in the file:

| key | shape | what |
|---|---|---|
| `job` | object | the job: `cell` G1, `N` 99 grid cells, `npp` 400, `Tset` 150, `nslots` 17, `feed` top, and `rows`, the list of B rows |
| `Zre`, `Zim` | B x 5 x 17 | real and imaginary part of the drain phasor: `[row][read end][slot]` |
| `tr` | 5 | the read ends, 38.864, 42.864, 46.864, 50.864, 54.864 time units after the slot start; a phasor spans the carrier period (4.0429) that ends there |
| `umax` | B | largest fluid speed of the row, over all grid points and the whole run |
| `slow0`, `slow1` | B | slowest wave against the drift in the bit-0 state and in the bit-1 state (without clock) |
| `dead` | B | true if the row failed (not finite, or a density below 1e-6) |
| `Zfree`, `Zfree20`, `ymean_end`, `ymean_20` | B | drain wave and mean at the end of the settling time and 20 units before |
| `seconds`, `S`, `dt`, `dec`, `device` | | run time, slot length 58.58, time step, stride of the stored series, device |

Slot 0 is the warm-up and is not counted. The counted slots are 1 to 16. The phasor Z is that of y = Im(Z e^(i w0 t)), y = h(L,t) - h_ref(L,t).

## One row (`job.rows[i]`)

| key | what |
|---|---|
| `kind` | tune, test or quarter |
| `design`, `R`, `law`, `rule`, `clock` | the set and the clock: N (no drift) or D (drift); contact in ohm um at the rest density 1; exponent of the contact law (0 = one R for both bits); noise rule; clock |
| `arm` | A or B. `bits` are the 17 bits of this arm. The input pair (a, b) of a slot is the bit of arm A and the bit of arm B |
| `scale` | the noise as a multiple of the set's size A_n; 0 = the noise-free row |
| `pair` | number of the pair. The rows A and B with the same `kind`, set, `clock`, `scale` and `pair` make one pair |
| `noiseA`, `seed` | the noise size that was used, and the seed of its phases. The seed of a noise-free row has no meaning |
| `J`, `A`, `lv0`, `lv1` | drift, clock, levels of the two S gates for bit 0 and bit 1 |
| `src` | only without a contact: the row of Part VI's package that is repeated, with its seed. Without `src` the seed is new |
| `tag` | a name made of all this. Do not take it apart: the letters A and B stand in it for the arm and for the noise rule |

The noise-free pair of a set and clock (`kind` tune, `scale` 0) belongs to the tuning rows and to the test rows alike: axes, thresholds and the read end come from the tuning rows and stay frozen.
The clock of the test rows is the one that rule 9 chose (`choice.json`, `result_first.json`).

## Files
""")
out += ["| file | rows | device | seconds | rows that failed | written | SHA-256 |", "|---|---|---|---|---|---|---|"] + tab
out.append("\n## Which rows belong to which set\n\nRow numbers count from 0 inside a file.\n\n| design | contact | law | rule | clock | kind | noise scale (size) | rows of the two arms | where | seeds |\n|---|---|---|---|---|---|---|---|---|---|")
for (d, R, a, rule, clk), q in per.items():
    for (kind, sc, size), v in q.items():
        out.append("| %s | %g | %g | %s | %.3f | %s | %g (%.6f) | %d | %s | %s |" % (d, R, a, rule, clk, kind, sc, size, len(v), span(v), "none (no noise)" if sc == 0 else seeds(v) + ("; of the package: %d" % sum(x[5] is not None for x in v) if any(x[5] for x in v) else "")))
open(os.path.join(HERE, "ROWS.md"), "w", encoding="utf-8").write("\n".join(out) + "\n"); print("ROWS.md: %d files, %d rows, %d sets with clocks" % (len(files), sum(len(v) for q in per.values() for v in q.values()), len(per)))
