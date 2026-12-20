# The source end of both codes with the right number of conditions at every moment.
#
# Both codes of this study impose two conditions at the source end at all times: the density, h = H0(t), and a viscous stress of zero.
# The equations (density h, flow q, viscous stress P; fluid speed u = q/h) carry three waves at the end x = 0, with speeds l that solve
#     l^3 - 2 u l^2 - (c^2 + k - u^2) l + k u = 0,      c^2 = K h,   k = nu0/tau_ee:
# a fast wave each way, near u + sqrt(c^2 + k) and u - sqrt(c^2 + k), and a slow one with the sign of u.  A wave that enters the cell
# needs a condition, a wave that leaves must not have one.  So two conditions are right while fluid flows in (u > 0), and only one while
# it flows out (u < 0).  Which one the contact then keeps is a choice of the model; both natural choices are here:
#     density    while fluid flows out:  h = H0
#     pressure   while fluid flows out:  K h^2/2 - P = K H0^2/2   (the contact presses on the fluid with the pressure of the density H0)
# While fluid flows in both have h = H0 and P = 0.
#
# First code (values at nodes): the ghost values of u and P in the stress terms continue the inside in a straight line while fluid flows
# out (odd mirror of P as in every run otherwise); for "pressure" the density of the source node follows the stress there, with the
# stiffness of that node at the same time level, also while a gate level switches.
# Second code (values in cells): the state (h, q, P) on the face x = 0 is built from the state inside, continued in a straight line to the
# face, plus the waves that enter; their amplitudes follow from the conditions.  (The shortcut of the first code, a ghost value for u,
# is not stable in the second: one of four test rows blew up.)
# The files of both codes are unchanged; the functions below replace parts of them in memory.  Orchestrating session, 20 December 2026.
import inspect
import torch


def first(G, form):
    """G = the module gain/code/ha/g_engine.py; form = density | pressure"""
    assert form in ("density", "pressure")
    as_used, stiffness = G.GSim._bc, G.GSim._hsK

    def _hsK(self, s):                                          # keeps the stiffness of the source node at the last two time levels: run()
        hs, K = stiffness(self, s)                              # asks for the next level once per step, before its three calls of _bc,
        self.Ks = (self.Ks[1] if hasattr(self, "Ks") else K[..., 1], K[..., 1]); self.calls = 0      # which stand at this, the next and the next level
        return hs, K

    def _bc(self, h, q, clamp):
        if form == "pressure":
            assert self.hook is None                            # an observer may call _hsK itself
            K = self.Ks[min(self.calls, 1)]; self.calls += 1
            clamp = torch.where(q[..., 1] < 0, torch.sqrt(clamp ** 2 + 2 * self.Pi[..., 1] / K), clamp)
        as_used(self, h, q, clamp)

    def _u_visc(self, q, h):                                    # called before _pi_ghost in both stages of a step
        uu = q / h; self.out = q[..., 1] < 0
        uu[..., 0] = torch.where(self.out, 2 * uu[..., 1] - uu[..., 2], uu[..., 0])
        return uu

    def _pi_ghost(self, Pi):
        N = self.N
        Pi[..., 0] = torch.where(self.out, 2 * Pi[..., 1] - Pi[..., 2], -Pi[..., 2]); Pi[..., N + 2] = Pi[..., N]
    G.GSim._bc, G.GSim._u_visc, G.GSim._pi_ghost, G.GSim._hsK = _bc, _u_visc, _pi_ghost, _hsK


def second(VH, form):
    """VH = the module phase/code/va_h_core.py; form = density | pressure"""
    assert form in ("density", "pressure")

    def face(h, q, Pf, K, H0, nu0, tee):
        hi, qi, Pi = 1.5 * h[:, 0] - 0.5 * h[:, 1], 1.5 * q[:, 0] - 0.5 * q[:, 1], 2 * Pf[:, 1] - Pf[:, 2]
        u = qi / hi; c2 = K * hi; k = nu0 / tee; D = k + c2 - u * u
        l = u + torch.sqrt(c2 + k)                              # the fast wave into the cell
        for _ in range(4):
            l = l - (l ** 3 - 2 * u * l ** 2 - D * l + k * u) / (3 * l ** 2 - 4 * u * l - D)
        s = k / D                                               # the slow wave, speed s u
        for _ in range(4):
            s = s - (s ** 3 * u ** 2 - 2 * s ** 2 * u ** 2 - D * s + k) / (3 * s ** 2 * u ** 2 - 4 * s * u ** 2 - D)
        Pl, Ps = -k * (1 - u / l), -k * (1 - 1 / s)             # the stress that a unit of density carries in either wave
        one = H0 - hi                                           # out: the amplitude of the fast wave, one condition
        if form == "pressure":
            for _ in range(4):
                one = one - (0.5 * K * (hi + one) ** 2 - (Pi + Pl * one) - 0.5 * K * H0 ** 2) / (K * (hi + one) - Pl)
        b2 = -(Pi + Pl * (H0 - hi)) / (Ps - Pl); a2 = (H0 - hi) - b2    # in: both amplitudes, two conditions
        inn = u > 0; a = torch.where(inn, a2, one); b = torch.where(inn, b2, torch.zeros_like(b2))
        return hi + a + b, qi + l * a + s * u * b, torch.where(inn, torch.zeros_like(Pi), Pi + Pl * a)

    def _visc(hn, qn, H0, J, dxc, dtc, Pf, nu0, tee):           # as in the file, but the stress on the source face is the one of face()
        qn = qn + dtc * (Pf[:, 1:] - Pf[:, :-1]) / dxc
        U = torch.cat([qn / hn, (J / hn[:, -1])[:, None]], 1); Hh = torch.cat([hn, hn[:, -1:]], 1)
        Pf[:, 1:].add_(dtc / tee[:, None] * (nu0[:, None] * 0.5 * (Hh[:, 1:] + Hh[:, :-1]) * (U[:, 1:] - U[:, :-1]) / dxc - Pf[:, 1:]))
        return qn
    src = inspect.getsource(VH.step_RMp); at = "    F2s = qs * qs / hs + 0.5 * kh * hs * hs\n"; assert src.count(at) == 1
    src = src.replace(at, "    hb, qb, Pb = face(h, q, vis[0], K0, H0, vis[1], vis[2]); vis[0][:, 0] = Pb\n"
                          "    hs = torch.cat([hb[:, None], hs[:, 1:]], 1); qs = torch.cat([qb[:, None], qs[:, 1:]], 1)\n" + at)
    ns = dict(VH.__dict__, face=face, _visc=_visc); exec(compile(src, "step_RMp with the source face of source_forms.py", "exec"), ns)
    VH.step_RMp = ns["step_RMp"]
