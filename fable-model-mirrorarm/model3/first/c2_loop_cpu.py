# -*- coding: utf-8 -*-
"""The loop with its real decisions once more on the processor (sim4.py) against the stored rows of the card.  Written 24 December 2026.
usage: c2_loop_cpu.py <set>:<kind>:<noise scale>:<s_stage>:<number> ...      writes c2_loop_cpu.json (one entry per group; an existing file is added to)
The register's levels start at 0.5 and are written slot by slot by the same stage; compared: the levels written, the decisions, v and the outputs y."""
import json
import os
import sys
import time

import numpy as np

import cell4 as M
import sim4
from c2_common import HERE, ROWS, load
from c2_loop import ARMA, ARMS, SETS, Stage, make_group, loop_rows
from loop4 import run_loop

f = os.path.join(HERE, "c2_loop_cpu.json"); out = json.load(open(f, encoding="utf-8"))["groups"] if os.path.exists(f) else []
for a in sys.argv[1:]:
    S, kind, scale, s, no = a.split(":"); scale, s, no = int(scale), int(s), int(no); d = load(ROWS, "c2_loop%s_%s.json" % ("96" if kind == "hold_96" else "", S)); n = len(ARMS[SETS[S][0]]); i = next(k for k, g in enumerate(d["groups"]) if (g["kind"], g["noise_scale"], g["s_stage"], g["number"]) == (kind, scale, s, no)); g0 = d["groups"][i]; ns = d["job"]["slots"]
    G = [make_group(S, kind, scale, s, no, ns, start=g0["start"])]; st = Stage(S, G, ns); rows = loop_rows(S, G); assert [r["seed"] for r in rows] == [r["seed"] for r in d["rows"][n * i:n * i + n]] and G[0]["words"] == g0["words"]; job = M.Job(ARMA.cell(), rows, "G", nslots=ns); r = run_loop(sim4.run, job, st)
    y = np.array(d["y_re"][n * i:n * i + n]) + 1j * np.array(d["y_im"][n * i:n * i + n]); e = dict(set=S, kind=kind, noise_scale=scale, s_stage=s, number=no, levels_as_on_the_card=[x["lam"] for x in job.rows] == [x["levels"] for x in d["rows"][n * i:n * i + n]], decisions_as_on_the_card=[int(x) for x in st.level[0]] == g0["decoded_level"], largest_difference_of_y=float(np.abs(r["Z"][:, :3] - y).max()), largest_difference_of_v=float(np.abs(st.v[0] - np.array(g0["v"])).max()), largest_difference_of_the_stage_number=float(np.abs(st.add[0] - np.array(g0["stage_number"])).max()), seconds=r["seconds"])
    out.append(e); print(json.dumps(e), flush=True); json.dump(dict(groups=out, time=time.strftime("%Y-%m-%d %H:%M:%S")), open(f, "w", encoding="utf-8"), indent=1)
