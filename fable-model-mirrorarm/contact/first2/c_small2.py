# -*- coding: utf-8 -*-
"""Step C: small signal with more drift.  Clock 0.002 through the top gate, on all the time (14 slots after 150 units of settling, as this morning's small_signal.py), J = 0.123 and J = 0,
contacts 20, 57.2, 65 and 100 ohm um, levels 0, -0.20, +0.40.  The drain phasor is taken at the read end 42.864 of every slot; the last one counts.
Steady: the last two slots differ by less than 1e-3 of the phasor (the rule of this morning); the change over the last slots is stored too.
usage: c_small2.py run [99|199]    (99 on the graphics processor through with_gpu.py writes small2_first.json; 199 cells, a check of the grid, writes small2_199.json)
       c_small2.py read"""
import cmath, importlib.util, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); MORN = os.path.join(HERE, "..", "first")
S2 = json.load(open(os.path.join(HERE, "..", "common", "plan_values.json"), encoding="utf-8"))["added_2026_12_23"]["small_signal_added"]
CLK, J2, RS, LEV, NS = S2["clock"], S2["J"], S2["contacts"], S2["levels"], 14
name = lambda n: os.path.join(HERE, "small2_first.json" if n == 99 else "small2_%d.json" % n)


def run(n):
    os.environ.setdefault("HA_DEVICE", "cuda" if n == 99 else "cpu")
    import held as H
    H.C.torch.set_num_threads(2); dev = str(H.C.G.DEV); rows = [dict(R=R, level=s, J=J) for J in (0.0, J2) for s in LEV for R in RS]
    o = H.run_held([dict(J=x["J"], A=CLK, s=x["level"], R=float(x["R"])) for x in rows], N=n, nsl=NS, cont=True, graph=True); z = {}
    for i, x in enumerate(rows):
        v = o["Z"][i, 1]; two = float(abs(v[-1] - v[-2]) / abs(v[-1])); z[x["R"], x["level"], x["J"]] = v[-1]
        x.update(size_per_clock=float(abs(v[-1]) / CLK), phase_deg=math.degrees(cmath.phase(complex(v[-1]))), steady=bool(two < 1e-3 and not o["dead"][i]), change_of_last_slot=two, change_by_slot=[float(abs(b - a) / abs(b)) for a, b in zip(v[:-1], v[1:])],
                 umax=float(o["umax"][i]), failed=bool(o["dead"][i]))
    for x in rows:
        x["gain_dB_against_J0"] = 20 * math.log10(abs(z[x["R"], x["level"], x["J"]]) / abs(z[x["R"], x["level"], 0.0])) if x["J"] else None
    json.dump(dict(code="first", clock=CLK, cells=n, device=dev, time=time.strftime("%Y-%m-%d %H:%M:%S"), seconds=o["seconds"], rows=[x for x in rows if x["J"]], rows_without_drift=[x for x in rows if not x["J"]]), open(name(n), "w"), indent=0, allow_nan=False)
    print("%s  small signal, J = %.3f and 0: %d rows on %d grid cells, %s, %.0f s, failed %d, not steady %d" % (time.strftime("%H:%M:%S"), J2, len(rows), n, dev, o["seconds"], sum(x["failed"] for x in rows), sum(not x["steady"] for x in rows)))


def read():
    D = {n: json.load(open(name(n), encoding="utf-8")) for n in (99, 199) if os.path.exists(name(n))}; g = {(n, x["R"], x["level"], x["J"]): x for n, d in D.items() for x in d["rows"] + d["rows_without_drift"]}
    M = {(r["contact"], r["level"], r["bias"], r["cells"]): r for r in json.load(open(os.path.join(MORN, "small_first.json"), encoding="utf-8"))["rows"]}
    big = max(abs(cmath.rect(x["size_per_clock"] * CLK, math.radians(x["phase_deg"])) - complex(*M[x["R"], x["level"], 0.0, n]["Z"])) for (n, R, s, J), x in g.items() if J == 0 and R != 65)
    print("rows without drift against this morning's file (20, 57.2, 100 ohm um; %s cells): largest difference of a phasor %.1e" % (" and ".join(map(str, D)), big))
    print("\n| level | contact | answer / clock without drift | answer / clock with J = %.3f | phase (degrees) | gain (dB) | on 199 cells | this morning, 0.5 and 0.7 of the threshold (0.0598, 0.0837) | steady | change from slot 13 to 14 |\n|---|---|---|---|---|---|---|---|---|---|" % J2)
    for s in LEV:
        for R in RS:
            x, y = g[99, R, s, J2], g[99, R, s, 0.0]; m = [20 * math.log10(abs(complex(*M[R, s, f, 99]["Z"])) / abs(complex(*M[R, s, 0.0, 99]["Z"]))) for f in (0.5, 0.7)] if R != 65 else None; q = g.get((199, R, s, J2))
            print("| %+.2f | %g | %.3f | %.3f | %.1f | %+.2f | %s | %s | %s | %.1e |" % (s, R, y["size_per_clock"], x["size_per_clock"], x["phase_deg"], x["gain_dB_against_J0"], "%+.2f" % q["gain_dB_against_J0"] if q else "", "%+.2f, %+.2f" % tuple(m) if m else "not run", "yes" if x["steady"] else "NO", x["change_of_last_slot"]))
    print("\nchange of the phasor from slot to slot (slots 2 to 14), J = %.3f" % J2)
    for s in LEV:
        for R in RS:
            print("  level %+.2f, contact %g: %s" % (s, R, " ".join("%.0e" % v for v in g[99, R, s, J2]["change_by_slot"])))
    sp = importlib.util.spec_from_file_location("small_signal_morning", os.path.join(MORN, "small_signal.py")); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    print("\nagainst the linear solution of this morning's small_signal.py (level 0)\n| contact | J | linear: size, phase | first code | size | phase | gain: linear | first code |\n|---|---|---|---|---|---|---|---|")
    for R in RS:
        z0 = S.linear(0.0, R); z = S.linear(J2, R); x = g[99, R, 0.0, J2]
        print("| %g | %.3f | %.4f, %.2f | %.4f, %.2f | %+.2f %% | %+.2f | %+.2f | %+.2f |" % (R, J2, abs(z), math.degrees(cmath.phase(z)), x["size_per_clock"], x["phase_deg"], 100 * (x["size_per_clock"] / abs(z) - 1), (x["phase_deg"] - math.degrees(cmath.phase(z)) + 180) % 360 - 180, 20 * math.log10(abs(z) / abs(z0)), x["gain_dB_against_J0"]))


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 99) if sys.argv[1] == "run" else read()
