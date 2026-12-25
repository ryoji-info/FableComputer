# -*- coding: utf-8 -*-
"""Step 4, more: (1) does every single row carry the noise of its label?  Noise of a row = rms over its slots 0 to 16 and the read ends 38.864, 46.864, 54.864 of (row - noise-free row), over the value that
the batches at the thermal noise give per unit scale.  (2) Did the rows of the mirrored arms with noise run form V, not form P?  Arm A, slots 1 to 3 (bits 0, 0, 0 before and in them) against the held states
of both forms: projection t of the batch mean on the way from form V (0) to form P (1), and to the arm without a contact and with the other contact.  Writes check_scale.json."""
import collections, json, math, os
import numpy as np
import rowsio as IO
H = os.path.dirname(os.path.abspath(__file__)); ROWS = IO.load_all(); FREE = {(r["set"], r["clock"], r["arm"]): IO.arm_output(r) for r in ROWS if r["scale"] == 0}; T, OUT = [], {}
ends = np.arange(17)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]


def test(name, ok, detail):
    T.append(dict(name=name, passed=bool(ok), detail=detail)); print(("ok      " if ok else "FAILED  ") + name + ": " + detail)


val = collections.defaultdict(list); lab = collections.defaultdict(list)
for r in ROWS:
    if r["scale"] == 0:
        continue
    z = IO.arm_output(r) - FREE[(r["set"], r["clock"], r["arm"])]; ok = np.isfinite(z) & (ends <= (r["failed_at"] if r["failed"] else 1e9)); ok[:, [1, 3]] = False
    if ok.sum() >= 6:
        k = (r["set"], r["scale"]); val[k].append(math.sqrt(np.mean(np.abs(z[ok]) ** 2) / 2) / r["scale"]); lab[k].append((r["what"], r["clock"], r["pair"], r["arm"], int(ok.sum())))
unit = {s: float(np.median(val[(s, 1)])) for s, _ in val}; worst = []
for k in sorted(val, key=str):
    v = np.array(val[k]) / unit[k[0]]; n = np.array([x[4] for x in lab[k]]); full = v[n == 51]
    print("   %-7s x %-3g: %4d rows, noise of a complete row over scale: %.3f +- %.3f, smallest %.2f, largest %.2f%s" % (k[0], k[1], len(v), full.mean() if len(full) else float("nan"), full.std() if len(full) else float("nan"), full.min() if len(full) else float("nan"), full.max() if len(full) else float("nan"),
          "" if (n < 51).sum() == 0 else "; %d rows that failed: %.2f to %.2f" % ((n < 51).sum(), v[n < 51].min(), v[n < 51].max())))
    worst.append((k, float(full.min()) if len(full) else None, float(full.max()) if len(full) else None, float(v.min()), float(v.max())))
OUT["row_noise"] = worst
test("every complete row has the noise of its label", all(a is None or (a > 1 / math.sqrt(2) and b < math.sqrt(2)) for _, a, b, _, _ in worst), "noise of a row over that of its label: %.2f to %.2f; a row with half or twice the noise would show 0.5 or 2" % (min(x[1] for x in worst if x[1]), max(x[2] for x in worst if x[2])))

print("form, contact and electrodes in the rows with noise (batch means, arm A, slots 1 to 3)")
HELD = {(r["set"], r["clock"], r["bit"]): np.array([complex(*e) for e in r["Z"]]) for r in json.load(open(os.path.join(IO.ROWS, "held_01.json"), encoding="utf-8"))["rows"]}; res = []
OWN = dict(M50="M0 c50 V", M220="M0 c220 V", QB0="quarter 0 P density", QB0p="quarter 0 P pressure", QB150="quarter 150 P density", QB150p="quarter 150 P pressure", QV150="quarter 150 V density", QV150p="quarter 150 V pressure")
for s, own in OWN.items():
    c = {"M50": 0.10, "M220": 0.14}.get(s, 0.12 if s.startswith("QB0") else 0.40)
    for what, sc in (("test", 1), ("less", 0.5)):
        rr = [IO.arm_output(r) for r in ROWS if (r["set"], r["what"], r["scale"], r["arm"]) == (s, what, sc, "A")]
        if not rr:
            continue
        x = np.array(rr)[:, 1:4, :2]; f = FREE[(s, c, "A")][1:4, :2]
        for o in sorted({k[0] for k in HELD if k[1] == c and k[0].split()[0] == own.split()[0] and k[0] != own}):
            if o.split()[:3] == own.split()[:3] and own.startswith("quarter"):
                continue                                                    # only the other source end: see check_physics.py, part D
            e = np.tile(HELD[(o, c, 0)][:2] - HELD[(own, c, 0)][:2], (3, 1)); d = ((x - f) * e.conj()).real.sum((1, 2)) / (np.abs(e) ** 2).sum(); res.append((s, sc, o, float(d.mean()), float(d.std(ddof=1) / math.sqrt(len(d)))))
for s, sc, o, t, e in res:
    print("   %-7s x %-3g on the way to '%s': t = %+.3f +- %.3f" % (s, sc, o, t, e))
OUT["form"] = res; print("   In M50 and M220 this cannot decide: the noise itself moves the mean wave by 0.002 to 0.003 (noise.log, part 1), forms P and V differ there by 0.005 only.  First run: check_scale_v1.log, failed.  Proof there: rerun.py.")
res = [x for x in res if x[0][0] == "Q"]; bad = [x for x in res if not (abs(x[3]) < 0.5 and (1 - x[3]) / x[4] > 4)]
test("rows with noise of the quarter-cell sets at 150 ohm um ran the form of their label", not bad, "%d comparisons of batch means with the held states of other forms and contacts: t between %.2f and %.2f (0 = own, 1 = the other); t = 1 is at least %.1f standard deviations away" % (len(res), min(x[3] for x in res), max(x[3] for x in res), min((1 - x[3]) / x[4] for x in res)))
json.dump(dict(tests=T, **OUT), open(os.path.join(H, "check_scale.json"), "w"), indent=1); print("%d tests, %d failed" % (len(T), sum(not t["passed"] for t in T)))
