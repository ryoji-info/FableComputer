# Largest fluid speed along the cell, place by place, in both codes: held bit states, no noise, processor only.
# Reason: speed_place.py shows that without drift the fluid is fastest at the source end itself and that the two codes differ there.
# This script says how far into the cell that difference reaches.  First code: g3_row.py with stored profiles (job key "profiles", 32
# snapshots per carrier period over the burst of slots 0 and 1).  Second code: R3Engine with the largest |u| of every cell kept over
# all steps of the same two slots.  The codes are unchanged.  Orchestrating session, 20 December 2026.
# usage: python speed_profile.py        (writes speed_profile.json; prints a table)
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(TOP, "phase", "code"))
import numpy as np, torch
torch.set_num_threads(1)
import p6core as P, r3core as R3
CASES = [("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40), ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
NSL, SLOT, TC, UNIT = 2, 58.58, 1 / 0.247350, 576.62; out = dict(first={}, second={}); at = [0, 2, 5, 10, 20, 30, 50, 75, 100, 125, 150, 175, 200, 250, 300]
# first code
rows = [dict(tag=t, J=f * 0.11950, A=a, bits=[0] * NSL, lv0=[s, 0.0], lv1=[s, 0.0], noiseA=0.0, seed=0) for t, f, a, s in CASES]
tt = [150.0 + j * SLOT + k * TC / 32 for j in range(NSL) for k in range(int(0.8 * SLOT / TC * 32))]
job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=NSL, feed="top", track=True, profiles=dict(rows=[0, 1, 2, 3], t=tt), rows=rows)
jf, of = os.path.join(HERE, "pr_job.tmp.json"), os.path.join(HERE, "pr_out.tmp.json"); json.dump(job, open(jf, "w"))
subprocess.run([sys.executable, "-B", os.path.join(TOP, "gain", "code", "ha", "g3_row.py"), jf, of], check=True, env=dict(os.environ, HA_DEVICE="cpu"), stdout=subprocess.DEVNULL)
d = json.load(open(of)); os.remove(jf); os.remove(of)
u = np.abs(np.array(d["prof_u"])); x1 = np.array(d["prof_x_nm"])
for i, c in enumerate(CASES):
    out["first"][c[0]] = dict(x=x1[i].tolist(), u=u[:, i].max(0).tolist(), umax=d["umax"][i])


class Eng(R3.R3Engine):
    peak = None

    def step(self, j):
        Hs = super().step(j); v = (self.q / self.h).abs()
        self.peak = v if self.peak is None else torch.maximum(self.peak, v)
        return Hs


eng = Eng([dict(cell=P.G1(), J=f * 0.119222, l1=[s] * NSL, l2=[0.0] * NSL, clk=dict(amp=a, mode="tg", win=True), noise=None, edge="E6", x=1.0) for t, f, a, s in CASES], dev="cpu")
res = eng.run(NSL * P.SLOT); dx = eng.dxt.cpu().numpy()
for i, c in enumerate(CASES):
    out["second"][c[0]] = dict(x=((np.arange(eng.n) + 0.5) * dx[i] * UNIT).tolist(), u=eng.peak[i].tolist(), umax=float(res["um"][i].max()))
json.dump(out, open(os.path.join(HERE, "speed_profile.json"), "w"))
print("largest fluid speed at a place, over the bursts of two slots: first code | second code | difference")
for c in CASES:
    a, b = out["first"][c[0]], out["second"][c[0]]; print(c[0])
    for x in at:
        ua, ub = float(np.interp(x, a["x"], a["u"])), float(np.interp(x, b["x"], b["u"])); print("   %3d nm: %.4f | %.4f | %+.1f %%" % (x, ua, ub, 100 * (ua / ub - 1)))
    for x0 in (20, 50):
        ma, mb = max(v for q, v in zip(a["x"], a["u"]) if q >= x0), max(v for q, v in zip(b["x"], b["u"]) if q >= x0); print("   from %d nm on: %.4f | %.4f | %+.1f %%" % (x0, ma, mb, 100 * (ma / mb - 1)))
