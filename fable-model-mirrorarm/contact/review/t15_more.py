"""Review, test 15: more numbers from t3 (stored phasors of both codes): difference per slot, ranges.  And how often the flow at x = 0 turns, with and without noise, in the second code (short run of four rows)."""
import os, sys
import numpy as np
REV = os.path.dirname(os.path.abspath(__file__)); CON = os.path.dirname(REV)
a, b = np.load(os.path.join(REV, "t3_first.npz")), np.load(os.path.join(REV, "t3_second.npz"))
sys.path.insert(0, os.path.join(CON, "first")); sys.path.insert(0, os.path.join(CON, "second"))
import t3_same_noise as T
d = np.abs(a["Z"] - b["Z"]).max(2); dr = np.array([r["d"] == "D" for r in T.ROWS]); con = np.array([r["R"] > 0 for r in T.ROWS]); clk = np.array([r["clk"] > 0 for r in T.ROWS])
print("largest phasor difference per slot 0, 1, 2:  with drift", d[dr].max(0).round(4), " with drift and a contact", d[dr & con].max(0).round(4), " no drift", d[~dr].max(0).round(4))
print("over all rows %.4f, with a contact %.4f; as a part of the wave: %.2f %% and %.2f %%" % (d.max(), d[con].max(), 100 * (np.abs(a["Z"] - b["Z"])[clk] / np.abs(b["Z"][clk])).max(), 100 * (np.abs(a["Z"] - b["Z"])[clk & con] / np.abs(b["Z"][clk & con])).max()))
print("waves with a clock, all read ends: %.3f to %.3f; largest speeds differ by at most %.4f" % (np.abs(b["Z"][clk]).min(), np.abs(b["Z"][clk]).max(), np.abs(a["um"] - b["um"]).max()))
import torch, contact_second as S, contact_fast as SF
torch.set_num_threads(1)
rows = [S.row(0, c, 0.0, levels=[-.2, .4], noise=n, seed=7, R=57.2) for c, n in ((0.0, .009403), (0.02, None), (0.02, .009403), (0.02, .018806))]
e = SF.FastEngine(rows, dev="cpu", m=1751); sg = []; old = e._end
def end(H0, hi, qi, Pi, w):
    sg.append((qi > 0).numpy().copy()); return old(H0, hi, qi, Pi, w)
e._end = end
for _ in range(int(60 / (SF.BLK * e.dt))):
    e.block()
s = np.array(sg); print("turns of the flow at x = 0 in one slot (second code, N, 57.2 ohm um): noise alone %d; clock 0.02 alone %d; with noise %d; with twice the noise %d; stages looked at %d" % (*[(s[1:, i] != s[:-1, i]).sum() for i in range(4)], len(s)))