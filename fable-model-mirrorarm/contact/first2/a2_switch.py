# -*- coding: utf-8 -*-
"""Step A, second test: in a row with switching bits the contact law with an exponent holds at every step, with a resistance that moves with the gate level at the same moment as m and K.
Four rows of the package's own row program g3_row.py (5 slots, settling 30 units, with clock and noise) on the processor; after every step the state of node 1 is put into
    m K (h - H0) + Z_s (q - J) = 0
where everything but h and q is computed here again with numpy from the formulas of Part VI (edge of Section 6.1, clock window of A.4, noise of A.6, closed form of K of A.1):
    H0 = h_s + clock + noise, h_s = 1 + level(t), m = sqrt(h_s), Z_s = R / 169.75 x h_s^(-a).
For comparison the same sum with the resistance of the old level or of the new level kept during the edge, to show that the test would see a contact that switches at another moment.
usage: a2_switch.py      (processor, about 3 minutes)"""
import json, math, os, sys, time
os.environ["HA_DEVICE"] = "cpu"; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
import contact_first as C
C.torch.set_num_threads(2); E = C.E
bits = [[0, 1, 0, 1, 1], [1, 0, 1, 0, 0]]; TS, NSL, LV = 30.0, 5, (-0.20, 0.40)
rows = [dict(tag="65_0.5", R=65.0, law=0.5, J=0.0, A=0.2, bits=bits[0], lv0=[LV[0], 0.0], lv1=[LV[1], 0.0], noiseA=0.009862, seed=90000001),
        dict(tag="150_0.26", R=150.0, law=0.26, J=0.0, A=0.32, bits=bits[1], lv0=[LV[0], 0.0], lv1=[LV[1], 0.0], noiseA=0.01662, seed=90000002),
        dict(tag="65_0.5_drift", R=65.0, law=0.5, J=0.05975, A=0.14, bits=bits[1], lv0=[LV[0], 0.0], lv1=[LV[1], 0.0], noiseA=0.009862, seed=90000003),
        dict(tag="57.2_one_R", R=57.2, law=0.0, J=0.05975, A=0.14, bits=bits[0], lv0=[LV[0], 0.0], lv1=[LV[1], 0.0], noiseA=0.009305, seed=90000004)]      # seeds of this test only
B = len(rows); rec = []


def level(t, b):
    v = LV[b[0]]
    for j in range(1, NSL):
        x = min(max((t - TS - ((j - 1) * 58.58 + 54.0 - 3.0)) / 6.0, 0.0), 1.0); v += (LV[b[j]] - LV[b[j - 1]]) * 0.5 * (1 - math.cos(math.pi * x))
    return v


def window(t):
    x = t - TS; j = math.floor(x / 58.58); p = x - j * 58.58
    if x < 0 or j >= NSL or p >= 46.864:
        return 0.0
    return 0.5 * (1 - math.cos(math.pi * p / 4)) if p < 4 else 1.0 if p < 42.864 else 0.5 * (1 + math.cos(math.pi * (p - 42.864) / 4))


ph = [np.random.default_rng(r["seed"]).uniform(0, 2 * np.pi, 256) for r in rows]; fk = 0.247350 * (1 + 0.25 * np.linspace(-1, 1, 256)); g0 = 2.335892654940178; s = lambda g: (1 + g) / math.sqrt(1 + 2 * g)


def probe(sim, h, q):
    rec.append((sim.n, h[:, 0, 1].tolist(), q[:, 0, 1].tolist()))


C.install(ends="wave", R=[r["R"] for r in rows], law=[r["law"] for r in rows], graph=False)
C.G.GSim = type("Probe", (C.CSim,), dict(hook=staticmethod(probe)))
import g3_row
jf = os.path.join(HERE, "a2_switch.job.json"); json.dump(dict(cell="G1", N=99, npp=400, Tset=TS, nslots=NSL, feed="top", rows=rows), open(jf, "w")); sys.argv = ["g3_row.py", jf, jf.replace(".job", "")]; t0 = time.time(); g3_row.main()
dt = 0.5 / 0.247350 / 400; big = np.zeros((B, 2)); wrong = np.zeros((B, 2)); size = np.zeros(B); kmax = np.zeros(B); nedge = np.zeros(B, int)
for n, h, q in rec:
    t = n * dt
    for i, r in enumerate(rows):
        lv = level(t, r["bits"]); hs = 1 + lv; K = 0.361032 * (s(g0 * math.sqrt(hs)) / s(g0)) ** 2 / hs; m = math.sqrt(hs); H0 = hs + r["A"] * window(t) * math.sin(2 * math.pi * 0.247350 * t) + r["noiseA"] / 16 * float(np.sin(2 * np.pi * fk * t + ph[i]).sum())
        a = m * K * (h[i] - H0); f = lambda x: a + r["R"] / 169.75 * x ** -r["law"] * (q[i] - r["J"]); x = t - TS - 51.0; k = math.floor(x / 58.58); edge = 0 <= x - k * 58.58 <= 6.0 and 0 <= k < NSL - 1 and r["bits"][k] != r["bits"][k + 1]
        big[i, int(edge)] = max(big[i, int(edge)], abs(f(hs))); size[i] = max(size[i], abs(a))
        if edge:
            nedge[i] += 1; wrong[i, 0] = max(wrong[i, 0], abs(f(1 + LV[r["bits"][k]]))); wrong[i, 1] = max(wrong[i, 1], abs(f(1 + LV[r["bits"][k + 1]])))
print("%d steps of %d rows, %.0f s; rows that failed: %d" % (len(rec), B, time.time() - t0, sum(json.load(open(jf.replace(".job", "")))["dead"])))
print("| row | exponent | J | largest m K (h - H0) | rest of the law outside the edges | during the edges (steps) | the same with the resistance of the old level | of the new level |\n|---|---|---|---|---|---|---|---|")
for i, r in enumerate(rows):
    print("| %s | %g | %g | %.3f | %.1e | %.1e (%d) | %.1e | %.1e |" % (r["tag"], r["law"], r["J"], size[i], big[i, 0], big[i, 1], nedge[i], wrong[i, 0], wrong[i, 1]))
print("passed (1e-13 at every step):", bool(big.max() < 1e-13)); os.remove(jf)
