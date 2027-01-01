# lane check, part (1d): errors of the reads drawn with my own program: samples of arch's Tables 9 (unequal arms) and 14 (whole budget),
# each with (a) a count, (b) an expected value that has far less chance error (sum over the probabilities of every read).
# Uses c1_unit.py of this folder. Written before any program of lane arch was opened.
import os
for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[k] = "2"
import json, math, sys, time
import numpy as np
from scipy.special import ndtr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c1_unit as U
HERE = os.path.dirname(os.path.abspath(__file__))
A = json.load(open(os.path.join(HERE, "..", "arch", "result_arch.json"), encoding="utf-8"))
SL = A["numbers_taken_from_lane_design"]["slope"]
BUD = A["numbers_taken_from_lane_design"]["budget_row_of_16"]
HOT = {"0.85": 0.5 / 24, "0.40": 0.5 / 16}               # Part VII, 11.3
HOT_PHYS = {"0.85": 0.0278, "0.40": 0.0413}               # lane physics, P2 (kinetic program with noise, read of one period), steps per cell

def offsets(t, f, eps_rms, rng, dist="normal"):
    """fixed error of every cell in steps at full burst: slope[level of P] eps_P - slope[level of N] eps_N, eps in per cent.
    zero cells alternate high and low along a row of 16"""
    H, L = SL[f]["H"], SL[f]["L"]
    if dist == "normal":
        eP, eN = rng.normal(0, eps_rms, t.shape), rng.normal(0, eps_rms, t.shape)
    else:
        v = np.array([-2, -1, 0, 1, 2.0]); p = [1 / 16, 4 / 16, 6 / 16, 4 / 16, 1 / 16]
        eP, eN = rng.choice(v, t.shape, p=p), rng.choice(v, t.shape, p=p)
    z = np.cumsum((t == 0).reshape(*t.shape[:-1], -1, 16), axis=-1).reshape(t.shape)
    Phigh = np.where(t == 1, True, np.where(t == -1, False, z % 2 == 1))
    Nhigh = np.where(t == 1, False, np.where(t == -1, True, z % 2 == 1))
    return np.where(Phigh, H, L) * eP - np.where(Nhigh, H, L) * eN

