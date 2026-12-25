# how much does the noise-free output of one arm (read end 42.864) depend on the slot number, at the same bit and the same two bits before it?  from the 32 reference rows
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
r = json.load(open(os.path.join(ROOT, "rows", "ref_01.json"), encoding="utf-8")); rows = r["rows"] if isinstance(r, dict) else r
res = json.load(open(os.path.join(ROOT, "result3_second.json"), encoding="utf-8"))["sets"]
print("| arm | friction (ps) | bit | size of the mean output | same bit: largest distance from the mean, whole plane; on the read axis | the same with the two earlier bits fixed: whole plane; on the axis | effect of the earlier bits (means over the slots): largest distance |")
print("|---|---|---|---|---|---|---|")
for arm, f, name in (("A85", 0.85, "G3-85"), ("A85", 0.40, "G3-40"), ("A85S", 0.85, "HS-85"), ("A85S", 0.40, "HS-40")):
    R = [x for x in rows if x["arm_type"] == arm and abs(x["friction_ps"] - f) < 1e-9]
    th = math.radians([s for s in res if s["name"] == name][0]["theta_deg"]); u = np.exp(-1j * th)
    P = {}
    for x in R:
        b = [int(round(v)) for v in x["bits"]]; y = np.array(x["y"], float)
        for k in range(2, len(b)):
            e = y[k][1]                                    # read end 42.864
            P.setdefault(b[k], {}).setdefault((b[k - 2], b[k - 1]), []).append((k, complex(e[0], e[1])))
    for bit in (0, 1):
        al = np.array([z for v in P[bit].values() for _, z in v]); m = al.mean()
        far = max(abs(np.array([z for _, z in v]) - np.mean([z for _, z in v])).max() for v in P[bit].values())
        ax = max(abs(((np.array([z for _, z in v]) - np.mean([z for _, z in v])) * u).real).max() for v in P[bit].values())
        ms = np.array([np.mean([z for _, z in v]) for v in P[bit].values()])
        print("| %s | %.2f | %d | %.4f | %.5f; %.5f | %.5f; %.5f | %.5f |" % (arm, f, bit, abs(m), abs(al - m).max(), abs(((al - m) * u).real).max(), far, ax, abs(ms - ms.mean()).max()))
