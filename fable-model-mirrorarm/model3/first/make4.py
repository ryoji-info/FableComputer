# -*- coding: utf-8 -*-
"""Makes cell4.py, sim4.py, card4.py and lin4.py from round 2's cell3.py, sim3.py, card3.py and lin3.py (..\\..\\model2\\first, read only).  Written 24 December 2026.
Every difference between the two rounds stands here as a pair (old text, new text); each old text must occur exactly once.  What is new (plan 3, sections 1.2 to 1.4):
  levels between the bits   row key `lam`: one level lambda (0 ... 1) per slot in place of `bits`; every electrode at lv0 + lambda (lv1 - lv0)
  another width             nothing new in the step: row keys `W` (width in um: every random term has the factor sqrt(1/W)) and `gc`; arms4.py sets both
  the strip read            Cell(..., strip=60, slit=10): the clock's profiles TL and TR end strip + slit before the ends of the arm; two more columns in the records: mean of h - h_s over the last 60 nm at each end; reads S, Sr, Sl
  a stop at the read end    run(..., after=f): f(n, R) is called after every chunk with the number of steps done and the reader; if it changes job.LV and returns True, the changed levels are used from there on
usage: make4.py          writes the four files (only if they are not there or are the same)"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.normpath(os.path.join(HERE, "..", "..", "model2", "first"))

CELL = [
    ('"""Part VII, model work, round 2, lane A (Part VI\'s first code): the set-up.  Written 24 December 2026.  Used by sim3.py (processor) and card3.py (graphics processor).\n',
     '"""Part VII, model work, round 3, lane A (Part VI\'s first code): the set-up.  Made by make4.py from round 2\'s cell3.py on 24 December 2026.  Used by sim4.py (processor) and card4.py (graphics processor).\n'
     'New in round 3: levels between the bits (row key lam), the clock that ends before the end of the arm and the strip read (Cell: strip, slit in nm; reads S, Sr, Sl of finish).  With strip = 0 and lam = None everything is as in round 2.\n'),
    ('stack=(5.0, 5.0, 5.0), N=None, edge=10.0):', 'stack=(5.0, 5.0, 5.0), N=None, edge=10.0, strip=0.0, slit=0.0):'),
    ('        one = sum(self.lengths)\n', '        one = sum(self.lengths); self.strip, self.slit = float(strip), float(slit); assert self.mirror or not strip\n'),
    ('            self.gates = ("Si", "SoL", "SoR", "T")                   # the four profiles of the slow levels\n',
     '            self.gates = ("Si", "SoL", "SoR", "T")                   # the four profiles of the slow levels\n'
     '            if self.strip > 0:                                       # plan 3, 1.4: the clock on each half ends strip + slit before the end of the arm (same 10-nm edge); K and the levels are unchanged\n'
     '                xe = one - self.strip - self.slit; self.W["TR"] = up(0.0) - up(xe); self.W["TL"] = dn(0.0) - dn(-xe)\n'),
    ('        self.rT = 1 + (self.tG / self.tS - 1) * self.f\n',
     '        self.rT = 1 + (self.tG / self.tS - 1) * self.f\n'
     '        self.sw = self.strip_weights()                               # weights of the nodes 0, 1, 2 ... counted from an end, for the mean over the strip\n'),
    ('    @staticmethod\n    def K1(hs, g, c):',
     '    def strip_weights(self):\n'
     '        """mean over the last `strip` nm of a function that is straight between the nodes: weights of the nodes counted from the end, sum 1"""\n'
     '        if self.strip <= 0:\n'
     '            return np.zeros(0)\n'
     '        s = self.strip / (self.dx * LU); n = int(math.floor(s + 1e-9)); r = max(s - n, 0.0); w = np.zeros(n + 2); w[:n] += 0.5; w[1:n + 1] += 0.5; w[n] += r - r * r / 2; w[n + 1] += r * r / 2\n'
     '        return w / s\n\n'
     '    @staticmethod\n    def K1(hs, g, c):'),
    ('ROW = dict(form="V", fast={}, lv0={}, lv1={}, bits=None, tau', 'ROW = dict(form="V", fast={}, lv0={}, lv1={}, bits=None, lam=None, tau'),
    ('        self.cell, self.law, self.npp,', '        self.NY = 7 if cell.strip > 0 else 5                          # columns of a record: V right, V left, y right, y left, h at the centre; with a strip its two means\n        self.cell, self.law, self.npp,'),
    ('            for e, n, a, ph in voltages(r["fast"]):\n', '            for e, n, a, ph in voltages(r["fast"]):\n                assert not (g.strip > 0 and e == "T"), "with a strip the clock acts on TL and TR"\n'),
    ('        for b, r in enumerate(rows):\n            bits = np.array(',
     '        for b, r in enumerate(rows):\n'
     '            if r["lam"] is not None:                                  # plan 3, 1.3: a level lambda per slot; lambda 0 and 1 give the bits\' levels to the last digit\n'
     '                lam = np.array(r["lam"], float); assert lam.shape == (nslots,) and (lam >= 0).all() and (lam <= 1).all()\n'
     '                for f, lv in ((1 - lam, r["lv0"]), (lam, r["lv1"])):\n'
     '                    for e, a in lv.items():\n'
     '                        for i in ((1, 2) if e == "So" and g.mirror else (g.gates.index(e),)):\n'
     '                            self.LV[b, :, i] += f * a\n'
     '                continue\n'
     '            bits = np.array('),
    ('    return out if job.slot_shape else {k: v[:, :, 0] for k, v in out.items()}\n',
     '    if job.NY == 7:                                                   # the strip read: phasor of the mean of h - h_s over the last 60 nm of each end; S = odd part\n'
     '        out["Sr"], out["Sl"] = A[..., 5], A[..., 6]; out["S"], out["SE"] = (out["Sr"] - out["Sl"]) / 2, (out["Sr"] + out["Sl"]) / 2\n'
     '    return out if job.slot_shape else {k: v[:, :, 0] for k, v in out.items()}\n'),
]

