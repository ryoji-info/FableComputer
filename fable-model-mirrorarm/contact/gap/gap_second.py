# -*- coding: utf-8 -*-
"""Part VI's second code without a contact: every correction of the ends of the cell on and off by itself, in every order.  No file of the package or of this
morning's folders is changed.  Subagent "gap", 23 December 2026 (Claude Opus 5.6).

THE SWITCHES
  place    where the density H0(t) of the source end stands
             "outside"   in the ghost cell, whose centre lies half a grid cell outside x = 0 (as published)
             "x0"        at x = 0 itself: the engine of second/contact_second.py, unchanged
             "mirror"    the published step, but the ghost cell holds 2 H0 - h(first cell), so that the mean on the face x = 0 is H0 (a second way to move the place alone)
  number   how many conditions while fluid flows out
             "two"       density and stress 0 at all times (as published)
             "one"       density kept, no condition on the stress
             "pressure"  K h^2/2 - P = K H0^2/2 kept instead of the density, no condition on the stress (only with place "x0")
             a number    K h^2/2 - number * P = K H0^2/2 (only with place "x0"): 0 is "one", 1 is "pressure".  Used to find out what the published step does in effect
           while fluid flows in both are set in every variant
  drain    "outside" (as published: q = J in the ghost cell beyond x = L) | "end" (q = J at x = L)
  time     state at x = 0 "start" | "mid" of the time step (only with place "x0"; the published step has no such state)
  ghostq   only with place "outside" and number "one": the current in the ghost cell while fluid flows out
             "speed"     density times the speed of the first cell (as published)
             "waves"     from the inside, continued in a straight line to the centre of the ghost cell, plus the one wave that enters

How "one" is set with the density still in the ghost cell: the stress on the face x = 0, which the published step holds at 0, is continued from the next two faces
in a straight line while the current at x = 0 (straight line from the first two cells) is negative at the start of the step.  Nothing else is changed.

usage: gap_second.py run ghost|x0 <grid cells>      -> raw_second_ghost_<cells>.json, raw_second_x0_<cells>.json
"""
import inspect
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SECOND = os.path.join(HERE, "..", "second")
sys.path.insert(0, SECOND)
import numpy as np                                                              # noqa: E402
import torch                                                                    # noqa: E402
import contact_second as C                                                      # noqa: E402

P, R3, VH = C.P, C.R3, C.VH
STATES = [("N 0.140 bit 0", 0.0, 0.140, -0.20), ("N 0.140 bit 1", 0.0, 0.140, 0.40), ("N 0.120 bit 0", 0.0, 0.120, -0.20), ("N 0.120 bit 1", 0.0, 0.120, 0.40),
          ("D 0.060 bit 0", 0.5, 0.060, -0.20), ("D 0.060 bit 1", 0.5, 0.060, 0.40)]


# ------------------------------------------------------------------------------------------------ the published step with switches (density in the ghost cell)
class Ghost:
    def __init__(self, n, dev="cpu", place=None, number=None, drain=None, ghostq=None):
        B = lambda a: torch.tensor(np.asarray(a, bool), device=dev)
        one = lambda v, d: list(v) if v is not None else [d] * n
        place, number, drain, ghostq = one(place, "outside"), one(number, "two"), one(drain, "outside"), one(ghostq, "speed")
        assert set(place) <= {"outside", "mirror"} and set(number) <= {"two", "one"} and set(drain) <= {"outside", "end"} and set(ghostq) <= {"speed", "waves"}
        self.mir = B([p == "mirror" for p in place]); self.one = B([x == "one" for x in number]); self.wav = B([g == "waves" for g in ghostq])
        self.w = torch.tensor([1.0 if d == "end" else 0.0 for d in drain], dtype=torch.float64, device=dev)
        self.any_wav = any(g == "waves" for g in ghostq)

    def ends(self, h, q, K0, H0, vis):
        """density and current of the ghost cell, and the stress on the face x = 0"""
        Hg = torch.where(self.mir, 2 * H0 - h[:, 0], H0); Qg = Hg * q[:, 0] / h[:, 0]
        Pf, nu0, tee = vis
        out = (1.5 * q[:, 0] - 0.5 * q[:, 1] < 0) & self.one
        Pf[:, 0] = torch.where(out, 2 * Pf[:, 1] - Pf[:, 2], torch.zeros_like(Pf[:, 0]))
        if self.any_wav:
            hi, qi = 2 * h[:, 0] - h[:, 1], 2 * q[:, 0] - q[:, 1]; u = qi / hi; k = nu0 / tee
            l, _ = C.speeds(u, k + K0 * hi - u * u, k)
            use = out & self.wav
            Qg = torch.where(use, qi + l * (Hg - hi), Qg)
            Pf[:, 0] = torch.where(use, Pf[:, 0] + k * (u / l - 1.0) * (Hg - hi), Pf[:, 0])
        return Hg, Qg


