import os; import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "b_raw", "b2diag_%s.npz")
for n in ("G_240", "G_480", "G_c480", "M20_480", "M40_480", "G_960", "G_c960"):
    d = np.load(R % n); S = d["states"][:, :, 0, :int(d["cells"])]; D = np.diff(S, axis=0); N = S.shape[-1]; L = 288.87; k = np.fft.rfftfreq(N, L / N)
    for i, p in enumerate(d["p"]):
        x = D[:, i]
        if not np.isfinite(x).all(): print(n, p, "lost"); continue
        w = np.hanning(N); P = (np.abs(np.fft.rfft(x * w, axis=1)) ** 2).mean(0); c = np.cumsum(P) / P.sum(); f = lambda q: 1 / max(k[np.searchsorted(c, q)], 1e-9)
        print("%-8s p %.2f: change rms %.1e; half of its square lies in waves shorter than %.0f nm, a quarter shorter than %.0f nm, a tenth shorter than %.0f nm; strongest at %.0f nm" % (n, p, np.sqrt((x ** 2).mean()), f(0.5), f(0.75), f(0.9), 1 / k[1 + P[1:].argmax()]))
