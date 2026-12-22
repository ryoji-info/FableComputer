# -*- coding: utf-8 -*-
"""What is left between the two codes: every condition at its right place on the grid, and at its right time.

In the control of forms.py (both_end) the two codes are still about 2 % apart in the onset of one cell.  Each has one more error at an end of the cell that
shrinks with the grid spacing.  Both errors are in Part V's runs and in all runs in out/:
  first code    mirrors the current evenly at x = 0 (../ha/ha_engine.py, _bc_mc: q[0] = q[2]), as if dq/dx were zero there.  But the density at x = 0 moves with
                the pump, and mass balance asks for dq/dx = -dh/dt.  Here the mirror holds q[2] + 2 dx dh/dt, with dh/dt from the density that the source node
                held at the last three time levels (so it is right in all forms, and contains inputs, links and noise).
  second code   sets the closed drain end, q = J, in the ghost cell beyond the end (../va/va_h_core.py, _gh), whose centre lies half a grid cell outside
                x = L.  Here the ghost cell holds 2 J - q, so that the current half-way, at x = L, is J, and the same for the speed in the viscous stress.
A third error came in with the new source end of the second code (forms.py).  It is in the runs of that code in out/ in all forms but "both" and "both_mirror":
  second code   the state at x = 0 is found from the cell and from the density H0 at the start of each time step, but the fluxes of the step stand for its middle.
                Here the step is made once in that way.  The first two grid cells half-way through it, and H0 half a step later, then give a second state, and the
                first cell is stepped again with it.
Nothing else is changed; the source end is that of forms.py.

The half-adder runs of the second code also record the largest fluid speed at x = 0 itself (key umax_source of each row) and for how long, all together, it was
above the ceiling of 0.429 there (key over_source, in time units).  That code takes the largest speed of a run (umax_run) over its grid cells, and the first of
them lies half a grid cell inside the end.  The first code has a grid point at x = 0 and counts it.  No margin is to be taken from umax_source of runs that hold
the third error: with the density kept it shows a short peak there when a steep front leaves the cell (front.py, ends.md).

usage: ends.py cell_first.py <form> onset2 <N> <npp>          one pumped cell: the arguments of cell_first.py
       ends.py cell_second.py <form> onset2 <nc>              the same for cell_second.py
       ends.py first <name> <job> <job> ...                   half-adder jobs (names as in run_first_many.py), each in the forms both_end, density and pressure,
                                                              all in one batch with a form of its own for every row; env HA_DEVICE = cuda | cpu.
                                                              For parts of a job as in run_first_many.py use one form at a time (SE_FORMS).
                                                              The batch is kept in rows/batch under <name> and its forms.  One that is there already is not run again
       ends.py second <name> <tag> <tag> ...                  the same for the second code (names as in run_second_many.py); env SE_DEV = cuda | cpu.  A result of
                                                              the same name that is there already is replaced
       ends.py cell_third.py onset2 <k>                       only with SE_DEPTHS: the third program at other pump depths
env SE_FORMS: the forms of a batch, if not all three (for example "density").
env SE_ENDS = as_out (second code): the ends stay as in the runs of out/.  The run is compared with the stored one, and only the speeds are kept: speed_<tag>.json.
env SE_FACE = start (second code): the third error stays in, the other two are taken out.  Results: start/ in that folder.
env SE_STRESS = swapped (density kept; for half-adder jobs with SE_FORMS = density): the two codes exchange their ways to find the viscous stress at x = 0 while
fluid flows out.  No condition is set on it then.  The first code finds it from the equation of the stress at its source node, starting from zero when the flow turns outward; the second code
continues the stress of the inside in a straight line to its source face.  With this setting each code does what the other does.  The slope of the fluid speed in that
equation is taken next to the end in both: between the source node and the next one (first code), between the source end and the middle of the first cell (second code).
Results: stress/ in that folder (one cell with SE_FACE = start: start/stress/; half-adder jobs do not take the two together).
env SE_DEPTHS = <from>:<to> (one cell, onset2): the pump depths from <from> to <to> in steps of 0.0005 instead of those of the script, which lie 0.0025 apart.
The onset is read from a straight line between two depths, and where the growth rate bends between them the line is wrong.  With SE_ENDS = as_out the ends
stay as in the runs of out/, and all forms of forms.py can be run.  Results: fine/ in that folder, and below it as_out/, start/ and stress/ as above.
env SE_SEED = <number> (only with SE_DEPTHS): the wave at the start is changed by this part of itself, for example 1e-14.  That is as little as a rounding error, and shows
what rounding errors do to the growth rates.  Results: rounding/<number>/ in that folder instead of fine/.
Results go to the folder named by the environment variable SE_RESULTS; without it to ends/ beside this script, where the stored results are."""
import inspect
import json
import os
import runpy
import sys
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); PACK = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import forms as F
OUT = os.environ.get("SE_RESULTS") or os.path.join(HERE, "ends")
FORMS, seen = F.FORMS, F.seen
F3 = tuple(os.environ.get("SE_FORMS", "both_end density pressure").split())      # the forms of a batch
rows = []                       # a form for every row of a batch, when the form is given as "rows"
RIGHT = os.environ.get("SE_ENDS", "right") == "right"
SWAPPED = os.environ.get("SE_STRESS", "") == "swapped"
HOW = dict(stress="found in the way of the other code") if SWAPPED else {}      # goes into the results of half-adder jobs
DEPTHS = os.environ.get("SE_DEPTHS", "")
SEED = os.environ.get("SE_SEED", "")                                 # as text, because it names a folder
MIDDLE = RIGHT and os.environ.get("SE_FACE", "") != "start"         # second code: the state at x = 0 at the middle of the time step
CEILING = 0.429                 # as in recount.py
top = {}                        # second code: the largest speed at x = 0 so far, and the number of steps with more than CEILING there, one value per row


