# Round 2, check of BRIEF4 5.4: size of the 256-tone clamp noise and that it does not recur within a row (numpy only).
import numpy as np, json, sys
F0 = 0.247350; TC = 1 / F0
A = 0.0038
out = {}
for nt, amp in ((64, A / 8), (256, A / 16), (4096, A / 64)):
    nf = F0 * (1 + 0.25 * np.linspace(-1, 1, nt)) if nt < 4096 else F0 * (1 + 0.25 * np.random.default_rng(7).uniform(-1, 1, nt))  # 4096: random frequencies = chance reference
    rms_all = []; corr = []
    for seed in range(5):
        ph = np.random.default_rng(900000 + seed).uniform(0, 2 * np.pi, nt)
        t = np.arange(0, 1200, 0.05)
        x = amp * np.sin(2 * np.pi * np.outer(t, nf) + ph).sum(axis=1)
        rms_all.append(float(np.sqrt(np.mean(x ** 2))))
        # normalized correlation of x(t) with x(t + T) for T = 1 .. 300 carrier periods, over a window of 40 units
        c = []
        tw = np.arange(0, 120, 0.05)
        x0 = amp * np.sin(2 * np.pi * np.outer(tw, nf) + ph).sum(axis=1)
        for k in range(1, 301):
            x1 = amp * np.sin(2 * np.pi * np.outer(tw + k * TC, nf) + ph).sum(axis=1)
            c.append(float(np.dot(x0, x1) / np.sqrt(np.dot(x0, x0) * np.dot(x1, x1))))
        corr.append(c)
    corr = np.array(corr)
    lag = np.abs(corr).max(axis=0)
    out[nt] = dict(rms=rms_all, rms_over_A=[r / A for r in rms_all], expected_rms_over_A=float(np.sqrt(nt / 2) * amp / A),
                   max_abs_corr_lags_1_260=float(lag[:260].max()), lag_of_max_1_260=int(np.argmax(lag[:260]) + 1),
                   corr_at_126=float(corr[:, 125].mean()), max_abs_corr_lags_1_300=float(lag.max()), lag_of_max_1_300=int(np.argmax(lag) + 1))
json.dump(out, open(sys.argv[1], 'w'), indent=1)
print(json.dumps(out, indent=1))


