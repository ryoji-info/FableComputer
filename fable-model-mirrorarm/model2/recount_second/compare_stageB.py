# -*- coding: utf-8 -*-
"""Step 6, comparison: recount_stageB.json (mine, from the raw files) against the parts B2 and B3 of second\\stageB_second.json and against second\\b_phasors.json.
    compare_stageB.py  -> compare_stageB.json, printed log"""
import collections, hashlib, json, math, os, time
import numpy as np

SEC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second"); HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8")); M, S = J(HERE, "recount_stageB.json"), J(SEC, "stageB_second.json"); sha = lambda *p: hashlib.sha256(open(os.path.join(*p), "rb").read()).hexdigest()
print("mine %s\nstageB_second.json %s, written %s\nb_phasors.json %s" % (sha(HERE, "recount_stageB.json"), sha(SEC, "stageB_second.json"), S["written"], sha(SEC, "b_phasors.json"))); print("keys:", list(S))
D = collections.defaultdict(list); odd = []; TAU = {0.85: "85", 0.4: "40"}; EM = 2e-9


def cmp(part, where, a, b, tol=EM):
    """a mine, b the driver's"""
    if a is None or b is None or isinstance(a, (bool, str)) or isinstance(b, (bool, str)):
        same = a == b; D[part].append(0.0 if same else math.inf)
    else:
        d = abs(a - b); D[part].append(d); same = d <= tol
    if not same: odd.append((part, where, a, b))


# ------------------------------------------------------------------------------------------------ B2: rows and onsets, every group of the driver's file
G = {}
for b in M["B2"]: G[b["law"], b["tau"], b["R"], b["end"], b["width"], b["k_edge"], b["cells"], b["a0"]] = b
A = {(r["batch"], r["law"], r["tau"], r["R"], r["p"], r["a0"]): r for r in M["B2_all_rows"]}; END = {"ideal": ("density", 0.0), "ideal, change spread over 0.01": ("density", 0.01), "control": ("control", 0.0)}; used = collections.Counter(); other = []


def group(part, b):
    k = (b["law"], TAU[b["friction_ps"]], b["R_ohm_um"]) + END[b["source_end"]] + (b["k_edge_nm"], b["cells"], b["wave_size"]); m = G.get(k); w = "%s 0.%s ps %g ohm um, %s, edge %g, %d cells, wave %g" % (k[0], k[1], k[2], b["source_end"], *k[5:])
    if m is None: odd.append((part, w, "no such group in my list", b["onset_p"])); return
    used[k] += 1; mine = {r["p"]: r for r in m["rows"]}; cmp(part + ": pumps", w, sorted(mine), sorted(r["p"] for r in b["rows"])) if False else D[part + ": pumps"].append(0.0 if sorted(mine) == sorted(r["p"] for r in b["rows"]) else math.inf)
    for r in b["rows"]:
        x = A[r["batch"], b["law"], TAU[b["friction_ps"]], b["R_ohm_um"], r["p"], r["wave_size"]]; q = "%s, p %g (%s)" % (w, r["p"], r["batch"])   # the same batch as the driver took
        cmp(part + ": rate", q, x["rate_with_cut"], r["rate_per_ps"], 1e-7); cmp(part + ": turn", q, x.get("turn_deg"), abs(r["turn_per_period_deg"]) if r["turn_per_period_deg"] is not None else None, 1e-3)
        cmp(part + ": slopes", q, x.get("slope1"), r["slope_first_start"], 1e-7); cmp(part + ": slopes", q, x.get("slope2"), r["slope_second_start"], 1e-7); cmp(part + ": lost", q, x["lost"], r["lost"])
        cmp(part + ": speed", q, x["umax"], r["umax"]); cmp(part + ": lowest density", q, x["density_min"], r["density_min"]); cmp(part + ": rest of the pumped state", q, x["rest"], r["rest_of_the_pumped_state"])
        y = mine[r["p"]]
        if y["batch"] != r["batch"]: other.append((w, r["p"], y["batch"], y["rate_with_cut"], r["batch"], r["rate_per_ps"]))
    o = m["onset"]; O[part].append((w, o and o["p"], b["onset_p"], o and o["umax"], b["umax_at_onset"], o and o["between"]))
    # onset from the driver's own rows, by my rule of the straight line
    rows = [dict(p=r["p"], lost=r["lost"], umax=r["umax"], density_min=r["density_min"], rate_with_cut=A[r["batch"], b["law"], TAU[b["friction_ps"]], b["R_ohm_um"], r["p"], r["wave_size"]]["rate_with_cut"]) for r in sorted(b["rows"], key=lambda r: r["p"])]; z = zero(rows)
    cmp(part + ": onset from the same rows", w, z and z["p"], b["onset_p"], 1e-7); cmp(part + ": speed at the onset", w, z and z["umax"], b["umax_at_onset"], 1e-6); cmp(part + ": density at the onset", w, z and z["density_min"], b["density_min_at_onset"], 1e-6)


