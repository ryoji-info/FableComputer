# one-off: adds the contact law to the copies in first2
import os; import difflib
F1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "first")
F2 = os.path.dirname(os.path.abspath(__file__))


def patch(name, subs):
    s = open(F1 + "\\" + name, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in s else "\n"
    s = old = s.replace("\r\n", "\n")
    for a, b, n in subs:
        assert s.count(a) == n, (name, s.count(a), a)
        s = s.replace(a, b)
    open(F2 + "\\" + name, "w", encoding="utf-8", newline="").write(s.replace("\n", nl))
    d = list(difflib.unified_diff(old.split("\n"), s.split("\n"), "first/" + name, "first2/" + name, lineterm="", n=0))
    print("\n".join(d)); print()


patch("contact_first.py", [
    ('''"""Part VI's first code (gain/code/ha/g_engine.py, class GSim) with a real contact at the source end.
''', '''"""Part VI's first code (gain/code/ha/g_engine.py, class GSim) with a real contact at the source end.
Copy of first/contact_first.py (23 December 2026, morning) for the second part of the contact test.  The only change: a contact whose resistance follows the
rest density under it, with any exponent, per row (LAW below).  Rows with law = 0 have the factor 1.0 exactly and stay bit for bit those of the morning.
''', 1),
    ('''R (per row)    resistance in ohm um, Z_s = R / 169.75
"""''', '''R (per row)    resistance in ohm um, Z_s = R / 169.75
law (per row)  LAW: Z_s(t) = R / 169.75 x h_s(0,t)^(-law), with h_s(0,t) the rest density of node 1 (1 + the level of the gate over it) at the same new time level from
               which K and m of node 1 are made.  So R belongs to the rest density 1, and when a level switches, Z_s moves with K and m.  0 = one R for both bits
"""''', 1),
    ('''SET = dict(ends="wave", R=0.0, form="density", graph=False, block=16)''', '''SET = dict(ends="wave", R=0.0, law=0.0, form="density", graph=False, block=16)''', 1),
    ('''def __init__(self, *a, R=None, form=None, ends=None, graph=None, block=None, **kw):''', '''def __init__(self, *a, R=None, law=None, form=None, ends=None, graph=None, block=None, **kw):''', 1),
    ('''        self.form = rows(SET["form"] if form is None else form, object)
''', '''        self.law = rows(SET["law"] if law is None else law, float)
        self.form = rows(SET["form"] if form is None else form, object)
''', 1),
    ('''        self.Zs = T(self.R / ZU)
''', '''        self.Zs = T(self.R / ZU)
        self.has_law = bool(self.law.any()); self.expo = T(-self.law)
''', 1),
    ('''    def close(self, hp, qp, Pp, H0, K, m):
        """(h, q, P) of node 1 from the provisional state and the conditions of the header; all of shape (B, 1)"""
''', '''    def contact(self, K, m, hs):
        """z = Z_s / (m K) of node 1 at one time level; hs the rest density of node 1 at this level (LAW of the header)"""
        return (self.Zs * hs ** self.expo if self.has_law else self.Zs) / (m * K)

    def close(self, hp, qp, Pp, H0, K, m, hs):
        """(h, q, P) of node 1 from the provisional state and the conditions of the header; all of shape (B, 1)"""
''', 1),
    ('''        z = self.Zs / (m * K)
''', '''        z = self.contact(K, m, hs)
''', 1),
    ('''self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1])''', '''self.close(hp, qp, Pp, clamp1, K1[..., 1], m1[..., 1], hs1[..., 1])''', 2),
    ('''        self.h[..., 1] = S0[2][..., 1] + x0 - self.Zs / (S0[3][..., 1] * S0[1][..., 1]) * (self.q[..., 1] - self.Jr)''',
     '''        self.h[..., 1] = S0[2][..., 1] + x0 - self.contact(S0[1][..., 1], S0[3][..., 1], S0[0][..., 1]) * (self.q[..., 1] - self.Jr)''', 1),
    ('''assert self.ends == "wave" or (not self.R.any() and set(self.form) == {"density"})''', '''assert self.ends == "wave" or (not self.R.any() and not self.law.any() and set(self.form) == {"density"})''', 1),
])
patch("held.py", [
    ('''"""Held bit states, as control/source_closure.py of Part VI's package holds them, with the source end of contact_first.py.
''', '''"""Held bit states, as control/source_closure.py of Part VI's package holds them, with the source end of contact_first.py.
Copy of first/held.py (morning); the only change: the row key law (exponent of the contact law, see contact_first.py) is passed on.
''', 1),
    ('''form=[r.get("form", "density") for r in rows], ends=ends, graph=graph)''', '''law=[r.get("law", 0.0) for r in rows], form=[r.get("form", "density") for r in rows], ends=ends, graph=graph)''', 1),
])