# ---------------- first code
def slope(E):
    used = E.Sim._bc_mc

    def _bc_mc(self, h, q, clamp):
        used(self, h, q, clamp)
        m = self.__dict__.setdefault("_dh", dict(call=0, old=[]))       # old: the densities at the source node at the last time levels, newest first
        now = h[..., 1].clone(); k = m["call"] % 3; m["call"] += 1      # the calls of a step: at n; at n + 1 (predictor); at n + 1 (corrector)
        if k == 0:
            m["old"] = [now] + m["old"][1:]                             # level n is known from the step before; its value is set again here
        old = m["old"][1:] if k == 0 else m["old"]
        d = (3 * now - 4 * old[0] + old[1]) / (2 * self.dt) if len(old) > 1 else torch.zeros_like(now)
        q[..., 0] = q[..., 0] + 2 * self.dx[..., 0] * d
        if k == 2:
            m["old"] = [now] + m["old"][:2]
    save_used, load_used = E.Sim.state_dict, E.Sim.load_state           # these densities belong to the state of a run, so that it can be resumed

    def load_state(self, s):
        load_used(self, s); self._dh = s["dh"]
    E.Sim._bc_mc, E.Sim.state_dict, E.Sim.load_state = _bc_mc, lambda self: dict(save_used(self), dh=self._dh), load_state


def stress_from_inside(E):
    """first code: while fluid flows out, the stress of the source node continues that of the next two nodes in a straight line, as in the second code"""
    used = E.Sim._pi_ghost

    def _pi_ghost(self, Pi):
        used(self, Pi)
        Pi[..., 1] = torch.where(self.out, 2 * Pi[..., 2] - Pi[..., 3], Pi[..., 1])
        Pi[..., 0] = torch.where(self.out, 2 * Pi[..., 1] - Pi[..., 2], Pi[..., 0])
    E.Sim._pi_ghost = _pi_ghost


def stress_by_equation(VH, ns):
    """second code: while fluid flows out, the stress on the source face follows its own equation, starting from zero, as in the first code"""
    import va_run
    init_used, visc_used, grid, held = VH.PEngine.__init__, ns["_visc"], [], {}

    def init(self, *a, **kw):                                           # the stress on the face one time step ago, zero after a step with inflow; saved and set back with the state of the run
        init_used(self, *a, **kw)
        self.face_P = held["P"] = torch.zeros(self.B, dtype=self.dt_, device=self.dev)
    VH.PEngine.__init__ = init
    va_run.NAMES = tuple(va_run.NAMES) + ("face_P",)

    def _visc(hn, qn, H0, J, dxc, dtc, *a):
        if not grid:
            grid.extend([dxc[:, 0], dtc[:, 0]])
        return visc_used(hn, qn, H0, J, dxc, dtc, *a)

    def by_equation(face_used, last):                                   # last: this is the state that the step is made with
        def face(h, q, Pf, K, H0, nu0, tee, *a):
            hf, qf, Pb = face_used(h, q, Pf, K, H0, nu0, tee, *a)
            if grid:
                slope = (q[:, 0] / h[:, 0] - qf / hf) / (0.5 * grid[0])      # of the fluid speed, between the source end and the middle of the first cell
                Pb = torch.where(1.5 * q[:, 0] - 0.5 * q[:, 1] > 0, Pb, held["P"] + grid[1] / tee * (nu0 * hf * slope - held["P"]))
            if last:
                held["P"].copy_(Pb)
            return hf, qf, Pb
        return face
    ns["_visc"], ns["face"], ns["face_start"] = _visc, by_equation(ns["face"], True), by_equation(ns["face_start"], False)


