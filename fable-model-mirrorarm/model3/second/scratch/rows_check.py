# checks on the stored row files alone: names once, seeds all different and right by the formula of notes.md, bits = levels, bits of the noise-free and noisy tuning rows the same, the two program modes, clocks, widths, numbers of rows
import glob, json, os
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = {}; seeds = []; S = dict(zip(("G3-85", "G3-40", "G7-85", "G7-40", "HS-85", "HS-40"), range(6))); K = {("tune", 1): 0, ("random", 1): 1, ("random", 2): 2, ("program_mode_1", 1): 3, ("program_mode_1", 2): 4, ("program_mode_2", 1): 5, ("program_mode_2", 2): 6}
C = {"G3-85": [0.185], "G7-85": [0.185], "G3-40": [0.255], "G7-40": [0.255], "HS-85": [0.236, 0.26, 0.267], "HS-40": [0.338, 0.375, 0.38]}; bad = Counter()
for f in sorted(glob.glob(os.path.join(ROOT, "rows", "*.json"))):
    if "choice" in f:
        continue
    for r in json.load(open(f))["rows"]:
        k = (r["set"], r["kind"], r["noise_scale"], r["clock"], r["group"], r["arm"], r["arm_type"], r["friction_ps"]); bad["name twice"] += k in R; R[k] = r; bad["bits are not the levels"] += r["lam"] != [float(b) for b in r["bits"]]; bad["length"] += len(r["bits"]) != 17 or len(r["y"]) != 17
        if r["set"] == "ref":
            continue
        want = 7000000000 + 10000000 * S[r["set"]] + 1000000 * K[r["kind"], r["noise_scale"] or 1] + 100000 * C[r["set"]].index(r["clock"]) + 10 * r["group"] + r["arm_index"]; bad["bit seed not by the formula"] += r["bit_seed"] != want; bad["noise seed"] += r["seed"] != (want if r["noise_scale"] else None); bad["width, contact"] += (r["W_over_W0"], r["g_c"]) != (1.0, 0.5279)
        bad["friction time"] += r["friction_ps"] != (0.85 if r["set"].endswith("85") else 0.40); bad["arm type"] += r["arm_type"] != ("A85S" if r["set"].startswith("HS") else "A85"); bad["width in the noise"] += r["W_um_noise"] != (None if not r["noise_scale"] else 0.686 / r["noise_scale"] ** 2)
        if r["seed"] is not None:
            seeds.append(r["seed"])
        b = r["bits"]
        if r["kind"] == "program_mode_1":
            bad["mode 1"] += any(b[k] == b[k - 1] for k in range(1, 17)) if r["arm"] == "p" else any(b[k] != b[k + 1] for k in range(1, 17, 2))
        if r["kind"] == "program_mode_2" and r["arm"] == "p":
            bad["mode 2"] += [k for k in range(1, 17) if b[k] != b[k - 1]] != [1, 5, 9, 13]
for k, r in R.items():
    if k[0] != "ref" and k[1] == "tune" and k[2] == 0:
        n = R.get((k[0], k[1], 1) + k[3:]); bad["tuning pair"] += n is None or n["bits"] != r["bits"]
print("arm rows", len(R), Counter(k[0] for k in R)); print("seeds", len(seeds), "different", len(set(seeds))); print("faults:", {k: v for k, v in bad.items() if v} or "none", "| checks:", sorted(bad))
