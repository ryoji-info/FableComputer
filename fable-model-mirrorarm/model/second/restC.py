# -*- coding: utf-8 -*-
"""Lane C's arms (designs_C.json) before their rows with noise: thermal noise at rest at both bit levels, W = 1 um, no clock, read of part A.
usage: restC.py lin     (processor) linear value from this code's own step (lin2.LinStep), writes restC_lin.json
       restC.py run     (card, through with_gpu.py) 64 rows per state, 10 slots, seeds S = 97; writes raw2\\restC_<set>.npz
       restC.py read    compares: own linear value, lane C's linear value (design_choice.json, noise_read_1um_bit0 / bit1), rows in time; writes restC.json"""
import json, math, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); torch.set_grad_enabled(False); torch.set_num_threads(2)
import cell2b as B, cell2 as M, stage1b as S, kwide as KW                    # kwide (19:22 JST): K of the time step right for rest densities up to 2.0; the first run of MC1 (files with _oldK) had Part VI's polynomial outside its range
DES = json.load(open(os.path.join(HERE, "designs_C.json"))); N = 64
arm = lambda d, b, **k: M.row({g: [v[b]] for g, v in d["bit"].items()}, gc=d["gc"], lc=d["lc"], W=1.0, **k)

if sys.argv[1] == "lin":
    import lin2 as L
    out = []
    for d in DES:
        for b in (0, 1):
            g = M.mirror(480, tuple(d["lengths"])); KW.widen(g, [{k: x[b] for k, x in d["bit"].items()}]); a = L.LinStep(g, arm(d, b, seed=1)); v = a.noise(); s = np.sqrt(v.sum(2)); out.append(dict(name=d["name"], bit=b, odd=dict(zip(L.OUTS, s[:, 2].tolist())), even_wave=float(s[3, 3]), slowest=a.slowest))
            print("%s bit %d: linear, own step, 480 cells: odd part cell %.6f, face %.6f, V/K %.6f, wave (read of part A) %.6f; even part %.6f; slowest decay rate %.4f" % (d["name"], b, *s[:, 2], s[3, 3], a.slowest), flush=True)
    M.save(os.path.join(HERE, "restC_lin.json"), out)
elif sys.argv[1] == "run":
    import cell2b_gpu as G
    for i, d in enumerate(DES):
        f = os.path.join(S.RAW, "restC_%s.npz" % d["name"]); i += 2 if os.path.exists(f.replace(".npz", "_oldK.npz")) else 0
        if os.path.exists(f):
            continue
        g = M.mirror(480, tuple(d["lengths"])); KW.widen(g, [{k: x[b] for k, x in d["bit"].items()} for b in (0, 1)], M.log); R = [arm(d, b, seed=S.seed(97, 10000 * i + 1000 * b + j)) for b in (0, 1) for j in range(N)]; k = G.Kernel2B(g, R); o = k.run(10 * M.SLOT + 1.0, M.log)
        np.savez(f + ".tmp.npz", t=o["t"], dt=o["dt"], finite=o["finite"], hw=k.T.hw, kw=k.T.kw, sw=k.T.sw, cells=480, **{x: o[x].astype(np.float32) for x in S.NOISE_KEYS}); os.replace(f + ".tmp.npz", f)
        M.log("%s: %d rows, m needed %d, %.0f s, finite %s, smallest density %.3f, largest speed %.3f" % (d["name"], len(R), k.T.m_need, o["seconds"], bool(o["finite"].all()), np.nanmin(o["low"]), np.nanmax(o["umax"]))); k.close()
else:
    ch = {d["name"]: d["expected"] for d in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mirror", "design_choice.json")))["designs"]}; li = {(r["name"], r["bit"]): r for r in json.load(open(os.path.join(HERE, "restC_lin.json")))}; out = []
    P = []; print = P.append
    print("| arm, bit | rows in time, W = 1 um | own linear value | ratio | lane C's linear value | ratio | one standard deviation | reads | passed against the own linear value (3 % + 2 standard deviations) |\n|---|---|---|---|---|---|---|---|---|")
    for d in DES:
        q, tb = S.load("restC_%s" % d["name"])
        for b in (0, 1):
            v, n, lag = S.rms(q, tb, slice(b * N, (b + 1) * N), lambda x, y: 0.5 * (x - y)); e = 0.5 / math.sqrt(n); l = li[d["name"], b]["odd"]["wave"]; c = ch[d["name"]]["noise_read_1um_bit%d" % b]; ok = abs(v["plan"] / l - 1) < 0.03 + 2 * e
            out.append(dict(name=d["name"], bit=b, rms=v["plan"], own_linear=l, lane_C=c, chance=e, reads=n, passed=ok, cell=v["cell"])); print("| %s, %d | %.6f | %.6f | %.4f | %.6f | %.4f | %.4f | %d | %s |" % (d["name"], b, v["plan"], l, v["plan"] / l, c, v["plan"] / c, e, n, "yes" if ok else "NO"))
    M.save(os.path.join(HERE, "restC.json"), out)
    t = "\n".join(P); sys.stdout.write(t + "\n"); open(os.path.join(HERE, "logs", "restC_read.md"), "w", encoding="utf-8").write(t + "\n")
