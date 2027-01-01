# -*- coding: utf-8 -*-
"""The single-precision engine of the card (cell8_f4.py) against its double-precision engine (cell8_gpu.py) on whole groups of the sets: the same rows with the same random numbers.  A test; the rows of this file are not counted.
    f4_against_f8.py run [pattern]     on the card, through with_gpu.py: every stored row file of the card in double precision again in single precision -> scratch\\f4_rows.npz (outputs), scratch\\f4_rows.json
    f4_against_f8.py read              differences -> scratch\\f4_against_f8.json, logs\\f4_against_f8.md"""
import glob, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE); sys.path.insert(0, TOP)
import numpy as np
import arms8 as A
DROP = ("y", "umax", "density_min", "lost", "lost_at", "file", "device", "engine", "generator", "made_by"); STEP = {0.85: 0.57354, 0.40: 0.39800}


def files(pat):
    out = []
    for f in sorted(glob.glob(os.path.join(TOP, "rows", pat))):
        d = A.load(f)
        if d["engine"]["device"] == "card" and d["runs"][0]["precision"] == "f8":
            out.append((f, d))
    return out


def run(pat):
    import card8 as K, cell8_f4 as F
    X = files(pat); rows = [r for _, d in X for r in d["rows"]]; A.say(len(X), "files,", len(rows), "rows"); t = time.time(); new, info = K.run_rows([{k: v for k, v in r.items() if k not in DROP} for r in rows], per=34 * 32, batch=F.run_batch)
    np.savez_compressed(os.path.join(HERE, "f4_rows.npz"), y=np.array([r["y"] for r in new]), umax=[r["umax"] for r in new], low=[r["density_min"] for r in new], lost_at=[r["lost_at"] or np.inf for r in new]); json.dump(dict(files=[os.path.basename(f) for f, _ in X], rows=len(rows), info=info, engine=F.engine(), finished=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=time.time() - t), open(os.path.join(HERE, "f4_rows.json"), "w"), indent=1); A.say("%.1f s for %d rows" % (time.time() - t, len(rows)))


def read():
    J = json.load(open(os.path.join(HERE, "f4_rows.json"))); Z = np.load(os.path.join(HERE, "f4_rows.npz")); rows = [r for f in J["files"] for r in A.load(os.path.join(TOP, "rows", f))["rows"]]; assert len(rows) == len(Z["y"]); y0 = np.array([r["y"] for r in rows]); y1 = Z["y"]; s = np.array([STEP[r["friction_ps"]] for r in rows]); rec = []
    P = ["### The card's single-precision engine against its double-precision engine: the same arm rows with the same random numbers (steps of T0, counted slots, three read ends)\n", "| friction (ps) | noise scale | arm rows | values | largest difference | root mean square | mean (real, imaginary part) | rows lost: double, single | largest difference of the time of a loss | speed, density |", "|---|---|---|---|---|---|---|---|---|---|"]
    for fr in (0.85, 0.40):
        for sc in (0, 1, 2):
            i = np.array([r["friction_ps"] == fr and r["noise_scale"] == sc for r in rows])
            if not i.any():
                continue
            d = (y1[i] - y0[i])[:, 1:] / s[i][:, None, None]; l0 = np.array([r["lost_at"] or np.inf for r in rows])[i]; l1 = Z["lost_at"][i]; both = np.isfinite(l0) & np.isfinite(l1); u = np.abs(Z["umax"][i] - [r["umax"] for r, k in zip(rows, i) if k]).max(); w = np.abs(Z["low"][i] - [r["density_min"] for r, k in zip(rows, i) if k]).max(); ok = np.isfinite(d); q = dict(friction_ps=fr, noise_scale=sc, rows=int(i.sum()), values=int(ok.sum()), missing_the_same=bool(np.array_equal(np.isnan(y0[i]), np.isnan(y1[i]))), largest=float(np.abs(d[ok]).max()), rms=float(np.sqrt((np.abs(d[ok]) ** 2).mean())), mean=[float(d[ok].real.mean()), float(d[ok].imag.mean())], lost=[int(np.isfinite(l0).sum()), int(np.isfinite(l1).sum())], loss_time=float(np.abs(l0[both] - l1[both]).max()) if both.any() else None, speed=float(u), density=float(w)); q["largest_ten"] = sorted((float(x) for x in np.abs(d[ok])), reverse=True)[:10]; rec.append(q)
            P.append("| %.2f | %g | %d | %d | %.1e | %.1e | %+.1e, %+.1e | %d, %d | %s | %.1e, %.1e |" % (fr, sc, q["rows"], q["values"], q["largest"], q["rms"], *q["mean"], *q["lost"], "-" if q["loss_time"] is None else "%.1e" % q["loss_time"], u, w))
    P.append("\n%d rows of 17 slots in %.1f s: %.3f s per arm row (single precision)." % (J["rows"], J["seconds"], J["seconds"] / J["rows"])); json.dump(dict(rows=rec, seconds_per_arm_row=J["seconds"] / J["rows"], info=J["info"]), open(os.path.join(HERE, "f4_against_f8.json"), "w"), indent=1); t = "\n".join(P); open(os.path.join(TOP, "logs", "f4_against_f8.md"), "w", encoding="utf-8").write(t + "\n"); print(t)


if __name__ == "__main__":
    run(sys.argv[2] if len(sys.argv) > 2 else "*_g[0-9][0-9].json") if sys.argv[1] == "run" else read()
