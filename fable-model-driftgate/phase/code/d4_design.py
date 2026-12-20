# D4 design from the small-signal map (d3map_lin_G1.json), 0.05 grid. Design rules (fixed here):
#  usable state: decay rate at least half that of the unshifted cell, slowest wave >= 0.429, gain >= -3 dB rel. unshifted;
#  S-gate swing between the two levels of one gate <= SWMAX.
#  arm (interferometer): two states L0, L1 maximising r = |T1 - T0| / rms(|T0|, |T1|) (SUM size over the arms' rms size).
#  CARRY cell: s1 = c1[a], s2 = c2[b]; the four states T(a, b); best axis u: margin = min over the three zero states of
#  [proj_u T(1,1) - proj_u T(z)] / (2 |T(0,0)|) (half the gap, relative); maximise.
import sys, os, math, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
RUNS = os.path.join(HERE, "..", "runs")
M = json.load(open(os.path.join(RUNS, "d3map_lin_G1.json")))
SWMAX = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
z0 = complex(*M["z0"])
sv = np.round(np.arange(-0.4, 0.4001, 0.05), 4); n = len(sv); i0 = 8
T = {}; ok = {}
sig0 = [p["sigma"] for p in M["pts"] if abs(p["s1"]) < 1e-9 and abs(p["s2"]) < 1e-9][0]
for p in M["pts"]:
    k = (round(p["s1"], 2), round(p["s2"], 2))
    T[k] = complex(p["Zre"], p["Zim"]) / z0
    ok[k] = (p["sigma"] <= 0.5 * sig0) and (p["slowest"] >= 0.429) and (20 * math.log10(abs(T[k])) >= -3.0)
keys = [k for k in T if ok[k]]
best = []
for a, b in itertools.combinations(keys, 2):
    if max(abs(a[0] - b[0]), abs(a[1] - b[1])) > SWMAX + 1e-9:
        continue
    r = abs(T[a] - T[b]) / math.sqrt(0.5 * (abs(T[a]) ** 2 + abs(T[b]) ** 2))
    best.append((r, a, b))
best.sort(reverse=True)
arms = [dict(r=r, L0=a, L1=b, T0=[abs(T[a]), math.degrees(np.angle(T[a]))], T1=[abs(T[b]), math.degrees(np.angle(T[b]))],
             dphase=math.degrees(np.angle(T[b] / T[a])), dG_dB=20 * math.log10(abs(T[b]) / abs(T[a])))
        for r, a, b in best[:8]]
# one-gate-only arms (s2 fixed 0 / s1 fixed 0) for comparison
one = []
for g in (0, 1):
    cand = [(abs(T[a] - T[b]) / math.sqrt(0.5 * (abs(T[a]) ** 2 + abs(T[b]) ** 2)), a, b) for a, b in itertools.combinations(keys, 2)
            if a[1 - g] == 0 and b[1 - g] == 0 and abs(a[g] - b[g]) <= SWMAX + 1e-9]
    cand.sort(reverse=True)
    if cand:
        r, a, b = cand[0]
        one.append(dict(gate="src" if g == 0 else "drn", r=r, L0=a, L1=b, dphase=math.degrees(np.angle(T[b] / T[a])),
                        dG_dB=20 * math.log10(abs(T[b]) / abs(T[a]))))
# CARRY
angs = np.radians(np.arange(0, 360, 1.0)); U = np.exp(-1j * angs)
cbest = []
lv = list(sv)
for x0, x1, y0, y1 in itertools.product(lv, lv, lv, lv):
    if x0 == x1 or y0 == y1 or abs(x0 - x1) > SWMAX + 1e-9 or abs(y0 - y1) > SWMAX + 1e-9:
        continue
    ks = [(round(x0, 2), round(y0, 2)), (round(x1, 2), round(y0, 2)), (round(x0, 2), round(y1, 2)), (round(x1, 2), round(y1, 2))]
    if not all(ok.get(k, False) for k in ks):
        continue
    t = np.array([T[k] for k in ks])
    pr = (t[:, None] * U[None, :]).real
    mg = (pr[3] - pr[:3].max(0)) / (2 * abs(t[0]))
    j = int(np.argmax(mg))
    cbest.append((float(mg[j]), ks, float(np.degrees(angs[j])), [[abs(v), math.degrees(np.angle(v))] for v in t]))
cbest.sort(key=lambda z: -z[0])
out = dict(SWMAX=SWMAX, sig0=sig0, n_usable=len(keys), arms=arms, one_gate_arms=one,
           carry=[dict(margin=m, states=ks, axis_deg=ax, T=tt) for m, ks, ax, tt in cbest[:8]])
json.dump(out, open(os.path.join(RUNS, "d4_design_sw%.2f.json" % SWMAX), "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])