SIM = [
    ('"""The step of Part VI\'s first code (MacCormack) for the laws M and G, on the processor (numpy, all rows at once).  Written 24 December 2026.\nIt is the reference for card3.py',
     '"""The step of Part VI\'s first code (MacCormack) for the laws M and G, on the processor (numpy, all rows at once).  Made by make4.py from round 2\'s sim3.py on 24 December 2026: new are the strip read and the stop after a chunk (after).\nIt is the reference for card4.py'),
    ('import cell3 as M\nfrom cell3 import', 'import cell4 as M\nfrom cell4 import'),
    ('    def go(self, nsteps=None, readers=(), keep=False, chunk=800):', '    def go(self, nsteps=None, readers=(), keep=False, chunk=800, after=None):'),
    ('rec = np.zeros(((nt + j.dec - 1) // j.dec, j.B, 5)); p0', 'rec = np.zeros(((nt + j.dec - 1) // j.dec, j.B, j.NY)); p0'),
    ('                        rec[i // j.dec, :, 4] = self.h[:, jc]\n',
     '                        rec[i // j.dec, :, 4] = self.h[:, jc]\n'
     '                        if j.NY == 7:                                 # mean of h - h_s over the strip at each end\n'
     '                            d = self.h - p0["hs"]; nw = len(c.sw); rec[i // j.dec, :, 5] = d[:, ::-1][:, :nw] @ c.sw; rec[i // j.dec, :, 6] = d[:, :nw] @ c.sw\n'),
    ('                done += nt\n        self.seconds', '                done += nt\n                if after is not None and after(self.n, readers[0]):    # the levels in job.LV were changed\n                    self._key = None\n        self.seconds'),
    ('def run(job, keep=False, nsteps=None, state=None, n0=0):\n    s = Sim(job, state, n0); R, R2 = M.Reader(job.reads, shape=(job.B, 5)), M.Reader(job.reads, 2 * M.W0, (job.B, 5)); s.go(nsteps, (R, R2), keep)\n',
     'def run(job, keep=False, nsteps=None, state=None, n0=0, after=None):\n    s = Sim(job, state, n0); R, R2 = M.Reader(job.reads, shape=(job.B, job.NY)), M.Reader(job.reads, 2 * M.W0, (job.B, job.NY)); s.go(nsteps, (R, R2), keep, after=after)\n'),
]