def state_at_mid_step(VH, step, ns):
    """second code: a second state at x = 0, at the middle of the time step.  step: the step in the code's own file; ns: the names that the step of forms.py uses"""
    import va_run
    init_used, held = VH.PEngine.__init__, {}

    def init(self, *a, **kw):                                           # the density at x = 0 one time step ago; it is saved and set back together with the state of the run
        init_used(self, *a, **kw)
        self.face_H0 = held["H0"] = torch.full((self.B,), float("nan"), dtype=self.dt_, device=self.dev)
    VH.PEngine.__init__ = init
    va_run.NAMES = tuple(va_run.NAMES) + ("face_H0",)

    def again(h, q, hn, qn, hs, qs, hrh, kh, F2s, J, Hs, H0, K0, dx, dt, tau, vis):
        Pf, nu0, tee = vis; old = held["H0"]
        later = torch.where(torch.isnan(old), H0, 1.5 * H0 - 0.5 * old); old.copy_(H0)      # the density at x = 0 half a step later
        new = qn[:, :2] + dt[:, None] * (Pf[:, 1:3] - Pf[:, :2]) / dx[:, None]             # the step adds the stress to q at its end (_visc)
        hb, qb, Pb = ns["face"](0.5 * (h[:, :2] + hn[:, :2]), 0.5 * (q[:, :2] + new), Pf, K0, later, nu0, tee, None, None)
        Pf[:, 0] = Pb
        b = hs[:, 1]; ra, rb, ka, kb = hrh[:, 0], hrh[:, 1], kh[:, 0], kh[:, 1]; r = dt / dx    # the last lines of the step once more, for the first cell
        x = 0.5 * ((b * rb - 0.5 * b * b) + (hb * ra - 0.5 * hb * hb))
        force = (0.25 * (kb + ka) * (b + hb) * (rb - ra) + (kb - ka) * x) / dx
        h0 = h[:, 0] - r * (qs[:, 1] - qb)
        q0 = q[:, 0] - r * (F2s[:, 1] - (qb * qb / hb + 0.5 * ka * hb * hb)) + dt * (force - (0.5 * (qs[:, 1] + qb) - 0.5 * (b + hb) * J / Hs[:, 0]) / tau)
        return torch.cat([h0[:, None], hn[:, 1:]], 1), torch.cat([q0[:, None], qn[:, 1:]], 1)
    src = inspect.getsource(step); at, end = "    F2s = qs * qs / hs + 0.5 * kh * hs * hs\n", "    if vis is not None:\n"; assert src.count(at) == src.count(end) == 1
    src = src.replace(at, "    hb, qb, Pb = face_start(h, q, vis[0], K0, H0, vis[1], vis[2], hs[:, 0], qs[:, 0]); vis[0][:, 0] = Pb\n"      # as in forms.py
                          "    hs = torch.cat([hb[:, None], hs[:, 1:]], 1); qs = torch.cat([qb[:, None], qs[:, 1:]], 1)\n" + at)
    src = src.replace(end, "    hn, qn = again(h, q, hn, qn, hs, qs, hrh, kh, F2s, J, Hs, H0, K0, dx, dt, tau, vis)\n" + end)
    ns["again"] = again
    exec(compile(src, "step_RMp with the state at x = 0 at the middle of the step", "exec"), ns)
    VH.step_RMp = VH.PSTEPS["RM"] = ns["step_RMp"]


