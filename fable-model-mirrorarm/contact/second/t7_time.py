# T7, extra: is the 5e-10 between the fast step and the reference only the way the clock time is added up?  The fast step with the time added step by step, as the reference does it.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, torch
torch.set_num_threads(2)
import contact_fast as CF, t7_gpu as T


class OneByOne(CF.FastEngine):
    def block(self):
        t = self.t.clone(); y = super().block()
        for _ in range(CF.BLK):
            t.add_(self.dt)
        self.t.copy_(t); return y


r = OneByOne(T.rows(), dev="cpu", m=1751).run(75.0); D = np.load(os.path.join(HERE, "raw", "t7_cpu.npz"))
print("fast step with the time added step by step, against the reference, %d steps on the processor: drain wave %.1e, largest speed %.1e (before: %.1e and %.1e)" % (
    r["nsteps"], np.abs(r["y"] - D["reference|y"]).max(), np.abs(r["um"] - D["reference|um"]).max(), np.abs(D["fast|y"] - D["reference|y"]).max(), np.abs(D["fast|um"] - D["reference|um"]).max()))
