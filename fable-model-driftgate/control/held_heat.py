# Friction heat of the whole flow during a burst, with and without the drift current (first code, held cells, no noise, processor).
# The final design's numbers are those of the paper's Section 7.6: read from gain/r3/profiles_D1.npz, 4.72 (bit 0) and 4.33 (bit 1) times
# the heat of its drift alone.  The same cells without drift at the clock of the control are run here as in round 3's item R7:
# five slots, every slot with the same bit, 32 snapshots over the carrier period that ends 42.864 units after the start of slot 4.
# Heat per area = n m* v^2 / tau = U <h sqrt(h_s) u^2>, U = 1.267 kW/cm2 x (2.3312e6 / 2.400e5)^2 (Part I's operating point, as item A4).
# Orchestrating session, 20 December 2026.   usage: python held_heat.py [clock]     (default 0.140)
import sys, os, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
import numpy as np
A = float(sys.argv[1]) if len(sys.argv) > 1 else 0.140
U = 1.267026989225586 * (2.3312e6 / 2.400e5) ** 2; SLOT, TC = 58.58, 1 / 0.247350
mean_x = lambda f: (f[..., :-1] + f[..., 1:]).sum(-1) * 0.5 / (f.shape[-1] - 1)
heat = lambda h, hs, u: float(U * mean_x(h * np.sqrt(hs) * u ** 2).mean())
p = np.load(os.path.join(TOP, "gain", "r3", "profiles_D1.npz")); out = dict(clock=A, final_design={}, no_drift={})
for nm, k in (("bit 0", "s020m"), ("bit 1", "s040p"), ("no shift", "s000")):
    hs = p["hs_" + k]; drift = float(U * mean_x(hs ** 1.5 * (0.05975 / hs) ** 2)); w = heat(p["dh_" + k] + hs, hs, p["u_" + k])
    out["final_design"][nm] = dict(flow=w, drift=drift, factor=w / drift)
    print("final design, %-8s drift alone %.3f kW/cm2, whole flow during the burst %.2f kW/cm2 (%.2f times)" % (nm, drift, w, w / drift), flush=True)
rows = [dict(tag=nm, J=0.0, A=A, bits=[0] * 5, lv0=[s, 0.0], lv1=[s, 0.0], noiseA=0.0, seed=0) for nm, s in (("bit 0", -0.20), ("bit 1", 0.40), ("no shift", 0.0))]
tend = 150.0 + 4 * SLOT + 42.864
job = dict(cell="G1", N=99, npp=400, Tset=150.0, nslots=5, feed="top", track=True, profiles=dict(rows=[0, 1, 2], t=[tend - TC + k * TC / 32 for k in range(32)]), rows=rows)
jf, of = os.path.join(HERE, "hh_job.tmp.json"), os.path.join(HERE, "hh_out.tmp.json"); json.dump(job, open(jf, "w"))
subprocess.run([sys.executable, "-B", os.path.join(TOP, "gain", "code", "ha", "g3_row.py"), jf, of], check=True, env=dict(os.environ, HA_DEVICE="cpu"), stdout=subprocess.DEVNULL)
d = json.load(open(of)); os.remove(jf); os.remove(of)
dh, u, hs = np.array(d["prof_dh"]), np.array(d["prof_u"]), np.array(d["prof_hs"])           # (snapshot, row, node)
for i, r in enumerate(rows):
    w = heat(dh[:, i] + hs[:, i], hs[:, i], u[:, i]); z = complex(d["Zre"][i][1][4], d["Zim"][i][1][4])
    out["no_drift"][r["tag"]] = dict(flow=w, umax=d["umax"][i], x_nm=d["trk_x_nm"][i], size=abs(z))
    print("no drift, clock %.3f, %-8s whole flow during the burst %.2f kW/cm2; largest fluid speed %.4f at %.0f nm; drain wave %.4f" % (A, r["tag"], w, d["umax"][i], d["trk_x_nm"][i], abs(z)), flush=True)
json.dump(out, open(os.path.join(HERE, "held_heat.json"), "w"), indent=1)
