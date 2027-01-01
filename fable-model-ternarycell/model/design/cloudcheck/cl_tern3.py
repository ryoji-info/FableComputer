# Copy of part8\cloud\part8-cloud-model\model\tern3.py (the author's cloud task, 26 and 27 December 2026), made by lane design on 27 December 2026 to check it.  Changed: this line only
# -*- coding: utf-8 -*-
"""tern3.py (ternary unit, 27 December 2026): Part VII's design program with ONE addition.

The program is fable-model-mirrorarm/model3/design/core3.py (run3: the fluid model of one arm under graphene's own drift law, side contacts with exchange, 10-nm edges, thermal noise; Runge-Kutta 4).
Addition: gate [row, slot], a factor on each row's clock in each slot.  1 is Part VII's burst, 0 is a slot without a burst, a number between is a smaller clock in that slot.
core3.py is read from the package and two places of its text are replaced in memory (each must occur exactly once); no file of the package is changed.
With gate = None the function is run3 itself.

One program, not the two codes of Part VII.  Processor, torch.
load(pkg) returns the namespace of the changed program; ns["run3"](rows, ..., gate=g) runs it."""
import os

import numpy as np

OLD = "    st = [pack(cl.rest(cl.lev[:, :, s])) for s in range(nslot)]\n"
NEW = '''    gt = np.ones((B, nslot)) if gate is None else np.asarray(gate, float).reshape(B, nslot)

    def gated(o, s):
        o["V"] = o["V"] * T(gt[:, s])[None]                  # the clock's drive of every row in slot s
        o["we"] = o["we"] * gt[None, :, s]                   # and its direct part at the end walls, which the wall read takes off
        return o

    st = [gated(pack(cl.rest(cl.lev[:, :, s])), s) for s in range(nslot)]
'''
TAUS = {0.85: 3.4359, 0.40: 1.6169}
CLOCK = {True: {0.85: 0.260, 0.40: 0.375}, False: {0.85: 0.185, 0.40: 0.255}}      # Part VII's clocks: strip-read arm (Table 8), wall-read arm (Table 6)
HI, LO = (1.00, 0.20), (-0.20, 1.00)                                              # Part VII's bit 1 and bit 0: (inner S gate, outer S gates), Table 4
READ = 1                                                                          # read end 42.864 = 10.60 ps after the start of the slot (Part VII 4.3)


def load(pkg):
    path = os.path.join(pkg, "core3.py")
    src = open(path, encoding="utf-8-sig").read()
    for a, b in (("t_start=0.0, hold=1, trace=None):", "t_start=0.0, hold=1, trace=None, gate=None):"), (OLD, NEW)):
        if src.count(a) != 1:
            raise RuntimeError("core3.py is not the text this program was written for: %r occurs %d times" % (a[:40], src.count(a)))
        src = src.replace(a, b)
    ns = {"__name__": "core3g", "__file__": path}
    exec(compile(src, path + " [with gate]", "exec"), ns)
    return ns


def row(ns, ps, si, so, nslot, strip=True, A=None, f=1.0):
    """one arm: Part VII's final arm (strip-read: the arm of the drawings; else wall-read) at the friction time ps, with the levels si (inner S gate) and so (both outer S gates), numbers or one number per slot.
    f: every length along the arm and the contact's length times f (an arm cut too long or too short); strip and slit are not scaled."""
    base = ns["A85S"] if strip else ns["A85"]
    r = dict(base, A=CLOCK[strip][ps] if A is None else A, tau=TAUS[ps])
    if f != 1.0:
        r["len"], r["lc"], r["gc"] = tuple(f * x for x in base["len"]), f * base["lc"], f * base["gc"]
    lv = lambda v: np.broadcast_to(np.asarray(v, float), (nslot,)).copy()
    r["Si"], r["SoL"], r["SoR"] = lv(si), lv(so), lv(so)
    return r


def out(res, strip=True):
    """[row, slot] complex: the read of every slot at the read end 10.60 ps (strip read or wall read)"""
    return (res["Zs"] if strip else res["Z"])[:, :, READ]