def _build():
    def _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, c, vis):
        Hg, Qg = c.ends(h, q, K0, H0, vis)
        H = torch.cat([Hg[:, None], h, h[:, -1:]], 1)
        Q = torch.cat([Qg[:, None], q, (J + c.w * (J - q[:, -1]))[:, None]], 1)
        Hsg = torch.cat([hs0[:, None], Hs, Hs[:, -1:]], 1)
        Hr = Hsg + torch.cat([dr0[:, None], dR, dR[:, -1:]], 1)
        Kg = torch.cat([K0[:, None], K, K[:, -1:]], 1)
        return H, Q, Hsg, Hr, Kg

    def _visc(hn, qn, J, dxc, dtc, c, Pf, nu0, tee):                             # as in the file; the stress on the face x = 0 is the one set by ends()
        qn = qn + dtc * (Pf[:, 1:] - Pf[:, :-1]) / dxc
        U = torch.cat([qn / hn, ((J + c.w * (J - qn[:, -1])) / hn[:, -1])[:, None]], 1)
        Hh = torch.cat([hn, hn[:, -1:]], 1)
        Pf[:, 1:].add_(dtc / tee[:, None] * (nu0[:, None] * 0.5 * (Hh[:, 1:] + Hh[:, :-1]) * (U[:, 1:] - U[:, :-1]) / dxc - Pf[:, 1:]))
        return qn
    src = inspect.getsource(VH.step_RMp)
    for old, new in (
            ("def step_RMp(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):", "def step_ghost(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, c):"),
            ("_gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)", "_gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, c, vis)"),
            ("    if vis is not None:\n        qn = _visc(hn, qn, H0, J, dxc, dtc, *vis)\n", "    qn = _visc(hn, qn, J, dxc, dtc, c, *vis)\n")):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    ns = dict(VH.__dict__, _gh=_gh, _visc=_visc)
    exec(compile(src, "step_RMp with the switches of gap_second.py", "exec"), ns)
    return ns["step_ghost"]


step_ghost = _build()


class GhostEngine(R3.R3Engine):
    """rows with place "outside" or "mirror" """

    def __init__(self, rows, dev="cpu", ncell=240, **kw):
        used = VH.step_RMp; keys = ("place", "number", "drain", "ghostq")

        def rest(drain):                                                        # Newton's search for the steady state: fluid flows in or stands still there, so number and ghostq play no part
            def f(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis=None):
                n = h.shape[0]
                if vis is None:
                    z = torch.zeros_like(J); vis = (torch.zeros(n, h.shape[1] + 1, dtype=h.dtype), z, z + C.TEE_353)
                return step_ghost(h, q, Hs, hs0, dR, dr0, K, K0, J, H0, dx, dt, tau, vis, Ghost(n, drain=[drain] * n))
            return f
        try:
            VH.step_RMp = rest("outside"); super().__init__(rows, dev=dev, ncell=ncell, **kw)
            VH.step_RMp = rest("end")
            for key in sorted({(r["J"], r["l1"][0], r["l2"][0]) for r in rows if r.get("drain") == "end"}):
                Ln = P.Lin(rows[0]["cell"], *key, True, ncell, m=self.m); U = Ln.steady()[0].to(dev); n = self.n; self.newton_res.append(Ln.res)
                for i, r in enumerate(rows):
                    if r.get("drain") == "end" and (r["J"], r["l1"][0], r["l2"][0]) == key:
                        self.h[i], self.q[i], self.Pf[i] = U[:n], U[n:2 * n], U[2 * n:]
        finally:
            VH.step_RMp = used
        self.ends = Ghost(self.B, dev, *[[r.get(k, d) for r in rows] for k, d in zip(keys, ("outside", "two", "outside", "speed"))])

    def step(self, j):                                                          # R3Engine.step without noise and drive tables, with step_ghost
        t = self.t
        if j % R3.PK == 0:
            self._prof = self.prof_t(t + 0.5 * self.dt)
        Hs, K, hs0, K0 = self._prof
        a, ah = self.clock(t), self.clock(t + 0.5 * self.dt)
        H0 = hs0 + a; atg = ah * self.c_tg
        hn, qn = step_ghost(self.h, self.q, Hs, hs0, atg[:, None] + self.zn, atg, K, K0, self.J, H0, self.dxt, self.dtt, self.tau, (self.Pf, self.nu, self.tee), self.ends)
        self.h.copy_(hn); self.q.copy_(qn); self.t.add_(self.dt)
        u = (qn / hn).abs(); us = u.amax(1); ul = u.argmax(1); big = us > self.um
        self.uloc.copy_(torch.where(big, ul, self.uloc)); self.utim.copy_(torch.where(big, self.t, self.utim)); self.um.copy_(torch.maximum(self.um, us))
        return Hs


