# lane check: what stands behind the word "exact" and behind dB values from a handful of wrong reads in arch's Tables 9 and 14.
# For every entry: arch's count of wrong reads, the expected share by my own program (sum over the probabilities of all reads), expected wrong reads per token,
# arch's dB from its draw and the expected dB. Cases that c1_errors.py did not have (rows of 8 and 32 in Table 14, and the rest of Table 9) are run here.
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c1_errors as X
HERE = os.path.dirname(os.path.abspath(__file__)); macs = 25598361600
mine = json.load(open(os.path.join(HERE, "out", "c1_errors.json"), encoding="utf-8")); A = X.A
EM = json.load(open(os.path.join(HERE, "..", "arch", "error_model.json"), encoding="utf-8"))["whole_budget"]["rows"]
slots = {"A2": 4, "A2 K4": 4}; K = {v: X.U.VERS[v]["K"] for v in X.U.VERS}
rows = []
def add(table, f, case, ver, share_arch, reads, dB_arch, exp_share, exp_dB):
    n = macs * slots.get(ver, 8) / K[ver]
    rows.append(dict(table=table, friction_ps=f, case=case, version=ver, arch_wrong_reads=round(share_arch * reads), arch_reads=reads, arch_dB=dB_arch, arch_prints="exact" if dB_arch is None else "%.0f dB" % dB_arch,
                     expected_share=exp_share, expected_wrong_reads_per_token=exp_share * n, expected_dB=exp_dB))
seed = 5000
for r in A["unit_arithmetic"]["C_drawn"]:
    f, eps, v = f"{r['friction_ps']:.2f}", r["eps_rms_percent"], r["version"]
    if v not in K: continue
    m = next((x for x in mine["unequal_arms"] if x["friction_ps"] == f and x["eps_rms_percent"] == eps and x["version"] == v), None)
    if m is None:
        seed += 1; m = X.run(v, f, X.HOT[f], lambda t, rng: X.offsets(t, f, eps, rng), seed, R=300)
    add("9", f, f"arms {eps} % unequal", v, r["wrong"], r["reads"], r["error_dB"], m["expected_share"], m["dB_expected"])
for b, e in zip(X.BUD, EM):
    f = f"{b['friction_ps']:.2f}"; rms = b["fixed_part_steps"] / 4
    for v, k in (("D8", "D8"), ("D16", "D16"), ("D16 plain", "D16-SG-plain"), ("D32", "D32"), ("A2", "A2")):
        m = next((x for x in mine["whole_budget"] if x["friction_ps"] == f and x["tolerances"] == b["tolerances"] and x["trim"] == b["trim"] and x["version"] == v), None)
        if m is None:
            seed += 1; m = X.run(v, f, X.HOT[f], lambda t, rng: rng.normal(0, rms, t.shape), seed, R=300)
        add("14", f, f"{b['tolerances']}, {b['trim']}", v, e[k]["wrong_reads"], e[k]["reads"], e[k]["error_dB"], m["expected_share"], m["dB_expected"])
json.dump(dict(made_by="lane check, c7_exact.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (a second program), hot arms of Part VII (F 24 and 16), ideal reader", rows=rows), open(os.path.join(HERE, "out", "c7_exact.json"), "w", encoding="utf-8"), indent=1)
print("printed as exact, but more than one wrong read per token expected:")
for r in sorted([r for r in rows if r["arch_dB"] is None and r["expected_wrong_reads_per_token"] > 1], key=lambda r: -r["expected_wrong_reads_per_token"]):
    print("  table %s, %s ps, %s, %s: 0 of %d counted, expected %.1e per read, %.0f per token" % (r["table"], r["friction_ps"], r["case"], r["version"], r["arch_reads"], r["expected_share"], r["expected_wrong_reads_per_token"]))
print("printed dB more than 1.5 dB away from the expected value:")
for r in rows:
    if r["arch_dB"] is not None and abs(r["arch_dB"] - r["expected_dB"]) > 1.5:
        print("  table %s, %s ps, %s, %s: %s from %d wrong reads, expected %.1f dB" % (r["table"], r["friction_ps"], r["case"], r["version"], r["arch_prints"], r["arch_wrong_reads"], r["expected_dB"]))
print(len(rows), "entries;", sum(r["arch_dB"] is None for r in rows), "printed as exact")
