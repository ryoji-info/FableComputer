# -*- coding: utf-8 -*-
"""Second sitting: test of the 'head' option of half.py with the other program.
cell.py's source end, changed only in the density that it keeps:  m K (h0 - H0) = - chi u0^2/2,  u0 = q0/h0,  chi = head[0] while fluid enters (q0 > 0), head[1] while it leaves.  Everything else is Pair of mid.py / cell.py.
Both programs: rate of a small odd wave of the mirrored cell with the middle held through R ohm um; and half.py's odd part against the difference of two runs of cell.py is implied, because cell.py's odd wave is a real part of the state.
usage: s12_headcheck.py <m> <p,p,...>"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import half
import mid
from mid import *

torch.set_num_threads(2)


class HeadPair(Pair):
    def __init__(self, rows, *a, **k):
        super().__init__(rows, *a, **k)
        hd = np.array([r.get("head", (0.0, 0.0)) for r in rows], float)
        hd = np.concatenate([hd, hd])
        self.ci, self.co = torch.tensor(hd[:, 0]), torch.tensor(hd[:, 1])

    def source(self, h, q, P, t):
        h0, P0, H0 = Pair.source(self, h, q, P, t)
        chi = torch.where(q[0] > 0, self.ci, self.co)
        a = h0
        for _ in range(3):
            h0 = a - 0.5 * chi * (q[0] / h0) ** 2 / self.K0
        return h0, P0, H0


if __name__ == "__main__":
    m = int(sys.argv[1])
    P = [float(v) for v in sys.argv[2].split(",")]
    mid.Pair = HeadPair
    t, res = time.time(), []
    for st, ln in (((2, 2, 2), PART5), ((5, 5, 5), MAIN)):
        cases = [(R, hd, p) for R in (0.0, 20.0) for hd in ((0.0, 0.0), (0.25, 0.25), (1.0, 1.0), (1.0, 0.0)) for p in P]
        a = mid.grow_pair([dict(stack=st, len=ln, form="P", Rm=R, src="both", head=hd, dr=[("S1", 2, p, 0.0, "cw"), ("S2", 2, -p, 0.0, "cw")]) for R, hd, p in cases], m)
        b = half.rates([dict(stack=st, len=ln, form="P", hold=R, head=hd, dr=half.pump(p)) for R, hd, p in cases], m, nper=18, last=5)
        for i in range(0, len(cases), len(P)):
            print("%s R %2.0f head (in, out) %s: %s" % (st, cases[i][0], cases[i][1], "   ".join("p %.2f cell %+.4f (%.3f) half %+.4f (%.3f)%s" % (
                cases[j][2], a[j]["rate"], a[j]["urun"], b[j]["rate"], b[j]["urun"], " dead" if a[j]["dead"] or b[j]["dead"] else "") for j in range(i, i + len(P)))), flush=True)
        res += [dict(stack=st, R=c[0], head=c[1], p=c[2], cell=x, half=y) for c, x, y in zip(cases, a, b)]
        json.dump(res, open(os.path.join(HERE, "s12_headcheck_m%d.json" % m), "w"), indent=0)
    ok = [r for r in res if not (r["cell"]["dead"] or r["half"]["dead"])]
    print("largest difference of the two programs %.4f (%d rows) | %.0f s" % (max(abs(r["cell"]["rate"] - r["half"]["rate"]) for r in ok), len(ok), time.time() - t))
