# -*- coding: utf-8 -*-
"""g_run.py (lane design, second sitting): makes the arm rows of the parts on the card and stores them in card\\rows.  A file that exists is not made again, so a job that was cut goes on where it stopped.
Usage (through with_gpu.py): python g_run.py <part> [arguments]
 g1            the first sitting's own test groups 0 to 17 of the four R sets (same trits and inputs) with new noise, 64 bit
 g3 <friction> [groups]   all errors of the budget at once (32 bit; the tables behind the trims and 8 full groups without noise in 64 bit)
 g3b <friction> [rows]   the fixed error of many more rows without noise (32 bit)
 g4 <friction> [groups]   the chosen unit (32 bit; frames and trims in 64 bit)
 g2 [set ...]  the plan's sets in full size, 32 bit, with twins without noise; 8 groups of every set again in 64 bit with the same random numbers
 g5 <friction,..> <scale,..> <first batch> <batches>   far tail: batches of 128 groups, 32 bit
 g6 <friction> [groups]   one slot per activation, long reads (32 bit; frames, clock sizes and trims in 64 bit)
 g6t           table of arms against length, shift and clock size, for the question whether a better trim helps G6
 g7            the fine grid"""
import json
import sys
import time

import numpy as np

from g_common import *                                                              # noqa
import g_common as gc
import g_leap8 as gl

part = sys.argv[1]
t_start = time.time()
FR = (0.85, 0.40)
q_ = lambda ps: "85" if ps == 0.85 else "40"
P7READ = ((42.864, 1),)

if part == "g1":
    for no, name in enumerate(("R-SG-85", "R-SG-40", "R-OO-85", "R-OO-40")):
        gr = list(range(18))
        D = [draw(name, 1, g) for g in gr]
        gc.make("g1_%s_s1" % name, gc.group_rows(fr(name), D, 1.0, 1001000 + no, gr), gr, 1, dict(set=name, kind_number=1, noise_scale=1.0, reads=P7READ), reads=P7READ)
elif part == "g3":
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    fr_ = {}
    for ps in (float(sys.argv[2]),):
        th, s, y0, _ = gc.frame(ps)
        T = gc.Trim(ps)
        fr_["%.2f" % ps] = dict(theta=float(th[0]), step=float(s[0]), trim_table_speed=T.umax, trim_table_density=T.hmin, trim_table_lost=T.lost)
        for ic, cls in enumerate(gc.CLASSES):
            for g0 in range(0, n, 128):
                gr = list(range(g0, min(g0 + 128, n)))
                D = [draw("R-SG-" + q_(ps), 3, 1000 * ic + g) for g in gr]
                e = gc.errors(cls, ps, 3, gr)
                hi = np.stack([d["hi"][:, :, 1] for d in D])                            # [group, cell, arm]
                di = np.where(hi == 1, e["inner_mV"] / gc.SL(1.0), e["inner_mV"] / gc.SL(-0.2))
                do = np.where(hi == 1, e["outer_mV"] / gc.SL(0.2), e["outer_mV"] / gc.SL(1.0))
                tr, nofit = T.cells(e["eps"], hi)
                for it, trim in enumerate(("no", "yes")):
                    kw = dict(eps=e["eps"], width=e["width"], dinner=di + it * tr, douter=do, line=e["line"])
                    meta = dict(friction_ps=ps, tolerances=cls, trim=trim, cells_without_a_shift_within_0p4=nofit if it else 0, rms_shift=float(np.sqrt((tr[tr > 0] ** 2).mean())))
                    nm = "g3_%s_%s_%s" % (q_(ps), cls, trim)
                    k0 = 3000000 + 1000 * int(round(100 * ps)) + 10 * ic + it
                    gc.make(nm + "_free_g%04d" % g0, gc.group_rows(ps, D, 0.0, k0, gr, held=3, **kw), gr, 1, dict(meta, noise_scale=0.0, what="held, clock + (1 + error of the line), 3 slots"), reads=P7READ, real="float")
                    gc.make(nm + "_s1_g%04d" % g0, gc.group_rows(ps, D, 1.0, k0, gr, **kw), gr, 1, dict(meta, noise_scale=1.0), reads=P7READ, real="float")
                    if g0 == 0 and cls == "middle":                                     # full rows without noise for the first 8 groups: is the read of the held arm times the sign of the input the read of the row?
                        kw8 = {k: v[:8] for k, v in kw.items()}
                        gc.make(nm + "_full_g%04d" % g0, gc.group_rows(ps, D[:8], 0.0, k0, gr[:8], **kw8), gr[:8], 1, dict(meta, noise_scale=0.0, what="17 slots with the inputs"), reads=P7READ)
    gc.save_json("g3_frames_%s.json" % q_(ps), dict(what="axis (rad) and step of the held arms on the card (64 bit), one period, and the table behind the trims", frames=fr_, written=gc.now()))
