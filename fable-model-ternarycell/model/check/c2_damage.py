# lane check, part (2b): a sample of lane err's damage numbers (D1) and of its codes in the network (D3) with the rebuilt network and my own injection.
# usage: c2_damage.py <list name>      results: out\c2_damage_<list>.jsonl  (one line per case, appended; finished cases are skipped)
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2_net as C
import numpy as np
from scipy.special import ndtr
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "..", "err", "result_err.json"), encoding="utf-8"))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
z = np.load(os.path.join(HERE, "out", "c2_tokens.npz")); X, Y = z["x"], z["y"]
S = slice(128, 256); T = Y[:, S]
two = lambda F: 2 * ndtr(-F)
def levels(half, sigma, n=3):
    """valid spacings off, with normal noise: half = half of the valid spacing, sigma = noise of the read; both signs together"""
    return [(j, 2 * (ndtr(-(2 * j - 1) * half / sigma) - ndtr(-(2 * j + 1) * half / sigma))) for j in range(1, n + 1)]
def find(section, key):
    part = E
    for s in section.split("/"):
        part = part[s]
    for e in part:
        if e.get("key") == key:
            return e
    return None
PASS = {"D1": 2.5431703161160706e-06, "D16": 4.069072505785713e-05, "A2": 0.00020345362528928563}
rate = lambda v, p: (lambda seed: C.Rate(v, p, seed))
ana = lambda s: (lambda seed: C.Analogue(s, seed))
LISTS = {
 "sweep": [
  ("rate D16 p=1e-06", rate("D16", 1e-6), "D1/rates", "rate D16 p=1e-06", 20),
  ("rate D16 p=1e-04", rate("D16", 1e-4), "D1/rates", "rate D16 p=1e-04", 20),
  ("rate D16 p=1e-03", rate("D16", 1e-3), "D1/rates", "rate D16 p=1e-03", 20),
  ("rate D16 p=1e-02", rate("D16", 1e-2), "D1/rates", "rate D16 p=1e-02", 10),
  ("rate D1 p=1e-04", rate("D1", 1e-4), "D1/rates", "rate D1 p=1e-04", 10),
  ("rate A2 p=1e-03", rate("A2", 1e-3), "D1/rates", "rate A2 p=1e-03", 20),
  ("pass line D16", rate("D16", PASS["D16"]), "D1/pass_lines", "pass line D16", 20),
  ("pass line D1", rate("D1", PASS["D1"]), "D1/pass_lines", "pass line D1", 20),
  ("pass line A2", rate("A2", PASS["A2"]), "D1/pass_lines", "pass line A2", 20),
  ("analogue 42.5 dB", ana(0.0018486451795726732), "D1/analogue", "analogue 42.5 dB", 20),
  ("analogue 30.0 dB", ana(0.0018486451795726732 * 10 ** (12.5 / 20)), "D1/analogue", "analogue 30.0 dB", 20),
  ("analogue 20.0 dB", ana(0.0018486451795726732 * 10 ** (22.5 / 20)), "D1/analogue", "analogue 20.0 dB", 20),
  ("analogue 10.0 dB", ana(0.0018486451795726732 * 10 ** (32.5 / 20)), "D1/analogue", "analogue 10.0 dB", 20),
 ],
 "codes": [
  ("K=16 sigma_row=0.25 parity", rate("D16", levels(1.0, 0.25)), "D3/code_in_the_network", "K=16 sigma_row=0.25 parity", 20),
  ("K=16 sigma_row=0.25 plain", rate("D16 plain", levels(0.5, 0.25)), "D3/code_in_the_network", "K=16 sigma_row=0.25 plain", 4),
  ("K=16 sigma_row=0.35 parity", rate("D16", levels(1.0, 0.35)), "D3/code_in_the_network", "K=16 sigma_row=0.35 parity", 10),
  ("K=16 sigma_row=0.35 mean of 2", rate("D16", levels(1.0, 0.35 / math.sqrt(2))), "D3/code_in_the_network", "K=16 sigma_row=0.35 mean of 2", 20),
 ],
 "new": [      # cases that lane err did not run: the hot arms of lane physics (P2: 0.0278 and 0.0413 steps per cell)
  ("A8, lane physics' hot arms, 0.85 ps", ana(0.0278), None, None, 20),
  ("A8, lane physics' hot arms, 0.40 ps", ana(0.0413), None, None, 20),
  ("A2, lane physics' hot arms, 0.85 ps (F 3.5)", rate("A2", two(3.5)), None, None, 20),
  ("A2, lane physics' hot arms, 0.40 ps (F 2.3)", rate("A2", two(2.3)), None, None, 5),
 ],
 "cases": [
  ("A8 hot arms 0.85", ana(0.020833333333333332), "CASES", "A8 0.85 ps hot", 20),
  ("A8 hot arms 0.40", ana(0.03125), "CASES", "A8 0.40 ps hot", 20),
 ],
}
nets = {}
def ref(form):
    if form not in nets:
        nets[form] = C.logp(NET.forward(X, form)[:, S])
    return nets[form]
