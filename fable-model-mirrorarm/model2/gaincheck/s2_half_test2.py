# -*- coding: utf-8 -*-
"""test of s2_half.py against fd2.py with and without the filter (second sitting)"""
from s2_half import *
from fd2 import FD
from tdg2 import A_B, BEST, DR_BEST, RUN_B, driven
N = 60
cells = [scaled(BEST_D, 1.0), scaled(RUN_B_, 1.0)]
rows = [driven(BEST, DR_BEST, 1.0), driven(RUN_B, (("So", 2, A_B, 0.0),), 1.0)]
env = {"cw": lambda t: 1.0 if t >= 4 else 0.5 * (1 - math.cos(math.pi * max(t, 0) / 4))}


class FD_(FD):
    """fd2 with the exact mirror image of the momentum at the walls in the filter"""

    def step1(self):
        f, self.filt = self.filt, 0.0
        super().step1()
        self.filt = f
        if f:
            y, z1 = self.y, np.zeros((1, self.B))
            y[0] = y[0] - f * self.d4(y[0], 1)
            q = np.concatenate([z1, y[1], z1])
            g = np.concatenate([-q[2:0:-1], q, -q[-2:-4:-1]])
            y[1] = y[1] - f * (g[:-4] - 4 * g[1:-3] + 6 * g[2:-2] - 4 * g[3:-1] + g[4:])[1:-1]


for name, cl, filt in (("no filter", FD, 0.0), ("filter 0.004, fd2 as it is", FD, 0.004), ("filter 0.004, exact mirror image", FD_, 0.004)):
    A = Half(cells, N=N, filt=filt, ty=np.float64, npp=480)
    F = cl(rows, N=N, cplx=True, filt=filt, envs=env)
    F.npp, F.dt = 480, T0 / 480
    F.y[0] = F.y[0] + 1e-30j * np.concatenate([-A.o[0][::-1], A.o[0]])
    F.y[1] = F.y[1] + 1e-30j * np.concatenate([A.o[1][:0:-1], A.o[1]])
    for i in range(3 * 480):
        A.step1(), F.step1()
    e = [np.abs(A.y[0] - F.y[0].real[N:]).max(), np.abs(A.y[1] - F.y[1].real[N:]).max(), (np.abs(A.o[0] - F.y[0].imag[N:] / 1e-30).max(0) / np.abs(A.o[0]).max(0)).max(), (np.abs(A.o[1] - F.y[1].imag[N - 1:] / 1e-30).max(0) / np.abs(A.o[1]).max(0)).max()]
    print("%-34s after 3 periods: density %.1e, momentum %.1e, odd wave (relative) %.1e, %.1e" % ((name,) + tuple(e)), flush=True)
c = np.repeat([scaled(BEST_D, 1.0)], 96, 0)
tic = time.time()
r = evaluate(c, N=48, nset=14, nmes=6)
print("96 cells, N 48, 14 + 6 periods, two threads: %.1f s; rate %.4f (with 22 + 10 periods -0.0034)" % (time.time() - tic, r["rate"][0]))