# ------------------------------------------------------------------------------------------------ density at x = 0, with a share of the stress in the condition of outflow
class ShareEnds(C.Ends):
    """C.Ends without a contact, and for rows with a share: K h^2/2 - share * P = K H0^2/2 while fluid flows out"""

    def set_share(self, share):
        self.share = torch.tensor([0.0 if s is None else s for s in share], dtype=torch.float64, device=self.w.device)
        self.has = torch.tensor([s is not None for s in share], device=self.w.device); self.any_share = any(s is not None for s in share)

    def solve(self, hi, qi, Pi, K0, mK, Z, H0, J, k, waves=None):
        h, q, Pb = super().solve(hi, qi, Pi, K0, mK, Z, H0, J, k, waves)
        if self.any_share:
            u, l, _ = self.waves; Pl = k * (u / l - 1.0); p = H0 - hi; s = self.share
            for _ in range(6):
                hh = hi + p; p = p - (0.5 * K0 * (hh * hh - H0 * H0) - s * (Pi + Pl * p)) / (K0 * hh - s * Pl)
            use = self.has & ~(u > 0)
            h, q, Pb = torch.where(use, hi + p, h), torch.where(use, qi + l * p, q), torch.where(use, Pi + Pl * p, Pb)
        return h, q, Pb


def x0_engine(rows, ncell, m=None):
    NUM = {"two": "both_end", "one": "density", "pressure": "pressure"}
    rr = [dict({k: v for k, v in r.items() if k not in ("place", "number", "drain", "time")}, form=NUM.get(r["number"], "density"), drain="published" if r["drain"] == "outside" else "end", face=r["time"]) for r in rows]
    eng = C.Engine(rr, dev="cpu", ncell=ncell, m=m)
    share = [None if r["number"] in NUM else float(r["number"]) for r in rows]
    if any(s is not None for s in share):
        E = ShareEnds(eng.B, "cpu", None, None, [r["form"] for r in rr], [r["drain"] for r in rr], [r["face"] for r in rr]); E.set_share(share); eng.ends = E
    return eng


# ------------------------------------------------------------------------------------------------ the variants
def ghost_batch(ncell):
    """rows with the density in the ghost cell (place outside), or the ghost cell at 2 H0 - h (mirror)"""
    v = [dict(place="outside", number=n, drain=d, ghostq="speed") for n in ("two", "one") for d in ("outside", "end")]
    v += [dict(place="outside", number="one", drain="outside", ghostq="waves"), dict(place="mirror", number="two", drain="outside", ghostq="speed")]
    if ncell == 240:
        v += [dict(place="outside", number="one", drain="end", ghostq="waves"), dict(place="mirror", number="one", drain="outside", ghostq="speed"), dict(place="mirror", number="two", drain="end", ghostq="speed")]
    return [(a, s) for a in v for s in STATES]


