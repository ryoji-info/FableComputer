# -*- coding: utf-8 -*-
"""Is my copy of third_fast.py, after the option 'common' was added, still the program of this morning?  (reference subagent, second part, 23 December 2026)
Short runs on 40 grid cells, one slot: held states with random forces and with the source noise, the program of ref/ against the copy, same seeds; and with 'common' two states with the same settings must be equal."""
import importlib.util
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ref")
sys.path.insert(0, HERE)
import third_fast as mine

spec = importlib.util.spec_from_file_location("third_fast_ref", os.path.join(REF, "third_fast.py"))
ref = importlib.util.module_from_spec(spec)
path = sys.path[:]
try:
    spec.loader.exec_module(ref)
finally:
    sys.path[:] = path
THETA = json.load(open(os.path.join(REF, "noise_ref.json")))["theta_1um"] / 25
kw = dict(nslot=1, slots_read=(0,), dt_factor=0.75, t_start=110.0, every=20)
rows = [dict(J=J, A=0.2, R=R, sig=s, form=f) for J, R, f in ((0.0, 57.2, "pressure"), (0.05975, 150.0, "pressure"), (0.0, 100.0, "density")) for s in (-0.2, 0.4)]
lang = dict(theta=THETA, seed=5, terminal=True, contact_as_force=True)
a, b = ref.run(rows, 40, langevin=lang, **kw)["Z"], mine.run(rows, 40, langevin=lang, **kw)["Z"]
print("random forces: ref/third_fast.py against the copy: largest distance %.1e" % np.abs(a - b).max())
n = [dict(r, noise=0.00384, seed=7 + i) for i, r in enumerate(rows)]
c, d = ref.run(n, 40, **kw)["Z"], mine.run(n, 40, **kw)["Z"]
print("source noise: largest distance %.1e; the noise changes the phasors by up to %.4f" % (np.abs(c - d).max(), np.abs(c - ref.run(rows, 40, **kw)["Z"]).max()))
two = [rows[0], rows[1], rows[0], rows[1]]
e = mine.run(two, 40, langevin=dict(lang, common=2), **kw)["Z"]
f = mine.run(two, 40, langevin=lang, **kw)["Z"]
print("option common: the same state in two blocks, distance %.1e (without the option %.4f)" % (np.abs(e[:2] - e[2:]).max(), np.abs(f[:2] - f[2:]).max()))
json.dump(dict(random_forces=float(np.abs(a - b).max()), source_noise=float(np.abs(c - d).max()), common_same=float(np.abs(e[:2] - e[2:]).max())), open(os.path.join(HERE, "copies_check_noise.json"), "w"))
