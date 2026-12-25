# -*- coding: utf-8 -*-
"""The arms and sets of the plan (common\\plan2_values.json; A85 and A40 from design\\design_choice2.json) as cells and rows of cell3.py.  Written 24 December 2026."""
import importlib.util
import json
import os

import cell3 as M

COMMON = os.path.join(M.HERE, "..", "common"); DESIGN = os.path.join(M.HERE, "..", "design", "design_choice2.json")
PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate"))
load = lambda *p: json.load(open(os.path.join(*p), encoding="utf-8"))
V = load(COMMON, "plan2_values.json")
_s = importlib.util.spec_from_file_location("recount", os.path.join(PACK, "recount", "recount.py")); RC = importlib.util.module_from_spec(_s); _s.loader.exec_module(RC)
BITS = dict(A=[int(x) for x in RC.A_BITS], B=[int(x) for x in RC.B_BITS])
W1 = V["contact"]["W_um"]


class Arm:
    def __init__(self, name, d):
        self.name, self.d = name, d; ln = d["lengths_nm"]
        self.lengths = tuple(float(ln[k]) for k in ("inner_S", "gap", "outer_S")); self.stack = tuple(float(v) for v in d["stack_nm"])
        self.gc, self.lc = float(d["contact"]["g_c"]), float(d["contact"]["l_c_nm"]); self.lv = tuple({k: float(v) for k, v in d["levels"][b].items() if v} for b in ("bit0", "bit1"))
        self.form, self.el = d["clock"]["form"], d["clock"]["electrodes"]

    def cell(self, k=1, edge=10.0):
        c = M.Cell("mirror", self.lengths, self.stack, edge=edge)
        return c if k == 1 else M.Cell("mirror", self.lengths, self.stack, N=k * c.N, edge=edge)

    def row(self, clk, bits, **kw):
        """bits "A", "B" (the two arms of Part VI's test), or one bit held (0, 1) """
        r = dict(form=self.form, fast={e: a * clk for e, a in self.el.items()}, lv0=self.lv[0], lv1=self.lv[1], bits=BITS[bits] if isinstance(bits, str) else bits, gc=self.gc, lc=self.lc, kappa=0.45, W=W1)
        r.update(kw)
        return r


ARMS = {k: Arm(k, v) for k, v in V["arms"].items() if isinstance(v, dict)}