def x0_batch(ncell):
    """rows with the density at x = 0.  second/raw/t2_<cells>.json holds some of them for the clock 0.140 and for the final design; of these only a few are run again, as a check"""
    X = lambda n, d, t: dict(place="x0", number=n, drain=d, time=t)
    pairs = [(d, t) for d in ("outside", "end") for t in ("start", "mid")]
    new = [X("two", d, t) for d, t in pairs] if ncell == 480 else [X("two", "outside", "mid"), X("two", "end", "start")]
    if ncell == 240:
        new += [X("pressure", "outside", "mid"), X("pressure", "end", "start"), X(0.5, "outside", "start"), X(2.0, "outside", "start")]
    else:
        new += [X(2.0, "outside", "start")]
    if ncell == 480:                                                            # 27 rows, about half an hour: all four "two" variants for 0.140 and the final design, the main steps for 0.120
        full = [(X("two", d, t), s) for d, t in pairs for s in STATES if not s[0].startswith("N 0.120")]
        weak = [(X(n, d, t), s) for n, d, t in (("two", "outside", "start"), ("two", "end", "mid"), ("one", "outside", "start"), ("one", "end", "mid"), ("pressure", "end", "mid")) for s in STATES if s[0].startswith("N 0.120")]
        return full + weak + [(X("one", "end", "mid"), STATES[0])]
    items = [(v, s) for v in new for s in STATES]
    stored = [X("one", d, t) for d, t in pairs] + [X("pressure", "outside", "start"), X("pressure", "end", "mid")] + ([] if ncell == 480 else [X("two", "outside", "start"), X("two", "end", "mid")])
    items += [(v, s) for v in stored for s in STATES if s[0].startswith("N 0.120")]
    check = [(X("one", "end", "mid"), "N 0.140 bit 0"), (X("one", "outside", "start"), "D 0.060 bit 0")] + ([] if ncell == 480 else [(X("two", "outside", "start"), "N 0.140 bit 0"), (X("pressure", "end", "mid"), "D 0.060 bit 1"), (X(1.0, "outside", "start"), "N 0.140 bit 0"), (X(0.0, "outside", "start"), "N 0.140 bit 0")])
    items += [(v, s) for v, n in check for s in STATES if s[0] == n]
    return items


def run(what, ncell, nslot=3):
    torch.set_num_threads(2)
    fn = os.path.join(HERE, "raw_second_%s_%d.json" % (what, ncell))
    if os.path.exists(fn):
        sys.exit("is there already: " + fn)
    t0 = time.time(); items = ghost_batch(ncell) if what == "ghost" else x0_batch(ncell)
    rows = [dict(C.row(s, c, f, nslot=nslot), **v) for v, (_, f, c, s) in items]
    eng = GhostEngine(rows, dev="cpu", ncell=ncell) if what == "ghost" else x0_engine(rows, ncell); t1 = time.time()
    C.log(what, "rows", len(rows), "cells", ncell, "m", eng.m, "needed", eng.m_need, "Newton", max(eng.newton_res), "setup %.0f s" % (t1 - t0))
    res = eng.run(nslot * P.SLOT + 1.0, log=C.log); t2 = time.time()
    Z, um, uf = C.read_rows(eng, res, nslot); dx = eng.dxt.cpu().numpy(); out = []
    for i, (v, (name, f, c, s)) in enumerate(items):
        k = int(np.argmax(res["um"][i]))
        out.append(dict(v, state=name, bias=f, clock=c, level=s, Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(res["um"][i].max()), umax_x_nm=float((res["uloc"][i][k] + 0.5) * dx[i] * 576.62),
                        umax_t_in_slot=float(res["utim"][i][k] % P.SLOT), umax_x0=float(uf[i]) if hasattr(eng, "uf") else None, bad=bool(res["bad"][i])))
    json.dump(dict(what=what, cells=ncell, m=eng.m, m_need=eng.m_need, dt=eng.dt, nsteps=res["nsteps"], seconds=t2 - t0, ms_per_step=1000 * (t2 - t1) / res["nsteps"], read_ends=C.RT, slot=P.SLOT, device="cpu", rows=out), open(fn + ".tmp", "w"))
    os.replace(fn + ".tmp", fn); C.log("stored", fn, "%.3f ms per step, %.0f s; blown up: %s" % (1000 * (t2 - t1) / res["nsteps"], t2 - t0, [(r["place"], r["number"], r["drain"], r["state"]) for r in out if r["bad"]]))


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "run" or sys.argv[2] not in ("ghost", "x0"):
        sys.exit(__doc__)
    run(sys.argv[2], int(sys.argv[3]))
