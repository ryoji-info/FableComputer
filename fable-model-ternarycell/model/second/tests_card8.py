# -*- coding: utf-8 -*-
"""Tests of the card's engines (PLAN8.md, amendment A1, item 4): stored rows run again on the card and compared.

    tests_card8.py run f8|f4 [part ...]     on the card (through with_gpu.py): raw\\card_<engine>_<part>.json; parts that are stored are left out
    tests_card8.py read                     tests_card8.json, logs\\tests_card8.md (no card)
Parts:
    hs      24 arm rows of Part VII's sets HS-85 and HS-40 (test (i) of 2.7): 8 without noise, 16 with noise at scale 1 and 2, kind P, g = 1
    sizes   8 rows of T0 (d): 17 slots, clock factors drawn from 0, 0.05 ... 1.00, both kinds, both level sets, both friction times (processor, double precision)
    tune    noise-free tuning groups: R-SG-85 group 1 (processor in double precision), R-SG-40, R-OO-85, R-OO-40 group 1 (processor in single precision)
    noise   R-SG-85 tuning groups 1 and 2 with noise (processor, single precision, the generator with 601 lanes: the same random numbers as on the card)
    t0      the other 352 rows of T0 (4 slots, double precision)
    length  the held rows of set U's table with a length error (raw\\u_table_*.json: 4 slots, processor, double precision), if they are stored
Subagent "second, first sitting, taken over" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import glob
import json
import os
import sys
import time

import numpy as np

import arms8 as A
import tests8 as T8

HERE = A.HERE; RAW = os.path.join(HERE, "raw"); say = A.say; DROP = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by"); STEP = {0.85: 0.57354, 0.40: 0.39800}; PARTS = ("hs", "sizes", "tune", "noise", "t0", "length"); ENG = ("f8", "f4")


def rows_of(files, keep=lambda r: True):
    out = []
    for f in files:
        D = A.load(f)
        for r in D["rows"]:
            if keep(r):
                p = {i["precision"] for i in D["runs"]}; out.append((dict({k: v for k, v in r.items() if k not in DROP}, from_file=os.path.basename(f), from_precision="/".join(sorted(p)), from_noise=D["runs"][0].get("noise", "none")), r))
    return out


def old(part):
    """[(row to run, stored row)]"""
    g = lambda *p: sorted(glob.glob(os.path.join(*((HERE,) + p))))
    if part == "hs":
        out = []
        for path, rows, d, *_ in T8.hs_jobs():
            if d == "f8":
                f = 0.85 if "_85_" in os.path.basename(path) else 0.40; o = T8.hs_old(f); w = [r for s in ((1, 2) if "noise" in path else (0,)) for r in o[s]]
                for r, s in zip(rows, w):
                    assert (r["group"], r["arm"], r["seed"]) == (s["group"], s["arm"], s["seed"]); out.append((dict(r, from_file=("test" if s["kind"] == "random" else "tune") + "_%s_01.json (Part VII, round 3)" % s["set"], from_precision="f8", from_noise="601 lanes" if s["seed"] else "none"), dict(s, y=A.unpack(s["y"]))))
        return out
    if part == "sizes":
        return rows_of(g("raw", "t0_random_*.json"))
    if part == "tune":
        return rows_of([x for n in ("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40") for x in g("rows", n + "_tune0_g01.json")])
    if part == "noise":
        return rows_of(g("rows", "R-SG-85_tune1_g0[12].json"))
    if part == "t0":
        return rows_of([x for x in g("raw", "t0_*.json") if "random" not in x])
    return rows_of(g("raw", "u_table_*.json"), lambda r: r["eps"] != 0)


def run(engine, parts):
    import card8 as K
    if engine == "f8":
        batch, eng = K.run_batch, None
    else:
        import cell8_f4 as F; batch, eng = F.run_batch, F.engine(); F.KAHAN = int(os.environ.get("KAHAN", F.KAHAN))
    for p in parts or PARTS:
        f = os.path.join(RAW, "card_%s_%s.json" % (engine, p))
        if os.path.exists(f):
            say(p, "is stored"); continue
        x = old(p)
        if not x:
            say(p, "has no rows"); continue
        say(p, len(x), "rows"); r, info = K.run_rows([a for a, _ in x], batch=batch); K.store(f, r, info, eng, what="rows run again on the card: " + p)


def compare(engine, part):
    f = os.path.join(RAW, "card_%s_%s.json" % (engine, part))
    if not os.path.exists(f):
        return []
    N = A.load(f)["rows"]; name = lambda r: json.dumps({k: r[k] for k in sorted(r) if k not in DROP}); at = {name(json.loads(json.dumps(a))): (a, b) for a, b in old(part)}; O = [at[name(r)] for r in N]; rec = []; keys = []; assert len({name(r) for r in N}) == len(N)
    for (a, b), r in zip(O, N):
        assert all(r[k] == a[k] for k in ("kind", "states", "g", "friction_ps", "noise_scale", "seed", "eps", "clock")); k = (a["friction_ps"], a["from_precision"], a["noise_scale"], a["from_file"] if part == "tune" else ""); keys.append(k)
    for k in dict.fromkeys(keys):
        i = [j for j, q in enumerate(keys) if q == k]; ya = np.array([O[j][1]["y"] for j in i]); yb = np.array([A.unpack(A.pack(N[j]["y"])) for j in i]); d = np.abs(ya - yb) / STEP[k[0]]; d = d[:, 1:] if ya.shape[1] > 1 else d; x = [N[j] for j in i]; w = [O[j][1] for j in i]
        rec.append(dict(part=part, engine=engine, friction_ps=k[0], stored_precision=k[1], noise_scale=k[2], stored_in=k[3], rows=len(i), kinds="".join(sorted({r["kind"] for r in x})), eps=sorted({r["eps"] for r in x}), factors="%d different, %.2f to %.2f" % (len({g for r in x for g in r["g"]}), min(min(r["g"]) for r in x), max(max(r["g"]) for r in x)), values=int(np.isfinite(d).sum()), missing_the_same=bool(np.array_equal(np.isnan(ya), np.isnan(yb))),
                        largest_difference_steps=float(np.nanmax(d)), rms_difference_steps_main=float(np.sqrt(np.nanmean(d[:, :, 1] ** 2))), mean_difference_steps_main=float(abs(np.nanmean((yb - ya)[:, 1:, 1])) / STEP[k[0]]), largest_difference_speed=float(max(abs(a["umax"] - b["umax"]) for a, b in zip(x, w))), largest_difference_density=float(max(abs(a["density_min"] - b["density_min"]) for a, b in zip(x, w)))))
    return rec


def read():
    rec = [r for e in ENG for p in PARTS for r in compare(e, p)]; P = []; p = P.append
    p("### Rows run again on the graphics card (amendment A1, item 4): differences in steps (step of T0), all counted slots, three read ends\n\n| card's engine | rows | stored by (precision) | friction (ps) | noise scale | arm rows, kinds | clock factors | length errors | largest difference | root mean square; mean (read end 42.864) | largest speed, lowest density |\n|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rec:
        who = "Part VII (double)" if r["part"] == "hs" else "processor (%s)" % {"f8": "double", "f4": "single"}.get(r["stored_precision"], r["stored_precision"]); p("| %s | %s | %s | %.2f | %g | %d, %s | %s | %s | %.1e | %.1e; %.1e | %.1e, %.1e |" % ({"f8": "double", "f4": "single"}[r["engine"]], r["part"] + (" (%s)" % r["stored_in"][:-5] if r["part"] == "tune" else ""), who, r["friction_ps"], r["noise_scale"], r["rows"], r["kinds"], r["factors"], ", ".join("%+.0f %%" % (100 * e) for e in r["eps"]), r["largest_difference_steps"], r["rms_difference_steps_main"], r["mean_difference_steps_main"], r["largest_difference_speed"], r["largest_difference_density"]))
    json.dump(dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), steps=STEP, rows=rec), open(os.path.join(HERE, "tests_card8.json"), "w"), indent=1, allow_nan=False); t = "\n".join(P); open(os.path.join(HERE, "logs", "tests_card8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    run(a[1], a[2:]) if a[0] == "run" else read()