from stageB_recount import zero
O = collections.defaultdict(list)
for part in ("B2", "B2_change_spread", "B2_480_cells", "B2_control"):
    for b in S[part]: group(part, b)
for part in ("B2_known_case", "B2_wave_size"):
    for name, v in S[part].items():
        for b in v: group(part, b)
print("\ngroups (end, law, friction, resistance, cells, wave): mine %d, in the driver's file %d; mine that the driver's file does not hold: %s" % (len(G), len(used), [k for k in G if k not in used]))
print("\nonsets, mine (row with the steadiest pumped state for each pump) against the driver's:")
for part, v in O.items():
    for w, a, b, u, v2, q in v:
        d = None if a is None or b is None else a - b; print("   %-18s %-74s %s   %s   %s%s" % (part, w, "none   " if a is None else "%.5f" % a, "none   " if b is None else "%.5f" % b, "" if d is None else "difference %+.1e" % d, "" if a is None else "; speed %.4f, %.4f; between %s" % (u, v2, q)) + ("   <-- one has an onset, the other not" if (a is None) != (b is None) else ""))
print("\nwhere I would take another batch for the same pump (steadier pumped state): %d" % len(other)); [print("   ", *x) for x in other]

# ------------------------------------------------------------------------------------------------ direct runs and the second program
m = {(r["batch"], r["R"], r["tau"], r["p"]): r for r in M["direct"]}; D["direct runs: number"].append(abs(len(m) - len(S["B2_direct_runs"])))
for r in S["B2_direct_runs"]:
    x = m[r["batch"], r["R_ohm_um"], TAU[r["friction_ps"]], r["p"]]; w = "%s R %g p %g" % (r["batch"], r["R_ohm_um"], r["p"])
    for a, b in (("slope_11_20", "slope_periods_11_to_20"), ("slope_21_60", "slope_periods_21_to_60"), ("slope_61_150", "slope_periods_61_to_150")): cmp("direct runs: slopes", w, x[a], r[b], 1e-8)
    for n, v in r["size_after_periods"].items(): cmp("direct runs: sizes", w, x["size"][n], v)
    cmp("direct runs: speed", w, x["umax_last_ten"], r["umax_last_ten"]); cmp("direct runs: density", w, x["density_min_last_ten"], r["density_min_last_ten"]); cmp("direct runs: lost at", w, x["lost_at"], r["lost_at"])
m = {r["run"]: r for r in M["independent"]}; print("\nsecond program (b_indep2.py), runs: mine %d, the driver's %d; not in the driver's file: %s" % (len(m), len(S["B2_independent_program"]), sorted(set(m) - {r["run"] for r in S["B2_independent_program"]})))
for r in S["B2_independent_program"]:
    x = m[r["run"]]; cmp("second program: onset", r["run"], x["onset"], r["onset_p"], 1e-8); print("   %-12s law %s %5.1f ohm um 0.%02d ps %d cells: onset %s (driver %s)" % (r["run"], r["law"], r["R_ohm_um"], 100 * r["friction_ps"], r["cells"], x["onset"], r["onset_p"]))
    for a, b in zip(x["rows"], r["rows"]):
        for k in ("p", "slope_second_half", "slope_second_quarter", "umax_last_ten", "density_min_last_ten"): cmp("second program: rows", (r["run"], a["p"], k), a[k], b[k], 1e-7)
        cmp("second program: rows", (r["run"], a["p"], "size"), a["size_last"], b["size_last_period"])

# ------------------------------------------------------------------------------------------------ B3
m = {({"law_G_closed": "law_G_cell"}.get(c["cell"], c["cell"]), c["law"], c["cells"]): c for c in M["B3"]}; print("\nB3: cells of mine %d, of the driver's file %d" % (len(m), len(S["B3"])))
for c in S["B3"]:
    x = m[c["cell"], c["law"], c["cells"]]; assert len(x["rates"]) == len(c["rates"])
    for a, b in zip(x["rates"], c["rates"]):
        w = "%s law %s %d cells scale %g" % (c["cell"], c["law"], c["cells"], b["scale"]); assert a["scale"] == b["scale"]; cmp("B3: rate", w, a["rate_with_cut"], b["rate_per_ps"], 1e-7); cmp("B3: slopes", w, a["slope1"], b["slope_first_start"], 1e-7); cmp("B3: slopes", w, a["slope2"], b["slope_second_start"], 1e-7); cmp("B3: speed", w, a["umax"], b["umax"]); cmp("B3: density", w, a["density_min"], b["density_min"])
    for inp, key in ((0.01, "one_slot"), (0.002, "one_slot_input_0002")):
        s = {r["scale"]: r for r in x["one_slot"] if r["input"] == inp}; assert len(s) == len(c[key])
        for b in c[key]:
            a = s[b["scale"]]; w = "%s law %s %d cells scale %g input %g" % (c["cell"], c["law"], c["cells"], b["scale"], inp); cmp("B3: largest gain", w, a["largest"], b["gain_largest"], 1e-9); cmp("B3: smallest gain", w, a["smallest"], b["gain_smallest"], 1e-9); cmp("B3: speed in the slot", w, a["umax"], b["umax"])
            z0, z1 = (complex(*v) for v in b["response"]); al, be = (z0 - 1j * z1) / 2, (z0 + 1j * z1) / 2; cmp("B3: gains out of the response matrix in the driver's file", w, abs(al) + abs(be), b["gain_largest"], 1e-9); cmp("B3: gains out of the response matrix in the driver's file", w, abs(abs(al) - abs(be)), b["gain_smallest"], 1e-9)
