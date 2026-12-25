# -*- coding: utf-8 -*-
"""Stage B: reads only stageB_second.json and b_phasors.json (nothing of the programs that made them) and checks
  1  the keys that result_schema2.md, part 3, asks for, and that no number is NaN;
  2  that every rate of B2 and B3 comes out again from the stored phasors (2 x 2 matrix, least squares, periods 21 to 40);
  3  that the onsets follow from the rows (straight line between the two pumps at which the rate changes its sign).
Writes b_check.json.      usage: b_check.py"""
import hashlib, json, math, os, time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); f1, f2 = os.path.join(HERE, "stageB_second.json"), os.path.join(HERE, "b_phasors.json"); no = lambda x: (_ for _ in ()).throw(ValueError("not a number in the file: " + x)); J = json.load(open(f1), parse_constant=no); P = json.load(open(f2), parse_constant=no)
bad = []
for k in ("code", "B1", "B2", "B3"):
    if k not in J:
        bad.append("key %s missing" % k)
for s in J["B1"]:
    for k in ("drift_J",) + (("held_150_ohm_um",) if s["law"] == "G" else ()):
        if k not in s:
            bad.append("B1 %s: key %s missing" % (s.get("name", s.get("set")), k))
    if s["law"] == "G" and not all(q in s["held_150_ohm_um"].get(d, {}) for d in "ND" for q in ("wave_unequal", "sizes")):
        bad.append("B1: held_150_ohm_um incomplete")
for b in J["B2"]:
    bad += ["B2: key %s missing" % k for k in ("law", "friction_ps", "R_ohm_um", "rows", "onset_p", "umax_at_onset", "note") if k not in b]; bad += ["B2 row: key %s missing" % k for r in b["rows"] for k in ("p", "rate_per_ps", "umax", "lost") if k not in r]
for c in J["B3"]:
    bad += ["B3: key %s missing" % k for k in ("cell", "law", "rates", "one_slot") if k not in c]; bad += ["B3 rate: key %s missing" % k for r in c["rates"] for k in ("scale", "rate_per_ps", "umax") if k not in r]; bad += ["B3 slot: key %s missing" % k for r in c["one_slot"] for k in ("scale", "gain_largest", "gain_smallest", "umax", "response") if k not in r]
want = {(l, 0.85, r) for l in "MG" for r in (0.0, 20.0, 57.2, 150.0)} | {(l, 0.4, 0.0) for l in "MG"}; have = {(b["law"], b["friction_ps"], b["R_ohm_um"]) for b in J["B2"]}
if want - have:
    bad.append("B2: sets missing: %s" % sorted(want - have))
for b in J["B2"]:
    miss = {0.10, 0.13, 0.16, 0.20, 0.24, 0.28, 0.32, 0.36} - {round(r["p"], 4) for r in b["rows"]}
    if miss:
        bad.append("B2 %s %s %s: pumps missing %s" % (b["law"], b["friction_ps"], b["R_ohm_um"], sorted(miss)))


def rate(row):
    """ln|largest eigenvalue| of the matrix A in v[n+1] = A factor_after[n] v[n]"""
    a, b, n0 = [], [], row["first_counted_period"] - 1
    for s in row["starts"]:
        z, f = np.array(s["phasor"]), np.array(s["factor_after"]); a.append((z[n0 - 1:-1] * f[n0 - 1:-1, None]).T); b.append(z[n0:].T)
    a, b = np.concatenate(a, 1) / row["target_size"], np.concatenate(b, 1) / row["target_size"]; return float(np.log(np.abs(np.linalg.eigvals(b @ np.linalg.pinv(a, rcond=1e-3))).max()))


D, n = [], 0
for x in P["rows"]:
    if x["part"] == "B2" and x["used"] and x["starts"]:
        x["_r"] = rate(x)
T = {(x["batch"], x["friction_ps"], x["R_ohm_um"], x["p"], x["target_size"]): x["_r"] for x in P["rows"] if "_r" in x}
for key in ("B2", "B2_change_spread", "B2_480_cells", "B2_control"):
    for b in J[key]:
        for r in b["rows"]:
            if r["rate_per_ps"] is not None:
                q = T.get((r["batch"], b["friction_ps"], b["R_ohm_um"], r["p"], r["wave_size"])); n += 1; D.append((9.0 if q is None else abs(q - r["rate_per_ps"]), key, b["law"], b["friction_ps"], b["R_ohm_um"], r["p"]))
D3 = [(abs(rate(x) - r["rate_per_ps"]), c["cell"], c["law"], r["scale"]) for c in J["B3"] for r in c["rates"] for x in P["rows"] if x["part"] == "B3" and {"law_G_closed": "law_G_cell"}.get(x["cell"], x["cell"]) == c["cell"] and x["law"] == c["law"] and x["cells"] == c["cells"] and x["scale"] == r["scale"]]
O = []
for b in J["B2"]:
    ok = [r for r in b["rows"] if r["rate_per_ps"] is not None and not r["lost"]]; z = next((a["p"] - a["rate_per_ps"] * (c["p"] - a["p"]) / (c["rate_per_ps"] - a["rate_per_ps"]) for a, c in zip(ok, ok[1:]) if a["rate_per_ps"] < 0 <= c["rate_per_ps"]), None); O.append((b["law"], b["friction_ps"], b["R_ohm_um"], z, b["onset_p"], (z is None) == (b["onset_p"] is None) and (z is None or abs(z - b["onset_p"]) < 1e-9)))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); res = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), keys_missing=bad, rates_recomputed_B2=n, largest_difference_B2=max(D)[0], where=max(D)[1:], rates_recomputed_B3=len(D3), largest_difference_B3=max(D3)[0], onsets=O, stageB_second=sha(f1), b_phasors=sha(f2))
res["passed"] = not bad and max(D)[0] < 1e-4 and max(D3)[0] < 1e-4 and len(D3) == sum(len(c["rates"]) for c in J["B3"]) and all(o[-1] for o in O); json.dump(res, open(os.path.join(HERE, "b_check.json"), "w"), indent=1); print(json.dumps(res, indent=1))
