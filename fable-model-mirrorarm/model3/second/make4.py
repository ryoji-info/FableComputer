# -*- coding: utf-8 -*-
"""Makes cell4.py, cell4_gpu.py and lin4.py from round 2's cell3.py, cell3_gpu.py and lin3.py (read only): every change of round 3 to the model's code is one replacement below, and each old text must occur
exactly once.  So this file is the complete list of what differs from round 2.  With no strip (strip = 0) the kernel's text after the preprocessor is that of round 2.

usage: python -B -X utf8 make4.py          writes the three modules into this folder and prints their SHA-256"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "model2", "second")
SHA = {"cell3.py": "09d138cf1f68f741bac923105ed594a3a12466bb994d254cbb04d886058c50ea", "cell3_gpu.py": "07432027f46a8f4abe096d0969d746bad89dfde0de2da635d9f50cc28902bbcb", "lin3.py": "6e9f1dadf2be988d705d855012da14c11f6c31db0758391274139aa581b87ad6"}

CELL = [
    ('"""Part VI\'s second code for Part VII, model work, round 2 (lane B, stage A).  Array version (PyTorch); the long runs use the same scheme as one kernel (cell3_gpu.py).\n',
     '"""ROUND 3 (made from round 2\'s cell3.py by make4.py, which lists every change): the strip read and the shortened clock of PLAN3.md, 1.4.  mirror(n, st, strip=60, slit=10) is the arm A85S for A85\'s lengths:\n'
     'K, rest state and S gates unchanged; TL and TR end strip + slit before the ends of the arm (10-nm edge); records sr, sl = mean of h - h_s over the last `strip` nm at the right and at the left end;\n'
     'read "strip" in phasor() and reads() = the phasor of that mean, with no term for the clock; records ium, ilow = number of the cell with the largest speed and with the lowest density of the block\n'
     '(place(o, geo): where and when a row has them).  Everything else is round 2\'s text:\n\n'
     'Part VI\'s second code for Part VII, model work, round 2 (lane B, stage A).  Array version (PyTorch); the long runs use the same scheme as one kernel (cell3_gpu.py).\n'),
    ('ncell, stack=(5.0, 5.0, 5.0), k_edge=10.0, name=""):', 'ncell, stack=(5.0, 5.0, 5.0), k_edge=10.0, name="", strip=0.0):'),
    ('        self.WLf = dict({g: self.Wf[g] for g in self.sgates}, **{"T*": np.ones(n + 1)})\n',
     '        self.WLf = dict({g: self.Wf[g] for g in self.sgates}, **{"T*": np.ones(n + 1)})\n'
     '        # round 3: strip over the last `strip` nm at each end; ws[k] = share of the k-th cell from the end in the mean over the strip (the last one counts with the part that lies under it)\n'
     '        self.strip = float(strip); c = self.strip / LU / self.dx; self.nstrip = int(math.ceil(c - 1e-9)); self.ws = np.clip(c - np.arange(self.nstrip), 0.0, 1.0) / c if self.nstrip else np.zeros(0); assert self.mirror or not self.nstrip\n'
     '\n'
     '    def names(self):\n'
     '        """the records of this cell: round 2\'s, and with a strip the two means over it and the cells of the largest speed and of the lowest density"""\n'
     '        return NAMES + (("sr", "sl", "ium", "ilow") if self.nstrip else ())\n'),
    ('def mirror(ncell=480, st=MAIN, **kw):\n    """two cells of the stretches st (inner side first) joined at x = 0"""\n    st = tuple(st); b0, b1, L = st[0], st[0] + st[1], sum(st)\n',
     'def mirror(ncell=480, st=MAIN, strip=0.0, slit=0.0, **kw):\n    """two cells of the stretches st (inner side first) joined at x = 0; strip, slit (nm): a read strip over each end, and the clock ends strip + slit before the end (round 3)"""\n'
     '    st = tuple(st); b0, b1, L = st[0], st[0] + st[1], sum(st); e = L - strip - slit if strip else None; kw = dict(kw, strip=strip)\n'),
    ('dict(TL=("top", None, 0.0), TR=("top", 0.0, None), Si=', 'dict(TL=("top", None if e is None else -e, 0.0), TR=("top", 0.0, e), Si='),
    ('                    import lin3\n                    memo[k] = lin3.steady(', '                    import lin4\n                    memo[k] = lin4.steady('),
    ('            self.Sm = T(A)\n', '            self.Sm = T(A)\n        self.ws = T(geo.ws); self.ium = self.ilow = torch.zeros(B, dtype=torch.int64, device=dev)\n'),
    ('        self.um = torch.maximum(self.um, Ux[:, 1:n + 1].abs().amax(1)); self.low = torch.minimum(self.low, h.amin(1))\n',
     '        if self.geo.nstrip:                                                 # round 3: where the extremes of the block are\n'
     '            v, i = Ux[:, 1:n + 1].abs().max(1); self.ium = torch.where(v > self.um, i, self.ium); v, i = h.min(1); self.ilow = torch.where(v < self.low, i, self.ilow)\n'
     '        self.um = torch.maximum(self.um, Ux[:, 1:n + 1].abs().amax(1)); self.low = torch.minimum(self.low, h.amin(1))\n'),
    ('self.Pf[:, i].clone()]\n        return y\n',
     'self.Pf[:, i].clone()]\n        if self.geo.nstrip:                                                 # round 3: mean of h - h_s over the strip at the right and at the left end\n'
     '            k = self.geo.nstrip; d = self.h - c["Hs"]; y += [(d[:, -k:].flip(1) * self.ws).sum(1), (d[:, :k] * self.ws).sum(1)]\n        return y\n'),
    ('np_ = BLK // PK; o = {k: np.zeros((nb, self.B)) for k in NAMES}; noise', 'np_ = BLK // PK; names = self.geo.names(); o = {k: np.zeros((nb, self.B)) for k in names}; noise'),
    ('self.low = torch.full_like(self.low, math.inf); Y = [0.0] * 6\n', 'self.low = torch.full_like(self.low, math.inf); Y = [0.0] * (8 if self.geo.nstrip else 6)\n'),
    ('            for k, v in zip(NAMES, (y[0], Y[0], y[1], Y[1], mid, self.h[:, -1], self.h[:, 0], self.um, self.low, self.h.sum(1) * self.geo.dx, Y[2], Y[3], Y[4], Y[5])):\n',
     '            for k, v in zip(names, [y[0], Y[0], y[1], Y[1], mid, self.h[:, -1], self.h[:, 0], self.um, self.low, self.h.sum(1) * self.geo.dx] + Y[2:] + ([self.ium, self.ilow] if self.geo.nstrip else [])):\n'),
    ('def save(path, obj):\n',
     'def place(res, geo, tl=None):\n    """round 3, cells with a strip: per row (x in nm from the middle, time) of the largest speed and of the lowest density, over the blocks before the loss"""\n'
     '    tl = lost_at(res) if tl is None else tl; ok = res["t"][:, None] < tl[None]; out = []; B = np.arange(res["umax"].shape[1])\n'
     '    for v, i in ((np.where(ok, res["umax"], -1.0), "ium"), (-np.where(ok, res["low"], np.inf), "ilow")):\n'
     '        b = v.argmax(0); out.append((geo.x[res[i][b, B].astype(int)] * LU, res["t"][b]))\n    return out\n\n\ndef save(path, obj):\n'),
    ('    "part6"  Part VI\'s y: density of the last cell minus h_ref, one sample per 32 steps;   "cell": the same from the means"""\n',
     '    "part6"  Part VI\'s y: density of the last cell minus h_ref, one sample per 32 steps;   "cell": the same from the means\n    "strip"  round 3 (PLAN3.md, 1.4): the phasor of the mean of h - h_s over the strip"""\n'),
    ('        elif read == "cell":\n', '        elif read == "strip":\n            t, f = mean_time(res["t"], res["dt"], False, j); z = fit(t, res[("sr", "sl")[e]], t0, t1)[j - 1] / f\n        elif read == "cell":\n'),
]