elif part == "g3b":                                                                     # addition to G3: the fixed error of many more rows, without noise: held arms, 2 slots, the second is read
    ps, n = float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2048
    T = gc.Trim(ps)
    for ic, cls in enumerate(gc.CLASSES):
        out = {"no": [], "yes": []}
        f = {k: os.path.join(gc.ROWS, "g3b_%s_%s_%s.npz" % (q_(ps), cls, k)) for k in out}
        if all(os.path.exists(v) for v in f.values()):
            continue
        t1, nofit = time.time(), 0
        for g0 in range(0, n, 128):
            gr = list(range(g0, g0 + 128))
            D = [draw("R-SG-" + q_(ps), 3, 10000 * (ic + 1) + g) for g in gr]
            e = gc.errors(cls, ps, 3, [1000 + g for g in gr])
            hi = np.stack([d["hi"][:, :, 1] for d in D])
            di = np.where(hi == 1, e["inner_mV"] / gc.SL(1.0), e["inner_mV"] / gc.SL(-0.2))
            do = np.where(hi == 1, e["outer_mV"] / gc.SL(0.2), e["outer_mV"] / gc.SL(1.0))
            tr, nf = T.cells(e["eps"], hi)
            nofit += nf
            for it, trim in enumerate(("no", "yes")):
                r = gl.run(gc.group_rows(ps, D, 0.0, 0, gr, held=2, eps=e["eps"], width=e["width"], dinner=di + it * tr, douter=do, line=e["line"]), reads=P7READ, real="float")
                out[trim].append(r["y"][:, 1, 0].reshape(128, 16, 2).astype(np.complex64))
                assert not np.isfinite(r["dead"]).any()
        for k, v in out.items():
            np.savez(f[k], y=np.concatenate(v), info=json.dumps(dict(program="g_leap8.py", engine="card (NVIDIA graphics processor)", number_format="32 bit", friction_ps=ps, tolerances=cls, trim=k, groups=n, trits="sets8.draw(kind 3, group 10000 x (class + 1) + g)", errors="g_common.errors(part 3, group 1000 + g)", cells_without_a_shift_within_0p4=nofit if k == "yes" else 0, made=gc.now())))
        print("%s g3b %.2f ps %s: %d rows of 16 cells, with and without the trim, %.0f s" % (time.strftime("%H:%M:%S"), ps, cls, n, time.time() - t1), flush=True)
elif part == "g4":
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 256
    R3 = ((42.864, 3), (42.864, 2), (42.864, 1))
    fo = {}
    for ps in (float(x) for x in sys.argv[2].split(",")):
        fo = {}
        th, s, y0, r0 = gc.frame(ps, gc.HU, gc.LU_, R3)
        th7, s7, _, _ = gc.frame(ps, reads=R3)
        T = gc.Trim(ps, gc.HU, gc.LU_, R3, 0)
        fo["%.2f" % ps] = dict(theta=th.tolist(), step=s.tolist(), step_of_part_VII_levels=s7.tolist(), reads=R3, speed=float(r0["umax"].max()), density_min=float(r0["hmin"].min()), trim_table_speed=T.umax, trim_table_density=T.hmin, trim_table_lost=T.lost)
        for ic, case in enumerate(("equal", "middle_yes", "middle_no")):
            for g0 in range(0, n, 128):
                gr = list(range(g0, min(g0 + 128, n)))
                D = [draw("R-SG-" + q_(ps), 4, 1000 * (ic > 0) + g) for g in gr]
                kw, meta = {}, dict(friction_ps=ps, case=case, levels_high=gc.HU, levels_low=gc.LU_)
                if ic:
                    e = gc.errors("middle", ps, 4, gr)
                    hi = np.stack([d["hi"][:, :, 1] for d in D])
                    di = np.where(hi == 1, e["inner_mV"] / gc.SL(1.0), e["inner_mV"] / gc.SL(-0.2))
                    tr, nofit = T.cells(e["eps"], hi)
                    kw = dict(eps=e["eps"], width=e["width"], dinner=di + (ic == 1) * tr, douter=e["outer_mV"] / gc.SL(0.2), line=e["line"])
                    meta.update(cells_without_a_shift_within_0p4=nofit if ic == 1 else 0, rms_shift=float(np.sqrt((tr[tr > 0] ** 2).mean())))
                nm = "g4_%s_%s" % (q_(ps), case)
                k0 = 4000000 + 1000 * int(round(100 * ps)) + 10 * ic
                gc.make(nm + "_free_g%04d" % g0, gc.group_rows(ps, D, 0.0, k0, gr, gc.HU, gc.LU_, held=3, **kw), gr, 3, dict(meta, noise_scale=0.0), reads=R3, real="float")
                for sc in (1.0, 2.0):
                    gc.make(nm + "_s%g_g%04d" % (sc, g0), gc.group_rows(ps, D, sc, k0 + int(sc), gr, gc.HU, gc.LU_, **kw), gr, 3, dict(meta, noise_scale=sc), reads=R3, real="float")
        gc.save_json("g4_frames_%s.json" % q_(ps), dict(what="axis (rad) and step of the chosen unit's held arms (64 bit) for reads over 3, 2 and 1 periods that end at 42.864", frames=fo, written=gc.now()))
