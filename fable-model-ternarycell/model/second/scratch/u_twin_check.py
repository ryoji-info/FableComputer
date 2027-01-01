# -*- coding: utf-8 -*-
"""An addition: is the noise-free read of set U, which the plan builds from the table of held arms, the read that the same rows give without noise?  One group of counted rows run without noise on the processor (PY_SYS, one thread,
single precision) and set against the table, for cells and for the row of 16.      u_twin_check.py <set> <group>    -> scratch\\u_twin_<set>_g<group>.json (with the rows)
Subagent "second, second sitting" of Part VIII, round 1, 27 December 2026 (Claude Opus 5.6)."""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP); sys.dont_write_bytecode = True
import arms8 as A
import numpy as np
import drive8 as D, u8 as U
if __name__ == "__main__":
    name, g = sys.argv[1], int(sys.argv[2]); f = 0.85 if name.endswith("85") else 0.40; old = A.load(os.path.join(TOP, "rows", "%s_test1_g%02d.json" % (name, g)))["rows"]; keep = ("kind", "states", "g", "eps", "friction_ps", "clock", "set", "group", "cell", "trit", "q", "zero"); t = time.time()
    rows = [dict({k: r[k] for k in keep}, part="noise-free twin", noise_scale=0, seed=None) for r in old]; new, info = A.run(rows, "f4"); T = U.table(); c = U.choice_of(f); y = np.array([r["y"][:, A.MAIN] for r in new]); m = np.array([[np.nan] + [U.Y3(T[f, r["eps"], r["kind"] + r["states"][k], r["g"][k]]) for k in range(1, 17)] for r in new], complex)
    turn = lambda z: z * np.exp(-1j * c["theta"]) / c["step"]; d = turn((y - m).reshape(16, 2, 17).sum(1))[:, 1:]; s = d.sum(0); cnt = np.array([[r["trit"][k] * r["q"][k] for k in range(1, 17)] for r in new[::2]]).sum(0); v = turn(y.reshape(16, 2, 17).sum((0, 1)))[1:].real
    rec = dict(set=name, group=g, rows=len(rows), lost=sum(r["lost"] for r in new), precision="f4, processor", largest_difference_of_a_cell_along=float(np.abs(d.real).max()), across=float(np.abs(d.imag).max()), row_of_16_largest_difference_along=float(np.abs(s.real).max()), row_of_16_rms_difference_along=float(np.sqrt((s.real ** 2).mean())), v_minus_c_twin=[float(x) for x in v - cnt], wrong_plain_twin=int((np.floor(v + 0.5) != cnt).sum()), seconds=round(time.time() - t, 1), finished=time.strftime("%Y-%m-%d %H:%M:%S"))
    json.dump(dict(rec, runs=info, rows_y=[dict({k: r[k] for k in ("cell", "kind", "eps", "umax", "density_min")}, y=A.pack(r["y"])) for r in new]), open(os.path.join(HERE, "u_twin_%s_g%02d.json" % (name, g)), "w"), indent=1); print(json.dumps(rec))