CARD = [
    ('"""The step of sim3.py as one program for the graphics processor: laws M and G.  Written 24 December 2026 from round 1\'s card2.py (',
     '"""The step of sim4.py as one program for the graphics processor: laws M and G.  Made by make4.py from round 2\'s card3.py on 24 December 2026: new are the strip read (STRIP, NW, NY) and the stop after a chunk (after).  Round 2\'s head: ('),
    ('Same equations, same order of the two stages, same random numbers as sim3.py (test T7).', 'Same equations, same order of the two stages, same random numbers as sim4.py (tests T7 and TC5).'),
    ('run(job, ...) returns the dict of sim3.run.\n', 'run(job, ...) returns the dict of sim4.run.\n'),
    ('import cell3 as M\nfrom cell3 import', 'import cell4 as M\nfrom cell4 import'),
    ('  __shared__ double sm[(DRIFT ? 10 : 8) * NN];\n', '  __shared__ double sm[(DRIFT ? 10 : STRIP ? 9 : 8) * NN];\n  double *sd = sm + (STRIP ? 8 : 0) * NN;                    // h - h_s of the nodes, for the mean over the strip (no drift in a cell with a strip)\n'),
    ('double* y = Y + 5 * ((size_t)b * NREC + i / DEC); const double e = mK * (h - hs) - V;', 'double* y = Y + NY * ((size_t)b * NREC + i / DEC); const double e = mK * (h - hs) - V;'),
    ('if (j == JC) y[4] = h; }\n    __syncthreads();\n',
     'if (j == JC) y[4] = h; }\n    if (STRIP && (i % DEC) == 0) sd[j] = h - hs;\n    __syncthreads();\n'
     '    if (STRIP && (i % DEC) == 0 && (last || j == 0)) { double s = 0; for (int k = 0; k < NW; k++) s += GW[NX + 1 + k] * sd[last ? NN - 1 - k : k]; Y[NY * ((size_t)b * NREC + i / DEC) + (last ? 5 : 6)] = s; }\n'),
    ('b"steps3.cu"', 'b"steps4.cu"'),
    ('CARRY=int(job.carry), HARM=int(job.harm),', 'CARRY=int(job.carry), NY=job.NY, STRIP=int(job.NY == 7), NW=len(g.sw), HARM=int(job.harm),'),
    ('def run(job, keep=False, nsteps=None, chunk=800, state=None, n0=0, log=None, two=True):', 'def run(job, keep=False, nsteps=None, chunk=800, state=None, n0=0, log=None, two=True, after=None):'),
    ('GW = dev(job.gw)\n', 'GW = dev(np.concatenate([job.gw, g.sw])); assert not (job.NY == 7 and job.J.any())\n'),
    ('Y = torch.zeros((B, nr, 5), dtype', 'Y = torch.zeros((B, nr, job.NY), dtype'),
    ('R, R2 = M.Reader(job.reads, shape=(B, 5)), M.Reader(job.reads, 2 * M.W0, (B, 5)); nsteps', 'R, R2 = M.Reader(job.reads, shape=(B, job.NY)), M.Reader(job.reads, 2 * M.W0, (B, job.NY)); nsteps'),
    ('        done += nt\n        if log', '        done += nt\n        if after is not None and after(n0 + done, R):                 # the levels in job.LV were changed\n            LV = dev(job.LV)\n        if log'),
]