def run(ver, f, sigma_cell, make_off, seed, R=1500, N=5120, chunk=100):
    rng = np.random.default_rng(seed)
    B = N // 32
    sig = err = eerr = 0.0; wrong = reads = 0; ewrong = 0.0; e4 = 0.0
    errs = []; sigs = []; eerrs = []
    for r0 in range(0, R, chunk):
        t, x, s = U.draw_net(rng, chunk, N)
        onoff = ver != "A8" and U.VERS[ver]["code"] == "onoff"
        q, d = (U.q80 if onoff else U.odd)(x)
        tb = t.reshape(chunk, B, 32)
        ref = (tb * q).sum(-1)
        w = d * np.repeat(s, 4, axis=1)                   # weight of a block sum in the dot product
        y = (ref * w).sum(1)
        off = make_off(tb, rng) if make_off else None
        if ver == "A8":
            e = rng.normal(0, 255 * sigma_cell * math.sqrt(32), ref.shape)
            m = 0 if off is None else (off * q).sum(-1)
            dy = ((e + m) * w).sum(1)
            ey = ((255 * sigma_cell) ** 2 * 32 * w ** 2).sum(1) + ((m * w).sum(1) ** 2 if off is not None else 0)
        else:
            v_ = U.VERS[ver]; K, unit = v_["K"], v_["unit"]
            Up = np.zeros((chunk, B)); var = np.zeros((chunk, B)); mean = np.zeros((chunk, B))
            tk = tb.reshape(chunk, B, 32 // K, K); n = (tk != 0).sum(-1)
            ok = None if off is None else off.reshape(tk.shape)
            sp = 2.0 if v_["parity"] else 1.0
            sg = sigma_cell * math.sqrt(K) / unit
            for place, dig in U.digits(v_, q):
                dk = dig.reshape(tk.shape)
                c = (tk * dk).sum(-1).astype(float)
                o = np.zeros_like(c) if ok is None else (ok * dk).sum(-1)
                v = c + o + (rng.normal(0, sg, c.shape) if sg > 0 else 0)
                cd = U.decode(v, n, v_["parity"])
                wrong += int((cd != c).sum()); reads += c.size
                Up += place * (cd - c).sum(-1)
                if sg > 0:                                 # expected values from the probabilities of every read
                    m1 = np.zeros_like(c); m2 = np.zeros_like(c); pw = np.zeros_like(c)
                    for j in (1, 2, 3):
                        pu = ndtr((o - (j - 0.5) * sp) / sg) - ndtr((o - (j + 0.5) * sp) / sg)
                        pd = ndtr((-o - (j - 0.5) * sp) / sg) - ndtr((-o - (j + 0.5) * sp) / sg)
                        m1 += j * sp * (pu - pd); m2 += (j * sp) ** 2 * (pu + pd); pw += pu + pd
                    ewrong += float(pw.sum())
                    var += place ** 2 * (m2 - m1 ** 2).sum(-1); mean += place * m1.sum(-1)
            dy = (Up * w).sum(1)
            ey = (var * w ** 2).sum(1) + (mean * w).sum(1) ** 2
        errs.append(dy ** 2); sigs.append(y ** 2); eerrs.append(ey)
    errs, sigs, eerrs = map(np.concatenate, (errs, sigs, eerrs))
    P = sigs.mean()
    db = lambda e: None if e <= 0 else 10 * math.log10(P / e)
    # chance error of the drawn dB: root of the variance of the mean of err^2
    se = errs.std(ddof=1) / math.sqrt(len(errs))
    return dict(version=ver, friction_ps=f, sigma_cell=sigma_cell, reads=reads, wrong=wrong, share=(wrong / reads if reads else None), expected_share=(ewrong / reads if reads else None),
                dB_drawn=db(errs.mean()), dB_drawn_range=[db(errs.mean() + se), db(max(errs.mean() - se, 0))], dB_expected=db(eerrs.mean()), dot_products=len(errs))

def arch_row(f, eps, ver):
    for r in A["unit_arithmetic"]["C_drawn"]:
        if f"{r['friction_ps']:.2f}" == f and abs(r["eps_rms_percent"] - eps) < 1e-9 and r["version"] == ver and "hot" in r["noise"]:
            return r
    return None

if __name__ == "__main__":
    t0 = time.time()
    out = dict(made_by="lane check, c1_errors.py", time=time.strftime("%Y-%m-%d %H:%M:%S"), label="design arithmetic (a second program) on lane design's slopes and budget and Part VII's hot arms",
               numpy=np.__version__, unequal_arms=[], whole_budget=[], hot_arms_of_lane_physics=[])
    names = sorted({r["version"] for r in A["unit_arithmetic"]["C_drawn"]})
    print("arch's versions:", names)
    mapv = {"D1": "D1", "D8": "D8", "D16": "D16", "D16 on/off": "D16 on/off", "D32": "D32", "A2 K4": "A2 K4", "A2": "A2", "A8": "A8"}
    seed = 1000
    fm = lambda x: "exact" if x is None else f"{x:.1f}"
    for f in ("0.85", "0.40"):
        for eps in (0.0, 0.5, 1.0, 2.0):
            for ver in mapv:
                if ver in ("D1", "D8", "D32", "A2 K4") and eps in (0.5,):
                    continue
                seed += 1
                mk = None if eps == 0 else (lambda t, rng, f=f, eps=eps: offsets(t, f, eps, rng))
                r = run(ver, f, HOT[f], mk, seed)
                a = arch_row(f, eps, ver)
                r["eps_rms_percent"] = eps
                r["arch"] = None if a is None else dict(share=a.get("wrong"), dB=a.get("error_dB"))
                out["unequal_arms"].append(r)
                print(f, eps, f"{ver:10s} mine: share {r['share'] if r['share'] is not None else '-'} (expected {r['expected_share'] if r['expected_share'] is not None else '-'}), dB drawn {fm(r['dB_drawn'])}, expected {fm(r['dB_expected'])} | arch: {r['arch']}", flush=True)
                json.dump(out, open(os.path.join(HERE, "out", "c1_errors.json"), "w", encoding="utf-8"), indent=1)
    # whole budget: fixed error per cell, normal, independent, rms = fixed part of a row of 16 / 4
    EM = json.load(open(os.path.join(HERE, "..", "arch", "error_model.json"), encoding="utf-8"))["whole_budget"]["rows"]
    for b, em in zip(BUD, EM):
        f = f"{b['friction_ps']:.2f}"; rms = b["fixed_part_steps"] / 4
        for ver in ("D16", "D16 plain", "A2", "A8"):
            if ver == "A8" and b["tolerances"] == "tight":
                continue
            seed += 1
            r = run(ver, f, HOT[f], lambda t, rng, rms=rms: rng.normal(0, rms, t.shape), seed, R=800)
            r.update(tolerances=b["tolerances"], trim=b["trim"])
            out["whole_budget"].append(r)
            print(f, b["tolerances"], b["trim"], f"{ver:10s} share {r['share']} (expected {r['expected_share']}), dB drawn {fm(r['dB_drawn'])}, expected {fm(r['dB_expected'])}", flush=True)
        json.dump(out, open(os.path.join(HERE, "out", "c1_errors.json"), "w", encoding="utf-8"), indent=1)
    out["arch_whole_budget_keys"] = list(EM[0].keys())
    # the same versions with the noise of hot arms that lane physics found with noise in its kinetic program
    for f in ("0.85", "0.40"):
        for ver in ("D16", "D16 on/off", "A2 K4", "A2", "A8"):
            seed += 1
            r = run(ver, f, HOT_PHYS[f], None, seed)
            r["noise"] = "lane physics, P2: 0.0278 and 0.0413 steps per cell"
            out["hot_arms_of_lane_physics"].append(r)
            print("lane physics' hot arms", f, f"{ver:10s} share {r['share']} (expected {r['expected_share']}), dB drawn {fm(r['dB_drawn'])}, expected {fm(r['dB_expected'])}", flush=True)
    out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(HERE, "out", "c1_errors.json"), "w", encoding="utf-8"), indent=1)
    print("seconds", round(out["seconds"]))
