# -*- coding: utf-8 -*-
"""The source end of Part V's two codes with a chosen number of conditions, put in from outside.

The codes' files (../ha/ha_engine.py, ../va/va_h_core.py) are not changed; the functions below replace parts of them in memory.
Pattern: fable-model-driftgate/control/source_forms.py of Part VI, adapted to Part V's engines.

form = both      what Part V's codes do: density h = H0(t) and viscous stress P = 0 at all times
       density   while fluid flows in  (u > 0): h = H0 and P = 0;   while it flows out (u < 0): h = H0 only
       pressure  while fluid flows in  (u > 0): h = H0 and P = 0;   while it flows out (u < 0): K h^2/2 - P = K H0^2/2 only
       both_end  the control: h = H0 and P = 0 at all times as in "both", but set with the formulas of the two forms above, at x = 0 itself
       both_mirror  (second code only) Part V's own step with one change: the ghost cell holds 2 H0 - h instead of H0, h being the first cell, so that the
                 density half-way between the two, at x = 0, is H0.  It changes the place alone and nothing else of the step
H0(t) = 1 + p P(0) E(t) sin(2 w0 t) + input + links + noise, as in Part V, with every term unchanged.

"both" runs through the same replaced functions with the switch held off, so a comparison with Part V's stored rows tests the wrapper.  It does not test the
new state on the face of the second code: there "both" keeps the face of Part V's own step.

Why the control: Part V's second code puts H0 into the ghost cell of its grid, whose centre lies half a grid cell outside x = 0 (va_h_core.py, _gh).  The forms
"density" and "pressure" set their conditions at x = 0 itself.  So in the second code they change the place as well as the number of conditions, and only the
comparison with "both_end" shows what the number alone does.  The first code holds the density at its source node, which stands at x = 0; there "both_end"
differs from "both" only in the stress of that node, which is exactly zero instead of small.

width = 0 (default): the switch between the two cases is sharp, at u = 0, once per step.  width > 0: it fades linearly from one case to the other while
|u| < width.  Needed only for the growth of very small disturbances: in the form "density" the stress at the source jumps when the flow turns inward, and a
disturbance acts on the cell also by moving that moment; a sharp switch cannot follow it when it moves by less than a time step.
"""
import inspect
import torch

FORMS = ("both", "density", "pressure", "both_end", "both_mirror")
seen = []                       # filled when observe > 0: (time step, fluid speed at the source, stress at the source), one value per row and cell


def first(E, form, stress_at_turn="reset", observe=0, width=0.0):
    """E = the module ha_engine.  observe = n > 0: every n-th step the fluid speed and the stress of the source node go into the list seen.

    The scheme holds values at nodes; node 1 is the source, node 0 its ghost.  While fluid flows out the ghost values of u and P continue
    the inside in a straight line (no condition on P); for "pressure" the density of the source node follows the stress there.  While fluid
    flows in P is mirrored odd as in Part V.  stress_at_turn says what becomes of the stress that the source node holds when the flow turns
    inward:  "reset": it is zero from then on, which is the condition P = 0;  "memory": it is left to decay by its own equation, as in the
    wrapper of Part VI (kept here to measure what the difference does)."""
    assert form in FORMS and form != "both_mirror" and stress_at_turn in ("reset", "memory")
    assert width == 0 or stress_at_turn == "reset"
    assert form != "both_end" or (width == 0 and stress_at_turn == "reset")
    S = E.Sim
    bc_as_used, ghost_as_used = S._bc_mc, S._pi_ghost
    free = form != "both"
    one = form in ("density", "pressure")                       # one condition while fluid flows out
    stage = [1]

    def _bc_mc(self, h, q, clamp):
        if form == "pressure":
            if width > 0:                                       # the stress of the source node already carries the fading factor
                clamp = torch.sqrt(clamp ** 2 + 2 * self.Pi[..., 1] / self.K[..., 1])
            else:
                clamp = torch.where(q[..., 1] < 0, torch.sqrt(clamp ** 2 + 2 * self.Pi[..., 1] / self.K[..., 1]), clamp)
        bc_as_used(self, h, q, clamp)

    def _u_visc(self, q, h):                                    # called before _pi_ghost in both stages of a step
        assert self.pi_bc == "odd"
        uu = q / h
        if width > 0 and free:
            self.w = torch.clamp(0.5 - uu[..., 1] / (2 * width), 0.0, 1.0)      # 1: flowing out, 0: flowing in
            uu[..., 0] = self.w * (2 * uu[..., 1] - uu[..., 2]) + (1 - self.w) * uu[..., 0]
        else:
            self.out = (q[..., 1] < 0) & one
            uu[..., 0] = torch.where(self.out, 2 * uu[..., 1] - uu[..., 2], uu[..., 0])
        if observe:
            stage[0] = 1 - stage[0]                             # 0: start of the step, at time n dt
            if stage[0] == 0 and self.n % observe == 0:
                seen.append((self.n, uu[..., 1].cpu().numpy().copy(), self.Pi[..., 1].cpu().numpy().copy()))
        return uu

    def _pi_ghost(self, Pi):
        ghost_as_used(self, Pi)                                 # odd at the source, even at the drain
        if width > 0 and free:
            w = self.w
            Pi[..., 1] = torch.where(w >= 1, Pi[..., 1], w * (2 * Pi[..., 2] - Pi[..., 3]))
            Pi[..., 0] = w * (2 * Pi[..., 1] - Pi[..., 2]) + (1 - w) * Pi[..., 0]
            return
        if free and stress_at_turn == "reset":
            Pi[..., 1] = torch.where(self.out, Pi[..., 1], torch.zeros_like(Pi[..., 1]))
        Pi[..., 0] = torch.where(self.out, 2 * Pi[..., 1] - Pi[..., 2], Pi[..., 0])
    S._bc_mc, S._u_visc, S._pi_ghost = _bc_mc, _u_visc, _pi_ghost