if __name__ == "__main__":
    name = sys.argv[1]
    NET = C.Net("ternary", np.float32)
    path = os.path.join(HERE, "out", f"c2_damage_{name}.jsonl")
    done = {json.loads(l)["case"] for l in open(path, encoding="utf-8")} if os.path.exists(path) else set()
    for ci, (case, mk, sec, key, draws) in enumerate(LISTS[name]):
        if case in done:
            continue
        t0 = time.time(); r = []; wrong = reads = 0
        for k in range(draws):
            e = mk(9_000_000 + 1000 * (sum(map(ord, name)) % 97) + 100 * ci + k)
            zz = NET.forward(X, e.form, e)[:, S]
            r.append(C.score(zz, ref(e.form), T)); wrong += e.wrong; reads += e.reads
        m = {k: [float(np.mean([a[k] for a in r])), float(np.std([a[k] for a in r], ddof=1))] for k in r[0]}
        line = dict(case=case, draws=draws, wrong=wrong, reads=reads, mean_sd=m, seconds=round(time.time() - t0, 1), at=time.strftime("%H:%M:%S"))
        th = None
        if sec == "CASES":
            c = [e for e in E["D1"]["cases"] if e.get("kl") and "A8" in e["key"] and "hot" in e["key"] and e["key"].startswith("A8 " + key.split()[1])]
            th = c[0] if c else None
        elif sec:
            th = find(sec, key)
        if th and th.get("kl"):
            sd = math.hypot(m["kl"][1] / math.sqrt(draws), th["kl"]["sd"] / math.sqrt(th["draws"]))
            line["err"] = dict(key=th["key"], kl=th["kl"]["mean"], kl_sd=th["kl"]["sd"], draws=th["draws"], top_changed=1 - th["same_top"]["mean"], top_sd=th["same_top"]["sd"], wrong=th.get("wrong_reads"), reads=th.get("reads"))
            line["kl_ratio"] = m["kl"][0] / th["kl"]["mean"]; line["kl_difference_in_standard_errors"] = (m["kl"][0] - th["kl"]["mean"]) / sd
        open(path, "a", encoding="utf-8").write(json.dumps(line) + "\n")
        print(f"{case}: KL {m['kl'][0]:.3e} +- {m['kl'][1]:.1e}, top byte changed {100*(1-m['same_top'][0]):.2f} %, wrong {wrong} of {reads}, {line['seconds']} s | err:",
              None if "err" not in line else f"{line['err']['kl']:.3e}, {100*line['err']['top_changed']:.2f} %, ratio {line['kl_ratio']:.3f} ({line['kl_difference_in_standard_errors']:+.1f} s.e.)", flush=True)
