# Print the noise-free D4 phasors: per circuit, per read time, the SUM cell's |v| along its axis and the chain's phasor,
# and the margins the read rule would give.
import sys, os, json, math
import numpy as np
D = json.load(open(sys.argv[1])); bits = [tuple(b) for b in D["bits"]]; NS = len(bits); RT = D["read_ends"]
for ci, c in enumerate(D["circuits"]):
    print("circuit", ci, "A_clk", c["A_clk"], "arm", c["arm"], "umax", {k: round(v["umax"], 3) for k, v in c["cells"].items()})
    for ri, e in enumerate(RT):
        zS = [complex(*c["cells"]["S"]["slots"][k]["Z"][ri]) for k in range(NS)]
        zC = [complex(*c["cells"]["Cb"]["slots"][k]["Z"][ri]) for k in range(NS)]
        zA = [complex(*c["cells"]["A"]["slots"][k]["Z"][ri]) for k in range(NS)]
        xor = [a ^ b for a, b in bits]; an = [a & b for a, b in bits]
        th = np.angle(np.mean([zS[k] for k in range(NS) if bits[k] == (1, 0)]))
        v = [abs((z * np.exp(-1j * th)).real) for z in zS]
        one = min(v[k] for k in range(NS) if xor[k]); zero = max(v[k] for k in range(NS) if not xor[k])
        def gap(zs, pos):
            best = (-1e9, 0)
            for a in np.arange(0, 360, 1.0):
                vv = [(z * np.exp(-1j * math.radians(a))).real for z in zs]
                g = min(vv[k] for k in range(NS) if pos[k]) - max(vv[k] for k in range(NS) if not pos[k])
                if g > best[0]:
                    best = (g, a)
            return best
        gC = gap(zC, an); gX = gap(zC, xor)
        lvl = np.mean([abs(z) for z in zC])
        print("  read end %.1f: SUM one_min %.4f zero_max %.4f (ratio %.2f) | chain |Z| mean %.4f CARRY gap %.4f (%.2f of mean) SUMchain gap %.4f (%.2f)"
              % (e, one, zero, zero / one, lvl, gC[0], gC[0] / lvl, gX[0], gX[0] / lvl))
    ri = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    print("  per slot at read end %.1f: bits, A |Z| deg, S |Z| deg, Cb |Z| deg" % RT[ri])
    for k in range(NS):
        f = lambda nm: complex(*c["cells"][nm]["slots"][k]["Z"][ri])
        print("   ", k, bits[k], "A %.4f %+.0f" % (abs(f("A")), math.degrees(np.angle(f("A")))), "S %.4f %+.0f" % (abs(f("S")), math.degrees(np.angle(f("S")))),
              "Cb %.4f %+.0f" % (abs(f("Cb")), math.degrees(np.angle(f("Cb")))))
