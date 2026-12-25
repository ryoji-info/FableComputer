# -*- coding: utf-8 -*-
"""E1(a): the rate of Part V's cell (law G) near its best pump, on a fine grid with little smoothing, for several resistances at the held middle, both programs; also for other stacks and for pumps given in volts (form V; then p is in units of the density that the plate rule gives).  All rows in one batch.
usage: e1a_peak.py <out name> <R,R,...> <p,p,...> [m=5] [sm=0.05] [nper=20] [last=5] [law=G] [tps=0.85] [stack=2,2,2] [form=P] [len=<three half lengths, nm>] [lev=<level of the top gate>] [first=1]"""
import time

from gtools import *

t0 = time.time()
opt = dict(a.split("=") for a in sys.argv[4:] if "=" in a)
name, RR, P = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3].split(",")]
m, sm, nper, last, law, tps = int(opt.get("m", 5)), float(opt.get("sm", 0.05)), int(opt.get("nper", 20)), int(opt.get("last", 5)), opt.get("law", "G"), float(opt.get("tps", 0.85))
tau = TAU * tps / 0.85
ST, FO, LE, LT = tuple(float(v) for v in opt.get("stack", "2,2,2").split(",")), opt.get("form", "P"), tuple(float(v) for v in opt["len"].split(",")) if "len" in opt else PART5, float(opt.get("lev", 0.0))
rows1 = [dict(stack=ST, len=LE, lev={"T": LT}, form=FO, src="both", Rm=R, tau=tau, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")]) for R in RR for p in P]
rows2 = [dict(stack=ST, len=LE, lev={"T": LT}, form=FO, hold=R, tau=tau, dr=N.pump(p)) for R in RR for p in P]
out = dict(cells=21 * m, smoothing=sm, periods=nper, averaged_periods=last, law=law, tau_ps=tps, R=RR, pump=P, stack=ST, form=FO, half_lengths=LE, level_T=LT)


def show(tag, r):
    n = len(P)
    out[tag] = {}
    for i, R in enumerate(RR):
        x = r[i * n:(i + 1) * n]
        out[tag]["%g" % R] = x
        print("%-6s R %5.1f, %d cells, smoothing %.2f: %s | onset %s | %.0f s" % (tag, R, 21 * m, sm, "  ".join("p%.3f %+.3f (u %.3f, h %.2f%s)" % (p, v["rate"], v["u"], v["hminrun"], " LOST" if v["dead"] else "" if abs(v["lock"]) < 0.5 and v["spread"] < 0.02 else ", turns %.1f, spread %.2f" % (v["lock"], v["spread"])) for p, v in zip(P, x)), zero(P, [v["rate"] for v in x]), time.time() - t0), flush=True)
    dump(out, "e1a_peak_%s.json" % name)


show("second", grow2(rows2, m, nper=nper, last=last, law=law, sm=sm))
G.SMOOTH = sm
if opt.get("first", "1") == "1":
    show("first", grow_pair1(rows1, m, nper=nper, last=last, law=law))