elif part == "g2":
    FULL = {"R-SG": (64, 32), "R-OO": (64, 32), "U": (32, 0), "S-SG": (32, 16), "B2-SG": (32, 0), "B2-OO": (16, 0), "A8": (16, 0)}
    for name in sys.argv[2:] or list(SETS):
        ps, typ = fr(name), name[:-3]
        tab = gc.clock_table(ps) if typ in ("B2-SG", "B2-OO", "A8") else None
        n1, n2 = FULL[typ]
        gr = list(range(n1))
        D = [draw(name, 2, g, tab) for g in gr]
        k0 = 2000000 + 10 * SETS[name]
        meta = dict(set=name, kind_number=2, friction_ps=ps, reads=P7READ)
        gc.make("g2_%s_s0" % name, gc.group_rows(ps, D, 0.0, k0, gr), gr, 1, dict(meta, noise_scale=0.0), reads=P7READ, real="float")
        gc.make("g2_%s_s1" % name, gc.group_rows(ps, D, 1.0, k0 + 1, gr), gr, 1, dict(meta, noise_scale=1.0), reads=P7READ, real="float")
        if n2:
            gc.make("g2_%s_s2" % name, gc.group_rows(ps, D[:n2], 2.0, k0 + 2, gr[:n2]), gr[:n2], 1, dict(meta, noise_scale=2.0), reads=P7READ, real="float")
        gc.make("g2x64_%s_s1" % name, gc.group_rows(ps, D[:8], 1.0, k0 + 1, gr[:8]), gr[:8], 1, dict(meta, noise_scale=1.0, what="the first 8 groups again in 64 bit with the same random numbers"), reads=P7READ)      # the test of the number format for every set
elif part == "g5":
    b0, nb = int(sys.argv[4]), int(sys.argv[5])
    for b in range(b0, b0 + nb):                                                        # batch after batch, so that a job that is cut leaves every case equally far
        for ps in (float(x) for x in sys.argv[2].split(",")):
            for sc in (float(x) for x in sys.argv[3].split(",")):
                name = "R-SG-" + q_(ps)
                gr = list(range(128 * b, 128 * (b + 1)))
                nm = "g5_%s_s%g_b%03d" % (q_(ps), sc, b)
                if os.path.exists(os.path.join(gc.ROWS, nm + ".npz")):
                    continue
                D = [draw(name, 5, 100000 * int(sc) + g) for g in gr]
                gc.make(nm, gc.group_rows(ps, D, sc, 5000000 + 10 * int(round(100 * ps)) + int(sc), gr), gr, 1, dict(set=name, kind_number=5, group_number_in_draw="100000 x noise scale + group", friction_ps=ps, noise_scale=sc, reads=P7READ), reads=P7READ, real="float")
