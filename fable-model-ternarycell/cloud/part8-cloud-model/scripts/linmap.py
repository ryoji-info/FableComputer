# -*- coding: utf-8 -*-
"""linmap.py: small-wave (linear) answer of Part VII's final arm for separate inner and outer S-gate levels.
Uses the package's own linear design program (fable-model-mirrorarm/model3/design/lin2.py, class Lin, numpy only), unchanged.
torch is only imported by the package's core.py for its time-domain run, which is not used here: it is stubbed.
Usage: python3 linmap.py <path to model3/design> [out.json]
One program, linear, wall read, 353 K rest state, no noise.  Not the two codes; not the strong clock."""
import json
import math
import sys
from unittest.mock import MagicMock

sys.modules["torch"] = MagicMock()
pkg = sys.argv[1]
sys.path.insert(0, pkg)
import numpy as np            # noqa
from core import arm          # noqa
from lin2 import Lin          # noqa
import par                    # noqa

TAUS = {0.85: 3.4359, 0.40: 1.6169}
NOM = {0.85: 0.185, 0.40: 0.255}
A85 = dict(len_=(240.0, 60.0, 85.0), lc=160.0, gc=0.5279)


def row(si, so, A, sol=None, sor=None):
    r = arm(A=A, Si=(si, si), So=(so, so), **A85)
    r = dict(r, Si=float(si), SoL=float(so if sol is None else sol), SoR=float(so if sor is None else sor))
    return r


def answer(si, so, ps, N=200, **kw):
    L = Lin(row(si, so, NOM[ps], **kw), N, tau=TAUS[ps])
    return complex(L.answer(np.array([1j * par.W0]))[0])


def free(si, so, ps, N=200):
    L = Lin(row(si, so, NOM[ps]), N, tau=TAUS[ps])
    s = L.free()
    return s.imag / (2 * math.pi) / par.F0, s.real      # THz, decay per model time


if __name__ == "__main__":
    out = {}
    for ps in (0.85, 0.40):
        p0, p1 = answer(-0.20, 1.00, ps), answer(1.00, 0.20, ps)
        d = p1 - p0
        ax = d / abs(d)
        print("tau %.2f ps, clock %.3f, linear: bit 0 %.4f at %.1f deg, bit 1 %.4f at %.1f deg, |difference| %.4f, axis %.1f deg" % (
            ps, NOM[ps], abs(p0), math.degrees(np.angle(p0)), abs(p1), math.degrees(np.angle(p1)), abs(d), math.degrees(np.angle(d))))
        for (si, so) in ((-0.20, 1.00), (1.00, 0.20), (-0.20, 0.20), (1.00, 1.00)):
            f, g = free(si, so, ps)
            print("   free odd wave, inner %.2f outer %.2f: %.3f THz, rate %.3f" % (si, so, f, g))
        sis = np.round(np.arange(-0.40, 1.01, 0.10), 2)
        sos = np.round(np.arange(-0.40, 1.01, 0.10), 2)
        Y = np.array([[answer(si, so, ps) for so in sos] for si in sis])
        out[str(ps)] = dict(Si=sis.tolist(), So=sos.tolist(), re=Y.real.tolist(), im=Y.imag.tolist(), bit0=[p0.real, p0.imag], bit1=[p1.real, p1.imag])
        print("   projection on the axis of the two bits, in units of half their distance (rows: inner level; columns: outer level)")
        mid = 0.5 * (p0 + p1)
        U = ((Y - mid) * np.conj(ax)).real / (abs(d) / 2)
        V = ((Y - mid) * np.conj(ax)).imag / (abs(d) / 2)
        print("        " + " ".join("%6.2f" % v for v in sos))
        for i, si in enumerate(sis):
            print("  %5.2f " % si + " ".join("%6.2f" % v for v in U[i]))
        print("   part across the axis, same units")
        for i, si in enumerate(sis):
            print("  %5.2f " % si + " ".join("%6.2f" % v for v in V[i]))
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], "w"))
