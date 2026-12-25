# -*- coding: utf-8 -*-
"""recount_second.json against the driver's result_second.json: every number of every set, clock and batch.
Whole numbers and truth values must be equal; other numbers count as equal if they differ by at most 1e-9 (relative to the larger, or absolute below 1).  Every difference is listed."""
import hashlib, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second", "result_second.json"); FM = os.path.join(HERE, "recount_second.json")
D, M = json.load(open(FD, encoding="utf-8")), json.load(open(FM, encoding="utf-8")); MD = json.load(open(os.path.join(HERE, "recount_second_details.json"), encoding="utf-8"))
sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
print("driver  %s  %s\nrecount %s  %s" % (sha(FD), D["written"], sha(FM), M["written"]))
ds = {s["name"]: s for s in D["sets"] + D["sets_with_the_pressure_kept_at_the_source_end"]}; ms = {s["name"]: s for s in M["sets"]}; md = {s["name"]: s for s in MD["sets"]}
OUT = ("SUM", "CARRY", "OR"); N = dict(whole=0, truth=0, real=0, text=0); diffs = []; worst = {}


def cmp(path, a, b):
    """a: recount, b: driver"""
    if isinstance(b, dict):
        for k in b:
            cmp(path + (k,), a[k], b[k])
        return
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        N["truth"] += 1; same = a is b
    elif isinstance(a, str) or isinstance(b, str):
        N["text"] += 1; same = a == b
    elif isinstance(a, int) and isinstance(b, int):
        N["whole"] += 1; same = a == b
    else:
        N["real"] += 1; e = abs(a - b); same = e <= 1e-9 * max(1.0, abs(a), abs(b))
        if same:
            k = path[-1] if path[-1] not in OUT else path[-2]; worst[k] = max(worst.get(k, 0.0), e)
    if not same:
        diffs.append(dict(where=" ".join(str(p) for p in path), recount=a, driver=b))


print("sets of the driver:", list(ds)); print("sets of the recount:", list(ms)); assert set(ds) == set(ms)
for n, d in ds.items():
    m = ms[n]
    for k in ("geometry", "design", "contact", "form", "noise", "W_um", "chosen_clock", "chosen_note", "works"):
        cmp((n, k), m[k], d[k])
    cmp((n, "R_ohm_um"), None if m["R_ohm_um"] is None else float(m["R_ohm_um"]), None if d["R_ohm_um"] is None else float(d["R_ohm_um"]))
    for k, w in (("chosen_clock_first_rule", "clock_chosen_with_largest_speed_at_most_0386"), ("chosen_clock_40fs", "clock_chosen_with_40fs_speed_at_most_0386")):
        cmp((n, w), m[k], None if d[w]["note"].startswith("none") else d[w]["clock"])
    assert [c["clock"] for c in d["clocks"]] == [c["clock"] for c in m["clocks"]], n
    for i, (a, b) in enumerate(zip(m["clocks"], d["clocks"])):
        p = (n, "clock %.3f" % b["clock"])
        for k in ("read_end", "size0", "size1", "angle_deg", "wave_unequal", "margin", "F", "wrong_tuning", "slots_tuning", "wrong_noise_free", "speed_thermal", "speed_noise_free", "rows_failed", "admissible", "speed_thermal_40fs", "speed_noise_free_40fs", "spread", "density_min_noise_free"):
            cmp(p + (k,), a[k], b[k])
        cmp(p + ("lowest_right",), a["lowest_right_tuning"], b["lowest_right"])
        for o, q in zip(OUT, "SCO"):
            cmp(p + ("axis", o), a["axis_deg"][o], b["axes"]["th_" + q]); cmp(p + ("threshold", o), a["threshold"][o], b["axes"]["c_" + q]); cmp(p + ("margin in axes", o), a["margin"][o], b["axes"]["m_" + q])
        for e, g in zip(md[n]["clocks"][i]["ends"], b["every_read_end"]):
            cmp(p + ("every read end", "%.3f" % g["read_end"], "min_F"), e["minF"], g["min_F"])
        if a["why_not"] != b["why_not"]:
            N["text"] += 1; diffs.append(dict(where=" ".join(p) + " why_not (wording)", recount=a["why_not"], driver=b["why_not"]))
    assert [t["noise_scale"] for t in d["test"]] == [t["noise_scale"] for t in m["test"]], (n, [t["noise_scale"] for t in d["test"]], [t["noise_scale"] for t in m["test"]])
    for a, b in zip(m["test"], d["test"]):
        p = (n, "noise x %g" % b["noise_scale"])
        for k in ("W_um", "pairs", "slots", "wrong", "lowest_right", "F", "speed", "rows_failed", "speed_40fs", "spread"):
            cmp(p + (k,), a[k], b[k])
print("compared: %(whole)d whole numbers, %(truth)d truth values or null, %(real)d other numbers, %(text)d texts" % N)
print("largest difference of the numbers taken as equal:", {k: "%.1e" % v for k, v in sorted(worst.items())})
print("differences: %d" % len(diffs))
for x in diffs:
    print("  %-70s recount %r   driver %r" % (x["where"], x["recount"], x["driver"]))
json.dump(dict(driver_sha256=sha(FD), recount_sha256=sha(FM), time=time.strftime("%Y-%m-%d %H:%M:%S"), compared=N, worst_equal=worst, differences=diffs), open(os.path.join(HERE, "compare.json"), "w"), indent=1)
