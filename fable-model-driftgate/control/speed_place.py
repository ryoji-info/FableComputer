# Where, and on which grid, is the fluid fastest without the drift current?  Held cells, no noise, processor only.
# Reason: at the clock that both codes chose (0.140) their largest fluid speeds differ by 17 % (0.385 and 0.318), while those of the
# final design differ by 4 %.  This check runs held cells (bit 0 or bit 1 in every slot, 3 slots) in both codes, with the place and the
# time of the largest fluid speed, and repeats them on finer grids.  It was made after the tuning rows of the control had been
# read, and it changes nothing in them.  Codes: gain/code/ha/g3_row.py and phase/code/r3core.py, unchanged.
# Orchestrating session, 20 December 2026.
# usage: python speed_place.py first|second     (writes speed_place_first.json / speed_place_second.json; prints a table)
import sys, os, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.abspath(os.environ.get("DRIFTGATE") or os.path.join(HERE, ".."))
CASES = [("no drift, 0.060, bit 0", 0.0, 0.060, -0.20), ("no drift, 0.060, bit 1", 0.0, 0.060, 0.40),
         ("no drift, 0.140, bit 0", 0.0, 0.140, -0.20), ("no drift, 0.140, bit 1", 0.0, 0.140, 0.40),
         ("final design, bit 0", 0.5, 0.060, -0.20), ("final design, bit 1", 0.5, 0.060, 0.40)]
NSL = 3; code = sys.argv[1]; out = []
say = lambda *a: print(*a, flush=True)
if code == "first":
    for N, npp in ((99, 400), (199, 800), (399, 1600)):
        rows = [dict(tag=t, J=f * 0.11950, A=a, bits=[0] * NSL, lv0=[s, 0.0], lv1=[s, 0.0], noiseA=0.0, seed=0) for t, f, a, s in CASES]
        job = dict(cell="G1", N=N, npp=npp, Tset=150.0, nslots=NSL, feed="top", track=True, rows=rows)
        jf, of = os.path.join(HERE, "sp_job.tmp.json"), os.path.join(HERE, "sp_out.tmp.json"); json.dump(job, open(jf, "w")); t0 = time.time()
        subprocess.run([sys.executable, "-B", os.path.join(TOP, "gain", "code", "ha", "g3_row.py"), jf, of], check=True, env=dict(os.environ, HA_DEVICE="cpu"),
                       stdout=subprocess.DEVNULL)
        d = json.load(open(of)); os.remove(jf); os.remove(of)
        for i, (t, f, a, s) in enumerate(CASES):
            z = complex(d["Zre"][i][0][2], d["Zim"][i][0][2])
            out.append(dict(code=code, cells=N, case=t, umax=d["umax"][i], x_nm=d["trk_x_nm"][i], t_in_slot=d["trk_t_in_slot"][i], slot=d["trk_slot"][i], Z=[z.real, z.imag]))
            say("first code, %3d cells, %-24s largest speed %.4f at %5.1f nm, %5.1f units into slot %d; drain wave %.4f" % (N, t, d["umax"][i], d["trk_x_nm"][i], d["trk_t_in_slot"][i], d["trk_slot"][i], abs(z)))
        say("   %.0f s" % (time.time() - t0))
else:
    sys.path.insert(0, os.path.join(TOP, "phase", "code"))
    import numpy as np, torch
    torch.set_num_threads(1)
    import p6core as P, r3core as R3
    for ncell in (240, 480):
        rows = [dict(cell=P.G1(), J=f * 0.119222, l1=[s] * NSL, l2=[0.0] * NSL, clk=dict(amp=a, mode="tg", win=True), noise=None, edge="E6", x=1.0) for t, f, a, s in CASES]
        t0 = time.time(); eng = R3.R3Engine(rows, dev="cpu", ncell=ncell); res = eng.run(NSL * P.SLOT + 1.0); dx = eng.dxt.cpu().numpy()
        for i, (t, f, a, s) in enumerate(CASES):
            k = int(np.argmax(res["um"][i])); x = (res["uloc"][i][k] + 0.5) * dx[i] * 576.62; tm = float(res["utim"][i][k])
            z = R3.slot_phasors(res["t"][i], res["y"][i], NSL, [38.864], P.SLOT)[2][0]
            out.append(dict(code=code, cells=ncell, case=t, umax=float(res["um"][i][k]), x_nm=float(x), t_in_slot=tm % P.SLOT, slot=int(tm // P.SLOT), Z=[z.real, z.imag]))
            say("second code, %3d cells, %-24s largest speed %.4f at %5.1f nm, %5.1f units into slot %d; drain wave %.4f" % (ncell, t, res["um"][i][k], x, tm % P.SLOT, int(tm // P.SLOT), abs(z)))
        say("   %.0f s" % (time.time() - t0))
json.dump(out, open(os.path.join(HERE, "speed_place_%s.json" % code), "w"), indent=1)
