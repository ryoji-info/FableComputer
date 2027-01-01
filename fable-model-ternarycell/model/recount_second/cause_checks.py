# Two small checks behind sentences of REPORT.md (made after the recount was stored):
#  1. the 20 real numbers that differ from the driver's ("without the table: largest error", B2 sets): the same arithmetic with the frozen table;
#  2. the spread of the tuning groups at K = 16 against that of the test reads (is the F of the plan's definition off by more than chance?).
# Writes cause_checks.json.
import json, math, os, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("MKL_NUM_THREADS", "1")
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.stats import chi2
import rows_in as R
import recount8 as C

HERE = os.path.dirname(os.path.abspath(__file__)); F = R.files(); P = lambda n, p: R.Part(n, p, F[(n, p)])
B = json.load(open(os.path.join(R.SEC, "result8_second.json"), encoding="utf8")); A = json.load(open(os.path.join(HERE, "recount8_second.json"), encoding="utf8"))
tab = json.load(open(os.path.join(R.SEC, "table_sizes.json"), encoding="utf8"))["tables"]; out = dict(time=time.strftime("%Y-%m-%d %H:%M:%S"), without_table=[], tuning_spread=[])
for n in ("B2-SG-85", "B2-SG-40", "B2-OO-85", "B2-OO-40"):
    p = P(n, "test1"); k = "0.85" if n.endswith("85") else "0.40"; pu = PchipInterpolator(tab[k]["g"], tab[k]["u"]); q = p.q[:, :, 0, 1:]; t = p.trit[:, :, 0, 1:]
    u = {0: 0.0, 1: float(pu(1 / 3)), 2: float(pu(2 / 3)), 3: tab[k]["u"][-1]}; uu = np.sign(q) * np.vectorize(lambda x: u[int(abs(x))])(q)
    drv = {x["K"]: x["without_table"] for x in [s for s in B["sets"] if s["name"] == n][0]["per_K"]}; mine = {x["K"]: x for x in [s for s in A["sets"] if s["name"] == n][0]["without_table"]["test1"]}
    for K in (1, 2, 4, 8, 16):
        ix = C.index_sets(p.n, K); v = np.array([3 * (t[g, c] * uu[g, c]).sum(0) for g, c in ix]); cc = np.array([(t[g, c] * q[g, c]).sum(0) for g, c in ix])
        out["without_table"].append(dict(set=n, K=K, frozen_table=float(np.abs(v - cc).max()), driver=drv[K]["largest_error_thirds"], stored_recount=mine[K]["largest_error_thirds"], wrong_plain=[int((C.dec_plain(v) != cc).sum()), drv[K]["wrong_noise_free_plain"], mine[K]["wrong_plain"]]))
w = out["without_table"]; print("largest difference, frozen table against driver: %.1e; stored recount against driver: %.1e; wrong counts equal in all three: %s" % (
    max(abs(x["frozen_table"] - x["driver"]) for x in w), max(abs(x["stored_recount"] - x["driver"]) for x in w), all(len(set(x["wrong_plain"])) == 1 for x in w)))
a = b = 0.0
for s in A["sets"]:
    n = s["name"]
    if n.startswith("A8"):
        continue
    k = [x for x in s["per_K"] if x["K"] == 16][0]; one = [x for x in s["per_K"] if x["K"] == 1][0]; r = k["tests"][0]["rms_v_minus_c"]; q = (k["spread"] / r) ** 2; N = k["tuning_reads"]
    out["tuning_spread"].append(dict(set=n, tuning_reads=N, spread=k["spread"], test_rms=r, ratio_of_variances=q, one_sided_chance=float(chi2.sf(q * N, N) if q > 1 else chi2.cdf(q * N, N)), variance_over_16_times_one_cell=(k["spread"] / one["spread"]) ** 2 / 16))
    a += q * N; b += N
    print("  %-9s tuning %.5f test %.5f ratio of variances %.2f one-sided chance %.4f; over 16 x one cell %.2f" % (n, k["spread"], r, q, out["tuning_spread"][-1]["one_sided_chance"], out["tuning_spread"][-1]["variance_over_16_times_one_cell"]))
out["all_ten_sets"] = dict(ratio=a / b, chance_error=math.sqrt(2 / b)); print("  all ten sets: %.3f +- %.3f" % (a / b, math.sqrt(2 / b)))
json.dump(C.clean(out), open(os.path.join(HERE, "cause_checks.json"), "w", encoding="utf8", newline="\n"), indent=1, allow_nan=False)