GPU = [
    ('"""The scheme of cell3.py as one kernel', '"""ROUND 3: made from round 2\'s cell3_gpu.py by make4.py, which lists every change (the strip read, macro NSTRIP; with NSTRIP = 0 the kernel is round 2\'s).  Round 2\'s text:\nThe scheme of cell3.py as one kernel'),
    ('import cell3 as C\nfrom cell3 import BLK, NAMES, NU0, TEE, VF, Tables\n', 'import cell4 as C\nfrom cell4 import BLK, NU0, TEE, VF, Tables\n'),
    ('double* QQ, double* UF, double* OUT)\n{\n', 'double* QQ, double* UF, double* OUT\n#if NSTRIP\n    , const double* WS\n#endif\n    )\n{\n'),
    ('  int lp = -1, li = -1; double le = -2.0;\n', '  int lp = -1, li = -1; double le = -2.0;\n#if NSTRIP\n  double hsS = 0.0;                                                                              // round 3: mean of h_s over the strip\n#endif\n'),
    ('frf = 0.5*(AR(2)[f] + AR(2)[f+1]); const double hh = 0.5*(Hl + Hr);\n',
     'frf = 0.5*(AR(2)[f] + AR(2)[f+1]); const double hh = 0.5*(Hl + Hr);\n#if NSTRIP\n        if (wl || wr) { hsS = 0.0; for (int k = 0; k < NSTRIP; k++) hsS += WS[k]*AR(0)[wr ? M - k : 1 + k]; }\n#endif\n'),
    ('double um = 0.0, low = 1e300, Y = 0.0, y = 0.0, Am = 0.0, Bm = 0.0;\n', 'double um = 0.0, low = 1e300, Y = 0.0, y = 0.0, Am = 0.0, Bm = 0.0;\n#if NSTRIP\n    double Sm = 0.0;\n#endif\n'),
    ('Am += 0.25*(H + (wr ? RR*(Q - J) : -RR*Q) - rm); Bm += 0.25*P;\n',
     'Am += 0.25*(H + (wr ? RR*(Q - J) : -RR*Q) - rm); Bm += 0.25*P;\n#if NSTRIP\n        double sm = -hsS; for (int k = 0; k < NSTRIP; k++) sm += WS[k]*h_[wr ? M - k : 1 + k]; Sm += 0.25*sm;\n#endif\n'),
    ('    if (wl) { O[2] = y; O[3] = Y; O[6] = h_[1]; O[12] = Am; O[13] = Bm; }\n',
     '    if (wl) { O[2] = y; O[3] = Y; O[6] = h_[1]; O[12] = Am; O[13] = Bm; }\n#if NSTRIP\n    if (wr) O[14] = Sm; if (wl) O[15] = Sm;\n#endif\n'),
    (' O[7] = m1; O[8] = m2; O[9] = m4*DX; }\n    __syncthreads();\n    if (cell) PUBLISH\n    __syncthreads();\n',
     ' O[7] = m1; O[8] = m2; O[9] = m4*DX;\n#if NSTRIP\n      ps[0] = m1; ps[1] = m2;\n#endif\n    }\n    __syncthreads();\n#if NSTRIP\n'
     '    if (mine) { if (um == ps[0]) cc[0] = F; if (low == ps[1]) cc[1] = F; }                       // round 3: where the extremes are (mirrored cells do not use ps and cc)\n#endif\n'
     '    if (cell) PUBLISH\n    __syncthreads();\n#if NSTRIP\n    if (f == 0) { O[16] = cc[0]; O[17] = cc[1]; }\n    __syncthreads();\n#endif\n'),
    ('SCUT=tb.scut, NOUT=len(NAMES), DT=', 'SCUT=tb.scut, NOUT=len(geo.names()), NSTRIP=geo.nstrip, DT='),
    ('        self.image = compile_(', '        assert geo.nstrip <= self.M - HALO or self.parts == 1; self.image = compile_('),
    ('        self.par = [T(x) for x in (tb.L, tb.WG, tb.WGf, geo.f, geo.ff, tb.GP, tb.GV, tb.GPf, tb.GVf, tb.G, rp, tb.w)]\n',
     '        self.par = [T(x) for x in (tb.L, tb.WG, tb.WGf, geo.f, geo.ff, tb.GP, tb.GV, tb.GPf, tb.GVf, tb.G, rp, tb.w)]; self.WS = [T(geo.ws)] if geo.nstrip else []\n'),
    ('self.out = torch.zeros(nb, self.B * self.parts, len(NAMES), dtype', 'self.out = torch.zeros(nb, self.B * self.parts, len(self.geo.names()), dtype'),
    ('self.X[i], self.X[o], self.Q, self.uf, self.out]\n', 'self.X[i], self.X[o], self.Q, self.uf, self.out] + self.WS\n'),
    ('            return {k: x[:, :, i] for i, k in enumerate(NAMES)}\n', '            return {k: x[:, :, i] for i, k in enumerate(self.geo.names())}\n'),
    ('        for i, k in enumerate(NAMES):\n', '        for i, k in enumerate(self.geo.names()):\n'),
    ('p - 1 if k in ("yr", "yr_mean", "hr", "ar", "br") else 0, i]', 'p - 1 if k in ("yr", "yr_mean", "hr", "ar", "br", "sr") else 0, i]'),
    ('        x = x.reshape(len(x), B, p, -1); o = {}; ', '        x = x.reshape(len(x), B, p, -1); o = {}; pick = lambda i, w: np.take_along_axis(x[:, :, :, i], w[:, :, None], 2)[:, :, 0]; '),
    ('            o[k] = x[:, :, :, i].max(2) if k == "umax" else ', '            o[k] = pick(i, x[:, :, :, 7].argmax(2)) if k == "ium" else pick(i, x[:, :, :, 8].argmin(2)) if k == "ilow" else x[:, :, :, i].max(2) if k == "umax" else '),
]

