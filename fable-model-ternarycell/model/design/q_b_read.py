# -*- coding: utf-8 -*-
"""q_b_read.py (lane design, PLAN8 Section 4, 3 (b)): puts together the runs of q_b_slot.py (histories without noise) and q_b_noise.py (noise to first order).
For each slot length and time line, sign input with parity and bursts on or off with the plain decoding: the leftover of earlier slots counts as one more error of a cell.  With weights that stay, the leftover of a row is a fixed number times the row's
count in the slot before ("one tap"), so a reader could take it off; both are given.   K_max: largest row with at most 1e-9 wrong reads (normal distribution, equal arms, thermal noise and leftover).  Writes q_b.json."""
import json
import math
import os

import numpy as np
from scipy.special import ndtri

HERE = os.path.dirname(os.path.abspath(__file__))
ld = lambda f: json.load(open(os.path.join(HERE, f))) if os.path.exists(os.path.join(HERE, f)) else None
z9 = -ndtri(0.5e-9)
out = {}
for ps, q in ((0.85, "85"), (0.40, "40")):
    a, b = ld("q_b_slot_%s.json" % q), ld("q_b_nslot_%s.json" % q)
    o = dict(friction_ps=ps, slots=[], reads=[], reads_in_part_VII_slot=[])
    if a and b:
        N = {(r["mode"], r["slot_ps"]): r for r in b["rows"]}
        ref = N.get(("burst", 14.49))
        for r in a["rows"]:
            n = N.get((r["mode"], r["slot_ps"]))
            if n is None:
                continue
            s = n["spread_steps"]
            lo = {}
            for code in ("sign", "on_off"):
                L = [x for x in r["last_read_over_S"] if x[0] == code]
                G = np.array([x[1][::-1] for x in L])                                          # this slot, the one before, two before, three before
                z = np.array([x[2] + 1j * x[3] for x in L])
                X = np.c_[G, np.ones(len(G))]
                c = np.linalg.lstsq(X.astype(complex), z, rcond=None)[0]                       # read = c0 g(k) + c1 g(k-1) + c2 g(k-2) + c3 g(k-3) + c4, in steps of the steady train
                full = r[code]["rms_along"]                                                    # rms over all histories, cell +1, against the steady train
                e1 = ((z - G[:, 0] * c[0] - G[:, 1] * c[1]) / c[0]).real                       # after the reader took its own scale and the slot before
                lo[code] = dict(largest=r[code]["largest_along"], rms=full, scale=float(c[0].real), tap1=float((c[1] / c[0]).real), tap2=float((c[2] / c[0]).real), largest_after_one_tap=float(np.abs(e1).max()), rms_after_one_tap=float(np.sqrt((e1 ** 2).mean())),
                                largest_after_linear_fit=float(np.abs(((z - X @ c) / c[0]).real).max()))
            k = lambda lim, h: int((lim / math.sqrt(s * s + 2 / 3 * h * h) / z9) ** 2)
            left = lo["sign"]["rms_after_one_tap"]
            w = dict(mode=r["mode"], slot_ps=r["slot_ps"], step=r["step"], step_from_noise_run=n["step"], spread_cell_steps=s, F_plain_cell=n["F_plain"], F_parity_cell=n["F_parity"], history=lo, speed=r["speed"], density_min=r["density_min"],
                     K_max_sign_parity_1e_9=k(1.0, lo["sign"]["rms"]), K_max_sign_parity_one_tap=k(1.0, left), K_max_on_off_plain_1e_9=k(0.5, lo["on_off"]["rms"]))
            w["mac_bits_per_ps_sign_parity"] = w["K_max_sign_parity_1e_9"] / r["slot_ps"]
            o["slots"].append(w)
            print("%.2f ps %-5s slot %5.2f ps: step %.4f, F of a cell %.1f plain %.1f parity; leftover sign: largest %.4f rms %.4f, first tap %+.4f, after it %.4f; on or off: largest %.4f; K at 1e-9: sign and parity %d (one tap taken off %d), on or off %d" % (
                ps, r["mode"], r["slot_ps"], r["step"], n["F_plain"], n["F_parity"], lo["sign"]["largest"], lo["sign"]["rms"], lo["sign"]["tap1"], left, lo["on_off"]["largest"], w["K_max_sign_parity_1e_9"], w["K_max_sign_parity_one_tap"], w["K_max_on_off_plain_1e_9"]))
    for f, key in (("q_b_read_%s.json" % q, "reads"), ("q_b_p7_%s.json" % q, "reads_in_part_VII_slot")):
        r = ld(f)
        if r:
            f1 = r["rows"][0]["F_plain"]
            for x in r["rows"]:
                o[key].append(dict(periods=x["periods"], read_ps=x["read_ps"], read_end_units=x["read_end"], step=x["step"], spread_steps=x["spread_steps"], F_plain_cell=x["F_plain"], F_parity_cell=x["F_parity"], times_one_period=x["F_plain"] / f1))
                print("%.2f ps %s: read over %2d periods (%.2f ps): step %.4f, F of a cell %.1f, %.3f times one period" % (ps, key, x["periods"], x["read_ps"], x["step"], x["F_plain"], x["F_plain"] / f1))
    out["%.2f" % ps] = o
json.dump(out, open(os.path.join(HERE, "q_b.json"), "w"), indent=1)