def first(E, form, *a, **kw):
    """in place of forms.first"""
    if form != "rows":
        F.first(E, form, *a, **kw)
    else:                                                               # forms.first with a form for every row (width 0, stress_at_turn "reset")
        S = E.Sim; bc_used, ghost_used = S._bc_mc, S._pi_ghost
        assert set(rows) <= {"both_end", "density", "pressure"} and not a and not kw
        one = torch.tensor([n != "both_end" for n in rows], device=E.DEV)[:, None]
        pres = torch.tensor([n == "pressure" for n in rows], device=E.DEV)[:, None]

        def _bc_mc(self, h, q, clamp):
            assert len(rows) == h.shape[0]
            bc_used(self, h, q, torch.where((q[..., 1] < 0) & pres, torch.sqrt(clamp ** 2 + 2 * self.Pi[..., 1] / self.K[..., 1]), clamp))

        def _u_visc(self, q, h):
            assert self.pi_bc == "odd"
            uu = q / h
            self.out = (q[..., 1] < 0) & one
            uu[..., 0] = torch.where(self.out, 2 * uu[..., 1] - uu[..., 2], uu[..., 0])
            return uu

        def _pi_ghost(self, Pi):
            ghost_used(self, Pi)
            Pi[..., 1] = torch.where(self.out, Pi[..., 1], torch.zeros_like(Pi[..., 1]))
            Pi[..., 0] = torch.where(self.out, 2 * Pi[..., 1] - Pi[..., 2], Pi[..., 0])
        S._bc_mc, S._u_visc, S._pi_ghost = _bc_mc, _u_visc, _pi_ghost
    if RIGHT:
        slope(E)
    if SWAPPED:
        stress_from_inside(E)


# ---------------- second code
def second(VH, form, observe=0, width=0.0):
    """in place of forms.second"""
    top.clear()
    if RIGHT:
        gh_used = VH._gh

        def _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0):
            H, Q, Hsg, Hr, Kg = gh_used(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)
            return H, torch.cat([Q[:, :-1], (2 * J - q[:, -1])[:, None]], 1), Hsg, Hr, Kg
        VH._gh = _gh
    step, faces = VH.step_RMp, {}
    for f in F3 if form == "rows" else (form,):
        VH.step_RMp = step; F.second(VH, f, 0, width); faces[f] = VH.step_RMp.__globals__["face"]
    ns = VH.step_RMp.__globals__                                        # the names that the step of forms.py uses
    if form == "rows":                                                  # all three states at x = 0 are worked out; every row takes that of its own form
        pick = {}

        def face(h, *a):
            if not pick:
                pick.update({f: torch.tensor([n == f for n in rows], device=h.device) for f in F3}); assert len(rows) == h.shape[0]
            v = faces[F3[0]](h, *a)
            for f in F3[1:]:
                v = tuple(torch.where(pick[f], x, y) for x, y in zip(faces[f](h, *a), v))
            return v
        ns["face"] = face
    face_used, count = ns["face"], [0]

    def face_seen(h, *a):
        hf, qf, Pb = face_used(h, *a)
        u = (qf / hf).abs()
        if "u" not in top:
            top.update(u=torch.zeros_like(u), over=torch.zeros_like(u))
        torch.maximum(top["u"], u, out=top["u"]); top["over"] += u > CEILING
        if observe:                                                     # as in forms.py: once in every step, the state that the step is made with
            if count[0] % observe == 0:
                seen.append((count[0], (qf / hf).cpu().numpy().copy(), Pb.cpu().numpy().copy()))
            count[0] += 1
        return hf, qf, Pb
    ns["face"], ns["face_start"] = face_seen, face_used                 # with MIDDLE: the state that the step is made with, and the one before it
    if RIGHT:
        visc_used = ns["_visc"]

        def _visc(hn, qn, H0, J, dxc, dtc, Pf, nu0, tee):               # J enters only as the current in the ghost cell; qn gets the old stress inside
            last = qn[:, -1] + dtc[:, 0] * (Pf[:, -1] - Pf[:, -2]) / dxc[:, 0]
            return visc_used(hn, qn, H0, 2 * J - last, dxc, dtc, Pf, nu0, tee)
        ns["_visc"] = _visc
    if SWAPPED:
        stress_by_equation(VH, ns)
    if MIDDLE:
        state_at_mid_step(VH, step, ns)


