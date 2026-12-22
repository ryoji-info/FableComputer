# -*- coding: utf-8 -*-
"""Runs several stored configurations of Part V's second code in one batch on the GPU, with a chosen source end, and writes one result per stored
configuration, as if each had been run alone.  Saves time only: the rows of a batch do not act on each other (a circuit's links stay inside the circuit),
and every circuit keeps its own pump depth, noise level and noise seed.
usage: run_second_many.py <form> <name> <tag> <tag> ...       tag = ../va/cfg_va_<tag>.json; env SE_DEV as in run_second.py
Result: second/<form>/va_circ_<tag>.json (the format of va_circ.py; cfg gets the keys source_end, device, batch).  A configuration whose result is
already there from a run of its own is not overwritten; the batch's rows are then compared with it and the largest difference is printed.
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are and the rows
of the new batch are only compared with them."""
import json
import os
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 4:
    sys.exit(__doc__)
form, name, tags = sys.argv[1], sys.argv[2], sys.argv[3:]
VA = os.path.join(os.path.dirname(HERE), "va")
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "second", form)
BD = os.path.join(OUT, "batch"); os.makedirs(BD, exist_ok=True)
cfgs = [json.load(open(os.path.join(VA, "cfg_va_%s.json" % t))) for t in tags]
common = {k: v for k, v in cfgs[0].items() if k not in ("circuits", "tag")}
for t, c in zip(tags, cfgs):
    assert c["tag"] == t and {k: v for k, v in c.items() if k not in ("circuits", "tag")} == common, "settings differ: " + t
merged = dict(common, tag=name, circuits=[x for c in cfgs for x in c["circuits"]])
cf = os.path.join(BD, "stored_%s.json" % name)
res = os.path.join(BD, "va_circ_%s.json" % name)
if any(os.path.exists(res + e) for e in ("", ".ckpt")) and (not os.path.exists(cf) or json.load(open(cf)) != json.loads(json.dumps(merged))):
    sys.exit("the batch %s is there already, with other configurations or without its list of them (stored_%s.json): take another name" % (name, name))
json.dump(merged, open(cf, "w"))
if not os.path.exists(res):
    rc = subprocess.call([sys.executable, "-B", os.path.join(HERE, "run_second.py"), form, name], env=dict(os.environ, SE_CFG=cf, SE_OUT=form + "/batch"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), stdout=sys.stdout, stderr=subprocess.STDOUT)
    if rc != 0 or not os.path.exists(res):
        sys.exit("no result (the run failed, or VA_TIME is set): exit %s" % rc)
d = json.load(open(res))
if any(d["cfg"].get(k) != v for k, v in merged.items() if k != "out"):
    sys.exit("the batch %s is there already, with other configurations: take another name" % name)
first = 0
for t, c in zip(tags, cfgs):
    n = len(c["circuits"])
    rows = [dict(r, ci=r["ci"] - first) for r in d["rows"] if first <= r["ci"] < first + n]
    first += n
    assert len(rows) == sum(len(x["cells"]) for x in c["circuits"])
    for r in rows:
        assert r["circ"] == c["circuits"][r["ci"]]["label"]
    fn = os.path.join(OUT, "va_circ_%s.json" % t)
    if os.path.exists(fn):
        b = json.load(open(fn))["rows"]
        dz = max(abs(complex(*p["zh"]) - complex(*q["zh"])) for x, y in zip(rows, b) for p, q in zip(x["slots"], y["slots"]))
        du = max(abs(x["umax_run"] - y["umax_run"]) for x, y in zip(rows, b))
        print("%s %s: %d rows of the batch against the run of its own: largest difference of a wave %.1e, of a speed %.1e" % (form, t, len(rows), dz, du))
        continue
    o = {k: v for k, v in d.items() if k not in ("rows", "cfg")}
    o["cfg"] = dict(c, source_end=form, device=d["cfg"].get("device"), batch=name)
    o["rows"] = rows
    json.dump(o, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
    print("saved", fn, len(rows), "rows")
print("JOB DONE")
