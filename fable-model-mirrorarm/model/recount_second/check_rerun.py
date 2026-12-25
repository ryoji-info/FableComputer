# -*- coding: utf-8 -*-
"""Reads rerun_<job>.json and compares every phasor with the stored rows.  One phasor per arm-B row cannot be the same by construction: slot 2, read end 54.864.  Its read period (50.82 to 54.86 after the
start of the slot) reaches into the switching edge (51 to 57), where the stored rows go on to the bit of slot 3 (0) and the short rows stay at bit 1.  It is listed apart."""
import collections, glob, json, os
import numpy as np
import rowsio as IO
H = os.path.dirname(os.path.abspath(__file__)); ROWS = {(r["set"], r["what"], r["scale"], r["clock"], r["pair"], r["arm"]): r for r in IO.load_all()}; T = []; tot = 0; big = 0.0; edge = []; fails = []; rows = 0; per = collections.Counter(); kinds = collections.Counter(); oth = []
for f in sorted(glob.glob(os.path.join(H, "rerun_*.json"))):
    d = json.load(open(f)); n = 0; m = 0.0
    for x in d["rows"]:
        if "other" in x:
            oth.append((x["other"], x["distance_per_slot"])); continue
        k = tuple(x["row"]); r = ROWS[k]; z0 = IO.arm_output(r)[:3]; z = np.array([[complex(*v) if v else np.nan for v in s] for s in x["Z"]]); ends = np.arange(3)[:, None] * IO.SLOT + np.array(IO.ENDS)[None, :]; ok = np.isfinite(z) & np.isfinite(z0) & (ends <= (x["failed_at"] or 1e9)); e = np.abs(z - z0)
        if k[5] == "B" and ok[2, 4]:
            edge.append(float(e[2, 4])); ok[2, 4] = False
        rows += 1; n += int(ok.sum()); per[k[0]] += 1; kinds[k[2]] += 1
        if ok.any():
            m = max(m, float(e[ok].max()))
        if x["failed_at"] or x["failed_at_stored"]:
            fails.append((k, x["failed_at"], x["failed_at_stored"]))
    print("%-20s %3d phasors compared, largest difference %.1e" % (os.path.basename(f), n, m)); tot += n; big = max(big, m)
same = all(a is not None and b is not None and abs(a - b) < 1e-9 for _, a, b in fails)
print("rows run again: %d (%s); by noise scale %s" % (rows, dict(per), dict(kinds)))
print("%s  %d phasors of the first three slots: largest difference %.1e (12 decimals are stored)" % ("ok     " if big < 1e-9 else "FAILED ", tot, big))
print("       the %d phasors of arm B at the end of slot 2 that reach into the switching edge differ by %.1e to %.1e, as they must" % (len(edge), min(edge), max(edge)))
print("%s  %d rows failed inside the first three slots, at the same time step as stored: %s" % ("ok     " if same else "FAILED ", len(fails), [(k[0], k[4], k[5], round(a, 4)) for k, a, _ in fails]))
for o, d in oth:
    print("       other cell %-8s %.3f arm %s %-75s distance in slots 0, 1, 2: %.4f %.4f %.4f" % (o[0], o[1], o[2], o[3], *d))
json.dump(dict(rows=rows, per_set=per, phasors=tot, largest_difference=big, edge=edge, failed=[[list(k), a, b] for k, a, b in fails], failed_same=same, other_cells=oth), open(os.path.join(H, "check_rerun.json"), "w"), indent=1)
