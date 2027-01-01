# lane check: summary of c4_train.jsonl: networks trained on with and without errors, several seeds, all 121,600 held-out bytes.
# For every noise level of the TEST: loss of the network trained with noise minus loss of the control of the same seed (mean over the seeds, chance error from
# the scatter of the seeds), and how much the noise costs the control at all (what there is to win back).
import json, math, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "out")
R = [json.loads(l) for l in open(os.path.join(O, "c4_train.jsonl"), encoding="utf-8")]
R = [r for r in R if r["steps"] >= 100]
out = dict(made_by="lane check, c4_summary.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="a small ternary network (a second program, graphics card)", scored_bytes=121600, rows=[])
for steps in sorted({r["steps"] for r in R}):
    D = {(r["seed"], r["setting"]): r["loss"] for r in R if r["steps"] == steps}
    seeds = sorted({s for s, _ in D if (s, "none") in D})
    c = np.array([D[(s, "none")]["clean"] for s in seeds])
    print(f"{steps} steps, seeds {seeds}: control clean {c.mean():.4f}, scatter from seed to seed {c.std(ddof=1) if len(c) > 1 else float('nan'):.4f}")
    for st in ("hot", "10dB"):
        ss = [s for s in seeds if (s, st) in D]
        if not ss: continue
        for test in ("clean", "hot", "10dB", "5dB"):
            d = np.array([D[(s, st)][test] - D[(s, "none")][test] for s in ss]); cost = np.array([D[(s, "none")][test] - D[(s, "none")]["clean"] for s in ss])
            se = float(d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else None
            out["rows"].append(dict(steps=steps, trained_with=st, tested_with=test, seeds=len(ss), difference=float(d.mean()), standard_error=se, each=[float(x) for x in d], noise_costs_the_control=float(cost.mean())))
            print(f"   trained with {st:4s}, tested with {test:5s}: {d.mean():+.4f} +- {se if se is None else round(se, 4)} nats per byte against the control ({len(ss)} seeds: {', '.join('%+.4f' % x for x in d)}); the noise costs the control {cost.mean():.4f}")
json.dump(out, open(os.path.join(O, "c4_summary.json"), "w", encoding="utf-8"), indent=1)