elif part == "g6":
    ps, n = float(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 128
    NP = (64, 52, 32, 29, 16, 8, 3, 1)                                                  # carrier periods; all reads end together, 4 units before the burst closes; the longest begins 30 units (7.4 ps) after its start
    end = 30.0 + 64 * gc.T0
    RD = tuple((end, k) for k in NP)
    tl = dict(slot=end + 8.0, wend=end + 4.0, reads=RD)
    th, s, y0, r0 = gc.frame(ps, nslot=2, **tl)
    g21 = np.round(np.arange(0, 1.0001, 0.05), 10)
    r = gl.run([gc.row(ps, lv, [x, x]) for lv in (gc.H, gc.L) for x in g21], **tl)
    u = (r["y"][:21, 1] - r["y"][21:, 1]) * np.exp(-1j * th)[None] / s[None]
    tab = gc.clock_table(ps)
    T = gc.Trim(ps)
    S = 8
    cut = lambda d: dict(t=d["t"][:, 1:S + 1], q=d["q"][:, 1:S + 1], g=d["g"][:, 1:S + 1], hi=d["hi"][:, :, 1:S + 1], eps=d["eps"])
    gc.save_json("g6_frames_%s.json" % q_(ps), dict(what="one slot per activation, long reads: axis (rad), step, and the read of a +1 cell against the clock size, at this time line (64 bit)", periods=NP, read_end=end, slot_units=end + 8.0, slot_ps=(end + 8.0) * 0.24735, theta=th.tolist(), step=s.tolist(), g=g21.tolist(), u=u.real.T.tolist(), w=u.imag.T.tolist(),
                                                    speed=float(r["umax"].max()), density_min=float(r["hmin"].min()), written=gc.now()))
    gr = list(range(n))
    for ic, (sd, trim) in enumerate(((0.0, "no"), (0.005, "no"), (0.005, "yes"), (0.01, "no"), (0.01, "yes"))):
        D = [cut(draw("A8-" + q_(ps), 6, 1000 * int(round(200 * sd)) + g, tab)) for g in gr]
        eps, meta = np.zeros((n, 16, 2)), dict(friction_ps=ps, sd_length=sd, trim=trim, slots=S, periods=NP)
        kw = {}
        if sd:
            eps = gc.errors("tight" if sd == 0.005 else "middle", ps, 6, gr)["eps"]
            hi = np.stack([d["hi"][:, :, 0] for d in D])
            tr, nofit = T.cells(eps, hi)
            meta.update(cells_without_a_shift_within_0p4=nofit if trim == "yes" else 0)
            kw = dict(eps=eps, dinner=(trim == "yes") * tr, douter=0 * tr)
        nm = "g6_%s_%s_%s" % (q_(ps), ("%g" % (100 * sd)).replace(".", "p"), trim)
        k0 = 6000000 + 1000 * int(round(100 * ps)) + ic
        gc.make(nm + "_s0", gc.group_rows(ps, D, 0.0, k0, gr, **kw), gr, 8, dict(meta, noise_scale=0.0), real="float", **tl)
        gc.make(nm + "_s1", gc.group_rows(ps, D, 1.0, k0, gr, **kw), gr, 8, dict(meta, noise_scale=1.0), real="float", **tl)
elif part == "g6t":                                                                     # addition to G6: the read of an arm against its length, the shift of its inner gate and the clock size; held arms without noise, 2 slots, 64 bit
    E, Ds, GS = np.round(np.arange(-0.04, 0.0401, 0.005), 10), np.round(np.arange(-0.25, 0.4001, 0.05), 10), np.round(np.arange(0.125, 1.0001, 0.125), 10)
    for ps in FR:
        th, s, y0, _ = gc.frame(ps)
        rows = [gc.row(ps, (lv[0] + d, lv[1], lv[2]), [g, g], eps=e) for lv in (gc.H, gc.L) for e in E for d in Ds for g in GS]
        r = gl.run(rows, reads=P7READ)
        v = (r["y"][:, 1, 0] * np.exp(-1j * th[0]) / s[0]).reshape(2, len(E), len(Ds), len(GS))
        np.savez(os.path.join(gc.ROWS, "g6t_%s.npz" % q_(ps)), v=v, eps=E, shift=Ds, g=GS, step=s[0], theta=th[0], umax=r["umax"].max(1).reshape(v.shape), hmin=r["hmin"].min(1).reshape(v.shape), lost=int(np.isfinite(r["dead"]).sum()), info=json.dumps(dict(program="g_leap8.py", engine="card (NVIDIA graphics processor)", number_format="64 bit", what="order: level set (H, L), length, shift of the inner gate, clock size", made=gc.now())))
        print("%s g6t %.2f ps: %d arms, %.1f s, lost %d" % (time.strftime("%H:%M:%S"), ps, len(rows), r["seconds"], int(np.isfinite(r["dead"]).sum())), flush=True)
elif part == "g7":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 64
    fo = {}
    for ps in FR:
        name = "R-SG-" + q_(ps)
        gr = list(range(n))
        D = [draw(name, 7, g) for g in gr]
        k0 = 7000000 + 10 * int(round(100 * ps))
        for N, hold in ((100, 2), (200, 4), (200, 2)):
            th, s, y0, r0 = gc.frame(ps, N=N)
            fo["%.2f_%d" % (ps, N)] = dict(theta=float(th[0]), step=float(s[0]), steps_per_period=r0["npp"])
            for g0 in range(0, n, 64):
                g1 = gr[g0:g0 + 64]
                gc.make("g7_%s_N%d_h%d_g%04d" % (q_(ps), N, hold, g0), gc.group_rows(ps, D[g0:g0 + 64], 1.0, k0, g1), g1, 1, dict(set=name, kind_number=7, friction_ps=ps, noise_scale=1.0, cells_per_half=N, hold=hold, reads=P7READ), reads=P7READ, N=N, hold=hold, every=4 if N == 100 else 8, real="float")
    gc.save_json("g7_frames.json", dict(what="axis (rad) and step on 100 and 200 cells per half (64 bit)", frames=fo, written=gc.now()))
print("done %s, %.0f s" % (time.strftime("%H:%M:%S"), time.time() - t_start), flush=True)
