# -*- coding: utf-8 -*-
"""Step 6, proof of the labels of the parts B2 and B3: some of the runs whose phasors per period are stored are begun again on the processor with the driver's module (cell3.py, array version; the
driver ran them on the card with its kernel), but with rows built from the plan's numbers.  Compared: the first periods' phasors, and for B3 the outputs of one slot.
    proof_B.py pump              B2: stored pumped state S plus and minus the wave, three carrier periods with the stored factors between them; controls marked with a star: one thing changed
    proof_B.py <cell>:<law>      B3 (run_B, cell_W; M, G): 30 periods from rest with the pump, even part, wave put in, three periods; then one slot from rest with the inputs 0.01 at 0 and 90 degrees
                                 -> proof_B_<job>.json, printed log"""
import json, math, os, sys, time
import numpy as np
import torch
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second"))
import cell3 as C

torch.set_num_threads(2); torch.set_grad_enabled(False); HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "second", "b_raw"); T0 = C.T0; W0 = C.W0; TAU = {"85": 3.4359, "40": 1.6169}; JOB = sys.argv[1]; out = []; tic = time.time()
say = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)


def period(k):
    """one carrier period from the clock's time 0; phasors of the read 1.5 at the right and left end, own fit (constant, 1 and 2 THz, exact means of the four samples of a record), and the driver's"""
    o = k.run(T0 - 0.5 * C.BLK * k.dt); own = []; t, dt = o["t"], o["dt"]; s = t[:, None] - 8 * dt * np.array([3, 2, 1, 0])[None] + 0.5 * dt; A = np.stack([np.ones(len(t))] + [f(j * W0 * s).mean(1) for j in (1, 2) for f in (np.sin, np.cos)], 1); fit = lambda x: (lambda c: c[1] + 1j * c[2])(np.linalg.lstsq(A, x, rcond=None)[0]); q = 1j * W0; nus = 0.01544 * q / (1 + 0.3356 * q)
    for e, (a, b) in enumerate((("ar", "br"), ("al", "bl"))):
        K, hs = k.T.kw[:, 0, e], k.T.hw[:, 0, e]; own.append((K * fit(o[a]) - fit(o[b]) / hs) / (K + nus / hs))      # no 1-THz voltage at the wall: the pump is at 2 THz
    return o, np.stack(own, 1), C.phasor(o, k.T, "y", 0.0, T0, 0)


