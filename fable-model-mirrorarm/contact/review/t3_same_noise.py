# -*- coding: utf-8 -*-
"""Review, test 3: the same row in both codes: same bits (switched levels), same clock, same noise n(t) tone by tone, same contact.
What a held state without noise cannot show: where the noise enters, how large it is, what happens at x = 0 while a level switches,
and the switch between inflow and outflow when noise turns the flow.  Three slots.  Processor only.
The noise of both codes is here the one of the second code (64 tones of the row's seed), starting at the first slot.
Every noisy row has a partner without noise, so that the part that the noise adds can be compared alone.
usage: t3_same_noise.py first | second | both | read"""
import json, math, os, sys, time
import numpy as np
os.environ["HA_DEVICE"] = "cpu"
CON = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); REV = os.path.join(CON, "review")
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import torch
torch.set_num_threads(2)
import contact_second as S, contact_fast as SF
NSL = 3; RT = S.RT; J2 = 0.059611          # the same bias in both codes here
LEV = (-0.20, 0.40)
nb = json.load(open(os.path.join(CON, "common", "plan_values.json"), encoding="utf-8"))["added_2026_12_23"]["noise_sizes_rule_B"]
AN = {k: v["second"] for k, v in nb.items()}
# design, R, law, clock, noise size, bits, seed
CASES = [("N", 57.2, 0, 0.32, AN["57.2"], (0, 1, 0), 501), ("N", 57.2, 0, 0.32, 2 * AN["57.2"], (1, 0, 1), 502),
         ("N", 20, 0, 0.20, AN["20"], (0, 1, 1), 503), ("N", 150, 0, 0.40, AN["150"], (0, 1, 0), 504),
         ("D", 57.2, 0, 0.20, AN["57.2"], (0, 1, 0), 505), ("D", 57.2, 0, 0.26, 2 * AN["57.2"], (1, 0, 1), 506),
         ("D", 150, 0, 0.32, AN["150"], (0, 1, 1), 507), ("N", 0, 0, 0.12, AN["0"], (0, 1, 0), 508),
         ("D", 0, 0, 0.06, AN["0"], (0, 1, 0), 509), ("N", 57.2, 0, 0.0, AN["57.2"], (0, 1, 0), 510),
         ("D", 57.2, 0, 0.0, AN["57.2"], (1, 0, 1), 511), ("N", 200, 0, 0.40, 2 * AN["200"], (0, 1, 0), 512),
         ("N", 65, 0.5, 0.26, AN["65 law 0.5"], (0, 1, 0), 513), ("D", 65, 0.5, 0.20, AN["65 law 0.5"], (1, 0, 1), 514)]
ROWS = [dict(d=c[0], R=float(c[1]), law=c[2], clk=c[3], An=a, bits=c[5], seed=c[6]) for c in CASES for a in (0.0, c[4])]
OUTF = os.path.join(REV, "t3_%s.npz")


def srows():
    return [S.row(0, r["clk"], 1.0 if r["d"] == "D" else 0.0, levels=[LEV[b] for b in r["bits"]], noise=r["An"] or None, seed=r["seed"], R=r["R"], Rlaw=r["law"]) for r in ROWS]


def second():
    rows = srows()
    for x, r in zip(rows, ROWS):
        x["J"] = J2 if r["d"] == "D" else 0.0
    t0 = time.time(); e = SF.FastEngine(rows, dev="cpu", m=1751); res = e.run(NSL * S.P.SLOT + 1.0)
    Z, um, uf = S.read_rows(e, res, NSL)
    print("second: %d rows, %d steps, %.0f s, bad %d" % (len(rows), res["nsteps"], time.time() - t0, res["bad"].sum()), flush=True)
    np.savez(OUTF % "second", t=res["t"][0], y=res["y"], Z=Z, um=um, uf=uf)