def second(VH, form, observe=0, width=0.0):
    """VH = the module va_h_core.  The scheme holds values in cells; the state (h, q, P) on the face x = 0 is built from the state inside,
    continued in a straight line to the face, plus the waves that enter; their sizes follow from the conditions.  For "both" the face is the
    one of Part V's step (from the ghost cell, with P = 0).  observe = n > 0: every n-th step the fluid speed and the stress on the face go
    into the list seen."""
    assert form in FORMS and (not form.startswith("both_") or width == 0)
    if form == "both_mirror":
        gh_as_used = VH._gh

        def _gh(h, q, Hs, hs0, dR, dr0, K, K0, J, H0):
            H, Q, Hsg, Hr, Kg = gh_as_used(h, q, Hs, hs0, dR, dr0, K, K0, J, H0)
            g = 2 * H0 - h[:, 0]                                # the speed in the ghost cell stays that of the first cell, as in the file
            return torch.cat([g[:, None], H[:, 1:]], 1), torch.cat([(g * q[:, 0] / h[:, 0])[:, None], Q[:, 1:]], 1), Hsg, Hr, Kg
        VH._gh = _gh                                            # step_RMp takes it from the module
        assert observe == 0
        return
    count = [0]

    def face(h, q, Pf, K, H0, nu0, tee, h_used, q_used):
        hi, qi, Pi = 1.5 * h[:, 0] - 0.5 * h[:, 1], 1.5 * q[:, 0] - 0.5 * q[:, 1], 2 * Pf[:, 1] - Pf[:, 2]
        u = qi / hi
        if form == "both":
            hf, qf, Pb = h_used, q_used, torch.zeros_like(h_used)
        else:
            c2 = K * hi; k = nu0 / tee; D = k + c2 - u * u
            l = u + torch.sqrt(c2 + k)                          # the fast wave into the cell
            for _ in range(4):
                l = l - (l ** 3 - 2 * u * l ** 2 - D * l + k * u) / (3 * l ** 2 - 4 * u * l - D)
            s = k / D                                           # the slow wave, speed s u
            for _ in range(4):
                s = s - (s ** 3 * u ** 2 - 2 * s ** 2 * u ** 2 - D * s + k) / (3 * s ** 2 * u ** 2 - 4 * s * u ** 2 - D)
            Pl, Ps = -k * (1 - u / l), -k * (1 - 1 / s)         # the stress that a unit of density carries in either wave
            one = H0 - hi                                       # flowing out: the size of the fast wave, one condition
            if form == "pressure":
                for _ in range(4):
                    one = one - (0.5 * K * (hi + one) ** 2 - (Pi + Pl * one) - 0.5 * K * H0 ** 2) / (K * (hi + one) - Pl)
            b2 = -(Pi + Pl * (H0 - hi)) / (Ps - Pl); a2 = (H0 - hi) - b2    # flowing in: both sizes, two conditions
            if width > 0:
                w = torch.clamp(0.5 - u / (2 * width), 0.0, 1.0)
                a, b = w * one + (1 - w) * a2, (1 - w) * b2
                hf, qf, Pb = hi + a + b, qi + l * a + s * u * b, w * (Pi + Pl * one)
            else:
                inn = (u > 0) | (form == "both_end")            # both_end: the state for two conditions at all times
                a = torch.where(inn, a2, one); b = torch.where(inn, b2, torch.zeros_like(b2))
                hf, qf, Pb = hi + a + b, qi + l * a + s * u * b, torch.where(inn, torch.zeros_like(Pi), Pi + Pl * a)
        if observe:
            if count[0] % observe == 0:
                seen.append((count[0], (qf / hf).cpu().numpy().copy(), Pb.cpu().numpy().copy()))
            count[0] += 1
        return hf, qf, Pb

    def _visc(hn, qn, H0, J, dxc, dtc, Pf, nu0, tee):           # as in the file, but the stress on the source face is the one of face()
        qn = qn + dtc * (Pf[:, 1:] - Pf[:, :-1]) / dxc
        U = torch.cat([qn / hn, (J / hn[:, -1])[:, None]], 1)
        Hh = torch.cat([hn, hn[:, -1:]], 1)
        hf = 0.5 * (Hh[:, 1:] + Hh[:, :-1])
        dudx = (U[:, 1:] - U[:, :-1]) / dxc
        Pf[:, 1:].add_(dtc / tee[:, None] * (nu0[:, None] * hf * dudx - Pf[:, 1:]))
        return qn
    src = inspect.getsource(VH.step_RMp)
    at = "    F2s = qs * qs / hs + 0.5 * kh * hs * hs\n"
    assert src.count(at) == 1
    src = src.replace(at, "    hb, qb, Pb = face(h, q, vis[0], K0, H0, vis[1], vis[2], hs[:, 0], qs[:, 0]); vis[0][:, 0] = Pb\n"
                          "    hs = torch.cat([hb[:, None], hs[:, 1:]], 1); qs = torch.cat([qb[:, None], qs[:, 1:]], 1)\n" + at)
    ns = dict(VH.__dict__, face=face, _visc=_visc)
    exec(compile(src, "step_RMp with the source face of forms.py", "exec"), ns)
    VH.step_RMp = ns["step_RMp"]
    VH.PSTEPS["RM"] = ns["step_RMp"]                            # the engine takes its step from this table
