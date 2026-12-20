# independent linear check of the S-gate model at J = 0, inviscid (BRIEF3 4.1/4.6, with the mass factor), frequency domain.
# Rest state h = h_s(x), q = 0. Linearised (time factor e^{-i w t}):  dq/dx = i w dh ;  d(m K dh)/dx = (m/h_s)(i w - 1/tau) dq
# clamp dh(0) = 1, drain dq(L) = 0; output dh(L) (complex, per unit clamp amplitude). usage: lin_j0.py cell s1 s2 [mass 1/0]
import sys, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'ha'))
import os; os.environ.setdefault('T2_CASE', '1thz')
import numpy as np
from scipy.integrate import solve_ivp
import ha_engine as E, g_engine as G


def resp(cell, s1, s2, mass=True, f=E.F0, tau=E.TAU, n=20001):
    L = E.cell_length(cell)
    w = 2 * math.pi * f
    x = np.linspace(0, L, n)
    K0, _ = E.profiles(cell, x)
    W1, W2 = G.sgate_shapes(cell, x)
    hs = 1 + s1 * W1 + s2 * W2
    g0 = G.g0_profile(cell, x)
    K = K0 * G.kfac(hs, g0)
    m = np.sqrt(hs) if mass else np.ones_like(hs)
    mK = m * K; c = (m / hs) * (1j * w - 1 / tau)
    fi = lambda xx, arr: np.interp(xx, x, arr.real) + 1j * np.interp(xx, x, arr.imag) if np.iscomplexobj(arr) else np.interp(xx, x, arr)

    def rhs(xx, y):   # y = [phi, dq]
        return [fi(xx, c) * y[1], 1j * w * y[0] / fi(xx, mK)]
    # boundary steps: K jumps (sharp) -> integrate stretch by stretch with max_step small; phi and dq continuous
    def shoot(y0):
        s = solve_ivp(rhs, (0, L), np.array(y0, complex), method='DOP853', rtol=1e-10, atol=1e-13, max_step=L / 2000)
        return s.y[:, -1]
    phi0 = mK[0] * 1.0
    ya = shoot([phi0, 0.0]); yb = shoot([0.0, 1.0])
    a = -ya[1] / yb[1]           # dq(L) = 0
    phiL = ya[0] + a * yb[0]
    return phiL / mK[-1]


if __name__ == '__main__':
    cell = sys.argv[1]; s1 = float(sys.argv[2]); s2 = float(sys.argv[3]); mass = (sys.argv[4] != '0') if len(sys.argv) > 4 else True
    z = resp(cell, s1, s2, mass)
    print(cell, s1, s2, 'mass', mass, '|dh(L)| per unit clamp', abs(z), 'arg (e^{-iwt}) deg', math.degrees(np.angle(z)))
