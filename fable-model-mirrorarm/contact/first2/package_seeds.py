# -*- coding: utf-8 -*-
"""Collects every noise seed that Part VI's package contains (both codes, all .json files, every key named seed or seeds, at any depth), and this morning's rest rows and stability rows
of the first code, and writes them to package_seeds.json.  rows2_first.py checks every job against this file before it runs.  numpy not needed; reads only."""
import collections, glob, hashlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")
MORN = os.path.join(HERE, "..", "first")
found = collections.defaultdict(set); nfile = 0; bad = []


def walk(o, f):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("seed", "seeds") and v is not None:
                for s in v if isinstance(v, (list, tuple)) else [v]:
                    if isinstance(s, (int, float)) and not isinstance(s, bool):
                        found[f].add(int(s))
            walk(v, f)
    elif isinstance(o, list):
        if o and isinstance(o[0], (int, float)):
            return
        for v in o:
            walk(v, f)


for f in sorted(glob.glob(os.path.join(PACK, "**", "*.json"), recursive=True)):
    nfile += 1
    try:
        walk(json.load(open(f, encoding="utf-8")), os.path.relpath(f, PACK).replace("\\", "/"))
    except Exception as e:
        bad.append((os.path.relpath(f, PACK), repr(e)[:80]))
part = lambda p: set().union(*[s for f, s in found.items() if f.startswith(p)] or [set()]) - {0}
sets = {"first code (gain, control/first, control/source_rows/first*)": part("gain/") | part("control/first/") | part("control/source_rows/first"), "whole package": part("")}
morning = set()
for f in ("rest_first.json", "t6_stability.job.json"):
    morning |= {r["seed"] for r in json.load(open(os.path.join(MORN, f), encoding="utf-8"))["rows"]}
tiny = {r["seed"] for f in ("tune_0", "test_0") for r in json.load(open(os.path.join(MORN, "tiny", f + ".job.json"), encoding="utf-8"))["rows"] if r["noiseA"] > 0}
json.dump(dict(what="noise seeds that must not be used again", time=time.strftime("%Y-%m-%d %H:%M:%S"), json_files_read=nfile, not_read=bad, package=sorted(sets["whole package"]), first_code=sorted(sets["first code (gain, control/first, control/source_rows/first*)"]),
               morning=sorted(morning), tiny_trial=sorted(tiny)), open(os.path.join(HERE, "package_seeds.json"), "w"))
print("json files of the package read: %d, not readable: %d %s" % (nfile, len(bad), bad))
for k, s in sets.items():
    print("%s: %d different seeds, %d ... %d" % (k, len(s), min(s), max(s)))
print("files with seeds: %d" % sum(1 for s in found.values() if s - {0}))
for f, s in sorted(found.items()):
    if s - {0}:
        print("   %-55s %5d seeds, %d ... %d" % (f, len(s - {0}), min(s - {0}), max(s)))
print("this morning's rest rows and stability rows of the first code: %d seeds, %d ... %d; of these in the package: %d" % (len(morning), min(morning), max(morning), len(morning & sets["whole package"])))
print("this morning's trial of the driver (2 pairs, Part VI's noise size), the plan's own seeds: %s" % sorted(tiny))
