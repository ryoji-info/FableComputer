# -*- coding: utf-8 -*-
"""T2: no contact, held states of control/source_closure.py (three slots, third read, read end 38.864), against its stored results for this code (form "density") and against
the stored third program (control/source_third.json).  What does each correction do alone?
  stored form    control/source_forms.py, form "density": right number of conditions; the stress of the source node decays by itself when the flow turns inward; even mirror of q
  + zero         the same, but the stress at x = 0 is zero from the moment at which the flow turns inward (PLAN.md: "zero while fluid flows in")
  + mirror       the stored form, but the mirror of the current follows the mass balance: q[0] = q[2] + 2 dx dh/dt  (as slope() of the public source_end/ends.py)
  + both         zero and mirror: the corrected ends as in the public ends.py
  this test      the source end "wave" of contact_first.py with a contact of zero: no mirror at all; the wave that leaves plus the conditions
Processor.  usage: t2_no_contact.py run | read"""
import cmath, json, math, os, sys
os.environ["HA_DEVICE"] = "cpu"
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "t2_no_contact.json")
PACK = (os.environ.get("DRIFTGATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "fable-model-driftgate")); CON = os.path.join(PACK, "control")
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
FORMS = ["stored form", "+ zero", "+ mirror", "+ both", "this test"]


def run():
    import contact_first as C, held as H
    C.torch.set_num_threads(2); torch, S = C.torch, C.BASE
    sys.path.insert(0, CON); import source_forms as F
    keys = ("_bc", "_u_visc", "_pi_ghost", "_hsK"); used = {k: S.__dict__.get(k) for k in keys}

    def back():
        for k, f in used.items():
            setattr(S, k, f) if f is not None else (delattr(S, k) if k in S.__dict__ else None)

    def zero():
        ghost = S._pi_ghost

        def _pi_ghost(self, Pi):
            ghost(self, Pi)
            Pi[..., 1] = torch.where(self.out, Pi[..., 1], torch.zeros_like(Pi[..., 1]))
        S._pi_ghost = _pi_ghost

    def mirror():
        bc = S._bc

        def _bc(self, h, q, clamp):
            bc(self, h, q, clamp)
            m = self.__dict__.setdefault("_dh", dict(call=0, old=[])); now = h[..., 1].clone(); k = m["call"] % 3; m["call"] += 1      # calls of a step: level n, n + 1 (predictor), n + 1
            if k == 0:
                m["old"] = [now] + m["old"][1:]
            old = m["old"][1:] if k == 0 else m["old"]
            d = (3 * now - 4 * old[0] + old[1]) / (2 * self.dt) if len(old) > 1 else torch.zeros_like(now)
            q[..., 0] = q[..., 0] + 2 * self.dx[..., 0] * d
            if k == 2:
                m["old"] = [now] + m["old"][:2]
        S._bc = _bc
    rows = [dict(J=f * C.JTH, A=a, s=s) for _, f, a, s in CASES]; out = []
    for N in (99, 199):
        for form in FORMS if N == 99 else FORMS[3:]:
            back()
            if form == "this test":
                r = H.run_held(rows, N=N, ends="wave")
            else:
                C.G.GSim = S; F.first(C.G, "density")
                if form in ("+ zero", "+ both"):
                    zero()
                if form in ("+ mirror", "+ both"):
                    mirror()
                r = H.run_held(rows, N=N, ends="package")
            for i, c in enumerate(CASES):
                z = r["Z"][i, 0, 2]; out.append(dict(form=form, cells=N, case=c[0], Z=[z.real, z.imag], umax=float(r["umax"][i])))
            print("%s, %d cells: %.0f s" % (form, N, r["seconds"]), flush=True); json.dump(out, open(OUT, "w"), indent=1)


def read():
    D = json.load(open(OUT)); st = [r for r in json.load(open(os.path.join(CON, "source_closure_first.json"), encoding="utf-8")) if r["form"] == "density"]
    th = [r for r in json.load(open(os.path.join(CON, "source_third.json"), encoding="utf-8")) if r["form"] == "density"]
    get = lambda q, case, n: [(complex(*r["Z"]), r["umax"]) for r in q if r["case"] == case and r["cells"] == n][0]
    z0 = max(abs(complex(*r["Z"]) - get(st, r["case"], 99)[0]) for r in D if r["form"] == "stored form"); u0 = max(abs(r["umax"] - get(st, r["case"], 99)[1]) for r in D if r["form"] == "stored form")
    print("the stored form run again here against source_closure_first.json: largest difference of a phasor %.1e, of a speed %.1e" % (z0, u0))
    d = lambda a, b: "%+.2f %%, %+.2f deg, %+.2f %%" % (100 * (abs(a[0]) / abs(b[0]) - 1), math.degrees(cmath.phase(a[0] / b[0])), 100 * (a[1] / b[1] - 1))
    print("\nin each field: size, phase, largest speed\n| case | source end | cells | this run | against the stored form of this code, same cells | against the third program, 200 cells | 400 cells |")
    for c in CASES:
        for form in FORMS:
            for n in (99, 199):
                q = [r for r in D if r["form"] == form and r["cells"] == n]
                if q:
                    a = get(q, c[0], n)
                    print("| %s | %s | %d | %.4f at %.2f, %.4f | %s | %s | %s |" % (c[0], form, n, abs(a[0]), math.degrees(cmath.phase(a[0])), a[1], d(a, get(st, c[0], n)), d(a, get(th, c[0], 200)), d(a, get(th, c[0], 400))))
    print("\nwave for unequal bits |Z(bit 1) - Z(bit 0)|, read end 38.864\n| design | source end | 99 cells | 199 cells | third program, 200 | 400 |")
    for des in ("no drift, 0.140", "final design"):
        w = lambda q, n: abs(get(q, des + ", bit 1", n)[0] - get(q, des + ", bit 0", n)[0])
        for form in FORMS:
            q = [r for r in D if r["form"] == form]; print("| %s | %s | %.4f | %s | %.4f | %.4f |" % (des, form, w(q, 99), "%.4f" % w(q, 199) if form in FORMS[3:] else "%.4f (stored)" % w(st, 199) if form == FORMS[0] else "", w(th, 200), w(th, 400)))
    g = lambda form, n: [r for r in D if r["form"] == form and r["cells"] == n]
    for n in (99, 199):
        print("this test against '+ both' (two ways to write the same corrected end), %d cells: size within %.2f %%, phase %.2f deg, speed %.2f %%" % (n, *[max(f(get(g("this test", n), c[0], n), get(g("+ both", n), c[0], n)) for c in CASES) for f in (
            lambda a, b: 100 * abs(abs(a[0]) / abs(b[0]) - 1), lambda a, b: abs(math.degrees(cmath.phase(a[0] / b[0]))), lambda a, b: 100 * abs(a[1] / b[1] - 1))]))


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else None
    read()
