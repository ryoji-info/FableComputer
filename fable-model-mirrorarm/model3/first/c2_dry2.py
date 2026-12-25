# -*- coding: utf-8 -*-
"""Dry run of the whole chain of this part (tables, analogue rows, loops, counts) with the made-up arm of c2_fake.py; writes only into c2_dry2\\ (the first subagent's c2_dry\\ stays as it is).  No number from here is a result.  Written 24 December 2026.
usage: c2_dry2.py [big]       big: folder c2_dry2\\big; the made-up noise of the test rows is 14 times as large and one row is lost, so that there is something to count"""
import os
import sys
import types

import c2_analogue as A
import c2_common
import c2_fake as F
import c2_loop as C
import c2_tables as T

BIG = "big" in sys.argv[1:]; F.DRY = os.path.join(F.HERE, "c2_dry2", "big") if BIG else os.path.join(F.HERE, "c2_dry2"); F.use(c2_common, T, A, C); sys.modules["card4"] = types.SimpleNamespace(run=F.run); LOSE = {}
T.runner = lambda: (F.run, ""); C.run_loop = lambda run_, job, decide, **kw: F.run_loop(run_, job, decide, lose=LOSE or None)
S0 = F.SIGMA
if not os.path.exists(os.path.join(F.DRY, "c2_cases.json")):
    T.make("make"); T.make("strip"); T.zero(); T.cases()
for s in C.SETS:
    C.tune(s); C.test(s)
if BIG:
    F.SIGMA = 14 * S0; LOSE.update({9: 7})
for s in C.SETS:
    C.run(s); C.twin(s)
LOSE.clear(); F.SIGMA = (4 if BIG else 1) * S0
A.plan(); A.run(["Q1:0.85", "Q1:0.40", "Q2:0.85", "Q2:0.40", "Q3:0.85", "Q3:0.40", "Q3n:0.85", "Q3n:0.40", "Q3S:0.85", "Q3S:0.40"]); A.count(); C.count()