LIN = [
    ('"""Linear cell at rest (both laws are the same there), own program:', '"""Made by make4.py from round 2\'s lin3.py on 24 December 2026: new are the strip read (density and rms with read="strip") and the answer to a weak clock (answer).\nLinear cell at rest (both laws are the same there), own program:'),
    ('usage: lin3.py   writes lin3.json"""', 'Module only; the numbers of round 2 (lin3.json) come out of tests4.py lin."""'),
    ('import cell3 as M\nfrom cell3 import', 'import cell4 as M\nfrom cell4 import'),
    ('N=2 * n, edge=cell.edge)          # its nodes', 'N=2 * n, edge=cell.edge, strip=cell.strip, slit=cell.slit); self.c, self.tauv = c, tau          # its nodes'),
    ('self.mK, self.mc, self.hc, self.ip, self.ih, self.iq, self.faces = mK, mc, hc, ip, ih, iq, faces\n',
     'self.mK, self.mc, self.hc, self.ip, self.ih, self.iq, self.faces = mK, mc, hc, ip, ih, iq, faces\n'
     '        self.Gm, self.af, self.f = Gm, a, f                           # for the answer to a voltage\n'
     '        self.over = np.clip((np.abs(c.x[1::2]) + dx / 2 - (c.L - c.strip / M.LU)) / dx, 0, 1) if c.strip > 0 else None          # share of each cell under a strip\n\n'
     '    def out(self, s, read="wall"):\n'
     '        """the read as a row vector on the state (dh in the cells, q on the faces, P in the cells), without the part of the voltage"""\n'
     '        c = np.zeros(self.tot, complex)\n'
     '        if read == "strip":                                           # mean of h - h_s over the last 60 nm, odd part of the two ends\n'
     '            w = self.over * np.where(self.c.x[1::2] > 0, 0.5, -0.5) * self.dx / (self.c.strip / M.LU); c[self.ih] = w\n'
     '            return c\n'
     '        for e, g in self.ends:\n'
     '            b = self.mc[e] / self.hc[e]; den = self.mK[e] + b * M.nuh(s) * s; c[e] += g * self.mK[e] / den; c[self.ip[e]] -= g * b / den\n'
     '        return c\n\n'
     '    def answer(self, fast, read="wall", f=F0):\n'
     '        """phasor of the read (y = Im(Z exp(i w t))) under a steady weak clock: fast {electrode: a}, form V"""\n'
     '        s = 2j * math.pi * f; V = sum(a * self.c.W[e][1::2] * self.c.share(e)[1::2] * self.c.KS1 for e, a in fast.items()); b = np.zeros(self.tot, complex)\n'
     '        b[self.ih] = self.Gm * V; b[self.iq[self.f]] = self.af * (V[self.f] - V[self.f - 1]); x = splu((s * sp.identity(self.tot, format="csc") - self.A).tocsc()).solve(b); y = self.out(s, read) @ x\n'
     '        if read == "wall":                                            # the voltage at the wall: V(t) = m K dh - V - (m/h_s) P and a = V/(m K) in the read of plan 2, 1.5\n'
     '            for e, g in self.ends:\n'
     '                k = self.mc[e] / self.hc[e] * M.nuh(s) * s; y -= g * V[e] * (1 + k / self.mK[e]) / (self.mK[e] + k)\n'
     '        return complex(y)\n'),
    ('    def density(self, freqs):\n', '    def density(self, freqs, read="wall"):\n'),
    ('            s = 2j * math.pi * fr; c = np.zeros(self.tot, complex)\n            for e, g in self.ends:\n                b = self.mc[e] / self.hc[e]; den = self.mK[e] + b * M.nuh(s) * s; c[e] += g * self.mK[e] / den; c[self.ip[e]] -= g * b / den\n',
     '            s = 2j * math.pi * fr; c = self.out(s, read)\n'),
    ('    def rms(self, X=40.0, W=1.0):\n', '    def rms(self, X=40.0, W=1.0, read="wall"):\n'),
    ('S = self.density(x * F0)\n', 'S = self.density(x * F0, read)\n'),
]


def make(name, new, pairs, cut=None):
    s = open(os.path.join(OLD, name), encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n"); h = hashlib.sha256(open(os.path.join(OLD, name), "rb").read()).hexdigest()
    if cut:
        i = s.index(cut); s = s[:i].rstrip("\n") + "\n"
    for a, b in pairs:
        n = s.count(a); assert n == 1, (name, n, a[:120]); s = s.replace(a, b)
    f = os.path.join(HERE, new); t = s.encode("utf-8")
    if os.path.exists(f):
        assert open(f, "rb").read() == t, new + " is there with another text"
    else:
        open(f, "wb").write(t)
    print("%s (sha256 %s, line ends %s) -> %s: %d places changed, sha256 %s" % (name, h[:16], "CRLF" if crlf else "LF", new, len(pairs), hashlib.sha256(t).hexdigest()[:16]))


if __name__ == "__main__":
    make("cell3.py", "cell4.py", CELL)
    make("sim3.py", "sim4.py", SIM)
    make("card3.py", "card4.py", CARD)
    make("lin3.py", "lin4.py", LIN, cut='if __name__ == "__main__":')
