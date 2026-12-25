# -*- coding: utf-8 -*-
"""The third program of Part VI (control/source_third.py) with the two states of the clock 0.120 added, for the form "both" (two conditions at all times) that nobody ran
there, and with finer grids.  The program is read from the package as text; only its list of states and forms and the name of its result are replaced in memory.
Its density stands at x = 0 itself in all three forms, so what it does with two conditions shows what the number alone can do.
Subagent "gap", 23 December 2026.   usage: gap_third.py <N> [<N> ...]      -> raw_third_<N>.json (numpy, processor)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join((os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")), "control", "source_third.py")
NEW = '''STATES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("no drift, 0.120, bit 0", 0.0, 0.120, -0.20), ("no drift, 0.120, bit 1", 0.0, 0.120, 0.40),
          ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
FORMS = ["both", "density", "pressure"]
'''
src = open(SRC, encoding="utf-8").read()
a = src.index('STATES = [('); b = src.index('ROWS = [(f, s) for f in FORMS for s in STATES]')
src = src[:a] + NEW + src[b:]
ns = dict(__name__="third", __file__=os.path.join(HERE, "third.py"))
exec(compile(src, "source_third.py with six states", "exec"), ns)

if __name__ == "__main__":
    for N in [int(x) for x in sys.argv[1:]]:
        fn = os.path.join(HERE, "raw_third_%d.json" % N)
        if os.path.exists(fn):
            print("is there already:", fn); continue
        t0 = time.time(); Z, u, share, npp = ns["run"](N)
        out = [dict(form=f, cells=N, case=s[0], Z=[z.real, z.imag], umax=float(v), outflow=float(w)) for (f, s), z, v, w in zip(ns["ROWS"], Z, u, share)]
        json.dump(dict(cells=N, npp=npp, seconds=time.time() - t0, rows=out), open(fn + ".tmp", "w"), indent=1); os.replace(fn + ".tmp", fn)
        print("stored", fn, "%.0f s" % (time.time() - t0), flush=True)
