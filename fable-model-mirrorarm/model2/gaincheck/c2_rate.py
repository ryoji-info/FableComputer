# -*- coding: utf-8 -*-
"""The loaded cell under a steady pump: growth rate of the odd wave (finite differences with the exactly linearised odd wave), largest speed and lowest density of the pumped state.
usage: c2_rate.py N [filter]"""
import sys

from fd2 import *
from tdg2 import DR_LOADED, LOADED, X_of, driven

N, filt = int(sys.argv[1]), float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
LD = dict(X=X_of(7.9, 94.3), R=57.2)
ss = (0.0, 0.6, 0.8, 0.9, 0.95, 1.0, 1.05)
o, q = fd_rates([driven(dict(LOADED, load=LD), DR_LOADED, s) for s in ss], N=N, nper=36, last=12, filt=filt)
print(time.strftime("%H:%M:%S"), "N %d filter %g, steps per period %d, %.0f s" % (N, filt, q["npp"], q["seconds"]))
for s, v in zip(ss, o):
    print("   loaded cell x %.2f: rate %.4f per ps (mean %.4f, turn %.1f, second %.2f), speed %.4f (run %.4f), density %.3f %s" % (s, v["rate"], v.get("mean", 0), v.get("turn", 0), v.get("second", 0), v["speed"], v["speed_run"] if "speed_run" in v else 0, v["hmin"], "DEAD" if v["dead"] else ""), flush=True)