if JOB == "pump":
    g = C.quarter(240, (109.967, 68.936, 109.967), stack=(2.0, 2.0, 2.0), k_edge=10.0); n = g.n; x = g.x / (n * g.dx)
    PICK = [("slow_M", None, [(0.14, 0, "85"), (0.145, 0, "85"), (0.27, 20, "85"), (0.275, 0, "40"), (0.32, 57.2, "85"), (0.30, 150, "85")]), ("slow_G", None, [(0.275, 0, "85"), (0.28, 0, "85"), (0.36, 20, "85"), (0.33, 57.2, "85"), (0.29, 150, "85"), (0.39, 0, "40")]), ("nctl_M", "in", [(0.145, 0, "85"), (0.1475, 0, "85"), (0.26, 0, "40")]), ("nctl_G", "in", [(0.275, 0, "85"), (0.285, 0, "85"), (0.395, 0, "40")])]
    for name, branch, cases in PICK:
        d = np.load(os.path.join(RAW, "b2_%s.npz" % name)); law = str(d["law"]); R = []; lab = []
        for p, r, t in cases:
            i = [j for j in range(len(d["p"])) if abs(d["p"][j] - p) < 1e-9 and abs(d["R"][j] - r) < 1e-9 and str(d["tau"][j]) == t]; assert len(i) == 1, (name, p, r, t, i); i = i[0]; assert not d["lost"][i], (name, p, r, t, "lost"); lab.append((i, "%s p %.4f, %g ohm um, 0.%s ps" % (name, p, r, t), "", dict(p=p, R=r, tau=t)))
        i, l, _, v = lab[0]; lab += [(i, l, "p + 0.0025", dict(v, p=v["p"] + 0.0025)), (i, l, "friction %s" % ("0.40" if v["tau"] == "85" else "0.85"), dict(v, tau="40" if v["tau"] == "85" else "85")), (i, l, "1 ohm um in series", dict(v, R=1.0))]
        for law_ in (law, "G" if law == "M" else "M"):
            L = lab if law_ == law else [(i, l, "law " + law_, v) for i, l, c, v in lab[:2]]; rows = [C.row(dict(Ss=[0.0]), [("Ss", 2, v["p"], 0.0), ("Sd", 2, v["p"], 180.0)], "P", law=law_, R=v["R"], tau=TAU[v["tau"]], env=("on", "on")) for _, _, _, v in L for _ in range(4)]; N = len(L); idx = [i for i, _, _, _ in L]; S = d["S"][idx]; a0 = d["a0"][idx]
            D = np.zeros((N, 2, 3, n + 1)); D[:, 0, 0, :n] = np.sin(0.5 * math.pi * x) * a0[:, None]; D[:, 1, 1, :n] = 0.5 * np.cos(0.5 * math.pi * x) * a0[:, None]; err = np.zeros((3, N, 2)); eo = np.zeros((3, N, 2)); ty = np.zeros((3, N, 2)); move = None
            for q in range(3):
                X = (S[:, None, None] + np.stack([D, -D], 2)).reshape(4 * N, 3, n + 1); k = C.Cell3(g, rows, m=1760, state=X, branch=branch); o, own, drv = period(k); st = k.state(); st = np.asarray(st).reshape(N, 2, 2, 3, n + 1); z = drv[:, 0].reshape(N, 2, 2); zo = own[:, 0].reshape(N, 2, 2); Z = 0.5 * (z[..., 0] - z[..., 1]); Zo = 0.5 * (zo[..., 0] - zo[..., 1]); err[q] = np.abs(Z - d["Z"][q, idx]) / a0[:, None]; eo[q] = np.abs(Zo - d["Z"][q, idx]) / a0[:, None]; D = 0.5 * (st[:, :, 0] - st[:, :, 1]) * d["F"][q, idx][:, :, None, None]
                if q == 0: E = 0.5 * (st[:, :, 0] + st[:, :, 1])[:, 0]; move = np.abs(E - S)[:, 0, :n].max(1)
            for j, (i, l, c, v) in enumerate(L):
                out.append(dict(row=l, control=c, law=law_, largest=float(err[:, j].max()), largest_own_fit=float(eo[:, j].max()), pumped_state_moves=float(move[j]), stored_rest=float(d["rest"][i]))); print("%s %-44s %-20s phasors of the wave in periods 1 to 3, both starts, over its size: largest difference %.1e (own fit %.1e); the pumped state moves by %.1e in one period (stored rest %.1e)" % ("*" if c else " ", l, c, err[:, j].max(), eo[:, j].max(), move[j], d["rest"][i]), flush=True)
        say(name, "%.0f s" % (time.time() - tic))
