# -*- coding: utf-8 -*-
"""Review, test 10: the long rows of the first code run through CSim.replay (blocks of 16 steps recorded once and played again).  The authors compared this path with the plain
loop for the new source end on held rows only (13 rows, no noise, no switched bits).  Here: rows with noise and switched bits, on the processor.  The recorded graph is replaced
by the function that it records (the text of replay() with the CUDA lines taken out), so the order of the steps, the indices of the tables, the blocks and the chunks are those
of the graph path.  What this cannot test: the graphics processor itself.   Short: settling time 10, two slots."""
import inspect, os, re, sys, textwrap, time
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review"); sys.path.insert(0, os.path.join(CON, "first"))
import torch
torch.set_num_threads(2)
import contact_first as F, g3_row, g2_row, g_lib as L, ha_engine as E

src = textwrap.dedent(inspect.getsource(F.CSim.replay))
a = src.index("    keep = [t.clone()"); b = src.index("    st = self._st\n    st[\"x\"][:nt + 1]")
cut = src[a:b]; assert "torch.cuda.CUDAGraph()" in cut and "torch.cuda" not in src[:a] + src[b:]          # only the recording is taken out
src = src[:a] + "    self._g = type('G', (), dict(replay=staticmethod(body)))()\n" + src[b:]
src = src.replace("\n    self._g = type", "\n        self._g = type", 1)
ns = dict(F.__dict__); exec(compile(src, "replay without the graphics processor", "exec"), ns)

NSL, Tset, LEV = 2, 10.0, (-0.20, 0.40)
C = [("N", 57.2, .32, .009305, (0, 1)), ("N", 57.2, .32, .01861, (1, 0)), ("D", 150, .32, .03338, (0, 1)), ("N", 0, .12, .0038, (1, 0)), ("D", 57.2, .20, .009305, (1, 0)), ("N", 200, .40, .0, (0, 1))]; B = len(C)
clk = np.array([c[2] for c in C]); LV = np.array([[LEV[x] for x in c[4]] for c in C]); nA = np.array([c[3] for c in C]); CPH = np.array([np.exp(1j * g2_row.tone_phases(300 + i)) for i in range(B)]).T
def sig(t):
    out = LV[:, 0][None] + g3_row.edge_w(t - Tset, 54.0, 6.0, "E6")[:, None] * (LV[:, 1] - LV[:, 0])[None]; return np.stack([out, 0 * out], -1)[:, :, None, :]
def gsw(t):
    w, _ = E.window(t - Tset, NSL); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = clk[None] * w[:, None] * np.sin(E.W0 * t)[:, None]; return g
inp = lambda t: ((np.exp(1j * 2 * np.pi * np.outer(t, g3_row.NF)) @ CPH).imag * (nA / 16.0)[None])[:, :, None]


class GSimCpu(F.CSim):
    replay = ns["replay"]


def go(cls, graph):
    s = cls(99, 400, ["G1"] * B, J=[0.05975 if c[0] == "D" else 0.0 for c in C], sig0=np.stack([LV[:, 0], 0 * LV[:, 0]], -1)[:, None, :], sig=sig, gsw=gsw, inp=inp, C=1, visc=True, dec=2, yref=True, R=[float(c[1]) for c in C], form="density", ends="wave", **L.mat([True] * B, B))
    s.graph = graph; t0 = time.time(); n = 16 * int(np.ceil((Tset + NSL * E.SLOT + 1.0) / s.dt / 16)); s.run(n); t, y = s.series()
    Z = np.array([[L.ph(t, y[:, :, 0], E.W0, Tset + j * E.SLOT + r, 1) for r in (38.864, 42.864, 46.864, 50.864, 54.864)] for j in range(NSL)])
    print("  %s: %d steps, blocks of %d, %.0f s" % ("graph path" if graph else "plain loop", s.n, s.block, time.time() - t0), flush=True); return t, y, Z, s.umax_np()[:, 0], s
a, b = go(F.CSim, False), go(GSimCpu, True)
print("first code, new source end, noise and switched bits: graph path against plain loop")
print("  same times %s; largest difference of the drain density %.1e, of a phasor %.1e, of the largest speed %.1e, of the last state %.1e" % (np.array_equal(a[0], b[0]), np.abs(a[1] - b[1]).max(), np.abs(a[2] - b[2]).max(), np.abs(a[3] - b[3]).max(), float((a[4].h - b[4].h).abs().max())))
print("  size of the drain waves:", np.abs(a[2][:, 1]).round(4).tolist())
