# -*- coding: utf-8 -*-
"""E2: arms with levels set by a number lam per slot (0: bit 0, 1: bit 1, between them a straight line of the levels of all S gates), first program with the thermal noise of PLAN2 1.4 and the read of 1.5."""
import time

from gtools import *

SEQ = [(0, 0), (0, 0), (0, 1), (0, 0), (1, 0), (0, 0), (1, 1), (0, 1), (0, 1), (1, 0), (0, 1), (1, 1), (1, 0), (1, 0), (1, 1), (1, 1), (0, 0)]
READS = G.READS
ARMS = {
    "MC2": dict(stack=(5, 5, 5), len=(255.0, 50.0, 110.0), lc=250.0, gc=0.8248, lev={"Si": -0.30, "So": 0.50}, lev1={"Si": 0.50, "So": 0.05}),
    "M220": dict(stack=(5, 5, 5), len=G.MAIN, lc=220.0, gc=0.7258, lev={"Si": -0.20}, lev1={"Si": 0.40}),
    "A85": dict(stack=(5, 5, 5), len=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279, lev={"Si": -0.20, "So": 1.00}, lev1={"Si": 1.00, "So": 0.20}),      # design_choice2.json, 04:45:22 (equal to e2_arm_design.arm("A85"))
}
W_UM = 0.686


def run_arm(arm, clock, lam, noise=0.0, seed=0, m="u63", dt_factor=1.4, prec=torch.float32, tps=0.85, reads=READS, log=None, kappa=0.45, law=None, rc_factor=1.0):
    """lam [rows, slots]; clock one number or one per row.  noise: scale (1 = a cell 0.686 um wide).  returns the dict of gcell.Slots.run with y [slot, read, rows]"""
    a = ARMS[arm] if isinstance(arm, str) else arm
    lam = np.atleast_2d(np.asarray(lam, float))
    ck = np.broadcast_to(np.asarray(clock, float), (len(lam),))
    ns = np.broadcast_to(np.asarray(noise, float), (len(lam),))                         # noise: one number or one per row
    rows = [dict(stack=a["stack"], len=a["len"], lc=a["lc"], gc=a["gc"] / rc_factor, lev=a["lev"], lev1=a["lev1"], lam=list(l), form="V", tau=TAU * tps / 0.85, kappa=kappa, theta=s * G.THETA1 / W_UM, dr=[("TR", 1, c, 0.0, "clk"), ("TL", 1, -c, 0.0, "clk")]) for l, c, s in zip(lam, ck, ns)]
    old, G.PREC = G.PREC, prec
    try:
        c = G.Slots("mirror", rows, m, envs={"clk": window}, dt_factor=dt_factor, theta=G.THETA1 / W_UM if ns.any() else None, seed=seed, law=law)
        r = c.run(lam.shape[1], reads=reads, log=log)
    finally:
        G.PREC = old
    return r


def axis_of(z0, z1):
    """unit direction from the mean bit-0 phasor to the mean bit-1 phasor, threshold (middle between the nearest projections), M = half of the gap between the nearest projections"""
    d = z1.mean() - z0.mean()
    a = d / abs(d)
    p0, p1 = (z0 * np.conj(a)).real, (z1 * np.conj(a)).real
    return a, 0.5 * (p0.max() + p1.min()), 0.5 * (p1.min() - p0.max())


def proj(z, a, th):
    return (z * np.conj(a)).real - th
