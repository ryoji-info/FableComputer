# -*- coding: utf-8 -*-
"""Check: the third program with a small continuous clock (0.002 through the top gate) against the linear solution of lin_cell.py: all nine contacts, three levels, drifts 0, 0.5 and
0.7 of 0.1195.  usage: third_small.py <cells> ... [drift=0.5 ...]      Without drift the density form is set against 'half' (its reading for a small wave) and the pressure form against 'pres'."""
import json
import os
import sys

import numpy as np
import torch

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import third as T3
import lin_cell as LC

A, LEVELS = 0.002, (0.0, -0.20, 0.40)
fn = os.path.join(HERE, "third_small.json")
out = json.load(open(fn)) if os.path.exists(fn) else dict(clock=A, rows=[])
lin = {}
for f in (0.0, 0.5, 0.7):
    for s in LEVELS:
        c = LC.Cell(s, f * LC.JTH)
        for fo in (("dens", "half", "pres") if f == 0 else ("dens",)):
            y = c.answer(1j * LC.W0, np.array(LC.CONTACTS) / LC.ZU, fo)[0][:, 0]
            for R, z in zip(LC.CONTACTS, y):
                lin[f, s, R, fo] = complex(z)
only = [float(a[6:]) for a in sys.argv[1:] if a.startswith("drift=")]
for N in [int(a) for a in sys.argv[1:] if "=" not in a] or [100]:
    for f, forms, length in ((0.0, ("density", "pressure"), 80.0), (0.5, ("density",), 150.0), (0.7, ("density",), 250.0)):
        if only and f not in only:
            continue
        rows = [dict(J=f * T3.JTH, A=A, sig=s, R=R, form=fo) for fo in forms for s in LEVELS for R in LC.CONTACTS]
        r = T3.run(rows, N, cw=length, dt_factor=0.75, pause=("held_D_400_published.json",))
        out["rows"] = [x for x in out["rows"] if not (x["cells"] == N and x["drift"] == f)]
        worst = {}
        for i, w in enumerate(rows):
            z, zb = r["Z"][i] / A
            ref = lin[f, w["sig"], w["R"], "dens" if f else {"density": "half", "pressure": "pres"}[w["form"]]]
            rec = dict(cells=N, drift=f, level=w["sig"], R=w["R"], form=w["form"], Z=[z.real, z.imag], linear=[ref.real, ref.imag], off=abs(z / ref - 1), size_off=abs(z) / abs(ref) - 1,
                       phase_off_deg=float(np.degrees(np.angle(z / ref))), settled=abs(z / zb - 1))
            if not f:
                rec["off_dens"], rec["off_pres"] = abs(z / lin[f, w["sig"], w["R"], "dens"] - 1), abs(z / lin[f, w["sig"], w["R"], "pres"] - 1)
            out["rows"].append(rec)
            worst.setdefault(w["form"], []).append(rec)
        for fo, v in worst.items():
            k = max(v, key=lambda x: x["off"])
            print("%3d cells, drift %.1f, %-8s: distance from the linear answer: largest %.4f (level %+.1f, R %.1f), mean %.4f; size %+.4f ... %+.4f, phase %+.2f ... %+.2f deg; still settling %.1e"
                  % (N, f, fo, k["off"], k["level"], k["R"], np.mean([x["off"] for x in v]), min(x["size_off"] for x in v), max(x["size_off"] for x in v), min(x["phase_off_deg"] for x in v), max(x["phase_off_deg"] for x in v), max(x["settled"] for x in v)), flush=True)
            for R in LC.CONTACTS:
                print("      R %5.1f: " % R + " | ".join("%+.1f: %.4f%+.4fi (linear %.4f%+.4fi) %.4f" % (x["level"], *x["Z"], *x["linear"], x["off"]) for x in v if x["R"] == R)
                      + ("" if f or fo != "density" else "   from 'dens' %.4f, from 'pres' %.4f" % (max(x["off_dens"] for x in v if x["R"] == R), max(x["off_pres"] for x in v if x["R"] == R))))
        json.dump(out, open(fn, "w"), indent=1)
    print("   %.0f s" % r["seconds"], flush=True)
