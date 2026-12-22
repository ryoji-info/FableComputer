# -*- coding: utf-8 -*-
"""Runs a stored job of Part V's first code, unchanged, with a chosen source end.
usage: run_first.py <form> <job> [maxwall_s]      form = both | density | pressure | both_end (forms.py); job = a name in ../ha/jobs or ../ha/r11_jobs
       HA_DEVICE = cpu (default) | cuda
The job file, the noise seeds, the driver ha_run.py and the engine are Part V's own. Result: first/<form>/<job>.json (ha_run's format, plus the key
source_end); a checkpoint stands beside it while the job runs, and the same command resumes it.
The results go to the folder named by the environment variable SE_RESULTS; without it to out/ beside this script, where the stored results are, and a job
whose result is there is not run again."""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) < 3:
    sys.exit(__doc__)
form, job = sys.argv[1], sys.argv[2]
maxwall = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
HA = os.path.join(os.path.dirname(HERE), "ha")
OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "first", form)
jobs = [os.path.join(HA, d) for d in ("jobs", "r11_jobs") if os.path.exists(os.path.join(HA, d, job + ".json"))]
if not jobs:
    raise SystemExit("no such job: " + job)
fn = os.path.join(OUT, job + ".json")
if os.path.exists(fn):
    print("skip, done:", fn); sys.exit(0)
os.makedirs(OUT, exist_ok=True)
os.environ["HA_JOBS"] = jobs[0]
os.environ["HA_OUT"] = OUT
sys.path.insert(0, HERE); sys.path.insert(0, HA)
sys.argv = ["ha_run.py", job]
import ha_run
import forms
forms.first(ha_run.E, form)
rc = ha_run.run(job, maxwall)
if rc == 0:
    d = json.load(open(fn)); d["source_end"] = form
    json.dump(d, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn)
sys.exit(rc)