# ---------------- the runs
def half_first(name, names0):
    """run_first_many.py with every job three times, once in each form"""
    src = open(os.path.join(HERE, "run_first_many.py"), encoding="utf-8").read()
    for old, new in (
            ("form, name, names = sys.argv[1], sys.argv[2], sys.argv[3:]\n", "name, form_of, names = NAME, FORM_OF, JOBS\n"),
            ('OUT = os.path.join(os.environ.get("SE_RESULTS") or os.path.join(HERE, "out"), "first", form)', 'OUT = os.path.join(RESULTS, "first", "rows")'),
            ("forms.first(E, form)\n", 'forms.rows[:] = [f for f, j in zip(form_of, jobs) for _ in j["rows"]]; forms.first(E, "rows")\n'),
            ('% (form, name, self.B', '% ("rows", name, self.B'),
            ("for n, j, w, c in zip(names, jobs, whole, part):\n    runs",
             'for form, n, j, w, c in zip(form_of, names, jobs, whole, part):\n    OUT = os.path.join(RESULTS, "first", form); os.makedirs(OUT, exist_ok=True)\n    runs'),
            ("source_end=form, batch=name", 'source_end=form, ends="right" if forms.RIGHT else "as in out/", **forms.HOW, batch=name')):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    exec(compile(src, "run_first_many.py with a form for every row", "exec"),
         dict(__name__="__main__", __file__=os.path.join(HERE, "run_first_many.py"), NAME=name, RESULTS=OUT, FORM_OF=[f for f in F3 for _ in names0], JOBS=[n for _ in F3 for n in names0]))


def half_second(name, tags):
    """run_second_many.py with every configuration three times, once in each form"""
    VA = os.path.join(PACK, "va"); BD = os.path.join(OUT, "second", "rows", "batch"); os.makedirs(BD, exist_ok=True)
    jobs = [(f, t, json.load(open(os.path.join(VA, "cfg_va_%s.json" % t)))) for f in F3 for t in tags]
    common = {k: v for k, v in jobs[0][2].items() if k not in ("circuits", "tag")}
    for f, t, c in jobs:
        assert c["tag"] == t and {k: v for k, v in c.items() if k not in ("circuits", "tag")} == common, "settings differ: " + t
        rows.extend([f] * sum(len(x["cells"]) for x in c["circuits"]))
    cf = os.path.join(BD, "stored_%s.json" % name)
    json.dump(dict(common, tag=name, circuits=[x for _, _, c in jobs for x in c["circuits"]]), open(cf, "w"))
    res = os.path.join(BD, "va_circ_%s.json" % name)
    if os.path.exists(res + ".ckpt"):
        sys.exit("a stopped run of the batch %s is there. It cannot go on, because the largest speed at x = 0 is not in its checkpoint: delete %s.ckpt to start again" % (name, res))
    if not os.path.exists(res):
        os.environ.update(SE_CFG=cf, SE_OUT="rows/batch", SE_RESULTS=OUT); sys.argv = ["run_second.py", "rows", name]
        runpy.run_path(os.path.join(HERE, "run_second.py"), run_name="__main__")
        d = json.load(open(res)); u = top["u"].tolist(); n = top["over"].tolist(); assert len(u) == len(d["rows"]) == len(rows)
        for r, x, y in zip(d["rows"], u, n):
            r.update(umax_source=x, over_source=y * d["dt"])
        json.dump(d, open(res, "w"))
    d = json.load(open(res)); a = 0
    if d["cfg"]["circuits"] != [x for _, _, c in jobs for x in c["circuits"]] or any(d["cfg"].get(k) != v for k, v in common.items() if k != "out"):
        sys.exit("the batch %s is there already, with other jobs: take another name" % name)
    for f, t, c in jobs:
        n = len(c["circuits"]); part = [dict(r, ci=r["ci"] - a) for r in d["rows"] if a <= r["ci"] < a + n]; a += n
        assert [r["circ"] for r in part] == [x["label"] for x in c["circuits"] for _ in x["cells"]]
        os.makedirs(os.path.join(OUT, "second", f), exist_ok=True); fn = os.path.join(OUT, "second", f, "%s_%s.json" % ("va_circ" if RIGHT else "speed", t))
        if not RIGHT:
            s = json.load(open(os.path.join(HERE, "out", "second", f, "va_circ_%s.json" % t)))["rows"]; assert [(r["circ"], r["name"]) for r in s] == [(r["circ"], r["name"]) for r in part]
            o = dict(source_end=f, tag=t, ends="as in out/", device=d["cfg"].get("device"), batch=name, seconds=d["seconds"],
                     largest_difference_from_out=dict(wave=max(abs(complex(*x["zh"]) - complex(*y["zh"])) for p, q in zip(part, s) for x, y in zip(p["slots"], q["slots"])),
                                                      speed=max(abs(p["umax_run"] - q["umax_run"]) for p, q in zip(part, s))),
                     rows=[{k: r[k] for k in ("circ", "ci", "name", "noise", "umax_run", "umax_source", "over_source") if k in r} for r in part])
            json.dump(o, open(fn, "w")); print("saved", os.path.relpath(fn, OUT), len(part), "rows; from the stored run:", o["largest_difference_from_out"]); continue
        o = {k: v for k, v in d.items() if k not in ("rows", "cfg")}
        o["cfg"] = dict(c, source_end=f, ends="as in out/" if not RIGHT else "right" if MIDDLE else "right, state at x = 0 from the start of each step", device=d["cfg"].get("device"), **HOW, batch=name); o["rows"] = part
        json.dump(o, open(fn + ".tmp", "w")); os.replace(fn + ".tmp", fn); print("saved", os.path.relpath(fn, OUT), len(part), "rows")


