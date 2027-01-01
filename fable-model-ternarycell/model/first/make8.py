# -*- coding: utf-8 -*-
"""Makes cell8.py and sim8.py from round 3's cell4.py and sim4.py of Part VII (read only) by named replacements; every old text must be found exactly once.  Written 27 December 2026.
New in Part VIII (PLAN8, 1.1): the clock factor g of a slot (row key g, Job.GF, Job.slot_of); nothing else of the model changes.
usage: make8.py"""
import hashlib
import os

HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.normpath(os.path.join(HERE, "..", "..", "..", "part7", "model3", "first"))

CELL = [
    ('"""Part VII, model work, round 3, lane A (Part VI\'s first code): the set-up.  Made by make4.py from round 2\'s cell3.py on 24 December 2026.  Used by sim4.py (processor) and card4.py (graphics processor).',
     '"""Part VIII, model work, round 1, first code: the set-up.  Made by make8.py from cell4.py of Part VII\'s round 3 on 27 December 2026.  Used by sim8.py (reference) and fast8.py (fast), both on the processor.\n'
     'New in Part VIII: the clock factor of a slot (row key g: one real number per slot; the fast voltages of slot k are g[k] times the nominal ones; None = 1 in every slot).  With g = None everything is as in round 3.\nRound 3\'s head:'),
    ('ROW = dict(form="V", fast={}, lv0={}, lv1={}, bits=None, lam=None,', 'ROW = dict(form="V", fast={}, lv0={}, lv1={}, bits=None, lam=None, g=None,'),
    ('        # side contact, noise\n',
     '        # clock factor of every slot (PLAN8, 1.1)\n'
     '        self.GF = np.ones((B, nslots))\n'
     '        for b, r in enumerate(rows):\n'
     '            if r["g"] is not None:\n'
     '                v = np.array(r["g"], float); assert v.shape == (nslots,) and np.isfinite(v).all(); self.GF[b] = v\n'
     '        # side contact, noise\n'),
    ('    def switch(self, tl):\n',
     '    def slot_of(self, n0, nt):\n'
     '        """index of the slot (0 ... nslots - 1) in which the time levels n0 ... n0 + nt - 1 lie; the window is closed at every change of slot and outside the slots"""\n'
     '        return np.clip(np.floor(((n0 + np.arange(nt)) * self.dt - self.Tset) / SLOT), 0, self.nslots - 1).astype(int)\n\n'
     '    def switch(self, tl):\n'),
    ('        mK = m * K; V = np.einsum("bk,rsk->brs", job.RV[:, :, k], c) * np.where(job.formV[:, None], 1.0, mK)[:, None]\n',
     '        mK = m * K; V = np.einsum("bk,rsk->brs", job.RV[:, :, k], c) * np.where(job.formV[:, None], 1.0, mK)[:, None] * (job.GF if job.slot_shape else job.GF[:, :1])[:, None]\n'),
]
SIM = [
    ('"""The step of Part VI\'s first code (MacCormack) for the laws M and G, on the processor (numpy, all rows at once).  Made by make4.py from round 2\'s sim3.py on 24 December 2026: new are the strip read and the stop after a chunk (after).',
     '"""The step of Part VI\'s first code (MacCormack) for the laws M and G, on the processor (numpy, all rows at once).  Made by make8.py from sim4.py of Part VII\'s round 3 on 27 December 2026: new is the clock factor of a slot (Job.GF).\nThis is the reference for fast8.py.  Round 3\'s head:'),
    ('import cell4 as M\nfrom cell4 import NU0, TEE, VF, VF2, ZU', 'import cell8 as M\nfrom cell8 import NU0, TEE, VF, VF2, ZU'),
    ('    def profile(self, k, w, T):\n', '    def profile(self, k, w, T, s):\n'),
    ('V = np.einsum("bkx,k->bx", j.RV, T); p["V"]', 'V = np.einsum("bkx,k->bx", j.RV, T) * j.GF[:, s][:, None]; p["V"]'),
    ('T, k, w = j.tables(n0, nt + 1); rec =', 'T, k, w = j.tables(n0, nt + 1); sl = j.slot_of(n0, nt + 1); rec ='),
    ('p0 = self.profile(k[0], w[0], T[0])\n', 'p0 = self.profile(k[0], w[0], T[0], sl[0])\n'),
    ('p1 = self.profile(k[i + 1], w[i + 1], T[i + 1]); self.step(p0, p1); p0 = p1', 'p1 = self.profile(k[i + 1], w[i + 1], T[i + 1], sl[i + 1]); self.step(p0, p1); p0 = p1'),
]

if __name__ == "__main__":
    for old, new, rep in (("cell4.py", "cell8.py", CELL), ("sim4.py", "sim8.py", SIM)):
        raw = open(os.path.join(OLD, old), "rb").read(); t = raw.decode("utf-8").replace("\r\n", "\n")
        for a, b in rep:
            assert t.count(a) == 1, (old, t.count(a), a[:80]); t = t.replace(a, b)
        f = os.path.join(HERE, new); open(f, "w", encoding="utf-8", newline="\n").write(t)
        print(old, "sha256", hashlib.sha256(raw).hexdigest(), "->", new, "sha256", hashlib.sha256(open(f, "rb").read()).hexdigest(), "replacements", len(rep))
