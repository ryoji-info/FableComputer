# checks of single statements of the report: F at 38.864 against 42.864; slot dependence of the noise-free outputs; lowest densities of C0; times of the batches
import glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
r = json.load(open(os.path.join(ROOT, "result3_second.json"), encoding="utf-8"))
print("F at the other read ends over F at 42.864 (tuning rows):")
for s in r["sets"]:
    for c in (s.get("clocks") or [s]):
        o = c["other_read_ends"]; f = c["F_min"]
        items = o.items() if isinstance(o, dict) else [(x.get("read_end"), x) for x in o]
        print("  ", s["name"], c.get("clock"), round(f, 2), {str(k): (round(v["F_min"], 2), "%+.1f %%" % (100 * (v["F_min"] / f - 1))) for k, v in items if isinstance(v, dict) and v.get("F_min")})
print("lowest density with noise, C0 tests:")
for s in r["sets"][:2]:
    for t in s["tests"]: print("  ", s["name"], "scale", t["noise_scale"], "density", t.get("density_min_with_noise"), "speed", t.get("speed_with_noise"), "slots", t.get("slots_read"))
ref = json.load(open(os.path.join(ROOT, "rows", "ref_01.json"), encoding="utf-8"))
rows = ref["rows"] if isinstance(ref, dict) else ref
print("a reference row has the keys", sorted(rows[0]))
