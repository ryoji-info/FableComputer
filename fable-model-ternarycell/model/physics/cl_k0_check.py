# COPY of part8/cloud/part8-cloud-model/model/k0_check.py (the author's cloud task of 26 December 2026; SHA-256 of the original 56d4832ca74765f3). Changed: module name; 3 threads in place of 4
# -*- coding: utf-8 -*-
"""k0_check.py: slot 0 of kin_gate.py against the package's own kinetic run of the strip-read arm as to be built (model3/physics/p2_float_85.out and p2_float_40.out, line "strip held").
usage: python k0_check.py <path to model3/physics>"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl_kin_gate as kg
torch, kin3 = kg.load(sys.argv[1])
torch.set_num_threads(3)
A = kg.make(kin3)
REF = {0.85: "bit 0 0.5031 at 140.9 deg, bit 1 0.4727 at 71.6 deg, wave for unequal bits 0.5556 ; power 16.7 24.9 uW", 0.40: "bit 0 0.5245 at 148.2 deg, bit 1 0.5311 at 106.6 deg, wave for unequal bits 0.3747 ; power 23.9 44.8 uW"}
print("SciPy %s" % ("replaced by quad_standin.py" if kg.STANDIN else "present"))
for tau in (0.85, 0.40):
    rows = [dict(lam=l, A=kin3.NOMS[tau]) for l in (0.0, 1.0)]
    a = A(rows, scale=0.76, tau=tau, power=1.0, strip=[45.6, 7.6], dp=0.25, dt=0.005, dx=5.0, tc=2.5)
    o = a.runs([(1,), (1,)])
    S = o["S"][:, 0, 0]
    print("friction %.2f ps: bit 0 %.4f at %.1f deg, bit 1 %.4f at %.1f deg, wave for unequal bits %.4f ; power %.1f %.1f uW ; T %.0f %.0f K ; %.0f s" % (
        tau, abs(S[0]), kin3.deg(S[0]), abs(S[1]), kin3.deg(S[1]), abs(S[1] - S[0]), o["P"][0, 0, 0] * 1e6, o["P"][1, 0, 0] * 1e6, o["T"][0, 0, 0], o["T"][1, 0, 0], o["seconds"]))
    print("   package:        " + REF[tau])
