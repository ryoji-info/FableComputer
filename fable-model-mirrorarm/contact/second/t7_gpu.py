# -*- coding: utf-8 -*-
"""T7  The changed step on the graphics processor with a CUDA graph against the processor, and the faster way to write it (contact_fast.py) against the reference
(contact_second.Engine).  A small job with everything in it: both designs, four contacts, switched levels, noise, clock in the slot window, all the time and none.
usage: python t7_gpu.py cpu <end time> | gpu <end time> | read          (stores raw/t7_<what>.npz; the default end time is 75, one slot and the edge into the next)"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_second as C, contact_fast as CF
RAW = os.path.join(HERE, "raw")


def rows():
    s = [-0.20, 0.40]
    return [C.row(0, 0.140, 0.0, levels=[s[0], s[1]], noise=C.NOISE, seed=71, R=0), C.row(0, 0.140, 0.0, levels=[s[1], s[0]], noise=C.NOISE, seed=72, R=57.2),
            C.row(0, 0.060, 0.5, levels=[s[0], s[1]], noise=C.NOISE, seed=73, R=57.2), C.row(0, 0.060, 0.5, levels=[s[1], s[0]], noise=2 * C.NOISE, seed=74, R=200),
            C.row(0, 0.260, 0.5, levels=[s[0], s[0]], win=False, R=10), C.row(0, 0.0, 0.0, levels=[s[1], s[1]], noise=C.NOISE, seed=75, R=100),
            C.row(0, 0.400, 0.0, levels=[s[0], s[1]], noise=C.NOISE, seed=76, R=1000), C.row(0, 0.060, 0.5, levels=[s[0], s[1]], R=57.2, Rlaw=0.5)]


def one(kind, dev, TE):
    e = (CF.FastEngine if kind.startswith("fast") else C.Engine)(rows(), dev=dev, m=1751)
    if kind == "fast, wave speeds once":
        e.ends.once = True
    r = e.run(TE, use_graph=dev == "cuda")
    print("%-24s %-4s %d steps, %.3f ms per step" % (kind, dev, r["nsteps"], 1000 * r["seconds"] / r["nsteps"]), flush=True)
    return dict(y=r["y"], um=r["um"], uf=e.uf.cpu().numpy(), h=e.h.cpu().numpy(), q=e.q.cpu().numpy(), ms=1000 * r["seconds"] / r["nsteps"], steps=r["nsteps"])


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""; TE = float(sys.argv[2]) if len(sys.argv) > 2 else 75.0
    KINDS = ("reference", "fast", "fast, wave speeds once"); os.makedirs(RAW, exist_ok=True)
    if what in ("cpu", "gpu"):
        dev = dict(cpu="cpu", gpu="cuda")[what]; o = {}
        for k in KINDS:
            o.update({k + "|" + a: b for a, b in one(k, dev, TE).items()})
        np.savez(os.path.join(RAW, "t7_%s.npz" % what), **o)
    if what:
        D = {w: np.load(os.path.join(RAW, "t7_%s.npz" % w)) for w in ("cpu", "gpu") if os.path.exists(os.path.join(RAW, "t7_%s.npz" % w))}
        get = lambda w, k: {a: D[w][k + "|" + a] for a in ("y", "um", "uf", "h", "q")}
        def cmp(a, b, text):
            print("%-88s drain wave %.1e, largest speed %.1e (at x = 0 %.1e), last state h %.1e q %.1e" % ((text,) + tuple(float(np.abs(a[x] - b[x]).max()) for x in ("y", "um", "uf", "h", "q"))))
        for w in D:
            print("\n%s, %d steps, size of the drain wave %.2f; ms per step: %s" % (w, int(D[w]["fast|steps"]), np.abs(D[w]["reference|y"]).max(), ", ".join("%s %.3f" % (k, D[w][k + "|ms"]) for k in KINDS)))
            cmp(get(w, "fast"), get(w, "reference"), "fast against reference")
            cmp(get(w, "fast, wave speeds once"), get(w, "fast"), "fast, wave speeds at x = 0 once against twice per step")
            print("   per row (fast against reference, drain wave):", " ".join("%.1e" % x for x in np.abs(D[w]["fast|y"] - D[w]["reference|y"]).max(1)), "| once against twice:", " ".join("%.1e" % x for x in np.abs(D[w]["fast, wave speeds once|y"] - D[w]["fast|y"]).max(1)))
        if len(D) == 2 and D["cpu"]["fast|steps"] == D["gpu"]["fast|steps"]:
            print()
            for k in KINDS:
                cmp(get("gpu", k), get("cpu", k), "graphics processor with CUDA graph against processor: %s" % k)
            d = np.abs(D["gpu"]["reference|y"] - D["cpu"]["reference|y"]).max(1); print("   per row (reference, drain wave):", " ".join("%.1e" % x for x in d))
    else:
        sys.exit(__doc__)
