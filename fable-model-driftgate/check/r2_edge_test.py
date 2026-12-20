"""Direct test of the second code's gate-level edge (r2core.R2Engine.prof_t). Read-only use of the role's code."""
import sys, math
sys.path.insert(0, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'phase', 'code'))
import numpy as np, torch
import r2core as R
import p6core as P

bits = [0, 0, 1, 0, 0, 1, 1, 0]
s0, s1 = -0.2, 0.4
row = dict(cell=P.G1(), J=0.5 * 0.119222, l1=[s1 if b else s0 for b in bits], l2=[0.0] * len(bits),
           clk=dict(amp=0.06, mode="tg", win=True), noise=None)
eng = R2Engine = R.R2Engine([row], dev="cpu")
print('slot', eng.slot, 'tc', eng.tc, 'te', eng.te, 'dt', eng.dt)
ix = int(np.argmax(eng.W1[0].numpy()))      # a point well under the source-side gate
print('W1 max', float(eng.W1[0, ix]))
# edge from slot 1 (bit 0) to slot 2 (bit 1): centred at 1*slot + 54.0
c = 1 * eng.slot + eng.tc
print('edge 0 -> 1 centred at t =', c)
for d in [-4.0, -3.5, -3.0, -2.5, -2.0, -1.0, -0.1, -0.001, 0.0, 0.001, 0.1, 1.0, 2.0, 2.9, 3.0, 3.5]:
    t = torch.tensor([c + d], dtype=torch.float64)
    Hs, K, hs0, K0 = eng.prof_t(t)
    s = (float(Hs[0, ix]) - 1.0) / float(eng.W1[0, ix])
    want = s0 + (s1 - s0) * 0.5 * (1 - math.cos(math.pi * min(1.0, max(0.0, (d + 3.0) / 6.0))))
    print(f"  t - centre = {d:+7.3f}: source-gate level in the code {s:+.5f}   raised cosine of BRIEF4 {want:+.5f}   difference {s - want:+.5f}")
