# compile only, no card: with every new thing switched off the kernel's machine code is round 2's; the kernel with the strip compiles
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); OLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "model2", "second")
sys.path.insert(0, UP); sys.path.insert(1, OLD)
import numpy as np
import cell3 as C3, cell3_gpu as G3, cell4 as C4, cell4_gpu as G4
import arms4 as A
r = A.spec("A85", [0, 1, 0], 0.85, 0.185, scale=1, seed=5)
a = []
for C, G in ((C3, G3), (C4, G4)):
    g = C.mirror(518, A.LENGTHS); row = C.row(A.levels(r["lam"]), [("TL", 1, -0.185), ("TR", 1, 0.185)], "V", law="G", tau=3.4359, gc=0.5279, lc=160.0, W=0.686, seed=5); tb = C.Tables(g, [row]); p, M, nwa, sh = G.layout(tb)
    d = G.defines(g, tb, p, M, nwa); t = time.time(); img = G.compile_(d, regs=G.registers(M)); a.append(img); print(G.__name__, "blocks per row", p, "cells", M, "shared bytes", sh, "machine code %d bytes, %.1f s" % (len(img), time.time() - t), {k: v for k, v in d.items() if k in ("NOUT", "NSTRIP", "E", "NB", "NG")}, flush=True)
print("machine code of round 2 and of round 3 (no strip) identical:", a[0] == a[1], "differing bytes:", sum(x != y for x, y in zip(*a)), len(a[0]) - len(a[1]))
if a[0] != a[1]:
    d = [i for i, (x, y) in enumerate(zip(*a)) if x != y]; print("first differences at", d[:20], a[0][max(0, d[0] - 40):d[0] + 60], a[1][max(0, d[0] - 40):d[0] + 60])
for t_ in (1, 2):
    g = A.geometry("A85S", t_); r = A.spec("A85S", [0, .3, 1], 0.85, 0.26, width=1.2088, scale=1, seed=5); tb = C4.Tables(g, [A.model_row(r)]); p, M, nwa, sh = G4.layout(tb); t = time.time(); img = G4.compile_(G4.defines(g, tb, p, M, nwa), regs=G4.registers(M)); print("A85S", g.n, "cells, strip cells", g.nstrip, "weights sum", g.ws.sum(), "first, last", g.ws[0], g.ws[-1], "blocks", p, "machine code %d bytes, %.1f s" % (len(img), time.time() - t))
    print("  clock window of TR at the last cells", g.W["TR"][-1], g.W["TR"][-g.nstrip], "max in the strip; at -70 nm:", np.interp(385 - 70, g.x * C4.LU, g.W["TR"]), "W_um", r["W_um_noise"], "g_c", r["g_c"])
