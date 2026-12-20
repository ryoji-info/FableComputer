# -*- coding: utf-8 -*-
"""VA item 1: regression of VA's driver copy (va_circ.py, VG's cfg unchanged) against VG's stored output.
usage: va_regcmp.py va_circ_REG_I1_p0.1407.json ../vg/vg_circ_I1_p0.1407.json"""
import sys, json
import numpy as np
a = json.load(open(sys.argv[1])); b = json.load(open(sys.argv[2]))
assert len(a["rows"]) == len(b["rows"])
mz = mu = mo = mz_rel = 0.0; nb = 0
for ra, rb in zip(a["rows"], b["rows"]):
    assert ra["name"] == rb["name"] and ra["circ"] == rb["circ"]
    mu = max(mu, abs(ra["umax_run"] - rb["umax_run"])); nb += ra["bad"] != rb["bad"]
    for sa, sb in zip(ra["slots"], rb["slots"]):
        if sa is None or sb is None:
            assert sa is None and sb is None; continue
        za, zb = complex(*sa["zh"]), complex(*sb["zh"])
        mz = max(mz, abs(za - zb)); mz_rel = max(mz_rel, abs(za - zb) / max(abs(zb), 1e-12))
        mo = max(mo, abs(sa["um"] - sb["um"]))
print("rows %d | max |dZ| %.3e (rel %.3e) | max d umax_run %.3e | max d slot um %.3e | bad flags differing %d | nsteps %d vs %d" % (
    len(a["rows"]), mz, mz_rel, mu, mo, nb, a["nsteps"], b["nsteps"]))