LIN = [
    ('"""Linear answers of the code\'s own time step (cell3.py)', '"""ROUND 3: made from round 2\'s lin3.py by make4.py (uses cell4.py; the strip read added in read_rows, answer_strip and noise).  Round 2\'s text:\nLinear answers of the code\'s own time step (cell3.py)'),
    ('import cell3 as C\n', 'import cell4 as C\n'),
    ('        """row vector of the read at one end, for the time dependence exp(s t)"""\n',
     '        """row vector of the read at one end, for the time dependence exp(s t); strip = True: of the strip read (round 3)"""\n        if strip:\n            v = np.zeros(self.N, complex); k = self.geo.nstrip; assert k\n            v[np.arange(self.n - 1, self.n - 1 - k, -1) if right else np.arange(k)] = self.geo.ws; return v\n'),
    ('    def read_rows(self, right, s):\n', '    def read_rows(self, right, s, strip=False):\n'),
    ('    def noise(self, X=40.0):\n',
     '    def answer_strip(self, x=1.0, k=0):\n        """round 3: phasors of the strip read (right, left) per unit amplitude of the time function k = sin, at x times the carrier"""\n'
     '        z = np.exp(1j * C.W0 * x * self.dt); U = np.linalg.solve(z * np.eye(self.N) - self.A, self.bc[:, 2 * k] + self.bc[:, 2 * k + 1] * z ** 0.5); return tuple(self.read_rows(r, 0.0, True) @ U for r in (True, False))\n\n'
     '    def noise(self, X=40.0, strip=False):\n'),
    ('cs = np.stack([self.read_rows(True, s)] + ([self.read_rows(False, s)] if mir else []));', 'cs = np.stack([self.read_rows(True, s, strip)] + ([self.read_rows(False, s, strip)] if mir else []));'),
]


def make(old, new, edits):
    t = open(os.path.join(OLD, old), "rb").read(); assert hashlib.sha256(t).hexdigest() == SHA[old], old + " is not round 2's file"
    t = t.decode("utf-8").replace("\r\n", "\n")
    for i, (a, b) in enumerate(edits):
        assert t.count(a) == 1, "%s, change %d: the old text occurs %d times: %r" % (old, i, t.count(a), a[:90])
        t = t.replace(a, b)
    f = os.path.join(HERE, new); open(f, "w", encoding="utf-8", newline="\n").write(t); print("%s from %s, %d changes, SHA-256 %s" % (new, old, len(edits), hashlib.sha256(t.encode("utf-8")).hexdigest()))


if __name__ == "__main__":
    make("cell3.py", "cell4.py", CELL); make("cell3_gpu.py", "cell4_gpu.py", GPU); make("lin3.py", "lin4.py", LIN)