m = {(r["cells"], r["scale"], r["input"]): r for r in M["loaded"]}
for r in S["B3_law_G_loaded"]:
    x = m[r["cells"], r["scale"], r["input"]]; [cmp("B3, loaded cell: gains", (r["cells"], r["scale"], r["input"], k), x[k], r[k], 1e-9) for k in ("largest", "smallest", "density_largest", "density_smallest", "umax", "density_min")]

# ------------------------------------------------------------------------------------------------ the phasors in b_phasors.json against the raw files
P = J(SEC, "b_phasors.json")["rows"]; RAW = os.path.join(SEC, "b_raw"); cache = {}; n = 0; w = 0.0
for r in P:
    if r["part"] == "B2": f, i_of = "b2_%s.npz" % r["batch"], lambda d: [i for i in range(len(d["p"])) if d["p"][i] == r["p"] and d["R"][i] == r["R_ohm_um"] and str(d["tau"][i]) == TAU[r["friction_ps"]] and d["a0"][i] == r["target_size"]]
    elif r["part"].startswith("B2, direct"): f, i_of = "b2_%s.npz" % r["batch"], lambda d: [i for i in range(len(d["p"])) if d["p"][i] == r["p"] and d["R"][i] == r["R_ohm_um"] and str(d["tau"][i]) == TAU[r["friction_ps"]]]
    elif r["part"].startswith("B2, independent"): f, i_of = "b2indep_%s.npz" % r["run"], lambda d: [i for i in range(len(d["p"])) if d["p"][i] == r["p"]]
    else: f, i_of = next(g for g in ("b3_%s_%s.npz" % (r["cell"], r["law"]), "b3_%s_%s_x2.npz" % (r["cell"], r["law"])) if int(np.load(os.path.join(RAW, g))["cells"]) == r["cells"]), lambda d: [i for i in range(len(d["rate_scales"])) if d["rate_scales"][i] == r["scale"]]
    d = cache.setdefault(f, dict(np.load(os.path.join(RAW, f)))); i = i_of(d); assert len(i) == 1, (f, r["p"] if "p" in r else r["scale"], i); i = i[0]; Z = d["Z1"] if "Z1" in d else d["Z"]
    for j, s in enumerate(r["starts"]):
        z = Z[:, i, j] if Z.ndim == 3 else Z[:, i]; q = np.array([[np.nan if v is None else v for v in p] for p in s["phasor"]], float) @ np.array([1, 1j]); k = np.isfinite(q); n += len(q); w = max(w, float((np.abs(q - z)[k] / np.abs(z)[k]).max()) if k.any() else 0); D["b_phasors.json: empty where the raw file has no number"].append(float((k != np.isfinite(z)).sum()))
        if "factor_after" in s: w = max(w, float(np.abs(np.array(s["factor_after"]) / d["F"][:, i, j] - 1)[np.isfinite(d["F"][:, i, j])].max()))
print("\nb_phasors.json: %d entries, %d phasors; largest relative difference from the raw files %.1e (8 digits are written)" % (len(P), n, w))
print("\n%-66s %8s  %s" % ("what", "numbers", "largest difference"))
for k, v in D.items(): print("%-66s %8d  %s" % (k, len(v), "%.1e" % max(v)))
print("\ndifferences larger than rounding: %d" % len(odd)); [print("   ", *x) for x in odd[:60]]
json.dump(dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), numbers={k: [len(v), max(v) if math.isfinite(max(v)) else "differs"] for k, v in D.items()}, differences=[[str(q) for q in x] for x in odd], other_batch=[[str(q) for q in x] for x in other], onsets={k: [list(map(str, x)) for x in v] for k, v in O.items()}), open(os.path.join(HERE, "compare_stageB.json"), "w", encoding="utf-8"), indent=1); print(time.strftime("%Y-%m-%d %H:%M:%S"))