def first(Tset=150.0):
    import contact_first as F
    import g3_row, g_lib as L, ha_engine as E
    e = SF.FastEngine(srows(), dev="cpu", m=1751)                  # only for its tones
    A, W, Ph = e.nzA.numpy(), e.nzW.numpy(), e.nzP.numpy(); B = len(ROWS)
    clk = np.array([r["clk"] for r in ROWS]); LV = np.array([[LEV[b] for b in r["bits"]] for r in ROWS]); law = np.array([r["law"] for r in ROWS], float)

    def sig(t):
        out = np.repeat(LV[:, 0][None], len(t), axis=0); tl = t - Tset
        for j in range(1, NSL):
            out += g3_row.edge_w(tl, (j - 1) * E.SLOT + 54.0, 6.0, "E6")[:, None] * (LV[:, j] - LV[:, j - 1])[None]
        return np.stack([out, np.zeros_like(out)], -1)[:, :, None, :]

    def gsw(t):
        w, _ = E.window(t - Tset, NSL); g = np.zeros((len(t), B, 1, 3)); g[:, :, 0, 2] = clk[None] * w[:, None] * np.sin(E.W0 * (t - Tset))[:, None]; return g

    def inp(t):
        tl = t - Tset; x = np.zeros((len(t), B))
        for b in range(B):
            if A[b, 0] > 0:
                x[:, b] = (A[b][None] * np.sin(W[b][None] * tl[:, None] + Ph[b][None])).sum(1) * (tl >= -1e-9)
        return x[:, :, None]

    class LSim(F.CSim):                                             # a contact that follows the density: Z = R/ZU x (rest density at x = 0 at this moment)^(-a), m = sqrt(h_s)
        def close(self, hp, qp, Pp, H0, K, m):
            self.Zs = self.Z_1 * m ** (-2.0 * self.a_)
            return super().close(hp, qp, Pp, H0, K, m)
        def waves(self, h, q, K):
            u = q / h; self.seen_u = torch.maximum(self.seen_u, u[:, 0].abs())
            w = super().waves(h, q, K)
            sel = u > 0
            # exact waves, to see how far the short formulas of the first code are off on the way
            k = self.r_k; r = torch.sqrt((w[1] + k - u * u + (4.0 / 3.0) * u * u) / 3.0)
            l, g = S.speeds(u, w[1] + k - u * u, k); s = -k * u / (l * g)
            self.err = torch.maximum(self.err, torch.stack([(w[2] - l).abs()[:, 0], torch.where(sel, (w[3] - s).abs(), 0 * s)[:, 0], (w[4] - k * (u / l - 1)).abs()[:, 0], torch.where(sel, (w[5] + k + l * g).abs(), 0 * s)[:, 0]], 1))
            return w
    sim = LSim(99, 400, ["G1"] * B, J=[J2 if r["d"] == "D" else 0.0 for r in ROWS], sig0=np.stack([LV[:, 0], 0 * LV[:, 0]], -1)[:, None, :], sig=sig, gsw=gsw, inp=inp, C=1, visc=True, dec=2, noiseA=0.0, yref=True,
               R=[r["R"] for r in ROWS], form="density", ends="wave", **L.mat([True] * B, B))
    sim.Z_1 = sim.Zs.clone(); sim.a_ = torch.tensor(law)[:, None]; sim.seen_u = torch.zeros(B, dtype=torch.float64); sim.err = torch.zeros((B, 4), dtype=torch.float64)
    t0 = time.time(); sim.run(int(math.ceil((Tset + NSL * E.SLOT + 1.0) / sim.dt))); t, y = sim.series(); y = y[:, :, 0]
    print("first: %d rows, %d steps, %.0f s, dead %d" % (B, sim.n, time.time() - t0, sim.dead.sum()), flush=True)
    Z = np.array([[L.ph(t, y, E.W0, Tset + j * E.SLOT + r_, 1) for r_ in RT] for j in range(NSL)]) * np.exp(1j * E.W0 * Tset)        # clock phase counted from the first slot
    np.savez(OUTF % "first", t=t - Tset, y=y.T, Z=np.moveaxis(Z, 2, 0), um=sim.umax_np()[:, 0], u0=sim.seen_u.numpy(), err=sim.err.numpy())


def read():
    a, b = np.load(OUTF % "first"), np.load(OUTF % "second"); print("\nsame rows in both codes, first against second (99 and 240 cells)")
    print("| design, contact, law, clock, noise, bits | wave (read end 42.864), slots 0-2, second code | largest difference of a phasor, all read ends | part added by the noise: rms | difference of that part, rms | largest speed first / second cells / second at x = 0 |")
    tot = [[], []]
    for i, r in enumerate(ROWS):
        z1, z2 = a["Z"][i], b["Z"][i]; d = np.abs(z1 - z2)
        s = "| %s %g %g %.2f %.5f %s | %s | %.4f |" % (r["d"], r["R"], r["law"], r["clk"], r["An"], "".join(map(str, r["bits"])), " ".join("%.4f" % abs(z) for z in z2[:, 1]), d.max())
        if r["An"]:
            n1, n2 = z1 - a["Z"][i - 1], z2 - b["Z"][i - 1]; rms = lambda x: float(np.sqrt((np.abs(x) ** 2).mean() / 2))
            s += " %.5f | %.5f (%.1f %%) |" % (rms(n2), rms(n1 - n2), 100 * rms(n1 - n2) / rms(n2)); tot[0].append(rms(n2)); tot[1].append(rms(n1 - n2))
            g = (n1 * np.conj(n2)).sum().real / (np.abs(n2) ** 2).sum(); s += " gain first/second %.4f |" % g
        else:
            s += " - | - | - |"
        print(s + " %.4f / %.4f / %.4f |" % (a["um"][i], b["um"][i], b["uf"][i]))
    print("\nfirst code: how far its short formulas for the waves were off on the way (largest over all steps), rows with noise")
    for i, r in enumerate(ROWS):
        if r["An"]:
            print("  %s %g law %g clock %.2f: largest speed at x = 0 %.3f; error of fast speed %.1e, slow speed %.1e (inflow), stress fast %.1e, stress slow %.1e (inflow)" % (r["d"], r["R"], r["law"], r["clk"], a["u0"][i], *a["err"][i]))


if __name__ == "__main__":
    w = sys.argv[1]
    if w in ("first", "both"):
        first()
    if w in ("second", "both"):
        second()
    if w in ("read", "both"):
        read()
