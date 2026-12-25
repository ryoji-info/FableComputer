# -*- coding: utf-8 -*-
"""Extra check, second sitting: do margin, spread and F of rows with a clock and thermal noise change with the grid when the read is that of part A?
Quarter cell: the bridge sets QB0, QB150, QV150 at their clocks on 480 cells (twice the plan's grid, half the time step), 32 pairs at scale 1.
Mirrored arm: M50, M220, MC1, MC2 at their chosen clocks on 240 cells (half the plan's grid; 960 cells do not fit the kernel), 32 pairs at scale 1.
Compared with the 64 test pairs at scale 1 on the plan's grid, at the frozen read end; axes from each grid's own noise-free pair (rules 2 to 5 of Appendix C).
Seeds: S = 95 (quarter), 96 (M50, M220), 98 (MC1, MC2); 100,000 x number of the set, 10 x pair + arm.

usage: gridcheck.py run      (through with_gpu.py)  -> raw2\\gridcheck.json
       gridcheck.py read"""
import json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import driveb as D
R = D.R; F = os.path.join(HERE, "raw2", "gridcheck.json"); NP = 32; Q = ("QB0", "QB150", "QV150"); MI = ("M50", "M220"); MC = tuple(n for n in ("MC1", "MC2") if n in D.SETS)


def rows(names, S, clocks):
    return [dict(set=n, what="grid", clock=clocks[n], scale=sc, pair=p, arm=a, seed=None if sc == 0 else 700000000 + 10000000 * S + 100000 * i + 10 * p + "AB".index(a), W_um=None if sc == 0 else D.W1)
            for i, n in enumerate(names) for sc, m in ((0, 1), (1, NP)) for p in range(m) for a in "AB"]


def run():
    import torch
    torch.set_grad_enabled(False); torch.set_num_threads(2)
    import cell2b as B, cell2b_gpu as G, kwide as KW
    M = B.M; out = []; clocks = {n: json.load(open(os.path.join(D.OUT, "choice_%s.json" % n)))["clock"] for n in Q + MI + MC}
    todo = [(MI, 96, M.mirror(240), 1751)] + ([(MC, 98, M.mirror(240, tuple(D.SETS[MC[0]]["lengths"])), 1751)] if MC else []) + [(Q, 95, M.quarter(480), 3502)]
    for names, S, g, m in todo:
        KW.widen(g, [{k: v[b] for k, v in D.SETS[n]["bit"].items()} for n in names for b in (0, 1)], M.log)
        rr = rows(names, S, clocks); k = G.Kernel2B(g, [D.model_row(M, D.SETS[r["set"]], r, D.BITS[r["arm"]]) for r in rr], m=m, nslot=17); assert k.T.m_need <= m; o = k.run(17 * M.SLOT + 1.0, M.log); z = B.reads(o, k.T, 17, D.READS)
        bad = (~(o["low"] > 0) | ~np.isfinite(o["yr"])).any(0)
        for i, r in enumerate(rr):
            out.append(dict(r, cells=g.n, failed=bool(bad[i]), umax=float(o["umax"][:, i].max()), umax_40fs=float(o["u40"][:, i].max()), density_min=float(o["low"][:, i].min()), **{("Z" if v == "plan" else "Z_" + v): D.pack(B.output(z[v][i], g)) for v in ("plan", "part6")}))
        M.log("%s: %d rows on %d cells, %d steps, %.0f s, failed %d" % (", ".join(names), len(rr), g.n, o["nsteps"], o["seconds"], int(bad.sum()))); k.close()
        json.dump(dict(finished=time.strftime("%Y-%m-%d %H:%M:%S"), rows=out), open(F + ".tmp", "w")); os.replace(F + ".tmp", F)


def read():
    d = json.load(open(F)); E = {}; S = D.stored(); res = []
    for r in d["rows"]:
        for zk in ("Z", "Z_part6"):
            z = np.array(r[zk], float); r[zk] = (z[..., 0] + 1j * z[..., 1]).T
        E[r["set"], r["scale"], r["pair"], r["arm"]] = r
    P = ["| set, clock, read end | read | cells | wave for unequal bits | margin SUM / CARRY | spread SUM / CARRY | F SUM / CARRY | largest speed noise-free; thermal at any point and step, 40-fs average | wrong SUM / CARRY / OR of |", "|---|---|---|---|---|---|---|---|---|"]
    for n in MI + MC + Q:
        if (n, 0, 0, "A") not in E:
            continue
        fz = json.load(open(os.path.join(D.OUT, "choice_%s.json" % n))); j, c, st = fz["j"], fz["clock"], D.SETS[n]; other = [E[n, sc, p, a] for sc, m in ((0, 1), (1, NP)) for p in range(m) for a in "AB"]; assert other[0]["clock"] == c
        plan = [S.get(D.key(r)) for sc, w in ((0, "tune"), (1, "test")) for r in D.rows_of(st, w, sc, c)]
        for zk in ("Z", "Z_part6"):
            for lab, rr in (("240" if st["geometry"] == "quarter" else "480", plan), (str(other[0]["cells"]), other)):
                if any(r is None for r in rr):
                    continue
                nf = R.ports(rr[0][zk], rr[1][zk], j); ax = R.axes(*nf); good = [(a, b) for a, b in zip(rr[2::2], rr[3::2]) if not (a["failed"] or b["failed"])]; q = R.count(ax, nf, [R.ports(a[zk], b[zk], j) for a, b in good]); z = rr[1][zk][j][1:]; u = abs(z[R.b == 1].mean() - z[R.b == 0].mean())
                res.append(dict(set=n, read=zk, cells=int(lab), unequal=float(u), margin=[ax["m_S"], ax["m_C"]], spread=q["spread"][:2], F=q["F"][:2], n=q["n"], wrong=q["wrong"], umax_noise_free=max(rr[0]["umax"], rr[1]["umax"]), umax=max(r["umax"] for p in good for r in p), umax_40fs=max(r["umax_40fs"] for p in good for r in p)))
                x = res[-1]; P.append("| %s, %.3f, %.3f | %s | %s | %.4f | %.4f / %.4f | %.5f / %.5f | %.2f / %.2f | %.4f; %.3f, %.3f | %d / %d / %d of %d |" % (n, c, fz["read_end"], "part A" if zk == "Z" else "Part VI's y", lab, u, *x["margin"], *x["spread"], *x["F"], x["umax_noise_free"], x["umax"], x["umax_40fs"], *q["wrong"], q["n"]))
    t = "\n".join(P); print(t); open(os.path.join(HERE, "logs", "gridcheck.md"), "w", encoding="utf-8").write(t + "\n"); json.dump(res, open(os.path.join(HERE, "gridcheck_read.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    run() if sys.argv[1] == "run" else read()
