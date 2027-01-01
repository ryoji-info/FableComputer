# -*- coding: utf-8 -*-
"""t_unit8.py: tests of unit8.py before any table is made (lane arch).
1. every code with no error gives the integer block sums exactly, on slices of the model's matrix shapes
2. every 8-bit value is met: all 256 values of each form come back from their digits
3. Part III's yardstick: 45.5 dB (Gaussian) and 42.5 dB (Student-t, 4 degrees of freedom), 4,000 dot products of 5,120
4. closed forms of the error power against drawn errors
usage: PY_VENV -B -X utf8 t_unit8.py out.json"""
import os
import sys
import json
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import unit8 as U

t0 = time.time()
rng = np.random.default_rng(20261227_1)
out = {"tests": []}


def note(name, passed, detail):
    out["tests"].append(dict(name=name, passed=bool(passed), detail=detail))
    print(("ok    " if passed else "FAILED"), name, "|", detail, flush=True)


# 2. all values
for code, C in U.CODES.items():
    vals = np.arange(-255, 256, 2) if C["form"] == "odd" else np.arange(-127, 128)
    dg = U.digits(vals.astype(np.int32), code).astype(float)
    back = (dg * np.array(C["place"], float)).sum(-1) + C["offset"]
    note("digits of %s give every value back" % code, np.max(np.abs(back - vals)) < 1e-9, "%d values, largest difference %g" % (len(vals), np.max(np.abs(back - vals))))

# 1. exactness on the model's shapes (rows of the matrix = trials with the same activations)
SHAPES = [("Attention k", 1024, 5120, 1024), ("GDN ssm_out", 5120, 6144, 512), ("FFN down", 5120, 17408, 192), ("LM head", 248320, 5120, 512)]
tot_blocks, tot_reads, all_ok = 0, 0, True
for name, nout, nin, rows in SHAPES:
    x = rng.standard_t(4, nin)
    t = rng.choice(np.array([-1, 0, 1], np.int8), size=(rows, nin))
    for code, C in U.CODES.items():
        q, d = U.quantise(x, C["form"])
        ref = U.reference_block_sums(t, np.broadcast_to(q, t.shape))
        for K in ((1, 16) if name != "Attention k" else (1, 2, 4, 8, 16, 32)):
            got, _ = U.unit_block_sums(t, np.broadcast_to(q, t.shape), code, K)
            if code == "AN8":
                ok = np.max(np.abs(got - ref)) < 1e-8
            else:
                ok = np.array_equal(got, ref.astype(float))
            tot_blocks += ref.size
            tot_reads += rows * nin // K * len(C["place"])
            all_ok = all_ok and bool(ok)
            if not ok:
                note("exact: %s %s K %d" % (name, code, K), False, "largest difference %g" % np.max(np.abs(got - ref)))
note("block sums of all codes equal the integer reference", all_ok, "%d block sums, %d reads, 4 shapes, 6 codes (AN8 to 1e-8 of an integer step)" % (tot_blocks, tot_reads))

# 3. the yardstick
yard = {}
for dist in ("gauss", "t4"):
    for form in ("q80", "odd"):
        s = e = 0.0
        r2 = np.random.default_rng(7)
        for _ in range(8):
            t, x = U.make_data(500, 5120, r2, dist)
            q, d = U.quantise(x, form)
            y = (t * x).sum(1)
            yq = (U.reference_block_sums(t, q) * d).sum(1)
            s += float((y ** 2).sum()); e += float(((yq - y) ** 2).sum())
        yard["%s_%s" % (dist, form)] = U.dB(s, e)
out["yardstick_dB"] = yard
note("Part III's yardstick", abs(yard["gauss_q80"] - 45.5) < 0.4 and abs(yard["t4_q80"] - 42.5) < 0.6,
     "Q8_0 form: Gaussian %.2f dB (Part III 45.5), Student-t %.2f dB (Part III 42.5); odd form: %.2f and %.2f dB" % (yard["gauss_q80"], yard["t4_q80"], yard["gauss_odd"], yard["t4_odd"]))

# 4. closed forms: error power of drawn wrong reads and of the shortcut, in q80 steps squared per dot product
rows4 = []
t, x = U.make_data(1500, 5120, rng, "t4")
for code, K, mode, p in (("OO1", 1, "plain", 1e-4), ("OO1", 16, "plain", 1e-3), ("SG1", 1, "parity", 1e-4), ("SG1", 16, "parity", 1e-3), ("SG1", 16, "plain", 1e-3),
                         ("SG1", 32, "parity", 1e-3), ("SG2", 16, "parity", 1e-3), ("SG2", 4, "parity", 1e-3), ("OO2", 4, "plain", 1e-3)):
    C = U.CODES[code]
    q, d = U.quantise(x, C["form"])
    ref = U.reference_block_sums(t, q)
    f = 0.5 if C["form"] == "odd" else 1.0
    got, wr = U.unit_block_sums(t, q, code, K, mode=mode, p_wrong=p, rng=rng)
    e_draw = float(np.mean(((got - ref) * f) ** 2)) / wr                          # per block and unit of the rate that was drawn
    e_form = (U.BLK / K) * U.place2(code)[mode]
    e_short = float(np.mean(U.inject_block_errors((4000, 160), code, K, p, rng, mode) ** 2)) / p
    rows4.append(dict(code=code, K=K, mode=mode, p=p, drawn=e_draw, closed=e_form, shortcut=e_short, rate_drawn=wr))
out["error_power_per_block_and_rate"] = rows4
worst = max(max(abs(r["drawn"] / r["closed"] - 1), abs(r["shortcut"] / r["closed"] - 1)) for r in rows4)
note("closed form of the error power of wrong reads", worst < 0.08, "largest relative difference %.3f in %d cases" % (worst, len(rows4)))
s = U.allowed_sigma_AN8()
q, d = U.quantise(x, "odd")
ref = U.reference_block_sums(t, q)
got, _ = U.unit_block_sums(t, q, "AN8", 16, sigma_cell=s, rng=rng)
ea = float(np.mean(((got - ref) * 0.5) ** 2)); eq = 32 * (2 / 3) / 12
note("closed form of the unrounded read", abs(ea / eq - 1) < 0.02, "noise %.5f steps per cell: error %.4f, 8-bit blocks %.4f (steps of d squared per block)" % (s, ea, eq))

out["made_by"] = "lane arch, t_unit8.py"; out["python"] = sys.version.split()[0]; out["numpy"] = np.__version__
out["seconds"] = time.time() - t0
json.dump(out, open(sys.argv[1], "w"), indent=1)
print("seconds", round(time.time() - t0, 1))
