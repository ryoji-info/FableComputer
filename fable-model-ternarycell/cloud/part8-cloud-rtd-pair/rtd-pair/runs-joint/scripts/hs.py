# the arm with its strips held: the current the strips give (both bits), for the pair alone
import os; import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
import joint as J
tau = float(sys.argv[1]); tend = float(sys.argv[2])
tr = J.run(2, tau, [dict(lam=[0.0, 1.0], clock=J.NOMS[tau])], [], tend)
t = tr["t"]
S = J.pk(t, tr["S"][:, 0].astype(float), 9.6, 10.6)
I = J.phasor(t, tr["Ioc"][:, 0], 9.6, 10.6)
print("friction %.2f: strip read %.4f at %.1f, %.4f at %.1f; current of the held strips %.2f uA at %.1f deg, %.2f uA at %.1f deg; difference %.2f uA at %.1f deg, mean %.2f uA at %.1f deg ; %.0f s" % (tau, abs(S[0]), J.deg(S[0]), abs(S[1]), J.deg(S[1]), abs(I[0]) * 1e3, J.deg(I[0]), abs(I[1]) * 1e3, J.deg(I[1]), abs(I[1] - I[0]) * 1e3, J.deg(I[1] - I[0]), abs(I[1] + I[0]) * 500, J.deg(I[1] + I[0]), tr["seconds"]))
np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "held_%02d.npz") % round(tau * 100), t=t, Ioc=tr["Ioc"][:, 0], S=tr["S"][:, 0], Te=tr["Te"][:, 0])