else:
    name, law = JOB.split(":"); c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "common", "plan2_values.json"), encoding="utf-8"))["pumped_cells"][name]; l = c["half_lengths_nm"]; st = (l["Si"], l["gap"], l["So"]); d = np.load(os.path.join(RAW, "b3_%s_%s.npz" % (name, law))); n = int(d["cells"]); m, ms = int(d["m"]), int(d["slot_m"]); g = C.mirror(n, st, stack=tuple(c["stack_nm"]), k_edge=10.0); n = g.n
    row = lambda s, env, extra=(): C.row({k: [v] for k, v in c["levels"].items()}, [(v["electrode"], v["THz"], s * v["a"], v["phase_deg"]) for v in c["voltages_at_scale_1"]] + list(extra), "V", law=law, tau=TAU["85"], env=(env, env)); flip = lambda s: np.stack([np.concatenate([s[:, 0, :n][:, ::-1], s[:, 0, n:]], 1), np.concatenate([-s[:, 1, :n][:, ::-1], s[:, 1, n:]], 1), s[:, 2][:, ::-1]], 1); rs = [float(s) for s in c["rate_scales"]]; N = len(rs); assert np.allclose(rs, d["rate_scales"])
    q = [(s, a, ph) for a in (0.01,) for s in c["slot_scales"] for ph in (0.0, 90.0)]; k = C.Cell3(g, [row(s, "slot", [("SoR", 1, a, ph), ("SoL", 1, -a, ph)]) for s, a, ph in q], m=ms); say("%s: %d cells, m %d (rates), %d (slot), needed %d" % (JOB, n, m, ms, k.T.m_need)); o = k.run(C.SLOT); y = C.output(C.reads(o, k.T, 1)["y"], g)[:, 0]; k = None
    for i, (s, a, ph) in enumerate(q):
        j = [j for j in range(len(d["slot_scale"])) if abs(d["slot_scale"][j] - s) < 1e-9 and abs(d["slot_input"][j] - a) < 1e-12 and d["slot_phase"][j] == ph][0]; e = float(np.abs(y[i] - d["slot_y"][j]).max()); out.append(dict(row="%s slot scale %g input %g at %g deg" % (JOB, s, a, ph), control="", largest=e / a)); print("  %s slot, scale %g, input %g at %g degrees: output over input at five read ends, largest difference %.1e (size %.3f)" % (JOB, s, a, ph, e / a, abs(d["slot_y"][j, 0]) / a), flush=True)
    say("slot done, %.0f s" % (time.time() - tic)); k = C.Cell3(g, [row(s, "steady") for s in rs], m=m); o = k.run((60 * m / C.BLK - 0.5) * C.BLK * k.dt); X = np.asarray(k.state()); S = 0.5 * (X + flip(X)); L = -g.left / C.LU; D = np.zeros((N, 2, 3, n + 1)); D[:, 0, 0, :n] = 1e-3 * np.sin(0.5 * math.pi * g.x / L); D[:, 1, 1, :n] = 0.6e-3 * np.cos(0.5 * math.pi * g.x / L); say("pump on, %.0f s" % (time.time() - tic))
    for p in range(3):
        k = C.Cell3(g, [row(s, "on") for s in rs for _ in (0, 1)], m=m, state=(S[:, None] + D).reshape(2 * N, 3, n + 1)); o, own, drv = period(k); z, zo = C.output(drv, g).reshape(N, 2), C.output(own, g).reshape(N, 2); X = np.asarray(k.state()); Y = flip(X); S1, D1 = (0.5 * (X + Y)).reshape(N, 2, 3, n + 1)[:, 0], (0.5 * (X - Y)).reshape(N, 2, 3, n + 1)
        for i, s in enumerate(rs):
            e, eo = np.abs(z[i] - d["Z"][p, i]).max() / 1e-3, np.abs(zo[i] - d["Z"][p, i]).max() / 1e-3; out.append(dict(row="%s rate scale %g period %d" % (JOB, s, p + 1), control="", largest=float(e), largest_own_fit=float(eo))); print("  %s rates, scale %g, period %d: phasors of the wave over 0.001, largest difference %.1e (own fit %.1e)" % (JOB, s, p + 1, e, eo), flush=True)
        S, D = S1, D1 * d["F"][p][:, :, None, None]
a = [x["largest"] for x in out if not x["control"]]; b = [x["largest"] for x in out if x["control"]]; print("%s %s: %d rows as labelled, largest difference %.1e; controls: %d, smallest %s; %.0f s" % (time.strftime("%H:%M:%S"), JOB, len(a), max(a), len(b), "%.1e" % min(b) if b else "-", time.time() - tic))
json.dump(dict(job=JOB, rows=out, finished=time.strftime("%Y-%m-%d %H:%M:%S")), open(os.path.join(HERE, "proof_B_%s.json" % JOB.replace(":", "_")), "w", encoding="utf-8"), indent=1)