def cell(what):
    """runs cell_first.py, cell_second.py or cell_third.py, if wanted at other pump depths and with the wave at the start changed a little"""
    src = open(os.path.join(HERE, what), encoding="utf-8").read(); start = 2e-3 * (1 + float(SEED or 0))
    if DEPTHS:
        a, b = (round(1e4 * float(x)) for x in DEPTHS.split(":")); ps = [k / 1e4 for k in range(a, b + 1, 5)]; assert len(ps) > 1 and ps[-1] == b / 1e4
        old = "[(round(0.1325 + 0.0025 * i, 4), 2e-3) for i in range(9)]" if what == "cell_third.py" else "[round(0.1250 + 0.0025 * i, 4) for i in range(15)]"
        assert src.count(old) == 1
        src = src.replace(old, repr([(p, start) for p in ps] if what == "cell_third.py" else ps))
        if SEED and what != "cell_third.py":
            old = dict(first='seed=0.002, kind="onset2"', second="else 0.002; sp = va_cell.spec(")[what[5:-3]]; assert src.count(old) == 1
            src = src.replace(old, old.replace("0.002", repr(start)))
    exec(compile(src, what, "exec"), dict(__name__="__main__", __file__=os.path.join(HERE, what)))


if __name__ == "__main__":
    sys.modules["forms"] = sys.modules["__main__"]                      # the scripts that say "import forms" get the functions above
    what = sys.argv[1] if len(sys.argv) > 3 else ""
    if what in ("cell_first.py", "cell_second.py") or (what == "cell_third.py" and DEPTHS):
        assert (not DEPTHS or "onset2" in sys.argv[2:4]) and (not SEED or (DEPTHS and 2e-3 * (1 + float(SEED)) != 2e-3 and abs(float(SEED)) < 0.01)), "SE_DEPTHS goes with onset2 only, and SE_SEED (a small number) only with SE_DEPTHS"
        if what == "cell_third.py":                                      # it has its conditions at their right place anyway
            assert RIGHT and MIDDLE and not SWAPPED
        elif not RIGHT:                                                 # only the depths are new
            assert DEPTHS and not SWAPPED and sys.argv[2] in FORMS; sys.modules["forms"] = F
        else:
            assert sys.argv[2] in ("both_end", "density", "pressure") and not (SWAPPED and (sys.argv[2] != "density" or any(a.startswith("w") for a in sys.argv[4:])))
            assert not (SWAPPED and what == "cell_second.py" and sys.argv[3] in ("states", "pair")), "these two record the stress at x = 0 as the code itself finds it, not as it is used with SE_STRESS = swapped"
        start = what == "cell_second.py" and RIGHT and not MIDDLE
        os.environ["SE_RESULTS"] = os.path.join(OUT, *(["rounding", SEED] if SEED else ["fine"] if DEPTHS else []), *([] if RIGHT else ["as_out"]), *(["start"] if start else []), *(["stress"] if SWAPPED else []))
        sys.argv = sys.argv[1:]; cell(what)
    elif what in ("first", "second"):
        assert not DEPTHS and not SEED and (RIGHT or what == "second") and (not SWAPPED or (F3 == ("density",) and RIGHT and (MIDDLE or what == "first"))), \
            "half-adder jobs run without SE_DEPTHS and SE_SEED, with SE_ENDS only in the second code, and with SE_STRESS = swapped only for SE_FORMS = density and without SE_ENDS and SE_FACE"
        OUT = os.path.join(OUT, "stress") if SWAPPED else os.path.join(OUT, "start") if what == "second" and RIGHT and not MIDDLE else OUT
        name = "_".join((sys.argv[2],) + F3 + (() if RIGHT else ("as_out",)))      # a batch of its own for every choice of forms and ends
        dict(first=half_first, second=half_second)[what](name, sys.argv[3:])
    else:
        sys.exit(__doc__)
