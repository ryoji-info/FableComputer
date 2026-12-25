# -*- coding: utf-8 -*-
"""Further runs of the subagent "gap", 23 December 2026.  No file of the package is changed.

  ghost_pressure <cells>    second code: the right number with the PRESSURE kept while the density still belongs to the ghost cell (place "outside"): there the ghost cell holds
                            sqrt(H0^2 + 2 P/K) while fluid flows out, P the stress at x = 0 continued from the inside.  So the order "number first" exists for this choice too.
                            Held states, 3 slots, as gap_second.py.                                        -> raw_second_ghostp_<cells>.json
  section8_second           Section 8 of Part VI, second code: the steady shift that a wave leaves in a following cell (phase/code/r3_b1.py) and in its own cell
                            (phase/code/r2_q9.py), as published and with all corrections, density or pressure kept    -> section8_second.json
  section8_more             the following cell with every end right and amplitudes between 0.10 and 0.21                  -> section8_more.json
  section8_small            the same with the amplitudes 0.02 and 0.05                                                  -> section8_small.json
  section8_first            the same for the first code's own-cell numbers (gain/code/ha/g2_cw.py)                    -> section8_first.json
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np                                                              # noqa: E402


def put(name, obj):
    fn = os.path.join(HERE, name); json.dump(obj, open(fn + ".tmp", "w"), indent=0); os.replace(fn + ".tmp", fn); print("stored", fn, flush=True)


def ghost_pressure(cells):
    import torch
    import gap_second as S
    torch.set_num_threads(2)

    class GhostP(S.Ghost):
        def ends(self, h, q, K0, H0, vis):
            Pf = vis[0]; out = 1.5 * q[:, 0] - 0.5 * q[:, 1] < 0; P0 = 2 * Pf[:, 1] - Pf[:, 2]
            Pf[:, 0] = torch.where(out, P0, torch.zeros_like(P0))
            Hg = torch.where(out, torch.sqrt((H0 * H0 + 2 * P0 / K0).clamp(min=1e-12)), H0)
            return Hg, Hg * q[:, 0] / h[:, 0]
    V = [dict(place="outside", number="pressure", drain=d, ghostq="speed") for d in ("outside", "end")]
    items = [(v, s) for v in V for s in S.STATES]; rows = [dict(S.C.row(s, c, f, nslot=3), **dict(v, number="one")) for v, (_, f, c, s) in items]
    t0 = time.time(); eng = S.GhostEngine(rows, dev="cpu", ncell=cells); eng.ends = GhostP(eng.B, "cpu", None, None, [v["drain"] for v, _ in items])
    res = eng.run(3 * S.P.SLOT + 1.0, log=S.C.log); Z, um, _ = S.C.read_rows(eng, res, 3)
    out = [dict(v, state=n, bias=f, clock=c, level=s, Z=[[[z.real, z.imag] for z in zk] for zk in Z[i]], umax=float(res["um"][i].max()), umax_x0=None, bad=bool(res["bad"][i])) for i, (v, (n, f, c, s)) in enumerate(items)]
    put("raw_second_ghostp_%d.json" % cells, dict(what="ghostp", cells=cells, m=eng.m, dt=eng.dt, nsteps=res["nsteps"], seconds=time.time() - t0, read_ends=S.C.RT, slot=S.P.SLOT, device="cpu", rows=out))


def section8_second(T=250.0):
    import torch
    import gap_second as S
    torch.set_num_threads(2); C, P, R3 = S.C, S.P, S.R3; from va_h_core import TP
    base = [dict(kind="next cell", bias=f, amp=a, mode="clamp") for f in (0.0, 0.3, 0.5, 0.7) for a in (0.10, 0.20)] + [dict(kind="own cell", bias=0.7, amp=a, mode="tg") for a in (0.0197, 0.040)]
    pub = [b for b in base if (b["kind"], b["bias"], b["amp"]) in (("next cell", 0.3, 0.20), ("next cell", 0.7, 0.10)) or b["kind"] == "own cell"]
    row = lambda b: C.row(0.0, b["amp"], b["bias"], nslot=1, win=False, mode=b["mode"])
    jobs = [("published", pub, dict(place="outside", number="two", drain="outside", ghostq="speed")), ("density", base, dict(place="x0", number="one", drain="end", time="mid")), ("pressure", base, dict(place="x0", number="pressure", drain="end", time="mid"))]
    out = dict(T=T, rows=[]); g = P.grid(P.G1(), 240); dsel = torch.tensor(g["x"] > P.G1()["b1"] / P.L_NM)
    for batch in ([jobs[0]], jobs[1:]):
        items = [(name, b, v) for name, bb, v in batch for b in bb]; rows = [dict(row(b), **v) for _, b, v in items]; t0 = time.time()
        eng = S.GhostEngine(rows, dev="cpu", ncell=240, m=1751) if batch[0][0] == "published" else S.x0_engine(rows, 240, m=1751)
        nst = int(math.ceil(T / eng.dt)); n8 = int(round(8 * TP / eng.dt)); acc = [torch.zeros(3, eng.B, dtype=torch.float64) for _ in range(2)]; top = torch.zeros(eng.B, dtype=torch.float64)
        for s in range(nst):
            eng.step(s % R3.BLK); k = nst - s
            if s % R3.BLK == R3.BLK - 1 or s == nst - 1:
                top = torch.maximum(top, eng.um); eng.um.zero_()
            if k <= 2 * n8:
                a = acc[0 if k <= n8 else 1]; h = eng.h; a[0] += h[:, -1] - 1; a[1] += h.mean(1) - 1; a[2] += h[:, dsel].mean(1) - 1
            if s % (nst // 10) == 0:
                C.log("section 8: %3.0f %%, %.0f s" % (100 * s / nst, time.time() - t0))
        fin = (torch.isfinite(eng.h).all(1) & (eng.h.amin(1) > 1e-6)).tolist(); uf = eng.uf.tolist() if hasattr(eng, "uf") else [None] * eng.B
        for i, (name, b, v) in enumerate(items):
            now, old = [(x[:, i] / n8).tolist() for x in acc]
            out["rows"].append(dict(b, ends=name, drain=now[0], cell_mean=now[1], drain_side_S=now[2], before=old, umax=float(top[i]), umax_x0=uf[i], finite=fin[i], usable=bool(top[i] <= 0.429 and fin[i])))
            print("%-9s %-9s bias %.1f amplitude %.4f: drain %+.5f (before %+.5f), cell %+.5f, largest speed %.4f, at x = 0 %s, finite %s" % (name, b["kind"], b["bias"], b["amp"], now[0], old[0], now[1], float(top[i]), uf[i], fin[i]), flush=True)
        put("section8_second.json", out)


def section8_more(T=250.0, items=None, name="section8_more.json"):
    """the following cell again with every end right and amplitudes between 0.10 and 0.20: how large a shift stays under the ceiling, 0.429?"""
    import torch
    import gap_second as S
    torch.set_num_threads(2); C, R3 = S.C, S.R3; from va_h_core import TP
    items = items or [("density", 0.0, 0.18), ("density", 0.0, 0.19), ("density", 0.3, 0.16), ("density", 0.3, 0.17), ("density", 0.3, 0.18), ("density", 0.3, 0.19), ("density", 0.5, 0.14), ("density", 0.5, 0.15), ("density", 0.5, 0.16), ("pressure", 0.3, 0.21), ("pressure", 0.5, 0.16)]
    rows = [dict(C.row(0.0, a, f, nslot=1, win=False, mode="clamp"), place="x0", number="one" if n == "density" else "pressure", drain="end", time="mid") for n, f, a in items]
    eng = S.x0_engine(rows, 240, m=1751); nst = int(math.ceil(T / eng.dt)); n8 = int(round(8 * TP / eng.dt)); acc = torch.zeros(2, eng.B, dtype=torch.float64); top = torch.zeros(eng.B, dtype=torch.float64); t0 = time.time()
    for s in range(nst):
        eng.step(s % R3.BLK)
        if s % R3.BLK == R3.BLK - 1 or s == nst - 1:
            top = torch.maximum(top, eng.um); eng.um.zero_()
        if nst - s <= n8:
            acc[0] += eng.h[:, -1] - 1; acc[1] += eng.h.mean(1) - 1
        if s % (nst // 5) == 0:
            C.log("section 8, more: %3.0f %%, %.0f s" % (100 * s / nst, time.time() - t0))
    out = [dict(kind="next cell", ends=n, bias=f, amp=a, drain=float(acc[0, i] / n8), cell_mean=float(acc[1, i] / n8), umax=float(top[i]), finite=bool(torch.isfinite(eng.h[i]).all())) for i, (n, f, a) in enumerate(items)]
    for r in out:
        print(r, flush=True)
    put(name, dict(T=T, cells=240, seconds=time.time() - t0, rows=out))


def section8_small():
    """the small amplitudes of Figure 12 (0.02 and 0.05) with every end right"""
    section8_more(items=[(n, f, a) for n in ("density", "pressure") for f in (0.0, 0.3, 0.5, 0.7) for a in (0.02, 0.05)], name="section8_small.json")


def section8_first(N=99, npp=400):
    import gap_first as A
    A.torch.set_num_threads(2); G, L, E = A.G, A.C.L, A.C.E; J = 0.7 * 0.1195; amps = (0.0197, 0.040)
    V = [("published", dict(number="two", zero=False, mirror="even")), ("density", dict(number="one", zero=True, mirror="mass")), ("pressure", dict(number="pressure", zero=True, mirror="mass"))]
    items = [(n, v, a) for n, v in V for a in amps]; A.FLAGS[:] = [v for _, v, _ in items]; B = len(items); amp = np.array([a for _, _, a in items]); t0 = time.time()

    def gsw(t):
        r = np.clip((t - 150.0) / 4.0, 0, 1); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = amp[None] * (0.5 * (1 - np.cos(np.pi * r)) * np.sin(E.W0 * t))[:, None]; return g
    sim = A.GapSim(N, npp, ["G1"] * B, J=[J] * B, C=1, visc=True, dec=max(1, npp // 150), gsw=gsw, yref=True, **L.mat([True] * B, B))
    sim.run(int(math.ceil(400.0 / sim.dt))); nst = int(round(8 * E.TC / sim.dt)); acc = np.zeros((2, B)); cnt = [0]

    def hook(s, h, q):
        x = h[:, 0, 1:N + 2]; acc[0] += (x[:, -1] - 1).cpu().numpy(); acc[1] += (x.mean(dim=1) - 1).cpu().numpy(); cnt[0] += 1
    sim.hook = hook; sim.run(nst); acc /= cnt[0]
    out = [dict(kind="own cell", ends=n, bias=0.7, amp=a, drain=float(acc[0][i]), cell_mean=float(acc[1][i]), umax=float(sim.umax_np()[i, 0]), dead=bool(sim.dead[i])) for i, (n, _, a) in enumerate(items)]
    for r in out:
        print(r, flush=True)
    put("section8_first.json", dict(cells=N, npp=npp, seconds=time.time() - t0, rows=out))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("ghost_pressure", "section8_second", "section8_more", "section8_small", "section8_first"):
        sys.exit(__doc__)
    dict(ghost_pressure=ghost_pressure, section8_second=section8_second, section8_more=section8_more, section8_small=section8_small, section8_first=section8_first)[a[0]](*[int(x) for x in a[1:]])
