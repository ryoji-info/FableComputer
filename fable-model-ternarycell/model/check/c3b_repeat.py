# lane check: what "detect and repeat" costs in slots when rows share their clock lines (lane err, REPORT item 16, prices it per row: 1.05 reads per result).
# A clock line carries one input bit to all rows on it (PLAN8, Section 0: a unit is 16 clock lines by 16 rows; a held matrix has every row on the same inputs).
# If one row has to be read again, the bit has to stay for all rows of these lines. Slots until the last of R rows is accepted: mean of the largest of R
# geometric numbers = sum over k >= 0 of 1 - (1 - q^k)^R, with q = chance that a read has the wrong parity.
import json, math, os, time
from scipy.special import ndtr
HERE = os.path.dirname(os.path.abspath(__file__))
Q = lambda x: ndtr(-x)
def q_rep(s): return 2 * sum(Q((j - 0.5) / s) - Q((j + 0.5) / s) for j in (1, 3, 5, 7))
def mean_max(q, R):
    t, k = 0.0, 0
    while True:
        a = -math.expm1(R * math.log1p(-q ** k)) if k > 0 else 1.0
        t += a; k += 1
        if k > 1 and a < 1e-12: return t
rows = []
sets = {"one row": 1, "a unit, 16 rows on the lines": 16, "FFN gate and up, rows of 16 (2 x 17,408 x 320)": 2 * 17408 * 320, "one output, 320 rows": 320}
for s in (0.25, 0.35, 0.46):
    q = q_rep(s); even = 2 * sum(Q((j - 0.5) / s) - Q((j + 0.5) / s) for j in (2, 4, 6))
    r = dict(sigma=s, chance_of_a_wrong_parity=q, wrong_results=even / (1 - q), slots={k: mean_max(q, R) for k, R in sets.items()}, mean_of_2=2 * Q(math.sqrt(2) / s), mean_of_3=2 * Q(math.sqrt(3) / s))
    rows.append(r); print(json.dumps(r))
json.dump(dict(made_by="lane check, c3b_repeat.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="arithmetic of one read (a second program)", rows=rows), open(os.path.join(HERE, "out", "c3b_repeat.json"), "w", encoding="utf-8"), indent=1)
